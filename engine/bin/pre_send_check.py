#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。只读发送前检查；通过不等于获得发送授权。"""
import sys
sys.dont_write_bytecode = True
import json
import re
from datetime import date
from decimal import Decimal
from email.utils import getaddresses
from pathlib import Path
from customer import ChineseParser, find_card, single_line
from trade_common import unit_dir, unit_rel, price_paths

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'trade' / 'company-profile'
FREE_DOMAINS = set('gmail.com googlemail.com outlook.com hotmail.com live.com msn.com yahoo.com yahoo.co.uk yahoo.fr yahoo.de aol.com icloud.com me.com mac.com qq.com foxmail.com 163.com 126.com yeah.net sina.com sohu.com mail.com proton.me protonmail.com gmx.com gmx.de yandex.com yandex.ru'.split())
CLICHES = ['i hope this email finds you well', 'just following up', 'just checking in',
           'dear sir', 'to whom it may concern', 'please find attached',
           'at your earliest convenience', 'we are a professional manufacturer',
           'sorry for the late reply']
ABBREVIATIONS = set('CE FCC FOB CIF CFR EXW DAP DDP MOQ PI PO AQL 40HQ ISO USD EUR'.split())
NUMBER = r'\d+(?:,\d{3})*(?:\.\d+)?'
DOMAIN = r'(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,63}'


def profile_text(filename, unit='trade'):
    path = unit_dir(unit, root=ROOT) / 'company-profile' / filename
    return path.read_text(encoding='utf-8') if path.exists() else ''


CURRENCY = r'US\$|USD|EUR|GBP|RMB|CNY|\$|€|£|¥'
PRICE = re.compile(r'(?:(?<![A-Za-z])(' + CURRENCY + r')\s*(' + NUMBER + r')(?!\w|\.\d)|(?<![\w.\-‐‑–])(' + NUMBER + r')\s*(' + CURRENCY + r')(?!\w))', re.I)
MODEL = r'\b[A-Za-z][A-Za-z0-9]*(?:[-‐‑–][A-Za-z0-9]+)+\b'


def price_values(text):
    aliases = {'US$': 'USD', '$': 'USD', '€': 'EUR', '£': 'GBP', '¥': 'CNY', 'RMB': 'CNY'}
    for m in PRICE.finditer(text):
        currency = (m.group(1) or m.group(4)).upper()
        yield aliases.get(currency, currency), Decimal((m.group(2) or m.group(3)).replace(',', '')), m.group(0)


class RegisteredPriceRow(str):
    """Retain the exact column mapping alongside the source line for shared matching."""
    def __new__(cls, line, fields):
        obj = str.__new__(cls, line)
        obj.fields = fields
        return obj


def registered_rows(text):
    """只采纳非演示、批准状态与适用字段齐全且未过期的表格行。"""
    demo = r'示例|demo|非真实|演示|虚构|not\s+approved|未批准'
    # 表格外的标记属于整个文件，不能被下一行的价格或“已批准”覆盖。
    for line in text.splitlines():
        stripped = line.strip()
        # 标题、引用、注释或明确的状态声明继承到全文件；普通使用说明不作状态。
        status_line = (stripped.startswith(('#', '>', '<!--'))
                       or re.match(r'(?i)^(?:demo\b|not\s+approved\b|演示|示例|非真实|虚构|未批准|'
                                   r'(?:数据状态|文件状态|status)\s*[:：]|本文件(?:是|为))', stripped))
        if status_line and re.search(demo, stripped, re.I):
            return
    columns = None
    for line in text.splitlines():
        if re.search(demo, line, re.I):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if '型号/配置' in cells:
            columns = {name: i for i, name in enumerate(cells)}
            continue
        required = ('型号/配置', '数量条件', '贸易术语及地点', '批准状态', '有效期')
        if not columns or any(name not in columns or columns[name] >= len(cells)
                              or cells[columns[name]].strip('- :') in ('', '待核', '待确认', 'TBD', 'N/A')
                              for name in required):
            continue
        if cells[columns['批准状态']].casefold() not in ('已批准', '已批', 'approved'):
            continue
        try:
            if date.fromisoformat(cells[columns['有效期']]) < date.today():
                continue
        except ValueError:
            continue
        # Only the registered currency/unit-price columns authorize a price.
        # Fees or example amounts in another cell must never authorize the unit price.
        values = set()
        if all(name in columns and columns[name] < len(cells) for name in ('币种', '单价')):
            currency, amount = cells[columns['币种']], cells[columns['单价']]
            if re.fullmatch(CURRENCY, currency, re.I) and re.fullmatch(NUMBER, amount):
                values.update((c, v) for c, v, _ in price_values(currency + ' ' + amount))
        yield RegisteredPriceRow(line, {name: cells[i] for name, i in columns.items() if i < len(cells)}), values


def matching_price_rows(model, currency, value, rows):
    """共享同一行型号、币种和单价匹配；PI 在此基础上严查当单条件。"""
    return [row for row, values in rows
            if re.match(r'^' + re.escape(model) + r'(?=\s|$)', row.fields.get('型号/配置', ''), re.I)
            and (currency, value) in values]


def price_text(unit='trade'):
    """只在 quote 模式打开当前业务部登记价目；失败不回退其他部。"""
    unit_dir(unit, root=ROOT)
    return price_paths(root=ROOT)[unit].read_text(encoding='utf-8')


def check(text, client=None, recipients=(), mode='inquiry', unit='trade'):
    unit_dir(unit, root=ROOT)
    findings = []
    def add(gate, level, message):
        findings.append({'gate': gate, 'level': level, 'message': message})
    data = None
    if recipients and client:
        try:
            _, data, _ = find_card(client, unit=unit)
        except ValueError as exc:
            add(1, 'REVIEW', str(exc))
    elif recipients:
        add(1, 'REVIEW', '提供了收件人但没有客户名称，请用 --client 指定客户卡')
    basics = profile_text('company-basics.md', unit=unit)
    own = set()
    for line in basics.splitlines():
        match = re.match(r'^\s*(?:[-*]\s*)?(?:\*\*)?我方域名\s*[:：](.*)', line)
        if match:
            own.update(re.findall(DOMAIN, match.group(1).lower()))
    domains = set(re.findall(DOMAIN, (data or {}).get('domain', '').lower()))
    if data is not None and not domains:
        add(1, 'REVIEW', '客户卡没有登记域名，请先核对收件人')
    if data and data.get('do_not_contact', '').lower() == 'yes':
        add(1, 'BLOCK', '客户已标记停止联系，不可发送')
    external = 0
    for address in recipients:
        domain = address.rsplit('@', 1)[1].lower()
        if domain in own:
            add(1, 'INFO', '已排除公司内部收件域名：' + domain)
            continue
        external += 1
        if domain in FREE_DOMAINS:
            add(1, 'REVIEW', '收件人使用免费邮箱，请人工核实身份：' + address)
        elif domains and domain not in domains:
            add(1, 'BLOCK', '收件域名与客户卡不一致：' + domain)
    if not recipients:
        add(1, 'INFO', '未提供 --to，仅检查正文；未核对收件人或聊天账号')
    elif not external:
        add(1, 'INFO', '收件列表仅包含已登记的我方域名')

    detected = list(price_values(text))
    if mode == 'inquiry':
        if detected:
            add(2, 'BLOCK', '询盘/聊天草稿不应含价格，报价走 ft-quotation-pi')
    else:
        # 只在报价模式打开价目；数字、数量或其他型号的价格均不能单独作依据。
        try:
            rows = list(registered_rows(price_text(unit=unit)))
        except (OSError, UnicodeError, ValueError, TypeError, AttributeError):
            rows = []
            add(2, 'REVIEW', '配置的 price_file 无法读取或配置无效；未回退默认价目，请核对路径与文件')
        for draft_line in text.splitlines():
            models = [m for m in re.findall(MODEL, draft_line) if any(c.isdigit() for c in m)]
            for currency, value, label in price_values(draft_line):
                matched = bool(models) and all(matching_price_rows(model, currency, value, rows) for model in models)
                if not matched:
                    add(2, 'REVIEW', '未找到同一行型号、币种与价格匹配的有效已批记录；演示标记、批准状态、有效期及适用条件缺项均须复核：' + label)
        if detected:
            add(2, 'INFO', '仅做同行文本匹配；配置、数量档、贸易条件、有效期与批准状态仍须人审')
    products = profile_text('product-master.md', unit=unit)
    for model in sorted(set(re.findall(r'\b[A-Za-z][A-Za-z0-9]*(?:[-‐‑–][A-Za-z0-9]+)+\b', text))):
        if not any(c.isdigit() for c in model) or model.upper() in ABBREVIATIONS:
            continue
        if not re.search(r'(?<![\w-])' + re.escape(model) + r'(?![\w-])', products, re.I):
            add(2, 'REVIEW', '型号未在产品主表找到：' + model)

    normalized = re.sub(r'\s+', ' ', text).casefold()
    for phrase in CLICHES:
        if re.search(r'\b' + re.escape(phrase) + r'\b', normalized):
            add(3, 'REVIEW', '请改掉英文套话：' + phrase)
    caliber = profile_text('caliber-table.md', unit=unit)
    in_forbidden = False
    for line in caliber.splitlines():
        if re.match(r'^##\s+', line):
            in_forbidden = bool(re.fullmatch(r'##\s+禁说表述\s*#*\s*', line))
        elif re.match(r'^#\s+', line):
            in_forbidden = False
        elif in_forbidden and re.match(r'^\s*- re: ', line):
            pattern = re.sub(r'^\s*- re: ', '', line)
            try:
                if re.search(pattern, text, re.I):
                    add(3, 'BLOCK', '命中公司禁说表述：' + pattern)
            except re.error:
                add(3, 'BLOCK', '禁说表述的正则规则无效，请先修正：' + pattern)
    quant = r'(?:[<＜]\s*)?\d+(?:\.\d+)?\s*[%％](?:\s*不良率)?|\b\d+(?:\.\d+)?\s*[- ]?years?\s+warranty\b'
    source = re.sub(r'\s+', ' ', products + '\n' + caliber).casefold()
    for match in re.finditer(quant, text, re.I):
        phrase = re.sub(r'\s+', ' ', match.group(0)).casefold()
        if phrase not in source:
            add(3, 'REVIEW', '量化说法未找到出处，请核对证据：' + match.group(0))

    business = [
        (r'\b(?:in|within)\s+\d+\s+(?:business\s+|working\s+)?(?:days?|weeks?)\b|\blead[\s-]*time\b|\bships?\b|交期', '交期：请核对 trade/company-profile/caliber-table.md 的起算条件和当单排程'),
        (r'\bpayment\b|\bT/T\b|\bL/C\b|\bdeposit\b|\bnet[\s-]*\d+\b|\bterms?\b|付款', '付款：请核对 trade/company-profile/caliber-table.md 的适用条件和审批'),
        (r'\bcertified\b|\b(?:CE|FCC|UL|RoHS|ISO|CB|UKCA|ETL)\b.{0,40}\b(?:approved|compliant|compliance|conform\w*)\b|\b(?:approved|compliant|compliance|conform\w*)\b.{0,40}\b(?:CE|FCC|UL|RoHS|ISO|CB|UKCA|ETL)\b|认证', '认证：请核对 trade/company-profile/cert-master-table.md 与认证原件的型号、主体及范围'),
    ]
    for pattern, message in business:
        if re.search(pattern, text, re.I):
            add(3, 'REVIEW', message.replace('trade/', unit_rel(unit, root=ROOT) + '/'))

    commitments = [r'\bguarantee\w*\b', r'\bexclusive\b', r'\bsole\s+agent\b',
                   r'\bwe\s+(?:promise|commit)\b', r'\bfree\s+of\s+charge\b',
                   r'\b(?:refund|compensation)\b', r'保证|独家|包退|包赔',
                   r'\bwill\s+ship\s+by\s+\S+', r'已发货|\bhas\s+been\s+shipped\b',
                   r'\battached\b|见附件']
    for pattern in commitments:
        match = re.search(pattern, text, re.I)
        if match:
            add(4, 'BLOCK', '含需人工确认的承诺或实物状态：' + match.group(0))
    placeholders = r'【[^】]*】|\{\{.*?\}\}|<NAME>|\[[A-Z][A-Za-z0-9 _-]*\]|\b(?:TBD|TODO|XXX|placeholder)\b|待补|待填|待确认|待核|_{3,}|\bLorem\s+ipsum\b'
    for match in re.finditer(placeholders, text, re.I | re.S):
        add(5, 'BLOCK', '草稿还有未完成内容：' + match.group(0))
    names = ['收件人', '价格与型号', '表述与依据', '承诺与实物状态', '完成度']
    for gate, name in enumerate(names, 1):
        if not any(row['gate'] == gate for row in findings):
            add(gate, 'OK', name + '：已检查项未命中')
    findings.sort(key=lambda row: row['gate'])
    status = 'PASS' if all(row['level'] in ('OK', 'INFO') for row in findings) else 'NEEDS-REVIEW'
    return {'status': status, 'checks': findings}


def main(argv=None):
    parser = ChineseParser(description='只读发送检查；PASS 仅表示规则未命中，L2 仍须逐封人审')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--file', help='UTF-8 草稿文件路径')
    source.add_argument('--text', help='草稿正文')
    parser.add_argument('--mode', choices=['inquiry', 'quote'], default='inquiry', help='询盘不读价目；报价核对同行型号与价格')
    parser.add_argument('--client', type=single_line, help='客户名称或域名')
    parser.add_argument('--to', help='收件邮箱，多个用逗号分隔')
    parser.add_argument('--json', action='store_true', help='输出机器可读结果，说明仍用中文')
    parser.add_argument('--unit', default=None, help='当前业务部代号')
    from customer import parse_unit_args
    a = parse_unit_args(parser, argv, write=False)
    try:
        text = Path(a.file).read_text(encoding='utf-8') if a.file else a.text
    except (OSError, UnicodeError):
        parser.error('草稿文件无法读取，请检查路径、权限与 UTF-8 编码')
    if not text or not text.strip():
        parser.error('草稿不能为空')
    recipients = [address for _, address in getaddresses([a.to.replace(';', ',')] if a.to else [])]
    if (a.to is not None and not recipients) or any(not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@" + DOMAIN, address, re.I) for address in recipients):
        parser.error('收件邮箱格式不正确，请填写完整地址，多个用逗号分隔')
    try:
        result = check(text, a.client, recipients, a.mode, unit=a.unit)
    except (OSError, UnicodeError, ValueError):
        result = {'status': 'NEEDS-REVIEW', 'checks': [{'gate': 0, 'level': 'BLOCK', 'message': '无法读取客户或公司档案，请检查权限与 UTF-8 编码'}]}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        labels = {'OK': '正常', 'INFO': '说明', 'REVIEW': '需复核', 'BLOCK': '已拦截'}
        for row in result['checks']:
            print('第 {} 道｜{}｜{}'.format(row['gate'], labels[row['level']], row['message']))
        print('结论：' + result['status'] + ('（已检查项未命中，仍须人审核实并按发送权限执行）' if result['status'] == 'PASS' else '（需要人工复核）'))
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
