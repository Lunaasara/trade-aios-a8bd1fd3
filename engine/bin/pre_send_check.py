#!/usr/bin/env python3
"""读者：两者。只读发送前检查；通过不等于获得发送授权。"""
import sys
sys.dont_write_bytecode = True
import json
import re
from decimal import Decimal
from email.utils import getaddresses
from pathlib import Path
from customer import ChineseParser, find_card, single_line

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'company-profile'
FREE_DOMAINS = set('gmail.com googlemail.com outlook.com hotmail.com live.com msn.com yahoo.com yahoo.co.uk yahoo.fr yahoo.de aol.com icloud.com me.com mac.com qq.com foxmail.com 163.com 126.com yeah.net sina.com sohu.com mail.com proton.me protonmail.com gmx.com gmx.de yandex.com yandex.ru'.split())
CLICHES = ['i hope this email finds you well', 'just following up', 'just checking in',
           'dear sir', 'to whom it may concern', 'please find attached',
           'at your earliest convenience', 'we are a professional manufacturer',
           'sorry for the late reply']
ABBREVIATIONS = set('CE FCC FOB CIF CFR EXW DAP DDP MOQ PI PO AQL 40HQ ISO USD EUR'.split())
NUMBER = r'\d+(?:,\d{3})*(?:\.\d+)?'
DOMAIN = r'(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,63}'


def profile_text(filename):
    path = PROFILE / filename
    return path.read_text(encoding='utf-8') if path.exists() else ''


def check(text, client, recipients):
    findings = []
    def add(gate, level, message):
        findings.append({'gate': gate, 'level': level, 'message': message})
    data = None
    try:
        _, data, _ = find_card(client)
    except ValueError as exc:
        add(1, 'REVIEW', str(exc))
    basics = profile_text('company-basics.md')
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
    if not external:
        add(1, 'INFO', '收件列表仅包含已登记的我方域名')

    prices = profile_text('price-tiers.md')
    registered = {Decimal(s.replace(',', '')) for s in re.findall(r'(?<![\w.\-‐‑–])' + NUMBER + r'(?![\w.\-‐‑–])', prices)}
    pattern = r'(?:(?<!\w)(?:USD|EUR)\b|\$|€)\s*(' + NUMBER + r')'
    for match in re.finditer(pattern, text, re.I):
        if Decimal(match.group(1).replace(',', '')) not in registered:
            add(2, 'REVIEW', '价格未在已批价目表找到：' + match.group(0))
    products = profile_text('product-master.md')
    for model in sorted(set(re.findall(r'\b[A-Za-z][A-Za-z0-9]*(?:[-‐‑–][A-Za-z0-9]+)+\b', text))):
        if not any(c.isdigit() for c in model) or model.upper() in ABBREVIATIONS:
            continue
        if not re.search(r'(?<![\w-])' + re.escape(model) + r'(?![\w-])', products, re.I):
            add(2, 'REVIEW', '型号未在产品主表找到：' + model)

    normalized = re.sub(r'\s+', ' ', text).casefold()
    for phrase in CLICHES:
        if re.search(r'\b' + re.escape(phrase) + r'\b', normalized):
            add(3, 'REVIEW', '请改掉英文套话：' + phrase)
    caliber = profile_text('caliber-table.md')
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

    commitments = [r'\bguarantee\w*\b', r'\bexclusive\b', r'\bsole\s+agent\b',
                   r'\bwe\s+(?:promise|commit)\b', r'\bfree\s+of\s+charge\b',
                   r'\b(?:refund|compensation)\b', r'保证|独家|包退|包赔',
                   r'\bwill\s+ship\s+by\s+\S+', r'已发货|\bhas\s+been\s+shipped\b',
                   r'\battached\b|见附件']
    for pattern in commitments:
        match = re.search(pattern, text, re.I)
        if match:
            add(4, 'BLOCK', '含需人工确认的承诺或实物状态：' + match.group(0))
    placeholders = r'【[^】]*】|\{\{.*?\}\}|<NAME>|\[DATE\]|\b(?:TBD|TODO|XXX|placeholder)\b|待补|待填|待确认|待核|_{3,}|\bLorem\s+ipsum\b'
    for match in re.finditer(placeholders, text, re.I | re.S):
        add(5, 'BLOCK', '草稿还有未完成内容：' + match.group(0))
    names = ['收件人', '价格与型号', '表述与依据', '承诺与实物状态', '完成度']
    for gate, name in enumerate(names, 1):
        if not any(row['gate'] == gate for row in findings):
            add(gate, 'OK', name + '检查未发现问题')
    findings.sort(key=lambda row: row['gate'])
    status = 'PASS' if all(row['level'] in ('OK', 'INFO') for row in findings) else 'NEEDS-REVIEW'
    return {'status': status, 'checks': findings}


def main(argv=None):
    parser = ChineseParser(description='只读发送检查；PASS 仅表示规则未命中，L2 仍须逐封人审')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--file', help='UTF-8 草稿文件路径')
    source.add_argument('--text', help='草稿正文')
    parser.add_argument('--client', required=True, type=single_line, help='客户名称或域名')
    parser.add_argument('--to', required=True, help='收件邮箱，多个用逗号分隔')
    parser.add_argument('--json', action='store_true', help='输出机器可读结果，说明仍用中文')
    a = parser.parse_args(argv)
    try:
        text = Path(a.file).read_text(encoding='utf-8') if a.file else a.text
    except (OSError, UnicodeError):
        parser.error('草稿文件无法读取，请检查路径、权限与 UTF-8 编码')
    if not text or not text.strip():
        parser.error('草稿不能为空')
    recipients = [address for _, address in getaddresses([a.to.replace(';', ',')])]
    if not recipients or any(not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@" + DOMAIN, address, re.I) for address in recipients):
        parser.error('收件邮箱格式不正确，请填写完整地址，多个用逗号分隔')
    try:
        result = check(text, a.client, recipients)
    except (OSError, UnicodeError):
        result = {'status': 'NEEDS-REVIEW', 'checks': [{'gate': 0, 'level': 'BLOCK', 'message': '无法读取客户或公司档案，请检查权限与 UTF-8 编码'}]}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        labels = {'OK': '正常', 'INFO': '说明', 'REVIEW': '需复核', 'BLOCK': '已拦截'}
        for row in result['checks']:
            print('第 {} 道｜{}｜{}'.format(row['gate'], labels[row['level']], row['message']))
        print('结论：' + result['status'] + ('（检查通过，仍按发送权限执行）' if result['status'] == 'PASS' else '（需要人工复核）'))
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
