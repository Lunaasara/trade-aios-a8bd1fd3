#!/usr/bin/env python3
"""读者：两者。仅从台账读取，生成单文件静态看板；不修改业务数据。"""
import sys
sys.dont_write_bytecode = True
import datetime as dt
import html
import json
from customer import ChineseParser, cards, today_items, format_today
from morning_brief import weekly_corrections
from trade_common import ROOT, inside, main_guard


def main():
    ChineseParser(description=__doc__).parse_args()
    items = today_items(); sections = [('今天该跟谁 · 到期承诺', format_today(*items))]
    ball = []
    for path, data, body in cards():
        if data.get('ball') == 'us': ball.append(data['name'] + '：' + (data.get('next_action') or '下一步待补'))
    sections.append(('球在我方的客户', ball))
    sections.append(('本周新纠正卡', [str(weekly_corrections()) + ' 张']))
    pending = sum(json.loads(p.read_text(encoding='utf-8')).get('status') == 'pending'
                  for p in (ROOT / 'os/inbox/pending').glob('*/meta.json'))
    sections.append(('收件门待处理', [str(pending) + ' 项']))
    content = ''.join('<section><h2>' + html.escape(title) + '</h2><ul>' + ''.join('<li>' + html.escape(str(l)) + '</li>' for l in (lines or ['暂无'])) + '</ul></section>' for title, lines in sections)
    page = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>外贸看板</title><style>body{font:17px/1.7 system-ui;margin:auto;padding:24px;max-width:960px;background:#f5f6f8;color:#16212b}section{background:white;padding:16px 24px;margin:16px 0;border-radius:12px}h1{font-size:28px}h2{font-size:21px}li{overflow-wrap:anywhere}</style><h1>外贸看板</h1><p>' + dt.date.today().isoformat() + ' · 本地只读快照</p>' + content + '</html>'
    out = inside('trade/outputs/看板.html', ROOT / 'trade'); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(page, encoding='utf-8')
    print(out)

if __name__ == '__main__': sys.exit(main_guard(main))
