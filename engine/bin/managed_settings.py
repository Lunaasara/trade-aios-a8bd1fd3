#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。仅经主人明确授权，按字节备份及维护本地外贸版补充块。

owner: 本地主人。trial：完整回读或块完整性失败即停用，退回独立文件显式加载。
只证明本地文件；Muse 云端标记保留、容量和实际执行均待验证。
"""
import sys
sys.dont_write_bytecode = True
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import stat
import tempfile
from pathlib import Path
from platform_compat import FileBusyError, private_mode, replace_file
from trade_common import ROOT, inside, main_guard, stamp

FALLBACK = '停止更新；使用独立知识文件＋每次开工显式加载。Muse 云端待验证。'
OUTSIDE_CHANGED = 'MANAGED_SETTINGS_OUTSIDE_CHANGED'
OUTSIDE_HINT = '你在补充块外改了自己的设置，已保留；运行 update --authorize 把当前内容设为新基线即可。'
PREFIX = b'<!-- trade-supplement:'
RED_PREFIX = b'<!-- trade-redlines:'
END = b'<!-- trade-supplement:end -->\n'
RED_START = b'<!-- trade-redlines:start -->\n'
RED_END = b'<!-- trade-redlines:end -->\n'
BEGIN_RE = re.compile(rb'\n<!-- trade-supplement:start version=([0-9]+\.[0-9]+\.[0-9]+-trade) -->\n')
TARGET_NAMES = {'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'MUSE.md', 'GROKBOT.md', 'SOUL.md'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _path(value):
    return inside(value, ROOT)


def _read(path):
    path = _path(path)
    initial = path.lstat()
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    with os.fdopen(fd, 'rb') as stream:
        before = os.fstat(stream.fileno())
        if (not stat.S_ISREG(initial.st_mode) or not stat.S_ISREG(before.st_mode)
                or before.st_nlink != 1
                or (initial.st_dev, initial.st_ino) != (before.st_dev, before.st_ino)):
            raise ValueError('只接受无硬链接的普通本地文件')
        data = stream.read()
        after = os.fstat(stream.fileno())
    current = path.lstat()
    signature = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    if len(data) != before.st_size or signature(before) != signature(after) or signature(after) != signature(current):
        raise ValueError('无法完整且稳定回读文件')
    return data


def _version():
    value = _read(ROOT / 'VERSION').decode('utf-8').strip()
    if not re.fullmatch(r'\d+\.\d+\.\d+-trade', value):
        raise ValueError('版本号无效')
    return value


def _state(target):
    key = sha(str(_path(target)).encode())
    return _path(ROOT / 'os/state/managed-settings' / (key + '.json'))


def _reference(engine):
    if engine not in ('muse', 'grok', 'codex', 'claude', 'gemini'):
        raise ValueError('引擎未登记')
    return _path(ROOT / 'os/state' / (engine + '-managed-settings.json'))


def _json(path):
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError('状态文件包含重复字段')
            result[k] = v
        return result
    return json.loads(_read(path).decode('utf-8'), object_pairs_hook=pairs)


def _replace_bytes(path, data, mode=0o600):
    path = _path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    _path(path)
    fd, name = tempfile.mkstemp(prefix='.' + path.name + '-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            if os.name != 'nt':
                os.fchmod(stream.fileno(), mode)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        _path(path)
        replace_file(name, path)
    except FileBusyError:
        # 占用失败保留完整候选；事务备份仍保留。
        raise
    except Exception:
        if os.path.exists(name): os.unlink(name)
        raise


def _write(path, data, mode=0o600):
    _replace_bytes(path, data, mode)
    if _read(path) != data:
        raise ValueError('写入后无法完整回读')


def _transaction(target, backup, records, action):
    """文件及登记一起恢复；恢复使用刚刚核过的完整备份。"""
    snapshots = {p: (_read(p), stat.S_IMODE(p.stat().st_mode)) if p.exists() else None for p in records}
    mode = stat.S_IMODE(target.stat().st_mode)
    before = _read(ROOT / backup)
    try:
        return action()
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        try:
            _replace_bytes(target, before, mode)
            for path, saved in snapshots.items():
                if saved is None:
                    path.unlink(missing_ok=True)
                else:
                    _replace_bytes(path, saved[0], saved[1])
            if _read(target) != before or any(
                    path.exists() if saved is None else _read(path) != saved[0]
                    for path, saved in snapshots.items()):
                raise ValueError('恢复内容回读不一致')
        except (OSError, ValueError) as rollback_error:
            raise ValueError('写后核验失败且自动还原未核实；停止操作。备份：' + backup + '；' + str(rollback_error)) from exc
        raise ValueError('写后核验失败，已从本次备份自动还原设置和旧登记；备份：' + backup + '；' + str(exc)) from exc


def _save(path, data):
    _write(path, (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode())


def generate(body, redlines, version=None):
    """纯生成不写设置；两个正文均原字节保留，红线有独立起止标记。"""
    version = version or _version()
    if not re.fullmatch(r'\d+\.\d+\.\d+-trade', version):
        raise ValueError('版本号无效')
    for data in (body, redlines):
        if not isinstance(data, bytes) or not data.strip() or PREFIX in data or RED_PREFIX in data:
            raise ValueError('补充正文和红线必须非空且不能包含托管标记')
        data.decode('utf-8')
    return (b'\n<!-- trade-supplement:start version=' + version.encode() + b' -->\n'
            + '## 外贸版补充\n'.encode() + RED_START + redlines + b'\n' + RED_END
            + body + b'\n' + END)


def _parts(data):
    if data.count(PREFIX) != 2 or data.count(RED_PREFIX) != 2:
        raise ValueError('托管标记丢失或重复')
    matches = list(BEGIN_RE.finditer(data))
    if len(matches) != 1 or data.count(END) != 1 or data.count(RED_START) != 1 or data.count(RED_END) != 1:
        raise ValueError('托管标记格式错误')
    start = matches[0].start()
    end = data.index(END) + len(END)
    block = data[start:end]
    if not (start < data.index(RED_START) < data.index(RED_END) < end):
        raise ValueError('托管块次序错误')
    return data[:start] + data[end:], block, matches[0].group(1).decode()


def verify(target, expected_version=None, complete_readback=True):
    """只读验证；失败返回 FALLBACK，绝不修复或写入状态。"""
    result = dict(status='FALLBACK', outside_unchanged=False, version_correct=False,
                  content_unchanged=False, source_match=False, scope='local-file-only',
                  cloud_status='待验证', hint=FALLBACK)
    try:
        if not complete_readback:
            raise ValueError('无法完整回读；截图未覆盖全文不能作为证明')
        target = _path(target)
        record = _json(_state(target))
        if record.get('status') != 'active' or record.get('target') != target.relative_to(ROOT).as_posix():
            raise ValueError('没有有效托管登记')
        data = _read(target)
        outside, block, version = _parts(data)
        original = _read(ROOT / record['original_backup'])
        if sha(original) != record['outside_sha256']:
            raise ValueError('原基线备份损坏')
        result.update(target=target.relative_to(ROOT).as_posix(), version=version,
                      body_sha256=record['body_sha256'], redlines_sha256=record['redlines_sha256'])
        result['outside_unchanged'] = outside == original and sha(outside) == record['outside_sha256']
        result['version_correct'] = version == record['version'] == (expected_version or _version())
        result['content_unchanged'] = sha(block) == record['block_sha256']
        body = _read(ROOT / record['content_path'])
        redlines = _read(ROOT / record['redlines_path'])
        result['source_match'] = sha(body) == record['body_sha256'] and sha(redlines) == record['redlines_sha256']
        if not result['content_unchanged']:
            raise ValueError('块内被手改')
        # 内容必须能由登记来源无损重建，不能单凭手写 hash 通过。
        if result['source_match'] and generate(body, redlines, version) != block:
            raise ValueError('托管块无法由登记来源重建')
        if not result['version_correct'] or not result['source_match']:
            raise ValueError('版本或来源已更新，需要主人授权更新本地托管块')
        if not result['outside_unchanged']:
            result.update(status=OUTSIDE_CHANGED, color='yellow', hint=OUTSIDE_HINT)
        else:
            result.update(status='VERIFIED', hint='块外原文与完整备份一致；块内版本及来源一致。仅本地文件核验，云端待验证。')
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        result['reason'] = str(exc)
    return result


def status(engine='muse'):
    """供 engine_setup 调用：不存在登记时 NOT_CONFIGURED，不写任何文件。"""
    try:
        reference = _reference(engine)
        if not reference.exists():
            return {'status': 'NOT_CONFIGURED', 'scope': 'local-file-only', 'cloud_status': '待验证'}
        record = _json(reference)
        target_state = _state(ROOT / record['target'])
        if target_state.exists():
            saved = _json(target_state)
            if saved.get('status') in ('stripped', 'abandoned'):
                return {'status': 'NOT_CONFIGURED', 'scope': 'local-file-only', 'cloud_status': '待验证',
                        'record_status': saved['status'], 'abandoned_at': saved.get('abandoned_at'),
                        'echo_invalidated_at': record.get('echo_invalidated_at')}
        result = verify(ROOT / record['target'])
        result['echo_invalidated_at'] = record.get('echo_invalidated_at')
        if target_state.exists():
            result['abandoned_at'] = saved.get('abandoned_at')
        return result
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {'status': 'FALLBACK', 'reason': str(exc), 'hint': FALLBACK}


def _existing(target, data):
    state = _state(target)
    if not state.exists():
        if PREFIX in data or RED_PREFIX in data:
            raise ValueError('发现未登记或损坏标记，不接管已有块')
        return None, data, None
    record = _json(state)
    if record.get('status') in ('stripped', 'abandoned'):
        if PREFIX in data or RED_PREFIX in data:
            raise ValueError('剥离后意外出现标记')
        return None, data, None
    outside, block, version = _parts(data)
    # 允许主人编辑块外；旧基线必须完整、块内必须保持原样。
    if (record.get('target') != target.relative_to(ROOT).as_posix() or record.get('status') != 'active'
            or sha(block) != record['block_sha256'] or version != record['version']
            or sha(_read(ROOT / record['original_backup'])) != record['outside_sha256']):
        raise ValueError('块内手改或原基线备份损坏')
    return record, outside, block


def _backup(target, data):
    folder = _path(ROOT / 'os/state/managed-settings/backups')
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    private_mode(folder, 0o700)
    path = _path(folder / (sha(str(target).encode())[:16] + '-' + stamp() + '.bin'))
    with path.open('xb') as stream:
        private_mode(path, 0o600)
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    if _read(path) != data:
        raise ValueError('全文备份回读失败；未修改设置')
    return path.relative_to(ROOT).as_posix()


def update(target, content_path=None, redlines_path=None, authorize=False, engine='muse',
           max_chars=None, max_bytes=None, complete_readback=True):
    if not authorize:
        raise ValueError('只有主人明确说帮我贴后才可传 --authorize；默认零写入')
    if not complete_readback:
        raise ValueError('无法完整回读。' + FALLBACK)
    reference = _reference(engine)
    prior_reference = _json(reference) if reference.exists() else {}
    target = _path(target)
    if target.parent != ROOT or target.name not in TARGET_NAMES:
        raise ValueError('只维护实例根已有 AGENTS.md/CLAUDE.md/GEMINI.md/MUSE.md/GROKBOT.md/SOUL.md；其他位置不接管')
    data = _read(target)
    old, outside, old_block = _existing(target, data)
    prior_state = _json(_state(target)) if _state(target).exists() else {}
    content_path = _path(content_path or ROOT / 'os/muse/export/instructions.md')
    redlines_path = _path(redlines_path or ROOT / 'os/muse/MUSE-CORE.md')
    if target in (content_path, redlines_path):
        raise ValueError('设置目标不得作为补充来源')
    body, redlines = _read(content_path), _read(redlines_path)
    version = _version()
    block = generate(body, redlines, version)
    updated = data.replace(old_block, block, 1) if old_block is not None else data + block
    if (max_bytes is not None and (max_bytes < 1 or len(updated) > max_bytes)
            or max_chars is not None and (max_chars < 1 or len(updated.decode('utf-8')) > max_chars)):
        raise ValueError('容量不足；不压缩红线、不删除原文、不写设置')
    backup = _backup(target, data)
    if _read(target) != data:
        raise ValueError('原设置在备份后改变；停止写入')
    outside_changed = bool(old and sha(outside) != old['outside_sha256'])
    baseline = _backup(target, outside) if outside_changed else old['original_backup'] if old else backup
    def apply():
        _write(target, updated, stat.S_IMODE(target.stat().st_mode))
        record = dict(status='active', target=target.relative_to(ROOT).as_posix(), version=version,
                      original_backup=baseline, latest_backup=backup,
                      outside_sha256=sha(outside), block_sha256=sha(block), body_sha256=sha(body),
                      redlines_sha256=sha(redlines), content_path=content_path.relative_to(ROOT).as_posix(),
                      redlines_path=redlines_path.relative_to(ROOT).as_posix(), updated_at=stamp())
        # 重新接管不能使解除登记前的旧回显重新有效。
        if prior_state.get('abandoned_at'):
            record['abandoned_at'] = prior_state['abandoned_at']
        _save(_state(target), record)
        new_reference = {'target': target.relative_to(ROOT).as_posix(), 'scope': 'local-file-only'}
        if prior_reference.get('echo_invalidated_at'):
            new_reference['echo_invalidated_at'] = prior_reference['echo_invalidated_at']
        _save(reference, new_reference)
        result = verify(target)
        if result['status'] != 'VERIFIED':
            raise ValueError('写后核验失败：' + result.get('reason', FALLBACK))
        result.update(backup=backup, outside_changed=outside_changed)
        if outside_changed:
            result['hint'] = '块外已变化，已保留；以当前块外内容为新基线。' + result['hint']
        return result
    return _transaction(target, backup, [_state(target), reference], apply)


def _abandon_record(target, data, confirm_remaining_markers=False):
    """只解除登记；失败也只恢复登记，绝不改写主人设置。"""
    path = _state(target)
    before = _read(path)
    record = _json(path)
    if record.get('status') != 'active' or record.get('target') != target.relative_to(ROOT).as_posix():
        raise ValueError('没有可解除的有效托管登记')
    markers_remain = PREFIX in data or RED_PREFIX in data
    if markers_remain and not confirm_remaining_markers:
        raise ValueError('文件仍有外贸版标记；请主人核对剩余内容，明确确认仅解除登记后加 --confirm-remaining-markers；不改文件')
    record.update(status='abandoned', abandoned_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                  abandoned_file_sha256=sha(data), markers_remain=markers_remain,
                  owner_confirmed_remaining_markers=bool(confirm_remaining_markers))
    if _read(target) != data:
        raise ValueError('原设置在回读后改变；停止解除登记')
    changes = {path: record}
    snapshots = {path: (before, stat.S_IMODE(path.stat().st_mode))}
    # 按引擎保留回显失效边界，后续换一个设置文件也不能复用旧回显。
    for engine in ('muse', 'grok', 'codex', 'claude', 'gemini'):
        reference = _reference(engine)
        if not reference.exists():
            continue
        saved = _json(reference)
        if saved.get('target') == record['target']:
            snapshots[reference] = (_read(reference), stat.S_IMODE(reference.stat().st_mode))
            saved['echo_invalidated_at'] = record['abandoned_at']
            changes[reference] = saved
    try:
        for entry, value in changes.items():
            _save(entry, value)
        if any(_json(entry) != value for entry, value in changes.items()) or _read(target) != data:
            raise ValueError('解除登记后核验失败')
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        for entry, (original, mode) in snapshots.items():
            _replace_bytes(entry, original, mode)
        if any(_read(entry) != original for entry, (original, _) in snapshots.items()):
            raise ValueError('解除登记失败，旧登记恢复未核实；未改设置文件') from exc
        raise ValueError('解除登记失败，已恢复旧登记；未改设置文件：' + str(exc)) from exc
    return {'status': 'ABANDONED', 'file_unchanged': True, 'markers_remain': markers_remain,
            'hint': '已仅解除托管登记，文件内容未改。重新显式读取独立规矩文件并提交读证；旧设置回显不再作为就绪依据。'}


def strip(target, authorize=False, complete_readback=True, abandon_record=False,
          confirm_remaining_markers=False):
    if not authorize or not complete_readback:
        raise ValueError('剥离需要主人明确授权和完整回读。' + FALLBACK)
    target = _path(target)
    data = _read(target)
    if abandon_record:
        return _abandon_record(target, data, confirm_remaining_markers)
    if confirm_remaining_markers:
        raise ValueError('--confirm-remaining-markers 只用于 --abandon-record')
    old, outside, block = _existing(target, data)
    if old is None:
        raise ValueError('没有有效托管块，不改设置')
    backup = _backup(target, data)
    if _read(target) != data:
        raise ValueError('原设置在备份后改变；停止写入')
    outside_changed = sha(outside) != old['outside_sha256']
    baseline = _backup(target, outside) if outside_changed else old['original_backup']
    def apply():
        _write(target, outside, stat.S_IMODE(target.stat().st_mode))
        old.update(status='stripped', latest_backup=backup, original_backup=baseline, outside_sha256=sha(outside))
        _save(_state(target), old)
        if _read(target) != outside or _json(_state(target)) != old:
            raise ValueError('剥离后核验失败')
        return {'status': 'STRIPPED', 'outside_unchanged': True, 'outside_changed': outside_changed,
                'backup': backup, 'hint': ('块外已变化，已保留；' if outside_changed else '') + FALLBACK}
    return _transaction(target, backup, [_state(target)], apply)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('generate', 'update', 'strip', 'verify'):
        sub = commands.add_parser(name)
        if name != 'generate':
            sub.add_argument('target')
            sub.add_argument('--incomplete-readback', action='store_true')
        if name in ('generate', 'update'):
            sub.add_argument('--content', default='os/muse/export/instructions.md')
            sub.add_argument('--redlines', default='os/muse/MUSE-CORE.md')
        if name in ('update', 'strip'):
            sub.add_argument('--authorize', action='store_true')
        if name == 'strip':
            sub.add_argument('--abandon-record', action='store_true', help='只解除托管登记，不修改设置文件')
            sub.add_argument('--confirm-remaining-markers', action='store_true', help='主人已明确确认保留剩余标记和内容，仅解除登记')
        if name == 'update':
            sub.add_argument('--engine', default='muse')
            sub.add_argument('--max-chars', type=int)
            sub.add_argument('--max-bytes', type=int)
    args = parser.parse_args()
    if args.command == 'generate':
        sys.stdout.buffer.write(generate(_read(args.content), _read(args.redlines)))
        return 0
    kwargs = dict(complete_readback=not args.incomplete_readback)
    if args.command == 'update':
        result = update(args.target, args.content, args.redlines, args.authorize, args.engine,
                        args.max_chars, args.max_bytes, **kwargs)
    elif args.command == 'strip':
        result = strip(args.target, args.authorize, abandon_record=args.abandon_record,
                       confirm_remaining_markers=args.confirm_remaining_markers, **kwargs)
    else:
        result = verify(args.target, **kwargs)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['status'] in ('VERIFIED', 'STRIPPED', 'ABANDONED') else 1


if __name__ == '__main__':
    sys.exit(main_guard(main))
