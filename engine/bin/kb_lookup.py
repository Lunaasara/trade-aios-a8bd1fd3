#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。离线方法与纠正检索；不查询公司事实主表。知识检索取方法；产品、认证、价格查 trade/company-profile 事实主表及原件。"""
import sys
sys.dont_write_bytecode = True
import re
from customer import ChineseParser, parse_unit_args
from trade_common import ROOT, digest, main_guard, unit_dir, scope_applies, document_scope


def lookup(query, layer='all', n=5, unit='trade'):
    directory = unit_dir(unit)
    tokens = [x.casefold() for x in re.findall(r'[A-Za-z0-9_-]+|[\u3400-\u9fff]+', query)]
    if not tokens: raise ValueError('场景词不能为空')
    folders = []
    if layer in ('knowledge', 'all'):
        folders.append(ROOT / 'trade/knowledge')
        if unit != 'trade': folders.append(directory / 'knowledge')
    if layer in ('feedback', 'all'): folders.append(ROOT / 'os/memory/feedback')
    result = []
    for folder in folders:
        for path in sorted(folder.rglob('*.md')):
            if path.is_symlink() or any(p.is_symlink() for p in path.parents): continue
            if unit != 'trade' and (ROOT / 'trade/knowledge/own') in path.parents: continue
            text = path.read_text(encoding='utf-8'); lines = text.splitlines()
            if not scope_applies(document_scope(text), unit): continue
            title = next((l.lstrip('# ').strip() for l in lines if l.startswith('# ')), path.stem)
            score = sum(text.casefold().count(t) + 4 * title.casefold().count(t) for t in tokens)
            if not score: continue
            hits = [(i, l.strip()) for i, l in enumerate(lines, 1) if any(t in l.casefold() for t in tokens)]
            result.append((score, path, title, hits))
    return sorted(result, key=lambda x: (-x[0], str(x[1])))[:n]


def main():
    p = ChineseParser(description=__doc__); p.add_argument('query')
    p.add_argument('--layer', choices=['knowledge', 'feedback', 'all'], default='all')
    p.add_argument('-n', type=int, default=5); p.add_argument('--evidence', action='store_true'); a = parse_unit_args(p, write=False)
    if a.n < 1: raise ValueError('-n 必须大于 0')
    results = lookup(a.query, a.layer, a.n, unit=a.unit)
    if not results: print('无命中不等于没有；请换同义词或扩大查询范围。')
    for score, path, title, hits in results:
        print(f'{title}\n路径：{path.relative_to(ROOT)} | 得分：{score}')
        if (ROOT / 'trade/knowledge/cases') in path.parents:
            print('案例以五金工具厂为示范，方法跨行业通用；套用时把产品、认证、物流换成你的。')
        for number, line in hits[:3]: print(f'  L{number}: {line[:240]}')
        if a.evidence: print('证据 SHA-256：' + digest(path))

if __name__ == '__main__': sys.exit(main_guard(main))
