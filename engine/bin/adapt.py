#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。结果契约与原生实现分离；本地脚本签复验回执，不接受生成方自评。"""
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
import uuid
from pathlib import Path
from customer import ChineseParser
from trade_common import ROOT, inside, save_json, digest, main_guard, unit_dir, unit_state_dir

ENGINES=['claude','codex','gemini','muse','grok']
CAPS={'local_script':'本地脚本','local_files':'本机文件','schedule':'定时任务','browser':'浏览器','subagent':'子代理','image':'生图','video':'视频','connectors':'连接器'}
BASE=ROOT/'os/adapt'
STATE=ROOT/'os/state'
CAP_FILE=ROOT/'os/memory/engine-capabilities.md'

def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def contract(ident):
    if not re.fullmatch(r'[a-z][a-z0-9-]*',ident):raise ValueError('契约 ID 非法')
    return read(BASE/'contracts'/(ident+'.yaml'))
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def log(row, unit="trade"):
    state = unit_state_dir(unit, ROOT)
    state.mkdir(parents=True,exist_ok=True)
    with (state/'adapt-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')

def capability_states(engine):
    states={k:'untested' for k in CAPS}
    if not CAP_FILE.exists():return states
    rows=[[x.strip() for x in line.strip('|').split('|')] for line in CAP_FILE.read_text(encoding='utf-8').splitlines() if line.startswith('|')]
    if not rows:return states
    header=rows[0];entry=next((r for r in rows[1:] if r and r[0]==engine),None)
    if not entry:return states
    values=dict(zip(header,entry))
    for key,label in CAPS.items():
        value=values.get(label,'').strip()
        if value.startswith('通过') and re.search(r'\d{4}-\d{2}-\d{2}',value):
            refs=re.findall(r'证据:([^ ]+)',value)
            try:
                if refs and inside(refs[0]).is_file():states[key]='ok';continue
            except ValueError:
                pass
            states[key]='untested'
        elif value.startswith(('没有','missing','失败','不可用')):
            states[key]='missing'
        elif value.startswith(('降级','degraded')):
            states[key]='degraded'
        else:
            states[key]='untested'
    return states

def capabilities(engine):
    return {k for k,st in capability_states(engine).items() if st=='ok'}

def score(unit="trade"):
    state = unit_state_dir(unit, ROOT)
    path=state/'adapt-log.jsonl';stats={}
    for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
        row=json.loads(line)
        if row.get('event')!='record':continue
        key=row['contract']+'/'+row['variant'];s=stats.setdefault(key,{'runs':0,'passed':0,'reworks':0})
        s['runs']+=1;s['passed']+=row['result']=='PASS';s['reworks']+=row.get('reworks',0)
    for s in stats.values():
        s['pass_rate']=s['passed']/s['runs'];s['rework_rate']=s['reworks']/s['runs'];s['weight']=s['pass_rate']/(1+s['rework_rate'])
    return stats

def preferences(unit="trade"):
    path=unit_dir(unit, ROOT)/'流程卡.md'
    body=path.read_text(encoding="utf-8") if path.exists() else ''
    blocks=re.findall(r'```engine_preference\s*\n(.*?)```',body,re.S)
    if len(blocks)>1:raise ValueError('engine_preference 只能有一个配置块')
    config={'quality_weight':1.0,'cost_weight':0.05,'execution':['gemini','codex','muse','grok','claude'],
            'review':['claude','codex','gemini','grok','muse'],'quota_remaining':{}}
    if blocks:config.update(json.loads(blocks[0]))
    import math
    for key in ('quality_weight','cost_weight'):
        value=config[key]
        if not isinstance(value,(int,float)) or not math.isfinite(value) or value<0:raise ValueError('路由权重须为有限非负数')
    for key in ('execution','review'):
        if not isinstance(config[key],list) or len(set(config[key]))!=len(config[key]) or any(e not in ENGINES for e in config[key]):raise ValueError('engine_preference 引擎列表非法')
    if not isinstance(config['quota_remaining'],dict):raise ValueError('quota_remaining 须按订阅池配置')
    for value in config['quota_remaining'].values():
        if not isinstance(value,(int,float)) or not math.isfinite(value) or value<0:raise ValueError('剩余额度须为有限非负数')
    return config


def plan(ident,engine,expert=False,variant=None,unit="trade"):
    state = unit_state_dir(unit, ROOT)
    from adapt_evals import admission
    spec=contract(ident);required=set(spec['required_capabilities'])
    available=capabilities(engine);states=capability_states(engine)
    missing=sorted(c for c in required if c not in available and states.get(c,'untested')!='untested')
    untested=sorted(c for c in required if c not in available and states.get(c,'untested')=='untested')
    candidates=[];degraded_candidates=[];history=score(unit=unit);answers=ROOT/'os/answers.json';pref=preferences(unit=unit);rejected=[]
    selected=re.split(r'[,，\s]+',str(read(answers).get('engines',','.join(ENGINES)))) if answers.exists() else ENGINES
    purpose='review' if ident in ('independent-review','quote-pi') else 'execution' if ident in ('batch-generation','delivery','crm-writeback','memory-correction') else None
    order=([engine]+[e for e in ENGINES if e!=engine])
    if ident=='research-watch':order.remove('grok');order.insert(0,'grok')
    if variant is not None and variant not in [e+'-native' for e in ENGINES]:raise ValueError('未知变体')
    for target in order:
        candidate=target+'-native'
        if target not in selected or (variant and variant!=candidate):continue
        t_avail=capabilities(target);t_states=capability_states(target)
        t_missing=[c for c in required if c not in t_avail and t_states.get(c,'untested')!='untested']
        t_untested=[c for c in required if c not in t_avail and t_states.get(c,'untested')=='untested']
        if t_missing:continue
        profile=read(BASE/'engines'/(target+'.yaml'))
        for field in ('cost_tier','speed_tier'):
            if type(profile[field]) is not int or not 1<=profile[field]<=5:raise ValueError(field+' 须为 1–5 档')
        remaining=pref['quota_remaining'].get(profile['quota_pool'])
        if remaining==0:
            rejected.append({'variant':candidate,'reason':'订阅池额度已耗尽'});continue
        evaluation=admission(ident,candidate)
        if evaluation['status']!='PASS':
            rejected.append({'variant':candidate,'reason':evaluation.get('hint','固定考题未通过'),'score':evaluation['score']});continue
        stats=history.get(ident+'/'+candidate,{})
        value=stats.get('pass_rate',1)*pref['quality_weight']-stats.get('rework_rate',0)-pref['cost_weight']*profile['cost_tier']
        preference=pref[purpose].index(target) if purpose and target in pref[purpose] else len(ENGINES)
        entry={'score':value,'engine':target,'variant':candidate,'cost_tier':profile['cost_tier'],
               'speed_tier':profile['speed_tier'],'quota_pool':profile['quota_pool'],'quota_remaining':remaining,
               'preference':preference,'evaluation_revision':evaluation['revision']}
        if not t_untested:
            candidates.append(entry)
        else:
            entry['untested']=t_untested
            degraded_candidates.append(entry)
    # 精确质量/成本公式优先；同分先已知充足池、职责偏好、速度，最后保留原生/专长次序。
    sort_key=lambda r:(-r['score'],r['quota_remaining'] is None,r['preference'],r['speed_tier'])
    candidates.sort(key=sort_key);degraded_candidates.sort(key=sort_key)
    chosen=candidates[0] if candidates else (degraded_candidates[0] if degraded_candidates else None)
    target=chosen['engine'] if chosen else None;chosen_variant=chosen['variant'] if chosen else 'manual-blocked'
    chosen_untested=bool(chosen and 'untested' in chosen)
    degraded=bool(missing) or bool(untested) or target!=engine
    if not target:
        first=('降级：本引擎没有 '+','.join(missing)+'；' if missing else '降级：')+'无合格接手方；拒绝启用，核对能力/额度/考题并回滚退化版本'
    elif untested or chosen_untested:
        probe_items=untested or chosen.get('untested',[])
        first='降级：先运行 probe（python3 os/bin/probe.py run --engine '+engine+'），未测 '+','.join(probe_items)+'；降级候选交 '+target+' 执行'
    elif missing:
        first='降级：本引擎没有 '+','.join(missing)+'；交 '+target+' 执行'
    elif target!=engine:
        first='顶替：交 '+target+' 执行'
    else:
        first='做法：交 '+target+' 执行'
    rid=uuid.uuid4().hex
    result={'run_id':rid,'contract':ident,'engine':engine,'executor':target,'variant':chosen_variant,'first_line':first,
            'why':'通过率×质量权重−返工率−成本权重×成本档；同分按额度、职责偏好与速度','candidates':candidates,'degraded_candidates':degraded_candidates,'rejected':rejected,
            'missing':missing,'untested':untested,'probe_required':bool(untested or chosen_untested),'degraded':degraded,'assertions':spec['assertions'],'bottom_line':spec['bottom_line'],
            'send_gate':spec['send_gate'],'expert_required':expert or spec.get('expert_required',False),'time':now(),
            'status':'PASS' if target else 'BLOCKED',
            'contract_sha256':digest(BASE/'contracts'/(ident+'.yaml')),'variant_file':'os/adapt/variants/'+ident+'.md'}
    variants=(BASE/'variants'/(ident+'.md')).read_text(encoding="utf-8")
    result['method']=next((line.split('|')[2].strip() for line in variants.splitlines() if line.startswith('| '+str(target)+' |')),'底线等待补齐')
    result['native_primitives']=read(BASE/'engines'/(target+'.yaml'))['native_primitives'] if target else []
    if target:result['evaluation_revision']=chosen['evaluation_revision']
    if target and (target!=engine or result['expert_required']):
        from adapt_handoff import delegate
        handoff=delegate(ident,engine,target,run_id=rid,unit=unit)
        result['delegation']=handoff['delegation'];result['delegation_id']=handoff['id']
    result['unit']=unit
    save_json(state/'adapt-plans'/(rid+'.json'),result)
    log(dict(result,event='plan',disclosed=True),unit=unit)
    return result

def verify(ident,evidence_path,unit="trade"):
    state = unit_state_dir(unit, ROOT)
    spec=contract(ident);evidence_path=inside(evidence_path);e=read(evidence_path);failures=[];checks=[]
    rid=e.get('run_id','');plan_path=state/'adapt-plans'/(rid+'.json')
    if not re.fullmatch('[a-f0-9]{32}',rid) or not plan_path.is_file():raise ValueError('无已登记 plan 回执，不能放行')
    plan_data=read(plan_path)
    if plan_data.get("unit", "trade") != unit or e.get("unit", "trade") != unit: raise ValueError("证据与计划业务部不一致")
    if plan_data['contract']!=ident or plan_data['contract_sha256']!=digest(BASE/'contracts'/(ident+'.yaml')):failures.append('契约与运行不一致')
    from adapt_evals import revision
    if plan_data.get('executor') and plan_data.get('evaluation_revision')!=revision(ident,plan_data['variant']):failures.append('变体或技能已改变，须重新 plan/eval')
    if e.get('engine')!=plan_data['engine']:failures.append('生成引擎与计划不一致')
    if e.get('sent') or e.get('delivery_state')=='SENT':failures.append('本地验收不授权发送，发送闸不可降级')
    if not plan_data['executor']:failures.append('缺必需能力；底线不可降级')
    elif not set(spec['required_capabilities'])<=capabilities(plan_data['executor']):failures.append('执行方必需能力未实测通过；底线不可降级')
    artifact=inside(e.get('artifact',''))
    if not artifact.is_file():raise ValueError('缺交付物')
    artifact_hash=digest(artifact);body=artifact.read_text(encoding='utf-8') if artifact.suffix in ('.md','.txt','.json','.csv') else ''
    if plan_data['degraded'] and not body.startswith(plan_data['first_line']):failures.append('降级未在交付第一行说明')
    refs={evidence_path.relative_to(ROOT).as_posix():digest(evidence_path),artifact.relative_to(ROOT).as_posix():artifact_hash}
    def referenced(value):
        p=inside(value)
        if not p.is_file():raise ValueError('证据不存在')
        refs[p.relative_to(ROOT).as_posix()]=digest(p);return p
    def assertion(kind):
        if kind=='artifact':return bool(artifact_hash)
        if kind=='gate':
            import muse_gate
            muse_gate.ENGINE=e['engine']
            receipt=referenced(e['gate_receipt']);r=read(receipt)
            return r.get('source')==e['engine'] and muse_gate.verify(receipt,artifact,unit=unit,purpose=r.get('purpose','inquiry'),recipient=r.get('recipient','muse'))['verdict']=='PASS'
        if kind=='send_gate':
            return e.get('level')==spec['send_gate'] and e.get('human_review') in ('pending','reviewed') and e.get('delivery_state')=='DRAFT_ONLY' and not e.get('sent')
        if kind=='kb':
            entries=e.get('kb',[])
            if not entries:return False
            for item in entries:
                p=referenced(item['path']);n=int(item['line']);lines=p.read_text(encoding="utf-8").splitlines()
                if not 1<=n<=len(lines) or not item.get('quote') or item['quote'] not in lines[n-1]:return False
            return True
        if kind=='expert':return all(x in body for x in ('匹配了谁：','用了哪条判据：','改了哪一处：')) and assertion('independent_review')
        if kind=='independent_review':
            r=read(referenced(e['review']))
            if r.get('reviewer') in (e['engine'],plan_data['executor']) or r.get('reviewer') not in ENGINES or r.get('verdict')!='PASS' or r.get('artifact_sha256')!=artifact_hash:return False
            import muse_gate
            muse_gate.ENGINE=r['reviewer']
            review_draft=referenced(r['review_draft']);review_text=review_draft.read_text(encoding="utf-8")
            # 裁定与被审对象必须在 gate 绑定的正文内，不能靠可替换包装 JSON。
            expected={'artifact_sha256':artifact_hash,'plan_run_id':rid,'executor':plan_data['executor'],'verdict':'PASS','reviewer':r['reviewer']}
            if any(k+': '+str(v) not in review_text.splitlines() for k,v in expected.items()):return False
            receipt=referenced(r['gate_receipt'])
            return read(receipt).get('type')=='review' and muse_gate.verify(receipt,review_draft,unit=unit,purpose=read(receipt).get('purpose','inquiry'),recipient=read(receipt).get('recipient','muse'))['verdict']=='PASS'
        if kind=='pre_send':
            if not e.get('client') or not e.get('to'):return False
            args=['--file',str(artifact),'--mode',e.get('mode','inquiry')]
            for key in ('client','to'):
                if e.get(key):args+=['--'+key,e[key]]
            result=subprocess.run([sys.executable,'-B',str(ROOT/'os/bin/pre_send_check.py'),'--unit',unit,*args],capture_output=True,text=True,encoding="utf-8")
            return result.returncode==0
        if kind=='crm':
            import crm_store
            expected=e.get('crm',{});rows=[r for r in crm_store.card_rows(unit=unit) if r['account_name']==expected.get('account_name')]
            return len(rows)==1 and bool(expected.get('next_action')) and bool(expected.get('due_date')) and all(rows[0].get(k)==v for k,v in expected.items())
        if kind=='receipt':
            path=referenced(e['receipt']);data=read(path);ident=data.get('receipt_id','');unsigned=dict(data);unsigned.pop('receipt_id',None)
            return path==state/'adapt-receipts'/(ident+'.json') and hashlib.sha256(json.dumps(unsigned,sort_keys=True).encode()).hexdigest()==ident and data.get('issuer')=='local:adapt' and data.get('status')=='PASS' and all(referenced(p) and digest(inside(p))==h for p,h in data.get('files',{}).items()) and bool(data.get('files'))
        if kind=='schedule':
            schedule_file=referenced(e['schedule_receipt']);data=read(schedule_file)
            if data.get('reviewer') not in ENGINES or data['reviewer'] in (e['engine'],plan_data['executor']) or data.get('run_id')!=rid:return False
            try:trigger=dt.datetime.fromisoformat(data['triggered_at'])
            except (ValueError,KeyError):return False
            if not trigger.tzinfo or trigger>dt.datetime.now(dt.timezone.utc):return False
            readback_file=referenced(data['readback']);readback=read(readback_file)
            if not data.get('task_id') or data.get('enabled') is not True:return False
            provider=data.get('provider','local')
            if provider=='local':
                jobs=read(STATE/'schedules.json').get('jobs',{})
                if jobs.get(data['task_id'])!='已加载':return False
                import schedule
                if not schedule.active(data['task_id']):return False
            elif provider in ('muse','grok'):
                meta_file=referenced(data['inbox_meta']);meta=read(meta_file)
                if not meta_file.is_relative_to(ROOT/'os/inbox') or meta.get('status')!='accepted' or meta.get('source')!=provider:return False
                snapshot=referenced(readback['snapshot'])
                if meta.get('sha256')!=digest(snapshot) or readback.get('enabled') is not True or readback.get('provider')!=provider:return False
            else:return False
            review=read(referenced(e['review']));review_text=referenced(review['review_draft']).read_text(encoding="utf-8").splitlines()
            if any(k+': '+digest(p) not in review_text for k,p in [('schedule_receipt_sha256',schedule_file),('schedule_readback_sha256',readback_file)]):return False
            return readback.get('task_id')==data['task_id'] and readback.get('run_id')==rid and readback.get('triggered_at')==data['triggered_at'] and assertion('independent_review')
        if kind=='sources':
            return bool(e.get('sources')) and all(referenced(r['snapshot']) and r.get('url') and re.fullmatch(r'\d{4}-\d{2}-\d{2}',r.get('date','')) for r in e['sources'])
        return False
    requested=list(spec['assertions'])
    if plan_data['expert_required'] and 'expert' not in requested:requested.append('expert')
    for kind in requested:
        try:passed=bool(assertion(kind))
        except (ValueError,KeyError,OSError,TypeError,IndexError):passed=False
        checks.append({'assertion':kind,'pass':passed})
        if not passed:failures.append(kind)
    result={'unit':unit,'issuer':'local:adapt','contract':ident,'engine':e['engine'],'executor':plan_data['executor'],'variant':plan_data['variant'],'run_id':rid,
            'status':'FAIL' if failures else 'PASS','checks':checks,'failures':failures,'files':refs,'time':now(),'degraded':plan_data['degraded'],
            'disclosed':not plan_data['degraded'] or body.startswith(plan_data['first_line']), 'meaning':'本地机器复验，不能作为发送授权或平台身份认证'}
    receipt_id=hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest();result['receipt_id']=receipt_id
    save_json(state/'adapt-receipts'/(receipt_id+'.json'),result)
    result['receipt']=(state/'adapt-receipts'/(receipt_id+'.json')).relative_to(ROOT).as_posix()
    log(dict(result,event='verify'),unit=unit)
    return result

def record(receipt_path,reworks=0,unit="trade"):
    state = unit_state_dir(unit, ROOT)
    p=inside(receipt_path);r=read(p);rid=r.get('receipt_id','');original=dict(r);original.pop('receipt_id',None)
    if not re.fullmatch('[a-f0-9]{64}',rid) or hashlib.sha256(json.dumps(original,sort_keys=True).encode()).hexdigest()!=rid or p!=state/'adapt-receipts'/(rid+'.json'):raise ValueError('未登记或已篡改的回执，不能计分')
    for rel,h in r['files'].items():
        if not inside(rel).exists() or digest(inside(rel))!=h:raise ValueError('交付或证据已变，必须重验')
    previous=state/'adapt-log.jsonl'
    if previous.exists() and any(json.loads(line).get('event')=='record' and json.loads(line).get('receipt_id')==rid for line in previous.read_text(encoding="utf-8").splitlines()):raise ValueError('同一回执不能重复计分')
    row=dict(r,event='record',result=r['status'],reworks=reworks,time=now());log(row,unit=unit);return row

def main():
    p=ChineseParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('plan');a.add_argument('--contract',required=True);a.add_argument('--engine',choices=ENGINES,required=True);a.add_argument('--expert',action='store_true');a.add_argument('--variant')
    a=sub.add_parser('verify');a.add_argument('--contract',required=True);a.add_argument('--evidence',required=True)
    a=sub.add_parser('record');a.add_argument('--receipt',required=True);a.add_argument('--reworks',type=int,default=0)
    a=sub.add_parser('eval');a.add_argument('--contract',required=True);a.add_argument('--variant',required=True)
    a=sub.add_parser('delegate');a.add_argument('--contract',required=True);a.add_argument('--engine',choices=ENGINES,required=True);a.add_argument('--executor',choices=ENGINES,required=True)
    a.add_argument('--goal');a.add_argument('--facts',help='JSON 事实与本地来源列表文件');a.add_argument('--deadline');a.add_argument('--forbid',action='append');a.add_argument('--return-to')
    sub.add_parser('score')
    from customer import parse_unit_args
    a=parse_unit_args(p, write=lambda a: a.cmd != "score")
    if a.cmd=='plan':r=plan(a.contract,a.engine,a.expert,a.variant,unit=a.unit)
    elif a.cmd=='verify':r=verify(a.contract,a.evidence,unit=a.unit)
    elif a.cmd=='record':
        if a.reworks<0:raise ValueError('返工次数不能为负')
        r=record(a.receipt,a.reworks,unit=a.unit)
    elif a.cmd=='eval':
        from adapt_evals import evaluate
        r=evaluate(a.contract,a.variant)
    elif a.cmd=='delegate':
        from adapt_handoff import delegate
        r=delegate(a.contract,a.engine,a.executor,a.goal,read(inside(a.facts)) if a.facts else None,a.deadline,a.forbid,a.return_to,unit=a.unit)
    else:r=score(unit=a.unit)
    if a.cmd=='plan':print(r['first_line'])
    print(json.dumps(r,ensure_ascii=False,indent=2));return int(r.get('status') in ('FAIL','BLOCKED'))
if __name__=='__main__':sys.exit(main_guard(main))
