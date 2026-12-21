#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。业务部、用途、接收方和开工证明的交叉隔离验收。"""
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def suite(t, work):
    inst = Path(work) / 'export-units'
    remote = Path(work) / 'export-channel'
    answers = Path(work) / 'export-answers.json'
    cfg = json.loads((ROOT / 'examples/trade-answers.example.json').read_text())
    cfg.update(engines='codex, muse', tasks='', muse_channel='folder', muse_can_read_prices='是')
    answers.write_text(json.dumps(cfg, ensure_ascii=False))
    t.expect('按部导出安装', subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'), '--answers', str(answers), '--target', str(inst)], capture_output=True, text=True))
    run = lambda tool, *args: t.run(inst, tool, *args)
    t.expect('新增B供交叉验收', run('unit', 'add', 'b', '--name', '手表业务部'))
    prices = '| 型号/配置 | 数量条件 | 币种 | 单价 | 贸易术语及地点 | 批准状态 | 有效期 |\n|---|---|---|---|---|---|---|\n'
    for unit, folder, value in [('trade','trade','111'),('b','units/b','222')]:
        price = inst / folder / 'company-profile' / 'registered-catalog.md'
        price.write_text(prices + f'| AA-10 标准 | 100 件 | USD | {value} | EXW Factory | 已批准 | 2099-12-31 |\n' + '| BB-20 标准 | 100 件 | USD | 999 | EXW Factory | 未批准 | 2099-12-31 |\n')
        (inst / folder / 'company-profile/product-master.md').write_text('本部型号 AA-10。\n')
    cfg = json.loads((inst / 'os/answers.json').read_text())
    cfg['price_file'] = 'trade/company-profile/registered-catalog.md'
    cfg['unit_price_files'] = {'trade':'trade/company-profile/registered-catalog.md', 'b':'units/b/company-profile/registered-catalog.md'}
    (inst / 'os/answers.json').write_text(json.dumps(cfg, ensure_ascii=False))
    for unit in ('trade', 'b'):
        for purpose in ('inquiry','quote'):
            t.expect('知识包 '+unit+'/'+purpose, run('kbpack','--unit',unit,'build','--purpose',purpose))
            t.expect('知识包就绪 '+unit+'/'+purpose, run('kbpack','status','--unit',unit,'--purpose',purpose))
    t.expect('另一接收方包',run('kbpack','build','--unit','b','--recipient','reviewer'))
    paths = ['os/muse/kbpack','os/muse/packs/muse/trade/quote','os/muse/packs/muse/b/inquiry','os/muse/packs/muse/b/quote','os/muse/packs/reviewer/b/inquiry']
    manifests = [json.loads((inst / p / 'manifest.json').read_text()) for p in paths]
    t.verify('同部两用途、异部异接收方指纹均独立',len({m['fingerprint'] for m in manifests})==5)
    t.verify('B询盘包无价目文件', 'approved-prices.md' not in manifests[2]['files'])
    quote=(inst/paths[3]/'approved-prices.md').read_text()
    t.verify('B报价只含本部已批价格','222' in quote and '111' not in quote and '999' not in quote)
    t.expect('B询盘发布兼容旧允许价目开关',run('muse_bridge','--unit','b','publish','--channel','folder','--remote',remote))
    inquiry=json.loads((remote/'mirrors/muse/b/inquiry.json').read_text())
    t.verify('B询盘导出不含任一部非敏感名登记价目',not any(k.endswith('registered-catalog.md') for k in inquiry['files']))
    t.verify('B询盘导出没有A业务档案',not any(k.startswith('trade/company-profile/') for k in inquiry['files']))
    exported_profile=base64.b64decode(inquiry['files']['os/memory/profile.md']).decode()
    t.verify('B派生画像不继承A市场品类且正本不变','主推品类/型号：' not in exported_profile and '负责市场：' not in exported_profile and '主推品类/型号：' in (inst/'os/memory/profile.md').read_text())
    t.verify('B询盘只携带当前包',not any(k.startswith(('os/muse/kbpack/','os/muse/packs/muse/trade/','os/muse/packs/muse/b/quote/','os/muse/packs/reviewer/')) for k in inquiry['files']))
    t.expect('B报价独立发布',run('muse_bridge','publish','--unit','b','--purpose','quote','--include-prices','--channel','folder','--remote',remote))
    quoted=json.loads((remote/'mirrors/muse/b/quote.json').read_text())
    pack_prefix = paths[3] + '/'
    mirrored_manifest = json.loads(base64.b64decode(quoted['files'][pack_prefix + 'manifest.json']))
    mismatches = [name for name, expected in mirrored_manifest['files'].items()
                  if pack_prefix + name not in quoted['files'] or
                  hashlib.sha256(base64.b64decode(quoted['files'][pack_prefix + name])).hexdigest() != expected['sha256']]
    t.verify('报价镜像包含包清单内全部文件且内容哈希一致', not mismatches, ', '.join(mismatches))
    t.verify('报价镜像的批准价格与本部知识包逐字一致',
             base64.b64decode(quoted['files'][pack_prefix + 'approved-prices.md']).decode() == quote)
    payload=base64.b64decode(quoted['files']['units/b/company-profile/registered-catalog.md']).decode()
    t.verify('桥报价也只含本部有效已批行','222' in payload and '111' not in payload and '999' not in payload)
    state_path=inst/'os/state/SYNC-STATUS.json'
    sync=json.loads(state_path.read_text());sync['authority']='cloud-copy';state_path.write_text(json.dumps(sync))
    protected={p:p.read_bytes() for p in (inst/'os/memory/profile.md',inst/'os/muse/errorbook.json',inst/'trade/company-profile/product-master.md',inst/'units/b/company-profile/product-master.md')}
    refreshed=run('muse_bridge','refresh','--unit','b','--channel','folder','--remote',remote,'--confirm-overwrite')
    t.expect('多部refresh只新增隔离资料快照',refreshed,includes=('SNAPSHOT_IMPORTED','"runtime_ready": false'))
    snap=inst/json.loads(refreshed.stdout)['snapshot']
    t.verify('快照逐文件回读且原部与全公司资料不变',all((snap/rel).read_bytes()==base64.b64decode(value) for rel,value in inquiry['files'].items()) and all(p.read_bytes()==body for p,body in protected.items()))
    sync['authority']='local';state_path.write_text(json.dumps(sync))
    t.expect('同部询盘仍拦价格',run('pre_send_check','--unit','b','--text','AA-10 USD 222'),1,('询盘/聊天草稿不应含价格',))
    t.expect('同部报价只核本部',run('pre_send_check','--unit','b','--mode','quote','--text','AA-10 USD 222'),includes=('PASS',))
    t.expect('B报价不能拿A批准价',run('pre_send_check','--unit','b','--mode','quote','--text','AA-10 USD 111'),1,('未找到',))
    code = r'''
import json,sys,concurrent.futures
sys.path.insert(0,'os/bin')
import kbpack,muse_gate,engine_setup,muse_common
from pathlib import Path
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
 rows=list(ex.map(lambda unit:kbpack.build(unit=unit),['trade','b']))
assert rows[0]['fingerprint']!=rows[1]['fingerprint']
kbpack._generate_export_challenges(kbpack.load_manifest(),batch_size=1)
kbpack._generate_export_challenges(kbpack.load_manifest(unit='b'),batch_size=1,unit='b')
challenge=json.loads((muse_common.export_state('b')/'muse-gate/challenges.json').read_text())['challenges'][0]
assert muse_gate._match_noscript_challenge(challenge['code'],kbpack.load_manifest())[0] is None
fp=kbpack.load_manifest(unit='b')['fingerprint'][:12]
try:
 kbpack.sync_used_challenges_ledger('1 | 2026-12-21',unit='b')
 raise AssertionError('缺归属的跨部台账不应被采纳')
except ValueError: pass
kbpack.sync_used_challenges_ledger('1 | 2026-12-21 | '+fp,source=muse_common.challenge_ledger_rel('b'),unit='b')
engine_setup.render()
before={p.name:p.read_bytes() for p in engine_setup.EXPORT.glob('*.md')}
kbpack.build(unit='b',purpose='quote')
assert before=={p.name:p.read_bytes() for p in engine_setup.EXPORT.glob('*.md')}
a=muse_gate.start('customer',unit='trade');b=muse_gate.start('customer',unit='b')
assert muse_gate.valid_run(a['run_id'],'customer',unit='b') is None
assert muse_gate.valid_run(b['run_id'],'customer',unit='b',purpose='quote') is None
assert muse_gate.valid_run(b['run_id'],'customer',unit='b',recipient='reviewer') is None
scope=dict(unit='b',purpose='inquiry',recipient='muse')
manifest=kbpack.load_manifest(**scope);pack=muse_common.pack_path(**scope)
proofs=[]
for item in b['read_proof']:
 blocks=kbpack.extract_anchors(item['file'],(pack/item['file']).read_text())
 quote=kbpack.sample_quote_prefix(blocks[item['anchor']])
 proofs.append(item['anchor']+'="'+quote+'"')
body='---\nlevel: L2\nhuman_review: pending\nunit: b\n---\n'+f'[BOOT|{b["run_id"]}|{b["kbpack_version"]}|{b["kbpack_fingerprint_12"]}|{b["random_code"]}] 读证:'+ ' '.join(proofs)+' ; 技能:无 ; 错题:E01,E02,E10,E20 ; 态:常\n'
run=muse_gate.valid_run(b['run_id'],'customer',**scope);state=muse_gate._load_run_state(b['run_id'],run,**scope)
assert muse_gate.rules_readiness(body,'customer',run,state,**scope)['verified']
assert not muse_gate.rules_readiness(body,'customer',run,state,unit='trade')['verified']
draft=Path('units/b/outputs/proof.md');draft.write_text(body)
assert engine_setup.status(draft=draft,**scope)['setup_path']=='session-rules-check'
assert muse_gate.check('customer',draft,b['run_id'],**scope)['verdict']=='FAIL'
print('PASS：并行包、跨部用途接收方运行拒绝、B规矩读证、其他出门检查保留、托管候选不被B覆盖')
'''
    t.expect('多部与融合开工门交叉验证',subprocess.run([sys.executable,'-B','-c',code],cwd=inst,capture_output=True,text=True),includes=('PASS：',))
    t.expect('停用B',run('unit','archive','b'))
    result=run('muse_bridge','publish','--unit','b','--channel','folder','--remote',remote)
    t.verify('停用部拒绝导出且目录仍在',result.returncode!=0 and (inst/'units/b/company-profile/registered-catalog.md').exists())


if __name__ == '__main__':
    sys.path.insert(0,str(ROOT/'tests'))
    import selftest
    with tempfile.TemporaryDirectory(prefix='unit-export-',dir='/private/tmp') as tmp:
        suite(selftest,Path(tmp))
    print(f'汇总：{selftest.PASSED} 通过，{selftest.FAILED} 失败')
    sys.exit(bool(selftest.FAILED))
