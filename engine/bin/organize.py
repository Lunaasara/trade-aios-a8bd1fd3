#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。扫描只出建议；确认后的 CSV 默认复制；撤销只移不删。"""
import sys
sys.dont_write_bytecode = True
import csv
import datetime as dt
import json
import shutil
from pathlib import Path
from customer import ChineseParser, parse_unit_args
from trade_common import unit_dir, unit_rel
from trade_common import ROOT, read_document, stamp, digest, inside, unique, copy_new, save_json, main_guard

DESTINATIONS = {'客户': 'trade/clients/原始资料', '产品': 'trade/company-profile/产品资料',
                '报价': 'trade/outputs/quotes/历史资料', '单证': 'trade/outputs/单证',
                '认证': 'trade/company-profile/认证资料', '课程资料': 'trade/knowledge/课程资料',
                '待定': 'trade/原始资料/待定'}
WORDS = {'客户': ('客户', 'buyer', 'customer', 'contact'), '产品': ('产品', '型号', 'product', 'catalog'),
         '报价': ('报价', 'quotation', 'price', 'quote'), '单证': ('发票', 'invoice', 'packing', '提单', '合同'),
         '认证': ('认证', 'certificate', '检测', 'test report'), '课程资料': ('课程', 'course', '培训', 'lesson')}
FIELDS = ['source', 'category', 'destination', 'reason', 'sha256', 'confirmed']


def destinations(unit='trade'):
    prefix = unit_rel(unit, ROOT)
    return {key: prefix + '/' + value.split('/', 1)[1] for key, value in DESTINATIONS.items()}

def scan(folder, unit='trade'):
    folder = Path(folder).expanduser().resolve()
    if not folder.is_dir():
        raise ValueError('旧文件夹不存在')
    rows = []
    for p in sorted(folder.rglob('*')):
        if not p.is_file() or p.is_symlink() or any(q.is_symlink() for q in p.parents):
            continue
        if p.name.startswith(('_归位建议-', '_归位日志-')):
            continue
        content, _, warning = read_document(p)
        head = '\n'.join(content.splitlines()[:30])
        if warning:
            print(f'{p.name}：{warning}')
        text = (str(p.relative_to(folder)) + '\n' + head).casefold()
        scores = {k: sum(text.count(w) for w in words) for k, words in WORDS.items()}
        cat = max(scores, key=scores.get) if max(scores.values()) else '待定'
        rows.append(dict(source=str(p), category=cat, destination=destinations(unit)[cat] + '/' + p.name,
                         reason='文件名与提取文本前30行关键词推测，待主人确认' + ('；' + warning if warning else ''), sha256=digest(p), confirmed='no'))
    out = inside(unit_rel(unit, ROOT) + '/原始资料/_归位建议-' + stamp() + '.csv', unit_dir(unit, ROOT))
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('x', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    print(f'扫描 {len(rows)} 个文件；未移动源文件\n{out}')
    return out


def apply(csvfile, move=False, local_only=False, unit='trade'):
    from adapt_config import scan_path
    if '_待确认隔离' in Path(csvfile).resolve().parts:
        raise ValueError('隔离区清单不得直接归位，请先移出经确认的干净批次')
    with Path(csvfile).open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    plans = []
    seen = set()
    for row in rows:
        if row.get('confirmed', '').strip().lower() not in {'yes', 'true', '1', '是', '已确认'}:
            continue
        source = Path(row['source']).expanduser()
        if '_待确认隔离' in source.parts or '_待确认隔离' in source.resolve().parts:
            raise ValueError('隔离区文件不得直接归位')
        if not source.is_absolute() or not source.is_file() or source.is_symlink() or any(p.is_symlink() for p in source.parents):
            raise ValueError('源文件不存在或经过链接：' + str(source))
        if row['category'] not in DESTINATIONS or digest(source) != row['sha256']:
            raise ValueError('分类无效或扫描后源文件改变，请重新扫描：' + str(source))
        dest = inside(row['destination'], unit_dir(unit, ROOT))
        if '_待确认隔离' in dest.parts:
            raise ValueError('归位目标不得为隔离区')
        restricted = row['category'] in ('报价', '单证')
        if restricted:
            base = (ROOT / destinations(unit)[row['category']]).resolve()
            if not local_only or base not in dest.parents:
                raise ValueError('报价/单证仅可在主人确认后加 --local-only 写入指定本地专用目录')
        elif scan_path(source):
            raise ValueError('资料扫描未通过，不得归位或提炼')
        if source.resolve() == dest or source.resolve() in seen:
            raise ValueError('重复源或源目标相同')
        seen.add(source.resolve()); plans.append((source, dest, row['sha256'], restricted))
    log = inside(unit_rel(unit, ROOT) + '/原始资料/_归位日志-' + stamp() + '.json', unit_dir(unit, ROOT))
    record = {'version': 1, 'unit': unit, 'mode': 'move' if move else 'copy', 'created': stamp(), 'entries': []}
    save_json(log, record)
    for src, dest, sha, restricted in plans:
        # Journal intent before any mutation; recover a partial operation with undo.
        dst = unique(dest)
        entry = {'source': str(src), 'source_authority': '主人原件正本', 'read_at': dt.datetime.now(dt.timezone.utc).isoformat(), 'destination': str(dst), 'sha256': sha, 'status': 'planned', 'scope': '本地专用、不进镜像/知识库/卡片' if restricted else '扫描已通过'}
        record['entries'].append(entry); save_json(log, record)
        dst = copy_new(src, dst)
        if digest(dst) != sha or digest(src) != sha:
            entry['status'] = 'source_changed'; save_json(log, record)
            raise ValueError('复制期间原件发生变化，停止归位；原件不覆盖，副本待核对')
        entry['destination'] = str(dst); entry['status'] = 'copied'; save_json(log, record)
        if move:
            # Only remove source via a move after verified copy; no user file is deleted.
            hold = unique(inside(unit_rel(unit, ROOT) + '/原始资料/_移动保全/' + log.stem + '/' + src.name, unit_dir(unit, ROOT)))
            hold.parent.mkdir(parents=True, exist_ok=True)
            entry['hold'] = str(hold); save_json(log, record)
            shutil.move(str(src), str(hold))
            entry['status'] = 'moved'; save_json(log, record)
    print(f'已{"移动" if move else "复制"} {len(plans)} 个文件\n{log}')
    return log


def undo(logfile, unit='trade'):
    log = inside(logfile, unit_dir(unit, ROOT) / '原始资料')
    data = json.loads(log.read_text(encoding='utf-8'))
    if data.get('unit', 'trade') != unit: raise ValueError('归位日志属于其他业务部')
    for e in reversed(data['entries']):
        if e.get('status') == 'undone':
            continue
        dst = inside(e['destination'], unit_dir(unit, ROOT))
        if dst.exists():
            if digest(dst) != e['sha256']:
                raise ValueError('归位后目标被修改，拒绝撤销：' + str(dst))
            if data['mode'] == 'move' and not Path(e['source']).exists():
                src = Path(e['source'])
                if any(p.is_symlink() for p in (src, *src.parents)):
                    raise ValueError('原路径经过链接，拒绝撤销')
                src.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(dst), str(src))
                e['restored'] = str(src)
            else:
                archive = unique(inside(unit_rel(unit, ROOT) + '/原始资料/_撤销/' + log.stem + '/' + dst.name, unit_dir(unit, ROOT)))
                archive.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(dst), str(archive)); e['archive'] = str(archive)
        if data['mode'] == 'move' and not Path(e['source']).exists() and e.get('hold'):
            hold = inside(e['hold'], unit_dir(unit, ROOT) / '原始资料/_移动保全')
            if hold.exists() and digest(hold) == e['sha256']:
                copy_new(hold, Path(e['source']))
        e['status'] = 'undone'; save_json(log, data)
    print('已撤销；副本移入 _撤销，移动保全副本保留；没有删除文件')


def main():
    p = ChineseParser(description=__doc__); sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('scan').add_argument('folder')
    a = sub.add_parser('apply'); a.add_argument('csv'); a.add_argument('--move', action='store_true'); a.add_argument('--local-only', action='store_true', help='主人已确认报价/单证只在本地保留')
    sub.add_parser('undo').add_argument('log')
    a = parse_unit_args(p)
    unit = a.unit
    if a.cmd == 'scan': scan(a.folder, unit=unit)
    elif a.cmd == 'apply': apply(a.csv, a.move, a.local_only, unit=unit)
    else: undo(a.log, unit=unit)

if __name__ == '__main__': sys.exit(main_guard(main))
