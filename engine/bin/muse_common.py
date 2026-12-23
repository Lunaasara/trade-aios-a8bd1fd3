#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。Muse 共用证据格式和保守文件边界；不提供身份认证。"""
import sys
sys.dont_write_bytecode = True
import datetime as dt
import hashlib
import json
import re
from pathlib import Path
from trade_common import ROOT, inside, save_json, stamp, unit_dir, unit_rel, unit_state_dir, price_paths, scoped_entries, document_scope

CATEGORIES = ('报告', '学习记录', '规则建议', '知识卡', '交付物', '心跳')
STATE = ROOT / 'os/state'

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()

def read_json(path, default=None):
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else ({} if default is None else default)

def append(path, data):
    path = inside(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8') as f:
        f.write(json.dumps(data, ensure_ascii=False) + '\n')

def write_json(path, data):
    save_json(inside(path), data)

def text(path):
    return path.read_text(encoding='utf-8') if path.is_file() else ''

def age(value):
    try:
        # compact stamp 是本地时间无时区后缀；Python 3.11+ fromisoformat 能解析它，
        # 若落入下方按 UTC 处理会把东八区时间误判为未来。先按 compact 本地时间解析。
        try: value = dt.datetime.strptime(value, '%Y%m%dT%H%M%S%f').astimezone()
        except (TypeError, ValueError): value = dt.datetime.fromisoformat(value)
        if value.tzinfo is None: value = value.replace(tzinfo=dt.timezone.utc)
        hours = (dt.datetime.now(dt.timezone.utc) - value).total_seconds() / 3600
        # 小幅负时差按时钟偏差容差夹紧为 0，不误判过期；明显未来时间仍判 inf。
        return max(hours, 0.0) if hours >= -0.25 else float('inf')
    except (TypeError, ValueError):
        return float('inf')

def answers():
    return read_json(ROOT / 'os/answers.json')

def enabled():
    return 'muse' in re.split(r'[,，\s]+', str(answers().get('engines', '')))

def frontmatter(body):
    if not body.startswith('---\n') or '\n---\n' not in body[4:]:
        raise ValueError('缺少 frontmatter')
    head = body.split('\n---\n', 1)[0][4:]
    result = {}
    for line in head.splitlines():
        if not line.strip(): continue
        if ':' not in line: raise ValueError('frontmatter 只接受逐行 key: value')
        key, val = line.split(':', 1)
        if key in result: raise ValueError('frontmatter 重复字段')
        result[key] = val.strip().strip('"\'')
    return result

def validate_item(body):
    meta = frontmatter(body)
    if meta.get('category') not in CATEGORIES: raise ValueError('category 不属于六类')
    if meta.get('source') not in ('muse','grok','claude','codex','gemini'): raise ValueError('source 必须为已登记引擎')
    if age(meta.get('created_at')) == float('inf'): raise ValueError('created_at 缺失或非法')
    if meta['category'] == '学习记录':
        if any(not meta.get(k) or meta[k] in ('待核', '无', 'TODO', 'N/A') for k in ('owner_quote', 'scene')):
            raise ValueError('学习记录缺主人原话 owner_quote 或场景 scene')
    return meta

def sources(unit='trade', shared=False):
    if not shared: unit_dir(unit, root=ROOT)
    fixed = ['os/answers.json', 'os/memory/profile.md',
             'os/kernel/frontdoor.md', 'os/muse/MUSE.md', 'os/muse/MUSE-CORE.md',
             'os/muse/errorbook.json', 'os/profile/expert-map.md', 'os/kernel/self-improvement.md']
    if not shared: fixed.append(unit_rel(unit, root=ROOT) + '/流程卡.md')
    result = {rel: sha(inside(rel).read_bytes()) if inside(rel).is_file() else 'MISSING' for rel in fixed}
    for folder in ('os/kernel', 'os/skills', 'os/bin'):
        for p in sorted((ROOT / folder).rglob('*')):
            if '__pycache__' not in p.parts and p.is_file():
                result[p.relative_to(ROOT).as_posix()] = sha(inside(p).read_bytes())
    for p in (shared_feedback() if shared else scope_feedback(unit)):
        result[p.relative_to(ROOT).as_posix()] = sha(p.read_bytes())
    result['os/muse/errorbook.json'] = sha(json.dumps(shared_book() if shared else scope_book(unit), sort_keys=True, ensure_ascii=False))
    if shared or unit != 'trade':
        result['os/memory/profile.md'] = sha(shared_profile_text())
    if (ROOT/'os/answers.json').is_file():
        relevant={k:v for k,v in answers().items() if k not in ('muse_role','engines','muse_channel','schedules','price_file','unit_price_files')}
        result['os/answers.json']=sha(json.dumps(relevant,sort_keys=True,ensure_ascii=False))
    return result

def fingerprint(unit='trade', purpose='inquiry', recipient='muse'):
    identity = export_identity(unit, purpose, recipient)
    return sha(json.dumps({'sources': sources(unit), 'scope': identity}, sort_keys=True))

def backlog(unit='trade'):
    unit_dir(unit, root=ROOT)
    rows = []
    damaged = []
    for p in (ROOT / 'os/inbox/pending').glob('*/meta.json'):
        try:
            row = read_json(inside(p, ROOT))
            if not isinstance(row, dict):
                raise ValueError('记录格式不正确')
            rows.append(row)
        except (OSError, ValueError, UnicodeError, TypeError):
            damaged.append(p.parent.name)
    # 单个旧记录损坏不能阻塞新件或体检；收件界面另逐条提示。
    rows = [r for r in rows if r.get('unit', 'trade') == unit and r.get('status') in ('pending', 'processing')]
    oldest = max([age(r.get('created_at', r.get('time'))) for r in rows] or [0])
    return {'count': len(rows), 'oldest_hours': oldest, 'blocked': len(rows) >= 5 or oldest > 24, 'damaged_records': damaged}

def sync_status(unit='trade', purpose='inquiry', recipient='muse'):
    data = read_json(export_state(unit, purpose, recipient) / 'SYNC-STATUS.json')
    marked_at = data.get('marked_at')
    data['fresh'] = bool(marked_at) and age(marked_at) <= 26
    data['trial'] = data.get('authority') == 'cloud-trial'
    data['label'] = ('试用模式：云端暂为正本' if data['trial'] else
                     'Muse 工作副本' if data.get('authority') == 'cloud-copy' else '本地唯一正本')
    data['backup_due'] = data['trial'] and age(data.get('backup_exported_at')) >= 168
    return data


def json_block(body):
    marker='```json'
    if marker not in body: raise ValueError('缺少 JSON 代码块')
    tail=body.split(marker,1)[1].lstrip()
    obj,end=json.JSONDecoder().raw_decode(tail)
    if not tail[end:].lstrip().startswith('```'): raise ValueError('JSON 代码块未闭合')
    return obj


def export_identity(unit='trade', purpose='inquiry', recipient='muse'):
    """显式、不可变的资料范围；同一进程不同会话也不共享当前业务部。"""
    unit_dir(unit, root=ROOT)
    if purpose not in ('inquiry', 'quote'):
        raise ValueError('用途必须为 inquiry 或 quote')
    if not isinstance(recipient, str) or not re.fullmatch(r'[a-z][a-z0-9-]*', recipient):
        raise ValueError('接收方必须为小写字母数字短横代号')
    return {'unit': unit, 'purpose': purpose, 'recipient': recipient}


def export_state(unit='trade', purpose='inquiry', recipient='muse'):
    export_identity(unit, purpose, recipient)
    if (unit, purpose, recipient) == ('trade', 'inquiry', 'muse'):
        return STATE
    return unit_state_dir(unit, root=ROOT) / 'exports' / recipient / purpose


def pack_path(unit='trade', purpose='inquiry', recipient='muse'):
    export_identity(unit, purpose, recipient)
    if (unit, purpose, recipient) == ('trade', 'inquiry', 'muse'):
        return ROOT / 'os/muse/kbpack'
    return ROOT / 'os/muse/packs' / recipient / unit / purpose


def scope_book(unit='trade'):
    data = read_json(ROOT / 'os/muse/errorbook.json')
    return dict(data, entries=scoped_entries(data.get('entries', []), unit=unit, root=ROOT))


def scope_feedback(unit='trade'):
    """纠正卡缺省全公司；本部、全公司和个人偏好才进入当前资料范围。"""
    result = []
    for p in _feedback_files():
        body = p.read_text(encoding='utf-8', errors='replace')
        entry = {'scope': document_scope(body)}
        if scoped_entries([entry], unit=unit, root=ROOT):
            result.append(p)
    return result


def shared_book():
    data = read_json(ROOT / 'os/muse/errorbook.json')
    return dict(data, entries=[e for e in data.get('entries', [])
        if str(e.get('scope', e.get('适用范围', 'global')) or 'global').strip() in ('global','personal','全公司','个人偏好')])


def shared_feedback():
    return [p for p in _feedback_files()
            if document_scope(p.read_text(encoding='utf-8', errors='replace')) in ('global','personal','全公司','个人偏好')]


def _feedback_files():
    """沿用旧 ALLOWED 前缀的文件后缀范围，递归读取子目录并排除临时件。"""
    folder = ROOT / 'os/memory/feedback'
    return [p for p in sorted(folder.rglob('*')) if p.is_file() and not p.is_symlink()
            and not any(part.startswith('.') or part == '__pycache__' for part in p.relative_to(folder).parts)
            and not p.name.endswith(('.new', '.pyc'))]


def parse_export_args(parser, argv=None, *, write=True):
    """兼容参数在子命令前后；预解析结果只属于本次调用。"""
    import argparse
    pre = argparse.ArgumentParser(add_help=False)
    pre.add_argument('--unit', default=None)
    pre.add_argument('--purpose', choices=['inquiry','quote'], default='inquiry')
    pre.add_argument('--recipient', default='muse')
    scope, rest = pre.parse_known_args(argv)
    parsed = parser.parse_args(rest)
    try:
        from trade_common import resolve_unit
        selected = resolve_unit(scope.unit, root=ROOT, write=write(parsed) if callable(write) else write)
        identity = export_identity(selected, scope.purpose, scope.recipient)
    except ValueError as exc:
        parser.error(str(exc))
    for key,value in identity.items(): setattr(parsed,key,value)
    return parsed


def shared_profile_text():
    """保留已知总经办标签；不改画像正本，不猜测自由正文的业务归属。"""
    allowed = ('称呼','角色','时区','主回复语言','希望的回复风格','使用的 AI')
    lines = []
    for line in text(ROOT / 'os/memory/profile.md').splitlines():
        if any(re.match(r'^\s*[-*]\s*' + re.escape(label) + r'\s*[:：]',line) for label in allowed):
            lines.append(line)
    return '# 全公司共享协作画像\n\n' + '\n'.join(lines) + '\n\n主部行业、负责市场、主推品类及产品事实不进入共享画像；本次业务事实以当前业务部档案为准。个人自由正文适用范围待主人确认，保留在本地正本，未纳入本派生共享范围。\n'


def challenge_ledger_rel(unit='trade', purpose='inquiry', recipient='muse'):
    export_identity(unit, purpose, recipient)
    if (unit,purpose,recipient) == ('trade','inquiry','muse'):
        return 'outbox/used-challenges.md'
    return 'outbox/used-challenges-' + recipient + '__' + unit + '__' + purpose + '.md'


def all_price_paths():
    """只作禁止读/导出的全集；旧字段与新登记不一致也不能漏入询盘。"""
    configured = answers()
    result = {p.resolve() for p in price_paths(root=ROOT).values()}
    declared = configured.get('unit_price_files', {})
    if not isinstance(declared, dict): raise ValueError('unit_price_files 必须为对应表')
    for value in list(declared.values()) + [configured.get('price_file', 'trade/company-profile/price-tiers.md')]:
        if not isinstance(value,str) or not value.strip(): raise ValueError('登记价目路径为空或无效')
        p = Path(value).expanduser()
        result.add((p if p.is_absolute() else ROOT/p).resolve())
    return result


def scoped_rules_text(body, unit='trade', purpose='inquiry', recipient='muse'):
    current = unit_rel(unit, root=ROOT)
    return (body.replace('trade/流程卡.md', current+'/流程卡.md')
        .replace('trade/我的系统配置.md', current+'/我的系统配置.md')
        .replace('os/muse/kbpack/', pack_path(unit,purpose,recipient).relative_to(ROOT).as_posix()+'/')
        .replace('os/state/SYNC-STATUS.json', (export_state(unit,purpose,recipient)/'SYNC-STATUS.json').relative_to(ROOT).as_posix())
        .replace('outbox/used-challenges.md', challenge_ledger_rel(unit,purpose,recipient)))
