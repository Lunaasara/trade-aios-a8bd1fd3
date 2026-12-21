#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。总经办下可选业务部；只新建目录，不删除用户资料。"""
import argparse
import csv
import copy
import json
import re
import shutil
import sys
from contextlib import contextmanager
from pathlib import Path
from trade_common import (ROOT, unit_registry, unit_dir, resolve_unit, price_paths,
                          save_json, stamp, digest, main_guard, _unit_path, _clue_terms)


@contextmanager
def registry_lock(root):
    import fcntl
    p = _unit_path('os/state/unit-registry.lock', root)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)


def refresh_system_map(root=ROOT):
    """只刷新业务部清单托管段，地图其余文字逐字保留；坏标记只留候选。"""
    import hashlib
    root = Path(root)
    path = _unit_path('系统地图.md', root)
    begin, end = '<!-- UNIT-MAP:BEGIN -->', '<!-- UNIT-MAP:END -->'
    rows = []
    for row in unit_registry(root)['units']:
        name = str(row['name']).replace('|', '／').replace('\n', ' ')
        rows.append(f"| `{row['id']}` | {name} | `{row['dir']}` | {row.get('status', 'active')} |")
    block = begin + '\n## 业务部清单\n\n| 代号 | 名称 | 目录 | 状态 |\n|---|---|---|---|\n' + '\n'.join(rows) + '\n' + end
    previous = path.read_text(encoding='utf-8') if path.exists() else ''
    counts = previous.count(begin), previous.count(end)
    if counts == (1, 1) and previous.index(begin) < previous.index(end):
        start, finish = previous.index(begin), previous.index(end) + len(end)
        content = previous[:start] + block + previous[finish:]
    else:
        candidate = _unit_path('os/state/units-map-candidate-' + re.sub(r'[^0-9]', '', stamp()) + '.md', root)
        candidate.parent.mkdir(parents=True, exist_ok=True)
        with candidate.open('x', encoding='utf-8') as stream:
            stream.write(block + '\n')
        print('系统地图无托管段或标记异常，原图保留；业务部清单候选：' + str(candidate))
        return candidate
    ledger = _unit_path('os/.installed-hashes.json', root)
    hashes = json.loads(ledger.read_text(encoding='utf-8')) if ledger.exists() else {}
    managed = hashes.get('系统地图.md') == hashlib.sha256(previous.encode('utf-8')).hexdigest()
    if content != previous:
        path.write_text(content, encoding='utf-8')
    if managed:
        hashes['系统地图.md'] = hashlib.sha256(content.encode('utf-8')).hexdigest()
        save_json(ledger, hashes)


def upgrade_ready(root=ROOT):
    root = Path(root)
    path = _unit_path('os/answers.json', root)
    answers = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    sync_path = _unit_path('os/state/SYNC-STATUS.json', root)
    sync = json.loads(sync_path.read_text()) if sync_path.exists() else {}
    engines = [e for e in re.split(r'[,，、\s]+', answers.get('engines', '')) if e]
    if (sync.get('authority') in ('cloud-trial', 'cloud-copy')
            or (answers.get('muse_role', 'auto') == 'auto' and engines == ['muse'])
            or answers.get('cloud_only') is True or answers.get('local_canonical') is False
            or answers.get('muse_role') == 'cloud-only'
            or answers.get('deployment') in ('cloud-only', 'cloud_only')
            or answers.get('instance_mode') in ('cloud-only', 'cloud_only')):
        raise ValueError('纯云端实例不支持新增业务部；先用标签区分产品线，多业务部需要电脑和本地正本')
    if not (root / 'os/bin').is_dir() or not (root / 'trade').is_dir():
        raise ValueError('没有可用本地正本；纯云端请先用产品线标签')
    for rel in ('os/state/upgrade-in-progress.json', 'os/state/upgrade-interrupted.json',
                'os/upgrade-in-progress.json', 'os/state/unit-add-in-progress.json'):
        if _unit_path(rel, root).exists():
            raise ValueError('升级或新增业务部中断未处理：' + rel)
    pending = _unit_path('os/pending-merges.json', root)
    if pending.exists():
        entries = json.loads(pending.read_text(encoding='utf-8'))
        if not isinstance(entries, list):
            raise ValueError('pending-merges 登记表损坏，先处理升级')
        # 0.3.2 默认零写入设置产生的是可选候选，不是文件升级冲突。
        unresolved = [e for e in entries if e.get('kind') != 'settings-candidate']
        if unresolved:
            raise ValueError('pending-merges 尚有未合并更新，先逐份处理后再新增业务部')
    pending_md = _unit_path('os/pending-merges.md', root)
    if pending_md.exists() and '- [ ] 【重配核对】' in pending_md.read_text(encoding='utf-8'):
        raise ValueError('流程卡与配置尚未完成重配核对')
    # 用户客户卡、原始资料等不属于安装冲突；只检查 os 与账本明确受管文件的候选。
    for path in _unit_path('os', root).rglob('*.new'):
        if path.is_file() or path.is_symlink():
            raise ValueError('存在未合并 .new：' + str(path.relative_to(root)))
    hashes_path = _unit_path('os/.installed-hashes.json', root)
    if hashes_path.exists():
        hashes = json.loads(hashes_path.read_text(encoding='utf-8'))
        if not isinstance(hashes, dict):
            raise ValueError('升级账本格式错误')
        for rel, expected in hashes.items():
            candidate = _unit_path(rel + '.new', root)
            if candidate.exists() or candidate.is_symlink():
                raise ValueError('存在未合并 .new：' + str(candidate.relative_to(root)))
            if rel.startswith('os/skills/'):
                path = _unit_path(rel, root)
                if not path.is_file() or digest(path) != expected:
                    raise ValueError('自定义技能与受管技能冲突：' + rel + '；先完成合并或覆盖层处置')
    return answers


def add(ident, name, products='', markets='', root=ROOT):
    root = Path(root)
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', ident or '') or ident == 'trade':
        raise ValueError('代号仅小写字母、数字、短横线；trade 已保留')
    if not name.strip() or any(c in name for c in '\r\n\0'):
        raise ValueError('名称必须为非空单行文字')
    with registry_lock(root):
        answers = upgrade_ready(root)
        registry = unit_registry(root)
        if ident in {r['id'] for r in registry['units']}:
            raise ValueError('业务部已登记，不覆盖：' + ident)
        target = _unit_path('units/' + ident, root)
        if target.exists():
            raise ValueError('目录已经存在，不覆盖：' + str(target))
        template = _unit_path('os/templates/unit', root)
        if not template.is_dir():
            raise ValueError('缺少新版业务部模板，请先完成升级')
        for source in template.rglob('*'):
            if source.is_symlink():
                raise ValueError('业务部模板不得含符号链接')
        # 在创建目录前保留两份登记的前后状态；目录创建后记录身份，才允许 repair 清理。
        row = {'id': ident, 'name': name.strip(), 'dir': 'units/' + ident,
               'status': 'active', 'products': _clue_terms(products),
               'markets': _clue_terms(markets), 'created_at': stamp()}
        before_registry = copy.deepcopy(registry)
        before_answers = copy.deepcopy(answers)
        registry['units'].append(row)
        configured = dict(answers.get('unit_price_files', {}))
        configured.setdefault('trade', answers.get('price_file', 'trade/company-profile/price-tiers.md'))
        configured[ident] = 'units/' + ident + '/company-profile/price-tiers.md'
        answers['unit_price_files'] = configured
        required_dirs = ('clients', 'company-profile', 'campaigns', 'outputs/quotes',
                         'outputs/contracts', 'outputs/pi', '原始资料', 'knowledge')
        files = {p.relative_to(template).as_posix(): digest(p)
                 for p in template.rglob('*') if p.is_file()}
        dirs = {p.relative_to(template).as_posix() for p in template.rglob('*') if p.is_dir()}
        for rel in required_dirs:
            dirs.update(str(p) for p in (Path(rel), *Path(rel).parents) if str(p) != '.')
        marker = _unit_path('os/state/unit-add-in-progress.json', root)
        transaction = {'version': 2, 'unit': ident, 'started_at': stamp(),
                       'directory': 'units/' + ident, 'target_absent_before': True,
                       'registry_existed': (root / 'os/config/units.json').exists(),
                       'answers_existed': (root / 'os/answers.json').exists(),
                       'before_registry': before_registry, 'after_registry': registry,
                       'before_answers': before_answers, 'after_answers': answers,
                       'template_files': files, 'template_dirs': sorted(dirs)}
        save_json(marker, transaction)
        target.mkdir(parents=True)
        stat = target.stat()
        transaction['directory_identity'] = [stat.st_dev, stat.st_ino]
        save_json(marker, transaction)
        shutil.copytree(template, target, dirs_exist_ok=True)
        for rel in required_dirs:
            (target / rel).mkdir(parents=True, exist_ok=True)
        save_json(root / 'os/config/units.json', registry)
        save_json(root / 'os/answers.json', answers)
        price_paths(root)
        map_candidate = refresh_system_map(root)
        marker.unlink()  # 只移除本命令自己的运行标志。
    print('已新增业务部：' + ident + '（' + name.strip() + '）')
    if map_candidate is not None:
        print('系统地图仅生成候选稿，尚未合入原图；候选稿路径：' + str(map_candidate))
    print('下一步：用 --unit ' + ident + ' 打开本部配置，确认产品、市场与流程；只补待确认事实，不填写价格数字。')
    print('客户资料复制到 ' + row['dir'] + '/原始资料/；公司知识库仍在 trade/knowledge/。')
    return row


def repair(root=ROOT):
    """核对本次 add 的事务证据；未知标志/并发编辑一律保留，绝不猜测删除。"""
    root = Path(root)
    with registry_lock(root):
        marker = _unit_path('os/state/unit-add-in-progress.json', root)
        if not marker.exists():
            print('没有待修复的业务部新增中断')
            return
        tx = json.loads(marker.read_text(encoding='utf-8'))
        ident = tx.get('unit') if isinstance(tx, dict) else None
        needed = ('before_registry', 'after_registry', 'before_answers', 'after_answers',
                  'template_files', 'template_dirs', 'registry_existed', 'answers_existed')
        if (not isinstance(tx, dict) or tx.get('version') != 2
                or tx.get('target_absent_before') is not True
                or not isinstance(ident, str) or ident == 'trade'
                or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', ident)
                or tx.get('directory') != 'units/' + ident
                or any(k not in tx for k in needed)):
            raise ValueError('中断标志缺少可核对的本次新建证据；目录、登记与标志全部保留，需人工核对')
        target = _unit_path(tx['directory'], root)
        reg_path = _unit_path('os/config/units.json', root)
        answers_path = _unit_path('os/answers.json', root)
        # 恢复仅接受这次事务记录的前/后两种状态；不吞掉中断后任何人补写的内容。
        for path, key, existed in ((reg_path, 'registry', tx['registry_existed']),
                                   (answers_path, 'answers', tx['answers_existed'])):
            if path.exists():
                current = json.loads(path.read_text(encoding='utf-8'))
                if current not in (tx['before_' + key], tx['after_' + key]):
                    raise ValueError('中断后登记或配置已有其他修改，全部保留：' + str(path))
            elif existed:
                raise ValueError('中断前已存在的登记或配置现已缺失，全部保留：' + str(path))
        files, dirs = tx['template_files'], tx['template_dirs']
        if not isinstance(files, dict) or not isinstance(dirs, list):
            raise ValueError('中断模板证据损坏，全部保留')
        # 路径只来自本次模板清单；即使标志损坏也不能越过新部目录。
        for rel in [*files, *dirs]:
            if not isinstance(rel, str) or not rel or rel == '.' or Path(rel).is_absolute() or '..' in Path(rel).parts:
                raise ValueError('中断模板路径证据非法，全部保留')
        safe_to_remove = True
        complete = False
        if target.exists():
            stat = target.stat()
            if not target.is_dir() or tx.get('directory_identity') != [stat.st_dev, stat.st_ino]:
                raise ValueError('新部目录身份无法核对，目录与中断标志保留：' + str(target))
            entries = list(target.rglob('*'))
            for path in entries:
                rel = path.relative_to(target).as_posix()
                if (path.is_symlink() or (path.is_dir() and rel not in dirs)
                        or (path.is_file() and (rel not in files or digest(path) != files[rel]))
                        or not (path.is_dir() or path.is_file())):
                    safe_to_remove = False
            complete = all((target / rel).is_file() and not (target / rel).is_symlink() for rel in files)
            complete = complete and all((target / rel).is_dir() and not (target / rel).is_symlink() for rel in dirs)
            # 包含符号链接时连登记都不续写，防止将不安全目录接入业务工具。
            if any(path.is_symlink() for path in entries):
                raise ValueError('新部目录含符号链接，目录、登记与中断标志保留：' + str(target))
        if safe_to_remove:
            # 先撤回价目，再撤回登记，最后删目录；中途再次退出仍能凭同一标志继续。
            for path, key, existed in ((answers_path, 'answers', tx['answers_existed']),
                                       (reg_path, 'registry', tx['registry_existed'])):
                if existed:
                    save_json(path, tx['before_' + key])
                elif path.exists():
                    path.unlink()
            if target.exists():
                # 不用递归删除：逐项复核哈希，最后只 rmdir 空目录；新出现的用户文件也会保留。
                for path in sorted(target.rglob('*'), key=lambda p: len(p.parts), reverse=True):
                    rel = path.relative_to(target).as_posix()
                    if path.is_symlink():
                        raise ValueError('清理时发现新符号链接，保留目录与标志：' + str(path))
                    if path.is_file():
                        if rel not in files or digest(path) != files[rel]:
                            raise ValueError('清理时发现非模板内容，保留目录与标志：' + str(path))
                        path.unlink()
                    elif path.is_dir() and rel in dirs:
                        path.rmdir()
                    else:
                        raise ValueError('清理时发现未知内容，保留目录与标志：' + str(path))
                target.rmdir()
            refresh_system_map(root)
            marker.unlink()
            print('已回滚中断新增：' + ident + '；仅清理本次新建的空/纯模板目录，两份登记已恢复')
        elif complete:
            # 用户已开始使用，保留全部内容并补齐这次登记，不把用户目录变成失联目录。
            save_json(reg_path, tx['after_registry'])
            save_json(answers_path, tx['after_answers'])
            price_paths(root)
            refresh_system_map(root)
            marker.unlink()
            print('检测到新增或修改资料，全部保留；已补齐本次业务部登记：' + ident)
        else:
            raise ValueError('新部含非模板内容且模板尚不完整；目录、登记与中断标志全部保留，需人工核对：' + str(target))


def change(ident, name=None, archive=False, root=ROOT):
    with registry_lock(root):
        directory = unit_dir(ident, root, allow_archived=True)
        if archive and ident == 'trade':
            raise ValueError('不能停用缺省主业务部 trade')
        if name is not None and (not name.strip() or any(c in name for c in '\r\n\0')):
            raise ValueError('名称必须为非空单行文字')
        data = unit_registry(root)
        row = next(r for r in data['units'] if r['id'] == ident)
        if name is not None: row['name'] = name.strip()
        if archive: row['status'] = 'archived'
        registry_path = _unit_path('os/config/units.json', root)
        if not registry_path.exists() and ident == 'trade':
            answers_path = _unit_path('os/answers.json', root)
            answers = json.loads(answers_path.read_text(encoding='utf-8')) if answers_path.exists() else {}
            answers['default_unit_name'] = row['name']
            save_json(answers_path, answers)
        else:
            save_json(registry_path, data)
        refresh_system_map(root)
        print(('已停用，目录保留：' if archive else '已改显示名称，目录不变：') + str(directory))


def lookup(query, root=ROOT):
    """管理视图只返回有无/部/最后互动，不回传卡正文、价格、条款。"""
    if not query.strip(): raise ValueError('客户查询不能为空')
    needle = query.casefold()
    results = []
    for row in unit_registry(root)['units']:
        clients = unit_dir(row['id'], root, allow_archived=True) / 'clients'
        dates = []; found = False
        for path in clients.glob('*.md'):
            if path.is_symlink(): continue
            text = path.read_text(encoding='utf-8')
            if not text.startswith('---\n'): continue
            header = text[4:].split('\n---', 1)[0]
            fields = dict(line.split(':', 1) for line in header.splitlines() if ':' in line)
            if any(needle in fields.get(k, '').casefold() for k in ('name', 'domain')):
                found = True
                date = fields.get('last_touch', '').strip()
                if re.fullmatch(r'\d{4}-\d{2}-\d{2}', date): dates.append(date)
        table = clients / '客户总表.csv'
        if table.is_file() and not table.is_symlink():
            with table.open(encoding='utf-8-sig', newline='') as stream:
                for record in csv.DictReader(stream):
                    names = ('account_name', '公司 account_name', '公司', 'website', '官网 website', '官网')
                    if any(needle in str(record.get(k, '')).casefold() for k in names):
                        found = True
                        for key in ('last_meaningful_touch', '最近有效互动 last_meaningful_touch', '最近有效互动'):
                            date = record.get(key, '')
                            if re.fullmatch(r'\d{4}-\d{2}-\d{2}', date): dates.append(date)
        results.append({'unit': row['id'], 'exists': found, 'last_touch': max(dates, default='')})
    return results


def check(root=ROOT):
    data = unit_registry(root)
    known = {r['dir'] for r in data['units']}
    folder = _unit_path('units', root)
    if folder.exists():
        for path in folder.iterdir():
            if path.is_symlink() or (path.is_dir() and 'units/' + path.name not in known):
                raise ValueError('未登记或非法业务部目录：' + path.name)
    for row in data['units']:
        if not unit_dir(row['id'], root, allow_archived=True).is_dir():
            raise ValueError('业务部目录缺失：' + row['id'])
    price_paths(root)
    if _unit_path('os/state/unit-add-in-progress.json', root).exists():
        raise ValueError('业务部新增中断，需核对两份登记')
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('list'); sub.add_parser('check'); sub.add_parser('repair')
    p = sub.add_parser('add'); p.add_argument('id'); p.add_argument('--name', required=True)
    p.add_argument('--products', default=''); p.add_argument('--markets', default='')
    for name in ('path', 'archive'):
        p = sub.add_parser(name); p.add_argument('id')
    p = sub.add_parser('rename'); p.add_argument('id'); p.add_argument('--name', required=True)
    p = sub.add_parser('which'); p.add_argument('text'); p.add_argument('--unit')
    p = sub.add_parser('lookup'); p.add_argument('query')
    a = parser.parse_args(argv)
    if a.command == 'add': add(a.id, a.name, a.products, a.markets)
    elif a.command == 'repair': repair()
    elif a.command == 'path': print(unit_dir(a.id))
    elif a.command == 'which': print(resolve_unit(a.unit, a.text))
    elif a.command == 'lookup': print(json.dumps(lookup(a.query), ensure_ascii=False, indent=2))
    elif a.command == 'rename': change(a.id, name=a.name)
    elif a.command == 'archive': change(a.id, archive=True)
    elif a.command == 'check': check(); print('登记表、目录与价目路径检查通过')
    else: print(json.dumps(unit_registry(), ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main_guard(main))
