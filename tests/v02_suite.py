#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。v0.2 工具与旧实例迁移验收；只用虚构数据。"""
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def suite(t, instance):
    run, expect, verify = t.run, t.expect, t.verify
    today = dt.date.today().isoformat()
    old = instance / 'legacy-input'; old.mkdir()
    (old / '产品.txt').write_text('型号: CD-20\n品名: 示例产品\nMOQ: 260\n交期: 30天\n',encoding='utf-8')
    (old / '报价.txt').write_text('quotation CD-20',encoding='utf-8')
    original = {p.name:p.read_bytes() for p in old.iterdir()}
    expect('organize scan 只读扫描', run(instance,'organize','scan',str(old)), includes=('扫描 2 个文件','未移动'))
    csvfile = next((instance/'trade/原始资料').glob('_归位建议-*.csv'))
    with csvfile.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f)); fields=list(rows[0])
    verify('扫描不改原件', original=={p.name:p.read_bytes() for p in old.iterdir()})
    expect('未确认 CSV 不操作',run(instance,'organize','apply',str(csvfile)),includes=('复制 0 个文件',))
    def write_rows(rows):
        with csvfile.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    for row in rows: row['confirmed']='yes'
    write_rows(rows)
    expect('organize 默认复制',run(instance,'organize','apply',str(csvfile),'--local-only'),includes=('复制 2 个文件',))
    log=sorted((instance/'trade/原始资料').glob('_归位日志-*.json'))[-1]
    entries=json.loads(log.read_text())['entries']
    verify('复制源不动且目标一致',all(Path(e['source']).read_bytes()==Path(e['destination']).read_bytes() for e in entries))
    expect('重复复制同名不覆盖',run(instance,'organize','apply',str(csvfile),'--local-only'),includes=('复制 2 个文件',))
    log2=sorted((instance/'trade/原始资料').glob('_归位日志-*.json'))[-1]
    verify('同名加序号',all(e['destination']!=p['destination'] for e,p in zip(json.loads(log2.read_text())['entries'],entries)))
    expect('organize 复制撤销',run(instance,'organize','undo',str(log2)),includes=('已撤销',))
    verify('撤销保留源和第一份副本',all(Path(e['source']).is_file() and Path(e['destination']).is_file() for e in entries))
    expect('organize 显式移动',run(instance,'organize','apply',str(csvfile),'--move','--local-only'),includes=('移动 2 个文件',))
    log3=sorted((instance/'trade/原始资料').glob('_归位日志-*.json'))[-1]
    verify('移动后原位置不存在',not list(old.iterdir()))
    expect('organize 移动撤销',run(instance,'organize','undo',str(log3)),includes=('已撤销',))
    verify('移动撤销恢复原件',original=={p.name:p.read_bytes() for p in old.iterdir()})
    expect('organize 重复撤销幂等',run(instance,'organize','undo',str(log3)))
    bad=[dict(rows[0],destination='../escape.txt')];write_rows(bad)
    expect('organize 拒绝越界目标',run(instance,'organize','apply',str(csvfile)),1,('目标必须位于',))
    write_rows([dict(rows[0],sha256='bad')])
    expect('organize 源变化拒绝',run(instance,'organize','apply',str(csvfile)),1,('源文件改变',))
    official=instance/'trade/company-profile/product-master.md'; before=official.read_bytes()
    expect('profile_extract 候选抽取',run(instance,'profile_extract'),includes=('候选','正式档案未修改'))
    draft=instance/'trade/company-profile/_抽取草稿.md'
    verify('抽取包含型号 MOQ 来源',all(v in draft.read_text() for v in ('CD-20','260','30天','产品.txt')))
    verify('抽取不改正式档案',official.read_bytes()==before)

    expect('inbox 投递文字',run(instance,'inbox','add','--source','手机AI','--text','候选结论'))
    ident=sorted((instance/'os/inbox/pending').iterdir())[-1].name
    expect('inbox 待收状态',run(instance,'inbox','list'),includes=('待处理 1 项',ident))
    expect('inbox 入库',run(instance,'inbox','accept',ident,'--to','trade/knowledge/接收结论.md'),includes=('sha256',))
    verify('入库有文件和回执',(instance/'trade/knowledge/接收结论.md').read_text()=='候选结论' and (instance/'os/inbox/receipts'/f'{ident}.json').exists())
    expect('重复 accept 拒绝',run(instance,'inbox','accept',ident,'--to','trade/knowledge/again.md'),1,('已处理',))
    expect('inbox 投递文件',run(instance,'inbox','add','--source','网页AI','--file',str(old/'产品.txt')))
    ident=sorted((instance/'os/inbox/pending').iterdir())[-1].name
    expect('inbox 越界拒绝',run(instance,'inbox','accept',ident,'--to','../escape.md'),1,('目标必须位于',))
    expect('inbox 拒收',run(instance,'inbox','reject',ident,'证据不足'),includes=('证据不足',))
    expect('inbox 无待处理',run(instance,'inbox','list'),includes=('待处理 0 项',))
    kb=instance/'trade/knowledge/v02-method.md';kb.write_text('# 本地测试场景\n测试词 条件核对\n')
    expect('kb_lookup 命中及证据',run(instance,'kb_lookup','测试词','--layer','knowledge','--evidence'),includes=('v02-method.md','L2:','SHA-256'))
    expect('kb_lookup 无命中正确表述',run(instance,'kb_lookup','绝无此关键词9999'),includes=('无命中不等于没有',))
    expect('kb_lookup 层隔离',run(instance,'kb_lookup','绝无此关键词9999','--layer','feedback'),includes=('无命中不等于没有',))

    order={'customer':'虚构验收客户','currency':'USD','terms':'EXW Factory','payment':'30% deposit, 70% balance',
           'valid_until':str(dt.date.today()+dt.timedelta(days=30)), 'deposit_percent':'30',
           'items':[{'model':'CD-20','configuration':'标准配置','quantity':260,'unit_price':'128.50'}]}
    (instance/'trade/company-profile/price-tiers.md').write_text(t.approved_prices())
    orderfile=instance/'order.json'; orderfile.write_text(json.dumps(order,ensure_ascii=False))
    expect('pi_make JSON 独立金额复算',run(instance,'pi_make',str(orderfile)),includes=('33410.00','10023.00','23387.00'))
    output=instance/'trade/outputs/quotes/虚构验收客户'
    verify('PI Markdown CSV 同时输出',any(output.glob('*.md')) and any(output.glob('*.csv')))
    old_files={p.name:p.read_bytes() for p in output.iterdir()}
    expect('pi_make 同名不覆盖',run(instance,'pi_make',str(orderfile)))
    verify('PI 原产物保持不变',all((output/k).read_bytes()==v for k,v in old_files.items()))
    for label,changes in [('未登记价',{'unit_price':'129'}),('数量错',{'quantity':1}),('配置错',{'configuration':'另一配置'})]:
        bad=dict(order,items=[dict(order['items'][0],**changes)]);orderfile.write_text(json.dumps(bad,ensure_ascii=False))
        expect('pi_make 拒绝'+label,run(instance,'pi_make',str(orderfile)),1,('未登记价',))
    orderfile.write_text(json.dumps(dict(order,total='1'),ensure_ascii=False))
    expect('pi_make 拒绝错总额',run(instance,'pi_make',str(orderfile)),1,('总额与独立复算不符',))
    orderfile.write_text(json.dumps(dict(order,deposit_percent='20'),ensure_ascii=False))
    expect('pi_make 拒绝条款矛盾',run(instance,'pi_make',str(orderfile)),1,('付款条款与定金比例不一致',))
    yaml=instance/'order.yaml'
    yaml.write_text('\n'.join(f'{k}: {v}' for k,v in order.items() if k!='items')+'\nitems:\n  - model: CD-20\n    configuration: 标准配置\n    quantity: 260\n    unit_price: 128.50\n')
    expect('pi_make YAML 输入',run(instance,'pi_make',str(yaml)),includes=('33410.00',))

    # Regression cases from independent review: bind model/price to their columns.
    pricefile=instance/'trade/company-profile/price-tiers.md'
    base_price=t.approved_prices()
    pricefile.write_text(base_price.replace('| 有效期 |','| 有效期 | 备注 |').replace('| 2099-12-31 |','| 2099-12-31 | 包装费 USD 1 |'))
    orderfile.write_text(json.dumps(dict(order,items=[dict(order['items'][0],unit_price='1')]),ensure_ascii=False))
    expect('PI 备注金额不能冒充单价',run(instance,'pi_make',str(orderfile)),1,('未登记价',))
    pricefile.write_text(base_price.replace('CD-20 标准配置','EF-10').replace('| 2099-12-31 |','| 2099-12-31 | 替代 CD-20 |'))
    orderfile.write_text(json.dumps(dict(order,items=[dict(order['items'][0],configuration='EF-10')]),ensure_ascii=False))
    expect('PI 备注型号不能冒充登记型号',run(instance,'pi_make',str(orderfile)),1,('未登记价',))
    pricefile.write_text(base_price.replace('CD-20 标准配置','CD-20'))
    orderfile.write_text(json.dumps(order,ensure_ascii=False))
    expect('PI 空配置不允许附加未登记配置',run(instance,'pi_make',str(orderfile)),1,('未登记价',))
    for condition in ('>260','<260'):
        pricefile.write_text(base_price.replace('260 台',condition))
        expect('PI 数量边界不误放 '+condition,run(instance,'pi_make',str(orderfile)),1,('未登记价',))
    pricefile.write_text(base_price + '| EF-10 | 1 台 | USD | 0.10 | EXW Factory | 已批准 | 2099-12-31 |\n')
    multi=dict(order,items=order['items']+[{'model':'EF-10','quantity':1,'unit_price':'0.10'}])
    orderfile.write_text(json.dumps(multi,ensure_ascii=False))
    expect('PI 多行金额和首尾款独立计算',run(instance,'pi_make',str(orderfile)),includes=('33410.10','10023.03','23387.07'))
    pricefile.write_text(base_price.replace('260 台', '>=1 台'))
    import concurrent.futures
    files=[]
    for qty in (100,200):
        file=instance/f'parallel-{qty}.json'
        file.write_text(json.dumps(dict(order,customer='虚构并发客户',items=[dict(order['items'][0],quantity=qty)]),ensure_ascii=False)); files.append(file)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda file: run(instance,'pi_make',str(file)),files))
    verify('PI 并发生成两个任务均成功',all(r.returncode==0 for r in results))
    folder=instance/'trade/outputs/quotes/虚构并发客户'
    expected={'12850.00','25700.00'}; actual=set(); consistent=True
    import re
    for file in folder.glob('*.md'):
        amount=re.search(r'^- 总额：(.*)$',file.read_text(),re.M).group(1)
        with file.with_suffix('.csv').open(encoding='utf-8-sig',newline='') as f:
            csvtotal=next(row[1] for row in csv.reader(f) if row and row[0]=='总额')
        consistent = consistent and amount==csvtotal; actual.add(amount)
    verify('PI 并发整组金额不混写',consistent and actual==expected and not list(folder.glob('*.reserve')))
    pricefile.write_text(base_price)
    product_csv=instance/'trade/company-profile/产品资料/table.csv'
    product_csv.parent.mkdir(parents=True,exist_ok=True)
    product_csv.write_text('model,product name,MOQ,lead time\nEF-10,测试产品,10,20 days\n')
    expect('抽取表格型产品资料',run(instance,'profile_extract'))
    verify('CSV 候选逐列抽取',all(x in draft.read_text() for x in ('EF-10','测试产品','20 days','table.csv:2')))

    expect('sync_engines 正常校验',run(instance,'sync_engines','check'))
    master=instance/'os/kernel/frontdoor.md';master.write_text(master.read_text()+'\n新增共享规则\n')
    expect('sync_engines 未生成校验失败',run(instance,'sync_engines','check'),1,('不一致',))
    expect('sync_engines 生成',run(instance,'sync_engines','generate'))
    expect('sync_engines 生成后通过',run(instance,'sync_engines','check'))
    gemini=instance/'GEMINI.md';gemini.write_text(gemini.read_text()+'\n私加规则\n')
    expect('sync_engines 未采纳差异持续黄色',run(instance,'sync_engines','check'),includes=('黄色告警','候选未自动生效'))
    expect('sync_engines 恢复生成',run(instance,'sync_engines','generate'))
    skill=instance/'os/skills/ft-sales-router/SKILL.md';skill.write_text(skill.read_text()+'\n测试变更\n')
    expect('sync_engines 指纹变更报警',run(instance,'sync_engines','check'),1,('指纹不符',))
    expect('sync_engines 技能重同步',run(instance,'sync_engines','skills'))
    expect('sync_engines 重同步通过',run(instance,'sync_engines','check'))
    for rel in ('.claude/skills','.agents/skills','.gemini/skills'): (instance/rel).unlink()
    expect('sync_engines 复制模式',run(instance,'sync_engines','skills','--mode','copy'))
    expect('sync_engines 复制模式通过',run(instance,'sync_engines','check'))
    # A source upgrade must preserve the configured copy mode and local vendor changes.
    vendor_file=instance/'os/skills/b2b-platforms/SKILL.md'
    vendor_file.write_text(vendor_file.read_text()+'\n本地挂件修改\n')
    upgrade=subprocess.run([sys.executable,'-B',str(ROOT/'install/setup.py'),'--target',str(instance),'--upgrade'],cwd=ROOT,capture_output=True,text=True,timeout=120)
    expect('copy 模式实例可以升级',upgrade)
    verify('壳升级保留挂件本地修改','本地挂件修改' in vendor_file.read_text())
    verify('copy 升级仍是复制目录',not (instance/'.agents/skills').is_symlink())
    (instance/'.agents/skills/ft-sales-router/SKILL.md').write_text('本地修改')
    expect('sync_engines 副本修改报警',run(instance,'sync_engines','check'),1,('指纹不符',))
    expect('sync_engines 拒绝覆盖副本修改',run(instance,'sync_engines','skills','--mode','copy'),1,('拒绝覆盖',))

    expect('dashboard 生成',run(instance,'dashboard'),includes=('看板.html',))
    html=(instance/'trade/outputs/看板.html').read_text()
    verify('dashboard 五项齐全',all(s in html for s in ('今天该跟谁','到期承诺','系统健康','Muse 同步与心跳','成长曲线')))
    expect('exam 列题',run(instance,'exam','list'),includes=('回放题',))
    card=next((instance/'os/memory/feedback').glob('*.md'))
    expect('exam 场景回放',run(instance,'exam','run',card.name),includes=('场景：','应做什么','不应做什么'))
    expect('exam 登记作答',run(instance,'exam','report',card.name,'--answer','先核来源'),includes=('pending',))
    verify('exam 写日志',(instance/'os/memory/exam-log.md').is_file())
    code="import sys,runpy;sys.platform='linux';sys.argv=['schedule.py','status'];runpy.run_path('os/bin/schedule.py',run_name='__main__')"
    env=dict(os.environ,PYTHONPATH=str(instance/'os/bin'),PYTHONDONTWRITEBYTECODE='1')
    expect('schedule 非 macOS 明示',subprocess.run([sys.executable,'-B','-c',code],cwd=instance,env=env,capture_output=True,text=True),includes=('仅支持 macOS',))
    # Exercise launchd generation with an isolated fake home and command stub.
    code = """import sys, importlib.util, subprocess, plistlib
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('sched','os/bin/schedule.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
active=set()
def command(*args):
    if args[0]=='print': return subprocess.CompletedProcess(args,0 if args[1] in active else 1,'','')
    if args[0]=='bootstrap': active.add(args[1]+'/'+Path(args[2]).stem)
    elif args[0]=='bootout': active.discard(args[1])
    return subprocess.CompletedProcess(args,0,'','')
m.command=command
with patch.object(sys,'platform','darwin'),patch.object(Path,'home',return_value=Path.cwd()/'fake-home'):
    sys.argv=['schedule.py','enable']; m.main()
    files=list((Path.home()/'Library/LaunchAgents').glob('*.plist'));assert len(files)==4
    specs=[plistlib.loads(f.read_bytes()) for f in files]
    assert any(x['StartCalendarInterval']=={'Hour':8,'Minute':30} for x in specs)
    assert any(x['StartCalendarInterval']=={'Hour':23,'Minute':30} for x in specs)
    assert any(x['StartCalendarInterval'].get('Weekday')==1 for x in specs)
    assert any(x['StartCalendarInterval']=={'Minute':0} and x['ProgramArguments'][-1]=='collect' for x in specs)
    sys.argv=['schedule.py','disable','morning'];m.main();assert len(active)==3
    assert len(list((Path.home()/'Library/LaunchAgents').glob('*.plist')))==3
    sys.argv=['schedule.py','disable'];m.main();assert not active
print('四个任务时刻正确；单任务停用不影响其余任务')
"""
    expect('schedule 四任务生成和启停隔离',subprocess.run([sys.executable,'-B','-c',code],cwd=instance,env=env,capture_output=True,text=True),includes=('单任务停用不影响其余任务',))
    checkdir=instance/'kb-check-test';checkdir.mkdir()
    (checkdir/'a.md').write_text('---\ndoc_id: a\ntitle: 题\ndescription: 说明\nstatus: draft\nupdated: 2026-12-06\n---\n# 标题\n[文档](b.md)\n{{OWNER}}\n')
    expect('kb_check 断链及泄漏',run(instance,'kb_check',str(checkdir),'--strict-frontmatter'),1,('断链','未替换模板占位符'))
    (checkdir/'a.md').write_text('---\ndoc_id: a\ntitle: 题\ndescription: 说明\nstatus: draft\nupdated: 2026-12-06\n---\n# 标题\n')
    expect('kb_check 合法知识通过',run(instance,'kb_check',str(checkdir),'--strict-frontmatter'),includes=('问题 0 项',))


def migration_suite(t, work):
    instance=work/'legacy-0.1';instance.mkdir()
    answers=json.loads((ROOT/'examples/trade-answers.example.json').read_text()); answers['price_file']='company-profile/price-tiers.md'; answers['schedules']='否'
    paths={'company-profile/product-master.md':'原产品正本\n','company-profile/price-tiers.md':t.approved_prices(),
           'os/clients/old.md':'历史客户原始文本\n','os/knowledge/old.md':'历史知识\n','outputs/quotes/old.md':'旧报价\n',
           '原始资料/旧件.txt':'旧原件\n','departments/开发/projects/old.md':'旧开发项目\n',
           'os/现状.md':'旧主线','os/未完结账.md':'旧待办','os/待补清单.md':'旧缺项',
           'os/memory/feedback/own.md':'自建纠正','os/skills/own/SKILL.md':'自建技能',
           'AGENTS.md':'旧前门自定义规则\n','VERSION':'0.1.0-trade\n','os/answers.json':json.dumps(answers,ensure_ascii=False)}
    for rel,text in paths.items():p=instance/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
    def install():
        return subprocess.run([sys.executable,'-B',str(ROOT/'install/setup.py'),'--target',str(instance),'--upgrade'],cwd=ROOT,capture_output=True,text=True,timeout=120)
    t.expect('0.1.0→0.2 真实安装器迁移',install(),includes=('已迁移旧目录',(ROOT/'VERSION').read_text().strip()))
    for old,new in [('company-profile/product-master.md','trade/company-profile/product-master.md'),('os/clients/old.md','trade/clients/old.md'),('os/knowledge/old.md','trade/knowledge/old.md'),('outputs/quotes/old.md','trade/outputs/quotes/old.md'),('原始资料/旧件.txt','trade/原始资料/旧件.txt'),('departments/开发/projects/old.md','trade/campaigns/旧部门/开发/projects/old.md')]:
        t.verify('迁移复制且旧位置保留 '+old,(instance/old).read_bytes()==(instance/new).read_bytes())
    t.verify('迁移清单有内容',(instance/'os/state/migration-0.2.md').read_text().count('旧位置保留')>=6)
    t.verify('旧前门保全',any(p.read_text()==paths['AGENTS.md'] for p in (instance/'os/state/engine-backups').rglob('AGENTS.md')))
    t.verify('主表收编旧三表',all(v in (instance/'os/state/主表.md').read_text() for v in ('旧主线','旧待办','旧缺项')))
    t.verify('迁移保留自建技能与纠正',(instance/'os/skills/own/SKILL.md').read_text()=='自建技能' and (instance/'os/memory/feedback/own.md').read_text()=='自建纠正')
    t.verify('默认价目转新路径',json.loads((instance/'os/answers.json').read_text())['price_file']=='trade/company-profile/price-tiers.md')
    before={str(p.relative_to(instance/'trade')):p.read_bytes() for p in (instance/'trade').rglob('*') if p.is_file()}
    t.expect('迁移重复执行安全',install())
    t.verify('重复迁移无新副本且不改业务资料',before=={str(p.relative_to(instance/'trade')):p.read_bytes() for p in (instance/'trade').rglob('*') if p.is_file()})
    t.expect('迁移后前门与技能核验',t.run(instance,'sync_engines','check'))
    return instance
