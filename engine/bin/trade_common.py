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
    if any(q.is_symlink() for q in (p, *p.parents)):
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
    os.replace(tmp, path)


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
