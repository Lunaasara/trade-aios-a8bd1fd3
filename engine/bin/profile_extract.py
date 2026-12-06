#!/usr/bin/env python3
"""读者：两者。只读资料抽取候选；不自动改正式公司档案。"""
import sys
sys.dont_write_bytecode = True
import re
import csv
import io
from trade_common import ROOT, TEXT_SUFFIXES, inside, unique, main_guard
from customer import ChineseParser

PATTERNS = {
    '型号': r'(?:型号|model)\s*[:：=|]?\s*([A-Za-z0-9][A-Za-z0-9_. /-]{1,60})',
    '品名': r'(?:品名|产品名称|product\s*name)\s*[:：=|]?\s*([^|\n]{1,80})',
    '起订量': r'(?:起订量|MOQ)\s*[:：=|]?\s*([^|\n]{1,60})',
    '交期': r'(?:交期|交货期|lead\s*time)\s*[:：=|]?\s*([^|\n]{1,60})',
}


def extract():
    folders = ['trade/原始资料', 'trade/company-profile/产品资料', 'trade/outputs/quotes']
    rows, seen, skipped = [], set(), []
    def emit(label, value, path, number):
        value = str(value).strip().replace('|', '\\|').replace('\n', ' ')
        if value:
            rows.append(f'| {label} | {value} | {path.relative_to(ROOT)}:{number} | 待确认 |')
    aliases = {'model':'型号', '型号':'型号', '型号/配置':'型号', '品名':'品名', '产品名称':'品名', 'product name':'品名',
               'moq':'起订量', '起订量':'起订量', '交期':'交期', 'lead time':'交期'}
    def table_candidates(table, path):
        header = None
        for n, values in table:
            normalized = [str(x or '').strip().lower() for x in values]
            matched = {i:aliases[x] for i,x in enumerate(normalized) if x in aliases}
            if matched:
                header = matched; continue
            if header and any(v.strip('-: ') for v in normalized):
                for i,label in header.items():
                    if i < len(values) and values[i] is not None: emit(label, values[i], path, n)
    for folder in folders:
        for p in sorted((ROOT / folder).rglob('*')):
            if not p.is_file() or p.is_symlink() or any(q.is_symlink() for q in p.parents): continue
            if p in seen or any(x.startswith('_') for x in p.relative_to(ROOT / folder).parts): continue
            seen.add(p)
            if p.suffix.lower() == '.xlsx':
                try:
                    import openpyxl
                except ImportError:
                    skipped.append(str(p.relative_to(ROOT)) + '（可选 openpyxl 未安装）'); continue
                workbook = openpyxl.load_workbook(p, read_only=True, data_only=True)
                try:
                    for sheet in workbook:
                        table_candidates(((str(sheet.title) + '!' + str(n), list(row)) for n,row in enumerate(sheet.values,1)), p)
                finally: workbook.close()
                continue
            if p.suffix.lower() not in TEXT_SUFFIXES:
                skipped.append(str(p.relative_to(ROOT))); continue
            text = p.read_text(encoding='utf-8-sig', errors='replace')
            if p.suffix.lower() in {'.csv', '.tsv'}:
                table_candidates(enumerate(csv.reader(io.StringIO(text), delimiter='\t' if p.suffix.lower()=='.tsv' else ','),1), p)
            elif p.suffix.lower() == '.md':
                table_candidates(((n,[v.strip() for v in line.strip().strip('|').split('|')]) for n,line in enumerate(text.splitlines(),1) if line.strip().startswith('|')),p)
            for n, line in enumerate(text.splitlines(), 1):
                if line.strip().startswith('|'): continue
                for label, pattern in PATTERNS.items():
                    m = re.search(pattern, line, re.I)
                    if m: emit(label, m.group(1), p, n)
    out = inside('trade/company-profile/_抽取草稿.md', ROOT / 'trade')
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.rename(unique(out.with_name('_抽取草稿-历史.md')))
    out.write_text('# 公司资料抽取草稿（读者：两者）\n\n只含文本候选，不代表已核实；主人确认后才可更新正式档案。表格列头与跨行关系须人工核对。\n\n'
                   '| 字段 | 候选值 | 来源 | 状态 |\n|---|---|---|---|\n' + '\n'.join(rows) +
                   '\n\n' + ('未识别到候选，请补充可读文本。\n' if not rows else '') +
                   '\n未解析的非文本文件（需另行转文本）：\n' + '\n'.join('- ' + x for x in skipped) + '\n', encoding='utf-8')
    print(f'候选 {len(rows)} 条；正式档案未修改\n{out}')


def main():
    ChineseParser(description=__doc__).parse_args(); extract()

if __name__ == '__main__': sys.exit(main_guard(main))
