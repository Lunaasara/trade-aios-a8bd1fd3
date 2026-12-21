#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。复用客户待办逻辑的一页早报；不写入任何业务文件。"""
import sys
sys.dont_write_bytecode = True
import argparse
import datetime as dt
import re
from pathlib import Path
from customer import ChineseParser, date_value, format_today, today_items, parse_unit_args
from trade_common import unit_state_dir

ROOT = Path(__file__).resolve().parents[2]


def weekly_corrections(unit='trade'):
    today = dt.date.today()
    monday = today - dt.timedelta(days=today.weekday())
    count = 0
    from correction import _cards
    for path in _cards(unit=unit):
        # 纠正工具按创建日命名；不以最近修改时间冒充新增时间。
        match = re.match(r'^(\d{4}-\d{2}-\d{2})(?:-|\.)', path.name)
        if match is None:
            match = re.search(r'^date:\s*(\d{4}-\d{2}-\d{2})\s*$', path.read_text(encoding='utf-8'), re.M)
        if match:
            try:
                created = dt.date.fromisoformat(date_value(match.group(1)))
            except (ValueError, argparse.ArgumentTypeError):
                continue
            if monday <= created <= today:
                count += 1
    return count


def pending_updates():
    path = ROOT / 'os' / 'pending-merges.md'
    if not path.exists():
        return 0
    text = path.read_text(encoding='utf-8')
    count = 0
    has_entries = False
    for line in text.splitlines():
        if re.match(r'^\s*[-*]\s+\[[xX]\]', line):
            has_entries = True
            continue
        if re.match(r'^\s*[-*]\s+(?:【安全类】|【普通】|\[ \])', line):
            has_entries = True
            if not re.search(r'已合并|已完成|已取消', line):
                count += 1
        elif re.match(r'^\s*[-*]\s+.*\.new\b', line):
            has_entries = True
            if not re.search(r'已合并|已完成|已取消', line):
                count += 1
    if has_entries:
        return count
    match = re.search(r'(?:现在共有|未合并更新[：: ]*|待合并更新[：: ]*)(\d+)\s*份?', text)
    return int(match.group(1)) if match else 0


def main(argv=None):
    args = parse_unit_args(ChineseParser(description='查看当前业务部到期承诺、今日跟进、本周纠正卡和待合并更新'), argv, write=False)
    unit = args.unit
    try:
        from muse_common import read_json, STATE, sync_status, enabled
        health = read_json(unit_state_dir(unit, ROOT) / 'health-latest.json')
        score = str(health['score']) + '/100' if 'score' in health else '未体检'
        muse = ('镜像新鲜' if sync_status(unit=unit)['fresh'] else '待同步') if enabled() else '未启用'
        print('健康：' + score + '｜Muse：' + muse)
        lines = format_today(*today_items(unit=unit))
        from cadence_check import audit
        for issue in audit(unit=unit):
            if issue['errors']: lines.append('节奏待核：'+issue['account']+'｜'+'；'.join(issue['errors']))
        corrections = weekly_corrections(unit=unit)
        pending = pending_updates()
        if not lines and not corrections and not pending:
            print('今天没有要你处理的事')
            return 0
        print('今日早报｜' + dt.date.today().isoformat())
        if lines:
            print('\n'.join(lines))
        print('本周新增纠正卡：{} 张'.format(corrections))
        print('未合并更新：{} 份'.format(pending))
        return 0
    except (OSError, UnicodeError, ValueError) as exc:
        message = str(exc) if isinstance(exc, ValueError) else '无法读取文件，请检查权限与 UTF-8 编码'
        print('早报未完成：' + message, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
