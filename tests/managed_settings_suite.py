#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。本地真实文件的托管块回归；虚构蓝牙耳机资料，不使用云端替身。"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class ManagedSettingsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='trade-managed-')
        self.root = Path(self.temp.name).resolve()
        (self.root / 'os/bin').mkdir(parents=True)
        (self.root / 'os/muse/export').mkdir(parents=True)
        for name in ('managed_settings.py', 'trade_common.py', 'platform_compat.py'):
            shutil.copy2(REPO / 'engine/bin' / name, self.root / 'os/bin' / name)
        (self.root / 'VERSION').write_text('0.3.2-trade\n')
        self.body = self.root / 'os/muse/export/instructions.md'
        self.red = self.root / 'os/muse/MUSE-CORE.md'
        self.body.write_text('读者：AI。蓝牙耳机（虚构）补充规矩。\n', encoding='utf-8')
        self.red.write_text('读者：AI。只出草稿；询盘不读取价目。\r\n红线全文不压缩。', encoding='utf-8')
        self.target = self.root / 'AGENTS.md'
        self.original = b'\xef\xbb\xbf' + '我的原有设置\r\n保留习惯，不改变内容。'.encode()
        self.target.write_bytes(self.original)

    def tearDown(self):
        self.temp.cleanup()

    def call(self, *args, success=True):
        result = subprocess.run([sys.executable, '-B', str(self.root / 'os/bin/managed_settings.py'),
                                 *map(str, args)], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stdout + result.stderr)
        return result

    def install(self):
        return json.loads(self.call('update', 'AGENTS.md', '--authorize').stdout)

    def unchanged_failure(self, *args):
        before = self.target.read_bytes()
        self.call(*args, success=False)
        self.assertEqual(before, self.target.read_bytes())

    def test_generate_default_no_write_and_redlines_exact(self):
        data = self.call('generate').stdout
        self.assertIn('version=0.3.2-trade', data)
        self.assertIn('trade-redlines:start', data)
        self.assertEqual(self.original, self.target.read_bytes())
        self.assertFalse((self.root / 'os/state').exists())
        self.unchanged_failure('update', 'AGENTS.md')
        self.assertFalse((self.root / 'os/state').exists())

    def test_backup_and_strip_are_byte_exact(self):
        report = self.install()
        self.assertEqual(report['status'], 'VERIFIED')
        self.assertEqual((self.root / report['backup']).read_bytes(), self.original)
        self.assertIn(self.red.read_bytes(), self.target.read_bytes())
        self.assertTrue(self.target.read_bytes().startswith(self.original))
        self.unchanged_failure('strip', 'AGENTS.md')
        self.call('strip', 'AGENTS.md', '--authorize')
        self.assertEqual(self.target.read_bytes(), self.original)
        self.call('verify', 'AGENTS.md', success=False)
        self.install()

    def test_update_version_and_sources(self):
        self.install()
        prior = self.target.read_bytes()
        (self.root / 'VERSION').write_text('0.3.3-trade\n')
        self.body.write_text('读者：AI。虚构蓝牙耳机新版补充。\n')
        self.call('verify', 'AGENTS.md', success=False)
        report = self.install()
        self.assertEqual((self.root / report['backup']).read_bytes(), prior)
        self.assertEqual(report['version'], '0.3.3-trade')
        self.assertEqual(self.target.read_bytes().count(b'trade-supplement:start'), 1)
        self.call('strip', 'AGENTS.md', '--authorize')
        self.assertEqual(self.target.read_bytes(), self.original)

    def test_capacity_does_not_write_or_backup(self):
        self.unchanged_failure('update', 'AGENTS.md', '--authorize', '--max-bytes', '2')
        self.assertFalse((self.root / 'os/state').exists())
        self.unchanged_failure('update', 'AGENTS.md', '--authorize', '--max-chars', '20')
        self.assertFalse((self.root / 'os/state').exists())

    def test_incomplete_readback_never_writes(self):
        self.unchanged_failure('update', 'AGENTS.md', '--authorize', '--incomplete-readback')
        self.install()
        self.call('verify', 'AGENTS.md', '--incomplete-readback', success=False)
        self.unchanged_failure('strip', 'AGENTS.md', '--authorize', '--incomplete-readback')

    def test_marker_missing_duplicate_and_hand_edit_stop(self):
        self.install()
        clean = self.target.read_bytes()
        mutations = (
            clean.replace(b'trade-supplement:start', b'owner-start'),
            clean + b'<!-- trade-supplement:end -->\n',
            clean.replace(b'trade-redlines:start', b'owner-redline-start'),
            clean.replace('虚构'.encode(), '手改'.encode()),
            self.original,
        )
        for changed in mutations:
            with self.subTest(changed=changed[-60:]):
                self.target.write_bytes(changed)
                self.call('verify', 'AGENTS.md', success=False)
                self.unchanged_failure('update', 'AGENTS.md', '--authorize')
                self.unchanged_failure('strip', 'AGENTS.md', '--authorize')

    def test_outside_edits_are_not_overwritten(self):
        self.install()
        self.target.write_bytes(b'owner added\n' + self.target.read_bytes())
        before = (self.target.read_bytes(), self.target.stat().st_mtime_ns)
        report = json.loads(self.call('verify', 'AGENTS.md', success=False).stdout)
        self.assertEqual(report['status'], 'MANAGED_SETTINGS_OUTSIDE_CHANGED')
        self.assertEqual(report['color'], 'yellow')
        self.assertTrue(report['content_unchanged'] and report['version_correct'] and report['source_match'])
        self.assertNotIn('reason', report)
        self.assertIn('你在补充块外改了自己的设置，已保留', report['hint'])
        self.assertEqual(before, (self.target.read_bytes(), self.target.stat().st_mtime_ns))
        report = self.install()
        self.assertIn('块外已变化，已保留', report['hint'])
        self.assertTrue(self.target.read_bytes().startswith(b'owner added\n' + self.original))
        self.call('verify', 'AGENTS.md')
        self.target.write_bytes(self.target.read_bytes() + b'owner tail\n')
        result = json.loads(self.call('strip', 'AGENTS.md', '--authorize').stdout)
        self.assertIn('块外已变化，已保留', result['hint'])
        self.assertEqual(self.target.read_bytes(), b'owner added\n' + self.original + b'owner tail\n')

    def test_abandon_record_keeps_file_and_requires_confirmation_for_remaining_markers(self):
        for mutation in ('removed', 'hand-edited', 'one-marker-missing'):
            with self.subTest(mutation=mutation):
                self.target.write_bytes(self.original)
                self.install()
                clean = self.target.read_bytes()
                changed = (self.original if mutation == 'removed' else
                           clean.replace('虚构'.encode(), '手改'.encode()) if mutation == 'hand-edited' else
                           clean.replace(b'trade-supplement:start', b'owner-start'))
                self.target.write_bytes(changed)
                before = (self.target.read_bytes(), self.target.stat().st_mtime_ns)
                self.unchanged_failure('strip', 'AGENTS.md', '--abandon-record')
                self.unchanged_failure('strip', 'AGENTS.md', '--abandon-record', '--authorize', '--incomplete-readback')
                args = ['strip', 'AGENTS.md', '--abandon-record', '--authorize']
                if mutation != 'removed':
                    self.unchanged_failure(*args)
                    args += ['--confirm-remaining-markers']
                result = json.loads(self.call(*args).stdout)
                self.assertEqual(result['status'], 'ABANDONED')
                self.assertTrue(result['file_unchanged'])
                self.assertEqual(before, (self.target.read_bytes(), self.target.stat().st_mtime_ns))
                record = json.loads(next((self.root / 'os/state/managed-settings').glob('*.json')).read_text())
                self.assertEqual(record['status'], 'abandoned')
                self.assertEqual(record['markers_remain'], mutation != 'removed')
                if mutation != 'removed':
                    self.unchanged_failure('update', 'AGENTS.md', '--authorize')

    def test_abandon_record_failure_rolls_back_only_registration(self):
        self.install()
        self.target.write_bytes(self.original)
        before = (self.target.read_bytes(), self.target.stat().st_mtime_ns)
        records = {p: p.read_bytes() for p in (self.root / 'os/state').rglob('*.json')}
        script = """
import sys
sys.path.insert(0, 'os/bin')
import managed_settings as m
save = m._save
calls = [0]
def broken(path, data):
    save(path, data)
    calls[0] += 1
    if calls[0] == int(sys.argv[1]):
        raise ValueError('模拟解除登记后失败')
m._save = broken
try:
    m.strip('AGENTS.md', authorize=True, abandon_record=True)
except ValueError as exc:
    assert '已恢复旧登记' in str(exc), str(exc)
else:
    raise AssertionError('必须失败')
"""
        for fail_at in ('1', '2'):
            with self.subTest(fail_at=fail_at):
                result = subprocess.run([sys.executable, '-B', '-c', script, fail_at], cwd=self.root, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(before, (self.target.read_bytes(), self.target.stat().st_mtime_ns))
                self.assertEqual(records, {p: p.read_bytes() for p in (self.root / 'os/state').rglob('*.json')})

    def test_outside_change_does_not_hide_corrupt_backup_or_block(self):
        report = self.install()
        self.target.write_bytes(b'owner added\n' + self.target.read_bytes())
        backup = self.root / report['backup']; original = backup.read_bytes()
        backup.write_bytes(b'corrupt backup')
        self.assertEqual(json.loads(self.call('verify', 'AGENTS.md', success=False).stdout)['status'], 'FALLBACK')
        backup.write_bytes(original)
        self.target.write_bytes(self.target.read_bytes().replace('虚构'.encode(), '手改'.encode()))
        self.assertEqual(json.loads(self.call('verify', 'AGENTS.md', success=False).stdout)['status'], 'FALLBACK')

    def test_no_manifest_does_not_adopt_unowned_block(self):
        self.install()
        for record in (self.root / 'os/state/managed-settings').glob('*.json'):
            record.unlink()
        self.unchanged_failure('update', 'AGENTS.md', '--authorize')

    def test_external_symlink_hardlink_and_internal_paths_rejected(self):
        external = self.root.parent / (self.root.name + '-outside.md')
        external.write_bytes(b'untouched')
        try:
            self.call('update', external, '--authorize', success=False)
            link = self.root / 'linked.md'
            link.symlink_to(self.target)
            self.call('update', link, '--authorize', success=False)
            alias = self.root / 'alias'
            alias.symlink_to(self.root, target_is_directory=True)
            self.call('update', alias / 'AGENTS.md', '--authorize', success=False)
            self.assertEqual(external.read_bytes(), b'untouched')
            self.assertEqual(self.target.read_bytes(), self.original)
            self.call('update', self.body, '--authorize', success=False)
            import os
            os.link(self.target, self.root / 'hard.md')
            self.unchanged_failure('update', 'AGENTS.md', '--authorize')
        finally:
            external.unlink()

    def test_corrupt_backup_stops_verification_and_update(self):
        report = self.install()
        (self.root / report['backup']).write_bytes(b'incomplete backup')
        self.call('verify', 'AGENTS.md', success=False)
        self.unchanged_failure('update', 'AGENTS.md', '--authorize')

    def test_failed_write_or_verify_rolls_back_file_and_registration(self):
        for mode in ('first-verify', 'update-verify', 'update-readback', 'strip-state'):
            with self.subTest(mode=mode):
                if mode == 'first-verify':
                    self.assertFalse((self.root / 'os/state').exists())
                else:
                    self.install()
                    self.body.write_text('读者：AI。' + mode + ' 耳机资料（虚构）。\n')
                before = self.target.read_bytes()
                records = {p.relative_to(self.root).as_posix(): p.read_bytes()
                           for p in (self.root / 'os/state').rglob('*.json')}
                script = """
import sys
sys.path.insert(0, 'os/bin')
import managed_settings as m
from pathlib import Path
mode = sys.argv[1]
if mode.endswith('verify'):
    m.verify = lambda *a, **k: {'status': 'FALLBACK', 'reason': '模拟写后核验失败'}
elif mode == 'update-readback':
    original_read = m._read
    calls = [False]
    def broken_read(path):
        data = original_read(path)
        if Path(path).name == 'AGENTS.md' and b'update-readback' in data and not calls[0]:
            calls[0] = True
            return b'simulated incomplete read'
        return data
    m._read = broken_read
else:
    original_save = m._save
    def broken_save(path, data):
        original_save(path, data)
        raise ValueError('模拟剥离后登记核验失败')
    m._save = broken_save
try:
    (m.strip if mode == 'strip-state' else m.update)('AGENTS.md', authorize=True)
except ValueError as exc:
    assert '已从本次备份自动还原' in str(exc), str(exc)
else:
    raise AssertionError('必须失败')
"""
                result = subprocess.run([sys.executable, '-B', '-c', script, mode], cwd=self.root,
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(before, self.target.read_bytes())
                after = {p.relative_to(self.root).as_posix(): p.read_bytes()
                         for p in (self.root / 'os/state').rglob('*.json')}
                self.assertEqual(records, after)

    def test_status_integrates_current_sources(self):
        self.install()
        command = [sys.executable, '-B', '-c', 'import managed_settings as m,json; print(json.dumps(m.status()))']
        import os
        env = dict(os.environ, PYTHONPATH=str(self.root / 'os/bin'))
        def status():
            output = subprocess.run(command, cwd=self.root, env=env, capture_output=True, text=True, check=True)
            return json.loads(output.stdout)
        result = status()
        self.assertEqual(result['status'], 'VERIFIED')
        self.assertEqual(result['scope'], 'local-file-only')
        self.assertEqual(result['cloud_status'], '待验证')
        self.red.write_text('读者：AI。新版红线待重贴。')
        self.assertEqual(status()['status'], 'FALLBACK')


if __name__ == '__main__':
    unittest.main(verbosity=2)
