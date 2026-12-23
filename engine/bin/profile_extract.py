#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。只读资料抽取候选；不自动改正式公司档案。"""
import sys
sys.dont_write_bytecode = True
import re
from trade_common import ROOT, read_document, inside, unique, main_guard
from customer import ChineseParser, parse_unit_args
from trade_common import unit_dir, unit_rel

PATTERNS = {
    '型号': r'(?:型号|model)\s*[:：=|]?\s*([A-Za-z0-9][A-Za-z0-9_. /-]{1,60})',
    '品名': r'(?:品名|产品名称|product\s*name)\s*[:：=|]?\s*([^|\n]{1,80})',
    '起订量': r'(?:起订量|MOQ)\s*[:：=|]?\s*([^|\n]{1,60})',
    '交期': r'(?:交期|交货期|lead\s*time)\s*[:：=|]?\s*([^|\n]{1,60})',
}


def extract(unit='trade'):
    folders = [unit_rel(unit, ROOT) + '/原始资料', unit_rel(unit, ROOT) + '/company-profile/产品资料']
    from adapt_config import scan_path, scan_text
    rows, seen, skipped = [], set(), []
    def emit(label, value, path, number):
        value = str(value).strip().replace('|', '\\|').replace('\n', ' ')
        if value and not scan_text(value) and not scan_text(path.relative_to(ROOT).as_posix()):
            rows.append(f'| {label} | {value} | {path.relative_to(ROOT).as_posix()}:{number} | 待确认 |')
    aliases = {'model':'型号', '型号':'型号', '型号/配置':'型号', '品名':'品名', '产品名称':'品名', 'product name':'品名',
               'moq':'起订量', '起订量':'起订量', '交期':'交期', 'lead time':'交期'}
    def table_candidates(table, path):
        header = None
        for n, values in table:
            normalized = [('' if x is None else str(x)).strip().lower().rstrip(':：') for x in values]
            matched = {i:aliases[x] for i,x in enumerate(normalized) if x in aliases}
            if len(values) == 2 and 0 in matched and 1 not in matched:
                emit(matched[0], values[1] if values[1] is not None else '', path, n)
                continue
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
            if scan_path(p):
                label = p.relative_to(ROOT).as_posix()
                if scan_text(label):
                    label = '一份资料（文件名含敏感写法）'
                notice = label + '：扫描未通过或未读取，未提炼；请遮挡并转文字后重交'
                skipped.append(notice)
                print(notice)
                continue
            text, tables, warning = read_document(p)
            if warning:
                skipped.append(p.relative_to(ROOT).as_posix() + '：' + warning)
                print(p.relative_to(ROOT).as_posix() + '：' + warning)
            for title, table in tables:
                table_candidates(((f'{title}!{n}' if title else n, values) for n, values in table), p)
            if p.suffix.lower() == '.md':
                table_candidates(((n,[v.strip() for v in line.strip().strip('|').split('|')]) for n,line in enumerate(text.splitlines(),1) if line.strip().startswith('|')),p)
            for n, line in enumerate(text.splitlines() if not tables or p.suffix.lower() == '.docx' else [], 1):
                if line.strip().startswith('|'): continue
                for label, pattern in PATTERNS.items():
                    m = re.search(pattern, line, re.I)
                    if m: emit(label, m.group(1), p, n)
    out = inside(unit_dir(unit, ROOT) / 'company-profile/_抽取草稿.md', unit_dir(unit, ROOT))
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.rename(unique(out.with_name('_抽取草稿-历史.md')))
    out.write_text('# 公司资料抽取草稿（读者：两者）\n\n只含文本候选，不代表已核实；主人确认后才可更新正式档案。表格列头与跨行关系须人工核对。\n\n'
                   '| 字段 | 候选值 | 来源 | 状态 |\n|---|---|---|---|\n' + '\n'.join(rows) +
                   '\n\n' + ('未识别到候选，请补充可读文本。\n' if not rows else '') +
                   '\n未读取项与处理建议：\n' + ('\n'.join('- ' + x for x in skipped) if skipped else '无') + '\n', encoding='utf-8')
    print(f'候选 {len(rows)} 条；正式档案未修改\n{out}')


def main():
    args = parse_unit_args(ChineseParser(description=__doc__)); extract(unit=args.unit)

if __name__ == '__main__': sys.exit(main_guard(main))
