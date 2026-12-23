#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。按锚点重算节奏与全渠道节流；只读，不发送。"""
import datetime as dt
import json
import re
import sys
from pathlib import Path
import crm_store as crm
from customer import ChineseParser, parse_unit_args
from trade_common import unit_dir, unit_state_dir

SEQUENCES={'快攻7天':[0,3,5,7],'四封制14–21天':[0,6,13,21],'快序列6封30天':[0,5,11,17,23,30],
           '慢序列8封60天':[0,7,15,24,34,44,52,60],'常规30天':[0,4,11,20,29],
           '展后A+':[0,1,3,5],'展后A':[0,2,5],'展后B+':[3,7]}
DEFAULTS={'daily_new':10,'company_daily':1,'contact_interval_days':3,'daily_total':30}

def normalize_sequence(name):
    return re.sub(r'\s+','',str(name or ''))

NORMALIZED_SEQUENCES={normalize_sequence(k):v for k,v in SEQUENCES.items()}

def limits(unit="trade"):
    result=dict(DEFAULTS);p=unit_dir(unit, crm.ROOT)/'流程卡.md'
    if p.exists():
        for k in result:
            m=re.search(r'^- '+k+r'[:：]\s*(\d+)\s*$',p.read_text(encoding="utf-8"),re.M)
            if m: result[k]=int(m.group(1))
    return result

def touches(unit="trade"):
    p=unit_state_dir(unit, crm.ROOT)/'touches.jsonl'
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()] if p.exists() else []

def record_touch(account,email='',date=None,new=False,evidence='',channel='email',unit='trade'):
    p=unit_state_dir(unit, crm.ROOT)/'touches.jsonl';p.parent.mkdir(parents=True,exist_ok=True)
    row={'date':date or dt.date.today().isoformat(),'account_name':account,'email':email,'new':new,'evidence':evidence,'channel':channel}
    identity=lambda r:(r['date'],r['account_name'].casefold(),r.get('email','').casefold(),r.get('evidence',''),r.get('channel','email'))
    if not any(identity(r)==identity(row) for r in touches(unit)):
        with p.open('a', encoding='utf-8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')

def check_row(row,today=None,events=None,unit="trade"):
    today=today or dt.date.today();errors=[];out={'account':row.get('account_name',''),'口径':'计龄＝今天−基点；逾期＝今天−下次日期'}
    if not row.get('anchor_date'): return dict(out,errors=['缺基点日期，拦截'])
    try:
        anchor=dt.date.fromisoformat(row['anchor_date']);age=(today-anchor).days
        sequence=NORMALIZED_SEQUENCES.get(normalize_sequence(row.get('sequence')))
        step=int(row.get('step') or 0)
        if not sequence: raise ValueError('未知序列')
        if step<0 or step>=len(sequence): return dict(out,errors=['序列已结束或当前第几封非法，须复盘'])
        due=(anchor+dt.timedelta(days=sequence[step])).isoformat()
        out.update(anchor=anchor.isoformat(),age_days=age,expected_due=due,step=step+1)
        if row.get('age_days') and int(row['age_days'])!=age: errors.append(f'计龄差 {int(row["age_days"])-age} 天')
        if row.get('due_date')!=due: errors.append('下次日期不符，应为 '+due)
    except (ValueError,TypeError) as e:return dict(out,errors=['锚点/序列/天数无效：'+str(e)])
    events=touches(unit) if events is None else events;cap=limits(unit);daily=[r for r in events if r.get('date')==today.isoformat()]
    if len(daily)>=cap['daily_total']:errors.append('总触达封顶')
    if step==0 and sum(r.get('new',False) for r in daily)>=cap['daily_new']:errors.append('每日新开信封顶')
    if sum(r.get('account_name','').casefold()==row.get('account_name','').casefold() for r in daily)>=cap['company_daily']:errors.append('同公司触达封顶')
    for event in events:
        if event.get('email') and event['email'].casefold()==row.get('email','').casefold():
            gap=(today-dt.date.fromisoformat(event['date'])).days
            if gap<cap['contact_interval_days']:errors.append('同一联系人间隔不足');break
    if row.get('last_sent') and (today-dt.date.fromisoformat(row['last_sent'])).days<cap['contact_interval_days']:errors.append('最近触达间隔不足')
    return dict(out,errors=errors)

def audit(unit="trade"):
    rows=crm.read_rows(crm.registry_path(unit),crm.REGISTRY,unit=unit)
    reports=[check_row(r,unit=unit) for r in rows if r.get('status') not in ('归档','勿扰','降级')]
    for row in crm.view_rows(unit=unit):
        if row.get('due_date') and not row.get('last_meaningful_touch'):
            reports.append({'account':row['account_name'],'errors':['客户总表缺最近有效互动锚点，不计算计龄']})
    return reports

def main():
    a=parse_unit_args(ChineseParser(description=__doc__), write=False);reports=audit(a.unit);print(json.dumps({'limits':limits(a.unit),'rows':reports},ensure_ascii=False,indent=2));return int(any(r['errors'] for r in reports))
if __name__=='__main__':
    from trade_common import main_guard
    sys.exit(main_guard(main))
