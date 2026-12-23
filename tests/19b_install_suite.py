#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。19b 安装回归；只在临时目录离线执行，不启用定时、不读取凭证。"""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1', GITHUB_TOKEN='')
spec = importlib.util.spec_from_file_location('setup19b', ROOT / 'install/setup.py')
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class InstallFixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='19b 安装 ')
        cls.work = Path(cls.temp.name).resolve()
        cls.local, cls.cloud = cls.work / 'local', cls.work / 'cloud'
        for target, role in ((cls.local, 'local'), (cls.cloud, 'cloud-only')):
            answers = cls.work / (target.name + '.json')
            answers.write_text(json.dumps(dict(owner='虚构用户', role='外贸业务', industry='蓝牙耳机（虚构）',
                              engines='muse', muse_role=role, schedules='否'), ensure_ascii=False), encoding='utf-8')
            result = cls.command(ROOT / 'install/setup.py', '--target', target, '--answers', answers)
            if result.returncode:
                raise RuntimeError(result.stdout + result.stderr)
        cls.data = setup.ask(raw_answers=json.loads((cls.local / 'os/answers.json').read_text(encoding='utf-8')))

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    @staticmethod
    def command(script, *args, env=None, input=None):
        return subprocess.run([sys.executable, '-B', str(script), *map(str, args)], input=input,
                              text=True, encoding='utf-8', capture_output=True, env=env or ENV, timeout=240)

    def test_timezone_without_database(self):
        with patch('zoneinfo.ZoneInfo', side_effect=KeyError('no timezone database')):
            self.assertEqual(setup._check('timezone', 'Asia/Shanghai', {})[1], None)
            self.assertEqual(setup._timezone('Asia/Shanghai').utcoffset(None).total_seconds(), 8 * 3600)
            error = setup._check('timezone', 'Europe/Lisbon', {})[1]
            self.assertIn('tzdata', error)
            self.assertIn('+08:00', error)

    def test_simple_output_and_repeat(self):
        target = self.work / '简洁 新装'
        result = self.command(ROOT / 'install/setup.py', '--simple', '--no-open', '--target', target,
                              input='虚构用户\n蓝牙耳机（虚构）\n欧洲\nmuse\n')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn('  写入 ', result.stdout)
        self.assertNotIn('Muse 打开 Muse', result.stdout)
        self.assertIn('开始上手', result.stdout)
        self.assertIn('写入', (target / 'os/state/install.log').read_text(encoding='utf-8'))
        self.assertFalse((target / '.trade-os-installing.json').exists())
        before = (target / 'os/answers.json').read_bytes()
        again = self.command(ROOT / 'install/setup.py', '--simple', '--target', target)
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertIn('已经装好了', again.stdout)
        self.assertEqual(before, (target / 'os/answers.json').read_bytes())

    def test_simple_resume_preserves_owner_file(self):
        target = self.work / '中断 续装'
        def broken(data, target, writer, *args):
            writer.text(target / 'os/kernel/trade-rules.md', '安装中断前生成\n')
            raise RuntimeError('模拟断电')
        with patch.object(setup, 'ask_simple', return_value=self.data), patch.object(setup, '_install', side_effect=broken), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                setup.main(['--simple', '--no-open', '--target', str(target)])
        self.assertTrue((target / '.trade-os-installing.json').exists())
        owned = target / 'os/kernel/trade-rules.md'
        owned.write_text('主人亲自改过，必须保留\n', encoding='utf-8')
        with contextlib.redirect_stdout(io.StringIO()):
            code = setup.main(['--simple', '--no-open', '--target', str(target)])
        self.assertEqual(code, 0)
        self.assertEqual(owned.read_text(encoding='utf-8'), '主人亲自改过，必须保留\n')
        self.assertTrue(owned.with_name(owned.name + '.new').exists())
        self.assertFalse((target / '.trade-os-installing.json').exists())

    def test_resume_recovers_half_written_registers(self):
        target = self.work / '半写 登记恢复'
        shutil.copytree(self.local, target, symlinks=True)
        marker = dict(installer='trade-os-simple-v1', target=str(target), answers=self.data)
        (target / '.trade-os-installing.json').write_text(json.dumps(marker, ensure_ascii=False), encoding='utf-8')
        for relative in ('os/.installed-hashes.json', 'os/state/install-baseline.json', 'os/answers.json'):
            (target / relative).write_text('{', encoding='utf-8')
        owned = target / 'os/kernel/trade-rules.md'
        owned.write_text('主人改稿不能被损坏登记覆盖', encoding='utf-8')
        result = self.command(ROOT / 'install/setup.py', '--simple', '--no-open', '--target', target)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(owned.read_text(encoding='utf-8'), '主人改稿不能被损坏登记覆盖')
        backups = list((target / 'os/state/install-recovery').glob('*.broken'))
        self.assertEqual(len(backups), 3)
        self.assertTrue(all(path.read_bytes() == b'{' for path in backups))
        again = self.command(ROOT / 'install/setup.py', '--simple', '--no-open', '--target', target)
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)

    def test_real_process_kill_before_atomic_register_commit(self):
        target = self.work / '强杀 原子续装'
        ready = self.work / '强杀就绪'
        script = ("import importlib.util, os, time\nfrom pathlib import Path\n"
                  + "spec=importlib.util.spec_from_file_location('installer', " + repr(str(ROOT / 'install/setup.py')) + ")\n"
                  + "module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)\n"
                  + "replace=os.replace\n"
                  + "def pause(source, destination):\n"
                  + "    if str(destination).replace('\\\\', '/').endswith('/os/.installed-hashes.json'):\n"
                  + "        Path(" + repr(str(ready)) + ").write_text('ready', encoding='utf-8')\n"
                  + "        while True: time.sleep(0.1)\n"
                  + "    return replace(source,destination)\n"
                  + "os.replace=pause\n"
                  + "module.main(['--simple','--no-open','--target'," + repr(str(target)) + "])\n")
        process = subprocess.Popen([sys.executable, '-B', '-c', script], stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV)
        try:
            process.stdin.write('虚构用户\n蓝牙耳机（虚构）\n欧洲\nmuse\n'.encode('utf-8'))
            process.stdin.close()
            deadline = time.monotonic() + 60
            while not ready.exists() and process.poll() is None and time.monotonic() < deadline:
                time.sleep(0.05)
            self.assertTrue(ready.exists(), '子进程未到达原子提交边界：' + (process.stderr.read().decode('utf-8', errors='replace') if process.poll() is not None else '等待超时'))
            process.kill()
            process.wait(timeout=10)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=10)
            process.stdout.close()
            process.stderr.close()
        self.assertTrue((target / '.trade-os-installing.json').is_file())
        ledger = target / 'os/.installed-hashes.json'
        if ledger.exists():
            json.loads(ledger.read_text(encoding='utf-8'))
        owned = target / 'os/kernel/trade-rules.md'
        owned.write_text('强杀后主人补的说明', encoding='utf-8')
        result = self.command(ROOT / 'install/setup.py', '--simple', '--no-open', '--target', target)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(owned.read_text(encoding='utf-8'), '强杀后主人补的说明')
        self.assertFalse((target / '.trade-os-installing.json').exists())

    def test_output_works_with_legacy_encoding(self):
        target = self.work / 'ascii-output'
        result = self.command(ROOT / 'install/setup.py', '--simple', '--no-open', '--target', target,
                              input='fictional\nheadphones\nEurope\nmuse\n',
                              env=dict(ENV, PYTHONIOENCODING='ascii', PYTHONUTF8='0'))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('装好了', result.stdout)

    def test_simple_rejects_unowned_existing_directory(self):
        target = self.work / '主人文件夹'
        target.mkdir()
        owned = target / '笔记.md'
        owned.write_text('主人原件', encoding='utf-8')
        result = self.command(ROOT / 'install/setup.py', '--simple', '--target', target)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(target.iterdir()), [owned])
        self.assertEqual(owned.read_text(encoding='utf-8'), '主人原件')

    def test_symlink_denied_copy_upgrade_and_check(self):
        hook = self.work / 'no_symlink'
        hook.mkdir()
        (hook / 'sitecustomize.py').write_text('from pathlib import Path\ndef denied(*a, **k):\n    raise OSError("simulated Windows link privilege")\nPath.symlink_to = denied\n', encoding='utf-8')
        env = dict(ENV, PYTHONPATH=str(hook))
        target = self.work / '复制 模式'
        result = self.command(ROOT / 'install/setup.py', '--answers', self.work / 'local.json', '--target', target, env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        state = json.loads((target / 'os/state/skills-manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(state['mode'], 'copy')
        for rel in ('os/skills/shared', '.claude/skills', '.agents/skills', '.gemini/skills', '.claude/skills/shared'):
            self.assertTrue((target / rel).is_dir(), rel)
            self.assertFalse((target / rel).is_symlink(), rel)
        upgraded = self.command(ROOT / 'install/setup.py', '--upgrade', '--target', target, env=env)
        self.assertEqual(upgraded.returncode, 0, upgraded.stdout + upgraded.stderr)
        checked = self.command(target / 'os/bin/sync_engines.py', 'check', env=env)
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
        checked = self.command(target / 'os/tests/selfcheck.py', env=env)
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
        alias_file = next(p for p in (target / '.claude/skills/shared').rglob('*') if p.is_file())
        alias_file.write_text('主人改稿', encoding='utf-8')
        rejected = self.command(target / 'os/bin/sync_engines.py', 'skills', env=env)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertEqual(alias_file.read_text(encoding='utf-8'), '主人改稿')

    def test_fresh_install_adopt(self):
        target = self.work / '接回 本地'
        shutil.copytree(self.local, target, symlinks=True)
        result = self.command(target / 'os/bin/muse_bridge.py', 'adopt', '--source', self.cloud)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads((target / 'os/state/SYNC-STATUS.json').read_text(encoding='utf-8'))['authority'], 'local')
        self.assertEqual((target / 'os/memory/profile.md').read_bytes(), (self.cloud / 'os/memory/profile.md').read_bytes())

    def test_adopt_owner_edit_still_conflicts(self):
        target = self.work / '接回 保留修改'
        shutil.copytree(self.local, target, symlinks=True)
        owned = target / 'os/muse/export/memory.md'
        owned.write_text('主人亲自改过，不能被安装基线认领', encoding='utf-8')
        result = self.command(target / 'os/bin/muse_bridge.py', 'adopt', '--source', self.cloud)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('冲突', result.stderr)
        self.assertEqual(owned.read_text(encoding='utf-8'), '主人亲自改过，不能被安装基线认领')


if __name__ == '__main__':
    unittest.main(verbosity=2)
