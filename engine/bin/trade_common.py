#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。实例路径、不可覆盖写入及文件校验的共享实现。"""
import sys
sys.dont_write_bytecode = True
import datetime as dt
import hashlib
import json
import os
import re
import shutil
from pathlib import Path
from platform_compat import configure_output, linklike, replace_file

configure_output()

ROOT = Path(__file__).resolve().parents[2]
TEXT_SUFFIXES = {'.md', '.txt', '.csv', '.json', '.yaml', '.yml', '.html', '.xml', '.tsv'}


def read_document(path):
    """只读旧档，返回 (文本, [(表名, [(行号, 单元格)])], 未读说明)。不安装依赖。"""
    import csv
    import io
    import subprocess
    import zipfile
    import xml.etree.ElementTree as ET

    path = Path(path)
    suffix = path.suffix.lower()
    try:
        if suffix == '.pdf':
            executable = shutil.which('pdftotext')
            if executable:
                result = subprocess.run([executable, '-layout', str(path), '-'],
                                        capture_output=True, timeout=60)
                if result.returncode:
                    return '', [], 'PDF 未读取：pdftotext 解析失败，请检查文件是否损坏或加密。'
                text = result.stdout.decode('utf-8', errors='replace')
            else:
                try:
                    from pypdf import PdfReader
                except ImportError:
                    return '', [], 'PDF 未读取：缺少 pdftotext / pypdf；可运行 python3 -m pip install pypdf（或 macOS: brew install poppler；Debian/Ubuntu: sudo apt-get install poppler-utils）。'
                text = '\n'.join(page.extract_text() or '' for page in PdfReader(path).pages)
            return text, [], '' if text.strip() else 'PDF 未读取到文字：可能是扫描件，需先 OCR（图像文字识别）。'
        if suffix == '.xlsx':
            try:
                import openpyxl
            except ImportError:
                return '', [], 'XLSX 未读取：缺少 openpyxl；可运行 python3 -m pip install openpyxl。'
            workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
            try:
                tables = [(sheet.title, [(n, list(row)) for n, row in enumerate(sheet.values, 1)])
                          for sheet in workbook]
            finally:
                workbook.close()
            text = '\n'.join(' | '.join('' if v is None else str(v) for v in row)
                             for _, rows in tables for _, row in rows)
            return text, tables, ''
        if suffix == '.docx':
            with zipfile.ZipFile(path) as archive:
                document = ET.fromstring(archive.read('word/document.xml'))
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            def paragraph(p):
                parts = []
                for node in p.iter():
                    tag = node.tag.rsplit('}', 1)[-1]
                    if tag == 't': parts.append(node.text or '')
                    elif tag == 'tab': parts.append('\t')
                    elif tag in {'br', 'cr'}: parts.append('\n')
                return ''.join(parts)
            text = '\n'.join(paragraph(p) for p in document.findall('.//w:p', ns))
            tables = []
            for i, table in enumerate(document.findall('.//w:tbl', ns), 1):
                rows = [(n, [' '.join(paragraph(p) for p in c.findall('.//w:p', ns))
                              for c in row.findall('w:tc', ns)])
                        for n, row in enumerate(table.findall('w:tr', ns), 1)]
                tables.append((f'表{i}', rows))
            return text, tables, ''
        raw = path.read_bytes()
        if suffix not in TEXT_SUFFIXES:
            try:
                raw[:4096].decode('utf-8-sig')
                is_text = b'\0' not in raw[:4096]
            except UnicodeError:
                is_text = False
            if not is_text:
                return '', [], f'{suffix or "无扩展名二进制"} 未读取：不支持此类型，请提供 PDF、XLSX、CSV、DOCX 或文本副本。'
        encodings = ('utf-16',) if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else ('utf-8-sig', 'gb18030')
        for encoding in encodings:
            try:
                text = raw.decode(encoding)
                break
            except UnicodeError:
                continue
        else:
            return '', [], '文本未读取：无法识别编码，请提供 UTF-8 文本副本。'
        tables = []
        if suffix in {'.csv', '.tsv'}:
            try:
                dialect = csv.Sniffer().sniff(text[:8192], delimiters=',;\t')
                rows = csv.reader(io.StringIO(text), dialect)
            except csv.Error:
                rows = csv.reader(io.StringIO(text), delimiter='\t' if suffix == '.tsv' else ',')
            tables = [('', list(enumerate(rows, 1)))]
        return text, tables, ''
    except Exception as exc:
        return '', [], f'{suffix or "文本"} 未读取：{type(exc).__name__}，请检查文件是否可读、损坏或加密。'


def stamp():
    return dt.datetime.now().astimezone().strftime('%Y%m%dT%H%M%S%f')


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def inside(value, base=ROOT):
    p = Path(value).expanduser()
    p = p if p.is_absolute() else ROOT / p
    # Refuse symlink traversal even if the current link points inside.
    if any(linklike(q) for q in (p, *p.parents)):
        raise ValueError('目标路径不得经过符号链接：' + str(p))
    p = p.resolve()
    if p == base.resolve() or base.resolve() not in p.parents:
        raise ValueError('目标必须位于 ' + str(base))
    return p


def unique(path):
    path = Path(path)
    candidate, n = path, 1
    while candidate.exists() or candidate.is_symlink():
        candidate = path.with_name(f'{path.stem}-{n}{path.suffix}')
        n += 1
    return candidate


def copy_new(src, dst):
    dst = unique(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with src.open('rb') as source, dst.open('xb') as target:
        shutil.copyfileobj(source, target)
    if digest(src) != digest(dst):
        raise ValueError('复制校验失败，保留两份文件：' + str(dst))
    return dst


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.writing-' + stamp())
    with tmp.open('x', encoding='utf-8') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')
    replace_file(tmp, path)


def safe_name(value):
    value = str(value).strip()
    if not value or value in {'.', '..'} or re.search(r'[/\\\x00-\x1f]', value):
        raise ValueError('名称不能为空或包含路径分隔符、控制字符')
    return value


def main_guard(fn):
    try:
        return fn() or 0
    except (OSError, ValueError, UnicodeError, KeyError, TypeError, ArithmeticError) as e:
        print('未完成：' + str(e), file=sys.stderr)
        return 1


# 业务部定位只由调用参数决定；不写会话全局值，不读取环境变量选择业务部。
def _unit_path(relative, root):
    root = Path(root).resolve()
    p = Path(relative)
    if p.is_absolute() or '..' in p.parts or not p.parts:
        raise ValueError('业务部目录必须是实例内的相对路径')
    candidate = root / p
    if any(linklike(q) for q in (candidate, *candidate.parents)):
        raise ValueError('业务部路径不得经过符号链接：' + str(relative))
    if root not in candidate.resolve().parents:
        raise ValueError('业务部目录越出实例')
    return candidate


def unit_registry(root=ROOT):
    """缺登记表即原单部形态；损坏登记表一律报错，不回退。"""
    root = Path(root)
    path = _unit_path('os/config/units.json', root)
    if not path.exists():
        answers_path = _unit_path('os/answers.json', root)
        answers = json.loads(answers_path.read_text(encoding='utf-8')) if answers_path.exists() else {}
        return {'version': 1, 'default': 'trade', 'units': [
            {'id': 'trade', 'name': answers.get('default_unit_name', '主业务部'), 'dir': 'trade', 'status': 'active',
             'products': [], 'markets': []}]}
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or data.get('version') != 1 or data.get('default') != 'trade':
        raise ValueError('业务部登记表格式错误：version 须为 1，default 须为 trade')
    rows = data.get('units')
    if not isinstance(rows, list) or not rows:
        raise ValueError('业务部登记表缺少 units')
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('业务部条目必须是对象')
        ident = row.get('id')
        if not isinstance(ident, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', ident):
            raise ValueError('非法业务部代号')
        if ident in seen:
            raise ValueError('业务部代号重复：' + ident)
        seen.add(ident)
        expected = 'trade' if ident == 'trade' else 'units/' + ident
        if row.get('dir') != expected:
            raise ValueError('业务部目录与代号不一致：' + ident)
        directory = _unit_path(row['dir'], root)
        if not directory.is_dir():
            raise ValueError('登记的业务部目录不存在：' + row['dir'])
        if row.get('status', 'active') not in ('active', 'archived'):
            raise ValueError('业务部状态非法：' + ident)
        if ident == 'trade' and row.get('status', 'active') != 'active':
            raise ValueError('缺省主业务部不能停用')
        if not isinstance(row.get('name'), str) or not row['name'].strip():
            raise ValueError('业务部名称为空：' + ident)
    if 'trade' not in seen:
        raise ValueError('登记表缺少主业务部 trade')
    return data


def unit_dir(unit='trade', root=ROOT, allow_archived=False):
    if not isinstance(unit, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', unit):
        raise ValueError('非法或含糊的业务部；需问主人')
    row = next((r for r in unit_registry(root)['units'] if r['id'] == unit), None)
    if row is None:
        raise ValueError('未登记业务部 ' + unit + '；需问主人')
    if row.get('status', 'active') != 'active' and not allow_archived:
        raise ValueError('业务部已停用：' + unit)
    return _unit_path(row['dir'], root)


def unit_rel(unit='trade', root=ROOT):
    return unit_dir(unit, root).relative_to(Path(root).resolve()).as_posix()


def unit_state_dir(unit='trade', root=ROOT):
    unit_dir(unit, root)
    return _unit_path('os/state' if unit == 'trade' else 'os/state/units/' + unit, root)


def _clue_terms(value):
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return [v.strip() for v in re.split(r'[,，、;；\n]', str(value or '')) if v.strip()]


def _unit_clues(row, root):
    """只看身份/意向产品线索，不读价格、承诺或客户正文。"""
    import csv
    directory = unit_dir(row['id'], root)
    customers = set()
    products = set(_clue_terms(row.get('products', [])))
    if row['id'] == 'trade':
        answers_path = Path(root) / 'os/answers.json'
        answers = json.loads(answers_path.read_text(encoding="utf-8")) if answers_path.exists() else {}
        products.update(_clue_terms(answers.get('main_products', '')))
    clients = directory / 'clients'
    for path in clients.glob('*.md'):
        if path.is_symlink():
            continue
        text = path.read_text(encoding='utf-8')
        if text.startswith('---\n') and '\n---' in text[4:]:
            head = text[4:].split('\n---', 1)[0]
            customers.update(m.group(1).strip() for m in re.finditer(r'^(?:name|domain):\s*(.+)$', head, re.M))
    table = clients / '客户总表.csv'
    if table.is_file() and not table.is_symlink():
        with table.open(encoding='utf-8-sig', newline='') as stream:
            for record in csv.DictReader(stream):
                for key in ('account_name', '公司 account_name', '公司', 'website', '官网 website', '官网'):
                    if record.get(key): customers.add(record[key].strip())
    return {'customer': customers, 'product': products,
            'task': set(_clue_terms(row.get('tasks', []))) | {row['name']}}


def resolve_unit(unit=None, text='', root=ROOT, customer=None, product=None, task=None, write=False):
    if unit is not None:
        unit_dir(unit, root)
        return unit
    rows = [r for r in unit_registry(root)['units'] if r.get('status', 'active') == 'active']
    if write and len(rows) >= 2:
        raise ValueError('需问主人当前业务部；写入命令必须显式传 --unit')
    if not text and customer is None and product is None and task is None:
        unit_dir('trade', root)
        return 'trade'
    if len(rows) == 1:
        return rows[0]['id']
    matches = []
    clues = {r['id']: _unit_clues(r, root) for r in rows}
    def hits(needle, words):
        hay = str(needle).casefold()
        for word in words:
            word = str(word).strip().casefold()
            if re.search(r'[\u3400-\u9fff]', word):
                if len(word) >= 2 and word in hay:
                    return True
            elif len(word) >= 3 and re.search(r'(?<![a-z0-9_])' + re.escape(word) + r'(?![a-z0-9_])', hay):
                return True
        return False
    for category, value in [('customer', customer), ('product', product), ('task', task)]:
        if value is not None:
            found = {i for i, categories in clues.items() if hits(value, categories[category])}
            if len(found) != 1:
                raise ValueError('需问主人：' + category + '线索归属不明或跨部同名')
            matches.append(found)
    if text:
        for category in ('customer', 'product', 'task'):
            found = {i for i, categories in clues.items() if hits(text, categories[category])}
            if len(found) > 1:
                raise ValueError('需问主人：' + category + '线索对应多个业务部')
            if found:
                matches.append(found)
    combined = set().union(*matches) if matches else set()
    if len(combined) != 1:
        raise ValueError('需问主人：客户、产品、任务线索冲突' if combined else '需问主人：没有唯一业务部线索')
    return combined.pop()


def price_paths(root=ROOT):
    """登记全体价目；旧外部主部价目仍保留，未知业务部及串部路径报错。"""
    root = Path(root).resolve()
    path = _unit_path('os/answers.json', root)
    answers = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    configured = answers.get('unit_price_files', {})
    if not isinstance(configured, dict):
        raise ValueError('unit_price_files 必须是业务部与价目路径的对应表')
    rows = unit_registry(root)['units']
    ids = {r['id'] for r in rows}
    if set(configured) - ids:
        raise ValueError('价目登记含未登记业务部')
    result = {}
    for row in rows:
        ident = row['id']
        value = configured.get(ident, row['dir'] + '/company-profile/price-tiers.md')
        if ident == 'trade':
            default = 'trade/company-profile/price-tiers.md'
            legacy = answers.get('price_file', default)
            mapped = configured.get('trade', default)
            if legacy != mapped and legacy != default and mapped != default:
                raise ValueError('主业务部两份价目路径配置冲突，需问主人确认')
            value = mapped if mapped != default else legacy
        if not isinstance(value, str) or not value.strip() or any(c in value for c in '\n\r\0'):
            raise ValueError('价目路径无效：' + ident)
        p = Path(value).expanduser()
        p = p if p.is_absolute() else root / p
        # 旧主部可显式配置 ../外部价目；保留该单部接口，但新部不得跳出。
        if (ident != 'trade' and '..' in p.parts) or any(linklike(q) for q in (p, *p.parents)):
            raise ValueError('新部价目不得含上级跳转，所有价目不得为符号链接')
        p = p.resolve()
        for other in rows:
            if other['id'] != ident:
                other_dir = _unit_path(other['dir'], root)
                if p == other_dir or other_dir in p.parents:
                    raise ValueError('价目路径跨入其他业务部：' + ident)
        if ident != 'trade' and _unit_path(row['dir'], root) not in p.parents:
            raise ValueError('新业务部价目必须位于本部目录：' + ident)
        result[ident] = p
    if len(set(result.values())) != len(result):
        raise ValueError('不同业务部不得共用价目文件')
    return result


def scope_applies(scope, unit='trade', root=ROOT):
    unit_dir(unit, root)
    value = str(scope or 'global').strip()
    if value in ('global', '全公司', 'personal', '个人偏好'):
        return True
    if not _unit_path('os/config/units.json', root).exists():
        return True  # 旧单部自由填写的场景标签仍按全局取回。
    return value in (unit, 'unit:' + unit, '业务部:' + unit, '业务部：' + unit)


def scoped_entries(entries, unit='trade', root=ROOT):
    return [e for e in entries if scope_applies(e.get('scope', e.get('适用范围')), unit, root)]


def document_scope(text):
    # 新记录在 frontmatter 保存机器字段；旧正文的适用场景不是业务部标签。
    if text.startswith('---\n') and '\n---' in text[4:]:
        head = text[4:].split('\n---', 1)[0]
        match = re.search(r'^(?:scope|适用范围)\s*[:：]\s*(.*?)\s*$', head, re.M)
        if match:
            return match.group(1)
    return 'global'
