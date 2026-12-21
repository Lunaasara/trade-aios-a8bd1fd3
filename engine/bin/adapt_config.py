#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。个人配置、文字地图与共用敏感资料扫描门（仅标准库）。"""
import argparse
import datetime as dt
import json
import html
import os
from pathlib import Path
import re
import sys
import tempfile
import unicodedata
import zipfile
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
# 既可作为安装工具运行，也可被扫描验收按文件路径独立加载。
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from trade_common import unit_dir, unit_rel

ROOT = Path(__file__).resolve().parents[2]
CONFIG = 'trade/我的系统配置.md'
PHASES = ('获客', '询盘接待', '转化', '落地交付', '复购与管理')
KINDS = ('阶段映射', '停用技能', '同义词')
DATA_KINDS = ('文件别名', '表格字段对应', '筛选条件')
STANDARD_FILES = {'客户总表': 'trade/clients/客户总表.csv', '客户登记台': 'trade/clients/客户登记台.csv',
                  '公司档案': 'trade/company-profile/company-basics.md', '产品档案': 'trade/company-profile/product-master.md',
                  '流程卡': 'trade/流程卡.md'}
ENTRY_KEYS = {'阶段映射': '五段', '停用技能': '技能', '同义词': '叫法', **{k: '叫法' for k in DATA_KINDS}}
# 先识别安全的局部形态，再按金额、联系渠道和号码结构判断；不能整行豁免。
NUMBER = r'(?:\d+(?:[.,，]\d+)*(?:[kKwWmM]|万|千|亿)?|[零〇一二两三四五六七八九十百千万亿]+(?:点[零〇一二两三四五六七八九]+)?)'
CURRENCY = r'(?:USD|EUR|GBP|RMB|CNY|HKD|JPY|AUD|CAD|SGD|NZD|CHF|TWD|US\$|HK\$|A\$|C\$|S\$|NT\$|U\$|dollars?|euros?|bucks?|澳币|新币|加币|美元|欧元|人民币|美金|港元|港币|日元|澳元|加元|英镑|台币|元|块|刀|毛|镑|[$€£¥￥])'
SEP = r'\s*[:：=~≈≤≥<>-]?\s*'
PROTECTED_SKILLS = frozenset(('ft-sales-router', 'intake', 'red-team', 'onboarding',
    'merge-updates', 'self-maintenance', 'skill-intake', 'shang-zhuanjia', 'correction'))
# 中文数词后必须是明确金额语境，不能把“一律”“两句话”当数字。
VALUE_END = r'(?=$|[\s,，。；;:：!?！?%)）/<>\"\x27\]})]|[-~～—+到至上下]|多|以|起|含|包|左|每|折|成|就|一台|' + CURRENCY + r')'
VALUE = NUMBER + VALUE_END
CONTACT = r'(?:tel(?:ephone)?|phone|mobile|mob|cell|ph|fax|contact|call|WX|VX|WhatsApp|WeChat|Skype|Line|QQ|TG|Telegram|电话|手机|座机|固话|传真|微信|V信)'
ACCOUNT_CONTEXT = r'(?:account|bank|beneficiary|routing|IBAN|SWIFT|BIC|账号|帐号|账户|户名|开户行|联行号|汇款|银行)'
COMMERCIAL = r'(?:利润率?|毛利率?|折扣|降价|让利|优惠|返点|佣金|discount|profit|margin|commission|rebate)'
PRICE_CONTEXT = r'(?:大货价|样品价|拿货价|进价|采购价|合同价|成本价|成交价|供货价|样品费|定金|尾款|报价|报出|报了|开价|出价|给到|出厂价|批发价|零售价|目标价|最低价|含税价|未税价|FOB价|总价|价表|价格|底价|单价|售价|成本|金额|底线|最低|最少|(?<![\u4e00-\u9fff])报|\b(?:quoted?|quotation|unit\s+cost|cost|price|floor|bottom|profit|margin)\b)'
PRICE_LINK = r'\s*(?:(?:[:：=~≈≤≥<>-]|能做到|做到|能给|只能|只有|为|是|约|大约|约为|在|谈到|压到|最低|最高|不超过|不低于|含税|未税价?|around|about|at|of|is|was|below|him|' + CURRENCY + r')\s*)*'
TRADE_CONTEXT = r'(?<![A-Za-z])(?:FOB|CIF|CFR|EXW|DDP|DAP|FCA|CNF)\s*(?:价\s*|(?:[A-Za-z]+[ -]){1,3}|[\u4e00-\u9fff]{1,8}\s*)?'
PATTERNS = (
    ('金额写法', re.compile(r'(?i)(?<![A-Za-z])' + CURRENCY + SEP + VALUE +
        r'|(?<![A-Za-z])' + NUMBER + r'\s*' + CURRENCY + r'(?![A-Za-z])' +
        r'|(?<![A-Za-z])US\s+' + VALUE)),
    ('数字报价', re.compile(r'(?i)' + PRICE_CONTEXT + r'''["']?''' + PRICE_LINK + r'''["']?''' + VALUE)),
    ('贸易术语金额', re.compile(r'(?i)' + TRADE_CONTEXT + SEP + VALUE)),
    ('口语报价', re.compile(r'(?i)(?:卖\s*' + NUMBER + r'\s*一(?:台|件|个|套)|给\s*' + NUMBER + r'\s*就行)'
        r'|(?:价格表|价目表)\s*[:：][^\n]{0,40}?' + VALUE)),
    ('每单位金额', re.compile(r'(?i)' + NUMBER + r'\s*/\s*(?:pcs?|pieces?|units?|sets?|kg|台|件|个|套)(?![A-Za-z0-9])'
        r'|' + NUMBER + r'\s*(?:每(?:个|件|台|套|箱|吨|米|公斤)|per\s+(?:box|ton|metre|meter|kg|unit|piece|set)s?\b)'
        r'|(?:每(?:个|件|台|套|箱|吨|米|公斤)|一(?:个|台|件|套))' + SEP + VALUE + r'(?!\s*(?:对|个|只|台|件|套|副|箱|pcs?|sets?|units?|pairs?)(?![A-Za-z]))')),
    ('折扣利润数值', re.compile(r'(?i)(?:打\s*)?' + NUMBER + r'\s*折(?!页|叠)'
        r'|' + COMMERCIAL + r'\s*(?:[:：=]|为|是|约|率|of|is|at|只有|仅|留|大概|在)?\s*' + NUMBER + r'\s*(?:%|个点)'
        r'|' + NUMBER + r'\s*%\s*' + COMMERCIAL + r'(?![A-Za-z])'
        r'|(?<![\u4e00-\u9fff])让\s*' + NUMBER + r'\s*%'
        r'|' + NUMBER + r'\s*%\s*off\b'
        r'|(?:利润|毛利|降价|让|返)[^\n,，。;；\d]{0,6}' + NUMBER + r'\s*个点'
        r'|(?:利润|毛利)\s*' + NUMBER + r'\s*成')),
    ('银行账号', re.compile(r'\b(?:IBAN|SWIFT|BIC)\b|(?i:银行|bank)\s+(?i:swift|bic)\b|(?i:(?:户名|开户行|联行号|账号|帐号|账户|银行|汇款|\bbeneficiary\b|\brouting\b|\baccount\b|\bbank\b)[^\n\d]{0,24}\d(?:[\d -]{6,}\d))')),
    ('邮箱写法', re.compile(r'[\w.+-]+\s*@+\s*[\w.-]+')),
    ('邮箱变体', re.compile(r'(?i)[\w.+-]+\s*(?:\[at\]|\(at\)|\s+at\s+)\s*[\w.-]+\s*(?:(?:\[dot\]|\(dot\)|\s+dot\s+)\s*|\.)[a-z]{2,}')),
)
TEXT = {'.md', '.txt', '.csv', '.tsv', '.json', '.yaml', '.yml', '.html', '.xml', '.log'}
# 裸 IBAN 只认大写国家前缀和该国长度，PO/SN/CN 等单据号不是 IBAN。
IBAN_LENGTHS = dict(item.split(':') for item in (
    'AL:28 AD:24 AT:20 AZ:28 BH:22 BE:16 BA:20 BR:29 BG:22 CR:22 HR:21 CY:28 CZ:24 '
    'DK:18 DO:28 EE:20 FO:18 FI:18 FR:27 GE:22 DE:22 GI:23 GR:27 GL:18 GT:28 HU:28 '
    'IS:26 IQ:23 IE:22 IL:23 IT:27 JO:30 KZ:20 XK:20 KW:30 LV:21 LB:28 LI:21 LT:20 '
    'LU:20 MK:19 MT:31 MR:27 MU:30 MD:24 MC:27 ME:22 NL:18 NO:15 PK:24 PS:29 PL:28 '
    'PT:25 QA:29 RO:24 LC:32 SM:27 ST:25 SA:24 RS:22 SC:31 SK:24 SI:19 ES:24 SE:24 '
    'CH:21 TL:23 TN:24 TR:26 UA:29 AE:23 GB:22 VA:22 VG:24').split())


def iso_datetime(value):
    value = re.sub(r'(?<=\d)t(?=\d)', 'T', value)
    value = re.sub(r'[zZ]$', '+00:00', value)
    value = re.sub(r'([+-]\d{2})(\d{2})$', r'\1:\2', value)
    value = re.sub(r'(\.)(\d+)', lambda m: '.' + (m[2] + '000000')[:6], value)
    return dt.datetime.fromisoformat(value)


def safe_shapes(line):
    """仅遮掉有完整边界且可验证的日期、规格和单据片段，保留邻近敏感值。"""
    def date_or_original(match):
        value = match[0]
        try:
            if re.search('[Tt]', value):
                iso_datetime(value)
            elif re.match(r'\d{4}', value):
                dt.date.fromisoformat(value.replace('/', '-').replace('.', '-'))
            else:
                day, month, year = re.split(r'[/.-]', value)
                dt.date(int(year), int(month), int(day))
            return ' '
        except ValueError:
            return value
    line = re.sub(r'(?<![A-Za-z0-9])(?:\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:[zZ]|[+-]\d{2}:?\d{2})?|\d{4}([/.-])\d{2}\1\d{2}|\d{2}([/.-])\d{2}\2\d{4})(?![A-Za-z0-9])', date_or_original, line)
    def omit_identifier(match):
        before = line[:match.start()]
        if re.search(r'(?i)(?:' + CONTACT + '|' + ACCOUNT_CONTEXT + r')\s*[:：=]?\s*$', before):
            return match[0]
        return ' '
    line = re.sub(r'(?i)(?<![A-Za-z0-9])(?:订单|PI|Contract|LOT|NO\.|INV|QT|SO|PO)\s*(?:No\.?\s*)?[:：#-]?\s*\d+(?:[-.]\d+)*(?![A-Za-z0-9])', omit_identifier, line)
    line = re.sub(r'(?i)(https?://(?:[A-Za-z0-9-]+\.)*alibaba\.com/[^\s?#]*_)\d{10,16}(?=\.html(?:[?#\s]|$))', lambda m: m[1] + 'ITEM', line)
    line = re.sub(r'(?i)(?<![A-Za-z0-9])(?:PO|SN|CN)\d[A-Za-z0-9]*(?![A-Za-z0-9])', omit_identifier, line)
    line = re.sub(r'(?i)(?:\bHS(?:\s*code)?|HS编码)\s*[:：=]?\s*\d{8,10}(?!\d)', ' ', line)
    line = re.sub(r'(?i)(?:订单号|订单编号|型号|\border\s*(?:no\b\.?|number\b|id\b)|\bmodel\b)\s*[:：=#]?\s*(?!(?:tel|phone|mobile|mob|cell|ph|fax|wx|vx|whatsapp|wechat)[-_])[A-Za-z0-9]+(?:-[A-Za-z0-9]+)?(?![A-Za-z0-9])', ' ', line)
    # 单个型号后缀可以很长；不吞斜杠/第二个横线后的电话，联系方式前缀不当型号。
    line = re.sub(r'(?i)(?<![A-Za-z0-9])(?!(?:' + CONTACT + r'|' + ACCOUNT_CONTEXT + r'|' + CURRENCY + r'|US|UK|CN)[-_])[A-Za-z][A-Za-z0-9]*[-_]\d+(?![A-Za-z0-9.-])', omit_identifier, line)
    line = re.sub(r'三元(?=锂|电池)|公元(?=\d)|(?:' + NUMBER + r')\s*块(?=\s*(?:电池|滤网|海绵|屏幕|布|面板))', ' ', line)
    line = re.sub(r'(?:这|那)[一二两三四五六七八九十]?块', ' ', line)
    # 仅完整规格值，不用“本行出现单位”来豁免其它数值。
    units = r'(?:mAh|Ah|mWh|Wh|kWh|kW|W|kV|V|mA|A|GHz|MHz|kHz|Hz|dB|mm|cm|km|kg|mg|ml|rpm|Pa|kPa|ms|us|μs|µs|m|g|L|D|台|个|套|件|根|把|天|周|个月|月|年|小时|分钟|秒|米|厘米|毫米|公斤|克|毫升|pcs|days?|weeks?|hours?|种|步|份|批|轮)'
    def omit_spec(match):
        tail = line[match.end():]
        before = line[:match.start()]
        monetary_context = re.search(r'(?i)(?:(?<![A-Za-z])(?:' + CURRENCY + r'|US)|' + PRICE_CONTEXT + '|' + TRADE_CONTEXT + ')' + PRICE_LINK + r'$', before)
        if match[1] == '个' and tail.startswith('点'):
            return match[0]
        if re.search(r'\d\s*/\s*$', before):
            return match[0]
        if (monetary_context and match[1].casefold() in {'m', 'w'}) or re.match(r'(?i)\s*(?:' + CURRENCY + r'|币)', tail):
            return match[0]
        return ' '
    line = re.sub(r'(?i)(?<![A-Za-z0-9])\d+(?:\.\d+)?\s*' + '(' + units + r')(?![A-Za-z0-9])', omit_spec, line)
    line = re.sub(r'(?i)\b(?:booth|factory|warehouse)\s+floor\s+\d+(?![A-Za-z0-9])', ' ', line)
    performance = r'(?:电量|电池容量|功耗|噪音|故障率|湿度|水位|续航)'
    line = re.sub(performance + r'[^\n,，。;；\d]{0,8}(?:最低|最少)\s*\d+(?:\.\d+)?\s*%', ' ', line)
    line = re.sub(r'(?:最低|最少)\s*\d+(?:\.\d+)?\s*%\s*(?:的)?\s*(?:剩余)?' + performance, ' ', line)
    return line


def phone_match(line):
    # 此函数也可直接调用，保持与 scan_text 相同的日期/规格处理。
    line = safe_shapes(line)
    for match in re.finditer(r'(?i)(?<![A-Za-z])' + CONTACT +
            r'\s*[:：=]\s*(?:[A-Za-z]+[-_]?)?(\+?\d[\d .()/_·–—-]*\d)', line):
        if len(re.sub(r'\D', '', match[1])) >= 7:
            return True
    for match in re.finditer(r'(?<![A-Za-z0-9])\+?\d(?:[\d .()/_·–—-]*\d)?(?![A-Za-z0-9])', line):
        value = match[0]; digits = re.sub(r'\D', '', value)
        segments = re.findall(r'\d+', value)
        before = line[:match.start()]
        labelled = re.search(r'(?i)(?<![A-Za-z])' + CONTACT + r'\s*[:：=/_-]?\s*(?:[A-Za-z]+[-_])?\(?$', before) is not None
        if labelled and len(digits) >= 7:
            return True
        if value.startswith('+') and len(digits) >= 7:
            return True
        if re.fullmatch(r'(?:86|0086)?1[3-9]\d{9}', digits):
            return True
        if re.fullmatch(r'(?:0\d{2,3}\d{7,8}|(?:400|800)\d{7}|00\d{8,13})', digits):
            return True
        if (not labelled and re.fullmatch(r'\d+(?:\s*/\s*\d+){2,}', value)
                and all(int(s) <= 99999 and int(s) % 5 == 0 for s in segments)
                and re.match(r'(?i)\s*(?:pcs|pieces|units|sets|台|件|套|个)\b', line[match.end():])):
            continue
        # 阶梯整百/整千数量：仅豁免纯斜杠、各段不超过五位；不豁免带标签电话。
        if re.fullmatch(r'\d+(?:\s*/\s*\d+){2,}', value) and all(int(s) <= 99999 and int(s) % 100 == 0 for s in segments):
            continue
        if len(segments) >= 3 and len(digits) >= 8:
            return True
        if len(digits) >= 10:
            return True
    return False


def im_match(line):
    platform = r'(?<![A-Za-z])(?:wechat|whatsapp|skype|line|wx|vx|qq|tg|telegram)(?![A-Za-z])|(?<![A-Za-z0-9])v(?=\s*[:：])|微信|V信'
    for match in re.finditer(r'(?i)(?:' + platform + r')', line):
        # product line / production line 是产品系列，不是 Line 账号。
        if re.search(r'(?i)\b(?:(?:product|production|assembly|shipping|subject|command|hot|bottom)\s+|(?:on|off)-)$', line[:match.start()]):
            continue
        tail = line[match.end():]
        account = re.match(r'(?i)\s*(?:(?:is|are)\s+)?(?:(?:id|account)(?![A-Za-z])|账号|帐号|号)?\s*([:：=]?)\s*([A-Za-z0-9_+@.:-]{3,})', tail)
        if not account:
            continue
        separator, token = account.groups()
        if token.upper() in {'SOP', 'CRM'} or re.fullmatch(r'(?i)\d{1,2}h', token):
            continue
        explicit_label = re.match(r'(?i)\s*(?:(?:is|are)\s+)?(?:(?:id|account)(?![A-Za-z])|号|账号|帐号)', tail) is not None
        if not separator and token.lower() in {'for', 'of', 'is'}:
            continue
        if not separator and not explicit_label and token.lower() in {'for', 'business', 'meeting', 'call', 'message', 'follow-up', 'group', 'support', 'app', 'chat'}:
            continue
        if separator or re.search(r'[0-9_+@:.]', token) or explicit_label:
            return True
    return False


def scan_text(body):
    issues = []
    body = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m[1], 16)), body).replace(r'\/', '/')
    originals = unicodedata.normalize('NFKC', body).splitlines()
    for number, original in enumerate(originals, 1):
        # 标签和值换行（也包括 JSON 解码后的换行）不能绕过同一道扫描门。
        if number < len(originals) and re.search(
                r'(?i)(?:' + PRICE_CONTEXT + '|' + CURRENCY + '|' + CONTACT +
                '|' + ACCOUNT_CONTEXT + ')' + PRICE_LINK + r'$', original):
            continuation = next((line for line in originals[number:] if line.strip()), '')
            original += ' ' + continuation.lstrip()
        line = safe_shapes(original)
        for label, pattern in PATTERNS:
            if pattern.search(line):
                issues.append((number, label))
        if any(len(m[0]) == int(IBAN_LENGTHS.get(m[1], 0)) for m in re.finditer(r'(?<![A-Za-z0-9])([A-Z]{2})\d{2}[A-Z0-9]{11,30}(?![A-Za-z0-9])', line)):
            issues.append((number, '银行账号'))
        if im_match(original):
            issues.append((number, '即时通讯账号'))
        if phone_match(line):
            issues.append((number, '电话写法'))
    return issues


def ensure_safe(body):
    issues = scan_text(body)
    if issues:
        raise ValueError('扫描未通过：' + '；'.join('第%d行 %s' % x for x in issues))


def data_texts(value):
    """保留字符串、重复键和键与标量值的关联，不丢失数值型价格。"""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for pair in value.items():
            yield from data_texts(pair)
    elif isinstance(value, tuple) and len(value) == 2 and isinstance(value[0], str):
        key, item = value
        yield key
        def scalar_values(node):
            if isinstance(node, (str, int, float)) and not isinstance(node, bool):
                yield node
            elif isinstance(node, list):
                # 数组内保留字段语境；对象的键值对由下一层自己关联。
                for child in node:
                    yield from scalar_values(child)
        for scalar in scalar_values(item):
            yield key + ': ' + str(scalar)
        yield from data_texts(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from data_texts(item)


def ensure_safe_data(value):
    for text in data_texts(value):
        ensure_safe(text)


def no_links(path, root=None):
    path = Path(os.path.abspath(str(path)))
    boundary = Path(os.path.abspath(str(root or ROOT)))
    # macOS 的同一实例可用 /tmp 或 /private/tmp 访问，先统一固定系统别名。
    def system_alias(value):
        for alias in ('/tmp', '/var', '/etc'):
            base = Path(alias)
            if base.is_symlink() and (value == base or base in value.parents):
                return base.resolve() / value.relative_to(base)
        return value
    path, boundary = system_alias(path), system_alias(boundary)
    # 实例根的系统祖先先解析；只拒绝实例内部链接或扫描目标本身。
    try:
        relative = path.relative_to(boundary)
    except ValueError:
        for ancestor in reversed((path, *path.parents)):
            if ancestor.is_symlink():
                raise ValueError('符号链接未扫描，请提供普通文件')
        return path
    current = boundary.resolve()
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError('符号链接未扫描，请提供普通文件')
    return current


def document_text(path):
    """图片/PDF/未知格式不猜安全；OOXML 只用标准库读取全部 XML。"""
    if path.suffix.lower() in ('.docx', '.xlsx', '.pptx'):
        parts = []
        trees = []
        def tag(item):
            return item.tag.rsplit('}', 1)[-1]
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                if info.file_size > 20 * 1024 * 1024:
                    raise ValueError('文件过大，需分批转换文字后扫描')
                if info.filename.lower().endswith(('.xml', '.rels')):
                    trees.append(ET.fromstring(archive.read(info)))
                elif not info.is_dir():
                    raise ValueError('含图片或嵌入对象，未完整读取；需遮挡并提供文字副本')
        text_tags = {'t', 'delText', 'instrText'}
        # 工作表引用 sharedStrings 时，跨格副本必须拿真实文字而非字符串索引。
        shared = [''.join(c.text or '' for c in item.iter() if tag(c) in text_tags)
                  for tree in trees if tag(tree) == 'sst' for item in tree if tag(item) == 'si']

        def blocks(item):
            name = tag(item)
            if name == 'c':
                values = []
                for child in item:
                    if tag(child) == 'f':
                        values.append(child.text or '')
                    elif tag(child) == 'v':
                        if item.get('t') == 's':
                            try:
                                index = int(child.text)
                                if index < 0:
                                    raise ValueError('负索引')
                                values.append(shared[index])
                            except (ValueError, TypeError, IndexError):
                                raise ValueError('共享字符串引用无效，未完整读取')
                        else:
                            values.append(child.text or '')
                    else:
                        values.extend(blocks(child))
                return [' '.join(values)]
            if name in ('p', 'si', 'is', 'text'):
                # 一个段落内拼接 run；文本框中的每个段落另起一块，防止数字粘连。
                result, pending = [], []
                def flush():
                    if pending:
                        result.append(''.join(pending)); pending.clear()
                def walk(child):
                    child_name = tag(child)
                    if child_name in ('p', 'txbxContent'):
                        flush(); result.extend(blocks(child))
                    elif child_name in ('br', 'cr'):
                        flush()
                    elif child_name == 'tab':
                        pending.append(' ')
                    elif child_name in text_tags:
                        pending.append(child.text or '')
                    else:
                        for descendant in child:
                            walk(descendant)
                for child in item:
                    walk(child)
                flush()
                return result
            if name in ('tr', 'row'):
                cells = [blocks(child) for child in item if tag(child) in ('tc', 'c')]
                other = [part for child in item if tag(child) not in ('tc', 'c') for part in blocks(child)]
                row = ' '.join(' '.join(cell) for cell in cells)
                # 关联副本只用于有标签的跨格敏感值；数量列不能拼成一个电话。
                context = (r'(?i)(?<![A-Za-z])(?:' + CONTACT + '|' + ACCOUNT_CONTEXT + '|' + CURRENCY +
                           r'|FOB|CIF|CFR|EXW|DDP|DAP|FCA|CNF|price|cost|margin|profit|discount)(?![A-Za-z])'
                           r'|报价|价格|单价|底价|底线|成本|金额|折扣|利润|佣金|优惠|返点')
                return other + [part for cell in cells for part in cell] + ([row] if re.search(context, row) else [])
            # 批注等富文本的 run 在所属容器内拼接，不把拆开的邮箱换行。
            children = list(item)
            if children and all(tag(child) in ('r', 't', 'delText', 'instrText', 'rPr') for child in children):
                return [''.join(c.text or '' for c in item.iter() if tag(c) in text_tags)]
            if not children:
                return [item.text or '']
            return [part for child in children for part in blocks(child)]

        content_nodes = False
        guid = re.compile(r'\{?[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}\}?')
        for tree in trees:
            content_nodes = content_nodes or any(tag(item) in ('p', 'si', 'c') for item in tree.iter())
            parts.extend(blocks(tree))
            for item in tree.iter():
                for key, value in item.attrib.items():
                    if (key.rsplit('}', 1)[-1] == 'Target' or value.lower().startswith(('mailto:', 'tel:'))) and not guid.fullmatch(value):
                        parts.append(value)
        if not content_nodes:
            raise ValueError('未找到可读段落或单元格，不能确认此 Office 文件已读取')
        return '\n'.join(parts)
    if path.suffix.lower() not in TEXT:
        raise ValueError('未读取此格式；图片/扫描件先遮挡并转文字，压缩包先解包再扫描')
    raw = path.read_bytes()
    if b'\0' in raw and not raw.startswith((b'\xff\xfe', b'\xfe\xff')):
        raise ValueError('含二进制内容，未完整读取')
    if raw.startswith((b'\xff\xfe', b'\xfe\xff')):
        body = raw.decode('utf-16')
    else:
        try:
            body = raw.decode('utf-8-sig')
        except UnicodeDecodeError:
            if path.suffix.lower() in ('.txt', '.csv', '.tsv'):
                body = raw.decode('gb18030')
            else:
                raise
    if path.suffix.lower() == '.json':
        # 保留重复键的每一份值；解析失败按未完整读取拒绝。
        decoded = json.loads(body, object_pairs_hook=list)
        return body + '\n' + '\n'.join(data_texts(decoded))
    return body + '\n' + html.unescape(body) if path.suffix.lower() == '.html' else body


def scan_path(path):
    path = no_links(Path(path).expanduser())
    if not path.exists():
        raise ValueError('扫描目标不存在')
    files = []
    problems = []
    if path.is_dir():
        problems.extend((str(path), 0, label) for _, label in scan_text(path.name))
        def onerror(exc):
            problems.append((str(exc.filename), 0, '目录不可读，未完整扫描'))
        for folder, dirs, names in os.walk(path, followlinks=False, onerror=onerror):
            for name in list(dirs):
                child = Path(folder) / name
                problems.extend((str(child), 0, label) for _, label in scan_text(name))
                if child.is_symlink():
                    problems.append((str(child), 0, '符号链接未扫描'))
                    dirs.remove(name)
            files.extend(Path(folder) / name for name in names)
    else:
        files = [path]
    for file in sorted(files):
        if file.name == '.DS_Store' and not file.is_symlink():
            continue
        try:
            no_links(file)
            if not file.is_file():
                raise ValueError('不是普通文件，未读取')
            for line, label in scan_text(file.name + '\n' + document_text(file)):
                problems.append((str(file), max(0, line - 1), label))
        except (OSError, ValueError, UnicodeError, zipfile.BadZipFile, ET.ParseError) as exc:
            problems.append((str(file), 0, '未完整读取：' + type(exc).__name__))
    return problems


def parse_config(body):
    ensure_safe(body)
    matches = list(re.finditer(r'^```json\s*\n(.*?)^```\s*$', body, re.M | re.S))
    if len(matches) != 1:
        raise ValueError('配置须有且仅有一个 JSON 数据块')
    def unique_keys(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError('配置有重复字段')
            out[key] = value
        return out
    data = json.loads(matches[0].group(1), object_pairs_hook=unique_keys)
    ensure_safe_data(data)
    return data, matches[0]


def stages_from_flow(root, unit='trade'):
    body = no_links(unit_dir(unit, root) / '流程卡.md', root).read_text(encoding='utf-8')
    lines = re.findall(r'^\s*-\s*成交阶段\s*[:：]\s*(.+)$', body, re.M)
    if len(lines) != 1:
        raise ValueError('流程卡须有且仅有一行「成交阶段」')
    stages = [s.strip() for s in re.split(r'→|->|[,，、;；]', lines[0]) if s.strip()]
    if not stages or len(stages) != len(set(stages)):
        raise ValueError('流程卡成交阶段为空或重复')
    return stages


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError('时间须为带时区的 ISO 时间')
    parsed = iso_datetime(value)
    if parsed.tzinfo is None:
        raise ValueError('时间缺少时区')


def required_text(row, key):
    if not isinstance(row.get(key), str) or not row[key].strip():
        raise ValueError('条目缺少非空字段：' + key)


def validate_entry(row, kind, root, candidate=False, unit='trade'):
    specific = {'阶段映射': {'阶段', '五段'}, '停用技能': {'技能'}, '同义词': {'叫法', '技能'},
                '文件别名': {'叫法', '目标'}, '表格字段对应': {'叫法', '字段'},
                '筛选条件': {'叫法', '字段', '等于'}}[kind]
    keys = specific | {'原话', '确认时间', '来源'}
    if candidate:
        keys |= {'类型', '提出时间'}
    optional = {'确认原话'} if not candidate else set()
    if not isinstance(row, dict) or not keys <= set(row) or set(row) - keys - optional:
        raise ValueError(kind + '条目字段不完整或含未知字段')
    for key in ('原话', '来源'):
        required_text(row, key)
    if '确认原话' in row:
        required_text(row, '确认原话')
    if candidate:
        if row['确认时间'] is not None:
            raise ValueError('候选不得冒充已确认')
        timestamp(row['提出时间'])
    else:
        timestamp(row['确认时间'])
    if kind in DATA_KINDS:
        required_text(row, '叫法')
        if kind == '文件别名':
            if row['目标'] not in STANDARD_FILES:
                raise ValueError('文件别名只能指向已有标准文件，不改变文件路径')
        else:
            from crm_store import FIELDS, REGISTRY
            if row['字段'] not in {name for _, name in FIELDS + REGISTRY}:
                raise ValueError('字段对应须使用 CRM 既有英文键')
            if kind == '筛选条件': required_text(row, '等于')
            if kind == '表格字段对应':
                from crm_store import mapping
                builtin = mapping(FIELDS + REGISTRY, include_adapt=False, unit=unit, root=root)
                if row['叫法'] in builtin and builtin[row['叫法']] != row['字段']:
                    raise ValueError('字段对应与现有映射冲突；保留原有，请主人先核对')
        return
    if kind == '阶段映射':
        if row['五段'] not in PHASES:
            raise ValueError('五段名不在架构中')
        if not isinstance(row['阶段'], list) or not row['阶段'] or any(not isinstance(x, str) or not x.strip() for x in row['阶段']):
            raise ValueError('阶段须为非空文字列表')
        if any(x != x.strip() for x in row['阶段']):
            raise ValueError('阶段名不得含首尾空白')
    else:
        required_text(row, '技能')
        skill = row['技能']
        if not re.fullmatch(r'[a-z_][a-z0-9_-]*', skill) or not (root / 'os/skills' / skill / 'SKILL.md').is_file():
            raise ValueError('技能不存在于 os/skills')
        if kind == '停用技能' and skill in PROTECTED_SKILLS:
            raise ValueError('底座关口技能不可停用：' + skill)
        if kind == '同义词':
            required_text(row, '叫法')


def validate(data, root, unit='trade'):
    if not isinstance(data, dict) or set(data) != {'版本', '生效', '候选'} or type(data['版本']) is not int or data['版本'] != 1:
        raise ValueError('配置结构或版本不支持')
    active = data['生效']
    if not isinstance(active, dict) or not set(KINDS) <= set(active) or set(active) - set(KINDS + DATA_KINDS) or any(not isinstance(v, list) for v in active.values()):
        raise ValueError('生效段须包含阶段映射、停用技能、同义词列表')
    for kind in active:
        for row in active[kind]:
            validate_entry(row, kind, root, unit=unit)
    if not isinstance(data['候选'], list):
        raise ValueError('候选段须为列表')
    for row in data['候选']:
        if not isinstance(row, dict) or row.get('类型') not in KINDS + DATA_KINDS:
            raise ValueError('候选类型不支持')
        validate_entry(row, row['类型'], root, candidate=True, unit=unit)
    # 空模板不假造原话；只有完全没有生效项才能标未配置。
    for kind in DATA_KINDS:
        names = [r['叫法'].strip() for r in active.get(kind, [])]
        if len(names) != len(set(names)): raise ValueError(kind + '有重复条目')
    if not any(active.get(k) for k in KINDS):
        if any(active.get(k) for k in DATA_KINDS):
            return '资料对照已确认；五段尚未配置，候选仍不生效'
        return '未配置：请在上手对话确认五段对应；候选不会生效'
    mapping = active['阶段映射']
    if len(mapping) != 5 or {r['五段'] for r in mapping} != set(PHASES):
        raise ValueError('阶段映射须一一对应架构五段（每段一条）')
    stages = [s for row in mapping for s in row['阶段']]
    if len(stages) != len(set(stages)) or set(stages) != set(stages_from_flow(root, unit=unit)):
        raise ValueError('阶段映射须完整覆盖流程卡成交阶段且每个阶段只出现一次')
    for kind, key in (('停用技能', '技能'), ('同义词', '叫法')):
        values = [r[key].strip() for r in active[kind]]
        if len(values) != len(set(values)):
            raise ValueError(kind + '有重复条目')
    return '配置有效（试用中）；原话真实性仍须主人核对'


def load(root=ROOT, unit='trade'):
    root = Path(root)
    path = no_links(unit_dir(unit, root) / '我的系统配置.md', root)
    body = path.read_text(encoding='utf-8')
    data, match = parse_config(body)
    state = validate(data, root, unit=unit)
    return path, body, data, match, state


def show(root=ROOT, unit='trade'):
    _, _, data, _, state = load(root, unit=unit)
    lines = ['我的系统地图（试用中）', state, '来源：' + unit_rel(unit, root) + '/流程卡.md 的成交阶段与主人确认条目', '五段对应：']
    for phase in PHASES:
        row = next((r for r in data['生效']['阶段映射'] if r['五段'] == phase), None)
        lines.append('- ' + phase + ' ← ' + ('、'.join(row['阶段']) if row else '待确认'))
        if row:
            lines.append('  来源：%s；原话：%s；确认时间：%s' % (row['来源'], row['原话'], row['确认时间']))
    for kind in ('停用技能', '同义词'):
        lines.append(kind + '：')
        for row in data['生效'][kind]:
            label = row['技能'] if kind == '停用技能' else row['叫法'] + ' → ' + row['技能']
            lines.append('- %s；来源：%s；原话：%s；确认时间：%s' % (label, row['来源'], row['原话'], row['确认时间']))
        if not data['生效'][kind]:
            lines.append('- 无已确认条目')
    for kind in DATA_KINDS:
        lines.append(kind + '：')
        for row in data['生效'].get(kind, []):
            lines.append('- ' + row['叫法'] + ' → ' + str(resolve_data(kind, row['叫法'], root, unit=unit)['resolved']))
        if not data['生效'].get(kind): lines.append('- 无已确认条目；含义不明先问主人')
    lines.append('候选：%d 条，未进入生效段' % len(data['候选']))
    result = '\n'.join(lines)
    ensure_safe(result)
    return result


def propose(args, root=ROOT, unit='trade'):
    path, body, data, match, _ = load(root, unit=unit)
    row = {'类型': args.kind, '原话': args.quote, '来源': args.source,
           '确认时间': None, '提出时间': args.time or dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}
    if args.kind in DATA_KINDS:
        row['叫法'] = args.alias
        if args.kind == '文件别名': row['目标'] = args.target
        else:
            row['字段'] = args.field
            if args.kind == '筛选条件': row['等于'] = args.equals
    elif args.kind == '阶段映射':
        row.update(阶段=args.stages, 五段=args.phase)
    else:
        row['技能'] = args.skill
        if args.kind == '同义词':
            row['叫法'] = args.alias
    ensure_safe_data(row)
    validate_entry(row, args.kind, root, candidate=True, unit=unit)
    data['候选'].append(row)
    save_config(path, body, data, match, root, unit=unit)
    return '已追加候选，未改变生效段；待主人确认后再核对、重导出与重传'


def save_config(path, body, data, match, root, unit='trade'):
    ensure_safe_data(data)
    validate(data, root, unit=unit)
    encoded = json.dumps(data, ensure_ascii=False, indent=2)
    updated = body[:match.start(1)] + encoded + '\n' + body[match.end(1):]
    parse_config(updated)
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, prefix='.adapt-', delete=False) as stream:
        tmp = Path(stream.name)
        stream.write(updated)
    try:
        if path.read_text(encoding='utf-8') != body:
            raise ValueError('配置已被其他会话改动，请重新操作')
        tmp.replace(path)
        if path.read_text(encoding='utf-8') != updated:
            raise ValueError('配置写后回读不一致')
    finally:
        if tmp.exists():
            tmp.unlink()


def confirm(args, root=ROOT, unit='trade'):
    path, body, data, match, _ = load(root, unit=unit)
    if not isinstance(args.quote, str) or not args.quote.strip():
        raise ValueError('确认原话不得为空')
    ensure_safe(args.quote)
    indices = args.index if isinstance(args.index, list) else [args.index]
    if len(indices) != len(set(indices)) or any(i < 1 or i > len(data['候选']) for i in indices):
        raise ValueError('候选编号超出范围或重复（从 1 开始）')
    selected = [data['候选'][i - 1] for i in indices]
    selected_keys = [(row['类型'], row[ENTRY_KEYS[row['类型']]].strip()) for row in selected]
    if len(selected_keys) != len(set(selected_keys)):
        raise ValueError('同批候选同键冲突，请只选其中一条确认')
    data['候选'] = [row for i, row in enumerate(data['候选'], 1) if i not in indices]
    for row in selected:
        kind = row.pop('类型'); row.pop('提出时间')
        row.update(确认原话=args.quote, 确认时间=args.time)
        key = ENTRY_KEYS[kind]
        rows = data['生效'].setdefault(kind, [])
        rows[:] = [r for r in rows if r[key].strip() != row[key].strip()]
        rows.append(row)
    # 首次五段可一次确认五个候选；少一段则整批不写，候选也不丢失。
    save_config(path, body, data, match, root, unit=unit)
    return '主人确认条目已写入并回读；请重新导出、重传，云端试用不等于本地收编'


INVALID_CONFIG = '# 我的系统配置（读者：两者）\n\n配置失效，待修；生效段与候选均不加载，请修好后重导出、重传。\n'


def export_config(root=ROOT, unit='trade'):
    path = no_links(unit_dir(unit, root) / '我的系统配置.md', root)
    if not path.exists():
        return '# 我的系统配置（读者：两者）\n\n未配置：请在上手对话确认，再重新导出与上传。\n'
    body = path.read_text(encoding='utf-8')
    ensure_safe(body)
    ensure_safe(re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m[1], 16)), body))
    # 解码后的字段同样要扫，结构失败不能掩盖 JSON 转义的敏感内容。
    for block in re.findall(r'^```json\s*\n(.*?)^```\s*$', body, re.M | re.S):
        try:
            decoded = json.loads(block, object_pairs_hook=list)
        except ValueError:
            # 不可解析的 JSON 仍解除 unicode 转义扫描，避免结构错误放行敏感串。
            decoded = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m[1], 16)), block)
        ensure_safe_data(decoded)
    try:
        return load(root, unit=unit)[1]
    except (ValueError, TypeError, KeyError):
        return INVALID_CONFIG



def data_mappings(root=ROOT, unit='trade'):
    """统一解释入口：只有经主人确认的资料条目生效；旧配置无此项时为空。"""
    root = Path(root)
    result = {'files': {}, 'fields': {}, 'filters': {}}
    if not (unit_dir(unit, root) / '我的系统配置.md').exists(): return result
    active = load(root, unit=unit)[2]['生效']
    for row in active.get('文件别名', []):
        result['files'][row['叫法']] = unit_rel(unit, root) + '/' + STANDARD_FILES[row['目标']].split('/', 1)[1]
    for row in active.get('表格字段对应', []):
        result['fields'][row['叫法']] = row['字段']
    for row in active.get('筛选条件', []):
        result['filters'][row['叫法']] = {'field': row['字段'], 'operator': 'equals', 'value': row['等于']}
    return result


def resolve_data(kind, alias, root=ROOT, unit='trade'):
    if kind not in DATA_KINDS: raise ValueError('未知资料对照类型')
    bucket = dict(zip(DATA_KINDS, ('files', 'fields', 'filters')))[kind]
    value = data_mappings(root, unit=unit)[bucket].get(alias)
    if value is None:
        return {'status': '待主人确认', 'kind': kind, 'alias': alias,
                'question': '请确认这个叫法的含义及对应目标；不能自动把意向等级认作温度，也不能把老客户认作已成交。'}
    return {'status': '已确认', 'kind': kind, 'alias': alias, 'resolved': value}


def main():
    from customer import parse_unit_args
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('show')
    sub.add_parser('check')
    p = sub.add_parser('scan'); p.add_argument('path')
    p = sub.add_parser('propose')
    p.add_argument('--kind', choices=KINDS + DATA_KINDS, required=True)
    p.add_argument('--quote', required=True)
    p.add_argument('--source', default='你原话')
    p.add_argument('--time')
    p.add_argument('--phase', choices=PHASES)
    p.add_argument('--stages', nargs='+')
    p.add_argument('--skill')
    p.add_argument('--alias')
    p.add_argument('--target', choices=STANDARD_FILES)
    p.add_argument('--field')
    p.add_argument('--equals')
    p = sub.add_parser('resolve', help='统一解释已确认叫法；技能不直接读对照表')
    p.add_argument('--kind', choices=DATA_KINDS, required=True)
    p.add_argument('--alias', required=True)
    p = sub.add_parser('confirm', help='仅在主人明确确认本条后执行；编号从 1 开始')
    p.add_argument('--index', type=int, nargs='+', required=True)
    p.add_argument('--quote', required=True)
    p.add_argument('--time', required=True)
    args = parse_unit_args(parser, write=lambda a: a.command in ("propose", "confirm"))
    unit = args.unit
    try:
        if args.command == 'scan':
            problems = scan_path(args.path)
            for path, line, label in problems:
                print('%s:%s：%s' % (path, line, label))
            print('扫描未通过：%d 项，先隔离并请主人确认' % len(problems) if problems else '扫描通过：常见敏感写法未命中；不代表全部内容已人工核实')
            return int(bool(problems))
        if args.command == 'check':
            print(load(unit=unit)[4])
        elif args.command == 'show':
            print(show(unit=unit))
        elif args.command == 'resolve':
            print(json.dumps(resolve_data(args.kind, args.alias, unit=unit), ensure_ascii=False, indent=2))
        elif args.command == 'confirm':
            print(confirm(args, unit=unit))
        else:
            print(propose(args, unit=unit))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        # JSON 错误可能夹带输入片段；不打印原文。
        print('配置未通过：' + ('JSON 不可解析' if isinstance(exc, json.JSONDecodeError) else str(exc)), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
