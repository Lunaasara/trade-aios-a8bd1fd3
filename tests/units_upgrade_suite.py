#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。真实 0.3.2→0.4.0 升级、个人文件保全与融合接入阻塞回归；均虚构资料。"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
BASELINE_REF = 'a2ad016'


def run_install(source, instance, answers, upgrade=False):
    command = [sys.executable, '-B', str(source / 'install/setup.py'), '--target', str(instance), '--answers', str(answers)]
    if upgrade:
        command.append('--upgrade')
    return subprocess.run(command, capture_output=True, text=True, timeout=240,
                          env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))


def get_baseline(work, baseline):
    if baseline is not None:
        path = Path(baseline)
    elif Path('/tmp/trade-032-baseline/VERSION').is_file():
        path = Path('/tmp/trade-032-baseline')
    else:
        # 只读取固定旧提交，不修改当前工作树或 Git 状态。
        path = work / 'baseline-032'
        path.mkdir()
        archive = subprocess.run(['git', 'archive', BASELINE_REF], cwd=ROOT, capture_output=True, check=True)
        subprocess.run(['tar', '-xf', '-', '-C', str(path)], input=archive.stdout, check=True)
    if (path / 'VERSION').read_text().strip() != '0.3.2-trade':
        raise ValueError('升级基线必须是真实 0.3.2-trade 发布源码')
    return path


def fingerprint(path):
    data = path.read_bytes()
    return data, hashlib.sha256(data).hexdigest(), path.stat().st_mtime_ns


def suite(t, work, baseline=None):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    baseline = get_baseline(work, baseline)
    answers = json.loads((baseline / 'examples/trade-answers.example.json').read_text())
    answers.update(owner='虚构业务负责人', company='Example Audio（虚构）', industry='蓝牙耳机出口（虚构）',
                   main_products='蓝牙耳机（虚构）', engines='codex,muse', tasks='', schedules='否', muse_role='local')
    answers_path = work / 'answers.json'
    answers_path.write_text(json.dumps(answers, ensure_ascii=False))
    instance = work / 'upgrade-instance'
    result = run_install(baseline, instance, answers_path)
    t.expect('真实 0.3.2 基线安装', result)
    if result.returncode:
        return instance
    t.verify('基线版本为 0.3.2', (instance / 'VERSION').read_text().strip() == '0.3.2-trade')
    config = instance / 'trade/我的系统配置.md'
    config.write_text(config.read_text() + '\n个人补充：说明先短后长（虚构）。\n')
    flow = instance / 'trade/流程卡.md'
    flow.write_text(flow.read_text() + '\n主人补充：耳机参数未核前不承诺（虚构）。\n')
    profile = instance / 'trade/company-profile/product-master.md'
    profile.write_text(profile.read_text() + '\n自有产品：蓝牙耳机 A，规格待确认（虚构）。\n')
    feedback = instance / 'os/memory/feedback/owner-only.md'
    feedback.write_text('---\ntag: 客户沟通\nstatus: confirmed\n---\n# 纠正（虚构）\n先回答客户当前问题。\n')
    custom = instance / 'os/skills/owner-custom/SKILL.md'
    custom.parent.mkdir()
    custom.write_text('---\nname: owner-custom\ndescription: "主人自己的流程（虚构）"\n---\n先核现况。\n')
    settings = instance / 'AGENTS.md'
    settings.write_text(settings.read_text() + '\n主人原有设置：保留这段文字（虚构）。\n')
    managed = t.run(instance, 'managed_settings', 'update', 'AGENTS.md', '--authorize')
    t.expect('旧版托管块实装', managed)
    protected = {'个人配置': config, '流程卡': flow, '公司档案': profile,
                 '纠正卡': feedback, '自建技能': custom, '已有设置及托管块': settings}
    before = {name: fingerprint(path) for name, path in protected.items()}
    old_answers = json.loads((instance / 'os/answers.json').read_text())
    managed_state = instance / 'os/state/managed-settings'
    managed_before = {str(p.relative_to(instance)): p.read_bytes() for p in managed_state.rglob('*') if p.is_file()}
    result = run_install(ROOT, instance, answers_path, True)
    t.expect('真实 0.3.2 升级当前版本', result)
    t.verify('升级版本为当前精确版本', (instance / 'VERSION').read_text().strip() == (ROOT / 'VERSION').read_text().strip())
    for name, path in protected.items():
        actual = fingerprint(path)
        t.verify('升级个人资料逐字节及 SHA-256 不变：' + name, actual[:2] == before[name][:2])
        t.verify('升级个人资料时间不变：' + name, actual[2] == before[name][2])
    t.verify('升级托管登记与备份不变', all((instance / rel).read_bytes() == data for rel, data in managed_before.items()))
    new_answers = json.loads((instance / 'os/answers.json').read_text())
    t.verify('升级保留原回答全部字段值', all(new_answers.get(key) == value for key, value in old_answers.items()))
    t.verify('升级个人流程和配置不产生待合并稿', not list((instance / 'trade').glob('流程卡.md*.new')) and not list((instance / 'trade').glob('我的系统配置.md*.new')))
    t.verify('单部升级仍无登记表', not (instance / 'os/config/units.json').exists())
    t.verify('成功升级移除本次升级标记', not (instance / 'os/state/upgrade-in-progress.json').exists())
    t.verify('新增部模板来自发布空白资料', (instance / 'os/templates/unit/company-profile/product-master.md').read_bytes() == (ROOT / 'trade/company-profile/product-master.md').read_bytes() and b'owner-custom' not in (instance / 'os/templates/unit/流程卡.md').read_bytes())

    # 在独立干净实例测阻塞条件，避免个人技能和手改种子的冲突混淆断言。
    clean = work / 'clean-instance'
    result = run_install(ROOT, clean, answers_path)
    t.expect('融合条件干净实例安装', result)
    if result.returncode:
        return instance
    clean_settings = clean / 'AGENTS.md'
    clean_settings.write_text(clean_settings.read_text() + '\n主人原有设置：保持原样（虚构）。\n')
    spec = importlib.util.spec_from_file_location('task17_setup_under_test', ROOT / 'install/setup.py')
    installer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(installer)
    data = installer.ask(raw_answers=answers)
    with mock.patch.object(installer, '_install', side_effect=RuntimeError('测试注入：升级中断')):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                installer.install(data, clean)
        except RuntimeError:
            pass
    marker = clean / 'os/state/upgrade-in-progress.json'
    t.verify('升级中断保留标记', marker.is_file())
    denied = t.run(clean, 'unit', 'add', 'b', '--name', 'B 部')
    t.verify('升级中断拒绝新增且不落新部', denied.returncode != 0 and not (clean / 'units/b').exists())
    t.expect('中断后重跑升级恢复', run_install(ROOT, clean, answers_path, True))
    t.verify('恢复成功移除升级标记', not marker.exists())
    pending = clean / 'os/pending-merges.json'
    items = json.loads(pending.read_text())
    t.verify('设置零写入候选保留', bool(items) and all(item.get('kind') == 'settings-candidate' for item in items))
    t.expect('单部改名成功', t.run(clean, 'unit', 'rename', 'trade', '--name', '蓝牙耳机业务部'))
    t.verify('单部改名不建登记表且地图有新名', not (clean / 'os/config/units.json').exists() and '蓝牙耳机业务部' in (clean / '系统地图.md').read_text())
    map_path = clean / '系统地图.md'
    map_path.write_text('主人地图备注：保留这段（虚构）。\n' + map_path.read_text())
    t.expect('仅 settings-candidate 不阻止新增部', t.run(clean, 'unit', 'add', 'b', '--name', '智能手表业务部', '--products', '智能手表'))
    t.verify('新增部地图列出两部且保留主人块外备注', '智能手表业务部' in map_path.read_text() and '蓝牙耳机业务部' in map_path.read_text() and map_path.read_text().startswith('主人地图备注：保留这段（虚构）。\n'))
    conflict = clean / 'os/kernel/routing.md.new'
    conflict.write_text('# 测试注入：尚未合并升级\n')
    with contextlib.redirect_stdout(io.StringIO()):
        installer.Writer(clean).close()
    denied = t.run(clean, 'unit', 'add', 'c', '--name', 'C 部')
    t.verify('file-merge 阻止新增且不覆盖', denied.returncode != 0 and '未合并' in denied.stdout + denied.stderr and not (clean / 'units/c').exists())
    t.verify('被阻止时待合并稿未删除', conflict.read_text() == '# 测试注入：尚未合并升级\n')
    return instance


def main():
    import selftest as t
    with tempfile.TemporaryDirectory(prefix='trade-units-upgrade-') as folder:
        suite(t, Path(folder))
    print(f'多业务部升级回归：{t.PASSED} 通过，{t.FAILED} 失败')
    return bool(t.FAILED)


if __name__ == '__main__':
    raise SystemExit(main())
