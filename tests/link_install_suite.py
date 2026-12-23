#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。离线验证 install.sh：从链接直接装到本机，不留下安装包。"""
import json, os, subprocess, sys, tarfile, tempfile, unittest
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(sys.platform == 'darwin', 'install.sh 目前只支持 Mac')
class LinkInstallTests(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory(prefix='链接 安装-'); base = Path(self.box.name).resolve()
        self.home = base / 'home'; self.tmp = base / 'tmp'; self.home.mkdir(); self.tmp.mkdir()
        self.pack = base / 'site/demo/kit/tar.gz/refs/heads/main'; self.pack.parent.mkdir(parents=True)
        self.env = {**os.environ, 'HOME': str(self.home), 'TMPDIR': str(self.tmp), 'TRADE_OS_SOURCE': (base / 'site').as_uri()}

    def tearDown(self): self.box.cleanup()

    def bundle(self):
        skip = {'.git', '.tmp-test', '__pycache__', '.DS_Store'}
        with tarfile.open(self.pack, 'w:gz') as tar:
            tar.add(ROOT, 'kit-main', filter=lambda i: None if skip & set(Path(i.name).parts) else i)

    def run_it(self, *args, text=''):
        script = (ROOT / 'install.sh').read_text(encoding='utf-8')
        return subprocess.run(['sh', '-c', script, 'trade', *args], env=self.env, input=text, capture_output=True, text=True, encoding='utf-8')

    def clean(self): self.assertEqual([p.name for p in self.tmp.iterdir() if p.name.startswith('trade-os-install')], [])

    def test_link_install_leaves_no_package(self):
        self.bundle()
        r = self.run_it('demo/kit', '--simple', '--no-open', text='小林\n蓝牙耳机（虚构）\n欧洲\nmuse\n')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.clean()
        inst = self.home / 'my-trade-os'
        self.assertEqual(json.loads((inst / 'os/state/SYNC-STATUS.json').read_text(encoding='utf-8'))['authority'], 'local')
        self.assertTrue((inst / '收件.command').is_file())
        for left in ('install', 'engine', 'install.sh', '安装-Mac.command'): self.assertFalse((inst / left).exists(), left)

    def test_bad_link_is_plain_and_clean(self):
        r = self.run_it('demo/closed', '--simple')
        self.assertNotEqual(r.returncode, 0); self.assertIn('链接打不开', r.stderr); self.clean()
        self.assertFalse((self.home / 'my-trade-os').exists())

    def test_incomplete_or_unsafe_command_refused(self):
        for args in ([], ['kit'], ['../x/y'], ['a/b/c'], ['a/b;id'], ['/a']):
            r = self.run_it(*args); self.assertNotEqual(r.returncode, 0, args); self.assertIn('安装命令不完整', r.stderr)
        self.clean()

    def test_damaged_download_refused(self):
        self.pack.write_bytes(b'not a tarball')
        r = self.run_it('demo/kit', '--simple'); self.assertNotEqual(r.returncode, 0); self.assertIn('下载不完整', r.stderr); self.clean()


if __name__ == '__main__': unittest.main()
