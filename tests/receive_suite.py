#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。0.4.1 本地收件离线回归；所有资料虚构，凭证/通知/launchd 均为假对象。"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import select
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1', GITHUB_TOKEN='')


def install(path, answers=None, extra=(), input=None):
    args = [sys.executable, '-B', str(ROOT / 'install/setup.py'), '--target', str(path)]
    if answers is not None:
        ap = path.parent / (path.name + '.json')
        ap.write_text(json.dumps(answers, ensure_ascii=False), encoding="utf-8")
        args += ['--answers', str(ap)]
    return subprocess.run(args + list(extra), input=input, capture_output=True, text=True, env=ENV, timeout=240)


class ReceiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='receive-suite-')
        cls.work = Path(cls.temp.name).resolve()
        cls.seed = cls.work / 'seed'
        cls.answers = dict(owner='虚构用户', role='外贸业务', industry='蓝牙耳机（虚构）',
                           main_products='蓝牙耳机（虚构）', engines='muse', muse_role='auto', schedules='否')
        result = install(cls.seed, cls.answers)
        if result.returncode: raise RuntimeError(result.stdout + result.stderr)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        self.home = self.work / self._testMethodName
        self.home.mkdir()
        self.root = self.home / '本地 空格'
        shutil.copytree(self.seed, self.root, symlinks=True)

    def run_tool(self, name, *args, input=None):
        return subprocess.run([sys.executable, '-B', str(self.root / 'os/bin' / (name + '.py')), *map(str, args)],
                              input=input, capture_output=True, text=True, env=ENV, timeout=120, cwd=self.root)

    def code(self, body):
        script = "import sys; sys.path.insert(0, " + repr(str(self.root / 'os/bin')) + ")\n" + body
        result = subprocess.run([sys.executable, '-B', '-c', script], capture_output=True, text=True, env=ENV, timeout=120, cwd=self.root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def put(self, name='蓝牙耳机.md', body='蓝牙耳机沟通小结（虚构）。', aged=True):
        p = self.root / 'Muse交件' / name
        p.write_bytes(body.encode() if isinstance(body, str) else body)
        if aged: os.utime(p, (time.time() - 10, time.time() - 10))
        return p

    def rows(self):
        return [json.loads(p.read_text(encoding='utf-8')) for p in sorted((self.root / 'os/inbox/pending').glob('*/meta.json'))]

    def collect(self):
        return self.run_tool('receive', 'collect')

    def terminal(self, text):
        if os.name == 'nt': self.skipTest('Windows 无 POSIX 伪终端；真实子进程覆盖见 windows_smoke.py')
        import pty
        master, slave = pty.openpty()
        proc = subprocess.Popen([sys.executable, '-B', str(self.root / 'os/bin/receive.py')], stdin=slave,
                                stdout=slave, stderr=slave, env=ENV, cwd=self.root, close_fds=True)
        os.close(slave)
        output = bytearray()
        try:
            os.write(master, text.encode())
            end = time.monotonic() + 30
            while time.monotonic() < end:
                ready, _, _ = select.select([master], [], [], 0.1)
                if ready:
                    try: data = os.read(master, 65536)
                    except OSError: break
                    if not data: break
                    output.extend(data)
                if proc.poll() is not None and not ready: break
            # PTY 的 EIO/EOF 可以先于 waitpid 通知；等候进程收尾，不把这一竞争误报超时。
            if proc.poll() is None:
                try: proc.wait(timeout=max(1, end - time.monotonic()))
                except subprocess.TimeoutExpired:
                    proc.kill(); proc.wait()
                    self.fail('伪终端超时：' + output.decode(errors='replace'))
            self.assertEqual(proc.wait(), 0, output.decode(errors='replace'))
            return output.decode(errors='replace')
        finally:
            if proc.poll() is None: proc.kill(); proc.wait()
            os.close(master)

    def test_archive_recovers_missing_metadata_and_payload(self):
        self.put();self.assertEqual(self.collect().returncode,0)
        row=self.rows()[0];folder=self.root/'os/inbox/pending'/row['id']
        (folder/'meta.json').unlink();(folder/row['payload']).unlink()
        self.assertEqual(self.collect().returncode,0)
        self.assertEqual(self.rows(),[row]);self.assertEqual((folder/row['payload']).read_text(encoding='utf-8'),'蓝牙耳机沟通小结（虚构）。')
        self.assertTrue(list((self.root/'Muse交件/已收').rglob('蓝牙耳机.md')))
        self.assertEqual(len(list((self.root/'os/inbox/receipts').glob('*.json'))),0)

    def test_archive_recovery_keeps_accepted_status(self):
        self.put(body='---\ncategory: 报告\n---\n蓝牙耳机（虚构）');self.collect();self.terminal('1\n\n')
        row=self.rows()[0];self.assertEqual(row['status'],'accepted')
        (self.root/'os/inbox/pending'/row['id']/'meta.json').unlink()
        self.assertEqual(self.collect().returncode,0);self.assertEqual(self.rows(),[row])
        self.assertEqual(len(list((self.root/'trade/outputs').glob('蓝牙耳机*.md'))),1)
        # 入库后本人可以正常编辑成果；历史回执记录原始指纹，不强制永久冻结正文。
        (self.root/row['target']).write_text('本人修订后的蓝牙耳机报告（虚构）', encoding="utf-8")
        self.assertEqual(self.collect().returncode,0)

    def test_archive_recovery_keeps_processing_target(self):
        self.put(body='---\ncategory: 报告\n---\n蓝牙耳机（虚构）');self.collect()
        self.code("import receive\np,d=receive.records()[0]\nd.update(status='processing',target='trade/outputs/固定.md',requested_target='trade/outputs/固定.md',processing_time='20261223T000000Z')\nreceive.save_item(p/'meta.json',d)\n(p/'meta.json').unlink()\n")
        self.assertEqual(self.collect().returncode,0)
        self.assertEqual(self.rows()[0]['status'],'processing');self.assertEqual(self.rows()[0]['target'],'trade/outputs/固定.md')
        self.terminal('1\n\n');self.assertEqual(self.rows()[0]['status'],'accepted')
        self.assertTrue((self.root/'trade/outputs/固定.md').is_file())

    def test_accepted_owner_moves_deletes_files_receipt_completes(self):
        self.put(body='---\ncategory: 报告\n---\n蓝牙耳机（虚构）');self.collect();self.terminal('1\n\n')
        row=self.rows()[0];target=self.root/row['target']
        moved=target.with_name('主人改名.md');target.rename(moved)
        self.assertEqual(self.collect().returncode,0)
        replay=self.run_tool('inbox','accept',row['id'],'--to',row['target'])
        self.assertEqual(replay.returncode,0,replay.stdout+replay.stderr)
        self.assertFalse(target.exists());self.assertTrue(moved.exists())
        moved.unlink()
        payload=self.root/'os/inbox/pending'/row['id']/row['payload'];payload.unlink()
        self.assertEqual(self.collect().returncode,0)
        self.code("import receive\nassert not receive.health_status()['issues']\nassert not receive.records(True)\n")
        self.assertFalse(target.exists());self.assertFalse(payload.exists())
        # 模拟最终 meta 落盘前中断；回执已经存在，旧副本和目标都可不存在。
        folder=self.root/'os/inbox/pending'/row['id']
        row['status']='processing';(folder/'meta.json').write_text(json.dumps(row,ensure_ascii=False),encoding='utf-8')
        replay=self.run_tool('inbox','accept',row['id'],'--to',row['target'])
        self.assertEqual(replay.returncode,0,replay.stdout+replay.stderr)
        self.assertEqual(self.rows()[0]['status'],'accepted')
        self.assertFalse(target.exists());self.assertFalse(payload.exists())
        changed=self.run_tool('inbox','accept',row['id'],'--to','trade/outputs/另一个目标.md')
        self.assertNotEqual(changed.returncode,0);self.assertIn('目标不得改变',changed.stdout+changed.stderr)
        self.assertFalse((self.root/'trade/outputs/另一个目标.md').exists())
        (self.root/'os/inbox/receipts'/(row['id']+'.json')).unlink()
        self.put('新件.md','另一个新报告（虚构）')
        self.assertNotEqual(self.collect().returncode,0)
        self.assertTrue(any(r['original_name']=='新件.md' for r in self.rows()))

    def test_corrupt_old_records_and_unknown_archives_do_not_block_new(self):
        self.put();self.collect();row=self.rows()[0]
        folder=self.root/'os/inbox/pending'/row['id']
        (folder/'meta.json').write_text('{broken', encoding='utf-8')
        unknown=self.root/'Muse交件/已收/陌生文件夹';unknown.mkdir()
        half=self.root/'Muse交件/已收/half-written';half.mkdir();(half/'收件登记.json').write_text('{', encoding='utf-8')
        self.put('新件.md','坏旧件仍在时的新报告（虚构）')
        result=self.collect();self.assertNotEqual(result.returncode,0)
        self.assertIn('已跳过，新交件继续收',result.stdout)
        self.assertIn('新收到 1 件',result.stdout)
        self.assertTrue(any(json.loads(p.read_text(encoding='utf-8')).get('original_name')=='新件.md'
                            for p in (self.root/'os/inbox/pending').glob('*/meta.json') if p.parent!=folder))
        self.assertEqual((folder/'meta.json').read_text(encoding='utf-8'),'{broken')

    def test_system_files_silently_ignored(self):
        for name in ('.DS_Store','desktop.ini','Thumbs.db','._report.md','~$report.docx'): self.put(name)
        result=self.collect();self.assertEqual(result.returncode,0);self.assertEqual(result.stdout,'')
        self.assertEqual(self.rows(),[])

    def test_duplicates_explain_accepted_and_reopen_rejected(self):
        self.put();self.collect();self.terminal('2\n\n')
        old=self.rows()[0];self.put('重新交件.md')
        result=self.collect();self.assertEqual(result.returncode,0);self.assertIn('之前已不收',result.stdout)
        rows=self.rows();self.assertEqual(len(rows),2)
        new=next(r for r in rows if r['status']=='pending');self.assertNotEqual(old['id'],new['id'])
        self.terminal('1\n\n\n');self.assertEqual(next(r for r in self.rows() if r['id']==new['id'])['status'],'accepted')
        self.put('再次交件.md');result=self.collect()
        self.assertEqual(result.returncode,0);self.assertIn('之前已收',result.stdout)
        self.assertEqual(len(self.rows()),2)

    def test_default_report_success_and_empty_ui_are_human(self):
        self.put();self.collect();output=self.terminal('1\n\n\n')
        self.assertIn('已收进：trade/outputs/',output);self.assertNotIn('"action":',output)
        self.assertEqual(self.rows()[0]['category'],'报告')
        self.assertIn('没有新的交件',self.terminal(''))

    def test_receive_confirmation_bound_to_item_and_target(self):
        self.put(body='---\ncategory: 报告\n---\n蓝牙耳机（虚构）');self.collect();row=self.rows()[0]
        table=self.root/'os/state/主表.md';original=table.read_text(encoding='utf-8')
        def run(line,target='trade/outputs/确认.md'):
            table.write_text(original+'\n'+line+'\n', encoding='utf-8')
            return self.run_tool('inbox','accept',row['id'],'--to',target,'--decision','decision-test')
        legacy=f"- decision-test | owner-confirmed | scope:accept | sha256:{row['sha256']}"
        self.assertNotEqual(run(legacy).returncode,0)
        wrong=legacy+f" | item:other | target:trade/outputs/确认.md | 确认方式 receive-tool"
        self.assertNotEqual(run(wrong).returncode,0)
        valid=legacy+f" | item:{row['id']} | target:trade/outputs/确认.md | 确认方式 receive-tool"
        self.assertNotEqual(run(valid,'trade/outputs/别处.md').returncode,0)
        occupied=self.root/'trade/outputs/确认.md';occupied.write_text('主人已有内容（虚构）',encoding='utf-8')
        self.assertNotEqual(run(valid).returncode,0)
        self.assertEqual(occupied.read_text(encoding='utf-8'),'主人已有内容（虚构）')
        self.assertFalse((self.root/'trade/outputs/确认-1.md').exists())
        occupied.unlink()
        self.assertEqual(run(valid).returncode,0)

    def test_all_channel_categories_require_confirmation_and_protect_system(self):
        for source in ('muse','grok'):
            for category in ('报告','交付物','心跳'):
                result=self.run_tool('inbox','add','--source',source,'--text',category+'蓝牙耳机（虚构）')
                self.assertEqual(result.returncode,0)
                row=self.rows()[-1];folder=self.root/'os/inbox/pending'/row['id']
                row.update(category=category,requires_owner_confirmation=False)
                (folder/'meta.json').write_text(json.dumps(row,ensure_ascii=False), encoding='utf-8')
                result=self.run_tool('inbox','accept',row['id'],'--to','trade/outputs/'+row['id']+'.md')
                self.assertNotEqual(result.returncode,0);self.assertIn('主表主人确认',result.stdout+result.stderr)
                table=self.root/'os/state/主表.md'
                with table.open('a',encoding='utf-8') as handle: handle.write(f"\n- allow-{row['id']} | owner-confirmed | scope:accept | sha256:{row['sha256']}\n")
                for section in ('bin','kernel','skills','tests','config'):
                    target='os/'+section+'/forbidden-'+row['id']+'.md'
                    result=self.run_tool('inbox','accept',row['id'],'--to',target,'--decision','allow-'+row['id'])
                    self.assertNotEqual(result.returncode,0);self.assertFalse((self.root/target).exists())
                result=self.run_tool('inbox','accept',row['id'],'--to','trade/outputs/'+row['id']+'.md','--decision','allow-'+row['id'])
                self.assertEqual(result.returncode,0,result.stdout+result.stderr)

    def test_delegation_not_in_receive_queue(self):
        self.code("import receive\nfolder=receive.PENDING/'delegate-test';folder.mkdir(parents=True)\nreceive.save_json(folder/'meta.json',{'id':'delegate-test','type':'delegation','status':'pending'})\nassert receive.records(True)==[]\n")
        self.assertIn('没有新的交件',self.terminal(''))

    def test_archive_recovery_does_not_overwrite_tampered_copy(self):
        self.put();self.collect();row=self.rows()[0];folder=self.root/'os/inbox/pending'/row['id']
        (folder/'meta.json').unlink();(folder/row['payload']).write_text('变化', encoding="utf-8")
        self.assertNotEqual(self.collect().returncode,0)
        self.assertEqual((folder/row['payload']).read_text(encoding='utf-8'),'变化');self.assertFalse((folder/'meta.json').exists())
        self.code("import receive\nassert receive.health_status()['issues']\n")

    def test_auto_and_explicit_roles(self):
        self.assertEqual(json.loads((self.root/'os/state/SYNC-STATUS.json').read_text(encoding='utf-8'))['authority'], 'local')
        for engines, role, channel, expected in [('codex,muse','auto','none','local'), ('muse','local','none','local'),
                ('muse','cloud-copy','folder','cloud-copy'), ('muse','cloud-only','none','cloud-trial')]:
            with self.subTest(role=role):
                path = self.home / ('role-' + role)
                result = install(path, dict(self.answers, engines=engines, muse_role=role, muse_channel=channel))
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(json.loads((path/'os/state/SYNC-STATUS.json').read_text(encoding='utf-8'))['authority'], expected)

    def test_upgrade_preserves_old_auto_authority_and_launchers(self):
        state = self.root/'os/state/SYNC-STATUS.json';data=json.loads(state.read_text(encoding='utf-8'));data['authority']='cloud-trial';state.write_text(json.dumps(data), encoding="utf-8")
        command = self.root/'收件.command';command.write_text('#!/bin/sh\necho owner-custom\n', encoding="utf-8")
        (self.root/'收件.bat').unlink()
        result=install(self.root, extra=['--upgrade'])
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertEqual(json.loads(state.read_text(encoding='utf-8'))['authority'],'cloud-trial')
        self.assertIn('adopt',result.stdout)
        self.assertEqual(command.read_text(encoding='utf-8'),'#!/bin/sh\necho owner-custom\n')
        self.assertTrue((self.root/'收件.bat').is_file())
        self.assertTrue((self.root/'收件.command.new').is_file())

    def test_real_040_upgrade_auto_preserved(self):
        if not (ROOT/'.git').exists(): self.skipTest('ZIP 不含 .git，跳过历史提交升级；当前版本升级另有用例')
        check=subprocess.run(['git','cat-file','-e','0b890c6^{commit}'],cwd=ROOT,capture_output=True)
        if check.returncode: self.skipTest('当前 Git 副本没有 0.4.0 历史提交，跳过历史升级')
        baseline=self.home/'baseline';baseline.mkdir()
        archive=subprocess.run(['git','archive','0b890c6'],cwd=ROOT,capture_output=True,check=True)
        subprocess.run(['tar','-xf','-','-C',str(baseline)],input=archive.stdout,check=True)
        target=self.home/'旧实例';ap=self.home/'old.json';ap.write_text(json.dumps(self.answers), encoding="utf-8")
        result=subprocess.run([sys.executable,'-B',str(baseline/'install/setup.py'),'--target',str(target),'--answers',str(ap)],capture_output=True,text=True,env=ENV,timeout=240)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        before=(target/'os/state/SYNC-STATUS.json').read_bytes()
        self.assertEqual(json.loads(before)['authority'],'cloud-trial')
        result=install(target,extra=['--upgrade']);self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertEqual((target/'os/state/SYNC-STATUS.json').read_bytes(),before)
        self.assertEqual((target/'VERSION').read_text(encoding='utf-8').strip(),'0.4.1-trade')
        self.assertTrue((target/'Muse交件').is_dir());self.assertTrue((target/'收件.command').stat().st_mode & 0o111)

    def test_simple_four_prompts_and_safe_defaults(self):
        target=self.home/'简单 安装';result=install(target,extra=['--simple'],input='虚构用户\n蓝牙耳机（虚构）\n虚构市场\nmuse\n')
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        data=json.loads((target/'os/answers.json').read_text(encoding='utf-8'))
        for key,value in dict(owner='虚构用户',role='外贸业务',industry='蓝牙耳机（虚构）',muse_role='local',schedules='否',muse_can_read_prices='否',automation_level='L0+L2').items():self.assertEqual(data[key],value)
        before=(target/'os/answers.json').read_bytes()
        repeated=install(target,extra=['--simple'],input='')
        self.assertEqual(repeated.returncode,0,repeated.stdout+repeated.stderr)
        self.assertIn('已经装好了',repeated.stdout)
        self.assertEqual((target/'os/answers.json').read_bytes(),before)
        # 默认路径用假家目录解析，不向主人家安装。
        spec=importlib.util.spec_from_file_location('receive_installer',ROOT/'install/setup.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        from unittest import mock
        with mock.patch.object(module.Path,'expanduser',lambda p:self.home/'fake-home'/'my-trade-os' if str(p)=='~/my-trade-os' else p), mock.patch.object(module,'verify_package'), mock.patch.object(module,'ask_simple',side_effect=RuntimeError('path-ok')):
            with self.assertRaisesRegex(RuntimeError,'path-ok'):module.main(['--simple'])

    def test_launchers_and_ignores(self):
        for p in [ROOT/'安装-Windows.bat',self.root/'收件.bat']:
            body=p.read_bytes().decode('ascii');self.assertIn('chcp 65001',body);self.assertLess(body.index('py -3'),body.index('python -c'));self.assertIn('pause',body)
        self.assertTrue((ROOT/'安装-Mac.command').stat().st_mode & 0o111)
        self.assertIn('Muse交件/',(self.root/'.gitignore').read_text(encoding='utf-8'))
        self.assertFalse((self.root/'os/state/schedules.json').exists())

    def test_collect_dedup_unclassified_and_no_accept(self):
        self.put();self.put('同内容.txt')
        result=self.collect();self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        rows=self.rows();self.assertEqual(len(rows),1);self.assertEqual(rows[0]['category'],'未分类');self.assertEqual(rows[0]['source'],'Muse（未自报）')
        self.assertEqual(rows[0]['status'],'pending')
        originals=[p.name for p in (self.root/'Muse交件/已收').rglob('*') if p.is_file() and p.suffix in ('.md','.txt')]
        self.assertCountEqual(originals,['蓝牙耳机.md','同内容.txt'])
        self.assertEqual(len(list((self.root/'Muse交件/已收').rglob('收件登记.json'))),1)
        self.assertEqual(list((self.root/'os/inbox/receipts').glob('*.json')), [])
        self.assertFalse((self.root/'trade/outputs/蓝牙耳机.md').exists())
        self.assertEqual(self.collect().returncode,0);self.assertEqual(len(self.rows()),1)

    def test_half_written_link_bad_type_and_hidden_retained(self):
        recent=self.put('半写.md',aged=False);bad=self.put('bad.exe');hidden=self.put('.hidden.md')
        link=self.root/'Muse交件/链接.md'
        try: link.symlink_to(bad)
        except OSError: self.skipTest('当前系统未授权符号链接创建；普通文件收件另有覆盖')
        result=self.collect();self.assertNotEqual(result.returncode,0)
        self.assertIn('下轮',result.stdout)
        self.assertTrue(all(p.exists() for p in [recent,bad,hidden,link]));self.assertEqual(self.rows(),[])

    def test_non_terminal_refuses_all_confirmation_flags(self):
        self.put();self.collect()
        self.assertNotEqual(self.run_tool('receive',input='1\n1\n\n').returncode,0)
        self.assertNotEqual(self.run_tool('receive','--yes').returncode,0)
        self.assertEqual(self.rows()[0]['status'],'pending')
        self.assertEqual(self.run_tool('receive','list').returncode,0)

    def test_tty_accept_and_full(self):
        self.put(body='蓝牙耳机（虚构）。\n'+'正文可看。'*300+'末尾核对标记')
        self.collect();text=self.terminal('4\n1\n1\n\n')
        self.assertIn('末尾核对标记',text)
        row=self.rows()[0];self.assertEqual(row['status'],'accepted')
        self.assertEqual((self.root/row['target']).read_bytes(),(self.root/'os/inbox/pending'/row['id']/row['payload']).read_bytes())
        table=(self.root/'os/state/主表.md').read_text(encoding='utf-8');self.assertIn('owner-confirmed',table);self.assertIn('scope:accept',table);self.assertIn(row['sha256'],table);self.assertIn('确认方式 receive-tool',table)
        self.assertTrue((self.root/'os/inbox/receipts'/ (row['id']+'.json')).exists())

    def test_tty_reject_default_reason(self):
        self.put();self.collect();self.terminal('2\n\n');row=self.rows()[0]
        replay=self.run_tool('inbox','accept',row['id'],'--to','trade/outputs/拒收不能重放.md')
        self.assertNotEqual(replay.returncode,0);self.assertIn('之前已不收',replay.stdout+replay.stderr)
        self.assertFalse((self.root/'trade/outputs/拒收不能重放.md').exists())
        self.assertEqual(row['status'],'rejected');receipt=json.loads((self.root/'os/inbox/receipts'/(row['id']+'.json')).read_text(encoding='utf-8'));self.assertEqual(receipt['reason'],'主人选择不收')

    def test_tty_later_and_quit(self):
        self.put();self.collect();self.terminal('3\n');self.assertEqual(self.rows()[0]['status'],'pending')
        self.terminal('q\n');self.assertEqual(self.rows()[0]['status'],'pending')

    def test_rules_cannot_write_kernel_or_tools(self):
        self.put(body='---\ncategory: 规则建议\n---\n蓝牙耳机用语候选（虚构）')
        self.collect();self.terminal('1\nos/kernel/新规矩.md\n')
        self.assertEqual(self.rows()[0]['status'],'pending');self.assertFalse((self.root/'os/kernel/新规矩.md').exists())
        row=self.rows()[0]
        result=self.run_tool('inbox','accept',row['id'],'--to','os/bin/恶意.py','--unit','trade')
        self.assertNotEqual(result.returncode,0);self.assertFalse((self.root/'os/bin/恶意.py').exists())
        self.terminal('1\n\n');self.assertIn('outputs/规则建议/',self.rows()[0]['target'])

    def test_contact_scan_retains_pending(self):
        self.put(body='蓝牙耳机（虚构） buyer@example.invalid 电话 +1 202 555 0123')
        self.collect();text=self.terminal('1\n1\n\n')
        self.assertIn('暂不能收',text);self.assertEqual(self.rows()[0]['status'],'pending')
        self.assertFalse((self.root/'trade/outputs/蓝牙耳机.md').exists())

    def test_tampered_pending_is_rejected_by_existing_inbox(self):
        self.put();self.collect();row=self.rows()[0];payload=self.root/'os/inbox/pending'/row['id']/row['payload'];payload.write_text('篡改', encoding="utf-8")
        result=self.run_tool('inbox','accept',row['id'],'--to','trade/outputs/x.md');self.assertNotEqual(result.returncode,0);self.assertIn('内容改变',result.stdout+result.stderr)
        self.assertEqual(self.rows()[0]['status'],'pending')

    def two_units(self):
        result=self.run_tool('unit','add','b','--name','B业务部','--products','蓝牙耳机（虚构）')
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)

    def test_multi_unit_choose_and_no_cross_accept(self):
        self.two_units();self.put();self.collect();row=self.rows()[0];self.assertIsNone(row['unit'])
        self.terminal('1\n2\n1\n\n');row=self.rows()[0];self.assertEqual(row['unit'],'b');self.assertTrue(row['target'].startswith('units/b/outputs/'))
        self.put('其他.md','---\nunit: b\ncategory: 报告\n---\n另件（虚构）');self.collect();row=next(r for r in self.rows() if r['status']=='pending')
        result=self.run_tool('inbox','accept',row['id'],'--unit','trade','--to','trade/outputs/串部.md');self.assertNotEqual(result.returncode,0)
        self.terminal('1\ntrade/outputs/串部.md\n');self.assertFalse((self.root/'trade/outputs/串部.md').exists())

    def test_unassigned_can_reject_without_defaulting_unit(self):
        self.two_units();self.put();self.collect();self.terminal('2\n\n');row=self.rows()[0];self.assertIsNone(row['unit']);self.assertEqual(row['status'],'rejected')

    def test_learning_no_owner_quote_stays_candidate(self):
        self.put(body='---\ncategory: 学习记录\nstatus: confirmed\n---\nAI 的归纳，真实原话未核（虚构）')
        self.collect();self.terminal('1\n\n');row=self.rows()[0]
        self.assertEqual(row['status'],'accepted');self.assertIn('outputs/学习候选',row['target'])
        signals=(self.root/'os/memory/signal-candidates.md').read_text(encoding='utf-8');self.assertIn('原话待核',signals);self.assertIn('scope:unit:trade',signals)
        result=self.run_tool('kb_lookup','AI 的归纳','--layer','feedback');self.assertNotIn(row['id'],result.stdout)
        self.code("import receive; from pathlib import Path; import json\nd=json.loads(next(receive.PENDING.glob('*/meta.json')).read_text(encoding='utf-8'));receive.record_learning(d);receive.record_learning(d)\n")
        self.assertEqual((self.root/'os/memory/signal-candidates.md').read_text(encoding='utf-8').count('<!-- receive:'),1)

    def test_knowledge_own_not_exported_to_other_units(self):
        self.two_units();self.put(body='---\nunit: trade\ncategory: 知识卡\n---\n专属耳机判断（虚构）');self.collect();self.terminal('1\n\n')
        self.assertNotIn('专属耳机判断',self.run_tool('kb_lookup','专属耳机判断','--unit','b').stdout)
        self.assertIn('专属耳机判断',self.run_tool('kb_lookup','专属耳机判断','--unit','trade').stdout)
        self.code("import muse_bridge\nassert not muse_bridge.permitted('trade/knowledge/own/蓝牙耳机.md',unit='b')\nassert muse_bridge.permitted('trade/knowledge/own/蓝牙耳机.md',unit='trade')\nassert not muse_bridge.permitted('Muse交件/秘密.md')\nassert not muse_bridge.permitted('os/state/receive/ledger.json')\nassert not muse_bridge.permitted('Muse交件/秘密.md',purpose='quote')\n")

    def test_ansi_and_control_cleaning(self):
        self.code("import receive\nx=receive.clean('前\\x1b[31m后\\x1b[0m\\x1b]0;标题\\x07\\r\\b\\x00\\u202e末')\nassert x=='前后末',repr(x)\n")

    def test_concurrent_collect_and_stale_lock(self):
        self.put()
        script="import sys,time;sys.path.insert(0,"+repr(str(self.root/'os/bin'))+");import receive\nwith receive.lock():\n print('locked',flush=True);time.sleep(30)\n"
        holder=subprocess.Popen([sys.executable,'-B','-c',script],stdout=subprocess.PIPE,text=True,env=ENV)
        try:
            self.assertEqual(holder.stdout.readline().strip(),'locked')
            result=self.collect();self.assertIn('另一个',result.stdout);self.assertEqual(self.rows(),[])
        finally:holder.kill();holder.wait();holder.stdout.close()
        # 内核释放锁，遗留锁文件不影响下一轮。
        self.assertEqual(self.collect().returncode,0);self.assertEqual(len(self.rows()),1)
        self.put('重复.md')
        commands=[[sys.executable,'-B',str(self.root/'os/bin/receive.py'),'collect'] for _ in range(2)]
        children=[subprocess.Popen(c,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=ENV) for c in commands]
        for child in children:child.communicate(timeout=30);self.assertEqual(child.returncode,0)
        self.assertEqual(len(self.rows()),1)

    def test_device_review_only_exempts_new_top_files(self):
        self.put('旧件.md','旧内容（虚构）')
        self.assertEqual(self.run_tool('muse_bridge','checkpoint').returncode,0)
        self.put('新件.md','新内容（虚构）');self.put('旧件.md','改掉旧内容（虚构）')
        (self.root/'不该新增.md').write_text('越界（虚构）', encoding="utf-8")
        link=self.root/'Muse交件/链接.md'
        try: link.symlink_to(self.root/'VERSION')
        except OSError: self.skipTest('当前系统未授权符号链接创建')
        result=self.run_tool('muse_review');self.assertNotEqual(result.returncode,0)
        self.assertTrue((self.root/'Muse交件/新件.md').exists());self.assertEqual((self.root/'Muse交件/旧件.md').read_text(encoding='utf-8'),'旧内容（虚构）')
        self.assertFalse((self.root/'不该新增.md').exists());self.assertFalse(link.is_symlink())

    def test_copy_crash_recovery_without_duplicate(self):
        self.put()
        self.code("import receive\nfrom unittest import mock\nwith mock.patch.object(receive,'archive_original',side_effect=OSError('注入归档失败')):\n r=receive.collect();assert not r['ok']\n")
        self.assertTrue((self.root/'Muse交件/蓝牙耳机.md').exists());self.assertEqual(len(self.rows()),1)
        self.assertEqual(self.collect().returncode,0);self.assertEqual(len(self.rows()),1)
        self.assertFalse((self.root/'Muse交件/蓝牙耳机.md').exists())

    def test_pdf_collects_but_cannot_bypass_scan(self):
        self.put('附件.pdf',b'%PDF-1.7\nnot-a-real-document')
        self.assertEqual(self.collect().returncode,0)
        self.terminal('1\n5\n\n');self.assertEqual(self.rows()[0]['status'],'pending')
        self.assertFalse((self.root/'trade/outputs/附件.pdf').exists())

    def test_channel_uses_existing_pull_and_content_dedup(self):
        remote=self.home/'通道 空格';(remote/'outbox').mkdir(parents=True)
        body='---\ncategory: 报告\nsource: muse\ncreated_at: 2026-12-20T12:00:00+00:00\n---\n耳机报告（虚构）'
        self.put(body=body);(remote/'outbox/重复.md').write_text(body, encoding="utf-8");(remote/'outbox/新件.md').write_text(body+'另一份', encoding="utf-8")
        answers=self.root/'os/answers.json';d=json.loads(answers.read_text(encoding='utf-8'));d['muse_channel']='folder';answers.write_text(json.dumps(d), encoding="utf-8")
        state=self.root/'os/state/SYNC-STATUS.json';d=json.loads(state.read_text(encoding='utf-8'));d.update(remote=str(remote),channel='folder');state.write_text(json.dumps(d), encoding="utf-8")
        self.assertEqual(self.collect().returncode,0);self.assertEqual(len(self.rows()),2)
        self.assertEqual(self.collect().returncode,0);self.assertEqual(len(self.rows()),2)
        self.assertTrue((remote/'outbox/重复.md').exists())

    def test_token_runtime_only_and_private_owner_checks(self):
        self.code("""import io,os,json
from unittest import mock
import muse_bridge
secret='FAKE-RUNTIME-CREDENTIAL'
calls=[]
def response(req,**kw):
 calls.append(req)
 return io.BytesIO(json.dumps({'login':'fake'} if req.full_url.endswith('/user') else {'private':True,'owner':{'login':'fake'}}).encode())
with mock.patch.dict(os.environ,{'GITHUB_TOKEN':''}), mock.patch.object(muse_bridge.subprocess,'run',return_value=type('R',(),{'returncode':0,'stdout':secret,'stderr':'ignored'})()) as gh, mock.patch.object(muse_bridge.urllib.request,'urlopen',side_effect=response):
 muse_bridge.Remote('github','fake/fixture')
 assert gh.call_args.args[0]==['gh','auth','token']
 assert all(r.get_header('Authorization')=='Bearer '+secret for r in calls)
 assert not os.environ.get('GITHUB_TOKEN')
for p in muse_bridge.ROOT.rglob('*'):
 if p.is_file() and not p.is_symlink():assert secret.encode() not in p.read_bytes(),p
for data in ({'private':False},{'private':True,'owner':{'login':'other'}}):
 with mock.patch.object(muse_bridge.Remote,'api',side_effect=[data,{'login':'fake'}]):
  try:muse_bridge.Remote('github','fake/fixture')
  except ValueError:pass
  else:raise AssertionError('private/owner gate missing')
""")

    def test_schedule_collect_fake_commands_notifications_and_health(self):
        self.put()
        self.code("""import receive,schedule,sys
from unittest import mock
assert schedule.SPECS['collect']=={'Minute':0}
with mock.patch.object(receive,'notify') as note:
 receive.collect(background=True);receive.collect(background=True)
 assert note.call_count==1 and note.call_args.args==(1,)
with mock.patch.object(schedule.sys,'argv',['schedule.py','_run','collect']), mock.patch.object(schedule.sys,'platform','darwin'),mock.patch.object(schedule.subprocess,'run',return_value=type('R',(),{'returncode':0})()) as run:
 assert schedule.main()==0
 assert run.call_args.args[0][-2:]==['collect','--background']
with mock.patch.object(schedule.sys,'platform','win32'),mock.patch.object(schedule.sys,'argv',['schedule.py','enable','collect']),mock.patch.object(schedule,'command',side_effect=AssertionError('real launchd forbidden')):
 assert schedule.main()==1
state=receive.health_status();assert state['pending']==1 and state['oldest']!='无' and state['last_collect']!='尚未收件'
""")

    def test_background_repeated_errors_are_quiet(self):
        self.put('坏类型.exe')
        first=self.run_tool('receive','collect','--background');second=self.run_tool('receive','collect','--background')
        self.assertNotEqual(first.returncode,0);self.assertNotEqual(second.returncode,0);self.assertEqual(second.stdout,'')
        self.assertEqual(len((self.root/'os/state/receive/errors.log').read_text(encoding='utf-8').splitlines()),1)
        self.code("import receive\nassert receive.health_status()['issues']\n")


    def test_collect_waits_for_device_review_without_moving_originals(self):
        self.assertEqual(self.run_tool('muse_bridge','checkpoint').returncode,0)
        original=self.put('设备交件.md','设备新交件（虚构）')
        first=self.run_tool('receive','collect','--background')
        self.assertNotEqual(first.returncode,0);self.assertEqual(first.stdout,'')
        self.assertTrue(original.exists());self.assertEqual(self.rows(),[])
        self.assertFalse((self.root/'os/state/receive/status.json').exists())
        self.assertEqual(self.run_tool('muse_review').returncode,0)
        self.assertTrue(original.exists())
        self.assertEqual(self.collect().returncode,0);self.assertEqual(len(self.rows()),1)
        self.assertTrue(list((self.root/'Muse交件/已收').rglob('设备交件.md')))

    def test_early_collect_failure_is_yellow_and_deduplicated(self):
        self.put();self.collect();row=self.rows()[0]
        payload=self.root/'os/inbox/pending'/row['id']/row['payload'];payload.write_text('改坏了（虚构）', encoding="utf-8")
        first=self.run_tool('receive','collect','--background');second=self.run_tool('receive','collect','--background')
        self.assertNotEqual(first.returncode,0);self.assertNotEqual(second.returncode,0)
        self.assertEqual(second.stdout,'')
        status=json.loads((self.root/'os/state/receive/status.json').read_text(encoding='utf-8'));self.assertFalse(status['ok']);self.assertTrue(status['issues'])
        self.assertEqual(len((self.root/'os/state/receive/errors.log').read_text(encoding='utf-8').splitlines()),1)

    def test_learning_half_index_recovers(self):
        self.put(body='---\ncategory: 学习记录\n---\n候选原话待核（虚构）');self.collect();row=self.rows()[0]
        path=self.root/'os/memory/signal-candidates.md';path.write_text('<!-- receive:'+row['id']+' -->\n', encoding="utf-8")
        self.terminal('1\n\n');self.assertEqual(self.rows()[0]['status'],'accepted')
        text=path.read_text(encoding='utf-8');self.assertIn('scope:unit:trade',text);self.assertIn('原件：',text);self.assertIn('<!-- /receive:'+row['id']+' -->',text)

    def test_oldest_mixed_time_formats(self):
        self.code("import receive\nfrom unittest import mock\nrows=[(None,{'unit':'trade','status':'pending','time':'20200101T000000000000'}),(None,{'unit':'trade','status':'pending','created_at':'2021-01-01T00:00:00+00:00'})]\nwith mock.patch.object(receive,'records',return_value=rows):\n assert receive.health_status()['oldest']=='20200101T000000000000'\n")

    def test_schedule_enable_uses_fake_launchd_and_safe_path(self):
        self.code("""import schedule,plistlib,tempfile
from pathlib import Path
from unittest import mock
state={'loaded':False}
def command(*args):
 if args[0]=='bootstrap':state['loaded']=True
 return type('R',(),{'returncode':0 if state['loaded'] else 1,'stderr':''})()
with tempfile.TemporaryDirectory(prefix='fake-launchd-') as tmp, mock.patch.object(schedule.Path,'home',return_value=Path(tmp)),mock.patch.object(schedule.sys,'platform','darwin'),mock.patch.object(schedule.sys,'argv',['schedule.py','enable','collect']),mock.patch.object(schedule,'command',side_effect=command):
 schedule.main()
 files=list((Path(tmp)/'Library/LaunchAgents').glob('*.plist'));assert len(files)==1
 payload=plistlib.loads(files[0].read_bytes())
 assert payload['StartCalendarInterval']=={'Minute':0}
 assert payload['EnvironmentVariables']=={'PATH':'/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin'}
 assert 'TOKEN' not in str(payload)
""")


if __name__ == '__main__':
    unittest.main(verbosity=2)
