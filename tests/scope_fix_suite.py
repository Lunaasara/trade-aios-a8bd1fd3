#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。17b 的单部兼容、多部显式写入范围与真实 CRM 证据回归。"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


class ScopeFixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix='trade-scope-fix-')
        cls.base = Path(cls.tmp.name).resolve()
        answers = json.loads((ROOT / 'examples/trade-answers.example.json').read_text())
        answers.update(owner='虚构范围测试商', main_products='虚构耳机', schedules='否', engines='codex')
        answer_file = cls.base / 'answers.json'
        answer_file.write_text(json.dumps(answers, ensure_ascii=False))
        cls.single = cls.base / 'single'
        cls.multi = cls.base / 'multi'
        for target in (cls.single, cls.multi):
            result = subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'), '--target', str(target),
                                     '--answers', str(answer_file)], capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError(result.stdout + result.stderr)
        result = cls.cli(cls.multi, 'unit', 'add', 'watches', '--name', '虚构手表部', '--products', 'watch')
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @staticmethod
    def cli(instance, tool, *args):
        return subprocess.run([sys.executable, '-B', str(instance / 'os/bin' / (tool + '.py')), *args],
                              cwd=instance, capture_output=True, text=True)

    def code(self, instance, body):
        script = 'import sys\nsys.path.insert(0, ' + repr(str(instance / 'os/bin')) + ')\n' + textwrap.dedent(body)
        result = subprocess.run([sys.executable, '-B', '-c', script], cwd=instance, capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        return result

    @staticmethod
    def snapshot(instance):
        return {p.relative_to(instance).as_posix(): ('dir',) if p.is_dir() else
                (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
                for p in instance.rglob('*')}

    def okay(self, instance, tool, *args):
        result = self.cli(instance, tool, *args)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        return result

    @staticmethod
    def correction_args(scene):
        return ('add', '--scene', scene, '--tag', '资料核验', '--quote', '先查原件', '--change', '保留来源', '--next', '再次核对原件')

    def test_multi_write_commands_need_explicit_unit_and_do_not_write(self):
        cases = [
            ('customer', 'new', '虚构客户'), ('customer', 'update', '虚构客户', '--set', 'country=虚构国'),
            ('customer', 'log', '虚构客户', '虚构触点', '--ch', 'email'),
            ('customer', 'note', '虚构客户', '核实资料'), ('customer', 'promise', '虚构客户', '核实资料', '--due', '2026-12-31'),
            ('customer', 'plan', '虚构客户', '--start', '2026-12-21'), ('customer', 'export'),
            ('customer', 'import', 'absent.csv'), ('customer', 'sync'),
            ('registry', 'add', '虚构客户'), ('registry', 'update', '虚构客户', '--set', 'country=虚构国'), ('registry', 'gate'),
            ('inbox', 'add', '--source', '虚构来源', '--text', '虚构材料'),
            ('inbox', 'accept', 'absent', '--to', 'knowledge/不应写.md'), ('inbox', 'reject', 'absent', '虚构理由'),
            ('organize', 'scan', '.'), ('organize', 'apply', 'absent.csv'), ('organize', 'undo', 'absent.json'),
            ('grow', 'weekly'), ('grow', 'monthly'), ('dashboard',), ('health',), ('health', 'reconcile'),
            ('exam', 'report', 'absent', '--answer', '核实'), ('correction', 'search', '资料'),
            ('correction', *self.correction_args('漏部候选')),
            ('correction', *self.correction_args('漏部本部'), '--applies-to', '本部'),
            ('adapt_config', 'propose', '--kind', '文件别名', '--alias', '虚构客商', '--target', '客户总表', '--quote', '虚构叫法'),
            ('adapt_config', 'confirm', '--index', '1', '--quote', '虚构确认', '--time', '2026-12-21T10:00:00+08:00'),
            ('adapt', 'plan', '--contract', 'crm-writeback', '--engine', 'codex'),
            ('adapt', 'verify', '--contract', 'crm-writeback', '--evidence', 'absent.json'),
            ('adapt', 'record', '--receipt', 'absent.json'), ('adapt', 'eval', '--contract', 'crm-writeback', '--variant', 'codex-native'),
            ('adapt', 'delegate', '--contract', 'crm-writeback', '--engine', 'codex', '--executor', 'muse'),
            ('drive_guard', 'save'), ('drive_guard', 'register-source'), ('drive_guard', 'update'),
            ('engine_setup', 'status', '--echo-dir', str(self.base / 'missing-echo')),
            ('engine_setup', 'render'), ('engine_setup', 'train'),
            ('crm_adapter', 'export'), ('crm_adapter', 'import', '--from', 'absent.csv'),
            ('kbpack', 'build'), ('kbpack', 'export', '--to', str(self.base / 'not-exported')),
            ('muse_bridge', 'publish'), ('muse_bridge', 'pull'), ('muse_bridge', 'refresh'), ('muse_bridge', 'checkpoint'),
            ('muse_bridge', 'write', '--target', 'knowledge/test.md', '--file', 'absent.md'), ('muse_bridge', 'adopt', '--source', 'absent'),
        ]
        before = self.snapshot(self.multi)
        for tool, *args in cases:
            with self.subTest(tool=tool, args=args):
                result = self.cli(self.multi, tool, *args)
                self.assertNotEqual(0, result.returncode, result.stdout)
                self.assertIn('需问主人当前业务部', result.stdout + result.stderr)
                self.assertEqual(before, self.snapshot(self.multi), '拒绝后实例发生写入')
        self.assertFalse((self.base / 'not-exported').exists())

    def test_multi_read_queries_keep_default_trade(self):
        for tool, args in [('customer', ('list',)), ('registry', ('list',)), ('inbox', ('list',)),
                           ('correction', ('list',)), ('exam', ('list',)), ('adapt', ('score',)),
                           ('adapt_config', ('show',))]:
            with self.subTest(tool=tool):
                default = self.okay(self.multi, tool, *args)
                explicit = self.okay(self.multi, tool, *args, '--unit', 'trade')
                self.assertEqual(explicit.stdout, default.stdout)

    def test_engine_status_without_echo_is_read_only_and_defaults_to_trade(self):
        before = self.snapshot(self.multi)
        default = self.cli(self.multi, 'engine_setup', 'status')
        explicit = self.cli(self.multi, 'engine_setup', 'status', '--unit', 'trade')
        self.assertEqual(explicit.returncode, default.returncode)
        self.assertEqual(json.loads(explicit.stdout), json.loads(default.stdout))
        self.assertNotIn('需问主人当前业务部', default.stdout + default.stderr)
        self.assertEqual(before, self.snapshot(self.multi))

    def test_read_gates_warn_once_only_when_multiple_active_units_are_implicit(self):
        warning = '\033[33m未指定业务部，按主部检查\033[0m'
        cases = [('pre_send_check', '--text', 'Hello'),
                 ('quote_calc', '--term', 'EXW', '--unit-price', '10', '--qty', '100'),
                 ('kb_lookup', '资料'), ('cadence_check',)]
        before = self.snapshot(self.multi)
        for tool, *args in cases:
            with self.subTest(tool=tool):
                default = self.cli(self.multi, tool, *args)
                explicit = self.cli(self.multi, tool, *args, '--unit', 'trade')
                self.assertEqual(explicit.returncode, default.returncode)
                self.assertEqual(explicit.stdout, default.stdout)
                self.assertEqual([warning], default.stderr.splitlines())
                self.assertNotIn('未指定业务部', explicit.stderr)
                single = self.cli(self.single, tool, *args)
                self.assertNotIn('未指定业务部', single.stderr)
        self.assertEqual(before, self.snapshot(self.multi))
        registry = self.multi / 'os/config/units.json'
        original = registry.read_bytes()
        data = json.loads(original)
        for row in data['units']:
            if row['id'] != 'trade': row['status'] = 'archived'
        try:
            registry.write_text(json.dumps(data))
            result = self.cli(self.multi, 'kb_lookup', '资料')
            self.assertNotIn('未指定业务部', result.stderr)
        finally:
            registry.write_bytes(original)

    def test_engine_training_preserves_nested_names_and_non_utf8_original(self):
        self.code(self.multi, r"""
            import json
            import engine_setup
            from trade_common import ROOT
            from muse_common import export_state, sha
            feedback = ROOT / 'os/memory/feedback'
            top = feedback / 'scope-training-same.md'
            nested = feedback / 'scope-training-fixture/scope-training-same.md'
            binary = feedback / 'scope-training-fixture/source.pdf'
            nested.parent.mkdir(parents=True)
            top.write_text('---\nscope: unit:watches\n---\n根目录唯一判据\n')
            nested.write_text('---\nscope: unit:watches\n---\n子目录唯一判据\n')
            binary.write_bytes(b'%PDF-1.7\n\xff\xfe\x00fixture-original')
            originals = {p: p.read_bytes() for p in (top, nested, binary)}
            try:
                result = engine_setup.train(unit='watches')
                body = (ROOT / result['training']).read_text()
                assert '## scope-training-same.md' in body
                assert '## scope-training-fixture/scope-training-same.md' in body
                assert '根目录唯一判据' in body and '子目录唯一判据' in body
                assert '非 UTF-8 资料未抽取训练正文；原件保留：os/memory/feedback/scope-training-fixture/source.pdf' in body
                assert '\ufffd' not in body, '不得把替换乱码当作读取的原文'
                saved = json.loads((export_state('watches') / 'muse-training.json').read_text())
                for path, content in originals.items():
                    assert path.read_bytes() == content, '训练不得改原件'
                    assert saved['cards'][path.relative_to(feedback).as_posix()] == sha(content)
                nested.write_text(nested.read_text().replace('子目录唯一判据', '子目录更新判据'))
                result = engine_setup.train(unit='watches')
                updated = (ROOT / result['training']).read_text()
                assert '子目录更新判据' in updated
                assert '根目录唯一判据' not in updated
                assert '## scope-training-same.md' not in updated
                assert '## scope-training-fixture/source.pdf' not in updated
                assert binary.read_bytes() == originals[binary]
            finally:
                for path in originals:
                    path.unlink()
                nested.parent.rmdir()
        """)

    def test_correction_new_scope_and_single_legacy_default(self):
        for instance, flags, expected, scene in [
            (self.multi, ('--unit', 'trade'), 'unit:trade', '显式主部候选'),
            (self.multi, ('--unit', 'watches'), 'unit:watches', '显式手表候选'),
            (self.multi, ('--applies-to', '全公司'), 'global', '全公司候选'),
            (self.multi, ('--applies-to', '个人偏好'), 'personal', '个人偏好候选'),
            (self.single, (), 'global', '旧单部候选'),
        ]:
            with self.subTest(scene=scene):
                result = self.okay(instance, 'correction', *self.correction_args(scene), *flags)
                card = Path(result.stdout.strip().split('：')[-1])
                self.assertIn('\nscope: ' + expected + '\n', card.read_text())
        self.okay(self.single, 'customer', 'new', '虚构单部新客')
        self.assertIn('虚构单部新客', self.okay(self.single, 'customer', 'list').stdout)

    def test_correction_scope_only_frontmatter_and_old_single_scope(self):
        for instance in (self.single, self.multi):
            feedback = instance / 'os/memory/feedback'
            (feedback / 'body-only.md').write_text('# 旧正文\nscope: unit:watches\n')
            (feedback / 'explicit-watch.md').write_text('---\nscope: unit:watches\n---\n# 本部卡\nscope: global\n')
            (feedback / 'legacy-scene.md').write_text('---\nscope: 旧版自由填写的工作场景\n---\n# 老卡\n')
        self.code(self.multi, """
            import correction
            a = {p.name for p in correction._cards('trade')}
            b = {p.name for p in correction._cards('watches')}
            assert 'body-only.md' in a & b
            assert 'explicit-watch.md' not in a and 'explicit-watch.md' in b
            assert 'legacy-scene.md' not in a | b
        """)
        self.code(self.single, """
            import correction
            assert {'body-only.md', 'explicit-watch.md', 'legacy-scene.md'} <= {p.name for p in correction._cards()}
        """)

    def add_inbox(self, instance, unit=None):
        flags = ('--unit', unit) if unit else ()
        return self.okay(instance, 'inbox', 'add', '--source', '虚构核验来源', '--text', '虚构非敏感材料', *flags).stdout.strip().split('：')[-1]

    def test_inbox_single_legacy_targets_and_multi_minimal_restriction(self):
        for instance, unit in ((self.single, None), (self.multi, 'watches')):
            flags = ('--unit', unit) if unit else ()
            targets = ['自建知识库/资料.md', 'os/memory/自建笔记.md']
            if instance == self.single:
                targets += ['os/state/旧版自建记录.md']
            for target in targets:
                with self.subTest(instance=instance.name, target=target):
                    ident = self.add_inbox(instance, unit)
                    self.okay(instance, 'inbox', 'accept', ident, '--to', target, *flags)
                    self.assertEqual('虚构非敏感材料', (instance / target).read_text())
        ident = self.add_inbox(self.multi, 'watches')
        before = self.snapshot(self.multi)
        for target in ('trade/outputs/禁止.md', 'units/unknown/禁止.md', 'os/state/禁止.md', 'os/state/units/watches/禁止.md'):
            with self.subTest(target=target):
                result = self.cli(self.multi, 'inbox', 'accept', ident, '--to', target, '--unit', 'watches')
                self.assertNotEqual(0, result.returncode)
                self.assertEqual(before, self.snapshot(self.multi))

    def test_short_and_english_substring_clues_do_not_pick_a_unit(self):
        self.code(self.multi, """
            import json
            from trade_common import ROOT, resolve_unit
            p = ROOT / 'os/config/units.json'
            before = p.read_bytes()
            try:
                data = json.loads(before)
                row = next(x for x in data['units'] if x['id'] == 'watches')
                row['products'] = ['watch', 'a', 'ab', '表']
                p.write_text(json.dumps(data))
                for clue in ('a', 'ab', '表', 'watchmaker', 'smartwatch', 'watch_kit'):
                    try:
                        resolve_unit(product=clue)
                    except ValueError:
                        pass
                    else:
                        raise AssertionError('短词或英文子串错误选部: ' + clue)
                assert resolve_unit(product='WATCH') == 'watches'
                assert resolve_unit(product='a watch, please') == 'watches'
                row['products'] = ['智能手表']
                p.write_text(json.dumps(data))
                assert resolve_unit(product='查看智能手表资料') == 'watches'
            finally:
                p.write_bytes(before)
        """)

    def test_adapt_crm_assertion_reads_current_unit_not_same_name_in_trade(self):
        # 真实卡与真实 verify；只检查 crm 断言，不将缺失独立闸门伪装成整体 PASS。
        self.code(self.multi, """
            import json
            import adapt, crm_store
            from trade_common import ROOT, unit_state_dir, digest
            account = '虚构同名验收客户'
            main = dict(account_name=account, next_action='核对耳机资料', due_date='2026-12-29')
            watch = dict(account_name=account, next_action='核对手表资料', due_date='2026-12-30')
            crm_store.apply_row(main, unit='trade')
            crm_store.apply_row(watch, unit='watches')
            state = unit_state_dir('watches')
            plans = state / 'adapt-plans'; plans.mkdir(parents=True, exist_ok=True)
            rid = 'b' * 32
            plan = dict(unit='watches', contract='crm-writeback', contract_sha256=digest(adapt.BASE/'contracts/crm-writeback.yaml'),
                        executor=None, engine='codex', variant='codex-native', expert_required=False, degraded=False)
            (plans / (rid + '.json')).write_text(json.dumps(plan))
            artifact = ROOT / 'units/watches/outputs/crm-evidence.md'
            artifact.parent.mkdir(parents=True, exist_ok=True); artifact.write_text('虚构 CRM 证据')
            evidence = dict(unit='watches', run_id=rid, engine='codex', artifact=str(artifact), crm=watch)
            path = ROOT / 'units/watches/outputs/crm-evidence.json'
            def check(expected):
                evidence['crm'] = expected; path.write_text(json.dumps(evidence))
                result = adapt.verify('crm-writeback', path, unit='watches')
                assert result['status'] == 'FAIL', '缺少闸门不能声称整体验收通过'
                return next(x['pass'] for x in result['checks'] if x['assertion'] == 'crm')
            assert check(watch), 'B 部正确同名客户证据必须通过 CRM 断言'
            assert not check(main), 'A 部同名客户不能代替 B 部证据'
            crm_store.apply_row(dict(watch, next_action='已修改手表资料'), unit='watches')
            assert not check(watch), 'B 部原证据过期后必须拒绝'
        """)


if __name__ == '__main__':
    unittest.main(verbosity=2)
