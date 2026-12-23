#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。本地正本发布镜像，收回 Muse 交件；GitHub API 不调用 git。"""
import sys
sys.dont_write_bytecode = True
import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import urllib.request
import urllib.error
import urllib.parse
import hashlib
from pathlib import PurePosixPath
from muse_common import *
from trade_common import main_guard, digest

ALLOWED = ('os/kernel/', 'os/skills/', 'os/profile/', 'os/bin/', 'os/muse/', 'os/grok/', 'os/adapt/', 'os/memory/feedback/',
           'trade/knowledge/', 'trade/company-profile/')
EXACT = ('os/memory/profile.md', 'trade/流程卡.md', 'trade/我的系统配置.md', 'os/state/主表.md', 'VERSION', 'MUSE.md', 'GROKBOT.md', 'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'os/memory/engine-capabilities.md')
SENSITIVE = re.compile(r'(?i)(secret|credential|password|token|\.env|\.pem|\.key|id_rsa|price|pricing|成本|底价|价目)')
# 主人自己放进来的资料：名字像价格的、以及看不出有没有价格的表格和文档，一律留在本地。
OWNER_PRICE = re.compile(r'(?i)(报价|价格|单价|售价|出厂价|底价|利润|折扣|quot|cost|margin|discount|\.(xlsx?|xlsm|csv|tsv|numbers|et|pdf|docx?|pptx?|zip|rar|7z|png|jpe?g|webp|heic)$)')
SECRET = re.compile(
    r'-----BEGIN (?:[A-Z0-9 -]+ )?PRIVATE KEY-----'
    r'|(?<![A-Za-z0-9_-])sk-(?:proj-|ant-)?(?=[A-Za-z0-9_-]*[0-9A-Z])[A-Za-z0-9_-]{16,}'
    r'|(?<![A-Za-z0-9_-])gh[pousr]_[A-Za-z0-9_]{20,}'
    r'|(?<![A-Za-z0-9_-])github_pat_[A-Za-z0-9_]{20,}'
    r'|(?<![A-Za-z0-9_-])AKIA[0-9A-Z]{16}(?![0-9A-Z])'
    r'|(?<![A-Za-z0-9_-])AIza[0-9A-Za-z_-]{30,}'
    r'|(?<![A-Za-z0-9_-])xox[baprs]-[0-9A-Za-z-]{10,}'
    r'|(?<![A-Za-z0-9_-])(?i:api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token|token|password|secret)\s*[:=]\s*["\']?'
    r'(?![A-Za-z_-]*(?i:example|sample|dummy|placeholder|test)[A-Za-z_-]*(?:["\'\s,;]|$))'
    r'(?:(?=[A-Za-z0-9_\-/+=]*[0-9])[A-Za-z0-9_\-/+=]{16,}|[A-Za-z0-9_\-/+=]{24,})'
)

def safe_rel(rel):
    p=PurePosixPath(rel)
    if not rel or p.is_absolute() or '..' in p.parts or '\\' in rel or str(p)!=rel: raise ValueError('非法相对路径')
    return rel

def held_back(rel):
    return rel.startswith(('trade/company-profile/', 'trade/knowledge/', 'units/')) and bool(SENSITIVE.search(rel) or OWNER_PRICE.search(rel)) and rel not in shipped()

def shipped():
    return read_json(ROOT / 'os/.installed-hashes.json')

def permitted(rel, prices=False, unit='trade', purpose='inquiry', recipient='muse'):
    safe_rel(rel)
    export_identity(unit, purpose, recipient)
    current = unit_rel(unit, root=ROOT)
    path = (ROOT / rel).resolve()
    registered = price_paths(root=ROOT)
    if path in all_price_paths():
        return bool(prices and purpose == 'quote' and path == registered[unit].resolve())
    if any(part.startswith('.') or part == '__pycache__' for part in PurePosixPath(rel).parts): return False
    if rel == (pack_path(unit, purpose, recipient) / 'approved-prices.md').relative_to(ROOT).as_posix():
        return bool(prices and purpose == 'quote')
    if rel.endswith(('.new', '.pyc')) or SENSITIVE.search(rel): return False
    if rel.startswith(('os/muse/export/', 'os/grok/export/', 'os/muse/zero-install/', 'os/muse/kbpack-旧文件/')): return False
    if purpose != 'quote' and held_back(rel): return False
    if purpose == 'quote':
        return (rel in {current + '/company-profile/' + name for name in
                       ('company-basics.md', 'product-master.md', 'caliber-table.md', 'cert-master-table.md')}
                or rel.startswith(pack_path(unit, purpose, recipient).relative_to(ROOT).as_posix() + '/'))
    if rel.startswith(('os/muse/kbpack/', 'os/muse/packs/')):
        return rel.startswith(pack_path(unit, purpose, recipient).relative_to(ROOT).as_posix() + '/')
    if rel.startswith('os/memory/feedback/'):
        return path in {p.resolve() for p in scope_feedback(unit)}
    if rel.startswith('trade/knowledge/'):
        if rel.startswith('trade/knowledge/own/') and unit != 'trade': return False
        return True
    if rel.startswith(('trade/', 'units/')):
        return rel in (current + '/流程卡.md', current + '/我的系统配置.md') or rel.startswith((current + '/company-profile/', current + '/knowledge/'))
    if rel == 'os/state/主表.md' and unit != 'trade': return False
    if rel == (unit_state_dir(unit, root=ROOT) / '主表.md').relative_to(ROOT).as_posix(): return True
    return rel in EXACT or any(rel.startswith(prefix) for prefix in ALLOWED if not prefix.startswith('trade/'))

MUSE_NOTE='给Muse的说明.md'
MUSE_NOTE_TEXT = """# 给 Muse 的说明

读者：Muse。这个私有仓是中转站，正本在主人的电脑里。

1. 先读 `MUSE.md`，再按它的指引读 `os/`（规矩和技能）与 `trade/`（公司资料和知识）。`mirror.json` 是给程序用的，不用读。
2. 除 `outbox/` 外，不改、不删仓库里的任何文件。
3. 写好的东西每份存成一个新文件，直接放在 `outbox/` 里，不建子文件夹、不覆盖旧文件。
4. 每个文件开头照这个格式写，时间换成当时的真实时间：

```text
---
category: 交付物
source: muse
created_at: 2026-01-01T09:00:00+08:00
---
正文
```

`category` 只能是：报告、学习记录、规则建议、知识卡、交付物、心跳。学习记录还要加 `owner_quote`（主人原话）和 `scene`（场景）。
5. 不写客户邮箱、电话、底价和密码。
6. 放进 `outbox/` 只算交件。主人在电脑上点头才入库，之前不要说「已入库」或「已同步」。
"""

class Remote:
    def __init__(self, channel, location):
        self.channel=channel; self.location=location
        self.local=not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',location) or channel!='github'
        # GitHub 本地模拟仅使用存在的绝对目录，避免把仓标识误当本地目录。
        if channel=='github' and Path(location).is_absolute(): self.local=True
        if self.local:
            self.root=Path(location).expanduser().resolve()
            raw=Path(location).expanduser()
            if any(p.is_symlink() for p in (raw,*raw.parents)): raise ValueError('通道目录禁止符号链接')
            if self.root==ROOT or ROOT in self.root.parents or self.root in ROOT.parents: raise ValueError('通道目录不得与实例重叠')
            self.root.mkdir(parents=True,exist_ok=True)
        else:
            repo=self.api(''); self.branch=repo.get('default_branch') or 'main'
            if not repo.get('private'): raise ValueError('只允许主人自己的私有仓；公开仓拒绝发布')
            user=self.api('/user',global_path=True)
            if repo.get('owner',{}).get('login') != user.get('login'): raise ValueError('仓库必须属于当前凭证主人')
    def api(self,path,method='GET',data=None,global_path=False,raw=False):
        token=os.environ.get('GITHUB_TOKEN')
        if not token:
            try:
                result = subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True, timeout=15)
                token = result.stdout.strip() if result.returncode == 0 else ''
            except (OSError, subprocess.TimeoutExpired):
                token = ''
            if not token:
                raise ValueError('无法取得 GitHub 登录凭证；请在终端运行 gh auth login，或临时提供 GITHUB_TOKEN。凭证不会写进文件。')
        url='https://api.github.com'+(path if global_path else '/repos/'+self.location+path)
        req=urllib.request.Request(url,method=method,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github.raw+json' if raw else 'application/vnd.github+json','User-Agent':'trade-os'}, data=None if data is None else json.dumps(data).encode())
        with urllib.request.urlopen(req,timeout=90) as response: return response.read() if raw else json.load(response)
    @staticmethod
    def contents(rel): return '/contents/'+urllib.parse.quote(rel)  # 中文、空格文件名须编码
    def read(self,rel):
        safe_rel(rel)
        if self.local:
            p=self.root/rel
            if any(x.is_symlink() for x in (p,*p.parents)): raise ValueError('通道文件禁止符号链接')
            return p.read_bytes()
        # 超过 1MB 时普通读取会返回空内容，必须按原始字节取。
        return self.api(self.contents(rel),raw=True)
    def write(self,rel,data):
        safe_rel(rel)
        if self.local:
            p=self.root/rel
            if any(x.is_symlink() for x in (p,*p.parents)): raise ValueError('通道文件禁止符号链接')
            p.parent.mkdir(parents=True,exist_ok=True)
            temp=p.with_name(p.name+'.writing-'+stamp())
            with temp.open('xb') as f: f.write(data)
            temp.replace(p)
        else:
            old={}
            try: old=self.api(self.contents(rel))
            except urllib.error.HTTPError as exc:
                if exc.code!=404: raise
            payload={'message':'Update explicit mirror file','content':base64.b64encode(data).decode()}
            if 'sha' in old: payload['sha']=old['sha']
            self.api(self.contents(rel),'PUT',payload)
        if self.read(rel)!=data: raise ValueError('远端回读校验失败')
    def tree(self, sha_):
        data=self.api('/git/trees/'+sha_+'?recursive=1')
        if data.get('truncated'): raise ValueError('中转仓文件过多，无法完整核对；请改用专用的新私有仓')
        return {r['path']:r['sha'] for r in data['tree'] if r['type']=='blob'}
    def write_plain(self, files, listing):
        """一次提交写入可直接阅读的文件；只删自己上次写过的，不碰 outbox 和主人其他文件。"""
        ref='/git/ref/heads/'+urllib.parse.quote(self.branch)
        try: head=self.api(ref)['object']['sha']
        except urllib.error.HTTPError as exc:
            if exc.code not in (404,409): raise
            self.write('README.md','# 中转仓\n\n请保持私有。\n'.encode('utf-8')); head=self.api(ref)['object']['sha']
        base=self.api('/git/commits/'+head)['tree']['sha']; current=self.tree(base)
        previous=json.loads(self.read(listing)) if listing in current else {}
        if not isinstance(previous,dict) or any(not re.fullmatch('[0-9a-f]{40}',str(v)) for v in previous.values()): raise ValueError('中转仓的 '+listing+' 不是本系统写的，未覆盖；请换一个专用的空私有仓')
        # 旧版只留下 mirror.json、没有清单；核对结构确认是本系统写的才接着用。
        if not previous and 'mirror.json' in current:
            try: old=json.loads(self.read('mirror.json'))
            except ValueError: old={}
            if isinstance(old,dict) and {'schema','marked_at','hashes','files'}<=set(old): previous={'mirror.json':current['mirror.json']}
        blob=lambda data: hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        clash=[p for p in files if p in current and previous.get(p)!=current[p] and current[p]!=blob(files[p])]
        if clash: raise ValueError('中转仓里这些文件不是本系统上次写的，未覆盖：'+'、'.join(clash[:5])+'。请换一个专用的空私有仓，或先人工核对')
        listed=json.dumps({p:blob(d) for p,d in sorted(files.items())},ensure_ascii=False,indent=1).encode('utf-8')
        wanted={**files,listing:listed}
        entries=[]
        for path,data in wanted.items():
            if current.get(path)==blob(data): continue
            row={'path':path,'mode':'100644','type':'blob'}
            try:
                if len(data)>500000: raise ValueError('大文件单独上传')
                row['content']=data.decode('utf-8')
            except ValueError: row['sha']=self.api('/git/blobs','POST',{'content':base64.b64encode(data).decode(),'encoding':'base64'})['sha']
            entries.append(row)
        entries+=[{'path':p,'mode':'100644','type':'blob','sha':None} for p in previous if p not in wanted and not p.startswith('outbox/') and current.get(p)==previous[p]]
        if not entries: return 0
        tree=base
        for i in range(0,len(entries),100): tree=self.api('/git/trees','POST',{'base_tree':tree,'tree':entries[i:i+100]})['sha']
        after=self.tree(tree)
        if any(after.get(p)!=blob(d) for p,d in wanted.items()): raise ValueError('中转仓回读校验失败，未更新')
        commit=self.api('/git/commits','POST',{'message':'Update readable mirror','tree':tree,'parents':[head]})['sha']
        self.api('/git/refs/heads/'+urllib.parse.quote(self.branch),'PATCH',{'sha':commit,'force':False})
        return len(entries)
    def items(self):
        if self.local:
            folder=self.root/'outbox'
            if folder.is_symlink(): raise ValueError('outbox 禁止符号链接')
            return ['outbox/'+p.name for p in sorted(folder.iterdir()) if p.is_file() or p.is_symlink()] if folder.exists() else []
        # 按整棵文件树取，避免目录接口超过 1000 件时漏收。
        try: head=self.api('/git/ref/heads/'+urllib.parse.quote(self.branch))['object']['sha']
        except urllib.error.HTTPError as exc:
            if exc.code in (404,409):return []
            raise
        return sorted(p for p in self.tree(self.api('/git/commits/'+head)['tree']['sha']) if p.startswith('outbox/') and p.count('/')==1)


def approved_price_bytes(path):
    from pre_send_check import registered_rows
    body = path.read_text(encoding='utf-8')
    rows = list(registered_rows(body))
    if not rows: raise ValueError('本部价目没有有效已批记录，拒绝导出')
    headers = [line for line in body.splitlines() if '型号/配置' in line and '批准状态' in line]
    output = '# 本部有效已批价目\n\n' + '\n'.join(headers[:1] + [str(row) for row, _ in rows]) + '\n'
    if SECRET.search(output): raise ValueError('已批价目中发现疑似凭证，拒绝导出')
    return output.encode('utf-8')

def export_scope(purpose='inquiry', include_prices=False, unit='trade', recipient='muse'):
    identity = export_identity(unit, purpose, recipient)
    if purpose not in ('inquiry', 'quote'): raise ValueError('必须区分询盘 inquiry 与报价 quote 用途')
    if include_prices and purpose != 'quote': raise ValueError('询盘资料范围永不放价目；请另开限定报价范围')
    legacy = str(answers().get('muse_can_read_prices', '否')).lower() in ('是', 'yes', 'true')
    notice = ('旧价目开关未沿用，也未修改配置；价目默认留在本地。'
              '如需单独报价包，请主人确认用途后显式使用 --purpose quote --include-prices。') if legacy and not include_prices else ''
    return {**identity, 'prices': bool(include_prices), 'notice': notice,
            'manifest': (('quote-mirror.json' if purpose == 'quote' else 'mirror.json') if unit == 'trade' and recipient == 'muse' else 'mirrors/' + recipient + '/' + unit + '/' + purpose + '.json')}


def publish(remote, purpose='inquiry', include_prices=False, unit='trade', recipient='muse'):
    state=sync_status(unit, purpose, recipient)
    if read_json(STATE / 'SYNC-STATUS.json').get('authority')=='cloud-copy': raise ValueError('工作副本不能发布正本')
    scope = export_scope(purpose, include_prices, unit, recipient)
    prices = scope['prices']
    from adapt_config import CONFIG, export_config
    config_body = export_config(ROOT, unit=unit).encode('utf-8')
    files={}
    for p in sorted(ROOT.rglob('*')):
        rel=p.relative_to(ROOT).as_posix()
        if p.is_file() and permitted(rel, prices, unit, purpose, recipient):
            p=inside(p); data=p.read_bytes()
            # 代码和错题本包含检测样例；仅对资料正文扫描凭证，文件名在所有层都过滤。
            if not rel.startswith(('os/bin/','os/muse/errorbook')) and SECRET.search(data.decode('utf-8',errors='replace')): raise ValueError('疑似凭证，拒绝导出：'+rel)
            if rel == unit_rel(unit, root=ROOT) + '/我的系统配置.md':
                data = config_body  # 敏感仍阻断；只有结构失效时使用安全占位。
            if rel == 'os/memory/profile.md' and unit != 'trade':
                data = shared_profile_text().encode('utf-8')
            if rel == 'os/muse/errorbook.json':
                data = json.dumps(scope_book(unit), ensure_ascii=False, indent=2).encode()
            if p.resolve() == price_paths(root=ROOT)[unit].resolve():
                data = approved_price_bytes(p)
            if rel.startswith('os/muse/') and rel.endswith('.md') and not rel.startswith(('os/muse/packs/','os/muse/kbpack/')):
                data = scoped_rules_text(data.decode('utf-8'),unit,purpose,recipient).encode('utf-8')
            files[rel]=base64.b64encode(data).decode()
    if prices:
        price = price_paths(root=ROOT)[unit]
        if not price.is_file(): raise ValueError('本部登记价目缺失，拒绝报价包')
        try: price.relative_to(ROOT)
        except ValueError:
            rel = unit_rel(unit, root=ROOT) + '/company-profile/price-tiers.md'
            files[rel] = base64.b64encode(approved_price_bytes(price)).decode()
    moment=now()
    manifest={'schema':2,'scope':export_identity(unit,purpose,recipient),'purpose':purpose,'marked_at':moment,'files':files,'hashes':{k:sha(base64.b64decode(v)) for k,v in files.items()},'prices':prices}
    encoded=json.dumps(manifest,ensure_ascii=False).encode()
    if not remote.local and purpose=='inquiry' and unit=='trade' and recipient=='muse':
        plain={k:base64.b64decode(v) for k,v in files.items()}
        plain[MUSE_NOTE]=MUSE_NOTE_TEXT.encode('utf-8')
        plain[scope['manifest']]=encoded
        for attempt in range(4):
            try: remote.write_plain(plain,'mirror-files.json'); break
            except urllib.error.HTTPError as exc:
                # Muse 恰好同时交件：取最新版本重来，绝不强推。
                if exc.code not in (409,422): raise
                if attempt==3: raise ValueError('中转仓正被同时写入，本次没有更新，也没有丢件；请过一分钟再试')
    else: remote.write(scope['manifest'],encoded)
    if purpose == 'inquiry':
        state.update(marked_at=moment,channel=remote.channel,remote=remote.location,mirror_sha256=sha(encoded),exported=len(files))
        if state.get('trial'): state['backup_exported_at']=moment
    else:
        state['quote_export'] = {'marked_at': moment, 'sha256': sha(encoded), 'files': len(files)}
    write_json(export_state(unit,purpose,recipient)/'SYNC-STATUS.json',state)
    kept=sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and not p.is_symlink() and not p.name.startswith('.') and held_back(p.relative_to(ROOT).as_posix())) if purpose=='inquiry' else []
    return {'unit':unit,'recipient':recipient,'kept_local':kept,'published':len(files),'purpose':purpose,'prices':prices,'notice':scope['notice'],'manifest':scope['manifest'],'marked_at':moment,'transport':'local-simulation' if remote.local and remote.channel=='github' else remote.channel,'sha256':sha(encoded)}

def pull(remote, unit='trade', purpose='inquiry', recipient='muse', content_hashes=None, skip_other_units=False):
    export_identity(unit, purpose, recipient)
    state_dir = export_state(unit, purpose, recipient)
    ledger=read_json(state_dir/'muse-pull.json'); results=[]; reexport_hint=None
    from receive import known_content, records
    existing = {d['id']: d for _, d in records()}
    if content_hashes is None: content_hashes = known_content()
    for rel in remote.items():
        try:
            raw=remote.read(rel); h=sha(raw)
            if ledger.get(rel)==h:
                # 未变的远端文件不是重新投递；只回显历史，不自动重开拒收项。
                prior = existing.get(content_hashes.get(h, ''), {})
                if prior:
                    status = prior.get('status')
                    message = ('这份之前已收' if status == 'accepted' else
                               '这份之前已不收；如要重交，请使用新文件名' if status == 'rejected' else '这份已在待确认区')
                    results.append({'file': rel, 'status': 'duplicate', 'id': prior['id'], 'message': message, 'unchanged': True})
                continue
            if rel == challenge_ledger_rel(unit,purpose,recipient):
                import kbpack
                body=raw.decode('utf-8')
                synced=kbpack.sync_used_challenges_ledger(body,source=rel,unit=unit,purpose=purpose,recipient=recipient)
                if synced.get('reexport_hint'): reexport_hint=synced['reexport_hint']
                ledger[rel]=h
                results.append({'file':rel,'status':'synced',**synced})
                continue
            if not rel.endswith('.md'): raise ValueError('只收 Markdown 文件')
            body=raw.decode('utf-8'); meta=validate_item(body)
            if skip_other_units and meta.get('unit', 'trade') != unit:
                continue
            if skip_other_units and len(__import__('trade_common').unit_registry(ROOT)['units']) > 1 and not meta.get('unit'):
                raise ValueError('多业务部交件必须注明 unit；或下载后拖入 Muse交件，由主人选择业务部')
            if meta.get('unit', 'trade') != unit or meta.get('purpose', 'inquiry') != purpose or meta.get('recipient', 'muse') != recipient:
                raise ValueError('交件业务部、用途或接收方不一致')
            previous = existing.get(content_hashes.get(h, ''), {})
            message = None
            if previous and previous.get('status') == 'rejected':
                message = '这份之前已不收；本次重交已重新进入待确认区'
            elif h in content_hashes:
                ledger[rel] = h
                results.append({'file': rel, 'status': 'duplicate', 'id': content_hashes[h],
                                'message': '这份之前已收' if previous.get('status') == 'accepted' else '这份已在待确认区'})
                continue
            ident=meta['source']+'-'+stamp(); folder=inside('os/inbox/pending/'+ident); folder.mkdir(parents=True)
            payload=folder/'payload.md'; payload.write_bytes(raw)
            if sha(payload.read_bytes())!=h: raise ValueError('收件回读失败')
            record={'unit':unit,'purpose':purpose,'recipient':recipient,'id':ident,'source':meta['source'],'category':meta['category'],'created_at':now(),'time':stamp(),'status':'pending','payload':'payload.md','original_name':Path(rel).name,'sha256':h,'requires_owner_confirmation':True}
            write_json(folder/'meta.json',record)
            if content_hashes is not None: content_hashes[h] = ident
            ledger[rel]=h; results.append({'file':rel,'status':'pending','id':ident, **({'message':message} if message else {})})
            existing[ident] = record
            if meta['category']=='心跳':
                match=re.search(r'```json\s*(.*?)```',body,re.S)
                if match:
                    try: write_json(state_dir/(meta['source']+'-heartbeat-received.json'),{'received_at':now(),'source_sha256':h,'reported':json_block(body),'verified':False})
                    except ValueError: pass
        except (OSError, ValueError, UnicodeError) as exc:
            record={'file':rel,'status':'rejected','reason':str(exc),'time':now()}
            append(state_dir/'muse-rejections.jsonl',record); results.append(record)
    write_json(state_dir/'muse-pull.json',ledger)
    out={'results':results,'backlog':backlog(unit=unit)}
    if reexport_hint: out['reexport_hint']=reexport_hint
    return out

def refresh(remote, purpose='inquiry', include_prices=False, confirm_overwrite=False, unit='trade', recipient='muse'):
    state_dir = export_state(unit, purpose, recipient)
    if sync_status().get('authority')!='cloud-copy': raise ValueError('refresh 仅允许 Muse 工作副本；本地正本不接收镜像覆盖')
    scope = export_scope(purpose, include_prices, unit, recipient)
    raw=remote.read(scope['manifest']); mirror=json.loads(raw)
    if mirror.get('scope', {'unit':'trade','purpose':'inquiry','recipient':'muse'}) != export_identity(unit,purpose,recipient):
        raise ValueError('镜像业务部、用途或接收方不一致')
    if mirror.get('purpose', 'inquiry') != purpose:
        raise ValueError('镜像用途不一致；不把报价资料混入询盘范围')
    if not isinstance(mirror.get('files'),dict) or not isinstance(mirror.get('hashes'),dict) or set(mirror['files'])!=set(mirror['hashes']): raise ValueError('镜像文件与 hash 清单不一致')
    if age(mirror.get('marked_at'))>26: raise ValueError('镜像已过期，拒绝刷新')
    # 验证全部文件后才写，源镜像不能放开本工作副本的价格许可。
    own_prices = scope['prices']
    if mirror.get('prices') and not own_prices:
        raise ValueError('镜像含价目；须主人明确选择独立报价用途和价目范围，旧开关不沿用')
    values={}
    for rel,value in mirror['files'].items():
        if not permitted(rel,own_prices,unit,purpose,recipient): raise ValueError('镜像越界：'+rel)
        data=base64.b64decode(value,validate=True)
        if sha(data)!=mirror['hashes'].get(rel): raise ValueError('镜像 hash 不符')
        if rel == unit_rel(unit, root=ROOT) + '/我的系统配置.md':
            from adapt_config import parse_config, INVALID_CONFIG
            body = data.decode('utf-8')
            if body != INVALID_CONFIG:
                parse_config(body)  # 入站敏感/恶意 JSON 硬拦；仅接收固定失效占位。
        values[inside(rel)]=data
    if purpose == 'quote':
        raise ValueError('报价包只供单独限定资料范围读取；禁止 refresh 到询盘工作副本，请另行使用 quote-mirror.json')
    if (ROOT/'os/config/units.json').exists() or (unit,purpose,recipient) != ('trade','inquiry','muse'):
        # 多部工作副本的共享画像/错题本不能被某个部的筛选版覆盖。
        plan = {'status':'DRY_RUN', 'scope':export_identity(unit,purpose,recipient),
                'isolated':True, 'files':len(values), 'overwrite':[],
                'next':'确认后仅新增独立资料快照；不是可运行实例，不改变共享设置、业务正本或开工门新鲜度。'}
        if not confirm_overwrite: return plan
        snapshot = inside(state_dir/'mirror'/stamp())
        snapshot.mkdir(parents=True,exist_ok=False)
        for original,data in values.items():
            target=inside(snapshot/original.relative_to(ROOT))
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as stream: stream.write(data)
            if target.read_bytes()!=data: raise ValueError('独立资料快照回读失败')
        write_json(snapshot/'manifest.json',mirror)
        write_json(state_dir/'mirror-snapshot.json',{'scope':export_identity(unit,purpose,recipient),
            'path':snapshot.relative_to(ROOT).as_posix(),'sha256':sha(raw),'imported_at':now()})
        return {'status':'SNAPSHOT_IMPORTED','scope':export_identity(unit,purpose,recipient),
                'refreshed':len(values),'snapshot':snapshot.relative_to(ROOT).as_posix(),
                'runtime_ready':False,'next':'独立资料快照已回读；不是可运行实例。多部工具从本地正本运行，不能据快照声称开工门就绪。'}
    old=read_json(state_dir/'muse-mirror-files.json').get('files',{})
    retired=[]
    for rel,h in old.items():
        if rel not in mirror['files']:
            if not (permitted(rel,True,unit,'quote',recipient) or permitted(rel,False,unit,purpose,recipient)
                    or held_back(safe_rel(rel))): raise ValueError('历史镜像清单越界')  # 旧版发过、现改留本地的可撤回
            target=inside(rel)
            if target.is_file() and sha(target.read_bytes())!=h: raise ValueError('撤回项已被工作副本修改，请先处理冲突：'+rel)
            if target.is_file(): retired.append(target)
    changed = {p: data for p, data in values.items() if not p.is_file() or p.read_bytes() != data}
    plan = {'status': 'DRY_RUN', 'overwrite': [p.relative_to(ROOT).as_posix() for p in changed if p.exists()],
            'create': [p.relative_to(ROOT).as_posix() for p in changed if not p.exists()],
            'retire': [p.relative_to(ROOT).as_posix() for p in retired],
            'next': '先核对清单；主人明确同意后加 --confirm-overwrite 执行，执行前备份到 os/state/backup/。'}
    if not confirm_overwrite:
        return plan
    backup=inside(state_dir/'backup'/('refresh-'+stamp()))
    # 全部旧文件先备份并回读，再修改任何入口或流程文件。
    for p in list(changed) + retired:
        if p.exists():
            b=inside(backup/p.relative_to(ROOT)); b.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,b)
            if b.read_bytes() != p.read_bytes():
                raise ValueError('刷新备份回读失败：' + str(p.relative_to(ROOT)))
    for rel in ('muse-mirror-files.json', 'SYNC-STATUS.json'):
        p = inside(state_dir / rel)
        if p.exists():
            b = inside(backup / 'os/state' / rel); b.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, b)
    for p in retired:
        p.unlink()
    for p,data in changed.items():
        p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(data)
        if p.read_bytes() != data:
            raise ValueError('刷新写后回读失败；原文件备份在 ' + str(backup.relative_to(ROOT)))
    write_json(state_dir/'muse-mirror-files.json',{'files':mirror['hashes'],'time':now()})
    state=sync_status(unit,purpose,recipient); state.update(marked_at=mirror['marked_at'],mirror_sha256=sha(raw),channel=remote.channel,remote=remote.location)
    write_json(state_dir/'SYNC-STATUS.json',state)
    return {'refreshed':len(changed),'backup':backup.relative_to(ROOT).as_posix(),'next':'render 只生成三段候选，交主人决定是否贴；不改已有设置，主人明说帮我贴才先全文回读备份到私密目录并展示，贴后真实回显核对'}

def policy_allows(rel, unit='trade'):
    unit_dir(unit, root=ROOT)
    safe_rel(rel)
    policy=read_json(ROOT/'os/config/muse-directwrite-policy.json')
    # 规则、技能、主人资料即使误配也不能由设备通道改写。
    safe_roots=(('os/inbox/pending/' if unit == 'trade' else 'os/inbox/pending/' + unit + '-'),unit_rel(unit,root=ROOT)+'/outputs/muse-drafts/')
    return any(rel.startswith(x) for x in safe_roots) and any(rel.startswith(x) for x in policy.get('allowed_prefixes',[]) if x.endswith('/'))

def device_files(unit='trade'):
    current = unit_rel(unit, root=ROOT) + '/'
    result={}
    excluded=('os/state/backup/','os/state/muse-directwrite','os/state/muse-review','os/state/muse-incidents')
    for p in ROOT.rglob('*'):
        rel=p.relative_to(ROOT).as_posix()
        if rel.startswith(('trade/', 'units/')) and not rel.startswith((current, 'trade/knowledge/')): continue
        if rel.startswith(('os/state/units/', 'os/state/exports/')): continue
        if unit != 'trade' and rel.startswith('os/inbox/pending/') and not rel.startswith('os/inbox/pending/' + unit + '-'): continue
        if any(x in p.parts for x in ('.git','.claude','.agents','.gemini','__pycache__')) or any(rel.startswith(x) for x in excluded): continue
        if p.is_symlink(): result[rel]={'symlink':str(p.readlink())}
        elif p.is_file(): result[rel]={'sha256':sha(p.read_bytes())}
    return result

def checkpoint(unit='trade', purpose='inquiry', recipient='muse'):
    from receive import lock
    with lock():
        return _checkpoint(unit, purpose, recipient)

def _checkpoint(unit='trade', purpose='inquiry', recipient='muse'):
    state_dir = export_state(unit, purpose, recipient)
    existing=read_json(state_dir/'muse-directwrite-session.json')
    if existing.get('status')=='open': raise ValueError('已有待复查设备会话，先运行 muse_review.py')
    sid=stamp(); base=inside(state_dir/'backup'/sid); base.mkdir(parents=True)
    files=device_files(unit)
    for rel,info in files.items():
        if 'sha256' in info:
            dst=inside(base/rel); dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(inside(rel),dst)
    write_json(base/'manifest.json',files)
    write_json(state_dir/'muse-directwrite-session.json',{'scope':export_identity(unit,purpose,recipient),'id':sid,'status':'open','time':now(),'manifest_sha256':sha((base/'manifest.json').read_bytes())})
    return {'session':sid,'baseline_files':len(files)}

def device_write(target, source, unit='trade', purpose='inquiry', recipient='muse'):
    state_dir = export_state(unit, purpose, recipient)
    session=read_json(state_dir/'muse-directwrite-session.json')
    if session.get('status')!='open': raise ValueError('先 checkpoint 建立备份基线')
    safe_rel(target)
    if not policy_allows(target,unit):
        append(state_dir/'muse-incidents.jsonl',{'time':now(),'path':target,'action':'blocked-before-write','reason':'政策范围外'})
        raise ValueError('越界写入已拦截')
    dst=inside(target)
    if dst.exists(): raise ValueError('设备通道只新增，不覆盖；改稿使用新文件名')
    src=Path(source)
    if not src.is_file() or src.is_symlink(): raise ValueError('来源必须为普通文件')
    raw=src.read_bytes(); dst.parent.mkdir(parents=True,exist_ok=True)
    with dst.open('xb') as f:f.write(raw)
    actual=sha(dst.read_bytes())
    if actual!=sha(raw): raise ValueError('设备写后回读失败')
    record={'session':session['id'],'time':now(),'path':target,'sha256':actual,'review':'pending'}
    append(state_dir/'muse-directwrite.log',record)
    return record

def adopt(source):
    source=Path(source).expanduser().resolve()
    if source==ROOT or ROOT in source.parents or source in ROOT.parents: raise ValueError('接管源不得与目标重叠')
    state=read_json(source/'os/state/SYNC-STATUS.json')
    if state.get('authority')!='cloud-trial': raise ValueError('仅接管云端试用正本')
    # 所有冲突先检查；不覆盖目标主人资料，不拷密钥与平台设置。
    candidates=[]
    installed=read_json(ROOT/'os/.installed-hashes.json')
    cloud_installed=read_json(source/'os/.installed-hashes.json')
    baseline=read_json(ROOT/'os/state/install-baseline.json')
    if 'files' in cloud_installed: cloud_installed=cloud_installed['files']
    if 'files' in installed: installed=installed['files']
    for p in source.rglob('*'):
        rel=p.relative_to(source); name=rel.as_posix()
        if any(x.startswith('.') or x=='__pycache__' for x in rel.parts) and name not in ('os/.installed-hashes.json','os/.seeds-installed.json'): continue
        if SENSITIVE.search(name) and name!='trade/company-profile/price-tiers.md': continue
        if name.startswith(('os/local/','os/state/backup/','os/state/engine-backups/')): continue
        if name in ('os/state/install-baseline.json', 'os/state/install.log', 'os/state/upgrade-in-progress.json',
                    'os/state/skills-manifest.json', 'os/state/entry-origins.json', 'os/state/preserved-settings.json'):
            continue
        if p.is_symlink():
            if name=='os/skills/shared' and str(p.readlink())=='_vendor-shared': continue
            raise ValueError('接管源不接受符号链接：'+name)
        if not p.is_file() or name=='os/state/SYNC-STATUS.json': continue
        dst=inside(rel)
        if dst.exists() and dst.read_bytes()!=p.read_bytes():
            oldhash=installed.get(name) or baseline.get(name)
            if isinstance(oldhash,dict): oldhash=oldhash.get('sha256')
            # 已安装模板未被主人改过的可从云端接管；工具与衍生入口保留本地新版。
            if name in ('AGENTS.md','CLAUDE.md','GEMINI.md','MUSE.md','GROKBOT.md','VERSION','os/.installed-hashes.json'):
                continue
            if name.startswith(('os/bin/','os/kernel/','os/skills/')):
                # 云端仍是原模板时保留本地新版；云端主人改稿只能覆盖本地未改模板。
                if cloud_installed.get(name)==sha(p.read_bytes()): continue
                if not oldhash or sha(dst.read_bytes())!=oldhash:
                    raise ValueError('云端规则或技能改动冲突，请先保全并合并：'+name)
            if name=='os/answers.json':
                if read_json(dst).get('owner')!=read_json(p).get('owner'): raise ValueError('接管双方主人身份不一致')
            elif oldhash and sha(dst.read_bytes())==oldhash: pass
            else: raise ValueError('接管冲突，保留两边原件：'+name)
        candidates.append((p,dst))
    backup=inside(STATE/'backup'/('adopt-'+stamp()))
    for p,dst in candidates:
        if dst.exists() and dst.read_bytes()!=p.read_bytes():
            old=inside(backup/dst.relative_to(ROOT));old.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dst,old)
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
        if sha(dst.read_bytes())!=sha(p.read_bytes()): raise ValueError('接管回读失败')
    alias=ROOT/'os/skills/shared'
    if (ROOT/'os/skills/_vendor-shared').is_dir() and not alias.exists():
        try:
            alias.symlink_to('_vendor-shared',target_is_directory=True)
        except OSError:
            shutil.copytree(ROOT/'os/skills/_vendor-shared', alias)
    state.update(authority='local',adopted_at=now(),marked_at=None,backup_source='cloud-trial-export')
    write_json(STATE/'SYNC-STATUS.json',state)
    return {'adopted':len(candidates),'authority':'本地唯一正本','cloud_action':'云端停止写正本；改 cloud-copy 后刷新镜像；未确认停写前不得双边作业'}

def remember_channel(channel):
    """主人明确指定通道并发布成功后记下选择，收件才会去取；以后改回 none 就停用。"""
    path=inside('os/answers.json'); data=read_json(path)
    if channel in ('github','folder') and data and data.get('muse_channel','none')=='none':
        data['muse_channel']=channel; write_json(path,data)

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('publish','pull','refresh'):
        a=sub.add_parser(cmd); a.add_argument('--channel',choices=['github','folder','device']); a.add_argument('--remote')
        if cmd in ('publish', 'refresh'):
            a.add_argument('--purpose', choices=['inquiry', 'quote'], default='inquiry')
            a.add_argument('--include-prices', action='store_true', help='主人明确同意仅报价包包含价目；不修改旧配置')
        if cmd == 'refresh':
            a.add_argument('--confirm-overwrite', action='store_true', help='主人核对干跑清单并同意后才覆盖')
    sub.add_parser('status'); sub.add_parser('checkpoint')
    a=sub.add_parser('write'); a.add_argument('--target',required=True); a.add_argument('--file',required=True)
    a=sub.add_parser('adopt'); a.add_argument('--source',required=True)
    for parser in sub.choices.values():
        parser.add_argument('--unit', default=None)
        parser.add_argument('--recipient', default='muse')
        if '--purpose' not in parser._option_string_actions:
            parser.add_argument('--purpose', choices=['inquiry','quote'], default='inquiry')
    a=parse_export_args(p, write=lambda a: a.cmd != "status")
    export_identity(a.unit,a.purpose,a.recipient)
    if a.cmd=='status':
        import kbpack
        ch_st=kbpack.challenge_status(unit=a.unit,purpose=a.purpose,recipient=a.recipient)
        result={'sync':sync_status(a.unit,a.purpose,a.recipient),'backlog':backlog(unit=a.unit),'settings':__import__('muse_setup').status(unit=a.unit,purpose=a.purpose,recipient=a.recipient)}
        if ch_st is not None:
            result['challenges']=ch_st
            if ch_st.get('low'): result['reexport_hint']=ch_st['hint']
    elif a.cmd=='checkpoint':result=checkpoint(a.unit,a.purpose,a.recipient)
    elif a.cmd=='write':result=device_write(a.target,a.file,a.unit,a.purpose,a.recipient)
    elif a.cmd=='adopt':
        if a.unit != 'trade' or a.purpose != 'inquiry' or a.recipient != 'muse': raise ValueError('adopt 是全实例接管，不能限定某部或用途')
        result=adopt(a.source)
    else:
        state=sync_status(); channel=a.channel or answers().get('muse_channel','none')
        if channel=='none': raise ValueError('Muse 桥未启用；问答 muse_channel 默认 none，配置后再运行')
        location=a.remote or state.get('remote')
        if not location: raise ValueError('首次运行须 --remote 主人私有仓或网盘目录')
        remote=Remote('folder' if channel=='device' else channel,location)
        result = pull(remote, a.unit, a.purpose, a.recipient) if a.cmd == 'pull' else refresh(remote, a.purpose, a.include_prices, a.confirm_overwrite, a.unit, a.recipient) if a.cmd == 'refresh' else publish(remote, a.purpose, a.include_prices, a.unit, a.recipient)
    if a.cmd=='publish' and a.purpose=='inquiry': remember_channel(a.channel)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 1 if any(x.get('status')=='rejected' for x in result.get('results',[])) else 0

if __name__=='__main__': sys.exit(main_guard(main))
