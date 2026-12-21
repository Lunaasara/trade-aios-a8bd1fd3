#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。投递不等于写入；accept 后有复制校验和回执才算入库。"""
import sys
sys.dont_write_bytecode = True
import json
import shutil
from pathlib import Path
from customer import ChineseParser, parse_unit_args
from trade_common import unit_dir, unit_rel, unit_state_dir, unit_registry
from trade_common import ROOT, stamp, safe_name, inside, copy_new, digest, save_json, main_guard, unique

BASE = ROOT / 'os/inbox'


def item(ident, unit='trade'):
    safe_name(ident)
    path = inside(BASE / 'pending' / ident, BASE / 'pending')
    data = json.loads((path / 'meta.json').read_text(encoding='utf-8'))
    unit_dir(unit, ROOT)
    if data.get('unit', 'trade') != unit: raise ValueError('收件属于其他业务部，拒绝跨部收编')
    return path, data


def main():
    p = ChineseParser(description=__doc__); sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('add'); a.add_argument('--source', required=True)
    g = a.add_mutually_exclusive_group(required=True); g.add_argument('--text'); g.add_argument('--file')
    a.add_argument('--delegation-id');a.add_argument('--review-receipt');a.add_argument('--review-draft')
    sub.add_parser('list')
    a = sub.add_parser('accept'); a.add_argument('id'); a.add_argument('--to', required=True); a.add_argument('--decision', help='主表中主人确认的决定编号')
    a = sub.add_parser('reject'); a.add_argument('id'); a.add_argument('reason')
    a = parse_unit_args(p, write=lambda a: a.cmd != "list")
    unit = a.unit
    if a.cmd == 'add':
        if not a.source.strip(): raise ValueError('来源不能为空')
        ident = stamp()
        if a.delegation_id:
            import re
            if not re.fullmatch(r'delegate-[a-f0-9]{32}',a.delegation_id):raise ValueError('委派单号非法')
            task=json.loads(inside(unit_state_dir(unit, ROOT)/'delegations'/(a.delegation_id+'.json')).read_text())
            if task.get('unit', 'trade') != unit: raise ValueError('委派单与当前业务部不一致')
            folder=inside(task['return_to'],BASE/'pending');ident=folder.name
        else:folder = inside(BASE / 'pending' / ident, BASE)
        folder.mkdir(parents=True)
        if a.file:
            src = Path(a.file).expanduser()
            if not src.is_file(): raise ValueError('只接受普通文件')
            payload = copy_new(src, folder / ('payload' + src.suffix))
            original = src.name
        else:
            if not a.text.strip(): raise ValueError('内容不能为空')
            payload = folder / 'payload.md'; payload.write_text(a.text, encoding='utf-8'); original = '结论.md'
        save_json(folder / 'meta.json', {'id': ident, 'unit': unit, 'source': a.source, 'time': stamp(), 'status': 'pending',
                                       'payload': payload.name, 'original_name': original, 'sha256': digest(payload),
                                       'type':'delegation-return' if a.delegation_id else 'item','delegation_id':a.delegation_id,
                                       'review_receipt':a.review_receipt,'review_draft':a.review_draft})
        print('已投递，尚未入库：' + ident)
    elif a.cmd == 'list':
        count = 0
        for path in sorted((BASE / 'pending').glob('*/meta.json')):
            d = json.loads(path.read_text(encoding='utf-8'))
            if d.get('unit', 'trade') == unit and d['status'] in ('pending', 'processing'):
                count += 1; print(f"{d['id']} | {d['source']} | {d['time']} | {d['original_name']}")
        print(f'待处理 {count} 项')
    else:
        folder, d = item(a.id, unit=unit)
        receipt = {'id': a.id, 'unit': unit, 'source': d['source'], 'time': stamp(), 'action': a.cmd}
        if a.cmd == 'accept':
            payload = inside(folder / d['payload'], folder)
            if digest(payload) != d['sha256']: raise ValueError('投递后内容改变，拒绝入库')
            from adapt_config import scan_path, ensure_safe
            ensure_safe(d.get('original_name', ''))
            if scan_path(payload):
                raise ValueError('收件扫描未通过；保留待处理，不写目标或回执')
            from adapt_handoff import required_return, validate_return
            if d.get('type')=='delegation':raise ValueError('委派单不能当成果收编，请交回到 return_to')
            if required_return(folder,d,unit=unit):receipt.update(validate_return(folder,d,payload,unit=unit))
            dest = inside(a.to)
            if BASE.resolve() == dest or BASE.resolve() in dest.parents: raise ValueError('入库目标不能仍是收件门')
            if dest.is_dir(): dest = dest / safe_name(d['original_name'])
            rel_dest = dest.relative_to(ROOT).as_posix()
            prefix = unit_rel(unit, ROOT)
            if (ROOT / 'os/config/units.json').exists():
                if rel_dest == 'os/state' or rel_dest.startswith('os/state/'):
                    raise ValueError('入库目标不得写入 os/state 运行状态')
                if rel_dest == 'units' or rel_dest.startswith('units/') or rel_dest == 'trade' or rel_dest.startswith('trade/'):
                    if not rel_dest.startswith(prefix + '/'):
                        raise ValueError('入库目标不得进入其他部目录')
            if rel_dest.startswith((prefix + '/clients/客户总表.', prefix + '/clients/客户登记台.')) or rel_dest in (prefix + '/clients/客户总表', prefix + '/clients/客户登记台'):
                raise ValueError('客户总表与客户登记台禁止经收件门直接写入，请改用 customer.py / registry.py import')
            if d.get('requires_owner_confirmation') or str(dest.relative_to(ROOT)).startswith(('os/kernel/','os/skills/')):
                from muse_common import text
                import re
                records=text(unit_state_dir(unit, ROOT)/'主表.md').splitlines()
                ident=a.decision or ''
                if not ident or not any(re.search(r'(?<![\w-])'+re.escape(ident)+r'(?![\w-])',line) and 'owner-confirmed' in line and 'scope:accept' in line and d['sha256'] in line for line in records):
                    raise ValueError('需主表主人确认决定：编号、owner-confirmed、scope:accept 和交件 sha256')
            requested = str(dest.relative_to(ROOT))
            if d['status'] in ('processing', 'accepted'):
                if d.get('requested_target') != requested:
                    raise ValueError('此条已处理或处理中，重试目标不得改变')
                dst = inside(d['target'])
                if dst.parent != dest.parent: raise ValueError('处理中目标归属已改变，拒绝跨部收编')
            elif d['status'] == 'pending':
                dst = unique(dest)
                d.update(status='processing', requested_target=requested,
                         target=str(dst.relative_to(ROOT)), processing_time=stamp())
                # 先保存条目 ID、固定目标、原哈希与处理中状态，失败时不做复制。
                save_json(folder / 'meta.json', d)
            else:
                raise ValueError('此条已处理：' + d['status'])
            if dst.exists():
                if not dst.is_file() or digest(dst) != d['sha256']:
                    raise ValueError('处理中目标内容不一致，保留现场，拒绝覆盖或另建副本')
            else:
                dst.parent.mkdir(parents=True, exist_ok=True)
                with payload.open('rb') as source, dst.open('xb') as target:
                    shutil.copyfileobj(source, target)
                if digest(dst) != d['sha256']:
                    raise ValueError('复制校验失败，保留现场等待核实')
            receipt.update(time=d['processing_time'], target=d['target'], sha256=d['sha256'])
        else:
            if d['status'] != 'pending': raise ValueError('此条已处理或处理中：' + d['status'])
            if not a.reason.strip(): raise ValueError('拒绝理由不能为空')
            receipt['reason'] = a.reason
        save_json(BASE / 'receipts' / (a.id + '.json'), receipt)
        d['status'] = 'accepted' if a.cmd == 'accept' else 'rejected'; save_json(folder / 'meta.json', d)
        print(json.dumps(receipt, ensure_ascii=False))

if __name__ == '__main__': sys.exit(main_guard(main))
