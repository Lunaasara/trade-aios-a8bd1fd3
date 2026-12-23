#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""标准库跨平台分支回归；Windows 真机流程另见 windows_smoke.py。"""
import ast
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch
sys.dont_write_bytecode = True
BIN = Path(__file__).resolve().parents[1] / 'engine/bin'
sys.path.insert(0, str(BIN))
import platform_compat as compat
import managed_settings
import customer


class WindowsCompatibility(unittest.TestCase):
    def test_windows_lock_real_byte_and_unlock(self):
        calls=[]
        fake=types.SimpleNamespace(LK_NBLCK=2,LK_UNLCK=0,
                                   locking=lambda fd,mode,n:calls.append((mode,n)))
        with tempfile.TemporaryFile('w+b') as stream:
            with patch.object(compat, 'os', types.SimpleNamespace(name='nt')), patch.dict(sys.modules, msvcrt=fake):
                compat.lock_stream(stream)
                compat.lock_stream(stream, unlock=True)
            stream.seek(0)
            self.assertEqual(stream.read(),b'\0')
        self.assertEqual(calls,[(2,1),(0,1)])

    def test_windows_lock_contention_does_not_proceed(self):
        def busy(*args):raise OSError('busy')
        fake=types.SimpleNamespace(LK_NBLCK=2,LK_UNLCK=0,locking=busy)
        with tempfile.TemporaryFile('w+b') as stream:
            with patch.object(compat,'os',types.SimpleNamespace(name='nt')), patch.dict(sys.modules,msvcrt=fake), patch.object(compat.time,'monotonic',side_effect=[0,61]):
                with self.assertRaisesRegex(ValueError,'另一项操作'):
                    compat.lock_stream(stream)

    def test_native_lock_serializes_processes(self):
        with tempfile.TemporaryDirectory(prefix='兼容 锁 ') as folder:
            code = '''import sys,time\nfrom pathlib import Path\nsys.path.insert(0,sys.argv[1])\nfrom platform_compat import file_lock\np=Path(sys.argv[2])\nfor i in range(10):\n with file_lock(p/'task.lock'):\n  n=int((p/'count').read_text(encoding='utf-8'))\n  time.sleep(.003)\n  (p/'count').write_text(str(n+1),encoding='utf-8')\n'''
            p=Path(folder).resolve();folder=str(p);(p/'count').write_text('0',encoding='utf-8')
            workers=[subprocess.Popen([sys.executable,'-B','-c',code,str(BIN),folder],stdout=subprocess.PIPE,stderr=subprocess.PIPE) for _ in range(3)]
            results=[(worker,worker.communicate(timeout=30)) for worker in workers]
            for worker,(out,err) in results:
                self.assertEqual(worker.returncode,0,err.decode('utf-8'))
            self.assertEqual((p/'count').read_text(encoding='utf-8'),'30')

    def test_busy_replace_keeps_original_and_candidate(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder);old=p/'old';new=p/'new'
            old.write_bytes(b'original');new.write_bytes(b'candidate')
            with patch.object(compat.os,'replace',side_effect=PermissionError('busy')):
                with self.assertRaisesRegex(ValueError,'待写入文件保留'):
                    compat.replace_file(new,old)
            self.assertEqual(old.read_bytes(),b'original');self.assertEqual(new.read_bytes(),b'candidate')

    def test_customer_busy_replace_preserves_candidate(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'客户.md';p.write_text('原件',encoding='utf-8')
            with patch.object(compat.os,'replace',side_effect=PermissionError('busy')):
                with self.assertRaisesRegex(ValueError,'关闭'):
                    customer.atomic_write(p,'待写内容')
            self.assertEqual(p.read_text(encoding='utf-8'),'原件')
            candidates=list(p.parent.glob('.客户.md-*'))
            self.assertEqual(len(candidates),1)
            self.assertEqual(candidates[0].read_text(encoding='utf-8'),'待写内容')

    def test_managed_settings_without_fchmod_and_nofollow(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder).resolve();p=root/'AGENTS.md';p.write_bytes(b'original')
            fake_os=types.SimpleNamespace(**{k:getattr(os,k) for k in dir(os) if k not in ('O_NOFOLLOW','fchmod')})
            fake_os.name='nt'
            with patch.object(managed_settings,'ROOT',root), patch.object(compat,'os',fake_os), patch.object(managed_settings,'os',fake_os):
                managed_settings._replace_bytes(p,'中文设置'.encode('utf-8'))
                self.assertEqual(managed_settings._read(p),'中文设置'.encode('utf-8'))

    def test_reparse_directory_rejected(self):
        import stat
        fake=types.SimpleNamespace(st_mode=stat.S_IFDIR,st_file_attributes=0x400)
        with patch.object(Path,'lstat',return_value=fake):
            self.assertTrue(compat.linklike(Path('junction')))

    def test_windows_private_mode_does_not_claim_acl(self):
        fake=types.SimpleNamespace(name='nt',chmod=lambda *a:self.fail('Windows chmod is not a privacy ACL'))
        with patch.object(compat,'os',fake):compat.private_mode('unused',0o600)

    def test_utf8_pipe_configuration(self):
        raw=io.BytesIO();stream=io.TextIOWrapper(raw,encoding='ascii')
        fake_sys=types.SimpleNamespace(stdout=stream,stderr=stream)
        with patch.object(compat,'os',types.SimpleNamespace(name='nt')), patch.object(compat,'sys',fake_sys):
            compat.configure_output();stream.write('中文路径');stream.flush()
        self.assertEqual(raw.getvalue().decode('utf-8'),'中文路径')

    def test_backlog_skips_damaged_old_records(self):
        import muse_common
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder).resolve()
            base=root/'os/inbox/pending'
            for name,body in [('bad','{'),('not-object','[]'),('good','{"unit":"trade","status":"pending"}')]:
                p=base/name/'meta.json';p.parent.mkdir(parents=True);p.write_text(body,encoding='utf-8')
            with patch.object(muse_common,'ROOT',root), patch.object(muse_common,'unit_dir',return_value=root/'trade'):
                data=muse_common.backlog()
            self.assertEqual(data['count'],1)
            self.assertEqual(set(data['damaged_records']),{'bad','not-object'})

    def test_runtime_text_io_has_explicit_encoding(self):
        for path in BIN.glob('*.py'):
            tree=ast.parse(path.read_text(encoding='utf-8'))
            for node in ast.walk(tree):
                if not isinstance(node,ast.Call) or not isinstance(node.func,ast.Attribute):continue
                if node.func.attr not in ('read_text','write_text'):continue
                self.assertTrue(any(k.arg=='encoding' for k in node.keywords),f'{path.name}:{node.lineno} 未指定文本编码')

if __name__=='__main__':unittest.main(verbosity=2)
