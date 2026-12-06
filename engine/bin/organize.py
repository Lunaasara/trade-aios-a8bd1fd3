#!/usr/bin/env python3
"""读者：两者。扫描只出建议；确认后的 CSV 默认复制；撤销只移不删。"""
import sys
sys.dont_write_bytecode = True
import csv
import itertools
import json
import shutil
from pathlib import Path
from customer import ChineseParser
from trade_common import ROOT, TEXT_SUFFIXES, stamp, digest, inside, unique, copy_new, save_json, main_guard

DESTINATIONS = {'客户': 'trade/clients/原始资料', '产品': 'trade/company-profile/产品资料',
                '报价': 'trade/outputs/quotes/历史资料', '单证': 'trade/outputs/单证',
                '认证': 'trade/company-profile/认证资料', '课程资料': 'trade/knowledge/课程资料',
                '待定': 'trade/原始资料/待定'}
WORDS = {'客户': ('客户', 'buyer', 'customer', 'contact'), '产品': ('产品', '型号', 'product', 'catalog'),
         '报价': ('报价', 'quotation', 'price', 'quote'), '单证': ('发票', 'invoice', 'packing', '提单', '合同'),
         '认证': ('认证', 'certificate', '检测', 'test report'), '课程资料': ('课程', 'course', '培训', 'lesson')}
FIELDS = ['source', 'category', 'destination', 'reason', 'sha256', 'confirmed']


def scan(folder):
    folder = Path(folder).expanduser().resolve()
    if not folder.is_dir():
        raise ValueError('旧文件夹不存在')
    rows = []
    for p in sorted(folder.rglob('*')):
        if not p.is_file() or p.is_symlink() or any(q.is_symlink() for q in p.parents):
            continue
        if p.name.startswith(('_归位建议-', '_归位日志-')):
            continue
        head = ''
        # Also inspect extensionless UTF-8 text; never treat binary payload as text.
        with p.open('rb') as f:
            sample = f.read(4096)
        try:
            sample.decode('utf-8-sig')
            is_text = b'\0' not in sample
        except UnicodeDecodeError:
            is_text = False
        if is_text or p.suffix.lower() in TEXT_SUFFIXES:
            with p.open(encoding='utf-8', errors='replace') as f:
                head = ''.join(itertools.islice(f, 30))
        text = (str(p.relative_to(folder)) + '\n' + head).casefold()
        scores = {k: sum(text.count(w) for w in words) for k, words in WORDS.items()}
        cat = max(scores, key=scores.get) if max(scores.values()) else '待定'
        rows.append(dict(source=str(p), category=cat, destination=DESTINATIONS[cat] + '/' + p.name,
                         reason='文件名与文本前30行关键词推测，待主人确认', sha256=digest(p), confirmed='no'))
    out = inside('trade/原始资料/_归位建议-' + stamp() + '.csv', ROOT / 'trade')
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('x', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    print(f'扫描 {len(rows)} 个文件；未移动源文件\n{out}')
    return out


def apply(csvfile, move=False):
    with Path(csvfile).open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    plans = []
    seen = set()
    for row in rows:
        if row.get('confirmed', '').strip().lower() not in {'yes', 'true', '1', '是', '已确认'}:
            continue
        source = Path(row['source']).expanduser()
        if not source.is_absolute() or not source.is_file() or source.is_symlink() or any(p.is_symlink() for p in source.parents):
            raise ValueError('源文件不存在或经过链接：' + str(source))
        if row['category'] not in DESTINATIONS or digest(source) != row['sha256']:
            raise ValueError('分类无效或扫描后源文件改变，请重新扫描：' + str(source))
        dest = inside(row['destination'], ROOT / 'trade')
        if source.resolve() == dest or source.resolve() in seen:
            raise ValueError('重复源或源目标相同')
        seen.add(source.resolve()); plans.append((source, dest, row['sha256']))
    log = inside('trade/原始资料/_归位日志-' + stamp() + '.json', ROOT / 'trade')
    record = {'version': 1, 'mode': 'move' if move else 'copy', 'created': stamp(), 'entries': []}
    save_json(log, record)
    for src, dest, sha in plans:
        # Journal intent before any mutation; recover a partial operation with undo.
        dst = unique(dest)
        entry = {'source': str(src), 'destination': str(dst), 'sha256': sha, 'status': 'planned'}
        record['entries'].append(entry); save_json(log, record)
        dst = copy_new(src, dst)
        entry['destination'] = str(dst); entry['status'] = 'copied'; save_json(log, record)
        if move:
            # Only remove source via a move after verified copy; no user file is deleted.
            hold = unique(inside('trade/原始资料/_移动保全/' + log.stem + '/' + src.name, ROOT / 'trade'))
            hold.parent.mkdir(parents=True, exist_ok=True)
            entry['hold'] = str(hold); save_json(log, record)
            shutil.move(str(src), str(hold))
            entry['status'] = 'moved'; save_json(log, record)
    print(f'已{"移动" if move else "复制"} {len(plans)} 个文件\n{log}')
    return log


def undo(logfile):
    log = inside(logfile, ROOT / 'trade/原始资料')
    data = json.loads(log.read_text(encoding='utf-8'))
    for e in reversed(data['entries']):
        if e.get('status') == 'undone':
            continue
        dst = inside(e['destination'], ROOT / 'trade')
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
                archive = unique(inside('trade/原始资料/_撤销/' + log.stem + '/' + dst.name, ROOT / 'trade'))
                archive.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(dst), str(archive)); e['archive'] = str(archive)
        if data['mode'] == 'move' and not Path(e['source']).exists() and e.get('hold'):
            hold = inside(e['hold'], ROOT / 'trade/原始资料/_移动保全')
            if hold.exists() and digest(hold) == e['sha256']:
                copy_new(hold, Path(e['source']))
        e['status'] = 'undone'; save_json(log, data)
    print('已撤销；副本移入 _撤销，移动保全副本保留；没有删除文件')


def main():
    p = ChineseParser(description=__doc__); sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('scan').add_argument('folder')
    a = sub.add_parser('apply'); a.add_argument('csv'); a.add_argument('--move', action='store_true')
    sub.add_parser('undo').add_argument('log')
    a = p.parse_args()
    if a.cmd == 'scan': scan(a.folder)
    elif a.cmd == 'apply': apply(a.csv, a.move)
    else: undo(a.log)

if __name__ == '__main__': sys.exit(main_guard(main))
