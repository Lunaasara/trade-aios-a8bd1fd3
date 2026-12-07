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
from trade_common import ROOT, inside, save_json, stamp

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

def sources():
    fixed = ['os/answers.json', 'os/memory/profile.md', 'trade/流程卡.md',
             'os/kernel/frontdoor.md', 'os/muse/MUSE.md', 'os/muse/MUSE-CORE.md',
             'os/muse/errorbook.json', 'os/profile/expert-map.md', 'os/kernel/self-improvement.md']
    result = {rel: sha(inside(rel).read_bytes()) if inside(rel).is_file() else 'MISSING' for rel in fixed}
    for folder in ('os/kernel', 'os/skills', 'os/memory/feedback', 'os/bin'):
        for p in sorted((ROOT / folder).rglob('*')):
            if '__pycache__' not in p.parts and p.is_file():
                result[p.relative_to(ROOT).as_posix()] = sha(inside(p).read_bytes())
    if (ROOT/'os/answers.json').is_file():
        relevant={k:v for k,v in answers().items() if k not in ('muse_role','engines','muse_channel','schedules','price_file')}
        result['os/answers.json']=sha(json.dumps(relevant,sort_keys=True,ensure_ascii=False))
    return result

def fingerprint():
    return sha(json.dumps(sources(), sort_keys=True))

def backlog():
    rows = [read_json(p) for p in (ROOT / 'os/inbox/pending').glob('*/meta.json')]
    rows = [r for r in rows if r.get('status') in ('pending', 'processing')]
    oldest = max([age(r.get('created_at', r.get('time'))) for r in rows] or [0])
    return {'count': len(rows), 'oldest_hours': oldest, 'blocked': len(rows) >= 5 or oldest > 24}

def sync_status():
    data = read_json(STATE / 'SYNC-STATUS.json')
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
