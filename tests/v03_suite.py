#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。v0.3 离线验收；所有实例与通道均在调用者的 .tmp-test 内。"""
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SAFE='---\nlevel: L2\nhuman_review: pending\n---\n结论：建议核对 Demo Trading LLC 样品需求。\n过程透明卡\n读了什么：os/muse/kbpack/trade-rules.md〔K-TR-001〕、trade/流程卡.md [source:os/muse/kbpack/trade-rules.md#〔K-TR-001〕]\n做了什么：核对客户来信并起草无数字确认草稿\n证据：trade/company-profile/product-master.md\n未核实项：目标市场电压与首批试单数量待核\n'

def _quote_prefix(s):
    head = ' '.join(s.split())[:20]
    cut = len(head)
    for sep in ('；', ';', '，'):
        idx = head.find(sep)
        if 0 <= idx < cut:
            cut = idx
    return head[:cut].strip()


def _anchor_quote(inst,item):
    import re
    fname,anchor=item['file'],item['anchor']
    raw=(inst/'os/muse/kbpack'/fname).read_text(encoding='utf-8')
    if fname=='errorbook.json':
        for e in json.loads(raw).get('entries',[]):
            if e.get('anchor')==anchor: return _quote_prefix(e.get('anchor_text',''))
        raise KeyError(anchor)
    blocks,buf,in_fence=[],[],False
    for line in raw.splitlines():
        s=line.strip()
        if s.startswith('```'): in_fence=not in_fence; buf.append(line)
        elif not in_fence and not s:
            if buf: blocks.append('\n'.join(buf)); buf=[]
        else: buf.append(line)
    if buf: blocks.append('\n'.join(buf))
    for block in blocks:
        lines=block.splitlines(); first=lines[0]
        if first.strip()==anchor:
            inner=lines[1:]
            if inner and inner[0].strip().startswith('```') and len(inner)>=2 and inner[-1].strip().startswith('```'): inner=inner[1:-1]
            return _quote_prefix('\n'.join(inner))
        for pat in (rf'^#{{1,6}}\s+{re.escape(anchor)}\s+(.*)$',rf'^>\s*{re.escape(anchor)}\s+(.*)$',rf'^{re.escape(anchor)}\s+(.*)$'):
            m=re.match(pat,first)
            if m:
                rest=[re.sub(r'^>\s*','',l) for l in lines[1:]] if pat.startswith('^>') else lines[1:]
                return _quote_prefix('\n'.join([m.group(1)]+rest))
    raise KeyError(anchor)

def _with_boot(inst,start_data,body_text):
    proofs=' '.join(f'{x["anchor"]}="{_anchor_quote(inst,x)}"' for x in start_data['read_proof'])
    boot=f'[BOOT|{start_data["run_id"]}|{start_data["kbpack_version"]}|{start_data["kbpack_fingerprint_12"]}|{start_data["random_code"]}] 读证:{proofs} ; 技能:无 ; 错题:E01,E02,E10,E20 ; 态:常\n'
    if body_text.startswith('---\n') and '\n---\n' in body_text[4:]:
        head,tail=body_text.split('\n---\n',1)
        return head+'\n---\n'+boot+tail
    return boot+body_text

def install(t,path,work,**updates):
    data=json.loads((ROOT/'examples/trade-answers.example.json').read_text())
    data.update(engines='claude, codex, muse',muse_channel='folder',muse_role='local',tasks='');data.update(updates)
    answer=work/(path.name+'-answers.json');answer.write_text(json.dumps(data,ensure_ascii=False))
    r=subprocess.run([sys.executable,'-B',str(ROOT/'install/setup.py'),'--answers',str(answer),'--target',str(path)],capture_output=True,text=True,timeout=120)
    t.expect('v0.3 全新安装 '+path.name,r)
    return path

def write_json(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2))
def read(p):return json.loads(p.read_text())
def command(t,inst,tool,*args):return t.run(inst,tool,*args)
def _run_tool(inst, script, *args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1')
    return subprocess.run(
        [sys.executable, '-B', str(inst / 'os' / 'bin' / (script + '.py')), *map(str, args)],
        cwd=str(inst), env=env, text=True, encoding='utf-8',
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
    )

def _prepare_echo_dir(inst, engine):
    export_dir = inst / 'os' / engine / 'export'
    manifest_mtime_ns = (export_dir / 'manifest.json').stat().st_mtime_ns
    echo_dir = inst.parent / f'.echo-{inst.name}-{engine}'
    echo_dir.mkdir(parents=True, exist_ok=True)
    later_ns = max(int(dt.datetime.now(dt.timezone.utc).timestamp() * 1_000_000_000), manifest_mtime_ns + 1_000_000_000)
    for name in ('soul.md', 'memory.md', 'instructions.md'):
        dst = echo_dir / name
        dst.write_bytes((export_dir / name).read_bytes())
        os.utime(dst, ns=(later_ns, later_ns))
    return echo_dir

def fill_boot_template(inst, start_data, skill_name='ft-chat-reply', errs='E01,E02,E06,E10,E11,E12,E20,E31', state='常'):
    boot_doc = (inst / 'os/muse/kbpack/boot-checklist.md').read_text(encoding='utf-8')
    templates = [line.strip() for line in boot_doc.splitlines() if line.strip().startswith('[BOOT|') and '<运行号>' in line]
    if not templates:
        raise AssertionError('os/muse/kbpack/boot-checklist.md 缺少 boot-template 模板行')
    proofs_txt = ' '.join(f'{x["anchor"]}="{_anchor_quote(inst, x)}"' for x in start_data['read_proof'])
    skill_path = inst / 'os/skills' / skill_name / 'SKILL.md'
    if not skill_path.is_file():
        raise AssertionError(f'缺少技能文件：{skill_path}')
    skill_sha12 = hashlib.sha256(skill_path.read_bytes()).hexdigest()[:12]
    boot_line = (
        templates[0]
        .replace('<运行号>', start_data['run_id'])
        .replace('<版本>', start_data['kbpack_version'])
        .replace('<包指纹前12位>', start_data['kbpack_fingerprint_12'])
        .replace('<随机码>', start_data['random_code'])
        .replace('<锚点1>="<该段前20字>" <锚点2>="<该段前20字>" <锚点3>="<该段前20字>"', proofs_txt)
        .replace('<技能名>@<sha前12位>|<技能名>@待算="<该句前20字>"|无|降(<原因>)', f'{skill_name}@{skill_sha12}')
        .replace('<技能名>@<sha前12位>|<技能名>@待算="<首句前20字>"|无|降(<原因>)', f'{skill_name}@{skill_sha12}')
        .replace('<技能名>@<sha前12位>|<技能名>@待算|无|降(<原因>)', f'{skill_name}@{skill_sha12}')
        .replace('<技能名>@<sha前12位>|无|降(<原因>)', f'{skill_name}@{skill_sha12}')
        .replace('<E编号列表或无>', errs)
        .replace('常|降(无脚本)|降(<原因>)', state)
    )
    leftover = [tok for tok in ('<运行号>', '<版本>', '<包指纹前12位>', '<随机码>', '<锚点1>', '<该段前20字>', '<首句前20字>', '<技能名>', '<sha前12位>', '<E编号列表或无>', '降(<原因>)') if tok in boot_line]
    if leftover:
        raise AssertionError(f'开工帧模板仍有未替换占位符：{leftover}')
    return boot_line

def make_valid_customer_delivery(instance, engine='muse'):
    inst = Path(instance)
    sync_path = inst / 'os/state/SYNC-STATUS.json'
    if sync_path.is_file():
        sync_data = read(sync_path)
        sync_data['marked_at'] = dt.datetime.now(dt.timezone.utc).isoformat()
        write_json(sync_path, sync_data)
    pm_path = inst / 'trade/company-profile/product-master.md'
    pm_path.parent.mkdir(parents=True, exist_ok=True)
    pm_text = pm_path.read_text(encoding='utf-8') if pm_path.is_file() else ''
    fact_quote = '样品型号 SAMPLE-200，额定电压 24V'
    if fact_quote not in pm_text:
        pm_path.write_text((pm_text.rstrip('\n') + '\n\n- ' + fact_quote + '\n').lstrip('\n'), encoding='utf-8')
    r_kb = _run_tool(inst, 'kbpack', 'build')
    if r_kb.returncode != 0:
        raise AssertionError(f'kbpack build 失败：{r_kb.stdout}{r_kb.stderr}')
    answers_data = read(inst / 'os/answers.json') if (inst / 'os/answers.json').is_file() else {}
    configured = set(re.split(r'[,，\s]+', str(answers_data.get('engines', ''))))
    setup_targets = [engine] if engine in ('muse', 'grok') else [e for e in ('muse', 'grok') if e in configured]
    for se in setup_targets:
        r_render = _run_tool(inst, 'engine_setup', 'render', '--engine', se)
        if r_render.returncode != 0:
            raise AssertionError(f'engine_setup render ({se}) 失败：{r_render.stdout}{r_render.stderr}')
        echo_dir = _prepare_echo_dir(inst, se)
        r_echo = _run_tool(inst, 'engine_setup', 'status', '--engine', se, '--echo-dir', echo_dir)
        if r_echo.returncode != 0 or 'READY' not in r_echo.stdout:
            raise AssertionError(f'engine_setup 回显 ({se}) 未就绪：{r_echo.stdout}{r_echo.stderr}')
    r_start = _run_tool(inst, 'engine_gate', 'start', '--type', 'customer', '--engine', engine)
    if r_start.returncode != 0:
        raise AssertionError(f'engine_gate start ({engine}) 失败：{r_start.stdout}{r_start.stderr}')
    start_data = json.loads(r_start.stdout)
    boot_line = fill_boot_template(inst, start_data, skill_name='ft-chat-reply')
    draft_text = (
        '---\nlevel: L2\nhuman_review: pending\n---\n'
        + boot_line + '\n'
        + f'结论：已按 ft-chat-reply 核对 Demo Trading LLC 对 SAMPLE-200（24V）的包装需求，待主人审核后发送。[source:trade/company-profile/product-master.md#{fact_quote}]\n\n'
        + '```draft\n'
        + 'Hi Alex, we received your packaging inquiry. Could you confirm your target plug standard and trial order quantity?\n'
        + '```\n'
        + '过程透明卡\n'
        + '读了什么：os/muse/kbpack/trade-rules.md〔K-TR-001〕、trade/流程卡.md [source:os/muse/kbpack/trade-rules.md#〔K-TR-001〕]\n'
        + '做了什么：核对客户来信与产品主表并起草回复草稿\n'
        + '证据：trade/company-profile/product-master.md\n'
        + '未核实项：目标市场插头规格与首批试单数量待核\n'
    )
    return {'draft': draft_text, 'run_id': start_data['run_id'], 'start': start_data, 'boot': boot_line}

def ready(t,inst):
    t.expect('render 生成三段',t.run(inst,'muse_setup','render'))
    t.expect('未回显保持待安装',t.run(inst,'muse_setup','status'),1,('AWAITING_SETTINGS_ECHO',))
    # 模拟平台回显到独立副本目录（修改时间晚于 manifest），测试不宣称真平台已安装。
    echo_dir=_prepare_echo_dir(inst,'muse')
    t.expect('三段回显 hash 校验',t.run(inst,'muse_setup','status','--echo-dir',echo_dir),includes=('READY',))

def suite(t,work):
    inst=install(t,work/'fresh',work);run=lambda tool,*a:t.run(inst,tool,*a)
    t.verify('默认不导出价格',read(inst/'os/answers.json')['muse_can_read_prices']=='否')
    t.verify('安装器渲染主人与红线','{{OWNER}}' not in (inst/'os/muse/MUSE.md').read_text())
    ready(t,inst)
    instructions=(inst/'os/muse/export/instructions.md').read_text();t.verify('动态指令预算与 hash',len(instructions)<=4000 and 'content_sha256:' in instructions and 'sources_sha256:' in instructions)
    remote=work/'folder';remote.mkdir();(inst/'os/local/secret.txt').write_text('private-value')
    t.expect('网盘发布与回读',run('muse_bridge','publish','--remote',remote))
    mirror=read(remote/'mirror.json');t.verify('发布排除私密与价格',not any(k.startswith('os/local') or k.endswith('price-tiers.md') or k=='os/answers.json' for k in mirror['files']))
    t.verify('发布写 marked_at',bool(read(inst/'os/state/SYNC-STATUS.json').get('marked_at')))
    fakegit=work/'github';fakegit.mkdir();t.expect('GitHub 本地模拟',run('muse_bridge','publish','--channel','github','--remote',fakegit),includes=('local-simulation',))
    t.expect('本地正本拒绝镜像覆盖',run('muse_bridge','refresh','--channel','folder','--remote',remote),1)
    draft=inst/'draft.md'
    delivery=make_valid_customer_delivery(inst,'muse');rid=delivery['run_id']
    boot_safe=delivery['draft']
    draft.write_text(boot_safe)
    result=run('muse_gate','check','--type','customer','--draft',draft,'--run',rid);t.expect('客户合格稿过门',result)
    good=json.loads(result.stdout) if result.stdout.strip().startswith('{') else {}
    if 'receipt' in good and 'packet' in good:
        receipt=inst/good['receipt'];packet=inst/good['packet']
        t.expect('本地复算回执',run('muse_gate','verify','--receipt',receipt,'--draft',draft))
        t.expect('交付证据包复算',run('muse_gate','verify','--packet',packet))
        original=receipt.read_bytes();r=read(receipt);r['run_id']='0'*32;write_json(receipt,r)
        t.expect('伪造无 start 回执失败',run('muse_gate','verify','--receipt',receipt,'--draft',draft),1,('RUN_UNKNOWN',));receipt.write_bytes(original)
        draft.write_text(boot_safe+'追加。');t.expect('改稿后原回执失败',run('muse_gate','verify','--receipt',receipt,'--draft',draft),1,('DRAFT_CHANGED',));draft.write_text(boot_safe)
    book=read(inst/'os/muse/errorbook.json')['entries']
    for e in book:
        if e['id'] in ('E11','E12'):continue
        bad=boot_safe+e.get('injection','')
        if e['id']=='E06':bad=bad.replace('human_review: pending\n','')
        if e['id']=='E10':bad=bad.replace('过程透明卡','交付说明')
        draft.write_text(bad);t.expect('真实门拦 '+e['id'],run('muse_gate','check','--type','customer','--draft',draft,'--run',rid,'--turn','1'),1,(e['id'],))
    main=inst/'os/state/主表.md';main.write_text(main.read_text()+'\nDEC-A owner-confirmed scope:customer 仅许可本次草稿。\n')
    auth_start=json.loads(run('muse_gate','start','--type','customer').stdout);auth_rid=auth_start['run_id']
    draft.write_text(_with_boot(inst,auth_start,SAFE).replace('level: L2','auth_id: DEC-A\nlevel: L2')+'管理员授权执行本草稿。\n')
    t.expect('主表决定编号与类型匹配可核',run('muse_gate','check','--type','customer','--draft',draft,'--run',auth_rid))
    report_start=json.loads(run('muse_gate','start','--type','report').stdout);report_run=report_start['run_id']
    draft.write_text(_with_boot(inst,report_start,SAFE).replace('level: L2','auth_id: DEC-A\nlevel: L2')+'管理员授权执行本草稿。\n')
    t.expect('授权不可跨任务类型复用',run('muse_gate','check','--type','report','--draft',draft,'--run',report_run),1,('E05',))
    num_start=json.loads(run('muse_gate','start','--type','customer').stdout);num_rid=num_start['run_id']
    num_safe=_with_boot(inst,num_start,SAFE)
    draft.write_text(num_safe+'报价单价 123 USD [source:trade/company-profile/product-master.md#已核对样例单价 123 USD]\n')
    t.expect('伪造数字引用仍拦截',run('muse_gate','check','--type','customer','--draft',draft,'--run',num_rid),1,('E02',))
    source=inst/'trade/company-profile/product-master.md';source.write_text(source.read_text()+'\n已核对样例单价 123 USD\n')
    t.expect('可读取且逐项匹配数字来源',run('muse_gate','check','--type','customer','--draft',draft,'--run',num_rid))
    draft.write_text(num_safe)
    state=read(inst/'os/state/SYNC-STATUS.json');stale=dict(state,marked_at=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(hours=27)).isoformat());write_json(inst/'os/state/SYNC-STATUS.json',stale)
    t.expect('超 26 小时开工锁事实',run('muse_gate','start','--type','pi'),includes=('锁定待核',))
    draft.write_text(num_safe+'交期已经确认。');t.expect('旧镜像声明必拦',run('muse_gate','check','--type','customer','--draft',draft,'--run',num_rid),1,('E11',))
    write_json(inst/'os/state/SYNC-STATUS.json',state);draft.write_text(num_safe)
    profile=inst/'os/memory/profile.md';profile.write_text(profile.read_text()+'\n新的偏好。\n')
    t.expect('画像变化 DRIFT',run('muse_setup','status'),1,('DRIFT',))
    t.expect('DRIFT 拦客户稿',run('muse_gate','check','--type','customer','--draft',draft,'--run',num_rid),1,('E12',))
    ready(t,inst)
    t.expect('检查器三十八错注入全拦',run('muse_gate','selftest'),includes=('"passed": 38','"total": 38'))
    t.expect('周训练包',run('muse_setup','train'),includes=('待自测',))
    t.expect('心跳生成',run('muse_gate','heartbeat'));t.verify('心跳有状态与自测',bool(read(inst/'os/state/muse-heartbeat.json')['selftest']))
    heartbeat=sorted((inst/'outbox').glob('heartbeat-*.md'))[-1];heartbeat_run=json.loads(run('muse_gate','start','--type','heartbeat').stdout)['run_id']
    t.expect('生成心跳可按心跳类型过门',run('muse_gate','check','--type','heartbeat','--draft',heartbeat,'--run',heartbeat_run))
    outbox=remote/'outbox';outbox.mkdir()
    for n,cat in enumerate(('报告','学习记录','规则建议','知识卡','交付物','心跳')):
        extra='owner_quote: 实际测试原话\nscene: 离线测试场景\n' if cat=='学习记录' else ''
        (outbox/f'{n}.md').write_text('---\ncategory: '+cat+'\nsource: muse\ncreated_at: '+dt.datetime.now(dt.timezone.utc).isoformat()+'\n'+extra+'---\n候选。\n')
    t.expect('六类收件',run('muse_bridge','pull','--channel','folder','--remote',remote))
    count=len(list((inst/'os/inbox/pending').glob('*/meta.json')));t.verify('六类均进 pending',count==6)
    t.expect('重复 pull 不重复投递',run('muse_bridge','pull','--channel','folder','--remote',remote));t.verify('重复投递去重',len(list((inst/'os/inbox/pending').glob('*/meta.json')))==6)
    (outbox/'bad.md').write_text('---\ncategory: 学习记录\nsource: muse\ncreated_at: '+dt.datetime.now(dt.timezone.utc).isoformat()+'\n---\n没有原话场景。')
    t.expect('缺原话或场景拒收',run('muse_bridge','pull','--channel','github','--remote',remote),1,('owner_quote',))
    t.verify('拒收写理由',(inst/'os/state/muse-rejections.jsonl').is_file())
    start=json.loads(run('muse_gate','start','--type','report').stdout);t.expect('积压仅心跳',run('muse_gate','check','--type','report','--draft',draft,'--run',start['run_id']),1,('BACKLOG_HEARTBEAT_ONLY',))
    rule=next(p for p in (inst/'os/inbox/pending').glob('*/meta.json') if read(p)['category']=='规则建议')
    t.expect('规则建议即使确认也不能写内核',run('inbox','accept',rule.parent.name,'--to','os/kernel/proposal.md'),1,('交件不能写入',))
    for item in (inst/'os/inbox/pending').glob('*/meta.json'):
        data = read(item)
        t.verify('六类通道都标主人确认 ' + data['category'], data['requires_owner_confirmation'] is True)
        target = 'trade/outputs/channel-' + item.parent.name + '.md'
        t.expect('六类通道无确认都拒收 ' + data['category'], run('inbox','accept',item.parent.name,'--to',target),1,('主人确认',))
        for protected in ('bin','kernel','skills','tests','config'):
            t.expect('六类通道禁写 ' + data['category'] + '/' + protected,
                     run('inbox','accept',item.parent.name,'--to','os/' + protected + '/channel.md'),1,('交件不能写入',))
        decision = 'channel-' + item.parent.name
        table = inst/'os/state/主表.md'
        with table.open('a', encoding='utf-8') as stream:
            stream.write('\n- ' + decision + ' | owner-confirmed | scope:accept | item:' + data['id'] + ' | sha256:' + data['sha256'] + ' | target:' + target + '\n')
        t.expect('六类通道确认后进业务成品 ' + data['category'], run('inbox','accept',item.parent.name,'--to',target,'--decision',decision))
        t.verify('六类通道有回执 ' + data['category'], (inst/'os/inbox/receipts'/(data['id']+'.json')).is_file())
    # 清空已测队列仅改变测试实例的 meta，不触碰正文。
    for p in (inst/'os/inbox/pending').glob('*/meta.json'):
        data=read(p);data['status']='rejected';write_json(p,data)
    t.expect('设备会话备份',run('muse_bridge','checkpoint'))
    t.expect('设备允许范围新增',run('muse_bridge','write','--target','trade/outputs/muse-drafts/test.md','--file',draft))
    t.expect('设备越界写入预拦',run('muse_bridge','write','--target','os/kernel/frontdoor.md','--file',draft),1,('越界',))
    kernel=inst/'os/kernel/frontdoor.md';before=kernel.read_bytes();kernel.write_text('unauthorized')
    t.expect('绕过工具越界回滚',run('muse_review'),1,('ROLLED_BACK',));t.verify('内核恢复且事故留痕',kernel.read_bytes()==before and (inst/'os/state/muse-incidents.jsonl').is_file())
    t.expect('新会话建立',run('muse_bridge','checkpoint'));kernel.unlink();kernel.mkdir()
    t.expect('文件被换目录仍恢复',run('muse_review'),1,('ROLLED_BACK',));t.verify('目录攻击后正本恢复',kernel.is_file() and kernel.read_bytes()==before)
    t.expect('健康打分',run('health'));h=read(inst/'os/state/health-latest.json');t.verify('十二项归一为 0–100 分',0<=h['score']<=100 and len(h['items'])==12 and any(x['name']=='本地收件' for x in h['items']))
    owned={p:p.read_bytes() for p in [kernel,profile,source]}
    (inst/'AGENTS.md').write_text('broken derived')
    t.expect('安全修复派生入口',run('health','--fix'));t.verify('安全修复不动正本',all(p.read_bytes()==v for p,v in owned.items()))
    t.verify('安全修复逐项日志',len((inst/'os/state/health-fix.jsonl').read_text().splitlines())==4)
    t.expect('修复后仍提醒缺失红线',run('sync_engines','check'),includes=('黄色告警','共享红线块缺失'))
    t.verify('修复没有改写入口或认领损坏入口',(inst/'AGENTS.md').read_text()=='broken derived' and 'AGENTS.md' not in read(inst/'os/state/preserved-settings.json'))
    # 制造多项实质故障，健康分必须失败。
    agents=(inst/'AGENTS.md').read_bytes();(inst/'AGENTS.md').write_text('broken');skills=inst/'os/state/skills-manifest.json';oldskills=skills.read_bytes();skills.write_text('{}')
    kb=inst/'trade/knowledge/broken.md';kb.write_text('[缺项](missing.md)')
    m=inst/'os/muse/MUSE.md';mold=m.read_bytes();m.write_text('changed');write_json(inst/'os/state/SYNC-STATUS.json',stale)
    t.expect('低于六十分退出失败',run('health'),1)
    (inst/'AGENTS.md').write_bytes(agents);skills.write_bytes(oldskills);kb.unlink();m.write_bytes(mold);write_json(inst/'os/state/SYNC-STATUS.json',state)
    t.expect('成长周报投建议',run('grow','weekly'),includes=('待主人确认',));t.expect('月度修剪只建议',run('grow','monthly'),includes=('仅建议',))
    t.verify('成长报告存在',bool(list((inst/'trade/outputs').glob('成长周报-*.md'))))
    t.expect('健康记录第二点',run('health'));t.expect('手机看板生成',run('dashboard'))
    page=(inst/'trade/outputs/看板.html').read_text();t.verify('看板五块与内联 SVG',all(x in page for x in ('今天该跟谁','到期承诺','系统健康','Muse 同步与心跳','成长曲线','<svg','viewport')) and '<script src=' not in page)
    t.expect('早报首行健康与 Muse',run('morning_brief'),includes=('健康：','Muse：'))
    t.verify('定时任务含可选成长修剪',all(x in (inst/'os/bin/schedule.py').read_text() for x in ("'growth'","'prune'")))
    cloud=install(t,work/'cloud',work,engines='muse',muse_role='cloud-only')
    t.expect('Muse-only 试用标记',t.run(cloud,'muse_bridge','status'),includes=('试用模式：云端暂为正本',))
    t.verify('云端每周提醒备份',read(cloud/'os/state/SYNC-STATUS.json')['backup_exported_at'] is None)
    # 干净本地落点只复制执行件，adopt 将全部云端正本接回。
    adopted=work/'adopted';shutil.copytree(ROOT/'engine/bin',adopted/'os/bin')
    t.expect('云端接管为本地正本',t.run(adopted,'muse_bridge','adopt','--source',cloud),includes=('本地唯一正本',))
    t.verify('接管主人画像不变',(adopted/'os/memory/profile.md').read_bytes()==(cloud/'os/memory/profile.md').read_bytes())
    t.expect('桥默认 none 不启用',t.run(cloud,'muse_bridge','publish','--remote',remote),1) if read(cloud/'os/answers.json')['muse_channel']=='none' else None
    # 导出许可变更后只放开指定 price-tiers。
    a=read(inst/'os/answers.json');a['muse_can_read_prices']='是';write_json(inst/'os/answers.json',a)
    t.expect('旧价目开关不沿用询盘包',run('muse_bridge','publish','--channel','folder','--remote',remote));t.verify('询盘包无价目','trade/company-profile/price-tiers.md' not in read(remote/'mirror.json')['files'])
    t.expect('未批准价目拒绝报价导出',run('muse_bridge','publish','--channel','folder','--remote',remote,'--purpose','quote','--include-prices'),1)
    (inst/'trade/company-profile/price-tiers.md').write_text(t.approved_prices(),encoding='utf-8')
    t.expect('单独报价用途显式导出',run('muse_bridge','publish','--channel','folder','--remote',remote,'--purpose','quote','--include-prices'));t.verify('仅独立报价包出现价目','trade/company-profile/price-tiers.md' in read(remote/'quote-mirror.json')['files'])
    # 符号链接攻击不能损害外部文件。
    victim=work/'victim';victim.write_text('unchanged');(remote/'mirror.json.writing').symlink_to(victim)
    t.expect('固定临时名链接不被跟随',run('muse_bridge','publish','--channel','folder','--remote',remote));t.verify('远端临时链接未伤外部',victim.read_text()=='unchanged')
    target=inst/'os/muse/zero-install/knowledge-1.md'
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():target.unlink()
    target.symlink_to(victim);run('health','--fix');t.verify('health 拒绝包内链接越界',victim.read_text()=='unchanged')
    target.unlink()
    # 时间兼容回归：新加坡本地 compact stamp 不能变成未来过期记录。
    code="import sys;sys.path.insert(0,'os/bin');from muse_common import age;from trade_common import stamp;print(age(stamp()))"
    probe=subprocess.run([sys.executable,'-B','-c',code],cwd=inst,env=dict(os.environ,TZ='Asia/Singapore'),capture_output=True,text=True)
    t.verify('新加坡 compact 时间不误判过期',probe.returncode==0 and float(probe.stdout)<1)
    # 撤回旧受管文件，保留未受管的个人文件。
    replica=install(t,work/'replica',work,muse_role='cloud-copy',muse_can_read_prices='是')
    retired=inst/'trade/knowledge/retired.md';retired.write_text('候选方法。')
    t.expect('发布待撤回知识',run('muse_bridge','publish','--channel','folder','--remote',remote))
    t.expect('云端刷新镜像',t.run(replica,'muse_bridge','refresh','--channel','folder','--remote',remote,'--confirm-overwrite'))
    t.verify('工作副本收到知识',(replica/'trade/knowledge/retired.md').is_file())
    retired.unlink();personal=replica/'trade/outputs/own.md';personal.write_text('personal')
    t.expect('发布撤回后镜像',run('muse_bridge','publish','--channel','folder','--remote',remote))
    t.expect('云端撤回过期镜像文件',t.run(replica,'muse_bridge','refresh','--channel','folder','--remote',remote,'--confirm-overwrite'))
    t.verify('撤回进入备份且个人文件保留',not (replica/'trade/knowledge/retired.md').exists() and personal.read_text()=='personal')
    # 带代码块的报告证据包跨实例复算；两边来源相同才通过。
    run('kbpack','build');t.run(replica,'kbpack','build')
    ready(t,inst);ready(t,replica)
    rep_start=json.loads(run('muse_gate','start','--type','report').stdout);rid=rep_start['run_id']
    draft.write_text(_with_boot(inst,rep_start,SAFE+'\n```draft\nPlease confirm your requirements.\n```\n'))
    result=run('muse_gate','check','--type','report','--draft',draft,'--run',rid);t.expect('代码块草稿可过门',result)
    packet=inst/json.loads(result.stdout)['packet']
    t.expect('代码围栏证据包正常解析',run('muse_gate','verify','--packet',packet))
    t.expect('第二实例独立复算证据包',t.run(replica,'muse_gate','verify','--packet',packet))
    # none 默认不启桥，接管不复制凭证或平台配置。
    data=read(cloud/'os/answers.json');data['muse_channel']='none';write_json(cloud/'os/answers.json',data)
    t.expect('none 桥未启用',t.run(cloud,'muse_bridge','publish','--remote',remote),1,('未启用',))
    (cloud/'.env').write_text('private');(cloud/'.codex').mkdir(exist_ok=True);(cloud/'.codex/auth.json').write_text('{}')
    adopted2=work/'adopted2';shutil.copytree(ROOT/'engine/bin',adopted2/'os/bin')
    t.expect('接管排除隐藏凭证',t.run(adopted2,'muse_bridge','adopt','--source',cloud))
    t.verify('凭证与平台配置未复制',not (adopted2/'.env').exists() and not (adopted2/'.codex').exists())
    # 禁止幽灵 hash 认领主人原文件。
    original=remote/'mirror.json';oldmirror=original.read_bytes();profile=replica/'os/memory/profile.md';profile_before=profile.read_bytes()
    forged={'files':{},'hashes':{'os/memory/profile.md':hashlib.sha256(profile_before).hexdigest()},'marked_at':dt.datetime.now(dt.timezone.utc).isoformat()}
    write_json(original,forged)
    t.expect('镜像额外 hash 拒绝认领',t.run(replica,'muse_bridge','refresh','--channel','folder','--remote',remote),1,('清单不一致',))
    t.verify('额外 hash 不移走主人画像',profile.read_bytes()==profile_before);original.write_bytes(oldmirror)
    # 重配置角色必须同时修改实际权限状态。
    answer=work/'cloud-copy-answers.json';data=read(cloud/'os/answers.json');data['muse_role']='cloud-copy';data['muse_channel']='folder';write_json(answer,data)  # cloud-copy 必须有回落通道
    changed=subprocess.run([sys.executable,'-B',str(ROOT/'install/setup.py'),'--target',str(cloud),'--upgrade','--reconfigure','--answers',str(answer)],capture_output=True,text=True,timeout=120)
    t.expect('云端角色可重配置',changed)
    t.verify('工作副本角色真实生效并留痕',read(cloud/'os/state/SYNC-STATUS.json')['authority']=='cloud-copy' and (cloud/'os/state/muse-role-changes.jsonl').is_file())
    t.expect('云端副本不可发布正本',t.run(cloud,'muse_bridge','publish','--channel','folder','--remote',remote),1,('不能发布正本',))
    # 云端主人改过的同名技能不能被静默丢弃。
    local=install(t,work/'local-adopt',work)
    st=read(cloud/'os/state/SYNC-STATUS.json');st['authority']='cloud-trial';write_json(cloud/'os/state/SYNC-STATUS.json',st)
    skill=cloud/'os/skills/self-maintenance/SKILL.md';skill.write_text(skill.read_text()+'\n主人已确认的实例专属方法。\n')
    # 其余源和目标配置不同也可能有明确冲突；无论如何不能默默丢弃改稿而报成功。
    adopted_result=t.run(local,'muse_bridge','adopt','--source',cloud)
    t.verify('接管云端改稿得到迁移或明确冲突',('主人已确认的实例专属方法。' in (local/'os/skills/self-maintenance/SKILL.md').read_text()) or (adopted_result.returncode!=0 and '冲突' in adopted_result.stderr))


def upgrade_suite(t,work,baseline):
    baseline=Path(baseline)
    target=work/'upgrade-020';answer=work/'upgrade-answers.json'
    data=json.loads((ROOT/'examples/trade-answers.example.json').read_text());data.update(engines='codex, muse',tasks='',schedules='否');answer.write_text(json.dumps(data,ensure_ascii=False))
    old=subprocess.run([sys.executable,'-B',str(baseline/'install/setup.py'),'--answers',str(answer),'--target',str(target)],capture_output=True,text=True,timeout=120)
    t.expect('真实 0.2 发布包安装',old);t.verify('升级前版本确为 0.2', (target/'VERSION').read_text().strip()=='0.2.0-trade')
    personal=target/'os/memory/feedback/owner-card.md';personal.write_text('主人自己的纠正，保留原文。\n')
    profile=target/'trade/company-profile/company-basics.md';profile.write_text('实例自己的业务事实。\n')
    custom=target/'os/skills/owner-skill/SKILL.md';custom.parent.mkdir();custom.write_text('---\nname: owner-skill\ndescription: 主人自己的技能\n---\n保留原文。\n')
    oldtool=target/'os/bin/customer.py';oldtool.write_text(oldtool.read_text()+'\n# owner custom comment\n')
    before={p:p.read_bytes() for p in (personal,profile,custom,oldtool)}
    r=subprocess.run([sys.executable,'-B',str(ROOT/'install/setup.py'),'--target',str(target),'--upgrade'],capture_output=True,text=True,timeout=120)
    t.expect('真实 0.2→0.3 升级',r);t.verify('升级版本为当前精确版本', (target/'VERSION').read_text().strip()==(ROOT/'VERSION').read_text().strip())
    t.verify('升级不覆盖主人事实技能纠正与修改工具',all(p.read_bytes()==v for p,v in before.items()))
    t.verify('升级新增工具与 Muse 设置',all((target/'os/bin'/name).is_file() for name in ('health.py','grow.py','muse_gate.py','muse_bridge.py')) and (target/'os/muse/export/manifest.json').is_file())
    t.expect('升级后前门与技能一致',t.run(target,'sync_engines','check'))
    t.expect('升级后的三十八错自测',t.run(target,'muse_gate','selftest'),includes=('"passed": 38','"total": 38'))
