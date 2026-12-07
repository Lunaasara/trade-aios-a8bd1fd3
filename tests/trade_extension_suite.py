#!/usr/bin/env python3
"""读者：两者。CRM/SDR/五引擎/契约的行为回归；只用离线临时实例。"""
import csv
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def suite(t,work):
    import v03_suite
    inst=v03_suite.install(t,work/'extension',work,engines='',muse_channel='none')
    run=lambda name,*args:t.run(inst,name,*args)
    def code(script):
        return subprocess.run([sys.executable,'-B','-c',"import sys;sys.path.insert(0,'os/bin');"+script],cwd=inst,capture_output=True,text=True,timeout=60)
    def put(name,obj):
        p=inst/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False));return p
    answers=json.loads((inst/'os/answers.json').read_text())
    t.verify('默认五家全新安装',set(answers['engines'].replace(' ','').split(','))=={'claude','codex','gemini','muse','grok'})
    t.verify('CRM/登记台/监控/架构部署',all((inst/p).exists() for p in ('trade/clients/客户总表.csv','trade/clients/客户登记台.csv','trade/clients/监控清单.csv','docs/ARCHITECTURE.html','os/adapt/contracts/crm-writeback.yaml','os/muse/spaces/客户登记台.md')))
    t.expect('五家入口共享校验',run('sync_engines','check'))
    t.verify('五家入口均存在',all((inst/name).is_file() for name in ('AGENTS.md','CLAUDE.md','GEMINI.md','MUSE.md','GROKBOT.md')))
    for engine in ('muse','grok'):
        t.expect(engine+' 渲染',run('engine_setup','render','--engine',engine))
        t.expect(engine+' 未回显不 READY',run('engine_setup','status','--engine',engine),1,('AWAITING_SETTINGS_ECHO',))
        t.expect(engine+' 回显校验',run('engine_setup','status','--engine',engine,'--echo-dir',inst/('os/'+engine+'/export')),includes=('READY',))
    profile=inst/'os/memory/profile.md';original=profile.read_text();profile.write_text(original+'\n示例新偏好\n')
    for engine in ('muse','grok'):t.expect(engine+' 源变动 DRIFT',run('engine_setup','status','--engine',engine),1,('DRIFT',))
    profile.write_text(original)
    t.expect('CRM 建卡',run('customer','new','示例星湾商贸','--domain','starbay.test'))
    t.expect('无证据上移拦截',run('customer','update','示例星湾商贸','--set','current_stage=won'),1,('证据',))
    t.expect('占位证据上移拦截',run('customer','update','示例星湾商贸','--set','current_stage=won','--evidence','待核'),1)
    t.expect('有证据阶段上移',run('customer','update','示例星湾商贸','--set','current_stage=inquiry','--evidence','原始询价记录 #A'))
    t.expect('模糊下一步拦截',run('customer','update','示例星湾商贸','--set','next_action=继续跟进'),1)
    t.expect('草稿只 note',run('customer','note','示例星湾商贸','待审草稿'))
    t.expect('草稿没有真实互动',code("import customer;assert not customer.find_card('示例星湾商贸')[1]['last_touch']"))
    t.expect('卡/CSV/XLSX共同基线合并冲突',code("import crm_store as c; b={'x':'A'};assert c.merge(b,{'x':'B'},{'x':'C'})[1];assert c.merge(b,b,{'x':'C'})[0]['x']=='C'"))
    # 使用非示例标识导入虚构公司；所有测试主体均 .test。
    old=inst/'old.csv';old.write_text('公司,官网,自定义列\n虚构北星贸易,https://northstar.test,保留这列\n虚构北星贸易,https://northstar.test,重复\n')
    t.expect('旧表映射导入与重复报告',run('customer','import',old),includes=('duplicates','虚构北星贸易'))
    t.expect('未知列保留',run('customer','show','虚构北星贸易'),includes=('其他字段','自定义列','保留这列'))
    t.expect('文件基线独立且重复导入不回退本地',code("""import crm_adapter as a,crm_store as c
a.export('csv','snapshot-a.csv');a.export('csv','snapshot-b.csv')
old=next(r for r in c.card_rows() if r['account_name']=='虚构北星贸易');new=dict(old,owner='本地负责人');c.apply_row(new,old)
for _ in range(2):assert not a.import_file('snapshot-a.csv','csv')['conflicts']
assert next(r for r in c.card_rows() if r['account_name']=='虚构北星贸易')['owner']=='本地负责人'
rows=c.read_rows('snapshot-b.csv');next(r for r in rows if r['account_name']=='虚构北星贸易')['risk_blocker']='文件B补充';c.write_csv('snapshot-b.csv',rows)
assert not a.import_file('snapshot-b.csv','csv')['conflicts']
assert a.baseline_key('csv','snapshot-a.csv')!=a.baseline_key('csv','snapshot-b.csv')
assert not a.import_file('snapshot-a.csv','csv')['conflicts']
row=next(r for r in c.card_rows() if r['account_name']=='虚构北星贸易');assert row['owner']=='本地负责人' and row['risk_blocker']=='文件B补充'
"""))
    t.expect('导出飞书双文件',run('crm_adapter','export','--target','feishu'))
    t.verify('映射保留登记专属列',all(x in (inst/'trade/outputs/crm/feishu-registry.csv').read_text() for x in ('邮箱状态','覆盖门','序列','审信人')))
    t.expect('无在线凭证不调用网络',run('crm_adapter','push','--target','feishu'),1,('未配置在线同步，请用 export/import',))
    t.expect('假网络映射与冲突',code("import crm_adapter as a,crm_store as c;rows=c.card_rows();a.set_baseline('feishu',rows);maps=a.mappings('feishu');remote=[{maps.get(k,k):v for k,v in r.items()} for r in rows];calls=[];fake=lambda target,op,payload=None:(remote if op=='pull' else calls.append(payload) or {'written':len(payload)});assert a.online('feishu','push',fake)['written']==len(rows);remote[0][maps['next_action']]='外部修改';assert a.online('feishu','push',fake)['conflicts']"))
    today=dt.date.today().isoformat()
    params=['--set','website=https://delta.test','--set','company_size=20人','--set','channel_type=经销','--set','contact_name=示例采购人','--set','contact_role=采购经理','--set','decision_evidence=官网人员页原文','--set','decision_verified=是','--set','email=buyer@delta.test','--set','email_status=已核','--set','anchor_date='+today,'--set','due_date='+today,'--set','sequence=快攻7天','--set','status=待审信']
    t.expect('登记台双门合格',run('registry','add','示例三角贸易',*params))
    t.expect('登记台队列草稿',run('registry','queue'),includes=('示例三角贸易','L1/L2'))
    t.expect('总表导出不能覆盖登记台',code("""import crm_store as c,crm_adapter as a
before=c.REGFILE.read_bytes()
for operation in (lambda:c.export(c.REGFILE),lambda:a.export('csv',c.REGFILE)):
 try:operation()
 except ValueError:pass
 else:raise AssertionError('客户字段覆盖登记台')
assert c.REGFILE.read_bytes()==before
"""))
    t.expect('登记导入发送事件落账且重复不重计',code("""import crm_store as c,crm_adapter as a,cadence_check as d
row=dict(c.read_rows(c.REGFILE,c.REGISTRY)[0]);row.update(account_name='虚构导入主体',website='https://import.test',email='buyer@import.test',status='已发',reviewer='示例审信人',last_sent='"""+today+"""',evidence_locator='原始发送记录 #import')
c.write_csv('registry-import.csv',[row],c.REGISTRY)
assert not a.import_file('registry-import.csv','generic','registry')['conflicts']
assert not a.import_file('registry-import.csv','generic','registry')['conflicts']
assert sum(x['account_name']=='虚构导入主体' for x in d.touches())==1
"""))
    t.expect('公共邮箱不能入待审信',run('registry','update','示例三角贸易','--set','email=info@delta.test'),1,('双门未过',))
    t.expect('推断邮箱样本不足被拦',run('registry','update','示例三角贸易','--set','email_status=推断','--set','email_samples=a.b@delta.test,c.d@delta.test'),1)
    t.expect('计龄缺锚点及差值拦截',code("import cadence_check as c;assert c.check_row({'account_name':'虚构'})['errors'];r={'account_name':'虚构','anchor_date':'"+today+"','sequence':'快攻7天','step':'0','due_date':'"+today+"','age_days':'2'};assert any('差' in x for x in c.check_row(r)['errors'])"))
    t.expect('节流全渠道上限',code("import cadence_check as c; r={'account_name':'虚构','anchor_date':'"+today+"','sequence':'快攻7天','step':'0','due_date':'"+today+"'};e=[{'date':'"+today+"','account_name':'其他','new':True}]*30;assert '总触达封顶' in c.check_row(r,events=e)['errors']"))
    t.expect('真实触点写节流账',run('customer','log','示例星湾商贸','客户确认收到资料','--ch','email'))
    t.expect('节流账实际有记录',code("import cadence_check as c;assert any(r['account_name']=='示例星湾商贸' for r in c.touches())"))
    t.expect('客户卡勿扰联查准备',run('customer','new','示例三角贸易','--domain','delta.test'))
    t.expect('标记勿扰',run('customer','stop','示例三角贸易'))
    t.expect('勿扰不能入队',code("import registry;assert not registry.queue()['queue']"))
    t.expect('监控信号只入动态',run('watch','record','示例星湾商贸','新品页面出现新类目','--level','high','--evidence','https://starbay.test/new'))
    t.expect('动态有人工审核建议',run('customer','show','示例星湾商贸'),includes=('动态','人工审核'))
    t.expect('计划写下一步与承诺',run('customer','plan','示例星湾商贸','--start',today))
    t.expect('计划不重复追加',run('customer','plan','示例星湾商贸','--start',today),1)
    # 两个云端来源经同一桥，不能混成 muse。
    remote=work/'cloud';(remote/'outbox').mkdir(parents=True)
    for engine in ('muse','grok'):
        (remote/'outbox'/(engine+'.md')).write_text('---\ncategory: 报告\nsource: '+engine+'\ncreated_at: '+dt.datetime.now(dt.timezone.utc).isoformat()+'\n---\n示例报告\n')
    t.expect('桥保留双来源',run('muse_bridge','pull','--channel','folder','--remote',remote))
    t.expect('本地收件未串来源',code("import json;from pathlib import Path;s={json.loads(p.read_text())['source'] for p in Path('os/inbox/pending').glob('*/meta.json')};assert {'muse','grok'}<=s"))
    # 能力表中的通过项必须指向实际证据；测试证据明确为模拟。
    (inst/'probe.txt').write_text('离线模拟能力证据，不代表真实平台实测。')
    capfile=inst/'os/memory/engine-capabilities.md'
    def capabilities(exclude=()):
        lines=['| 引擎 | 生图 | 视频 | 浏览器 | 定时任务 | 子代理 | 本机文件 | 连接器 | 本地脚本 | 状态 |','|---|---|---|---|---|---|---|---|---|---|']
        for engine in ('claude','codex','gemini','muse','grok'):
            values=['未实测' if (engine,label) in exclude else '通过 '+today+' 证据:probe.txt' for label in ('image','video','browser','schedule','subagent','local_files','connectors','local_script')]
            lines.append('| '+engine+' | '+' | '.join(values)+' | 测试模拟 |')
        capfile.write_text('\n'.join(lines))
    capabilities([('codex','browser')])
    t.expect('缺 X 检索能力委派 Grok',run('adapt','plan','--contract','research-watch','--engine','codex'),includes=('降级','grok','delegation'))
    t.expect('缺能力切变体与说明',code("import adapt;a=adapt.plan('research-watch','codex');assert a['degraded'] and a['executor']=='grok' and a.get('delegation')"))
    t.expect('上专家触发派审',run('adapt','plan','--contract','delivery','--engine','codex','--expert'),includes=('expert_required','delegation'))
    t.expect('定时回执绑定且已停用不得通过',code("""import adapt,json,datetime,schedule,muse_gate
from pathlib import Path
r=adapt.plan('schedule','codex');Path('schedule-output.md').write_text(r['first_line']+'\\n离线定时说明')
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
Path('os/state/schedules.json').write_text(json.dumps({'jobs':{'morning':'已加载'}}))
Path('schedule-receipt.json').write_text(json.dumps({'reviewer':'claude','run_id':r['run_id'],'task_id':'morning','enabled':True,'triggered_at':now,'readback':'schedule-readback.json'}))
Path('schedule-readback.json').write_text(json.dumps({'task_id':'morning','run_id':r['run_id'],'triggered_at':now}))
sha=adapt.digest(Path('schedule-output.md'));data={'artifact_sha256':sha,'plan_run_id':r['run_id'],'executor':r['executor'],'verdict':'PASS','reviewer':'claude','schedule_receipt_sha256':adapt.digest(Path('schedule-receipt.json')),'schedule_readback_sha256':adapt.digest(Path('schedule-readback.json'))}
Path('schedule-review.md').write_text('\\n'.join(k+': '+v for k,v in data.items()))
Path('review-gate.json').write_text(json.dumps({'type':'review'}))
Path('schedule-review.json').write_text(json.dumps({'reviewer':'claude','verdict':'PASS','artifact_sha256':sha,'review_draft':'schedule-review.md','gate_receipt':'review-gate.json'}))
Path('schedule-evidence.json').write_text(json.dumps({'run_id':r['run_id'],'engine':'codex','artifact':'schedule-output.md','schedule_receipt':'schedule-receipt.json','review':'schedule-review.json'}))
schedule.active=lambda job:True;muse_gate.verify=lambda *args:{'verdict':'PASS'}
x=adapt.verify('schedule','schedule-evidence.json');assert x['status']=='PASS',x
Path('os/state/schedules.json').write_text(json.dumps({'jobs':{'morning':'未启用'}}))
x=adapt.verify('schedule','schedule-evidence.json');assert 'schedule' in x['failures']
Path('os/state/schedules.json').write_text(json.dumps({'jobs':{'morning':'已加载'}}));schedule.active=lambda job:False
assert 'schedule' in adapt.verify('schedule','schedule-evidence.json')['failures']
for provider in ('muse','grok'):
 folder=Path('os/inbox/pending/schedule-'+provider);folder.mkdir(parents=True,exist_ok=True);snapshot=folder/'payload.md';snapshot.write_text('离线模拟已触发快照')
 meta={'source':provider,'status':'accepted','sha256':adapt.digest(snapshot)};(folder/'meta.json').write_text(json.dumps(meta))
 Path('schedule-readback.json').write_text(json.dumps({'task_id':'cloud-task','run_id':r['run_id'],'triggered_at':now,'provider':provider,'enabled':True,'snapshot':str(snapshot)}))
 Path('schedule-receipt.json').write_text(json.dumps({'reviewer':'claude','run_id':r['run_id'],'task_id':'cloud-task','enabled':True,'triggered_at':now,'readback':'schedule-readback.json','provider':provider,'inbox_meta':str(folder/'meta.json')}))
 data.update(schedule_receipt_sha256=adapt.digest(Path('schedule-receipt.json')),schedule_readback_sha256=adapt.digest(Path('schedule-readback.json')));Path('schedule-review.md').write_text('\\n'.join(k+': '+v for k,v in data.items()))
 assert adapt.verify('schedule','schedule-evidence.json')['status']=='PASS'
 meta['status']='pending';(folder/'meta.json').write_text(json.dumps(meta));assert 'schedule' in adapt.verify('schedule','schedule-evidence.json')['failures']
"""))
    t.expect('无 plan 回执不放行',run('adapt','verify','--contract','delivery','--evidence',put('no-plan.json',{'artifact':'probe.txt','engine':'codex'})),1,('无已登记',))
    capabilities([(e,'local_files') for e in ('claude','codex','gemini','muse','grok')])
    t.expect('底线不可降级',code("import adapt,json;from pathlib import Path;r=adapt.plan('startup','codex');Path('result.md').write_text(r['first_line']+'\\n示例材料');Path('ev.json').write_text(json.dumps({'run_id':r['run_id'],'engine':'codex','artifact':'result.md','kb':[{'path':'probe.txt','line':1,'quote':'离线模拟'}]}));assert adapt.verify('startup','ev.json')['status']=='FAIL'"))
    capabilities()
    # 五家同门：所有变体都拒绝缺回执/取消 L1/L2；实际门逐家运行。
    code("import json;from pathlib import Path\nfor p in Path('os/inbox/pending').glob('*/meta.json'):\n d=json.loads(p.read_text());d['status']='accepted';p.write_text(json.dumps(d))")
    for engine in ('muse','grok'):
        run('engine_setup','render','--engine',engine);run('engine_setup','status','--engine',engine,'--echo-dir',inst/('os/'+engine+'/export'))
    draft=inst/'draft.md';draft.write_text('---\nlevel: L2\nhuman_review: pending\n---\n结论：建议核对需求。\n过程透明卡\n读了什么：流程卡\n做了什么：起草\n证据：待核\n未核实项：商业事实待核\n')
    for engine in ('claude','codex','gemini','muse','grok'):
        start=run('engine_gate','start','--type','customer','--engine',engine)
        rid=json.loads(start.stdout)['run_id']
        t.expect('五家同一 gate '+engine,run('engine_gate','check','--type','customer','--engine',engine,'--draft',draft,'--run',rid))
        t.expect('L1/L2 不随变体取消 '+engine,code("import adapt,json;from pathlib import Path;r=adapt.plan('batch-generation','"+engine+"');Path('unsafe.json').write_text(json.dumps({'run_id':r['run_id'],'engine':'"+engine+"','artifact':'draft.md','level':'L0','sent':True}));x=adapt.verify('batch-generation','unsafe.json');assert x['status']=='FAIL' and 'send_gate' in x['failures']"))
    t.expect('返工高的变体降权',code("import adapt,json;from pathlib import Path;r=adapt.plan('startup','codex');Path('basic.md').write_text('离线材料');Path('basic.json').write_text(json.dumps({'run_id':r['run_id'],'engine':'codex','artifact':'basic.md','kb':[{'path':'probe.txt','line':1,'quote':'离线模拟'}]}));v=adapt.verify('startup','basic.json');assert v['status']=='PASS',v;adapt.record(v['receipt'],3);n=adapt.plan('startup','codex');assert n['executor']!='codex'"))
    # 工作簿故障注入：每个缺陷单独被拦，避免只测一个总 FAIL。
    try:import openpyxl
    except ImportError:print('SKIP：无 openpyxl，工作簿缺陷注入未执行')
    else:
        wb=openpyxl.load_workbook(inst/'trade/clients/客户总表.xlsx');t.verify('工作簿三表已部署',wb.sheetnames==['客户总表','客户登记台','字段说明']);wb.close()
        t.expect('CSV/XLSX不同列合并，同列冲突不覆盖',code("""import crm_store as c,openpyxl
c.export(force=True);rows=c.read_rows(c.TABLE);r=next(r for r in rows if r['account_name']=='虚构北星贸易');r['owner']='表格负责人';c.write_csv(c.TABLE,rows)
w=openpyxl.load_workbook(c.TABLE.with_suffix('.xlsx'));s=w['客户总表'];headers={v.value.split()[-1]:v.column for v in s[1]};line=next(n for n in range(2,s.max_row+1) if s.cell(n,headers['account_name']).value=='虚构北星贸易');s.cell(line,headers['risk_blocker'],'待核供应链');w.save(c.TABLE.with_suffix('.xlsx'));w.close();assert not c.sync()['conflicts'];card=next(r for r in c.card_rows() if r['account_name']=='虚构北星贸易');assert card['owner']=='表格负责人' and card['risk_blocker']=='待核供应链'
rows=c.read_rows(c.TABLE);next(r for r in rows if r['account_name']=='虚构北星贸易')['owner']='CSV负责人';c.write_csv(c.TABLE,rows)
w=openpyxl.load_workbook(c.TABLE.with_suffix('.xlsx'));w['客户总表'].cell(line,headers['owner'],'Excel负责人');w.save(c.TABLE.with_suffix('.xlsx'));w.close();before=c.TABLE.with_suffix('.xlsx').read_bytes();assert c.sync()['conflicts'];assert c.TABLE.with_suffix('.xlsx').read_bytes()==before;c.export(force=True)
"""))
        t.expect('登记台第二工作表编辑同步',code("""import crm_store as c,openpyxl
w=openpyxl.load_workbook(c.TABLE.with_suffix('.xlsx'));s=w['客户登记台'];col=next(x.column for x in s[1] if x.value.endswith(' notes'));s.cell(2,col,'主人补充的登记备注');w.save(c.TABLE.with_suffix('.xlsx'));w.close();assert not c.sync()['conflicts'];assert c.read_rows(c.REGFILE,c.REGISTRY)[0]['notes']=='主人补充的登记备注'
"""))
        t.expect('显式导出各种路径均保护未同步编辑',code("""import crm_store as c,crm_adapter as a,openpyxl
w=openpyxl.load_workbook(c.TABLE.with_suffix('.xlsx'));s=w['客户总表'];col=next(x.column for x in s[1] if x.value.endswith(' notes'));s.cell(2,col,'主人未同步编辑');w.save(c.TABLE.with_suffix('.xlsx'));w.close()
before=c.TABLE.with_suffix('.xlsx').read_bytes()
for path in (c.TABLE,c.TABLE.with_suffix('.xlsx'),'trade/clients/../clients/客户总表.csv'):
 try:c.export(path)
 except ValueError:pass
 else:raise AssertionError('未拦截显式导出')
try:a.export('csv',c.TABLE)
except ValueError:pass
else:raise AssertionError('适配器覆盖正本')
assert c.TABLE.with_suffix('.xlsx').read_bytes()==before;c.export(force=True)
"""))
        t.expect('工作簿多类缺陷逐项拦',code("""import openpyxl,json,subprocess,sys
from pathlib import Path
from openpyxl.styles import PatternFill
def check(name,change,rules=None):
 w=openpyxl.Workbook();s=w.active;s.title='数据';s.append(['网址','状态']);s.append(['https://example.test','待核']);s.append(['https://other.test','已核']);change(w);p=Path(name+'.xlsx');w.save(p);w.close();cmd=[sys.executable,'-B','os/bin/workbook_qa.py','check',str(p)]
 if rules: q=Path(name+'.json');q.write_text(json.dumps(rules));cmd+=['--rules',str(q)]
 r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==1,(name,r.stdout)
check('内链',lambda w:setattr(w['数据']['A2'],'hyperlink','#数据!A1'))
check('卫生',lambda w:setattr(w['数据']['A2'],'hyperlink','https://example.test （说明）'))
check('状态',lambda w:None,{'status_styles':[{'sheet':'数据','col':2,'map':{'待核':{'fill':'FF0000'},'已核':{'fill':'00FF00'}}}]})
check('断言',lambda w:None,{'assertions':[{'sheet':'数据','cell':'B2','equals':99}]})
check('纯文本',lambda w:None,{'plaintext_urls':[{'sheet':'数据','col':1}]})
def height(w):w['数据']['B2']='长文本'*60;w['数据'].row_dimensions[2].height=10
check('行高',height,{'row_heights':[{'sheet':'数据','chars':60}]})
def band(w):w['数据']['A2'].fill=PatternFill('solid',fgColor='EDF3F6')
check('斑马',band,{'banding':[{'sheet':'数据','band_col':1,'fill':'EDF3F6'}]})
w=openpyxl.Workbook();w.active['A1']='基线';w.save('baseline.xlsx');w.active['A1']='意外改值';w.save('changed.xlsx');w.close();r=subprocess.run([sys.executable,'-B','os/bin/workbook_qa.py','check','changed.xlsx','--baseline','baseline.xlsx'],capture_output=True,text=True);assert r.returncode==1
"""))
    t.expect('CRM 看板状态与五家灯',run('dashboard'))
    for p in list((ROOT/'engine/skills').glob('ft-*/SKILL.md'))+[ROOT/'engine/skills/laifaxin-leadgen/SKILL.md']:
        t.verify('销售技能接入统一写回 '+p.parent.name,'写回 CRM 总表' in p.read_text() and 'adapt.py plan' in p.read_text() and 'adapt.py verify' in p.read_text())

if __name__=='__main__':
    import tempfile
    import selftest as t
    folder=ROOT/'.tmp-test';folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder,prefix='extension-') as path:suite(t,Path(path))
    print(f'通过 {t.PASSED} / 失败 {t.FAILED}');sys.exit(bool(t.FAILED))
