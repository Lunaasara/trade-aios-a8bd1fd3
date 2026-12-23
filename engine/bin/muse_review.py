#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。本地逐条核对配对会话；不把内容自审冒充人工审查。"""
import sys
sys.dont_write_bytecode = True
import argparse
import os
from platform_compat import replace_file
from muse_bridge import device_files, policy_allows
from muse_common import *
from trade_common import main_guard

def review(unit='trade', purpose='inquiry', recipient='muse'):
    state_dir = export_state(unit, purpose, recipient)
    session=read_json(state_dir/'muse-directwrite-session.json')
    if session.get('status')!='open': return {'status':'NO_OPEN_SESSION','rows':[]}
    base=inside(state_dir/'backup'/session['id']); manifest=base/'manifest.json'
    if sha(manifest.read_bytes())!=session.get('manifest_sha256'): raise ValueError('备份清单改变，停止复查并保留现场')
    old=read_json(manifest); current=device_files(unit)
    logs=[json.loads(line) for line in text(state_dir/'muse-directwrite.log').splitlines() if line.strip()]
    logs=[r for r in logs if r.get('session')==session['id']]
    logged={r['path']:r for r in logs}; results=[]
    for rel in sorted(set(old)|set(current)|set(logged)):
        before=old.get(rel); after=current.get(rel); log=logged.get(rel)
        if before==after and not log: continue
        allowed=bool(policy_allows(rel,unit) and not before and log and after and log['sha256']==after.get('sha256'))
        # 只豁免落点顶层的普通新文件；已有文件、子目录和符号链接仍按原规则复查。
        drop_new = (not before and after and 'sha256' in after
                    and Path(rel).parent == Path('Muse交件')
                    and not any(p.is_symlink() for p in (ROOT / rel, ROOT / 'Muse交件')))
        allowed = allowed or bool(drop_new)
        if allowed:
            results.append({'path':rel,'result':'CONTENT_REVIEW_PENDING','sha256':after['sha256']})
            continue
        # 不沿符号链接写入；先处理作为祖先的越界链接。原链接按备份恢复，不读取目标。
        p=ROOT/rel
        for parent in reversed(p.parents):
            if parent==ROOT or ROOT not in parent.parents: continue
            if parent.is_symlink(): parent.unlink()
        if p.is_symlink(): p.unlink()
        if p.is_dir() and not p.is_symlink():
            quarantine=inside(base/'quarantine-directories'/stamp()/rel)
            quarantine.parent.mkdir(parents=True,exist_ok=True); replace_file(p,quarantine)
        if before and 'sha256' in before:
            saved=inside(base/rel)
            if sha(saved.read_bytes())!=before['sha256']: raise ValueError('备份内容改变：'+rel)
            p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(saved.read_bytes())
        elif before and 'symlink' in before:
            p.parent.mkdir(parents=True,exist_ok=True)
            try:
                p.symlink_to(before['symlink'])
            except OSError as exc:
                # 恢复任意链接不能改为复制：会读取未知目标并改变原始语义。
                raise ValueError('无法恢复原有链接，已保留备份和未结束会话；请在支持链接的环境重试：'+rel) from exc
        elif p.is_file():
            quarantined=inside(base/'quarantine'/rel); quarantined.parent.mkdir(parents=True,exist_ok=True); replace_file(p,quarantined)
        record={'time':now(),'path':rel,'result':'ROLLED_BACK','reason':'越界、未登记、覆盖原件或写后改变'}
        append(state_dir/'muse-incidents.jsonl',record); results.append(record)
    session.update(status='reviewed',reviewed_at=now())
    write_json(state_dir/'muse-directwrite-session.json',session)
    result={'time':now(),'session':session['id'],'rows':results,'status':'INCIDENT' if any(r['result']=='ROLLED_BACK' for r in results) else 'MACHINE_REVIEWED','meaning':'合规文件仍待本地内容复核'}
    append(state_dir/'muse-review.jsonl',result)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--unit',default=None);parser.add_argument('--purpose',choices=['inquiry','quote'],default='inquiry');parser.add_argument('--recipient',default='muse')
    a=parse_export_args(parser)
    result=review(a.unit,a.purpose,a.recipient); print(json.dumps(result,ensure_ascii=False,indent=2)); return int(result['status']=='INCIDENT')

if __name__=='__main__':sys.exit(main_guard(main))
