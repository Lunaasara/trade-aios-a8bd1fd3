#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。投递不等于写入；accept 后有复制校验和回执才算入库。"""
import sys
sys.dont_write_bytecode = True
import json
import os
import shutil
from pathlib import Path
from customer import ChineseParser, parse_unit_args
from trade_common import unit_dir, unit_rel, unit_state_dir, unit_registry
from trade_common import ROOT, stamp, safe_name, inside, copy_new, digest, save_json, main_guard, unique

BASE = ROOT / 'os/inbox'


def save_item(path, data):
    if data.get('receive_tool') or (ROOT / 'Muse交件/已收' / data['id']).is_dir():
        from receive import save_item as save_received_item
        save_received_item(path, data)
    else:
        save_json(path, data)


def item(ident, unit='trade', allow_unassigned=False):
    safe_name(ident)
    path = inside(BASE / 'pending' / ident, BASE / 'pending')
    data = json.loads((path / 'meta.json').read_text(encoding='utf-8'))
    unit_dir(unit, ROOT)
    if not (allow_unassigned and data.get('receive_tool') and data.get('unit') is None) and data.get('unit', 'trade') != unit:
        raise ValueError('收件属于其他业务部，拒绝跨部收编')
    return path, data


def completed_accept(folder, data, requested):
    """成功回执是完成凭据；重复查看不重造主人已移动、改名或删除的成果。"""
    path = inside(BASE / 'receipts' / (safe_name(data['id']) + '.json'), BASE)
    if not path.exists(): return None
    receipt = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(receipt, dict) or receipt.get('id') != data['id']:
        raise ValueError('处理回执不一致，请保留现场核查')
    if receipt.get('action') == 'reject':
        raise ValueError('这份之前已不收；请重新交件后再确认，不能改写原来的决定')
    if (receipt.get('action') != 'accept' or receipt.get('sha256') != data.get('sha256')
            or not isinstance(receipt.get('target'), str) or not receipt['target']
            or receipt.get('unit', data.get('unit', 'trade')) != data.get('unit', 'trade')):
        raise ValueError('入库回执不完整或与交件不符，请保留现场核查')
    recorded_target = inside(receipt['target']).relative_to(ROOT).as_posix()
    if recorded_target != receipt['target']: raise ValueError('回执目标不是规范的实例相对路径')
    destination = inside(requested)
    if destination.is_dir(): destination = destination / safe_name(data['original_name'])
    original_request = data.get('requested_target') or receipt['target']
    if destination.relative_to(ROOT).as_posix() != original_request:
        raise ValueError('此条已处理，已有完成回执；重试目标不得改变')
    if data.get('target') and data['target'] != receipt['target']:
        raise ValueError('登记目标与完成回执不一致，请保留现场核查')
    # 回执落盘后、最终状态落盘前中断，只补状态/学习索引，不读旧副本，不碰目标。
    if data.get('status') != 'accepted':
        data.update(target=receipt['target'], requested_target=original_request)
        if data.get('receive_tool'):
            from receive import record_learning
            record_learning(data)
        data['status'] = 'accepted'
        save_item(folder / 'meta.json', data)
    return receipt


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
            task=json.loads(inside(unit_state_dir(unit, ROOT)/'delegations'/(a.delegation_id+'.json')).read_text(encoding='utf-8'))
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
        from receive import records
        count, issues = 0, []
        for _, d in records(True, issues=issues):
            if d.get('unit', 'trade') == unit:
                count += 1; print(f"{d['id']} | {d['source']} | {d.get('time', '')} | {d['original_name']}")
        for issue in issues: print(issue)
        print(f'待处理 {count} 项')
    else:
        folder, d = item(a.id, unit=unit, allow_unassigned=a.cmd == 'reject')
        receipt = {'id': a.id, 'unit': d.get('unit', unit), 'source': d['source'], 'time': stamp(), 'action': a.cmd}
        if a.cmd == 'accept':
            completed = completed_accept(folder, d, a.to)
            if completed is not None:
                print(json.dumps(completed, ensure_ascii=False)); return 0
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
            if d.get('receive_tool'):
                from receive import check_target
                check_target(d, dest)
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
            blocked = ('os/bin', 'os/kernel', 'os/skills', 'os/tests', 'os/config', 'os/local')
            if any(rel_dest.casefold() == section or rel_dest.casefold().startswith(section + '/') for section in blocked):
                raise ValueError('交件不能写入系统工具、规则、技能、测试或配置；请保存到本部 outputs，交本地 AI 审查')
            source = str(d.get('source', '')).casefold()
            channel_item = source.startswith(('muse', 'grok')) or bool(d.get('category'))
            bound_target = bool(d.get('receive_tool'))
            if d.get('receive_tool') or d.get('requires_owner_confirmation') or channel_item:
                from muse_common import text
                import re
                records=text(unit_state_dir(unit, ROOT)/'主表.md').splitlines()
                ident=a.decision or ''
                def confirms(line):
                    fields = [part.strip() for part in line.split('|')]
                    strict = (d.get('receive_tool') or 'receive-tool' in line
                              or any(field.startswith(('item:', 'target:')) for field in fields))
                    if not strict:
                        # 历史人工确认行保留原来的格式兼容；收件工具行绝不走这里。
                        return bool(re.search(r'(?<![\w-])' + re.escape(ident) + r'(?![\w-])', line)
                                    and 'owner-confirmed' in line and 'scope:accept' in line
                                    and re.search(r'(?<![a-fA-F0-9])' + re.escape(d['sha256']) + r'(?![a-fA-F0-9])', line))
                    return (fields[0].lstrip('- ').strip() == ident
                            and all(value in fields for value in ('owner-confirmed', 'scope:accept',
                                'item:' + d['id'], 'sha256:' + d['sha256'], 'target:' + rel_dest)))
                confirmed_line = next((line for line in records if ident and confirms(line)), '')
                if not confirmed_line:
                    raise ValueError('需主表主人确认决定：编号、owner-confirmed、scope:accept；收件工具确认还须精确绑定 item、sha256 和 target')
                bound_target = bound_target or 'receive-tool' in confirmed_line or any(
                    field.strip().startswith(('item:', 'target:')) for field in confirmed_line.split('|'))
            requested = dest.relative_to(ROOT).as_posix()
            if d['status'] in ('processing', 'accepted'):
                if d.get('requested_target') != requested:
                    raise ValueError('此条已处理或处理中，重试目标不得改变')
                dst = inside(d['target'])
                if dst.parent != dest.parent: raise ValueError('处理中目标归属已改变，拒绝跨部收编')
                if bound_target and dst != dest: raise ValueError('处理中目标与主人确认路径不一致，拒绝入库')
            elif d['status'] == 'pending':
                if bound_target and dest.exists():
                    raise ValueError('目标已有文件，请选一个新文件名后重新确认；不会自动换成未确认的路径')
                dst = unique(dest)
                d.update(status='processing', requested_target=requested,
                         target=dst.relative_to(ROOT).as_posix(), processing_time=stamp())
                # 先保存条目 ID、固定目标、原哈希与处理中状态，失败时不做复制。
                save_item(folder / 'meta.json', d)
            else:
                raise ValueError('此条已处理：' + d['status'])
            if dst.exists():
                if not dst.is_file() or digest(dst) != d['sha256']:
                    raise ValueError('处理中目标内容不一致，保留现场，拒绝覆盖或另建副本')
            else:
                dst.parent.mkdir(parents=True, exist_ok=True)
                with payload.open('rb') as source, dst.open('xb') as target:
                    shutil.copyfileobj(source, target)
                    target.flush(); os.fsync(target.fileno())
                if digest(dst) != d['sha256']:
                    raise ValueError('复制校验失败，保留现场等待核实')
            receipt.update(time=d['processing_time'], target=d['target'], sha256=d['sha256'])
            if d.get('receive_tool'):
                from receive import sync_parents
                # fsync 在创建文件的可写句柄上完成；Windows 不接受只读句柄。
                sync_parents(dst.parent)
        else:
            if d['status'] != 'pending': raise ValueError('此条已处理或处理中：' + d['status'])
            if not a.reason.strip(): raise ValueError('拒绝理由不能为空')
            receipt['reason'] = a.reason
        if d.get('receive_tool') or (ROOT / 'Muse交件/已收' / d['id']).is_dir():
            from receive import durable_json, sync_parents
            durable_json(BASE / 'receipts' / (a.id + '.json'), receipt)
            sync_parents(BASE / 'receipts')
        else:
            save_json(BASE / 'receipts' / (a.id + '.json'), receipt)
        if a.cmd == 'accept' and d.get('receive_tool'):
            from receive import record_learning
            record_learning(d)
        d['status'] = 'accepted' if a.cmd == 'accept' else 'rejected'; save_item(folder / 'meta.json', d)
        print(json.dumps(receipt, ensure_ascii=False))

if __name__ == '__main__': sys.exit(main_guard(main))
