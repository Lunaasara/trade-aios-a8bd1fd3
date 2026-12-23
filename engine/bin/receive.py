#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。本地收件：collect 只投递，真实终端逐份确认才调用原收件门入库。"""
import sys
sys.dont_write_bytecode = True
import contextlib
import datetime as dt
import hashlib
import json
import os
import re
import stat
import subprocess
import time
import unicodedata
from pathlib import Path
from customer import ChineseParser
from trade_common import ROOT, inside, digest, save_json, stamp, safe_name, unit_registry, unit_dir, unit_state_dir
from muse_common import CATEGORIES, frontmatter, now, read_json
from platform_compat import replace_file

DROP = ROOT / 'Muse交件'
PENDING = ROOT / 'os/inbox/pending'
STATE = ROOT / 'os/state/receive'
SUFFIXES = {'.md', '.txt', '.csv', '.docx', '.xlsx', '.pdf'}
TEXT = {'.md', '.txt', '.csv'}
STABLE_SECONDS = 3


def clean(value):
    """展示清洗：正文永远是数据；不调用 shell、eval 或外部正文命令。"""
    value = str(value)
    value = re.sub(r'\x1b\][^\x07\x1b]*(?:\x07|\x1b\\|$)', '', value)
    value = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', value)
    value = re.sub(r'\x1b[^\n]?', '', value)
    return ''.join(c for c in value if c in '\n\t' or unicodedata.category(c)[0] != 'C')


def say(value):
    print(clean(value), flush=True)


@contextlib.contextmanager
def lock():
    """内核文件锁；进程退出即释放，遗留锁文件无需删除，避免陈旧 PID 竞争。"""
    path = inside(STATE / 'collect.lock')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a+b') as handle:
        if os.name == 'nt':
            import msvcrt
            if handle.tell() == 0:
                handle.write(b'0'); handle.flush()
            handle.seek(0)
            try:
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise BlockingIOError('另一个收件窗口正在处理，请稍后再试。')
        else:
            import fcntl
            try:
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                raise BlockingIOError('另一个收件窗口正在处理，请稍后再试。')
        try:
            yield
        finally:
            if os.name == 'nt':
                handle.seek(0); msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def ignored(name):
    return name.lower() in ('.ds_store', 'desktop.ini', 'thumbs.db') or name.startswith(('._', '~$'))


def completion(ident):
    receipt = inside(ROOT / 'os/inbox/receipts' / (safe_name(ident) + '.json'))
    if not receipt.exists(): return None
    data = read_json(receipt)
    if not isinstance(data, dict) or data.get('id') != ident or data.get('action') not in ('accept', 'reject'):
        raise ValueError('处理回执损坏，请保留现场核查')
    return data


def validate_record(data, ident):
    if (not isinstance(data, dict) or data.get('id') != ident
            or not re.fullmatch(r'[a-f0-9]{64}', str(data.get('sha256', '')))
            or data.get('status') not in ('pending', 'processing', 'accepted', 'rejected')):
        raise ValueError('收件登记损坏')
    for key in ('payload', 'original_name', 'source'):
        if not isinstance(data.get(key), str) or not data[key]: raise ValueError('收件登记缺少 ' + key)
    safe_name(data['payload'])


def records(pending_only=False, issues=None):
    inside(PENDING)
    rows = []
    for meta in sorted(PENDING.glob('*/meta.json')):
        try:
            meta = inside(meta, PENDING)
            data = read_json(meta)
            if isinstance(data, dict) and data.get('type') == 'delegation': continue
            validate_record(data, meta.parent.name)
            receipt = completion(data['id'])
            if receipt:
                data['status'] = 'accepted' if receipt['action'] == 'accept' else 'rejected'
            elif data.get('status') in ('accepted', 'rejected'):
                raise ValueError('已处理交件缺少回执')
            if data['status'] in ('pending', 'processing'):
                payload = inside(meta.parent / data['payload'], meta.parent)
                if not payload.is_file() or digest(payload) != data['sha256']:
                    raise ValueError('待确认副本与登记不符')
            if not pending_only or data['status'] in ('pending', 'processing'):
                rows.append((meta.parent, data))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            if issues is not None: issues.append('旧交件 ' + meta.parent.name + '：' + str(exc) + '；已跳过，新交件继续收。')
    return rows


def known_content(issues=None):
    result = {}
    for folder, data in records(issues=issues):
        previous = result.get(data['sha256'])
        # 新的待确认轮次优先于早前不收的历史回执。
        if previous is None or data['status'] in ('pending', 'processing', 'accepted'):
            result[data['sha256']] = data['id']
    return result

def signature(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def stable_bytes(path):
    inside(path, DROP)
    first = path.lstat()
    if not stat.S_ISREG(first.st_mode):
        raise ValueError('只收普通文件，符号链接与目录保留原处。')
    if time.time() - first.st_mtime < STABLE_SECONDS:
        return None
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0) | getattr(os, 'O_BINARY', 0)
    with os.fdopen(os.open(path, flags), 'rb') as source:
        if signature(os.fstat(source.fileno())) != signature(first):
            return None
        raw = source.read()
        if signature(os.fstat(source.fileno())) != signature(first):
            return None
    if signature(path.lstat()) != signature(first):
        return None
    return raw, signature(first)


def metadata(raw, path):
    declared = {}
    if path.suffix.lower() in TEXT:
        try:
            declared = frontmatter(raw.decode('utf-8-sig'))
        except (UnicodeError, ValueError):
            pass
    units = unit_registry(ROOT)['units']
    unit = declared.get('unit') or ('trade' if len(units) == 1 else None)
    if unit:
        unit_dir(unit, ROOT)
    category = declared.get('category') if declared.get('category') in CATEGORIES else '未分类'
    return {'unit': unit, 'source': declared.get('source') or 'Muse（未自报）',
            'category': category, 'source_time': declared.get('created_at', '未自报'),
            'owner_quote_reported': bool(declared.get('owner_quote')), 'scene_reported': bool(declared.get('scene')),
            'receive_tool': True, 'requires_owner_confirmation': True}


def sync_directory(path):
    # Windows 不支持目录 fsync；文件本身仍先落盘。真实掉电恢复须在目标硬件验证。
    if os.name == 'nt': return
    fd = os.open(str(path), os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)


def sync_parents(path):
    path = inside(path)
    while path != ROOT:
        sync_directory(path)
        path = path.parent
    sync_directory(ROOT)


def durable_json(path, data):
    path = inside(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = inside(path.with_name(path.name + '.writing-' + stamp()))
    with tmp.open('x', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.flush(); os.fsync(f.fileno())
    replace_file(tmp, path)
    sync_directory(path.parent)


def save_item(path, data):
    archive = inside(DROP / '已收' / safe_name(data['id']))
    if archive.is_dir(): durable_json(archive / '收件登记.json', data)
    durable_json(path, data)


def recover_archives(issues=None):
    """逐件恢复；坏登记、陌生文件夹与半归档只隔离提示，不阻塞新交件。"""
    archive = inside(DROP / '已收')
    if not archive.exists(): return 0
    restored = 0
    for folder in sorted(archive.iterdir()):
        if ignored(folder.name): continue
        try:
            folder = inside(folder, archive)
            if not folder.is_dir(): continue
            journal = inside(folder / '收件登记.json', folder)
            if not journal.is_file(): raise ValueError('没有收件登记，可能是陌生文件夹或上次归档未完成')
            data = read_json(journal)
            validate_record(data, folder.name)
            pending = inside(PENDING / safe_name(folder.name), PENDING)
            meta = inside(pending / 'meta.json', pending)
            current = read_json(meta) if meta.exists() else data
            validate_record(current, folder.name)
            receipt = completion(folder.name)
            if receipt:
                # 入库回执是完成凭据；主人可自由移动、改名、编辑和删除目标及旧副本。
                if not meta.exists():
                    current['status'] = 'accepted' if receipt['action'] == 'accept' else 'rejected'
                    durable_json(meta, current)
                continue
            if current['status'] in ('accepted', 'rejected'): raise ValueError('已处理交件缺少回执')
            payload = inside(pending / safe_name(current['payload']), pending)
            if current['sha256'] != data['sha256']: raise ValueError('收件登记与归档指纹冲突，拒绝覆盖')
            if payload.exists():
                if digest(payload) != data['sha256']: raise ValueError('恢复副本指纹不符，拒绝覆盖')
            else:
                sources = [p for p in folder.iterdir() if p.name != journal.name and not p.is_symlink()
                           and p.is_file() and p.suffix.lower() in SUFFIXES and digest(p) == data['sha256']]
                if not sources: raise ValueError('归档尚缺匹配原件；原件若仍在交件文件夹会继续收取')
                pending.mkdir(parents=True, exist_ok=True)
                with sources[0].open('rb') as source, payload.open('xb') as target:
                    import shutil
                    shutil.copyfileobj(source, target); target.flush(); os.fsync(target.fileno())
                sync_directory(pending)
                if digest(payload) != data['sha256']: raise ValueError('恢复副本指纹不符')
            if not meta.exists():
                durable_json(meta, current)
                restored += 1
        except (OSError, ValueError, KeyError, TypeError) as exc:
            if issues is not None: issues.append('旧归档 ' + folder.name + '：' + str(exc) + '；已跳过，新交件继续收。')
    return restored

def archive_original(path, raw, sig, ident):
    # 登记成功后再次核原件；若仍在写就保留它，下轮会收更新版。
    if signature(path.lstat()) != sig or digest(path) != hashlib.sha256(raw).hexdigest():
        return False
    folder = inside(DROP / '已收' / ident)
    folder.mkdir(parents=True, exist_ok=True)
    data = read_json(inside(PENDING / ident / 'meta.json', PENDING))
    durable_json(folder / '收件登记.json', data)
    sync_directory(folder.parent)
    target = inside(folder / path.name, folder)
    n = 1
    while target.exists():
        target = inside(folder / (str(n) + '-' + path.name), folder); n += 1
    os.rename(path, target)
    sync_directory(folder)
    sync_directory(DROP)
    if digest(target) != hashlib.sha256(raw).hexdigest():
        raise ValueError('归档后原件仍在变化，原件已保存在已收目录，请核查后重新交件。')
    return True


def collect_local(known):
    inside(DROP).mkdir(exist_ok=True)
    new, notices = 0, []
    for path in sorted(DROP.iterdir()):
        if ignored(path.name): continue
        if path.name == '已收' and path.is_dir() and not path.is_symlink():
            continue
        try:
            if path.name.startswith('.') or path.suffix.lower() not in SUFFIXES:
                raise ValueError('隐藏文件或不支持的类型，原件保留；只收 md/txt/csv/docx/xlsx/pdf。')
            content = stable_bytes(path)
            if content is None:
                notices.append('文件仍在写入或刚写完，下轮再收：' + path.name); continue
            raw, sig = content
            h = hashlib.sha256(raw).hexdigest()
            ident = known.get(h)
            if ident:
                previous = read_json(inside(PENDING / ident / 'meta.json', PENDING))
                done = completion(ident)
                state = ('accepted' if done['action'] == 'accept' else 'rejected') if done else previous['status']
                if state == 'rejected':
                    say('这份之前已不收，现已重新进入待确认：' + path.name)
                    ident = None
                elif state == 'accepted': say('这份之前已收，无需重复入库：' + path.name)
                else: say('这份之前已收到，仍在待确认：' + path.name)
            if not ident:
                extra = metadata(raw, path)
                ident = 'receive-' + h
                if (PENDING / ident / 'meta.json').exists(): ident += '-' + stamp()
                folder = inside(PENDING / ident, PENDING)
                folder.mkdir(parents=True, exist_ok=True)
                payload = inside(folder / ('payload' + path.suffix.lower()), folder)
                if payload.exists():
                    if digest(payload) != h:
                        raise ValueError('未完成收件的副本不一致，保留原件等待核查。')
                else:
                    # 原子替换：中断时最多留下 writing 文件，原件仍在落点。
                    tmp = inside(folder / ('copy-' + stamp()))
                    with tmp.open('xb') as f:
                        f.write(raw); f.flush(); os.fsync(f.fileno())
                    replace_file(tmp, payload)
                if digest(payload) != h:
                    raise ValueError('复制回读不一致，原件保留。')
                data = dict(extra, id=ident, sha256=h, payload=payload.name, original_name=path.name,
                            status='pending', time=stamp(), created_at=now())
                sync_directory(folder)
                sync_directory(PENDING)
                durable_json(inside(folder / 'meta.json'), data)
                known[h] = ident
                new += 1
            if not archive_original(path, raw, sig, ident):
                notices.append('收件后原件继续变化，保留原处，下轮复查：' + path.name)
        except (OSError, ValueError) as exc:
            notices.append(path.name + '：' + str(exc))
    return new, notices


def collect_channels(known, background=False):
    from muse_bridge import Remote, pull
    from muse_common import export_state
    config = read_json(inside(ROOT / 'os/answers.json'))
    primary = read_json(inside(ROOT / 'os/state/SYNC-STATUS.json'))
    # 安装时没选通道、之后由主人让 AI 接通中转的，以最近一次成功发布为准。
    channel = config.get('muse_channel', 'none')
    if channel == 'none' and primary.get('authority') != 'cloud-copy': channel = primary.get('channel') or 'none'
    if channel not in ('folder', 'github'):
        return 0, []
    new, errors = 0, []
    for unit in unit_registry(ROOT)['units']:
        if unit.get('status', 'active') != 'active': continue
        state = read_json(inside(export_state(unit['id']) / 'SYNC-STATUS.json'))
        location = state.get('remote') or primary.get('remote')
        if not location:
            errors.append('同步通道未配好：请先由本地 AI 配置私有仓或专用文件夹。'); continue
        try:
            result = pull(Remote(channel, location), unit=unit['id'], content_hashes=known, skip_other_units=True)
            for row in result.get('results', []):
                # 通道里早就处理过的旧文件不重复念；新投的重复件仍带文件名说明。
                if row.get('message') and not row.get('unchanged') and not background: say(str(row.get('file', '')) + '：' + row['message'])
                if row.get('status') == 'pending': new += 1
                if row.get('status') == 'rejected':
                    errors.append('通道交件未收：' + row.get('reason', '请核查交件格式。'))
        except Exception:
            # 不打印 HTTP/gh 原始异常，避免凭证经日志泄露。
            errors.append('同步通道读取失败。GitHub 请先在终端运行 gh auth login，确认是自己的私有仓；文件夹请检查访问权限。原件未删除。')
    return new, sorted(set(errors))


def notify(count):
    if sys.platform == 'darwin' and count:
        subprocess.run(['osascript', '-e', f'display notification "有 {int(count)} 件交件待确认" with title "本地收件"'],
                       capture_output=True, timeout=10, check=False)


def device_session_open():
    for path in (ROOT / 'os/state').rglob('muse-directwrite-session.json'):
        if read_json(inside(path)).get('status') == 'open': return True
    return False


DEVICE_WAIT = '设备直写会话还未复查，交件暂留原处。请先运行 muse_review.py，再收件；自动收件不会绕过设备复查。'


def collect(background=False):
    # 不在设备会话内制造任何新文件；先复查顶层新增，避免收件事务被误回滚。
    if device_session_open():
        if not background: say(DEVICE_WAIT)
        return {'ok': False, 'issues': [DEVICE_WAIT], 'new_count': 0}
    with lock():
        if device_session_open():
            if not background: say(DEVICE_WAIT)
            return {'ok': False, 'issues': [DEVICE_WAIT], 'new_count': 0}
        try:
            before = read_json(inside(STATE / 'status.json'))
        except (ValueError, OSError):
            before = {}
        known, count, issues = None, 0, []
        try:
            count += recover_archives(issues)
            known = known_content(issues)
            local, notices = collect_local(known)
            count += local
            remote, errors = collect_channels(known, background=background)
            count += remote
            issues = sorted(set(issues + notices + errors))
        except (OSError, ValueError) as exc:
            issues = [str(exc)]
        # 本地拒收也进健康状态；同一错误仅记一次，不逐小时轰炸。
        status = {'last_collect_at': now(), 'new_count': count, 'issues': issues, 'ok': not issues}
        save_json(inside(STATE / 'status.json'), status)
        if known is not None: save_json(inside(STATE / 'ledger.json'), known)
        if issues != before.get('issues', []) and issues:
            with inside(STATE / 'errors.log').open('a', encoding='utf-8') as f:
                f.write(now() + ' ' + clean('；'.join(issues)).replace('\n', ' ') + '\n')
        if background:
            if count: notify(count)
            if issues != before.get('issues', []) and issues:
                say('自动收件遇到问题，原件保留；请双击收件或查看体检。')
        else:
            for issue in issues: say(issue)
            if count: say(f'新收到 {count} 件，尚未入库。')
        return status


def health_status(unit=None):
    issues = []
    try:
        rows = [data for _, data in records(True, issues=issues) if unit is None or data.get('unit') in (None, unit)]
        pending = len(rows)
    except (OSError, ValueError):
        rows, pending = [], '待核'
        issues.append('收件登记不可完整读取，请保留现场核查。')
    from muse_common import age
    dates = [r.get('created_at', r.get('time', '')) for r in rows]
    oldest = max(dates, key=age) if dates else '无'
    try:
        state = read_json(inside(STATE / 'status.json'))
        issues.extend(state.get('issues', []))
        if device_session_open(): issues.append(DEVICE_WAIT)
    except (OSError, ValueError):
        state = {}; issues.append('收件状态不可读取，请检查文件夹权限。')
    return {'pending': pending, 'oldest': oldest, 'last_collect': state.get('last_collect_at', '尚未收件'),
            'issues': issues}


def target_base(data):
    unit = data['unit']; directory = unit_dir(unit, ROOT)
    category = data['category']
    if category == '知识卡': return directory / 'knowledge/own'
    if category == '学习记录': return directory / 'outputs/学习候选'
    if category == '规则建议': return directory / 'outputs/规则建议'
    return directory / 'outputs'


def check_target(data, target):
    """额外限本工具目标；原 inbox 的检查仍全部执行。"""
    if data.get('category') not in CATEGORIES:
        raise ValueError('请先在收件窗口选择类别。')
    base = inside(target_base(data))
    target = inside(target)
    if target == base or base not in target.parents:
        raise ValueError('目标须在本类别建议文件夹内；不能写其他业务部、内核、技能或工具。')
    for part in target.relative_to(base).parts: safe_name(part)
    return target


def call_inbox(*args):
    result = subprocess.run([sys.executable, '-B', str(ROOT / 'os/bin/inbox.py'), *args],
                            capture_output=True, text=True, encoding='utf-8')
    if result.returncode:
        say(result.stdout + result.stderr)
    else:
        try:
            receipt = json.loads(result.stdout)
            say('已收进：' + receipt['target'] if receipt.get('action') == 'accept' else '已标为不收，原件保留。')
        except (ValueError, KeyError, TypeError): say(result.stdout)
    return result.returncode


def record_learning(data):
    """收件成功后接入现有未定级信号账；原件与主人逐字原话严格分开。"""
    if data.get('category') != '学习记录': return
    path = inside(ROOT / 'os/memory/signal-candidates.md')
    marker = '<!-- receive:' + data['id'] + ' -->'
    existing = path.read_text(encoding='utf-8') if path.exists() else ''
    end = '<!-- /receive:' + data['id'] + ' -->'
    block = (marker + '\n' +
             f"- 状态：候选，原话待核；scope:unit:{data['unit']}；来源收件 {data['id']}；sha256:{data['sha256']}；原件：{data['target']}。仅确认收件，未确认 AI 归纳；核实真实原话与场景后用 correction.py add 生成候选卡。\n" + end)
    if block in existing: return
    path.parent.mkdir(parents=True, exist_ok=True)
    # 原子新增完整块；旧半写内容保留供核查，不能因为单个 marker 就跳过。
    content = existing + '\n' + block + '\n'
    tmp = inside(path.with_name(path.name + '.writing-' + stamp()))
    with tmp.open('x', encoding='utf-8') as f:
        f.write(content); f.flush(); os.fsync(f.fileno())
    replace_file(tmp, path)
    sync_parents(path.parent)
    if path.read_text(encoding='utf-8') != content: raise ValueError('学习候选索引回读失败，保留处理中状态。')


def choose(data):
    if not data.get('unit'):
        units = [r for r in unit_registry(ROOT)['units'] if r.get('status', 'active') == 'active']
        say('此件未标业务部，请选择：' + '；'.join(f"{i + 1} {r['name']} ({r['id']})" for i, r in enumerate(units)))
        answer = input('业务部编号（q 退出）：').strip()
        if answer == 'q': raise EOFError
        if not answer.isdigit() or not 1 <= int(answer) <= len(units): raise ValueError('业务部未选定，保留待确认。')
        data['unit'] = units[int(answer) - 1]['id']
    unit_dir(data['unit'], ROOT)
    if data.get('category') not in CATEGORIES:
        say('此件未分类，请选择：' + '；'.join(f'{i + 1} {name}' for i, name in enumerate(CATEGORIES)))
        answer = input('类别编号（回车选 1 报告；q 退出）：').strip() or '1'
        if answer == 'q': raise EOFError
        if not answer.isdigit() or not 1 <= int(answer) <= len(CATEGORIES): raise ValueError('类别未选定，保留待确认。')
        data['category'] = CATEGORIES[int(answer) - 1]


def plain_time(value):
    """只改显示，不改登记；读不懂的格式原样显示。"""
    import datetime
    try: return datetime.datetime.fromisoformat(str(value).replace('Z', '+00:00')).astimezone().strftime('%Y-%m-%d %H:%M')
    except ValueError: return value


def preview(folder, data, full=False):
    payload = inside(folder / data['payload'], folder)
    say(f"\n文件：{data['original_name']}\n来源：{data['source']}\n收件时间：{plain_time(data.get('created_at', data.get('time')))}\n类别：{data.get('category', '未分类')}\n业务部：{'主业务部' if data.get('unit') == 'trade' else data.get('unit') or '未分配'}")
    if payload.suffix in TEXT:
        body = payload.read_text(encoding='utf-8-sig', errors='replace')
        say(body if full else body[:800])
    else:
        say(f'非文本文件：{payload.suffix}，{payload.stat().st_size} 字节。')
        if full and input('用系统默认程序打开？输入 o 打开，其余返回：').strip() == 'o':
            if sys.platform == 'darwin': subprocess.run(['open', str(payload)], check=False)
            elif os.name == 'nt': os.startfile(str(payload))
            else: subprocess.run(['xdg-open', str(payload)], check=False)


def scan_message(labels, payload):
    kinds = '、'.join(sorted(set(labels)))
    if payload.suffix.lower() == '.pdf':
        action = '这份 PDF 无法完整读取；请 Muse 转成可检查的纯文字报告后重交'
    elif any(word in kinds for word in ('无法', '不支持', '不可', '附件', '读取', '损坏', '加密')):
        action = '附件无法完整检查；请 Muse 把正文和附件内容整理成纯文字后重交'
    else:
        action = '请 Muse 去掉联系方式等被拦内容后重交'
    return '暂不能收：发现' + kinds + '。' + action + '；旧件按 2 不收。'


def accept(folder, data):
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        raise ValueError('确认入库只允许真实终端，非终端只能 collect/list。')
    choose(data)
    if data['category'] == '学习记录':
        say('只保存学习候选原件，并登记到 signal-candidates.md。AI 归纳不是主人原话，也不标成已生效纠正卡。之后核实原话、场景，再用 correction.py add 生成候选。')
    from trade_common import unique
    suggested = unique(target_base(data) / data['original_name'])
    if data.get('status') == 'processing': suggested = ROOT / data['requested_target']
    say('建议目标：' + suggested.relative_to(ROOT).as_posix())
    answer = input('目标路径（回车采用；q 退出）：').strip()
    if answer == 'q': raise EOFError
    target = inside(answer or suggested)
    if target.is_dir(): target = target / safe_name(data['original_name'])
    target = check_target(data, target)
    # 输入期间不持锁；确认后重读，防并发窗口覆盖别人已处理的状态。
    with lock():
        if device_session_open(): raise ValueError(DEVICE_WAIT)
        current = read_json(inside(folder / 'meta.json'))
        if current.get('status') not in ('pending', 'processing') or current.get('sha256') != data['sha256']:
            raise ValueError('此件已被其他窗口处理或登记改变，请重新打开收件窗口。')
        if current.get('unit') and current.get('unit') != data['unit']:
            raise ValueError('拒绝改动已注明的业务部。')
        payload = inside(folder / current['payload'], folder)
        if digest(payload) != current['sha256']: raise ValueError('投递后内容改变，拒绝入库。')
        from adapt_config import scan_path, scan_text
        problems = scan_path(payload)
        labels = [label for _, label in scan_text(current.get('original_name', ''))] + [p[2] for p in problems]
        if labels:
            say(scan_message(labels, payload))
            return
        current.update(unit=data['unit'], category=data['category'], receive_tool=True, requires_owner_confirmation=True)
        save_item(inside(folder / 'meta.json'), current)
        decision = 'receive-' + current['id']
        table = inside(unit_state_dir(current['unit'], ROOT) / '主表.md')
        table.parent.mkdir(parents=True, exist_ok=True)
        line = f"- {decision} | owner-confirmed | scope:accept | item:{current['id']} | sha256:{current['sha256']} | target:{target.relative_to(ROOT).as_posix()} | 确认方式 receive-tool\n"
        existing = table.read_text(encoding='utf-8') if table.exists() else ''
        if line.strip() not in existing.splitlines():
            with table.open('a', encoding='utf-8') as f: f.write('\n' + line)
        call_inbox('accept', current['id'], '--unit', current['unit'], '--to', str(target), '--decision', decision)


def interactive():
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        raise ValueError('确认入库只允许真实终端。脚本调用请用 collect 或 list；没有自动确认参数。')
    collect()
    if device_session_open(): return
    pending = records(True)
    if not pending:
        say('没有新的交件。'); return
    for folder, data in pending:
        while True:
            preview(folder, data)
            action = input('1 收 ｜ 2 不收 ｜ 3 稍后 ｜ 4 看全文 ｜ q 退出：').strip()
            if action == 'q': return
            if action == '3': break
            if action == '4': preview(folder, data, full=True); continue
            try:
                if action == '1':
                    accept(folder, data); break
                if action == '2':
                    reason = input('不收的理由（回车：主人选择不收）：').strip() or '主人选择不收'
                    # 未分部也能拒收，但不能制造主部归属：复用 reject 的未分配分支。
                    with lock():
                        if device_session_open(): raise ValueError(DEVICE_WAIT)
                        call_inbox('reject', data['id'], clean(reason), '--unit', data.get('unit') or 'trade')
                    break
            except (ValueError, OSError) as exc:
                say(str(exc)); break
    say('本轮查看结束；稍后处理的交件仍在待确认区。')


def main():
    parser = ChineseParser(description=__doc__)
    parser.add_argument('action', nargs='?', choices=['collect', 'list'], help='不填则打开逐份确认界面')
    parser.add_argument('--background', action='store_true', help='仅 collect：无新件静默，有新件只通知件数')
    args = parser.parse_args()
    if args.background and args.action != 'collect': parser.error('--background 只用于 collect')
    try:
        if args.action == 'collect': return int(not collect(args.background)['ok'])
        if args.action == 'list':
            for _, data in records(True):
                say(f"{data['id']} | {data['source']} | {data.get('category', '未分类')} | {data.get('unit') or '未分配'} | {data['original_name']}")
            say(health_status()); return 0
        interactive()
    except (EOFError, KeyboardInterrupt):
        say('\n已退出，未处理交件保留。'); return 0
    except BlockingIOError as exc:
        if not args.background: say(exc)
        return 0
    except (ValueError, OSError) as exc:
        say(str(exc)); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
