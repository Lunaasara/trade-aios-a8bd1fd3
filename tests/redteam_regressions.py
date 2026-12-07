#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。红队修复回归：真实文档读取、降级、第四反射部署和命令扫描。"""
import csv
import importlib.util
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


def pdf_bytes():
    stream = b'BT /F1 12 Tf 72 720 Td (Model: PDF-42) Tj 0 -20 Td (MOQ: 42) Tj ET'
    objects = [b'<< /Type /Catalog /Pages 2 0 R >>',
               b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
               b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
               b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
               b'<< /Length ' + str(len(stream)).encode() + b' >>\nstream\n' + stream + b'\nendstream']
    result = b'%PDF-1.4\n'; offsets = [0]
    for n, obj in enumerate(objects, 1):
        offsets.append(len(result)); result += f'{n} 0 obj\n'.encode() + obj + b'\nendobj\n'
    xref = len(result)
    result += b'xref\n0 6\n0000000000 65535 f \n'
    result += b''.join(f'{offset:010} 00000 n \n'.encode() for offset in offsets[1:])
    return result + f'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()


def xlsx(path):
    files = {
        '[Content_Types].xml': '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>',
        '_rels/.rels': '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        'xl/workbook.xml': '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="商品" sheetId="1" r:id="rId1"/></sheets></workbook>',
        'xl/_rels/workbook.xml.rels': '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>',
        'xl/worksheets/sheet1.xml': '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>model</t></is></c><c r="B1" t="inlineStr"><is><t>MOQ</t></is></c></row><row r="2"><c r="A2" t="inlineStr"><is><t>XLSX-43</t></is></c><c r="B2"><v>43</v></c></row></sheetData></worksheet>'}
    with zipfile.ZipFile(path, 'w') as z:
        for name, content in files.items():
            if name == 'xl/worksheets/sheet1.xml':
                content = content.replace('</sheetData>', '<row r="3"><c r="A3" t="inlineStr"><is><t>型号</t></is></c><c r="B3" t="inlineStr"><is><t>VXLSX-46</t></is></c></row></sheetData>')
            z.writestr(name, content)


def suite(t, instance):
    expert = instance / 'os/profile/expert-map.md'
    t.verify('新装专家六席与流程卡实际存在', expert.is_file() and
             all(x in expert.read_text() for x in ('背调', '报价', '认证', '物流', '谈判', '视觉')) and
             (instance / 'trade/流程卡.md').is_file())
    for path in (instance / 'os/skills').glob('ft-*/SKILL.md'):
        text = path.read_text()
        t.verify('部署技能反射与留痕 ' + path.parent.name, all(x in text for x in (
            '第四反射', '参考知识：<文件名或无命中>', '专家留痕：<匹配谁/用了哪条判据/改了哪一处，或未触发>')))
    raw = instance / 'trade/原始资料/文档回归'; raw.mkdir(parents=True)
    (raw / 'a.csv').write_text('型号,品名,MOQ,交期\nCSV-41,产品,41,待确认\n', encoding='utf-8-sig')
    (raw / 'b.pdf').write_bytes(pdf_bytes())
    xlsx(raw / 'c.xlsx')
    (raw / 'vertical.csv').write_text('型号,VCSV-45\nMOQ,45\n', encoding='utf-8')
    with zipfile.ZipFile(raw / 'd.docx', 'w') as z:
        z.writestr('word/document.xml', '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>型号: DOCX-44</w:t></w:r></w:p><w:tbl><w:tr><w:tc><w:p><w:r><w:t>MOQ</w:t></w:r></w:p></w:tc></w:tr><w:tr><w:tc><w:p><w:r><w:t>44</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:body></w:document>')
    with zipfile.ZipFile(raw / 'breaks.docx', 'w') as z:
        z.writestr('word/document.xml', '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>型号: DOCX-BR-47</w:t><w:br/><w:t>MOQ:</w:t><w:tab/><w:t>47</w:t></w:r></w:p><w:tbl><w:tr><w:tc><w:p><w:r><w:t>型号</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>VDOCX-48</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:body></w:document>')
    before = {p.name: p.read_bytes() for p in raw.iterdir()}
    result = t.run(instance, 'organize', 'scan', raw)
    t.expect('四格式扫描不中断', result)
    suggestion = max((instance / 'trade/原始资料').glob('_归位建议-*.csv'))
    rows = list(csv.DictReader(suggestion.open(encoding='utf-8-sig')))
    t.verify('DOCX 与 CSV 由正文关键词分类', all(r['category'] == '产品' for r in rows if Path(r['source']).suffix in {'.docx', '.csv'}))
    result = t.run(instance, 'profile_extract'); t.expect('四格式抽取不中断', result)
    draft = (instance / 'trade/company-profile/_抽取草稿.md').read_text()
    t.verify('DOCX 段落和表格及 CSV 均抽取', all(x in draft for x in ('DOCX-44', 'CSV-41', '| 起订量 | 44 |')))
    t.verify('竖式键值规格表可抽取', 'VCSV-45' in draft and '| 起订量 | 45 |' in draft)
    t.verify('DOCX 竖表与手动换行不拼错型号', all(x in draft for x in ('| 型号 | DOCX-BR-47 |', '| 起订量 | 47 |', '| 型号 | VDOCX-48 |')))
    has_xlsx = importlib.util.find_spec('openpyxl') is not None
    has_pypdf = importlib.util.find_spec('pypdf') is not None
    has_poppler = shutil.which('pdftotext') is not None
    t.verify('PDF 实际读取或准确提示依赖', 'PDF-42' in draft if has_poppler or has_pypdf else 'pip install pypdf' in result.stdout)
    t.verify('XLSX 实际读取或准确提示依赖', 'XLSX-43' in draft if has_xlsx else 'pip install openpyxl' in result.stdout)
    if has_xlsx:
        t.verify('XLSX 竖式键值表可抽取', '| 型号 | VXLSX-46 |' in draft)
    t.verify('扫描抽取源文件只读', before == {p.name: p.read_bytes() for p in raw.iterdir()})
    spec = importlib.util.spec_from_file_location('document_reader_test', instance / 'os/bin/trade_common.py')
    common = importlib.util.module_from_spec(spec); spec.loader.exec_module(common)
    for encoding in ('gb18030', 'utf-16'):
        path = raw / ('encoded-' + encoding + '.csv')
        content = '型号,MOQ\nAB-12,500\n\n'
        path.write_bytes(content.encode(encoding))
        text, _, warning = common.read_document(path)
        t.verify('CSV 编码不会静默误读 ' + encoding, text == content and not warning)
    with mock.patch.object(common.shutil, 'which', return_value=None), mock.patch.dict(sys.modules, {'pypdf': None, 'openpyxl': None}):
        for filename, command in [('b.pdf', 'pip install pypdf'), ('c.xlsx', 'pip install openpyxl')]:
            text, tables, warning = common.read_document(raw / filename)
            t.verify('缺依赖温和降级 ' + filename, not text and not tables and command in warning and '未读取' in warning)
    if has_pypdf:
        with mock.patch.object(common.shutil, 'which', return_value=None):
            text, _, warning = common.read_document(raw / 'b.pdf')
            t.verify('无 pdftotext 时真实 pypdf 后备', 'PDF-42' in text and not warning, warning)
    with mock.patch.object(common.shutil, 'which', return_value='/mock/pdftotext'), mock.patch('subprocess.run', return_value=subprocess.CompletedProcess([], 0, b'Model: FIRST-PDF', b'')) as run:
        text, _, warning = common.read_document(raw / 'b.pdf')
        t.verify('pdftotext 优先且参数不经 shell', 'FIRST-PDF' in text and run.call_args.args[0][0] == '/mock/pdftotext' and not run.call_args.kwargs.get('shell'))
    (raw / 'bad.docx').write_bytes(b'not a document')
    t.expect('损坏文档跳过并明示', t.run(instance, 'profile_extract'), includes=('bad.docx', '未读取'))
    case = instance / 'trade/knowledge/cases/README.md'
    t.verify('安装案例跨行业提示', '案例以五金工具厂为示范，方法跨行业通用；套用时把产品、认证、物流换成你的' in case.read_text())
    t.expect('cases 命中提示行业适配', t.run(instance, 'kb_lookup', '低信息只问最低价', '--layer', 'knowledge'), includes=('案例以五金工具厂为示范',))
    import check_docs_cmds
    fixture = instance / '命令检查'; fixture.mkdir(); (fixture / 'engine/bin').mkdir(parents=True)
    (fixture / 'engine/bin/ok.py').write_text('')
    (fixture / 'README.md').write_text('python3 os/bin/ok.py\n`python3 os/bin/missing.py`\n')
    count, errors = check_docs_cmds.check(fixture)
    t.verify('文档命令检查确实拦截不存在入口', count == 2 and len(errors) == 1 and 'README.md:2' in errors[0])
