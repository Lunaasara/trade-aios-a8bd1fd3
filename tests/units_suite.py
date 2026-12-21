#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。可选多业务部验收：真实入口、并行任务、失败封闭与单部保护。"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


def suite(t, work):
    work = Path(work)
    instance = work / 'instance'
    answers = json.loads((ROOT / 'examples/trade-answers.example.json').read_text())
    answers.update(owner='小陈（虚构）', industry='消费电子（虚构）', company='虚构电子公司',
                   main_products='蓝牙耳机', engines='codex', muse_role='local')
    ap = work / 'answers.json'; ap.write_text(json.dumps(answers, ensure_ascii=False))
    result = subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'),
                             '--target', str(instance), '--answers', str(ap)], capture_output=True, text=True)
    t.expect('多部用例真实安装', result)
    if result.returncode: return
    run = lambda script, *args: t.run(instance, script, *args)
    personal = ['trade/我的系统配置.md', 'trade/流程卡.md', 'os/memory/profile.md']
    hashes = {p: hashlib.sha256((instance / p).read_bytes()).hexdigest() for p in personal}
    t.verify('单部未创建登记表', not (instance / 'os/config/units.json').exists())
    t.expect('单部缺省定位', run('unit', 'path', 'trade'), includes=(str(instance / 'trade'),))
    t.expect('单部无登记表推断照旧', run('unit', 'which', '尚未归类的一项任务'), includes=('trade',))
    t.expect('单部改名', run('unit', 'rename', 'trade', '--name', '虚构耳机部'))
    t.verify('单部改名仍懒生成', not (instance / 'os/config/units.json').exists())
    t.expect('新建手表部', run('unit', 'add', 'watches', '--name', '虚构手表部', '--products', '智能手表', '--markets', '欧洲'))
    reg = json.loads((instance / 'os/config/units.json').read_text())
    t.verify('登记表版本与缺省部', reg['version'] == 1 and reg['default'] == 'trade')
    t.verify('首次add保留已改主部名称', reg['units'][0]['name'] == '虚构耳机部')
    required = ['clients', 'company-profile', 'campaigns', 'outputs', '原始资料', 'knowledge', '我的系统配置.md', '流程卡.md']
    t.verify('新部所有柜子齐全', all((instance / 'units/watches' / p).exists() for p in required))
    t.verify('个人资料另项验收未变', hashes == {p: hashlib.sha256((instance / p).read_bytes()).hexdigest() for p in personal})
    t.expect('重复代号拒绝', run('unit', 'add', 'watches', '--name', '重复'), 1, ('已登记',))
    for ident in ('../escape', 'A', 'with space', '-bad', 'bad-', 'trade'):
        t.expect('非法代号拒绝 '+ident, run('unit', 'add', ident, '--name', '非法'), 2 if ident == '-bad' else 1)
    occupied = instance / 'units/occupied'; occupied.mkdir(); (occupied / '原件.md').write_text('不可覆盖')
    t.expect('已有目录拒绝', run('unit', 'add', 'occupied', '--name', '已有'), 1, ('已经存在',))
    t.verify('已有原件保持', (occupied / '原件.md').read_text() == '不可覆盖')
    t.expect('check发现未登记目录', run('unit', 'check'), 1, ('未登记',))
    # 只有测试创建的目录移出实例，不删除模拟原件。
    occupied.rename(work / 'occupied-preserved')
    t.expect('目录登记一致检查', run('unit', 'check'))
    for unit in ('trade', 'watches'):
        t.expect('同名客户各部建卡 '+unit, run('customer', '--unit', unit, 'new', '虚构同名商店', '--domain', 'same.example.test'))
    t.expect('跨部同名须问', run('unit', 'which', '虚构同名商店要回复'), 1, ('需问主人',))
    t.expect('唯一产品线索', run('unit', 'which', '智能手表需要方案'), includes=('watches',))
    t.expect('明确点名覆盖线索冲突', run('unit', 'which', '蓝牙耳机和智能手表', '--unit', 'watches'), includes=('watches',))
    t.expect('两产品冲突需问', run('unit', 'which', '蓝牙耳机客户要智能手表'), 1, ('需问主人',))
    t.expect('不明归属需问', run('unit', 'which', '来处理一下'), 1, ('需问主人',))
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda u: run('customer', 'new', '并行客户-'+u, '--unit', u), ['trade', 'watches']))
    for i, result in enumerate(results): t.expect('两个会话并行写入 '+str(i), result)
    for unit, other in [('trade', 'watches'), ('watches', 'trade')]:
        t.expect('并行客户只见本部 '+unit, run('customer', 'show', '并行客户-'+unit, '--unit', unit))
        t.expect('并行客户不串部 '+unit, run('customer', 'show', '并行客户-'+other, '--unit', unit), 1, ('没有找到',))
    view = run('unit', 'lookup', '虚构同名商店')
    t.expect('跨部最小管理视图', view)
    rows = json.loads(view.stdout)
    t.verify('管理视图只含有无最近接触与部', len(rows) == 2 and all(set(r) == {'unit','exists','last_touch'} and r['exists'] for r in rows))
    for ident in ('missing', '../trade'):
        t.expect('错误业务部不静默回退 '+ident, run('customer', 'today', '--unit', ident), 1, ('业务部',))
    prices = json.loads((instance / 'os/answers.json').read_text())['unit_price_files']
    t.verify('全体价目路径登记', prices['watches'] == 'units/watches/company-profile/price-tiers.md' and 'trade' in prices)
    # 强制损坏登记以验证不回退，不借修改全局变量伪造运行。
    registry_path = instance / 'os/config/units.json'; good = registry_path.read_bytes()
    broken = json.loads(good); broken['units'][1]['dir'] = '../outside'; registry_path.write_text(json.dumps(broken))
    t.expect('越界目录拒绝', run('unit','path','watches'),1)
    registry_path.write_bytes(good)
    broken = json.loads(good); broken['units'].append(dict(broken['units'][1])); registry_path.write_text(json.dumps(broken))
    t.expect('重复登记拒绝', run('unit','check'),1,('重复',))
    registry_path.write_bytes(good)
    answers_path = instance / 'os/answers.json'; good_answers = answers_path.read_bytes()
    cloud = json.loads(good_answers); cloud['muse_role'] = 'cloud-only'; answers_path.write_text(json.dumps(cloud))
    t.expect('纯云端拒绝add', run('unit','add','cloud','--name','云端'),1,('纯云端',))
    answers_path.write_bytes(good_answers)
    marker = instance / 'os/state/upgrade-in-progress.json'; marker.write_text('{}')
    t.expect('升级中断拒绝add', run('unit','add','interrupted','--name','中断'),1,('中断',))
    marker.unlink()
    newfile = instance / 'os/kernel/routing.md.new'; newfile.write_text('待合并')
    t.expect('未合并new拒绝add', run('unit','add','pending','--name','待合并'),1,('.new',))
    newfile.unlink()
    skill = instance / 'os/skills/ft-sales-router/SKILL.md'; old_skill = skill.read_bytes(); skill.write_bytes(old_skill + b'\nCUSTOM\n')
    t.expect('自定义技能冲突拒绝add', run('unit','add','conflict','--name','冲突'),1,('冲突',))
    skill.write_bytes(old_skill)
    t.expect('停用仅改状态', run('unit','archive','watches'))
    t.verify('停用未删除客户资料', any((instance / 'units/watches/clients').glob('*.md')))
    t.expect('停用部拒绝导出', run('kbpack','export','--unit','watches','--to',str(work/'disabled')),2,('停用',))
    t.expect('缺省主部不可停用', run('unit','archive','trade'),1,('缺省',))
    t.expect('停用后登记目录检查通过', run('unit','check'))


def auxiliary(t):
    for script in ('unit_business_suite.py', 'unit_export_suite.py'):
        path = ROOT / 'tests' / script
        if path.exists():
            result = subprocess.run([sys.executable, '-B', str(path)], capture_output=True, text=True, timeout=300)
            t.expect('多部专项 '+script, result)


def main():
    import selftest as t
    with tempfile.TemporaryDirectory(prefix='units-suite-') as temp:
        suite(t, Path(temp))
    auxiliary(t)
    print('通过 {} / 失败 {}'.format(t.PASSED,t.FAILED))
    return int(bool(t.FAILED))


if __name__ == '__main__':
    raise SystemExit(main())
