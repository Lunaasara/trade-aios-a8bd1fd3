#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。用仿真 GitHub 接口验证私有中转仓来回；不代表真实账号已接通。"""
import base64, hashlib, importlib, io, json, subprocess, sys, tempfile, unittest, urllib.error, urllib.parse
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sha1 = lambda d: hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()


class GitHub:
    def __init__(self, empty=False):
        self.blobs, self.trees, self.commits, self.head, self.private, self.n, self.busy = {}, {}, {}, None, True, 0, 0
        if not empty: self.commit({'README.md': b'mine'})
    def key(self): self.n += 1; return 'k%d' % self.n
    def commit(self, files):
        t, c = self.key(), self.key(); self.trees[t] = {p: self.put(d) for p, d in files.items()}; self.commits[c] = t; self.head = c
    def put(self, d): self.blobs[sha1(d)] = d; return sha1(d)
    @property
    def files(self): return {p: self.blobs[s] for p, s in self.trees[self.commits[self.head]].items()} if self.head else {}
    def fail(self, code): raise urllib.error.HTTPError('x', code, 'x', {}, None)
    def __call__(self, req, timeout=0):
        url = req.full_url; assert url.isascii(), url
        path = urllib.parse.unquote(url.split('api.github.com')[1]); raw = 'raw' in req.get_header('Accept'); m = req.get_method()
        data = json.loads(req.data) if req.data else None
        out = self.route(path, m, data, raw)
        return io.BytesIO(out if raw else json.dumps(out).encode())
    def route(self, path, m, data, raw):
        if path == '/user': return {'login': 'demo'}
        path = path[len('/repos/demo/relay'):]
        if not path: return {'private': self.private, 'owner': {'login': 'demo'}, 'default_branch': 'main'}
        if path.startswith('/contents/'):
            rel = path[10:]; files = self.files
            if m == 'PUT': self.commit({**files, rel: base64.b64decode(data['content'])}); return {}
            if rel in files:
                d = files[rel]
                return d if raw else {'sha': sha1(d), 'content': '' if len(d) > 1 << 20 else base64.b64encode(d).decode()}
            rows = [{'path': p, 'type': 'file'} for p in files if p.startswith(rel + '/')]
            return rows or self.fail(404)
        if path.startswith('/git/ref/'): return {'object': {'sha': self.head}} if self.head else self.fail(409)
        if path.startswith('/git/refs/') and self.busy: self.busy -= 1; self.commit({**self.files, 'outbox/同时交.md': b'x'}); self.fail(422)
        if path.startswith('/git/refs/'): self.head = data['sha']; return {}
        if path == '/git/blobs': return {'sha': self.put(base64.b64decode(data['content']))}
        if path == '/git/trees':
            tree = dict(self.trees[data['base_tree']])
            for r in data['tree']:
                if 'content' in r: tree[r['path']] = self.put(r['content'].encode())
                elif r['sha'] is None: tree.pop(r['path'])
                else: tree[r['path']] = r['sha']
            k = self.key(); self.trees[k] = tree; return {'sha': k}
        if path.startswith('/git/trees/'): return {'tree': [{'path': p, 'sha': s, 'type': 'blob'} for p, s in self.trees[path[11:].split('?')[0]].items()]}
        if path == '/git/commits': k = self.key(); self.commits[k] = data['tree']; return {'sha': k}
        if path.startswith('/git/commits/'): return {'tree': {'sha': self.commits[path[13:]]}}
        raise AssertionError(path)


class RelayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.box = tempfile.TemporaryDirectory(); cls.inst = Path(cls.box.name).resolve() / '我的 系统'
        r = subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'), '--simple', '--no-open', '--target', str(cls.inst)], input='小林\n蓝牙耳机（虚构）\n欧洲\ncodex,muse\n', capture_output=True, text=True, encoding='utf-8')
        assert r.returncode == 0, r.stdout + r.stderr
        sys.path.insert(0, str(cls.inst / 'os/bin')); cls.b = importlib.import_module('muse_bridge'); cls.r = importlib.import_module('receive')
        import os; os.environ['GITHUB_TOKEN'] = 'demo-only'
    @classmethod
    def tearDownClass(cls): cls.box.cleanup()
    def hub(self, **k): g = GitHub(**k); self.b.urllib.request.urlopen = g; return g

    def test_round_trip(self):
        g = self.hub(); self.b.publish(self.b.Remote('github', 'demo/relay')); f = g.files
        self.assertGreater(len(f['mirror.json']), 1 << 20)
        for p in ('MUSE.md', '给Muse的说明.md', 'os/kernel/trade-rules.md', 'trade/流程卡.md'): self.assertIn(p, f)
        self.assertEqual(f['MUSE.md'], (self.inst / 'MUSE.md').read_bytes()); self.assertEqual(f['README.md'], b'mine')
        self.assertFalse([p for p in f if 'price' in p or 'clients' in p or 'answers' in p])
        note = f['给Muse的说明.md'].decode(); head = note.split('```text\n')[1].split('\n```')[0]
        g.commit({**f, 'outbox/客户 分析.md': head.replace('正文', '虚构买家分析').encode()})
        import contextlib
        self.assertEqual(self.r.collect_channels(self.r.known_content()), (0, []))  # 没接通或已停用就不取
        self.b.remember_channel('github')
        with contextlib.redirect_stdout(io.StringIO()): new, errors = self.r.collect_channels(self.r.known_content())
        self.assertEqual((new, errors), (1, []))
        self.assertTrue(any('虚构买家分析' in p.read_text(encoding='utf-8') for p in (self.inst / 'os/inbox/pending').glob('*/payload.md')))
        extra = self.inst / 'trade/knowledge/临时卡.md'; extra.write_text('x', encoding='utf-8')
        self.b.publish(self.b.Remote('github', 'demo/relay')); self.assertIn('trade/knowledge/临时卡.md', g.files)
        extra.unlink(); self.b.publish(self.b.Remote('github', 'demo/relay'))
        self.assertNotIn('trade/knowledge/临时卡.md', g.files); self.assertIn('outbox/客户 分析.md', g.files); self.assertIn('README.md', g.files)

    def test_prices_and_office_files_stay_local(self):
        names = ['trade/company-profile/2026报价单.md', 'trade/knowledge/价格表.csv', 'trade/company-profile/产品.xlsx']
        for n in names: (self.inst / n).write_text('虚构', encoding='utf-8')
        try:
            g = self.hub(); out = self.b.publish(self.b.Remote('github', 'demo/relay'))
            for n in names: self.assertNotIn(n, g.files); self.assertIn(n, out['kept_local'])
        finally:
            for n in names: (self.inst / n).unlink()

    def test_old_copy_can_retire_held_back_file(self):
        out = Path(self.box.name).resolve() / '通道'; self.b.publish(self.b.Remote('folder', str(out)))
        status = self.inst / 'os/state/SYNC-STATUS.json'; before = status.read_bytes(); old = self.inst / 'trade/knowledge/旧产品.pdf'; old.write_bytes(b'x')
        ledger = self.inst / 'os/state/muse-mirror-files.json'
        try:
            status.write_text(json.dumps({**json.loads(before), 'authority': 'cloud-copy'}), encoding='utf-8')
            ledger.write_text(json.dumps({'files': {'trade/knowledge/旧产品.pdf': hashlib.sha256(b'x').hexdigest()}}), encoding='utf-8')
            plan = self.b.refresh(self.b.Remote('folder', str(out))); self.assertIn('trade/knowledge/旧产品.pdf', plan['retire'])
        finally: status.write_bytes(before); old.unlink(); ledger.unlink()

    def test_busy_repo_keeps_new_item(self):
        g = self.hub(); g.busy = 2; self.b.publish(self.b.Remote('github', 'demo/relay'))
        self.assertIn('outbox/同时交.md', g.files); self.assertIn('MUSE.md', g.files)

    def test_old_leftover_manifest_can_continue(self):
        g = self.hub(); g.commit({'mirror.json': json.dumps({'schema': 2, 'marked_at': 'x', 'hashes': {}, 'files': {}}).encode()})
        self.b.publish(self.b.Remote('github', 'demo/relay')); self.assertIn('MUSE.md', g.files)

    def test_empty_repo(self):
        g = self.hub(empty=True); self.b.publish(self.b.Remote('github', 'demo/relay')); self.assertIn('MUSE.md', g.files)

    def test_never_overwrites_foreign_file(self):
        g = self.hub(); g.commit({'MUSE.md': b'owner text'})
        with self.assertRaisesRegex(ValueError, '未覆盖'): self.b.publish(self.b.Remote('github', 'demo/relay'))
        self.assertEqual(g.files, {'MUSE.md': b'owner text'})

    def test_public_repo_refused(self):
        g = self.hub(); g.private = False
        with self.assertRaisesRegex(ValueError, '公开仓拒绝'): self.b.Remote('github', 'demo/relay')


if __name__ == '__main__': unittest.main()
