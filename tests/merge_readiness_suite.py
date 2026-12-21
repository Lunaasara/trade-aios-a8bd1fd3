#!/usr/bin/env python3
"""读者：AI。融合开工读证与设置零写入回归，全部使用虚构蓝牙耳机实例。"""
import datetime as dt
import json
import tempfile
from pathlib import Path
import subprocess
import sys
import selftest as t
from v03_suite import install, read, write_json, fill_boot_template

ROOT = Path(__file__).resolve().parents[1]


def suite(work):
    ancestor = work/'AGENTS.md';ancestor.write_text('上层主人设置（虚构）\r\n')
    ancestor_before = (ancestor.read_bytes(),ancestor.stat().st_mtime_ns)
    inst = install(t, work/'instance', work, owner='虚构耳机商', main_products='蓝牙耳机（虚构）', schedules='否')
    run = lambda tool, *args: t.run(inst, tool, *args)
    state = inst/'os/state/SYNC-STATUS.json'
    sync = read(state); sync['marked_at'] = dt.datetime.now(dt.timezone.utc).isoformat(); write_json(state, sync)
    t.expect('构建当前规矩包', run('kbpack', 'build'))
    t.expect('生成候选但不写设置', run('engine_setup', 'render'))
    t.expect('未贴且未读证保持受限', run('engine_setup', 'status'), 1, ('AWAITING_SETTINGS_ECHO',))
    original_settings = {rel: (inst/rel).read_bytes() for rel in ('AGENTS.md','CLAUDE.md','GEMINI.md','SOUL.md')}
    draft = inst/'trade/outputs/虚构耳机草稿.md'
    draft.parent.mkdir(parents=True, exist_ok=True)
    content = ('---\ntype: customer\nlevel: L2\nhuman_review: pending\n---\n{boot}\n'
               '结论：已按 ft-chat-reply 核对虚构蓝牙耳机询盘，交给主人审核。\n\n'
               '```draft\nCould you confirm your preferred headphone style?\n```\n'
               '过程透明卡\n读了什么：os/muse/kbpack/trade-rules.md〔K-TR-001〕与 trade/流程卡.md\n'
               '做了什么：保留原有沟通流程并核对本次询盘范围\n'
               '证据：trade/company-profile/product-master.md\n未核实项：买家所需耳机款式待核\n')

    def started():
        result = run('muse_gate', 'start', '--type', 'customer')
        t.expect('生成当前运行读证', result)
        return json.loads(result.stdout)

    start = started()
    t.verify('新路径抽取实质规矩段落', any(x['file']=='MUSE-CORE.md' for x in start['read_proof']))
    boot = fill_boot_template(inst, start)
    draft.write_text(content.format(boot=boot))
    t.expect('当前读证可以替代设置回显', run('engine_setup','status','--draft',draft), includes=('READY','current-draft-only'))
    t.expect('读证不持久化全局就绪', run('engine_setup','status'), 1, ('AWAITING_SETTINGS_ECHO',))
    result = run('muse_gate','check','--type','customer','--draft',draft,'--run',start['run_id'])
    t.expect('无设置客户稿仍跑完整门并通过', result)
    result_json = json.loads(result.stdout)
    t.verify('读证回执记录 setup_path', result_json.get('setup_path') == 'session-rules-check')
    packet = (inst/result_json['packet']).read_text()
    t.verify('交付包记录 setup_path', packet.count('\"setup_path\": \"session-rules-check\"') == 2)
    if result_json.get('receipt'):
        t.expect('无设置新路径回执可独立复算',run('muse_gate','verify','--receipt',inst/result_json['receipt'],'--draft',draft))
    if result_json.get('packet'):
        t.expect('新路径交付包回传复算',run('muse_gate','verify','--packet',inst/result_json['packet']))
    original = draft.read_text()
    draft.write_text(original.replace(start['random_code'],'00000000'))
    t.expect('错误开工码不判就绪',run('engine_setup','status','--draft',draft),1)
    t.expect('错误开工码拦客户稿',run('muse_gate','check','--type','customer','--draft',draft,'--run',start['run_id']),1,('E12',))
    draft.write_text(original.replace('type: customer','type: heartbeat').replace(start['random_code'],'00000000'))
    t.expect('心跳不能冒充有效开工读证',run('engine_setup','status','--draft',draft),1)
    draft.write_text(original.replace(boot, '我已读过全部规则'))
    t.expect('口头声明不能代替读证',run('muse_gate','check','--type','customer','--draft',draft,'--run',start['run_id']),1,('E12',))
    draft.write_text(original+'\n我已发送给客户。\n')
    t.expect('新路径不减少发送红线检查',run('muse_gate','check','--type','customer','--draft',draft,'--run',start['run_id']),1,('E01',))
    draft.write_text(original.replace('human_review: pending','human_review: absent'))
    t.expect('新路径不减少人工审阅检查',run('muse_gate','check','--type','customer','--draft',draft,'--run',start['run_id']),1,('E06',))
    draft.write_text(original)
    old_sync = state.read_bytes(); changed=read(state);changed['marked_at']='2020-01-01T00:00:00+00:00';write_json(state,changed)
    t.expect('新路径不减少镜像过期检查',run('muse_gate','check','--type','customer','--draft',draft,'--run',start['run_id']),1,('EXPIRED_LOCK',))
    state.write_bytes(old_sync)
    t.verify('读证全过程不写原设置',all((inst/rel).read_bytes()==data for rel,data in original_settings.items()))

    # 无脚本仍复用包内一次性题，只有本地 verify 复算才签发。
    exported=work/'pack'
    t.expect('导出一次性题',run('kbpack','export','--to',exported))
    import anti_laziness_suite as al
    challenge=read(inst/'os/state/muse-gate/challenges.json')['challenges'][0]
    manifest=read(inst/'os/muse/kbpack/manifest.json')
    no_script=al._build_boot(inst,'NO_RUN',manifest,challenge['code'],challenge['read_proof'],state='降(无脚本)')
    bare=content.format(boot=no_script).replace('已按 ft-chat-reply 核对','已核对')+'\n待本地复算。\n'
    draft.write_text(bare)
    t.expect('无脚本抽查题未使用时可核读证且提示待复算',run('engine_setup','status','--draft',draft), includes=('READY','待本地复算'))
    result=run('muse_gate','verify','--draft',draft,'--type','customer')
    t.expect('无设置无脚本读证可本地复算',result)
    t.expect('status --draft 拒已用抽查题',run('engine_setup','status','--draft',draft),1,('AWAITING_SETTINGS_ECHO','CHALLENGE_EXPIRED','待本地复算'))
    t.verify('无脚本回执记录 setup_path',json.loads(result.stdout).get('setup_path')=='session-rules-check')
    t.expect('一次性题不能复用',run('muse_gate','verify','--draft',draft,'--type','customer'),1,('CHALLENGE_EXPIRED',))
    draft.write_text(original)
    # 托管双核验接入就绪检查；本地核验不能冒充云端安装。
    t.expect('明确授权本地补充块',run('managed_settings','update','MUSE.md','--authorize'))
    result=run('engine_setup','status')
    t.expect('本地块双核验但不冒称云端就绪',result,1,('AWAITING_SETTINGS_ECHO','"local_readiness": "READY"'))
    target=inst/'MUSE.md';old_managed=target.read_bytes();target.write_bytes(old_managed+'\n外部更改\n'.encode())
    outside_before=(target.read_bytes(),target.stat().st_mtime_ns)
    t.expect('块外编辑是黄色提醒',run('engine_setup','status'),1,('MANAGED_SETTINGS_OUTSIDE_CHANGED','yellow','你在补充块外改了自己的设置，已保留'))
    t.expect('块外编辑门禁状态仍受限',run('muse_gate','status'),1,('MANAGED_SETTINGS_OUTSIDE_CHANGED',))
    outside_run=started()
    draft.write_text(content.format(boot=fill_boot_template(inst,outside_run)))
    t.expect('块外黄色加有效读证仍不READY',run('engine_setup','status','--draft',draft),1,('MANAGED_SETTINGS_OUTSIDE_CHANGED',))
    t.expect('块外黄色仍拦截客户稿',run('muse_gate','check','--type','customer','--draft',draft,'--run',outside_run['run_id']),1,('E12',))
    t.verify('黄色检查不写设置',outside_before==(target.read_bytes(),target.stat().st_mtime_ns))
    t.expect('主人授权接纳块外新基线',run('managed_settings','update','MUSE.md','--authorize'))
    t.expect('块外更新后恢复待回显',run('engine_setup','status'),1,('AWAITING_SETTINGS_ECHO','"local_readiness": "READY"'))
    # 真正块内手改才落入 FALLBACK。
    target.write_bytes(old_managed.replace('## 外贸版补充'.encode(),'### 外贸版补充'.encode(),1))
    t.expect('托管异常门禁退出失败',run('muse_gate','status'),1,('MANAGED_SETTINGS_FALLBACK',))
    t.expect('托管核验异常退回受限',run('engine_setup','status'),1,('MANAGED_SETTINGS_FALLBACK',))
    fallback_run = started()
    draft.write_text(content.format(boot=fill_boot_template(inst, fallback_run)))
    t.expect('托管异常加有效读证仍不READY',run('engine_setup','status','--draft',draft),1,('MANAGED_SETTINGS_FALLBACK',))
    t.expect('托管异常加读证仍被E12拦截',run('muse_gate','check','--type','customer','--draft',draft,'--run',fallback_run['run_id']),1,('E12',))
    target.write_bytes(old_managed)
    t.expect('剥离已授权托管块',run('managed_settings','strip','MUSE.md','--authorize'))
    t.expect('剥离后自动退出托管状态',run('engine_setup','status'),1,('AWAITING_SETTINGS_ECHO',))

    # 两种卡死都可以仅解除登记；旧回显也不得让异常恢复直接变成 READY。
    for mutation in ('removed','hand-edited'):
        t.expect('解除登记前建立旧回显 '+mutation,run('engine_setup','status','--echo-dir',inst/'os/muse/export'))
        t.expect('解除登记前建立托管 '+mutation,run('managed_settings','update','MUSE.md','--authorize'))
        data=target.read_bytes()
        if mutation=='removed':
            data=data[:data.index(b'\n<!-- trade-supplement:start')]
        else:
            data=data.replace('## 外贸版补充'.encode(),'### 外贸版补充'.encode(),1)
        target.write_bytes(data);before=(data,target.stat().st_mtime_ns)
        t.expect('损坏时仍FALLBACK '+mutation,run('engine_setup','status'),1,('MANAGED_SETTINGS_FALLBACK',))
        args=['strip','MUSE.md','--authorize','--abandon-record']
        if mutation=='hand-edited':
            t.expect('有标记未确认不能解除',run('managed_settings',*args),1,('--confirm-remaining-markers',))
            args.append('--confirm-remaining-markers')
        t.expect('仅解除登记 '+mutation,run('managed_settings',*args),includes=('ABANDONED',))
        t.verify('解除登记内容和时间均不变 '+mutation,before==(target.read_bytes(),target.stat().st_mtime_ns))
        t.expect('解除登记使旧回显失效并回到等待 '+mutation,run('engine_setup','status'),1,('AWAITING_SETTINGS_ECHO','"echo_verified": false'))
        resumed=started();draft.write_text(content.format(boot=fill_boot_template(inst,resumed)))
        t.expect('解除后可走本次读证 '+mutation,run('engine_setup','status','--draft',draft),includes=('READY','session-rules-check'))
        t.expect('解除后客户稿仍经全门检查 '+mutation,run('muse_gate','check','--type','customer','--draft',draft,'--run',resumed['run_id']))
        if mutation=='removed':
            t.expect('解除后重新接管设置',run('managed_settings','update','MUSE.md','--authorize'))
            t.expect('重新接管不能复活旧回显',run('engine_setup','status'),1,('AWAITING_SETTINGS_ECHO','"echo_verified": false'))
            t.expect('重新接管后正常剥离',run('managed_settings','strip','MUSE.md','--authorize'))
            t.expect('正常剥离也不能复活旧回显',run('engine_setup','status'),1,('AWAITING_SETTINGS_ECHO','"echo_verified": false'))
            t.expect('解除后换另一设置文件',run('managed_settings','update','SOUL.md','--engine','muse','--authorize'))
            t.expect('换目标不能复活旧回显',run('engine_setup','status'),1,('AWAITING_SETTINGS_ECHO','"echo_verified": false'))
            t.expect('换目标后正常剥离',run('managed_settings','strip','SOUL.md','--authorize'))
            t.expect('换目标后剥离仍不复活旧回显',run('engine_setup','status'),1,('AWAITING_SETTINGS_ECHO','"echo_verified": false'))

    # 原回显路径仍不需要新增读证状态，不改变 READY / DRIFT / AWAITING 判定。
    t.expect('老用户三段回显仍就绪',run('engine_setup','status','--echo-dir',inst/'os/muse/export'),includes=('READY','"echo_verified": true'))
    t.expect('老用户普通状态保持就绪',run('engine_setup','status'),includes=('READY',))
    source=inst/'trade/流程卡.md'; old=source.read_bytes();source.write_bytes(old+b'\nchanged\n')
    t.expect('老用户来源变动保持DRIFT',run('engine_setup','status'),1,('DRIFT',))
    t.expect('重建知识包但未render仍漂移',run('kbpack','build'))
    drift_run = started()
    draft.write_text(content.format(boot=fill_boot_template(inst,drift_run)))
    # 独立验证读证确实有效，排除测试因为过期帧而误绿。
    script = "import sys;sys.path.insert(0,'os/bin');import muse_gate as g;from pathlib import Path;import json;body=Path(sys.argv[1]).read_text();run=g.valid_run(sys.argv[2],'customer');print(json.dumps(g.rules_readiness(body,'customer',run,g._load_run_state(sys.argv[2],run))));assert g.rules_readiness(body,'customer',run,g._load_run_state(sys.argv[2],run))['verified']"
    t.expect('DRIFT反例的读证本身有效',subprocess.run([sys.executable,'-B','-c',script,str(draft),drift_run['run_id']],cwd=inst,capture_output=True,text=True))
    t.expect('DRIFT加有效读证仍不READY',run('engine_setup','status','--draft',draft),1,('DRIFT',))
    t.expect('DRIFT加有效读证仍E12',run('muse_gate','check','--type','customer','--draft',draft,'--run',drift_run['run_id']),1,('E12',))
    source.write_bytes(old)
    t.expect('来源恢复重建包',run('kbpack','build'))
    t.expect('恢复后重render候选',run('engine_setup','render'))
    t.expect('恢复来源并重新回显仍就绪',run('engine_setup','status','--echo-dir',inst/'os/muse/export'),includes=('READY',))
    # 有完整安装账本时升级不能重写任何原设置，即使账本记成官方版本。
    for rel in ('AGENTS.md','CLAUDE.md','GEMINI.md','MUSE.md','GROKBOT.md','SOUL.md','.gemini/settings.json'):
        path=inst/rel;path.write_bytes(('主人原有设置（虚构）\r\n'+rel).encode())
    before={rel:((inst/rel).read_bytes(),(inst/rel).stat().st_mtime_ns) for rel in ('AGENTS.md','CLAUDE.md','GEMINI.md','MUSE.md','GROKBOT.md','SOUL.md','.gemini/settings.json')}
    answers=work/'instance-answers.json'
    result=subprocess.run([sys.executable,'-B',str(ROOT/'install/setup.py'),'--target',str(inst),'--answers',str(answers),'--upgrade'],capture_output=True,text=True,timeout=180)
    t.expect('融合升级运行成功',result)
    t.verify('所有已有设置逐字节及时间不变',all(((inst/rel).read_bytes(),(inst/rel).stat().st_mtime_ns)==value for rel,value in before.items()))
    t.verify('上层已有设置逐字节及时间不变',(ancestor.read_bytes(),ancestor.stat().st_mtime_ns)==ancestor_before)
    t.verify('补充候选独立保存', all((inst/'os/local/settings-candidates'/rel).is_file() for rel in ('AGENTS.md','SOUL.md','.gemini/settings.json')))
    pending = read(inst/'os/pending-merges.json')
    t.verify('全部设置候选登记进待合并账',all(any(r['file']==rel and r['security'] for r in pending) for rel in before))
    t.expect('保留设置缺红线必须黄色',run('health'), includes=('yellow','待采纳','共享红线块缺失'))
    t.verify('本地补充候选附新增与冲突清单',all(word in (inst/'os/local/settings-candidates/additions-conflicts.md').read_text() for word in ('新增项','与原有冲突项','建议保留原有')))
    t.expect('保留原有设置并如实检查候选',run('sync_engines','check'),includes=('候选未自动生效',))
    for rel in ('AGENTS.md', 'SOUL.md', '.gemini/settings.json'):
        candidate=inst/'os/local/settings-candidates'/rel
        (inst/rel).write_bytes(candidate.read_bytes())
        result=subprocess.run([sys.executable,'-B',str(ROOT/'install/setup.py'),'--target',str(inst),'--ack-merge',rel],capture_output=True,text=True)
        t.expect('逐字采用设置候选可确认 '+rel,result,includes=('已承认合并',))
        remaining = read(inst/'os/pending-merges.json')
        t.verify('采纳后清单移除且不留重复候选 '+rel,not candidate.exists() and not any(r['file']==rel for r in remaining))
        t.verify('确认采纳不降级其他设置安全属性 '+rel, all(r['security'] for r in remaining if r.get('kind') == 'settings-candidate'))



def main():
    folder=ROOT/'.tmp-test';folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder,prefix='merge-readiness-') as work:
        suite(Path(work))
    print('通过 {} / 失败 {}'.format(t.PASSED,t.FAILED))
    return bool(t.FAILED)

if __name__=='__main__':raise SystemExit(main())
