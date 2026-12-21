#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。17b 导出兼容、报价白名单和旧文件无损移存回归。"""
import importlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


class ExportFixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory(prefix='trade-export-fix-')
        cls.base = Path(cls.work.name).resolve()
        cls.instance = cls.base / 'instance'
        cfg = json.loads((ROOT / 'examples/trade-answers.example.json').read_text())
        cfg.update(engines='codex,muse', schedules='否')
        answers = cls.base / 'answers.json'
        answers.write_text(json.dumps(cfg, ensure_ascii=False))
        result = subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'),
                                 '--target', str(cls.instance), '--answers', str(answers)],
                                capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
        result = subprocess.run([sys.executable, '-B', str(cls.instance / 'os/bin/unit.py'),
                                 'add', 'b', '--name', '虚构 B 部'], capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
        sys.path.insert(0, str(cls.instance / 'os/bin'))
        cls.kb = importlib.import_module('kbpack')
        cls.common = importlib.import_module('muse_common')
        cls.bridge = importlib.import_module('muse_bridge')

    @classmethod
    def tearDownClass(cls):
        cls.work.cleanup()

    def setUp(self):
        self.kb.build()
        self.destination = self.base / self._testMethodName

    def test_default_reexport_and_legacy_manifest(self):
        first = self.kb.export_pack(self.destination)
        original = json.loads((self.destination / 'challenges.json').read_text())
        second = self.kb.export_pack(self.destination)
        updated = json.loads((self.destination / 'challenges.json').read_text())
        self.assertEqual(first['files'], second['files'])
        self.assertGreater(updated['seq_start'], original['seq_end'])
        manifest = self.destination / 'manifest.json'
        data = json.loads(manifest.read_text()); data.pop('scope')
        manifest.write_text(json.dumps(data))
        self.assertEqual('EXPORTED', self.kb.export_pack(self.destination)['status'])

    def test_reexport_rejects_unknown_files_without_touching_them(self):
        self.kb.export_pack(self.destination)
        (self.destination / '.DS_Store').write_bytes(b'mac metadata')
        unknown = self.destination / '主人资料.txt'; unknown.write_text('保留原件')
        before = {p.name: p.read_bytes() for p in self.destination.iterdir()}
        with self.assertRaisesRegex(ValueError, '未知文件'):
            self.kb.export_pack(self.destination)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.destination.iterdir()})

    def test_default_reexport_ignores_dotfiles_and_accepts_previous_manifest_files(self):
        self.kb.export_pack(self.destination)
        dot = self.destination / '.DS_Store'; dot.write_bytes(b'mac metadata')
        old = self.destination / 'previous-version.md'; old.write_text('上一版资料，保留原件')
        manifest = self.destination / 'manifest.json'
        previous = json.loads(manifest.read_text())
        previous['files'][old.name] = {'sha256': self.common.sha(old.read_bytes())}
        manifest.write_text(json.dumps(previous))
        result = self.kb.export_pack(self.destination)
        self.assertEqual('EXPORTED', result['status'])
        self.assertEqual(b'mac metadata', dot.read_bytes())
        self.assertFalse(old.exists())
        self.assertEqual(1, len(result['archived']))
        saved = Path(result['archived'][0])
        self.assertEqual('上一版资料，保留原件', saved.read_text())
        self.assertNotIn(old.name, result['files'])
        self.assertNotIn('.DS_Store', result['files'])
        self.assertNotIn(old.name, json.loads(manifest.read_text())['files'])
        self.assertEqual('EXPORTED', self.kb.export_pack(self.destination)['status'])
        self.assertEqual('上一版资料，保留原件', saved.read_text())

    def test_reexport_rejects_other_scope_and_missing_manifest(self):
        self.kb.export_pack(self.destination)
        manifest = self.destination / 'manifest.json'
        data = json.loads(manifest.read_text()); data['scope']['unit'] = 'b'
        manifest.write_text(json.dumps(data))
        before = manifest.read_bytes()
        with self.assertRaisesRegex(ValueError, '资料范围不同'):
            self.kb.export_pack(self.destination)
        self.assertEqual(before, manifest.read_bytes())
        manifest.unlink()
        with self.assertRaisesRegex(ValueError, 'manifest.json'):
            self.kb.export_pack(self.destination)

    def test_nondefault_export_still_requires_empty_directory(self):
        self.kb.build(unit='b')
        self.kb.export_pack(self.destination, unit='b')
        with self.assertRaisesRegex(ValueError, '不是默认范围'):
            self.kb.export_pack(self.destination, unit='b')

    def test_build_ignores_dotfiles_and_archives_extra_files_and_folders(self):
        pack = self.common.pack_path()
        dot = pack / '.DS_Store'; dot.write_bytes(b'mac metadata')
        extra = pack / 'extra.txt'; extra.write_text('主人旧文件')
        folder = pack / 'old-folder'; folder.mkdir()
        (folder / 'notes.md').write_text('保留子目录内容')
        result = self.kb.build()
        self.assertEqual('BUILT', result['status'])
        self.assertEqual(b'mac metadata', dot.read_bytes())
        self.assertNotIn('.DS_Store', result['files'])
        saved = {Path(rel).name: self.instance / rel for rel in result['archived']}
        self.assertEqual('主人旧文件', saved['extra.txt'].read_text())
        self.assertEqual('保留子目录内容', (saved['old-folder'] / 'notes.md').read_text())
        self.assertFalse(extra.exists()); self.assertFalse(folder.exists())
        for path in (saved['extra.txt'], saved['old-folder'] / 'notes.md'):
            self.assertFalse(self.bridge.permitted(path.relative_to(self.instance).as_posix()))
        self.assertEqual('READY', self.kb.status()['status'])
        self.assertEqual([], self.kb.build()['archived'])

    def test_recursive_feedback_preserves_suffixes_and_unit_boundary(self):
        folder = self.instance / 'os/memory/feedback/nested'
        folder.mkdir(exist_ok=True)
        paths = {}
        for name, scope in [('shared.txt', 'global'), ('personal.yaml', 'personal'),
                            ('trade.json', 'trade'), ('b.md', 'b'), ('unknown.rst', 'global')]:
            p = folder / name; p.write_text('---\nscope: ' + scope + '\n---\n虚构纠正\n')
            paths[name] = p
        binary = folder / 'attachment.dat'; binary.write_bytes(b'\xff\x00')
        hidden = folder / '.hidden.md'; hidden.write_text('不导出')
        temporary = folder / 'pending.new'; temporary.write_text('不导出')
        selected = self.common.scope_feedback('trade')
        for name in ('shared.txt', 'personal.yaml', 'trade.json', 'unknown.rst'):
            self.assertIn(paths[name], selected)
            self.assertTrue(self.bridge.permitted(paths[name].relative_to(self.instance).as_posix()))
        self.assertIn(binary, selected)
        self.assertNotIn(paths['b.md'], selected)
        self.assertNotIn(hidden, selected); self.assertNotIn(temporary, selected)
        shared = self.common.shared_feedback()
        self.assertIn(paths['shared.txt'], shared); self.assertIn(paths['personal.yaml'], shared)
        self.assertNotIn(paths['trade.json'], shared); self.assertNotIn(paths['b.md'], shared)

    def test_quote_whitelist_excludes_feedback_other_packs_and_profiles(self):
        check = lambda rel, **kw: self.bridge.permitted(rel, unit='b', purpose='quote', **kw)
        for name in ('company-basics.md', 'product-master.md', 'caliber-table.md', 'cert-master-table.md'):
            self.assertTrue(check('units/b/company-profile/' + name))
        self.assertTrue(check('os/muse/packs/muse/b/quote/MUSE.md'))
        self.assertTrue(check('units/b/company-profile/price-tiers.md', prices=True))
        approved = 'os/muse/packs/muse/b/quote/approved-prices.md'
        self.assertTrue(check(approved, prices=True))
        self.assertFalse(check(approved))
        self.assertFalse(self.bridge.permitted(approved, unit='b', purpose='inquiry', prices=True))
        for rel in ('os/muse/packs/muse/trade/quote/approved-prices.md',
                    'os/muse/packs/reviewer/b/quote/approved-prices.md',
                    'os/muse/packs/muse/b/quote/password.md'):
            self.assertFalse(check(rel, prices=True), rel)
        for rel in ('os/memory/feedback/nested/shared.txt', 'os/memory/profile.md',
                    'os/muse/kbpack/MUSE.md', 'os/muse/packs/muse/b/inquiry/MUSE.md',
                    'os/muse/packs/muse/trade/quote/MUSE.md', 'os/muse/packs/reviewer/b/quote/MUSE.md',
                    'trade/company-profile/company-basics.md', 'units/b/company-profile/notes.md',
                    'trade/company-profile/price-tiers.md', 'units/b/company-profile/price-tiers.md'):
            self.assertFalse(check(rel), rel)


if __name__ == '__main__':
    unittest.main(verbosity=2)
