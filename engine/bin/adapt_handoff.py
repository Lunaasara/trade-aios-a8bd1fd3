#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""标准委派单与非执行方回执；本地完整性校验不声称平台身份认证。"""
import datetime as dt
import json
import re
import uuid
from trade_common import ROOT, inside, digest, save_json, unit_state_dir, unit_dir


def delegate(ident, source, executor, goal=None, facts=None, deadline=None, forbidden=None, return_to=None, run_id=None, unit="trade"):
    unit_dir(unit,ROOT)
    import adapt
    spec=adapt.contract(ident)
    if source not in adapt.ENGINES or executor not in adapt.ENGINES: raise ValueError('委派来源或执行方未登记')
    deadline=deadline or (dt.datetime.now(dt.timezone.utc)+dt.timedelta(days=1)).isoformat()
    due=dt.datetime.fromisoformat(deadline)
    if not due.tzinfo or due<=dt.datetime.now(dt.timezone.utc):raise ValueError('截止须是带时区的未来时间')
    facts=facts if facts is not None else [{'fact':spec['goal'],'source':'os/adapt/contracts/'+ident+'.yaml'}]
    if not isinstance(facts,list) or not facts:raise ValueError('缺已知事实与来源')
    for fact in facts:
        if not fact.get('fact') or not fact.get('source'):raise ValueError('事实必须带来源')
        p=inside(fact['source'])
        if not p.is_file():raise ValueError('事实来源不存在')
        fact['source_sha256']=digest(p)
    did='delegate-'+uuid.uuid4().hex
    return_to=return_to or 'os/inbox/pending/'+did+'-return'
    location=inside(return_to,ROOT/'os/inbox/pending')
    # 单独的回交件，不得覆盖委派单。
    if location.exists():raise ValueError('回交位置已存在')
    row={'unit':unit,'id':did,'contract':ident,'source':source,'executor':executor,'goal':goal or spec['goal'],
         'known_facts':facts,'assertions':spec['assertions'],'deadline':deadline,
         'forbidden':list(dict.fromkeys(spec['bottom_line']+['禁止对外发送、付款、删除源件、修改权限','禁止执行方自签验收']+(forbidden or []))),
         'return_to':location.relative_to(ROOT).as_posix(),'run_id':run_id,'created_at':adapt.now()}
    folder=inside(ROOT/'os/inbox/pending'/did);folder.mkdir(parents=True)
    save_json(folder/'payload.json',row)
    meta={'unit':unit,'id':did,'type':'delegation','source':source,'status':'pending','time':row['created_at'],'created_at':row['created_at'],
          'payload':'payload.json','original_name':did+'.json','sha256':digest(folder/'payload.json')}
    save_json(folder/'meta.json',meta)
    save_json(inside(unit_state_dir(unit,ROOT)/'delegations'/(did+'.json')),dict(row,payload_sha256=meta['sha256']))
    adapt.log(dict(event='delegate',**row),unit=unit)
    return dict(row,delegation=folder.relative_to(ROOT).as_posix())


def validate_return(folder, meta, payload, unit="trade"):
    unit_dir(unit,ROOT)
    if meta.get("unit", "trade") != unit: raise ValueError("回交业务部不一致")
    import adapt
    import muse_gate
    did=meta.get('delegation_id','')
    if not re.fullmatch(r'delegate-[a-f0-9]{32}',did):raise ValueError('回交缺对应委派单号')
    registered=inside(unit_state_dir(unit,ROOT)/'delegations'/(did+'.json'))
    if not registered.is_file():raise ValueError('委派单未登记')
    task=adapt.read(registered)
    if task.get('unit', 'trade') != unit: raise ValueError('委派与回交业务部不一致')
    original=inside(ROOT/'os/inbox/pending'/did/'payload.json')
    unsigned=dict(task);expected=unsigned.pop('payload_sha256')
    if digest(original)!=expected or adapt.read(original)!=unsigned:raise ValueError('委派单已改变')
    if folder!=inside(task['return_to']) or meta.get('source')!=task['executor']:raise ValueError('回交位置或执行方不匹配')
    review_path=inside(meta.get('review_receipt',''))
    if not review_path.is_file():raise ValueError('缺非执行方签的回执')
    review=adapt.read(review_path); reviewer=review.get('source')
    if reviewer not in adapt.ENGINES or reviewer==task['executor'] or review.get('type')!='review':raise ValueError('回执须由非执行方签署')
    draft=inside(meta.get('review_draft',''));lines=draft.read_text(encoding="utf-8").splitlines()
    binding={'delegation_id':did,'delegation_sha256':expected,'artifact_sha256':digest(payload),
             'executor':task['executor'],'reviewer':reviewer,'verdict':'PASS'}
    if any(k+': '+v not in lines for k,v in binding.items()):raise ValueError('审查正文未绑定委派单、成品及裁定')
    for assertion in task['assertions']:
        if 'assertion:'+assertion+': PASS' not in lines:raise ValueError('审查缺验收断言：'+assertion)
    old=muse_gate.ENGINE
    try:
        muse_gate.ENGINE=reviewer
        if muse_gate.verify(review_path,draft,unit=unit,purpose=review.get('purpose','inquiry'),recipient=review.get('recipient','muse'))['verdict']!='PASS':raise ValueError('回执未登记、失效或被篡改')
    finally:muse_gate.ENGINE=old
    return {'delegation_id':did,'reviewer':reviewer,'review_receipt':review_path.relative_to(ROOT).as_posix()}


def required_return(folder, meta, unit="trade"):
    # 即使元数据漏填或改 type，已分配的回交位置仍须走验收。
    for path in (unit_state_dir(unit,ROOT)/'delegations').glob('*.json'):
        task=json.loads(path.read_text(encoding="utf-8"))
        if folder==inside(task['return_to']):return True
    return meta.get('type')=='delegation-return' or bool(meta.get('delegation_id'))
