#!/usr/bin/env python3
"""读者：两者。投递不等于写入；accept 后有复制校验和回执才算入库。"""
import sys
sys.dont_write_bytecode = True
import json
from pathlib import Path
from customer import ChineseParser
from trade_common import ROOT, stamp, safe_name, inside, copy_new, digest, save_json, main_guard

BASE = ROOT / 'os/inbox'


def item(ident):
    safe_name(ident)
    path = inside(BASE / 'pending' / ident, BASE / 'pending')
    data = json.loads((path / 'meta.json').read_text(encoding='utf-8'))
    if data['status'] != 'pending': raise ValueError('此条已处理：' + data['status'])
    return path, data


def main():
    p = ChineseParser(description=__doc__); sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('add'); a.add_argument('--source', required=True)
    g = a.add_mutually_exclusive_group(required=True); g.add_argument('--text'); g.add_argument('--file')
    sub.add_parser('list')
    a = sub.add_parser('accept'); a.add_argument('id'); a.add_argument('--to', required=True)
    a = sub.add_parser('reject'); a.add_argument('id'); a.add_argument('reason')
    a = p.parse_args()
    if a.cmd == 'add':
        if not a.source.strip(): raise ValueError('来源不能为空')
        ident = stamp(); folder = inside(BASE / 'pending' / ident, BASE)
        folder.mkdir(parents=True)
        if a.file:
            src = Path(a.file).expanduser()
            if not src.is_file(): raise ValueError('只接受普通文件')
            payload = copy_new(src, folder / ('payload' + src.suffix))
            original = src.name
        else:
            if not a.text.strip(): raise ValueError('内容不能为空')
            payload = folder / 'payload.md'; payload.write_text(a.text, encoding='utf-8'); original = '结论.md'
        save_json(folder / 'meta.json', {'id': ident, 'source': a.source, 'time': stamp(), 'status': 'pending',
                                       'payload': payload.name, 'original_name': original, 'sha256': digest(payload)})
        print('已投递，尚未入库：' + ident)
    elif a.cmd == 'list':
        count = 0
        for path in sorted((BASE / 'pending').glob('*/meta.json')):
            d = json.loads(path.read_text(encoding='utf-8'))
            if d['status'] == 'pending':
                count += 1; print(f"{d['id']} | {d['source']} | {d['time']} | {d['original_name']}")
        print(f'待处理 {count} 项')
    else:
        folder, d = item(a.id)
        receipt = {'id': a.id, 'source': d['source'], 'time': stamp(), 'action': a.cmd}
        if a.cmd == 'accept':
            payload = inside(folder / d['payload'], folder)
            if digest(payload) != d['sha256']: raise ValueError('投递后内容改变，拒绝入库')
            dest = inside(a.to)
            if BASE.resolve() == dest or BASE.resolve() in dest.parents: raise ValueError('入库目标不能仍是收件门')
            if dest.is_dir(): dest = dest / safe_name(d['original_name'])
            dst = copy_new(payload, dest)
            receipt.update(target=str(dst.relative_to(ROOT)), sha256=digest(dst))
        else:
            if not a.reason.strip(): raise ValueError('拒绝理由不能为空')
            receipt['reason'] = a.reason
        save_json(BASE / 'receipts' / (a.id + '.json'), receipt)
        d['status'] = 'accepted' if a.cmd == 'accept' else 'rejected'; save_json(folder / 'meta.json', d)
        print(json.dumps(receipt, ensure_ascii=False))

if __name__ == '__main__': sys.exit(main_guard(main))
