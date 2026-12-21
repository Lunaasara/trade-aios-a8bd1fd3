#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。融合资料往返与询盘价目边界；全部资料均为虚构蓝牙耳机样本。"""
import argparse
import csv
import datetime as dt
import contextlib
import io
from unittest import mock
import importlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


class MergeDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory(prefix='trade-merge-data-')
        cls.base = Path(cls.work.name).resolve()
        cls.instance = cls.base / 'instance'
        answers = json.loads((ROOT / 'examples/trade-answers.example.json').read_text())
        answers.update(owner='虚构耳机商', main_products='蓝牙耳机（虚构）', industry='蓝牙耳机（虚构）',
                       schedules='否', engines='codex,muse', muse_can_read_prices='是')
        path = cls.base / 'answers.json'; path.write_text(json.dumps(answers, ensure_ascii=False))
        result = subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'), '--target',
                                 str(cls.instance), '--answers', str(path)], capture_output=True, text=True)
        if result.returncode: raise RuntimeError(result.stdout + result.stderr)
        sys.path.insert(0, str(cls.instance / 'os/bin'))
        cls.adapt = importlib.import_module('adapt_config')
        cls.crm = importlib.import_module('crm_store')
        cls.organize = importlib.import_module('organize')
        cls.bridge = importlib.import_module('muse_bridge')
        cls.config = cls.instance / cls.adapt.CONFIG
        cls.original_config = cls.config.read_text()

    @classmethod
    def tearDownClass(cls):
        cls.work.cleanup()

    def setUp(self):
        self.config.write_text(self.original_config)

    def proposal(self, kind, alias, **kwargs):
        args = argparse.Namespace(kind=kind, alias=alias, quote='沿用我的资料叫法（虚构）',
                                  source='主人原话（虚构）', time='2026-12-21T09:00:00+08:00', **kwargs)
        self.adapt.propose(args, self.instance)

    def confirm(self):
        self.adapt.confirm(argparse.Namespace(index=[1], quote='确认这条对应关系（虚构）',
                                             time='2026-12-21T09:01:00+08:00'), self.instance)

    def test_alias_requires_confirmation_and_keeps_standard_path(self):
        self.proposal('文件别名', '买家名单', target='客户总表')
        self.assertEqual('待主人确认', self.adapt.resolve_data('文件别名', '买家名单', self.instance)['status'])
        self.confirm()
        result = self.adapt.resolve_data('文件别名', '买家名单', self.instance)
        self.assertEqual('trade/clients/客户总表.csv', result['resolved'])
        self.assertEqual('待主人确认', self.adapt.resolve_data('筛选条件', '老客户', self.instance)['status'])

    def test_field_mapping_and_filter_are_separate(self):
        self.proposal('表格字段对应', '意向等级', field='temperature')
        self.assertNotIn('意向等级', self.crm.mapping())
        self.confirm()
        self.assertEqual('temperature', self.crm.mapping()['意向等级'])
        self.proposal('筛选条件', '老客户', field='current_stage', equals='won')
        self.assertEqual('待主人确认', self.adapt.resolve_data('筛选条件', '老客户', self.instance)['status'])
        self.confirm()
        self.assertEqual({'field': 'current_stage', 'operator': 'equals', 'value': 'won'},
                         self.adapt.resolve_data('筛选条件', '老客户', self.instance)['resolved'])
        self.assertNotIn('老客户', self.crm.mapping())

    def test_mapping_collision_does_not_overwrite(self):
        with self.assertRaises(ValueError):
            self.proposal('表格字段对应', '公司', field='temperature')
        duplicate = self.base / 'duplicate.csv'
        duplicate.write_text('公司,account_name\n虚构耳机商,另一家公司\n')
        with self.assertRaises(ValueError): self.crm.read_rows(duplicate)

    def test_unknown_columns_csv_card_xlsx_roundtrip(self):
        source = self.base / 'original.csv'
        row = {'公司': '蓝牙耳机样本企业（虚构）', '官网': 'example.invalid',
               '意向等级': '自定义甲级', '主人特有字段': '保留逗号,与“引号”', '多行备注': '第一行\n第二行',
               '原始公式文字': '=虚构公式', '空列': '', '带单引号': "'=原文字", '原始分段': '甲\u2028乙'}
        with source.open('w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(row)); writer.writeheader(); writer.writerow(row)
        before = (source.read_bytes(), source.stat().st_mtime_ns)
        rows = self.crm.read_rows(source)
        self.assertEqual(1, self.crm.import_rows(rows)['imported'])
        stored = next(r for r in self.crm.card_rows() if r['account_name'] == row['公司'])
        extra = {k: v for k, v in row.items() if k not in ('公司', '官网')}
        for key, value in extra.items(): self.assertEqual(value, stored[key])
        output = self.base / 'roundtrip.csv'; self.crm.export(output)
        result = next(r for r in self.crm.read_rows(output) if r['account_name'] == row['公司'])
        for key, value in extra.items(): self.assertEqual(value, result[key])
        self.assertIn("'=虚构公式", output.read_text())
        self.assertTrue(self.crm.xlsx_available(), '验收要求 openpyxl，不能跳过 XLSX')
        xlsx = self.base / 'roundtrip.xlsx'; self.crm.export(xlsx)
        result = next(r for r in self.crm.read_rows(xlsx) if r['account_name'] == row['公司'])
        for key, value in extra.items(): self.assertEqual(value, result[key])
        self.assertEqual(before, (source.read_bytes(), source.stat().st_mtime_ns))

    def test_organize_copy_records_provenance_and_keeps_original(self):
        source = self.base / '产品说明（虚构）.md'; source.write_text('蓝牙耳机产品说明（虚构）\n')
        before = (source.read_bytes(), source.stat().st_mtime_ns)
        plan = self.base / 'plan.csv'
        with plan.open('w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=self.organize.FIELDS); writer.writeheader()
            writer.writerow({'source': str(source), 'category': '产品',
                             'destination': 'trade/company-profile/产品资料/耳机.md', 'reason': '主人确认',
                             'sha256': self.organize.digest(source), 'confirmed': 'yes'})
        log = self.organize.apply(plan)
        entry = json.loads(log.read_text())['entries'][0]
        self.assertEqual(str(source), entry['source'])
        self.assertEqual('主人原件正本', entry['source_authority'])
        self.adapt.timestamp(entry['read_at'])
        self.assertEqual(entry['sha256'], self.organize.digest(Path(entry['destination'])))
        self.assertEqual(before, (source.read_bytes(), source.stat().st_mtime_ns))
        first = Path(entry['destination']); first.write_text('副本由主人补充，保留\n')
        second_log = self.organize.apply(plan)
        second = json.loads(second_log.read_text())['entries'][0]
        self.assertNotEqual(str(first), second['destination'])
        self.assertEqual('副本由主人补充，保留\n', first.read_text())

    def test_corrupt_mapping_falls_back_without_blocking_import(self):
        self.config.write_text('损坏配置，不是有效映射（虚构）')
        source = self.base / 'fallback.csv'
        source.write_text('公司,官网,主人未知列\n备用耳机样本（虚构）,fallback.example.invalid,保留\n')
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            rows = self.crm.read_rows(source)
            result = self.crm.import_rows(rows)
        self.assertEqual(result['imported'], 1)
        self.assertEqual(rows[0]['account_name'], '备用耳机样本（虚构）')
        self.assertEqual(rows[0]['主人未知列'], '保留')
        self.assertIn('黄色提示', errors.getvalue())
        self.assertIn('回退', errors.getvalue())

    def test_bad_extra_fields_skip_only_that_card(self):
        cards = [(Path('bad.md'), {'name': '坏卡（虚构）', 'crm_extra_fields_json': '{"account_name":"冲突"}'}, ''),
                 (Path('invalid.md'), {'name': '坏格式（虚构）', 'crm_extra_fields_json': '{'}, ''),
                 (Path('ok.md'), {'name': '好卡（虚构）', 'crm_extra_fields_json': '{"自有字段":"保留"}'}, '')]
        errors = io.StringIO()
        with mock.patch.object(self.crm.c, 'cards', return_value=cards), contextlib.redirect_stderr(errors):
            rows = self.crm.card_rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['自有字段'], '保留')
        self.assertIn('bad.md', errors.getvalue())
        self.assertIn('invalid.md', errors.getvalue())

    def test_skipped_card_keeps_table_row_and_never_imports_over_bad_card(self):
        # 独立沙盒中的真实客户卡/CSV/XLSX，包含无共同基线和表格新增内容。
        with tempfile.TemporaryDirectory(prefix='crm-skipped-', dir=self.base) as folder:
            root=Path(folder); table=root/'trade/clients/客户总表.csv'; table.parent.mkdir(parents=True)
            with contextlib.ExitStack() as stack:
                for obj, name, value in ((self.crm,'ROOT',root),(self.crm.c,'ROOT',root),
                        (self.crm.c,'CLIENTS',table.parent),(self.crm,'TABLE',table),
                        (self.crm,'REGFILE',table.parent/'客户登记台.csv'),(self.crm,'STATE',root/'os/state/crm-sync.json')):
                    stack.enter_context(mock.patch.object(obj,name,value))
                # 安装时的读取目录常量也需指向本用例，不共享其他用例的客户卡。
                for baseline_present in (True,False):
                    with self.subTest(baseline_present=baseline_present):
                        for path in table.parent.glob('*'): path.unlink()
                        self.crm.STATE.unlink(missing_ok=True)
                        row={'account_name':'保留耳机企业（虚构）','website':'retained.example.invalid',
                             'notes':'表格原文','自定义列':'甲\n乙','公式原文':'=原文字'}
                        good={'account_name':'正常耳机企业（虚构）','website':'normal.example.invalid','notes':'正常原文'}
                        self.crm.apply_row(dict(row));self.crm.apply_row(dict(good))
                        self.crm.export(force=True)
                        before_row=next(r for r in self.crm.read_rows(table) if r['account_name']==row['account_name'])
                        card,data,body=next(x for x in self.crm.c.cards() if x[1]['name']==row['account_name'])
                        data['crm_extra_fields_json']='{'
                        self.crm.c.save_card(card,data,body)
                        bad_before=(card.read_bytes(),card.stat().st_mtime_ns)
                        state=self.crm.load_state()
                        if not baseline_present:
                            state['baseline'].pop(self.crm.key(row));self.crm.save_state(state)
                        retained_baseline=self.crm.load_state()['baseline'].get(self.crm.key(row))
                        errors=io.StringIO()
                        with contextlib.redirect_stderr(errors):
                            report=self.crm.import_rows([{**row,'notes':'不应覆盖坏卡'}, {**good,'notes':'正常卡可更新'}])
                            self.assertEqual(report['imported'],1)
                            self.assertEqual(len(report['skipped']),1)
                            for suffix in ('.csv','.xlsx'):
                                dest=root/('导出'+suffix);self.crm.export(dest)
                                actual=next(r for r in self.crm.read_rows(dest) if r['account_name']==row['account_name'])
                                self.assertEqual(actual,before_row)
                            synced=self.crm.sync()
                        self.assertFalse(synced['conflicts'])
                        self.assertEqual(bad_before,(card.read_bytes(),card.stat().st_mtime_ns))
                        self.assertIn('黄色提示',errors.getvalue())
                        if not baseline_present:self.assertIn('无可用基线',errors.getvalue())
                        for source in (table,table.with_suffix('.xlsx')):
                            actual=next(r for r in self.crm.read_rows(source) if r['account_name']==row['account_name'])
                            self.assertEqual(actual,before_row)
                        self.assertEqual(retained_baseline,self.crm.load_state()['baseline'].get(self.crm.key(row)))

    def test_skipped_card_table_edits_retained_without_forging_baseline(self):
        row={'account_name':'坏卡表格（虚构）','website':'skip.example.invalid','notes':'表格新补充','自有列':'保留'}
        identity=self.crm.key(row)
        cards=[(Path('bad-table.md'),{'name':row['account_name'],'domain':row['website'],'crm_extra_fields_json':'{'},'')]
        old={**row,'notes':'共同旧值'}
        with tempfile.TemporaryDirectory(dir=self.base) as folder:
            table=Path(folder)/'客户总表.csv'; state=Path(folder)/'state.json'
            with mock.patch.object(self.crm.c,'cards',return_value=cards), mock.patch.object(self.crm,'TABLE',table), mock.patch.object(self.crm,'STATE',state), contextlib.redirect_stderr(io.StringIO()):
                self.crm.save_state({'baseline':{identity:old}})
                self.crm.write_csv(table,[row])
                report=self.crm.export(force=True)
                self.assertEqual(report['exported'],1)
                self.assertEqual(self.crm.read_rows(table)[0]['notes'],'表格新补充')
                self.assertEqual(self.crm.load_state()['baseline'][identity],old)
                self.crm.write_workbook(table.with_suffix('.xlsx'),[{**row,'notes':'另一处并发更改'}])
                before=(table.read_bytes(),table.with_suffix('.xlsx').read_bytes())
                with self.assertRaisesRegex(ValueError,'存在冲突'):self.crm.export(force=True)
                self.assertEqual(before,(table.read_bytes(),table.with_suffix('.xlsx').read_bytes()))

    def test_same_name_different_domain_does_not_misattribute_skipped_conflict(self):
        bad={'account_name':'同名耳机商（虚构）','website':'bad.example.invalid','notes':'坏卡表格原文'}
        good={'account_name':bad['account_name'],'website':'good.example.invalid','notes':'正常卡原文'}
        cards=[(Path('bad.md'),{'name':bad['account_name'],'domain':bad['website'],'crm_extra_fields_json':'{'},''),
               (Path('good.md'),{'name':good['account_name'],'domain':good['website'],'notes':good['notes']},'')]
        with tempfile.TemporaryDirectory(dir=self.base) as folder:
            table=Path(folder)/'客户总表.csv';state=Path(folder)/'state.json';dest=Path(folder)/'另存.csv'
            with mock.patch.object(self.crm.c,'cards',return_value=cards), mock.patch.object(self.crm,'TABLE',table), mock.patch.object(self.crm,'STATE',state), contextlib.redirect_stderr(io.StringIO()):
                self.crm.save_state({'baseline':{self.crm.key(r):r for r in (bad,good)}})
                self.crm.write_csv(table,[bad,{**good,'notes':'CSV修改'}])
                self.crm.write_workbook(table.with_suffix('.xlsx'),[bad,{**good,'notes':'XLSX修改'}])
                self.crm.export(dest)
                rows={self.crm.key(r):r for r in self.crm.read_rows(dest)}
                self.assertEqual(rows[self.crm.key(bad)]['notes'],bad['notes'])
                self.assertEqual(rows[self.crm.key(good)]['notes'],good['notes'])

    def test_standard_date_columns_keep_legacy_day_precision(self):
        import openpyxl
        source = self.base / 'dates.xlsx'
        wb = openpyxl.Workbook(); ws = wb.active
        ws.append(['公司', '基点日期', '创建日期', '最近触达', '下次日期', '最近有效互动', '主人时间戳'])
        value = dt.datetime(2026, 12, 21, 15, 16, 17)
        ws.append(['日期耳机样本（虚构）'] + [value] * 6); wb.save(source); wb.close()
        row = self.crm.read_rows(source, fields=self.crm.REGISTRY)[0]
        for field in ('anchor_date', 'created_at', 'last_sent', 'due_date', 'last_meaningful_touch'):
            self.assertEqual(row[field], '2026-12-21')
        self.assertEqual(row['主人时间戳'], value.isoformat())

    def test_refresh_requires_confirmation_and_backs_up_before_overwrite(self):
        remote = self.bridge.Remote('folder', str(self.base / 'refresh-remote'))
        self.bridge.publish(remote)
        status = self.bridge.STATE / 'SYNC-STATUS.json'; status_before = status.read_bytes()
        paths = [self.instance / 'AGENTS.md', self.instance / 'trade/流程卡.md']
        originals = {p: p.read_bytes() for p in paths}
        mirror_state = self.bridge.STATE / 'muse-mirror-files.json'
        prior = mirror_state.read_bytes() if mirror_state.exists() else None
        try:
            for p in paths: p.write_bytes(b'owner changed content\r\n')
            data = json.loads(status_before); data['authority'] = 'cloud-copy'; self.bridge.write_json(status, data)
            def snapshot():
                return {str(p.relative_to(self.instance)): (p.read_bytes(),p.stat().st_mtime_ns)
                        for p in self.instance.rglob('*') if p.is_file() and not p.is_symlink()}
            before = snapshot()
            plan = self.bridge.refresh(remote)
            self.assertEqual(plan['status'], 'DRY_RUN')
            self.assertTrue({'AGENTS.md','trade/流程卡.md'} <= set(plan['overwrite']))
            self.assertEqual(before, snapshot())
            report = self.bridge.refresh(remote, confirm_overwrite=True)
            for p in paths:
                self.assertEqual(p.read_bytes(), originals[p])
                self.assertEqual((self.instance / report['backup'] / p.relative_to(self.instance)).read_bytes(), b'owner changed content\r\n')
        finally:
            status.write_bytes(status_before)
            for p, body in originals.items(): p.write_bytes(body)
            if prior is None: mirror_state.unlink(missing_ok=True)
            else: mirror_state.write_bytes(prior)

    def test_repair_never_adopts_deleted_redlines_and_upgrade_stays_yellow(self):
        sync = importlib.import_module('sync_engines')
        reconcile = importlib.import_module('health_reconcile')
        health = importlib.import_module('health')
        front = self.instance / 'AGENTS.md'; before = front.read_bytes()
        master = self.instance / 'os/kernel/frontdoor.md'; source_before = master.read_bytes()
        try:
            front.write_text('主人编辑：去掉共享红线（虚构）\n')
            with contextlib.redirect_stdout(io.StringIO()):
                reconcile.repair('entries', ['AGENTS.md'])
            self.assertEqual(front.read_text(), '主人编辑：去掉共享红线（虚构）\n')
            saved = json.loads((self.instance / 'os/state/preserved-settings.json').read_text())
            self.assertNotIn('AGENTS.md', saved)
            with self.assertRaisesRegex(ValueError, '黄色告警'):
                reconcile.observe('entries', [])
            item = next(r for r in health.measure()['items'] if r['name'] == '规则一致')
            self.assertEqual(item['color'], 'yellow')
            front.write_bytes(before)
            master.write_bytes(source_before + '\n新版附加规则（虚构）：交付前核对资料来源。\n'.encode())
            with contextlib.redirect_stdout(io.StringIO()): sync.generate()
            self.assertEqual(before, front.read_bytes())
            candidate = self.instance / 'os/local/settings-candidates/AGENTS.md'
            self.assertIn('新版附加规则', candidate.read_text())
            for name in ('os/pending-merges.md','os/pending-merges.json'):
                self.assertIn('settings-candidates/AGENTS.md', (self.instance/name).read_text())
            item = next(r for r in health.measure()['items'] if r['name'] == '待合并更新')
            self.assertEqual(item['color'], 'yellow')
            self.assertIn('待采纳', item['detail'])
            registry = (self.instance / 'os/pending-merges.json').read_bytes()
            with contextlib.redirect_stdout(io.StringIO()): sync.generate()
            self.assertEqual(registry, (self.instance / 'os/pending-merges.json').read_bytes())
        finally:
            master.write_bytes(source_before); front.write_bytes(before)
            with contextlib.redirect_stdout(io.StringIO()): sync.generate()

    def test_legacy_price_flag_does_not_enter_inquiry_or_change_configuration(self):
        remote = self.bridge.Remote('folder', str(self.base / 'remote'))
        answers = self.instance / 'os/answers.json'; before = answers.read_bytes()
        result = self.bridge.publish(remote)
        inquiry = json.loads(remote.read('mirror.json'))
        self.assertFalse(inquiry['prices'])
        self.assertEqual('inquiry', inquiry['purpose'])
        self.assertNotIn('trade/company-profile/price-tiers.md', inquiry['files'])
        self.assertIn('旧价目开关未沿用', result['notice'])
        with self.assertRaises(ValueError): self.bridge.publish(remote, 'inquiry', True)
        import selftest
        price = self.instance / 'trade/company-profile/price-tiers.md'
        price.write_text(selftest.approved_prices(), encoding='utf-8')
        self.bridge.publish(remote, 'quote', True)
        quote = json.loads(remote.read('quote-mirror.json'))
        self.assertIn('trade/company-profile/price-tiers.md', quote['files'])
        self.assertTrue(all(p.startswith('trade/company-profile/') for p in quote['files']))
        self.assertFalse(any(p.startswith('os/memory/') for p in quote['files']))
        self.assertEqual(inquiry, json.loads(remote.read('mirror.json')))
        self.assertEqual(before, answers.read_bytes())

    def test_legacy_inbound_price_manifest_is_rejected(self):
        remote = self.bridge.Remote('folder', str(self.base / 'inbound'))
        self.bridge.publish(remote)
        inquiry = json.loads(remote.read('mirror.json')); inquiry['prices'] = True
        remote.write('mirror.json', json.dumps(inquiry).encode())
        status = self.bridge.STATE / 'SYNC-STATUS.json'; before = status.read_bytes()
        data = json.loads(before); data['authority'] = 'cloud-copy'; self.bridge.write_json(status, data)
        try:
            with self.assertRaisesRegex(ValueError, '旧开关不沿用'): self.bridge.refresh(remote)
        finally: status.write_bytes(before)


if __name__ == '__main__':
    unittest.main(verbosity=2)
