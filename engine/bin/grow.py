#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。成长报告与建议只进收件门；不自动改规则、技能或主人资料。"""
import sys
sys.dont_write_bytecode = True
import argparse
import datetime as dt
import re
from health import exam_records
from muse_common import *
from trade_common import main_guard, unique, unit_dir, unit_state_dir, scoped_entries
from customer import parse_unit_args
from correction import _cards


def weekly(unit="trade"):
    state = unit_state_dir(unit, ROOT)
    since=dt.datetime.now().timestamp()-7*86400
    cards=[p for p in _cards(unit=unit) if p.stat().st_mtime>=since]
    exams=[r for r in exam_records(unit=unit) if age(r.get('time'))<=168]
    failed=[r for r in exams if r.get('result')=='fail']
    previous=read_json(state/'grow-weekly.json');book=scoped_entries(read_json(ROOT/'os/muse/errorbook.json').get('entries',[]),unit,ROOT)
    new=[e for e in book if previous.get('errors',{}).get(e['id'])!=sha(json.dumps(e,sort_keys=True))]
    heartbeat_state=export_state(unit,'inquiry','muse')
    hb=read_json(heartbeat_state/'muse-heartbeat-received.json') or read_json(heartbeat_state/'muse-heartbeat.json')
    lines=['# 成长周报（读者：两者）','','状态：候选，待主人确认；自报不等于已学会。','','## 学到了什么']
    lines+=['- 新增或变动纠正卡：'+p.name+'；来源 hash '+sha(p.read_bytes()) for p in cards] or ['- 本周没有新纠正证据。']
    for p in cards:
        snippets=[line for line in text(p).splitlines() if re.search(r'(主人原话|原话|场景|怎么改|改动|下次|触发|正确做法|change|next)[：:]',line)]
        lines+=['  '+line for line in snippets[:6]]
    lines+=['- 考题失败：'+str(r.get('card'))+'；复核者：'+str(r.get('reviewer')) for r in failed]
    lines+=['- 错题新增或变化：'+e['id']+' '+e['description'] for e in new]
    lines+=['- Muse 心跳：'+('已收到，内容待本地核实' if hb else '未收到；不能据此判断运行正常'),'', '## 哪些技能该改',
            '- 将失败场景与相关技能逐项对照；先补取证与回归题，不能仅删规则消除失败。']
    for p in cards:
        refs=re.findall(r'(?:os/)?skills/([a-z0-9_-]+)',text(p))
        lines+=['- 候选技能：'+name+'；依据纠正卡 '+p.name for name in refs]
    lines+=['','## 规则建议草案','- 建议为本周反复出现的错型补一条检测与反例；以纠正卡原话和独立复核为准。',
            '- 主人确认前，仅保存候选补丁与测试，不改规则、技能、主人资料。']
    lines+=['- '+e['id']+' 建议：'+e['answer']+'；用题目“'+e['question']+'”验收。' for e in new]
    from adapt import score
    lines+=['','## 跨引擎变体质量（仅建议，不自动改规则）']
    for name,row in score(unit=unit).items():
        lines.append('- '+name+'：通过率 '+format(row['pass_rate'],'.0%')+'；返工率 '+format(row['rework_rate'],'.0%')+('；建议复核变体，plan 已降权' if row['weight']<0.7 else ''))
    body='\n'.join(lines)+'\n'; date=dt.date.today().isoformat()
    out=inside(unit_dir(unit, ROOT)/'outputs'/('成长周报-'+date+'.md'));out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists() and out.read_text(encoding='utf-8')!=body:out=unique(out)
    out.write_text(body,encoding='utf-8')
    # 同一输入建议只投一次；用原证据指纹去重，不用生成时间。
    h=sha(unit+'\0'+body);ident='growth-'+h[:20];folder=inside('os/inbox/pending/'+ident)
    if not folder.exists():
        folder.mkdir(parents=True);payload=folder/'payload.md'
        payload.write_text('---\ncategory: 规则建议\nsource: local\ncreated_at: '+now()+'\nstatus: pending-owner\n---\n'+body,encoding='utf-8')
        write_json(folder/'meta.json',{'id':ident,'unit':unit,'source':'local-growth','category':'规则建议','created_at':now(),'time':stamp(),'status':'pending','payload':'payload.md','original_name':out.name,'sha256':sha(payload.read_bytes()),'requires_owner_confirmation':True})
    write_json(state/'grow-weekly.json',{'time':now(),'errors':{e['id']:sha(json.dumps(e,sort_keys=True)) for e in book}})
    append(state/'growth-log.jsonl',{'time':now(),'report':out.relative_to(ROOT).as_posix(),'correction_count':len(_cards(unit=unit)),'exam_pass_rate':sum(r.get('result')=='pass' for r in exams)/len(exams) if exams else None})
    return {'report':out.relative_to(ROOT).as_posix(),'proposal':ident,'status':'待主人确认'}

def monthly(unit="trade"):
    state = unit_state_dir(unit, ROOT)
    hits=read_json(state/'correction-hits.json'); groups={}; stale=[]
    for p in _cards(unit=unit):
        last=hits.get(p.name)
        baseline=last or dt.datetime.fromtimestamp(p.stat().st_mtime,dt.timezone.utc).isoformat()
        if age(baseline)>=90*24:stale.append({'card':p.name,'status':'待复核','reason':'90 天无已登记命中' if last else '无命中登记，卡已超过 90 天；不能推断从未使用'})
        normalized=re.sub(r'(?m)^(?:id|date):.*$','',text(p)).strip()
        groups.setdefault(sha(normalized),[]).append(p.name)
    duplicates=[v for v in groups.values() if len(v)>1]; expired=[]
    for p in (ROOT/'trade/knowledge').rglob('*.md'):
        for value in re.findall(r'(?m)^(?:expires|review_by|valid_until):\s*(\d{4}-\d{2}-\d{2})',text(p)):
            if value<dt.date.today().isoformat():expired.append(p.relative_to(ROOT).as_posix())
    result={'time':now(),'review_candidates':stale,'merge_suggestions':duplicates,'expired_knowledge':expired,'status':'仅建议，不删除或改写原卡'}
    write_json(state/'growth-review-candidates.json',result)
    out=unique(inside(unit_dir(unit, ROOT)/'outputs'/('月度修剪-'+dt.date.today().isoformat()+'.md')));out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text('# 月度修剪（读者：两者）\n\n```json\n'+json.dumps(result,ensure_ascii=False,indent=2)+'\n```\n',encoding='utf-8')
    return dict(result,report=out.relative_to(ROOT).as_posix())

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cmd',choices=['weekly','monthly']);a=parse_unit_args(p)
    print(json.dumps(weekly(unit=a.unit) if a.cmd=='weekly' else monthly(unit=a.unit),ensure_ascii=False,indent=2))

if __name__=='__main__':sys.exit(main_guard(main))
