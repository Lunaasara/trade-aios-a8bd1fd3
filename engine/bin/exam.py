#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。纠正卡回放题；结果由复核者登记，不自动假装通过。"""
import sys
sys.dont_write_bytecode = True
import json
import re
from pathlib import Path
from customer import ChineseParser, parse_unit_args
from trade_common import ROOT, stamp, inside, digest, main_guard

BASE = ROOT / 'os/memory/feedback'


def resolve_card(value, unit='trade'):
    from correction import _cards
    matches = [p for p in _cards(unit=unit) if value in (p.name, p.stem, str(p), str(p.relative_to(ROOT)))]
    if len(matches) != 1: raise ValueError('纠正卡不存在或名称不唯一')
    return inside(matches[0], BASE)


def question(path):
    text = path.read_text(encoding='utf-8')
    # Preserve the source scenario verbatim; answers stay hidden until reviewer opens the card.
    match = re.search(r'^##?\s*(?:适用场景|触发场景|场景|触发条件)[^\n]*\n(.*?)(?=^##?\s|\Z)', text, re.M | re.S)
    if not match:
        match = re.search(r'^(?:[-*]\s*)?(?:scene|scenario|trigger|场景)[：:]\s*(.+)$', text, re.M)
    title = next((l[2:] for l in text.splitlines() if l.startswith('# ')), path.stem)
    return f'题目：{title}\n场景：{match.group(1).strip() if match else title}\n请回答：此时应做什么？不应做什么？缺证据时怎样处理？'


def main():
    p = ChineseParser(description=__doc__); sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('list'); sub.add_parser('run').add_argument('card')
    a = sub.add_parser('report'); a.add_argument('card'); a.add_argument('--answer', required=True)
    a.add_argument('--result', choices=['pass', 'fail', 'pending'], default='pending'); a.add_argument('--reviewer', default='待复核'); a.add_argument('--note', default='')
    a = parse_unit_args(p, write=lambda a: a.cmd == "report")
    unit = a.unit
    if a.cmd == 'list':
        from correction import _cards
        paths = sorted(_cards(unit=unit))
        for path in paths: print(path.name + ' | ' + question(path).splitlines()[0])
        print(f'回放题 {len(paths)} 道')
    else:
        path = resolve_card(a.card,unit=unit)
        if a.cmd == 'run': print(question(path))
        else:
            if not a.answer.strip(): raise ValueError('作答不能为空')
            if a.result != 'pending' and a.reviewer == '待复核': raise ValueError('判定通过或失败必须登记复核者')
            log = ROOT / 'os/memory/exam-log.md'; log.parent.mkdir(parents=True, exist_ok=True)
            record = dict(scope='unit:' + unit, unit=unit, time=stamp(), card=path.name, sha256=digest(path), answer=a.answer, result=a.result, reviewer=a.reviewer, note=a.note)
            with log.open('a', encoding='utf-8') as f: f.write('\n```json\n' + json.dumps(record, ensure_ascii=False, indent=2) + '\n```\n')
            print('已记录作答结果：' + a.result)

if __name__ == '__main__': sys.exit(main_guard(main))
