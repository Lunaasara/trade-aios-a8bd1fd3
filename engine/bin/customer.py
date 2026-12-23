#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。客户卡、真实触点与承诺台账；仅使用 Python 3.9 标准库。"""
import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from platform_compat import FileBusyError, private_mode, replace_file
from trade_common import unit_dir, unit_state_dir, unit_registry, resolve_unit, inside

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
CLIENTS = ROOT / 'trade' / 'clients'
PROMISES = ROOT / 'os' / 'memory' / 'commitments.md'
FIELDS = 'name domain country channel stage ball next_action next_due last_touch do_not_contact'.split()
CHANNELS = 'email whatsapp wechat alibaba linkedin phone meeting tradeshow other'.split()
STAGES = 'lead inquiry quoted sample negotiation won repeat lost dormant'.split()
def stages(unit='trade'):
    flow = unit_dir(unit, ROOT) / '流程卡.md'
    if flow.exists():
        m = re.search(r'^- 成交阶段[：:]\s*(.+)$', flow.read_text(encoding='utf-8'), re.M)
        if m:
            configured = [x.strip() for x in re.split(r'→|->|[,，]', m.group(1)) if x.strip()]
            if configured:
                return list(dict.fromkeys(configured + ['lost', 'dormant']))
    return list(STAGES)


def clients_dir(unit='trade'):
    folder = unit_dir(unit, ROOT)
    return inside(CLIENTS if unit == 'trade' else folder / 'clients', folder)


def promises_path(unit='trade'):
    unit_dir(unit, ROOT)
    return inside(PROMISES if unit == 'trade' else unit_state_dir(unit, ROOT) / 'commitments.md', ROOT)


def parse_unit_args(parser, argv=None, *, write=True, shared_scope=False):
    """预解析显式业务部，支持 --unit 在子命令前后；不修改全局状态。"""
    if '--unit' not in parser._option_string_actions:
        parser.add_argument('--unit', default=None, help='当前业务部代号；单部默认 trade，多部写入须显式指定')
    pre = argparse.ArgumentParser(add_help=False)
    pre.add_argument('--unit', default=None)
    scope, rest = pre.parse_known_args(argv)
    parsed = parser.parse_args(rest)
    try:
        is_write = write(parsed) if callable(write) else write
        shared = shared_scope and getattr(parsed, 'cmd', None) == 'add' and getattr(parsed, 'applies_to', None) in ('全公司', '个人偏好')
        parsed.unit = resolve_unit(scope.unit, root=ROOT, write=is_write and not shared)
        parsed.unit_explicit = scope.unit is not None
        if not is_write and not parsed.unit_explicit and sum(
                row.get('status', 'active') == 'active' for row in unit_registry(ROOT)['units']) >= 2:
            print('\033[33m未指定业务部，按主部检查\033[0m', file=sys.stderr)
    except ValueError as exc:
        parser.error(str(exc))
    return parsed


class ChineseParser(argparse.ArgumentParser):
    """让帮助、用法错误也说中文；参数名保留原样。"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._positionals.title = '位置参数'
        self._optionals.title = '可选参数'
        for action in self._actions:
            if action.dest == 'help':
                action.help = '显示帮助并退出'

    def format_help(self):
        return super().format_help().replace('usage:', '用法:')

    def format_usage(self):
        return super().format_usage().replace('usage:', '用法:')

    def error(self, message):
        for old, new in [
            ('the following arguments are required:', '缺少必填参数：'),
            ('unrecognized arguments:', '无法识别这些参数：'),
            ('argument ', '参数 '), ('invalid choice:', '选项不正确：'),
            ('choose from', '可选值为'), ('expected one argument', '后面需要填写一个值'),
            ('not allowed with argument', '不能同时使用参数'),
            ('one of the arguments', '这些参数中'), ('is required', '必须提供一个'),
            ('expected at least one argument', '至少需要填写一个值'),
            ('ignored explicit argument', '不接受额外值'),
        ]:
            message = message.replace(old, new)
        self.print_usage(sys.stderr)
        self.exit(2, '参数有误：' + message + '\n')


def date_value(value):
    try:
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            raise ValueError
        return dt.date.fromisoformat(value).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError('日期要写成有效的 YYYY-MM-DD，例如 2026-12-06')


def nonnegative_int(value):
    if not re.fullmatch(r'\d+', value):
        raise argparse.ArgumentTypeError('请填写不小于零的整数')
    return int(value)


def single_line(value):
    value = value.strip()
    if not value or any(c in value for c in '\r\n\x00'):
        raise argparse.ArgumentTypeError('请填写非空的一行文字，不要换行')
    return value


def read_card(path):
    lines = path.read_text(encoding='utf-8').splitlines()
    if not lines or lines[0] != '---' or '---' not in lines[1:]:
        raise ValueError('客户卡头部格式不完整，请检查：' + path.name)
    end = lines.index('---', 1)
    data = {}
    for line in lines[1:end]:
        if ':' in line:
            key, value = line.split(':', 1)
            data[key.strip()] = value.strip()
    if not data.get('name'):
        raise ValueError('客户卡缺少 name（名称）：' + path.name)
    for key in ('next_due', 'last_touch'):
        if data.get(key):
            try:
                date_value(data[key])
            except argparse.ArgumentTypeError:
                raise ValueError('客户卡日期不正确：' + path.name + ' 的 ' + key)
    return data, '\n'.join(lines[end + 1:]).strip() + '\n'


def cards(unit='trade'):
    result = []
    for path in sorted(clients_dir(unit).glob('*.md')):
        if path.name.casefold() == 'readme.md' or not path.is_file():
            continue
        inside(path, clients_dir(unit))
        with path.open('rb') as stream:
            if stream.read(3) != b'---':
                continue
        # 带客户卡头的文件仍严格校验，不把损坏的客户卡静默忽略。
        result.append((path, *read_card(path)))
    return result


def find_card(query, unit='trade'):
    query = query.strip().casefold()
    if not query:
        raise ValueError('请填写客户名称或域名')
    all_cards = cards(unit=unit)
    exact = [c for c in all_cards if c[1]['name'].casefold() == query]
    matches = exact or [c for c in all_cards if query in c[1]['name'].casefold()
                        or query in c[1].get('domain', '').casefold()]
    if not matches:
        raise ValueError('没有找到客户卡，请先运行 customer.py new "客户全名" 建卡')
    if len(matches) != 1:
        raise ValueError('匹配到多张客户卡，请写全名：' + '、'.join(c[1]['name'] for c in matches))
    return matches[0]


def atomic_write(path, text):
    """先在同目录写完整，再替换，避免失败时截断原文件。"""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=str(path.parent),
                                         prefix='.' + path.name + '-', delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        if path.exists():
            private_mode(temporary, path.stat().st_mode & 0o777)
        replace_file(temporary, path)
        temporary = None
    except FileBusyError:
        # Windows 文件占用：原件和完整候选均保留，便于关闭程序后重试。
        raise
    except Exception:
        # 写入未完成等普通失败仍清掉不可靠的临时件，保留原件。
        if temporary is not None and temporary.exists(): temporary.unlink()
        raise


def save_card(path, data, body):
    keys = FIELDS + [key for key in data if key not in FIELDS]
    text = '---\n' + ''.join(key + ': ' + data.get(key, '') + '\n' for key in keys)
    atomic_write(path, text + '---\n\n' + body.strip() + '\n')


def add_touch(body, channel, text):
    line = '- {}｜{}｜{}'.format(dt.date.today().isoformat(), channel, text)
    lines = body.rstrip().splitlines()
    if '## 触点' not in lines:
        lines.extend(['', '## 触点', line])
    else:
        start = lines.index('## 触点') + 1
        end = next((i for i in range(start, len(lines)) if lines[i].startswith('## ')), len(lines))
        lines.insert(end, line)
    return '\n'.join(lines) + '\n'


def table_cells(line):
    return [html.unescape(c.strip()) for c in line.strip().strip('|').split('|')]


def append_promise(name, promise, due, unit='trade'):
    promises_path(unit).parent.mkdir(parents=True, exist_ok=True)
    text = promises_path(unit).read_text(encoding='utf-8') if promises_path(unit).exists() else '# 承诺表\n\n读者：两者\n'
    lines = text.rstrip().splitlines()
    header = ['承诺', '对象', '日期', '来源', '状态']
    index = next((i for i, line in enumerate(lines) if table_cells(line) == header), None)
    if index is None:
        lines.extend(['', '| 承诺 | 对象 | 日期 | 来源 | 状态 |', '| --- | --- | --- | --- | --- |'])
        end = len(lines)
    else:
        end = index + 1
        while end < len(lines) and lines[end].lstrip().startswith('|'):
            end += 1
    escape = lambda s: html.escape(s, quote=False).replace('|', '&#124;')
    row = [promise, name, due, 'customer.py promise ' + dt.date.today().isoformat(), '待完成']
    lines.insert(end, '| ' + ' | '.join(escape(s) for s in row) + ' |')
    atomic_write(promises_path(unit), '\n'.join(lines) + '\n')


def save_promise(path, data, body, promise, due, unit='trade'):
    inside(path, clients_dir(unit))
    previous = promises_path(unit).read_text(encoding='utf-8') if promises_path(unit).exists() else None
    append_promise(data['name'], promise, due, unit=unit)
    data.update(next_action=promise, next_due=due, ball='us')
    try:
        save_card(path, data, body)
    except (OSError, UnicodeError):
        try:
            if previous is None:
                promises_path(unit).unlink()
            else:
                atomic_write(promises_path(unit), previous)
        except (OSError, UnicodeError):
            raise ValueError('承诺表已追加，但客户卡未更新，回退也失败；请核对两份文件，不要直接重复追加')
        raise


def due_promises(today, excluded, unit='trade'):
    if not promises_path(unit).exists():
        return []
    result = []
    active = False
    for line in promises_path(unit).read_text(encoding='utf-8').splitlines():
        if not line.lstrip().startswith('|'):
            active = False
            continue
        cells = table_cells(line)
        if cells == ['承诺', '对象', '日期', '来源', '状态']:
            active = True
            continue
        if not active or len(cells) != 5 or re.fullmatch(r'[:\- ]+', cells[0]):
            continue
        promise, name, due, source, status = cells
        if name.casefold() in excluded or status.casefold() in ('已完成', '完成', '已取消', '取消', 'done', 'completed', 'cancelled', 'canceled'):
            continue
        try:
            date_value(due)
        except argparse.ArgumentTypeError:
            raise ValueError('承诺表里「' + promise + '」的日期不正确，请改成 YYYY-MM-DD')
        if due <= today.isoformat():
            result.append({'name': name, 'promise': promise, 'due': due})
    return sorted(result, key=lambda x: (x['due'], x['name']))


def today_items(stale_days=7, unit='trade'):
    today = dt.date.today()
    from crm_store import view_rows, ALIASES
    all_cards = [(None, {ALIASES.get(k,k):v for k,v in row.items()}, '') for row in view_rows(unit=unit)]
    excluded = {data['name'].casefold() for _, data, _ in all_cards
                if data.get('do_not_contact', '').lower() == 'yes' or data.get('stage') == 'lost'}
    followups = []
    for _, data, _ in all_cards:
        if data['name'].casefold() in excluded:
            continue
        reasons = []
        if data.get('next_due') and data['next_due'] <= today.isoformat():
            reasons.append('跟进已到期：' + data['next_due'])
        if data.get('ball') == 'us':
            reasons.append('轮到我方处理')
        if data.get('stage') != 'dormant':
            last = data.get('last_touch')
            if not last:
                reasons.append('尚未记录真实触达')
            elif (today - dt.date.fromisoformat(last)).days > stale_days:
                reasons.append('超过 {} 天未触达'.format(stale_days))
        if reasons:
            followups.append({'name': data['name'], 'action': data.get('next_action') or '先查看客户卡再决定动作', 'reasons': reasons})
    return due_promises(today, excluded, unit=unit), followups


def format_today(promises, followups):
    lines = []
    if promises:
        lines.append('到期承诺：')
        lines.extend('- {}｜{}｜{}'.format(p['due'], p['name'], p['promise']) for p in promises)
    if followups:
        lines.append('今天该跟谁：')
        lines.extend('- {}｜{}｜{}'.format(p['name'], '；'.join(p['reasons']), p['action']) for p in followups)
    return lines


def main(argv=None):
    parser = ChineseParser(description='客户卡与跟进台账；log 只记录已经发生的真实沟通')
    sub = parser.add_subparsers(dest='cmd', required=True, title='子命令')
    new = sub.add_parser('new', help='新建客户卡')
    new.add_argument('name', type=single_line, help='客户名称')
    for flag in ('domain', 'country', 'channel'):
        new.add_argument('--' + flag, type=single_line)
    for cmd, desc in [('show', '查看客户卡'), ('stop', '标记停止联系')]:
        p = sub.add_parser(cmd, help=desc)
        p.add_argument('name', type=single_line)
    log = sub.add_parser('log', help='记录真实触点')
    log.add_argument('name', type=single_line)
    log.add_argument('text', type=single_line)
    log.add_argument('--ch', choices=CHANNELS, required=True)
    log.add_argument('--ball', choices=['us', 'them'])
    log.add_argument('--stage')
    log.add_argument('--next', dest='next_action', type=single_line)
    log.add_argument('--due', type=date_value)
    log.add_argument('--evidence', type=single_line, help='阶段上移证据')
    update = sub.add_parser('update', help='更新客户字段；不冒充真实触点')
    update.add_argument('name', type=single_line)
    update.add_argument('--set', action='append', default=[], metavar='KEY=VALUE')
    update.add_argument('--evidence', type=single_line)
    exp = sub.add_parser('export', help='导出客户总表 CSV/XLSX')
    exp.add_argument('--out')
    imp = sub.add_parser('import', help='按表头映射导入；未知列保留')
    imp.add_argument('file')
    sync = sub.add_parser('sync', help='按共同基线双向同步，冲突留待裁')
    sync.add_argument('--file')
    plan = sub.add_parser('plan', help='生成常规 30 天草稿计划与承诺')
    plan.add_argument('name', type=single_line)
    plan.add_argument('--start',type=date_value,required=True)
    note = sub.add_parser('note', help='仅追加内部工作记录，不更新真实触点')
    note.add_argument('name', type=single_line)
    note.add_argument('text', type=single_line)
    promise = sub.add_parser('promise', help='记录承诺及截止日')
    promise.add_argument('name', type=single_line)
    promise.add_argument('text', type=single_line)
    promise.add_argument('--due', type=date_value, required=True)
    today = sub.add_parser('today', help='查看到期承诺与跟进名单')
    today.add_argument('--stale-days', type=nonnegative_int, default=7)
    sub.add_parser('list', help='列出客户卡')
    a = parse_unit_args(parser, argv, write=lambda a: a.cmd not in ("show", "today", "list"))
    unit = a.unit
    try:
        if a.cmd in ('export','import','sync'):
            import crm_store
            result = crm_store.export(a.out, unit=unit) if a.cmd=='export' else crm_store.import_rows(crm_store.read_rows(a.file, unit=unit), unit=unit) if a.cmd=='import' else crm_store.sync(a.file, unit=unit)
            print(json.dumps(result,ensure_ascii=False,indent=2))
            return int(bool(result.get('conflicts')))
        if a.cmd == 'new':
            if any(c[1]['name'].casefold() == a.name.casefold() for c in cards(unit=unit)):
                raise ValueError('同名客户卡已存在，请用 show 查看')
            clients_dir(unit).mkdir(parents=True, exist_ok=True)
            slug = re.sub(r'[^\w\-\u4e00-\u9fff]', '_', a.name)[:60]
            path = clients_dir(unit) / (slug + '-' + hashlib.sha256(a.name.casefold().encode()).hexdigest()[:10] + '.md')
            if path.exists():
                raise ValueError('客户卡文件已存在，未覆盖：' + path.name)
            data = dict.fromkeys(FIELDS, '')
            data.update(name=a.name, domain=(a.domain or '').lower(), country=a.country or '', channel=a.channel or '',
                        stage='lead', ball='them', do_not_contact='no')
            save_card(path, data, '# ' + a.name + '\n\n读者：两者\n\n## 触点\n\n## 六维研究\n\n## 切入点\n\n## 动态\n\n## 30 天计划\n')
            print('已建客户卡：' + a.name)
        elif a.cmd == 'list':
            rows = cards(unit=unit)
            print('客户卡共 {} 张'.format(len(rows)))
            for _, data, _ in rows:
                print('- {}｜域名：{}｜阶段：{}｜停止联系：{}'.format(data['name'], data.get('domain') or '未填', data.get('stage'), data.get('do_not_contact')))
        elif a.cmd == 'today':
            print('\n'.join(format_today(*today_items(a.stale_days, unit=unit))) or '今天没有要你处理的事')
        else:
            path, data, body = find_card(a.name, unit=unit)
            if a.cmd == 'show':
                print(path.read_text(encoding='utf-8'), end='')
                if data.get('crm_extra_fields_json'):
                    extra = json.loads(data['crm_extra_fields_json'])
                    print('\n## 其他字段（导入附加字段）')
                    for key, value in extra.items():
                        print('- ' + str(key) + '：' + str(value))
                return 0
            if a.cmd == 'log':
                is_first_touch=not data.get('last_touch')
                from crm_store import validate, FIELDS as CRM_FIELDS, ALIASES
                old = {k:data.get(ALIASES.get(k,k),'') for _,k in CRM_FIELDS}
                candidate = dict(old)
                candidate.update(current_stage=a.stage or data.get('stage','lead'), next_action=a.next_action or data.get('next_action',''))
                if a.stage and a.stage != data.get('stage'): candidate['stage_exit_evidence']=a.evidence or ''
                validate(candidate,old, unit=unit)
                if a.evidence: data['stage_exit_evidence']=a.evidence
                data['last_touch'] = dt.date.today().isoformat()
                for arg, key in [('ball', 'ball'), ('stage', 'stage'), ('next_action', 'next_action'), ('due', 'next_due')]:
                    if getattr(a, arg) is not None:
                        data[key] = getattr(a, arg)
                body = add_touch(body, a.ch, a.text)
            elif a.cmd == 'update':
                from crm_store import validate, FIELDS as CRM_FIELDS, ALIASES
                old = {k:data.get(ALIASES.get(k,k),'') for _,k in CRM_FIELDS}
                row = dict(old)
                for pair in a.set:
                    if '=' not in pair: raise ValueError('--set 需为 KEY=VALUE')
                    k,v=pair.split('=',1)
                    if k not in row: raise ValueError('未知字段：'+k)
                    if '\n' in v or '\r' in v: raise ValueError('字段不允许换行')
                    row[k]=v
                if row.get('current_stage')!=old.get('current_stage'): row['stage_exit_evidence']=a.evidence or ''
                elif a.evidence: row['stage_exit_evidence']=a.evidence
                validate(row,old, unit=unit)
                data.update({ALIASES.get(k,k):v for k,v in row.items()})
            elif a.cmd == 'note':
                lines = body.rstrip().splitlines()
                heading = '## 工作记录'
                if heading not in lines:
                    lines.extend(['', heading])
                start = lines.index(heading) + 1
                end = next((i for i in range(start, len(lines)) if lines[i].startswith('## ')), len(lines))
                lines.insert(end, '- {}｜{}'.format(dt.date.today().isoformat(), a.text))
                body = '\n'.join(lines) + '\n'
            elif a.cmd == 'promise':
                save_promise(path, data, body, a.text, a.due, unit=unit)
                print('已记录承诺并更新客户卡：' + data['name'])
                return 0
            elif a.cmd == 'plan':
                if '## 30 天计划\n- ' in body: raise ValueError('已有计划，先核对原计划，不重复追加承诺')
                anchor=dt.date.fromisoformat(a.start)
                items=[(1,'准备首次开发草稿交人审'),(5,'补充新价值材料交人审'),(12,'核实案例并准备分享草稿'),(21,'准备机会确认问题交人审'),(30,'复盘阶段证据并更新策略')]
                rows=[((anchor+dt.timedelta(days=n-1)).isoformat(),text) for n,text in items]
                body=body.replace('## 30 天计划','## 30 天计划\n'+''.join('- '+due+'｜'+text+'｜待执行\n' for due,text in rows))
                for due,text in rows: append_promise(data['name'],text,due, unit=unit)
                data.update(next_action=rows[0][1],next_due=rows[0][0])
            elif a.cmd == 'stop':
                data['do_not_contact'] = 'yes'
                import crm_store
                registry=crm_store.read_rows(crm_store.registry_path(unit),crm_store.REGISTRY, unit=unit)
                for row in registry:
                    if row.get('account_name','').casefold()==data['name'].casefold():row['status']='勿扰'
                if registry:crm_store.write_csv(crm_store.registry_path(unit),registry,crm_store.REGISTRY)
                body = add_touch(body, 'other', '已标记停止联系（内部记录，不计真实触达）')
            save_card(path, data, body)
            if a.cmd=='log':
                from cadence_check import record_touch
                record_touch(data['name'],data.get('email',''),new=is_first_touch,evidence=a.text,channel=a.ch, unit=unit)
            print('已更新客户卡：' + data['name'])
        return 0
    except (ValueError, OSError, UnicodeError) as exc:
        message = str(exc) if isinstance(exc, ValueError) else '文件读写失败，请检查路径、权限与 UTF-8 编码'
        print('未完成：' + message, file=sys.stderr)
        return 1


def cli_unit(argv=None, *, write=True):
    pre = argparse.ArgumentParser(add_help=False)
    pre.add_argument('--unit', default=None)
    scope, rest = pre.parse_known_args(argv)
    return resolve_unit(scope.unit, root=ROOT, write=write(rest) if callable(write) else write), rest


if __name__ == '__main__':
    from crm_store import write_lock, refresh_view
    from trade_common import main_guard
    def run_cli():
        unit, arguments = cli_unit(write=lambda args: bool(args) and args[0] in ('new','log','update','promise','plan','stop','import','sync','note','export'))
        if arguments and arguments[0] in ('new','log','update','promise','plan','stop','import','sync','note','export'):
            with write_lock(unit=unit):
                result = main()
                if result == 0 and arguments[0] not in ('note','export'): print(refresh_view(unit=unit))
            return result
        return main()
    sys.exit(main_guard(run_cli))
