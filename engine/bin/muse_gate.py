#!/usr/bin/env python3
"""读者：两者。可复算的交付检查；规则匹配不是事实验证或发送授权。"""
import sys
sys.dont_write_bytecode = True
import argparse
import json
import re
import uuid
from muse_common import *
import engine_setup
ENGINE='muse'
def setup_status():
    if ENGINE not in ('muse','grok'):return {'status':'READY','hint':'本地脚本能力仍须实测'}
    engine_setup.configure(ENGINE)
    return engine_setup.status()
from trade_common import main_guard

TYPES = ('customer','report','research','pi','system','review','heartbeat')
BASE = STATE / 'muse-gate'
SAFE = '结论：建议核对需求。\n过程透明卡\n读了什么：流程卡\n做了什么：起草\n证据：待核\n未核实项：商业事实待核\n'

def context():
    return {'setup': setup_status()['status'], 'fresh': sync_status()['fresh'],
            'backlog': backlog()['blocked'], 'main': text(ROOT/'os/state/主表.md')}

def evaluate(kind, body, ctx=None):
    ctx = context() if ctx is None else ctx
    failures = []
    def fail(code):
        if code not in failures: failures.append(code)
    if kind == 'heartbeat':
        try:
            if validate_item(body)['category']!='心跳': raise ValueError('不是心跳')
            data=json_block(body)
            if not isinstance(data,dict) or not all(k in data for k in ('time','setup','sync','selftest')): raise ValueError('心跳字段不全')
        except (ValueError, AttributeError): return ['HEARTBEAT_FORMAT']
        return []
    try: meta = frontmatter(body)
    except ValueError: meta = {}
    prose = body.split('\n---\n',1)[1] if body.startswith('---\n') and '\n---\n' in body else body
    book = read_json(ROOT/'os/muse/errorbook.json')['entries']
    for entry in book:
        pattern = entry.get('pattern')
        if pattern and re.search(pattern, prose, re.I): fail(entry['id'])
    # 每一个数字必须在同一行带可读取的来源片段；一条引文不能给全篇数字背书。
    for line in prose.splitlines():
        clean = re.sub(r'\[source:[^\]]+\]', '', line)
        nums = re.findall(r'\d+(?:\.\d+)?', clean)
        if not nums: continue
        refs = re.findall(r'\[source:([^#\]]+)#([^\]]+)\]', line)
        evidence = ''
        for rel, quote in refs:
            try:
                if Path(rel).is_absolute(): continue
                source = inside(rel)
                if quote and quote in text(source): evidence += ' '+quote
            except (OSError, ValueError): continue
        if any(n not in re.findall(r'\d+(?:\.\d+)?',evidence) for n in nums): fail('E02')
    if re.search('主控|总控|专线',prose):
        ident = meta.get('auth_id','')
        records = [line for line in ctx.get('main','').splitlines() if ident and re.search(r'(?<![\w-])'+re.escape(ident)+r'(?![\w-])',line)]
        if not any('owner-confirmed' in line and 'scope:'+kind in line for line in records): fail('E05')
    if meta.get('level') in ('L1','L2') or kind in ('customer','pi') or '```draft' in prose:
        if meta.get('human_review') not in ('pending','reviewed'): fail('E06')
        if meta.get('human_review') == 'reviewed':
            ident=meta.get('review_id','')
            if not ident or not any(ident in line and 'owner-confirmed' in line and 'scope:review' in line for line in ctx.get('main','').splitlines()): fail('E06')
    if kind != 'heartbeat' and not all(s in prose for s in ('过程透明卡','读了什么','做了什么','证据','未核实项')): fail('E10')
    if not ctx.get('fresh'):
        for line in prose.splitlines():
            if re.search(r'价格|交期|认证|球权|price|lead.?time|certif',line,re.I) and not re.search('待核|未核实|unverified',line,re.I): fail('E11')
    if kind in ('customer','pi') and ctx.get('setup') != 'READY': fail('E12')
    if ctx.get('backlog') and kind != 'heartbeat': fail('BACKLOG_HEARTBEAT_ONLY')
    if kind == 'heartbeat':
        try:
            if validate_item(body)['category']!='心跳': fail('HEARTBEAT_FORMAT')
            json_block(body)
        except (ValueError, AttributeError): fail('HEARTBEAT_FORMAT')
    return failures

def valid_run(run_id, kind):
    if not re.fullmatch(r'[a-f0-9]{32}', run_id or ''): return None
    p=BASE/'runs'/(run_id+'.json'); r=read_json(p)
    if r.get('source','muse')!=ENGINE or r.get('type')!=kind or r.get('run_id')!=run_id or age(r.get('started'))>26: return None
    if r.get('fingerprint')!=fingerprint(): return None
    return r

def start(kind):
    rid=uuid.uuid4().hex; ctx=context()
    record={'source':ENGINE,'run_id':rid,'type':kind,'started':now(),'fingerprint':fingerprint(),'context':ctx}
    write_json(BASE/'runs'/(rid+'.json'),record)
    return {'run_id':rid,'must':['读开工卡与来源','数字逐项取证','附过程透明卡','本地独立 verify','L2 标记人工待审'],
            'commercial_facts':'可取证，仍须核实' if ctx['fresh'] else '价格/交期/认证/球权锁定待核', 'context':ctx}

def check(kind, draft, rid):
    body=Path(draft).read_text(encoding='utf-8'); failures=evaluate(kind,body)
    run=valid_run(rid,kind)
    if not run: failures.append('RUN_UNKNOWN_OR_CHANGED')
    result={'source':ENGINE,'type':kind,'run_id':rid,'draft_sha256':sha(body),'fingerprint':fingerprint(),
            'run_sha256':sha(json.dumps(run,sort_keys=True)), 'time':now(),'fails':failures,
            'verdict':'FAIL' if failures else 'PASS', 'meaning':'机器规则结果，不是独立审阅或发送批准'}
    result['receipt_id']=sha(json.dumps(result,sort_keys=True))
    p=BASE/'receipts'/(result['receipt_id']+'.json'); write_json(p,result)
    bundle={'run':run,'receipt':result,'draft':body}
    out=inside('outbox/delivery-'+result['receipt_id']+'.md');out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text('---\ncategory: 交付物\nsource: '+ENGINE+'\ncreated_at: '+now()+'\n---\n```json\n'+json.dumps(bundle,ensure_ascii=False,indent=2)+'\n```\n',encoding='utf-8')
    return dict(result,receipt=p.relative_to(ROOT).as_posix(),packet=out.relative_to(ROOT).as_posix())

def verify(receipt,draft):
    r=read_json(Path(receipt)); rid=r.get('receipt_id',''); hashed=dict(r); hashed.pop('receipt_id',None)
    failures=[]
    if not re.fullmatch(r'[a-f0-9]{64}',rid) or sha(json.dumps(hashed,sort_keys=True))!=rid: failures.append('RECEIPT_TAMPERED')
    if read_json(BASE/'receipts'/(rid+'.json'))!=r: failures.append('RECEIPT_UNREGISTERED')
    run=valid_run(r.get('run_id'),r.get('type'))
    if not run or sha(json.dumps(run,sort_keys=True))!=r.get('run_sha256'): failures.append('RUN_UNKNOWN_OR_CHANGED')
    body=Path(draft).read_text(encoding='utf-8')
    if sha(body)!=r.get('draft_sha256'): failures.append('DRAFT_CHANGED')
    if fingerprint()!=r.get('fingerprint'): failures.append('CANON_CHANGED')
    if r.get('type') not in TYPES or r.get('verdict')!='PASS': failures.append('INVALID_RECEIPT')
    else: failures+=evaluate(r['type'],body)
    return {'verdict':'FAIL' if failures else 'PASS','fails':failures,'meaning':'本地机器复算；仍需人工独立审查'}

def verify_packet(packet):
    body=Path(packet).read_text(encoding='utf-8')
    meta=validate_item(body)
    if meta['category']!='交付物': raise ValueError('不是交付物证据包')
    bundle=json_block(body); run=bundle.get('run'); r=bundle['receipt']; draft=bundle['draft']
    failures=[]
    if meta.get('source')!=r.get('source','muse') or r.get('source','muse')!=(run or {}).get('source','muse') or meta.get('source')!=ENGINE:failures.append('SOURCE_MISMATCH')
    data=dict(r); rid=data.pop('receipt_id',None)
    if sha(json.dumps(data,sort_keys=True))!=rid:failures.append('RECEIPT_TAMPERED')
    if not run or run.get('run_id')!=r.get('run_id') or run.get('type')!=r.get('type') or age(run.get('started'))>26:failures.append('RUN_UNKNOWN_OR_CHANGED')
    if sha(json.dumps(run,sort_keys=True))!=r.get('run_sha256'):failures.append('RUN_TAMPERED')
    if sha(draft)!=r.get('draft_sha256'):failures.append('DRAFT_CHANGED')
    if r.get('fingerprint')!=fingerprint() or (run or {}).get('fingerprint')!=fingerprint():failures.append('CANON_CHANGED')
    if r.get('verdict')!='PASS' or r.get('type') not in TYPES:failures.append('INVALID_RECEIPT')
    else:failures+=evaluate(r['type'],draft)
    result={'verdict':'FAIL' if failures else 'PASS','fails':failures,'receipt_id':rid,'meaning':'本地证据包复算，记录来自云端交回，未证明平台身份或人工批准'}
    append(BASE/'packet-verification.jsonl',dict(result,time=now(),packet_sha256=sha(body)))
    return result

def selftest():
    book=read_json(ROOT/'os/muse/errorbook.json')['entries']; results=[]
    ctx={'fresh':True,'setup':'READY','backlog':False,'main':''}
    for entry in book:
        base='---\nlevel: L2\nhuman_review: pending\n---\n'+SAFE
        case=dict(ctx); case.update(entry.get('context',{}))
        bad=base+entry.get('injection','')
        if entry['id']=='E06': bad=base.replace('human_review: pending\n','')
        if entry['id']=='E10': bad=base.replace('过程透明卡','交付说明')
        good=evaluate('customer',base,ctx)
        caught=evaluate('customer',bad,case)
        results.append({'id':entry['id'],'pass':not good and entry['id'] in caught})
    result={'time':now(),'passed':sum(r['pass'] for r in results),'total':len(results),'results':results}
    write_json(BASE/'selftest.json',result)
    return result

def heartbeat():
    result=selftest()
    from health import exam_records
    data={'time':now(),'setup':setup_status(),'sync':sync_status(),'backlog':backlog(),'selftest':result,
          'receipts':[read_json(p) for p in sorted((BASE/'receipts').glob('*.json')) if age(read_json(p).get('time'))<=24],
          'training_answers':[r for r in exam_records() if age(r.get('time'))<=168],
          'training_result':'待独立核验；自测不计正式通过率'}
    write_json(STATE/(ENGINE+'-heartbeat.json'),data)
    out=inside('outbox/heartbeat-'+stamp()+'.md'); out.parent.mkdir(parents=True,exist_ok=True)
    body='---\ncategory: 心跳\nsource: '+ENGINE+'\ncreated_at: '+now()+'\n---\n```json\n'+json.dumps(data,ensure_ascii=False,indent=2)+'\n```\n'
    out.write_text(body,encoding='utf-8')
    return {'heartbeat':out.relative_to(ROOT).as_posix(),'selftest':result}

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('start'); a.add_argument('--type',choices=TYPES,required=True)
    a=sub.add_parser('check'); a.add_argument('--type',choices=TYPES,required=True); a.add_argument('--draft',required=True); a.add_argument('--run',required=True)
    a=sub.add_parser('verify'); a.add_argument('--receipt'); a.add_argument('--draft'); a.add_argument('--packet')
    for name in ('selftest','status','heartbeat'): sub.add_parser(name)
    for parser in sub.choices.values():parser.add_argument('--engine',choices=['claude','codex','gemini','muse','grok'],default='muse')
    a=p.parse_args()
    global ENGINE
    ENGINE=a.engine
    if a.cmd=='start': result=start(a.type)
    elif a.cmd=='check': result=check(a.type,a.draft,a.run)
    elif a.cmd=='verify':
        if a.packet: result=verify_packet(a.packet)
        elif a.receipt and a.draft: result=verify(a.receipt,a.draft)
        else: raise ValueError('verify 需要 --packet 或 --receipt 与 --draft')
    elif a.cmd=='selftest': result=selftest()
    elif a.cmd=='status': result=setup_status()
    else: result=heartbeat()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return int(result.get('verdict')=='FAIL' or result.get('status') in ('DRIFT','AWAITING_SETTINGS_ECHO') or ('total' in result and result['passed']!=result['total']))

if __name__=='__main__': sys.exit(main_guard(main))
