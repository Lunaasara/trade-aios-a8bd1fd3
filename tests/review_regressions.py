#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。流程卡重配与收件中断恢复的离线回归。"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def flow_suite(t, work):
    answers = json.loads((ROOT / 'examples/trade-answers.example.json').read_text())
    ap = work / 'answers.json'
    instance = work / 'instance'

    def install(*args):
        ap.write_text(json.dumps(answers, ensure_ascii=False))
        return subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'),
                               '--target', str(instance), '--answers', str(ap), *args],
                              capture_output=True, text=True, timeout=120)

    t.expect('流程卡回归安装', install())
    flow = instance / 'trade/流程卡.md'
    ledger = instance / 'os/.installed-hashes.json'
    t.verify('新装流程卡登记升级哈希', 'trade/流程卡.md' in json.loads(ledger.read_text()))
    # 复现旧发布版：流程卡存在但不在升级账本中。
    hashes = json.loads(ledger.read_text()); hashes.pop('trade/流程卡.md')
    ledger.write_text(json.dumps(hashes))
    answers.update(main_products='虚构纺织品', channels='展会', deal_stages='询盘→打样→大货')
    t.expect('旧版未改流程卡重配', install('--upgrade', '--reconfigure'))
    t.verify('旧版流程卡同步产品渠道阶段', all(x in flow.read_text() for x in ('虚构纺织品', '展会', '询盘→打样→大货')))
    t.verify('未改卡不生成待合并稿', not flow.with_suffix('.md.new').exists())
    answers.update(main_products='虚构面料', channels='独立站')
    t.expect('受管未改流程卡再次重配', install('--upgrade', '--reconfigure'))
    t.verify('受管卡随配置刷新', '虚构面料' in flow.read_text() and '独立站' in flow.read_text())
    original = flow.read_text() + '\n主人补充：样品须单独确认。\n'
    flow.write_text(original)
    # 同时覆盖旧版人工改稿无哈希的保守分支。
    hashes = json.loads(ledger.read_text()); hashes.pop('trade/流程卡.md')
    ledger.write_text(json.dumps(hashes))
    answers.update(main_products='虚构服装', channels='展会复访', deal_stages='筛选→确认→成交')
    result = install('--upgrade', '--reconfigure')
    t.expect('人工改卡重配报告真实差异', result, includes=('流程卡配置差异', '-- 主营产品：虚构面料', '+- 主营产品：虚构服装', '流程卡.md.new'))
    side = flow.with_suffix('.md.new')
    t.verify('人工正文保留且新版完整', flow.read_text() == original and all(x in side.read_text() for x in ('虚构服装', '展会复访', '筛选→确认→成交')))
    t.expect('未合并重跑仍保留人工卡', install('--upgrade'))
    t.verify('重跑不重复生成相同待合并稿', flow.read_text() == original and len(list(flow.parent.glob('流程卡.md*.new'))) == 1)


def inbox_suite(t, instance):
    def add(label):
        t.expect('故障回归投递 ' + label, t.run(instance, 'inbox', 'add', '--source', '虚构故障测试', '--text', label))
        return sorted((instance / 'os/inbox/pending').iterdir())[-1]

    def inject(folder, target, stage):
        # 在真实实例进程注入持久化失败，后续恢复通过未修改的 CLI 执行。
        code = '''import sys
sys.path.insert(0, 'os/bin')
import inbox
original = inbox.save_json
ident, target = sys.argv[1:3]
sys.argv = ['inbox.py', 'accept', ident, '--to', target]
stage_value = STAGE
def fixed_fail(path, value):
    if ((stage_value == 'receipt' and path.parent.name == 'receipts') or
        (stage_value == 'final' and path.name == 'meta.json' and value.get('status') == 'accepted') or
        (stage_value == 'prepare' and value.get('status') == 'processing')):
        raise OSError('模拟持久化失败')
    original(path, value)
inbox.save_json = fixed_fail
sys.exit(inbox.main_guard(inbox.main))
'''.replace('STAGE', repr(stage))
        return subprocess.run([sys.executable, '-B', '-c', code, folder.name, target, stage],
                              cwd=instance, capture_output=True, text=True, timeout=30)

    for stage in ('prepare', 'receipt', 'final'):
        folder = add('恢复样本-' + stage)
        rel = 'trade/knowledge/retry-' + stage + '.md'
        dest = instance / rel
        t.expect('注入持久化失败 ' + stage, inject(folder, rel, stage), 1, ('模拟持久化失败',))
        meta = json.loads((folder / 'meta.json').read_text())
        t.verify('失败时状态正确 ' + stage, meta['status'] == ('pending' if stage == 'prepare' else 'processing'))
        t.verify('复制前必须先持久化 ' + stage, dest.exists() == (stage != 'prepare'))
        if stage != 'prepare':
            t.verify('恢复目标和哈希已登记 ' + stage, meta['target'] == rel and len(meta['sha256']) == 64)
            t.expect('处理中可在待处理清单找到 ' + stage, t.run(instance, 'inbox', 'list'), includes=(folder.name,))
            t.expect('处理中不允许更换目标 ' + stage, t.run(instance, 'inbox', 'accept', folder.name, '--to', rel + '.other'), 1, ('目标不得改变',))
        t.expect('中断后 CLI 恢复 ' + stage, t.run(instance, 'inbox', 'accept', folder.name, '--to', rel))
        receipt = json.loads((instance / 'os/inbox/receipts' / (folder.name + '.json')).read_text())
        t.verify('重试只有一份正本且回执对应 ' + stage,
                 len(list(dest.parent.glob(dest.stem + '*.md'))) == 1 and receipt['target'] == rel
                 and json.loads((folder / 'meta.json').read_text())['status'] == 'accepted')
        before = dest.stat().st_mtime_ns
        t.expect('同目标重复完成仍幂等 ' + stage, t.run(instance, 'inbox', 'accept', folder.name, '--to', rel))
        t.verify('幂等重试没有再次复制 ' + stage, dest.stat().st_mtime_ns == before)
    folder = add('哈希冲突样本'); rel = 'trade/knowledge/conflict.md'; dest = instance / rel
    dest.write_text('已有他人正本')
    t.expect('冲突目标首次选择新路径后中断', inject(folder, rel, 'receipt'), 1)
    meta = json.loads((folder / 'meta.json').read_text()); actual = instance / meta['target']
    t.verify('首次冲突保留他人文件并记录实际路径', dest.read_text() == '已有他人正本' and actual.name == 'conflict-1.md')
    actual.write_text('人为改变目标')
    t.expect('恢复哈希不符拒绝另建或覆盖', t.run(instance, 'inbox', 'accept', folder.name, '--to', rel), 1, ('目标内容不一致',))
    t.verify('哈希冲突保持两份现场', len(list(dest.parent.glob('conflict*.md'))) == 2 and actual.read_text() == '人为改变目标')
