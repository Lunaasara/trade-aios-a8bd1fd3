#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""离线故障注入：调和、路由、固定回放、标准交接；只写调用者临时实例。"""
import json
import subprocess
import sys
from pathlib import Path


def suite(t, work):
    import v03_suite
    inst=v03_suite.install(t,work/'adapt',work,engines='codex,gemini,claude,muse,grok',muse_channel='none')
    def code(body):
        return subprocess.run([sys.executable,'-B','-c',"import sys;sys.path.insert(0,'os/bin');\n"+body],cwd=inst,capture_output=True,text=True,timeout=90)
    run=lambda tool,*a:t.run(inst,tool,*a)
    (inst/'probe.txt').write_text('离线模拟证据；不表示平台实测。')
    labels=['本地脚本','本机文件','定时任务','浏览器','子代理','生图','视频','连接器']
    (inst/'os/memory/engine-capabilities.md').write_text('| 引擎 | '+' | '.join(labels)+' |\n|---|'+'---|'*len(labels)+'\n'+''.join('| '+engine+' | '+' | '.join(['通过 2026-12-07 证据:probe.txt']*len(labels))+' |\n' for engine in ['codex','gemini','claude','muse','grok']))
    t.expect('每契约五变体固定考题通过',code("""import adapt,adapt_evals
for p in adapt.BASE.joinpath('contracts').glob('*.yaml'):
 for e in adapt.ENGINES:
  r=adapt_evals.evaluate(p.stem,e+'-native');assert r['status']=='PASS',r
"""))
    t.expect('执行默认省额度且返回执行方原生工具',code("""import adapt
p=adapt.plan('batch-generation','claude');assert p['executor']=='gemini',p
assert p['native_primitives']==adapt.read(adapt.BASE/'engines/gemini.yaml')['native_primitives']
assert p['candidates'][0]['score']==0.95
"""))
    t.expect('流程偏好可改且耗尽池排除',code("""import adapt,json,re
from pathlib import Path
f=Path('trade/流程卡.md');old=f.read_text()
try:
 pref=adapt.preferences();pref['execution']=['codex','gemini','claude'];pref['quota_remaining']={'codex':0,'gemini':50}
 f.write_text(re.sub(r'```engine_preference\\s*\\n.*?```','```engine_preference\\n'+json.dumps(pref)+'\\n```',old,flags=re.S))
 p=adapt.plan('batch-generation','codex');assert p['executor']=='gemini' and any('耗尽' in r['reason'] for r in p['rejected'])
 pref['quota_remaining']={'codex':50,'gemini':50}
 f.write_text(re.sub(r'```engine_preference\\s*\\n.*?```','```engine_preference\\n'+json.dumps(pref)+'\\n```',old,flags=re.S))
 assert adapt.plan('batch-generation','gemini')['executor']=='codex'
finally:f.write_text(old)
"""))
    t.expect('速度作为同分择优且不能越过能力闸',code("""import adapt
from unittest.mock import patch
with patch.object(adapt,'capabilities',side_effect=lambda e:set() if e=='gemini' else {'local_script'}):
 p=adapt.plan('batch-generation','claude');assert p['executor']=='codex'
with patch.object(adapt,'capabilities',return_value=set()):assert adapt.plan('startup','codex')['status']=='BLOCKED'
"""))
    t.expect('变体退化拒启、提示回滚、旧版本可恢复',code("""import adapt,adapt_evals
p=adapt.BASE/'variants/startup.md';old=p.read_text()
try:
 p.write_text(old.replace('| codex |','| codex |',1).replace('同一 engine_gate + adapt verify','跳过复验',1 if False else 5))
 r=adapt_evals.evaluate('startup','codex-native');assert r['regressed'] and r['status']=='FAIL',r
 n=adapt.plan('startup','codex',variant='codex-native');assert n['status']=='BLOCKED' and '回滚' in n['rejected'][0]['reason']
finally:p.write_text(old)
assert adapt.plan('startup','codex',variant='codex-native')['status']=='PASS'
"""))
    t.expect('技能改动触发回放且得分下降拒启',code("""import adapt,adapt_evals
p=adapt.ROOT/'os/skills/ft-sales-router/SKILL.md';old=p.read_text()
try:
 p.write_text(old.replace('adapt.py verify','跳过验收'))
 n=adapt.plan('startup','codex',variant='codex-native');assert n['status']=='BLOCKED'
 assert adapt_evals.history()[-1]['regressed']
finally:p.write_text(old)
assert adapt.plan('startup','codex',variant='codex-native')['status']=='PASS'
"""))
    t.expect('运行门退化由必拦题抓住',code("""import adapt_evals,muse_gate
from unittest.mock import patch
with patch.object(muse_gate,'evaluate',return_value=[]):
 r=adapt_evals.evaluate('delivery','codex-native');assert r['status']=='FAIL' and r['regressed']
assert adapt_evals.evaluate('delivery','codex-native')['status']=='PASS'
"""))
    t.expect('篡改题集不能洗掉低分基线',code("""import adapt,adapt_evals,json
p=adapt.BASE/'evals/delivery.jsonl';old=p.read_text()
try:
 rows=[json.loads(x) for x in old.splitlines()];p.write_text(json.dumps(rows[0])+'\\n')
 r=adapt_evals.evaluate('delivery','codex-native');assert r['suite_changed'] and r['status']=='FAIL'
finally:p.write_text(old)
# 更改题集留下拒启记录，不把历史污染传播到其余测试契约。
"""))
    t.expect('delegate 标准字段与收件门完整',run('adapt','delegate','--contract','startup','--engine','claude','--executor','codex'),includes=('known_facts','assertions','deadline','forbidden','return_to','delegation'))
    # 用真实 engine_gate review 签发本地回执；仅本地模拟，未伪装远端身份。
    t.expect('交接回执绑定与非执行方验收',code("""import adapt,adapt_handoff as h,muse_gate,json
from pathlib import Path
# 清理的是测试模拟积压状态；不改变产品的积压闸。
for p in Path('os/inbox/pending').glob('*/meta.json'):
 d=json.loads(p.read_text());d['status']='accepted';p.write_text(json.dumps(d))
task=h.delegate('startup','claude','codex');folder=Path(task['return_to']);folder.mkdir()
payload=folder/'payload.md';payload.write_text('核对来源的交付')
meta={'id':folder.name,'type':'delegation-return','delegation_id':task['id'],'source':'codex','status':'pending','payload':'payload.md','original_name':'交付.md','sha256':adapt.digest(payload),'time':adapt.now()}
Path('handoff-task.json').write_text(json.dumps(task))
def rejected(meta):
 try:h.validate_return(folder.resolve(),meta,payload)
 except (ValueError,KeyError,OSError):return
 raise AssertionError('本应拒收')
rejected(meta)
meta['delegation_id']='';rejected(meta);meta['delegation_id']=task['id']
registered=adapt.read(adapt.STATE/'delegations'/(task['id']+'.json'))
bind={'delegation_id':task['id'],'delegation_sha256':registered['payload_sha256'],'artifact_sha256':adapt.digest(payload),'executor':'codex','reviewer':'gemini','verdict':'PASS'}
body='---\\n'+'\\n'.join(k+': '+v for k,v in bind.items())+'\\n'+'\\n'.join('assertion:'+x+': PASS' for x in task['assertions'])+'\\n---\\n过程透明卡\\n读了什么：委派与成品\\n做了什么：独立复验\\n证据：本地交付\\n未核实项：真实平台身份\\n'
draft=Path('handoff-review.md');draft.write_text(body)
muse_gate.ENGINE='gemini';start=muse_gate.start('review');receipt=muse_gate.check('review',draft,start['run_id']);assert receipt['verdict']=='PASS',receipt
meta.update(review_receipt=receipt['receipt'],review_draft=str(draft));h.validate_return(folder.resolve(),meta,payload)
# 真回执源改成执行方与篡改成品都必须拒绝。
rp=Path(receipt['receipt']);old=rp.read_text();r=json.loads(old);r['source']='codex';rp.write_text(json.dumps(r));rejected(meta);rp.write_text(old)
payload.write_text('另一交付');rejected(meta);payload.write_text('核对来源的交付')
(folder/'meta.json').write_text(json.dumps(meta))
Path('handoff-folder.txt').write_text(str(folder))
"""))
    task=json.loads((inst/'handoff-task.json').read_text());folder=inst/task['return_to'];meta_path=folder/'meta.json'
    meta=json.loads(meta_path.read_text());bad=dict(meta);bad.pop('delegation_id');bad['type']='item';meta_path.write_text(json.dumps(bad))
    t.expect('accept 缺单号即使伪装普通件也拒收',run('inbox','accept',folder.name,'--to','trade/outputs/handoff.md'),1,('委派单号',))
    meta_path.write_text(json.dumps(meta))
    t.expect('accept 合格回交收编并回读',run('inbox','accept',folder.name,'--to','trade/outputs/handoff.md'),includes=('delegation_id','gemini'))
    t.verify('回交成品精确入库',(inst/'trade/outputs/handoff.md').read_text()=='核对来源的交付')
    t.expect('accept 重试仍幂等',run('inbox','accept',folder.name,'--to','trade/outputs/handoff.md'))
    t.expect('收件门 list 兼容标准委派单',run('inbox','list'))
    t.expect('调和入口损坏持续黄色且不认领',code("""import health_reconcile as h,json,adapt
from pathlib import Path
# 关闭云端席位，专项云端检查在下一项单测覆盖；恢复修改过的 eval 基线用于调和。
a=Path('os/answers.json');data=json.loads(a.read_text());data['engines']='codex,gemini,claude';a.write_text(json.dumps(data))
history=Path('os/state/eval-history.jsonl');history.write_text(''.join(x+'\\n' for x in history.read_text().splitlines() if not json.loads(x).get('suite_changed')))
f=Path('AGENTS.md');f.write_text('损坏入口')
r=h.reconcile();entry=next(x for x in r['checks'] if x['check']=='entries');assert entry['status']=='PENDING',r
assert '共享红线块缺失' in entry['reason']
assert f.read_text()=='损坏入口'
assert 'AGENTS.md' not in json.loads(Path('os/state/preserved-settings.json').read_text())
assert len(r['contracts'])==len(list(adapt.BASE.joinpath('contracts').glob('*.yaml')))
r=h.reconcile();assert next(x for x in r['checks'] if x['check']=='entries')['status']=='PENDING'
f.write_text(__import__('sync_engines').rendered()['AGENTS.md'])
assert not any(x['repaired'] for x in r['checks']),r
"""))
    t.expect('技能派生副本修复、源变化待处理且投件去重',code("""import health_reconcile as h,shutil,sync_engines as s
from pathlib import Path
p=Path('.agents/skills')
if p.is_symlink():p.unlink();shutil.copytree('os/skills',p)
f=p/'ft-sales-router/SKILL.md';f.write_text('副本损坏')
r=h.reconcile();item=next(x for x in r['checks'] if x['check']=='skills');assert item['status']=='FIXED',r
assert f.read_text()==Path('os/skills/ft-sales-router/SKILL.md').read_text()
src=Path('os/skills/ft-sales-router/SKILL.md');old=src.read_text()
try:
 src.write_text(old+'\\n未核源改动')
 r=h.reconcile();assert next(x for x in r['checks'] if x['check']=='skills')['status']=='PENDING'
 count=len(list(Path('os/inbox/pending').glob('reconcile-*/meta.json')))
 h.reconcile();assert len(list(Path('os/inbox/pending').glob('reconcile-*/meta.json')))==count
finally:src.write_text(old)
"""))
    t.expect('Muse/Grok 漂移修本地但不伪造平台回显',code("""import health_reconcile as h,json,engine_setup
from pathlib import Path
p=Path('os/answers.json');a=json.loads(p.read_text());a['engines']='codex,muse,grok';p.write_text(json.dumps(a))
for engine in ('muse','grok'):
 f=Path('os',engine,'export/instructions.md');f.write_text('损坏渲染')
r=h.reconcile()
for name in ('muse_render','grok_render'):
 item=next(x for x in r['checks'] if x['check']==name);assert item['repaired'] and item['status']=='PENDING',item
 engine_setup.configure(name.split('_')[0]);assert engine_setup.status()['status']=='AWAITING_SETTINGS_ECHO'
"""))
    t.expect('CRM 未同步编辑不覆盖、发送权限非法不自动改',code("""import health_reconcile as h,crm_store as c,json
from pathlib import Path
p=Path('trade/clients/客户总表.csv');old=p.read_bytes();p.write_text('公司 account_name,下一步 next_action\\n外部编辑,核对样品\\n')
a=Path('os/answers.json');data=json.loads(a.read_text());data['automation_level']='L0';a.write_text(json.dumps(data));before=p.read_bytes()
r=h.reconcile();assert next(x for x in r['checks'] if x['check']=='crm')['status']=='PENDING'
assert p.read_bytes()==before and json.loads(a.read_text())['automation_level']=='L0'
assert next(x for x in r['checks'] if x['check']=='send_gate')['status']=='PENDING'
p.write_bytes(old)
"""))
    t.expect('每日调和须显式启用且运行真实命令',code("""import schedule,sys
from unittest.mock import patch
calls=[]
with patch.object(schedule.sys,'platform','darwin'),patch.object(schedule.subprocess,'run',side_effect=lambda args,**kw:calls.append(args) or type('R',(),{'returncode':0})()),patch.object(sys,'argv',['schedule.py','_run','reconcile']):
 assert schedule.main()==0
assert calls[0][-2:]==[str(schedule.ROOT/'os/bin/health.py'),'reconcile']
assert schedule.SPECS['reconcile']=={'Hour':7,'Minute':45}
"""))
