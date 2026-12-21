#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。虚构双业务部的业务工具隔离与单部兼容回归。"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import contextlib
import csv
import importlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


class UnitBusinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory(prefix='trade-unit-business-')
        cls.base = Path(cls.work.name).resolve()
        cls.instance = cls.base / 'instance'
        answers = json.loads((ROOT / 'examples/trade-answers.example.json').read_text())
        answers.update(owner='虚构耳机商', main_products='蓝牙耳机（虚构）', industry='消费电子（虚构）',
                       schedules='否', engines='codex')
        path = cls.base / 'answers.json'; path.write_text(json.dumps(answers, ensure_ascii=False))
        result = subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'), '--target',
                                 str(cls.instance), '--answers', str(path)], capture_output=True, text=True)
        if result.returncode: raise RuntimeError(result.stdout + result.stderr)
        cls.was_single_unit = not (cls.instance / 'os/config/units.json').exists()
        cls.single_personal = {p: p.read_bytes() for p in (cls.instance / 'trade/流程卡.md', cls.instance / 'trade/我的系统配置.md')}
        result = cls.cli('unit', 'add', 'watches', '--name', '虚构手表部', '--products', '智能手表')
        if result.returncode: raise RuntimeError(result.stdout + result.stderr)
        sys.path.insert(0, str(cls.instance / 'os/bin'))
        cls.crm = importlib.import_module('crm_store')
        cls.customer = importlib.import_module('customer')
        cls.adapt = importlib.import_module('adapt_config')
        cls.adapter = importlib.import_module('crm_adapter')
        cls.registry = importlib.import_module('registry')
        cls.correction = importlib.import_module('correction')
        cls.organize = importlib.import_module('organize')

    @classmethod
    def tearDownClass(cls):
        cls.work.cleanup()

    @classmethod
    def cli(cls, tool, *args):
        return subprocess.run([sys.executable, '-B', str(cls.instance / 'os/bin' / (tool + '.py')), *args],
                              capture_output=True, text=True, cwd=cls.instance)

    def test_single_default_preserves_personal_files(self):
        self.assertTrue(self.was_single_unit)
        self.assertTrue(all(path.read_bytes() == content for path, content in self.single_personal.items()))
        self.assertEqual(self.instance / 'trade/clients/客户总表.csv', self.crm.table_path())
        self.assertEqual(self.instance / 'os/state/crm-sync.json', self.crm.state_path())

    def test_same_customer_fields_and_link_do_not_cross(self):
        a = {'account_name': '虚构同名买家', 'current_stage': 'lead', 'owner': '耳机负责人', 'linked_account_id': 'shared-identity'}
        b = dict(a, owner='手表负责人', notes='只在手表部', **{'附加列': '保留手表原列'})
        self.crm.apply_row(a)
        self.crm.apply_row(b, unit='watches')
        rows_a = {r['account_name']: r for r in self.crm.card_rows()}
        rows_b = {r['account_name']: r for r in self.crm.card_rows(unit='watches')}
        self.assertEqual('耳机负责人', rows_a[a['account_name']]['owner'])
        self.assertNotIn('附加列', rows_a[a['account_name']])
        self.assertEqual('保留手表原列', rows_b[a['account_name']]['附加列'])
        self.assertEqual('shared-identity', rows_b[a['account_name']]['linked_account_id'])

    def test_managed_crm_paths_and_online_targets_do_not_cross(self):
        other = self.instance / 'units/watches/clients/客户总表.csv'
        with self.assertRaises(ValueError): self.crm.read_rows(other)
        with self.assertRaises(ValueError): self.crm.export(other)
        with self.assertRaises(ValueError): self.crm.read_rows(self.base / 'absent.csv', unit='missing')
        import os
        from unittest import mock
        with mock.patch.dict(os.environ, {'FEISHU_APP_ID':'placeholder', 'FEISHU_APP_SECRET':'placeholder', 'FEISHU_TABLE_URL':'https://example.invalid/base/demo?table=demo'}, clear=True):
            self.assertIn('FEISHU_TABLE_URL', self.adapter.credentials('feishu'))
            with self.assertRaises(ValueError): self.adapter.credentials('feishu', unit='watches')

    def test_legacy_relative_external_price_keeps_unit_boundaries(self):
        """旧主部 ../ 价目兼容；解析后仍不能跨部，新部与所有符号链接继续拒绝。"""
        from trade_common import price_paths
        answers = self.instance / 'os/answers.json'; before = answers.read_bytes()
        original = json.loads(before)
        external = self.base / 'private-price.md'; external.write_text('虚构价目，仅供路径回归。')
        link = self.base / 'linked-price.md'; link.symlink_to(external)
        default = 'trade/company-profile/price-tiers.md'
        def set_paths(trade, watches='units/watches/company-profile/price-tiers.md'):
            cfg = dict(original)
            cfg['price_file'] = trade
            cfg['unit_price_files'] = {'trade': default, 'watches': watches}
            answers.write_text(json.dumps(cfg))
        try:
            set_paths('../private-price.md')
            self.assertEqual(external, price_paths(self.instance)['trade'])
            set_paths(str(external))
            self.assertEqual(external, price_paths(self.instance)['trade'])
            for path in ('trade/../units/watches/company-profile/price-tiers.md',
                         '../instance/units/watches/company-profile/price-tiers.md'):
                set_paths(path)
                with self.assertRaises(ValueError): price_paths(self.instance)
            for path in ('units/watches/../../outside-price.md', str(external)):
                set_paths(default, path)
                with self.assertRaises(ValueError): price_paths(self.instance)
            for path in ('../linked-price.md', str(link)):
                set_paths(path)
                with self.assertRaises(ValueError): price_paths(self.instance)
            self.assertEqual('虚构价目，仅供路径回归。', external.read_text())
        finally:
            answers.write_bytes(before)
            link.unlink(); external.unlink()

    def test_promises_and_sync_states_are_separate(self):
        self.customer.append_promise('承诺同名客户', '核实耳机包装', '2020-01-01')
        self.customer.append_promise('承诺同名客户', '核实手表包装', '2020-01-01', unit='watches')
        import datetime as dt
        pa = self.customer.due_promises(dt.date.today(), set())
        pb = self.customer.due_promises(dt.date.today(), set(), unit='watches')
        self.assertTrue(any(x['promise'] == '核实耳机包装' for x in pa))
        self.assertFalse(any(x['promise'] == '核实手表包装' for x in pa))
        self.assertFalse(any(x['promise'] == '核实耳机包装' for x in pb))
        self.crm.save_state({'last_import': '耳机凭证'})
        self.crm.save_state({'last_import': '手表凭证'}, unit='watches')
        self.assertEqual('耳机凭证', self.crm.load_state()['last_import'])
        self.assertEqual('手表凭证', self.crm.load_state(unit='watches')['last_import'])

    def test_custom_mappings_and_adapter_baselines_are_separate(self):
        path = self.instance / 'units/watches/clients/字段映射.csv'
        original = path.read_bytes() if path.exists() else None
        try:
            path.write_text('表头,英文键\n手表负责人,owner\n')
            self.assertEqual('owner', self.crm.mapping(unit='watches')['手表负责人'])
            self.assertNotIn('手表负责人', self.crm.mapping())
            self.adapter.set_baseline('csv', [{'account_name': '外部耳机商'}])
            self.adapter.set_baseline('csv', [{'account_name': '外部手表商'}], unit='watches')
            self.assertNotEqual(self.adapter.get_baseline('csv'), self.adapter.get_baseline('csv', unit='watches'))
        finally:
            if original is None: path.unlink()
            else: path.write_bytes(original)

    def test_adaptation_and_flow_are_local(self):
        before = (self.instance / 'trade/我的系统配置.md').read_bytes()
        args = argparse.Namespace(kind='文件别名', alias='手表客商', target='客户总表', quote='这是手表部客户表（虚构）',
                                  source='主人原话（虚构）', time='2026-12-21T10:00:00+08:00')
        self.adapt.propose(args, self.instance, unit='watches')
        self.adapt.confirm(argparse.Namespace(index=[1], quote='确认手表部叫法（虚构）', time='2026-12-21T10:01:00+08:00'), self.instance, unit='watches')
        self.assertEqual('units/watches/clients/客户总表.csv', self.adapt.resolve_data('文件别名', '手表客商', self.instance, unit='watches')['resolved'])
        self.assertEqual('待主人确认', self.adapt.resolve_data('文件别名', '手表客商', self.instance)['status'])
        self.assertEqual(before, (self.instance / 'trade/我的系统配置.md').read_bytes())
        flow = self.instance / 'units/watches/流程卡.md'
        original = flow.read_bytes()
        try:
            body = flow.read_text(); body = __import__('re').sub(r'^- 成交阶段[：:].*$', '- 成交阶段：watch-review→watch-delivery', body, flags=__import__('re').M)
            flow.write_text(body)
            self.assertIn('watch-review', self.customer.stages('watches'))
            self.assertNotIn('watch-review', self.customer.stages())
        finally: flow.write_bytes(original)

    def test_concurrent_contexts_and_cli_position(self):
        def action(unit):
            for index in range(4):
                self.crm.apply_row({'account_name': '并行业务' + str(index), 'owner': unit}, unit=unit)
            return [r['owner'] for r in self.crm.card_rows(unit=unit) if r['account_name'].startswith('并行业务')]
        with ThreadPoolExecutor(max_workers=2) as pool:
            a, b = list(pool.map(action, ['trade', 'watches']))
        self.assertEqual(['trade'] * 4, a)
        self.assertEqual(['watches'] * 4, b)
        for args in [('--unit', 'watches', 'list'), ('list', '--unit', 'watches')]:
            result = self.cli('customer', *args)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        result = self.cli('customer', 'list', '--unit', 'missing')
        self.assertNotEqual(0, result.returncode)

    def test_corrections_filter_scope_and_old_default(self):
        folder = self.instance / 'os/memory/feedback';folder.mkdir(parents=True, exist_ok=True)
        for name, body in [('old-global.md', '# 旧卡\n'), ('unit-a.md', '---\nscope: unit:trade\n---\n'), ('unit-b.md', '---\nscope: unit:watches\n---\n'), ('personal.md', '---\nscope: personal\n---\n')]:
            (folder / name).write_text(body)
        a = {p.name for p in self.correction._cards()}
        b = {p.name for p in self.correction._cards(unit='watches')}
        self.assertTrue({'old-global.md', 'personal.md', 'unit-a.md'} <= a)
        self.assertNotIn('unit-b.md', a)
        self.assertTrue({'old-global.md', 'personal.md', 'unit-b.md'} <= b)
        self.assertNotIn('unit-a.md', b)

    def test_inbox_cross_unit_rejected_before_writing(self):
        result = self.cli('inbox', 'add', '--source', '虚构手表资料', '--text', '虚构手表包装待核', '--unit', 'watches')
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        ident = result.stdout.strip().split('：')[-1]
        other = self.cli('inbox', 'accept', ident, '--to', 'trade/outputs/不可写.md', '--unit', 'watches')
        self.assertNotEqual(0, other.returncode)
        wrong = self.cli('inbox', 'accept', ident, '--to', 'trade/outputs/不可写.md')
        self.assertNotEqual(0, wrong.returncode)
        self.assertFalse((self.instance / 'trade/outputs/不可写.md').exists())
        okay = self.cli('inbox', 'accept', ident, '--to', 'units/watches/outputs/可写.md', '--unit', 'watches')
        self.assertEqual(0, okay.returncode, okay.stdout + okay.stderr)

    def test_exam_and_registry_use_only_current_unit(self):
        folder = self.instance / 'os/memory/feedback';folder.mkdir(parents=True, exist_ok=True)
        (folder / 'exam-watch.md').write_text('---\nscope: unit:watches\n---\n# 手表核对题\n场景：核实表带材质\n')
        self.assertNotEqual(0, self.cli('exam', 'run', 'exam-watch').returncode)
        self.assertEqual(0, self.cli('exam', 'run', 'exam-watch', '--unit', 'watches').returncode)
        result = self.cli('exam', 'report', 'exam-watch', '--answer', '先核资料', '--result', 'pass', '--reviewer', '独立检查者', '--unit', 'watches')
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        health = importlib.import_module('health')
        self.assertFalse(any(r.get('card') == 'exam-watch.md' for r in health.exam_records()))
        self.assertTrue(any(r.get('card') == 'exam-watch.md' for r in health.exam_records(unit='watches')))
        self.crm.apply_row({'account_name': '虚构勿扰商', 'do_not_contact': 'yes'})
        row = dict(account_name='虚构勿扰商', website='buyer.example', company_size='中型', channel_type='经销',
                   contact_name='虚构采购', decision_evidence='虚构采购职务记录', email='buyer@buyer.example',
                   email_status='已核', decision_verified='是', contact_role='采购', status='待背调')
        self.assertIn('客户卡已标勿扰', self.registry.gates(row)[1])
        self.assertEqual('通过', self.registry.gates(row, unit='watches')[1])

    def test_inbox_state_is_guarded_and_legacy_targets_remain_usable(self):
        """17b回归：多部拒绝运行状态；其他共享目标保留旧收编范围。"""
        def add(body):
            result = self.cli('inbox', 'add', '--source', '独立审查虚构材料', '--text', body, '--unit', 'watches')
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            return result.stdout.strip().split('：')[-1]
        ident = add('手表部虚构内部备注')
        for target in ('os/state/审查备注.md', 'os/state/units/watches/审查备注.md',
                       'os/state/units/other/审查备注.md'):
            before = (self.instance / target).read_bytes() if (self.instance / target).exists() else None
            result = self.cli('inbox', 'accept', ident, '--to', target, '--unit', 'watches')
            self.assertNotEqual(0, result.returncode, result.stdout)
            self.assertEqual(before, (self.instance / target).read_bytes() if (self.instance / target).exists() else None)
        self.assertFalse((self.instance / 'os/inbox/receipts' / (ident + '.json')).exists())
        for index, scope in enumerate(('', 'scope: global\n', 'scope: unit:trade\n')):
            pending = add('---\n' + scope + 'tag: 手表限定\n---\n# 虚构手表部纠正\n只核本部资料。\n')
            target = 'os/memory/feedback/review-legacy-' + str(index) + '.md'
            result = self.cli('inbox', 'accept', pending, '--to', target, '--unit', 'watches')
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertTrue((self.instance / target).exists())
        pending = add('---\nscope: unit:watches\ntag: 手表限定\n---\n# 虚构本部纠正\n只核本部资料。\n')
        okay = self.cli('inbox', 'accept', pending, '--to', 'os/memory/feedback/review-scoped.md', '--unit', 'watches')
        self.assertEqual(0, okay.returncode, okay.stdout + okay.stderr)
        self.assertIn('review-scoped.md', {p.name for p in self.correction._cards('watches')})
        self.assertNotIn('review-scoped.md', {p.name for p in self.correction._cards('trade')})
        # 恢复中的记录也不能把已核过的本部目标换到其他目录。
        pending = add('虚构恢复测试')
        meta_path = self.instance / 'os/inbox/pending' / pending / 'meta.json'
        meta = json.loads(meta_path.read_text())
        meta.update(status='processing', requested_target='units/watches/outputs/retry.md',
                    target='trade/outputs/retry.md', processing_time='2026-12-21T10:00:00+00:00')
        meta_path.write_text(json.dumps(meta))
        result = self.cli('inbox', 'accept', pending, '--to', meta['requested_target'], '--unit', 'watches')
        self.assertNotEqual(0, result.returncode)
        self.assertFalse((self.instance / 'trade/outputs/retry.md').exists())

    def test_growth_identical_reports_have_unit_owned_proposals(self):
        """同正文跨部要分开，同部同输入仍须去重。只操作本测试虚构实例。"""
        feedback = self.instance / 'os/memory/feedback'
        preserved = self.base / 'feedback-preserved-for-growth'
        feedback.rename(preserved); feedback.mkdir()
        book = self.instance / 'os/muse/errorbook.json'; old_book = book.read_bytes()
        try:
            book.write_text('{"entries": []}')
            results = []
            for unit in ('trade', 'watches', 'watches'):
                result = self.cli('grow', 'weekly', '--unit', unit)
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)
                results.append(json.loads(result.stdout))
            self.assertEqual((self.instance / results[0]['report']).read_bytes(), (self.instance / results[1]['report']).read_bytes())
            self.assertNotEqual(results[0]['proposal'], results[1]['proposal'])
            self.assertEqual(results[1]['proposal'], results[2]['proposal'])
            for unit, result in zip(('trade', 'watches'), results):
                meta = json.loads((self.instance / 'os/inbox/pending' / result['proposal'] / 'meta.json').read_text())
                self.assertEqual(unit, meta['unit'])
                self.assertIn(result['proposal'], self.cli('inbox', 'list', '--unit', unit).stdout)
        finally:
            book.write_bytes(old_book)
            feedback.rmdir(); preserved.rename(feedback)

    def test_dashboard_and_growth_read_real_scoped_heartbeat(self):
        """通过真正的桥接收件写心跳，避免测试与错误路径自我呼应。"""
        from datetime import datetime, timezone
        main_hb = self.instance / 'os/state/muse-heartbeat.json'
        old = main_hb.read_bytes() if main_hb.exists() else None
        main_hb.write_text(json.dumps({'time': '2099-01-01T01:01:01+00:00'}))
        remote = self.base / 'heartbeat-channel'; (remote / 'outbox').mkdir(parents=True)
        (remote / 'outbox/heartbeat.md').write_text('---\ncategory: 心跳\nsource: muse\ncreated_at: ' + datetime.now(timezone.utc).isoformat() +
            '\nunit: watches\npurpose: inquiry\nrecipient: muse\n---\n```json\n{"status": "虚构测试回报"}\n```\n')
        scoped = self.instance / 'os/state/units/watches/exports/muse/inquiry/muse-heartbeat-received.json'
        try:
            result = self.cli('muse_bridge', 'pull', '--channel', 'folder', '--remote', str(remote), '--unit', 'watches')
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            received = json.loads(scoped.read_text())['received_at']
            result = self.cli('dashboard', '--unit', 'watches')
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            body = (self.instance / 'units/watches/outputs/看板.html').read_text()
            self.assertIn('心跳：' + received, body)
            self.assertNotIn('心跳：2099-01-01T01:01:01', body)
            result = self.cli('grow', 'weekly', '--unit', 'watches')
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn('Muse 心跳：已收到', (self.instance / json.loads(result.stdout)['report']).read_text())
            scoped.unlink()
            result = self.cli('dashboard', '--unit', 'watches')
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn('心跳：未收到', (self.instance / 'units/watches/outputs/看板.html').read_text())
        finally:
            if scoped.exists(): scoped.unlink()
            if old is None: main_hb.unlink()
            else: main_hb.write_bytes(old)

    def test_organize_rejects_other_unit_destination(self):
        raw = self.base / '待归类'; raw.mkdir(exist_ok=True)
        source = raw / '手表产品资料.md'; source.write_text('型号：WATCH-DEMO\n')
        with contextlib.redirect_stdout(io.StringIO()):
            suggestion = self.organize.scan(raw, unit='watches')
        with suggestion.open(encoding='utf-8-sig') as stream:
            rows = list(csv.DictReader(stream))
        row = next(row for row in rows if row['source'] == str(source))
        self.assertTrue(row['destination'].startswith('units/watches/'))
        row.update(confirmed='yes', destination='trade/company-profile/不应归位.md')
        with suggestion.open('w', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=self.organize.FIELDS); writer.writeheader(); writer.writerow(row)
        with self.assertRaises(ValueError): self.organize.apply(suggestion, unit='watches')
        self.assertTrue(source.exists())


if __name__ == '__main__':
    unittest.main(verbosity=2)
