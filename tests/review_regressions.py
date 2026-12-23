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
    t.verify('新装流程卡不登记升级哈希', 'trade/流程卡.md' not in json.loads(ledger.read_text()))
    before_plain = flow.read_text()
    answers.update(deal_stages='找线索→接需求→核方案→执行→老客')
    t.expect('未手改流程卡显式重配刷新', install('--upgrade', '--reconfigure'))
    t.verify('未手改流程卡含新阶段且无 new', '找线索→接需求→核方案→执行→老客' in flow.read_text() and not list(flow.parent.glob('流程卡.md*.new')))
    original = flow.read_text() + '\n主人补充：蓝牙耳机样品须单独确认（虚构）。\n'
    flow.write_text(original)
    hashes = json.loads(ledger.read_text()); hashes['trade/流程卡.md'] = 'legacy'
    ledger.write_text(json.dumps(hashes))
    answers.update(main_products='蓝牙耳机（虚构）', channels='展会', deal_stages='找线索→接需求→核方案→执行→老客')
    t.expect('旧受管流程卡重配保留', install('--upgrade', '--reconfigure'))
    t.verify('流程卡正文不随重新问答改动', flow.read_text() == original)
    t.verify('流程卡不生成待合并稿', not list(flow.parent.glob('流程卡.md*.new')))
    t.verify('旧流程卡迁出受管账本', 'trade/流程卡.md' not in json.loads(ledger.read_text()))
    t.expect('重跑继续保留人工卡', install('--upgrade'))
    t.verify('重跑不生成待合并稿', flow.read_text() == original and not list(flow.parent.glob('流程卡.md*.new')))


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
            if stage == 'final':
                listing = t.run(instance, 'inbox', 'list')
                t.verify('已有回执不再列为待处理', listing.returncode == 0 and folder.name not in listing.stdout)
            else:
                t.expect('无回执处理中可在待处理清单找到 ' + stage, t.run(instance, 'inbox', 'list'), includes=(folder.name,))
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
