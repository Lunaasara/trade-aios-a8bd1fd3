#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。真实安装上的新增中断恢复、用户目录保护与地图候选回归。"""
import contextlib
import importlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


class Interrupted(Exception):
    pass


class UnitRepairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory(prefix='unit-repair-suite-')
        cls.base = Path(cls.work.name).resolve()
        cls.seed = cls.base / 'seed'
        answers = json.loads((ROOT / 'examples/trade-answers.example.json').read_text())
        answers.update(owner='虚构修复测试', engines='codex', muse_role='local', schedules='否')
        ap = cls.base / 'answers.json'
        ap.write_text(json.dumps(answers, ensure_ascii=False))
        result = subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'),
                                 '--target', str(cls.seed), '--answers', str(ap)], capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
        sys.path.insert(0, str(cls.seed / 'os/bin'))
        cls.unit = importlib.import_module('unit')

    @classmethod
    def tearDownClass(cls):
        cls.work.cleanup()

    def setUp(self):
        self.root = self.base / self._testMethodName
        shutil.copytree(self.seed, self.root)
        self.marker = self.root / 'os/state/unit-add-in-progress.json'
        self.target = self.root / 'units/watches'
        self.answers = json.loads((self.root / 'os/answers.json').read_text())

    def add(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.unit.add('watches', '虚构手表部', root=self.root)

    def repair(self):
        result = subprocess.run([sys.executable, '-B', str(self.root / 'os/bin/unit.py'), 'repair'],
                                cwd=self.root, capture_output=True, text=True)
        return result

    def interrupt_after_write(self, suffix, occurrence=1):
        original = self.unit.save_json
        seen = 0
        def save(path, value):
            nonlocal seen
            original(path, value)
            if str(path).endswith(suffix):
                seen += 1
                if seen == occurrence:
                    raise Interrupted(suffix)
        with mock.patch.object(self.unit, 'save_json', side_effect=save):
            with self.assertRaises(Interrupted):
                self.add()
        self.assertTrue(self.marker.exists())

    def assert_rolled_back(self):
        result = self.repair()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn('已回滚', result.stdout)
        self.assertFalse(self.target.exists())
        self.assertFalse(self.marker.exists())
        self.assertFalse((self.root / 'os/config/units.json').exists())
        self.assertEqual(self.answers, json.loads((self.root / 'os/answers.json').read_text()))
        self.unit.check(root=self.root)
        result = self.repair()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn('没有待修复', result.stdout)

    def test_marker_saved_before_directory_creation(self):
        self.interrupt_after_write('unit-add-in-progress.json', 1)
        self.assert_rolled_back()

    def test_empty_owned_directory_is_removed(self):
        self.interrupt_after_write('unit-add-in-progress.json', 2)
        self.assert_rolled_back()

    def test_partial_template_copy_is_removed(self):
        def partial_copy(src, dst, **kwargs):
            source = next(p for p in Path(src).rglob('*') if p.is_file())
            target = Path(dst) / source.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
            raise Interrupted('partial copy')
        with mock.patch.object(self.unit.shutil, 'copytree', side_effect=partial_copy):
            with self.assertRaises(Interrupted):
                self.add()
        self.assert_rolled_back()

    def test_complete_template_before_registry_write_is_removed(self):
        original = self.unit.save_json
        def before_registry(path, value):
            if str(path).endswith('os/config/units.json'):
                raise Interrupted('before registry')
            original(path, value)
        with mock.patch.object(self.unit, 'save_json', side_effect=before_registry):
            with self.assertRaises(Interrupted):
                self.add()
        self.assert_rolled_back()

    def test_registry_written_answers_not_written_is_reverted(self):
        self.interrupt_after_write('os/config/units.json')
        self.assert_rolled_back()

    def test_both_records_written_is_reverted(self):
        self.interrupt_after_write('os/answers.json')
        self.assert_rolled_back()

    def test_map_updated_before_marker_removal_is_reverted(self):
        original = self.unit.refresh_system_map
        def after_map(root):
            original(root)
            raise Interrupted('after map')
        with mock.patch.object(self.unit, 'refresh_system_map', side_effect=after_map):
            with self.assertRaises(Interrupted):
                self.add()
        self.assert_rolled_back()
        self.assertNotIn('| `watches` |', (self.root / '系统地图.md').read_text())

    def test_repair_can_resume_after_recovery_interruption(self):
        self.interrupt_after_write('os/answers.json')
        original = self.unit.save_json
        def interrupted_restore(path, value):
            original(path, value)
            if str(path).endswith('os/answers.json'):
                raise Interrupted('repair answers')
        with mock.patch.object(self.unit, 'save_json', side_effect=interrupted_restore):
            with self.assertRaises(Interrupted):
                self.unit.repair(root=self.root)
        self.assert_rolled_back()

    def test_existing_other_units_and_price_mapping_are_restored(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.unit.add('earphones', '虚构耳机部', root=self.root)
        reg = json.loads((self.root / 'os/config/units.json').read_text())
        answers = json.loads((self.root / 'os/answers.json').read_text())
        self.interrupt_after_write('os/answers.json')
        result = self.repair()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(reg, json.loads((self.root / 'os/config/units.json').read_text()))
        self.assertEqual(answers, json.loads((self.root / 'os/answers.json').read_text()))
        self.assertTrue((self.root / 'units/earphones').is_dir())
        self.unit.check(root=self.root)

    def test_user_content_is_preserved_and_registration_completed(self):
        for write in ('os/config/units.json', 'os/answers.json'):
            with self.subTest(stage=write):
                self.interrupt_after_write(write)
                user = self.target / '原始资料/客户原件.new'
                user.write_text('用户原件：不可删除')
                result = self.repair()
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertIn('全部保留', result.stdout)
                self.assertEqual('用户原件：不可删除', user.read_text())
                self.assertFalse(self.marker.exists())
                self.unit.check(root=self.root)
                self.assertEqual('units/watches/company-profile/price-tiers.md',
                                 json.loads((self.root / 'os/answers.json').read_text())['unit_price_files']['watches'])
                # 下一子用例独立实例，清理仅限测试夹。
                shutil.rmtree(self.root)
                shutil.copytree(self.seed, self.root)

    def test_partial_copy_with_user_content_preserves_marker(self):
        self.interrupt_after_write('unit-add-in-progress.json', 2)
        user = self.target / '用户原件.md'
        user.write_text('不可删除')
        result = self.repair()
        self.assertEqual(1, result.returncode)
        self.assertIn('模板尚不完整', result.stderr)
        self.assertEqual('不可删除', user.read_text())
        self.assertTrue(self.marker.exists())

    def test_modified_template_is_kept_and_registered(self):
        self.interrupt_after_write('os/config/units.json')
        config = self.target / '我的系统配置.md'
        config.write_text('用户已填配置')
        result = self.repair()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual('用户已填配置', config.read_text())
        self.unit.check(root=self.root)

    def test_legacy_marker_without_evidence_never_deletes(self):
        self.target.mkdir(parents=True)
        self.marker.write_text(json.dumps({'unit': 'watches', 'directory': 'units/watches'}))
        result = self.repair()
        self.assertEqual(1, result.returncode)
        self.assertIn('缺少可核对', result.stderr)
        self.assertTrue(self.target.exists())
        self.assertTrue(self.marker.exists())

    def test_created_directory_without_identity_is_not_removed(self):
        self.interrupt_after_write('unit-add-in-progress.json', 1)
        self.target.mkdir(parents=True)
        result = self.repair()
        self.assertEqual(1, result.returncode)
        self.assertIn('身份无法核对', result.stderr)
        self.assertTrue(self.target.exists())

    def test_replaced_directory_is_not_removed(self):
        self.interrupt_after_write('unit-add-in-progress.json', 2)
        self.target.rename(self.root / 'units/held-original')
        self.target.mkdir()
        result = self.repair()
        self.assertEqual(1, result.returncode)
        self.assertIn('身份无法核对', result.stderr)
        self.assertTrue(self.target.exists())

    def test_post_interruption_config_change_is_not_overwritten(self):
        self.interrupt_after_write('os/config/units.json')
        answers_path = self.root / 'os/answers.json'
        answers = json.loads(answers_path.read_text())
        answers['owner'] = '主人中断后新改的名称'
        answers_path.write_text(json.dumps(answers, ensure_ascii=False))
        before = answers_path.read_bytes()
        result = self.repair()
        self.assertEqual(1, result.returncode)
        self.assertEqual(before, answers_path.read_bytes())
        self.assertTrue(self.marker.exists())
        self.assertTrue(self.target.exists())

    def test_symbolic_links_are_never_cleaned_up(self):
        self.interrupt_after_write('os/config/units.json')
        external = self.base / 'external-content'
        external.write_text('外部资料')
        (self.target / '客户链接').symlink_to(external)
        result = self.repair()
        self.assertEqual(1, result.returncode)
        self.assertIn('符号链接', result.stderr)
        self.assertEqual('外部资料', external.read_text())
        self.assertTrue((self.target / '客户链接').is_symlink())

    def test_user_new_files_do_not_block_add(self):
        for rel in ('trade/clients/用户资料.new', 'trade/原始资料/原件.new', 'trade/knowledge/用户知识.new'):
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('用户保留件')
        self.add()
        self.unit.check(root=self.root)

    def test_os_new_files_block_add(self):
        (self.root / 'os/pending.new').write_text('升级候选')
        with self.assertRaisesRegex(ValueError, '未合并 .new'):
            self.add()
        self.assertFalse(self.marker.exists())

    def test_managed_file_outside_os_new_blocks_add(self):
        ledger = json.loads((self.root / 'os/.installed-hashes.json').read_text())
        rel = next(rel for rel in ledger if not rel.startswith('os/'))
        candidate = self.root / (rel + '.new')
        candidate.parent.mkdir(parents=True, exist_ok=True)
        candidate.write_text('受管文件升级候选')
        with self.assertRaisesRegex(ValueError, '未合并 .new'):
            self.add()

    def test_unmanaged_map_only_creates_candidate(self):
        path = self.root / '系统地图.md'
        text = '主人自己的地图\n绝不直接追加\n'
        path.write_text(text)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.unit.add('watches', '虚构手表部', root=self.root)
        self.assertEqual(text, path.read_text())
        candidates = list((self.root / 'os/state').glob('units-map-candidate-*.md'))
        self.assertEqual(1, len(candidates))
        self.assertIn('| `watches` |', candidates[0].read_text())
        completion = output.getvalue().split('已新增业务部：', 1)[1]
        self.assertIn('系统地图仅生成候选稿，尚未合入原图；候选稿路径：' + str(candidates[0]), completion)


if __name__ == '__main__':
    unittest.main(verbosity=2)
