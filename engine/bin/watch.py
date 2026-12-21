#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。客户监控清单与信号入卡；本工具不联网。"""
import csv
import datetime as dt
import json
import sys
import customer as c

def plan(unit="trade"):
    p=c.clients_dir(unit)/'监控清单.csv'
    rows=list(csv.DictReader(p.open(encoding='utf-8-sig'))) if p.exists() else []
    tasks=[]
    for row in rows:
        for kind,col,engine in [('官网变化','官网','muse'),('新品发布','新品页','muse'),('社媒/X 动态','领英','grok')]:
            tasks.append({'客户':row.get('客户',''),'检查':kind,'入口':row.get(col,''),'关键词':row.get('关键词',''),'建议引擎':engine,
                          '提示':'核原文、日期、链接；检查融资、扩张、招聘采购、新开市场、换供应商迹象；无变化也留回执'})
    return {'week':dt.date.today().strftime('%G-W%V'),'tasks':tasks,'boundary':'本工具不联网；AI 按清单检查后 record；缺席需声明顶替及未核项'}

def record(name,signal,level,evidence,date,unit="trade"):
    path,data,body=c.find_card(name,unit=unit)
    action={'low':'进入跟进提醒：核实信号与采购相关性','medium':'机会分析：核对需求、供应链与我方匹配','high':'人工审核：确认触发窗口后更新策略'}[level]
    line=f'- {date}｜{level}｜{signal}｜证据：{evidence}｜建议：{action}'
    lines=body.rstrip().splitlines();heading='## 动态'
    if heading not in lines: lines+=['',heading]
    start=lines.index(heading)+1;end=next((i for i in range(start,len(lines)) if lines[i].startswith('## ')),len(lines));lines.insert(end,line)
    c.save_card(path,data,'\n'.join(lines)+'\n')
    return {'recorded':name,'next':action,'status':'信号已记录，策略与发送待人工审核'}

def main():
    p=c.ChineseParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True);sub.add_parser('plan')
    r=sub.add_parser('record');r.add_argument('name');r.add_argument('signal');r.add_argument('--level',choices=['low','medium','high'],required=True);r.add_argument('--evidence',type=c.single_line,required=True);r.add_argument('--date',type=c.date_value,default=dt.date.today().isoformat())
    a=c.parse_unit_args(p, write=lambda a: a.cmd == "record");print(json.dumps(plan(a.unit) if a.cmd=='plan' else record(a.name,a.signal,a.level,a.evidence,a.date,unit=a.unit),ensure_ascii=False,indent=2))
if __name__=='__main__':
    from trade_common import main_guard
    if 'record' in sys.argv[1:]:
        from crm_store import write_lock
        with write_lock(unit=c.cli_unit()[0]):sys.exit(main_guard(main))
    sys.exit(main_guard(main))
