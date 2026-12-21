#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""期望→观察→可逆修复→复查；不能自动裁定业务冲突、回显或权限。"""
import contextlib
import io
import json
import re
import shutil
import uuid
from pathlib import Path
from trade_common import ROOT, inside, digest, save_json, unit_dir, unit_state_dir
from muse_common import STATE, now, append, read_json


class SkipCheck(Exception):
    """缺少前置条件时跳过，写明原因而不误报 PENDING。"""


class FailCheck(Exception):
    """检查明确失败且无法自动修复。"""


def backup(paths, label, unit="trade"):
    folder=inside(unit_state_dir(unit, ROOT)/'reconcile-backups'/(label+'-'+uuid.uuid4().hex))
    manifest={}
    for raw in paths:
        p=inside(raw);rel=p.relative_to(ROOT).as_posix()
        manifest[rel]={'existed':p.exists()}
        if p.is_file():
            dest=folder/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
            manifest[rel]['sha256']=digest(p)
        elif p.exists():raise ValueError('只备份普通文件：'+rel)
    save_json(folder/'manifest.json',manifest)
    return folder.relative_to(ROOT).as_posix()


def pending(key, detail, unit="trade"):
    import hashlib
    ident='reconcile-'+hashlib.sha256((unit+":"+key).encode()).hexdigest()[:20]
    folder=inside(ROOT/'os/inbox/pending'/ident)
    meta=read_json(folder/'meta.json')
    if meta.get('status') in ('pending','processing'):return folder.relative_to(ROOT).as_posix()
    if folder.exists():
        ident+='-'+uuid.uuid4().hex[:8];folder=inside(ROOT/'os/inbox/pending'/ident)
    folder.mkdir(parents=True)
    save_json(folder/'payload.json',{'check':key,'reason':detail,'next':'核对来源并补回执；不自动修改业务事实或权限','time':now()})
    save_json(folder/'meta.json',{'id':ident,'source':'local:health','type':'reconcile','unit':unit,'status':'pending',
             'time':now(),'created_at':now(),'payload':'payload.json','original_name':ident+'.json',
             'sha256':digest(folder/'payload.json')})
    return folder.relative_to(ROOT).as_posix()


def observe(name, specs, unit="trade"):
    import sync_engines as sync
    import engine_setup
    if name=='entries':
        if not (ROOT/'os/kernel/frontdoor.md').is_file() or not (ROOT/'os/kernel/engine-blocks.json').is_file():
            raise SkipCheck('缺前门正本或引擎块配置')
        warnings = sync.entry_warnings()
        if warnings:
            raise ValueError('黄色告警：' + '；'.join(warnings))
        drift=[rel for rel,body in sync.rendered().items() if not sync.entry_matches(rel,body)]
        return not drift,drift
    if name=='skills':
        if not (ROOT/'os/skills').is_dir():raise SkipCheck('缺技能源目录 os/skills')
        if not (STATE/'skills-manifest.json').is_file():raise SkipCheck('尚未生成技能指纹清单')
        manifest=read_json(STATE/'skills-manifest.json');actual=sync.fingerprint(ROOT/'os/skills')
        if not actual or manifest.get('files')!=actual:raise ValueError('技能源与登记指纹不符；需核对正本，不能自动认领新源')
        if manifest.get('targets')!=sync.DESTS:raise ValueError('技能目标登记不完整')
        drift=[]
        for rel in sync.DESTS:
            dst=ROOT/rel
            if dst.is_symlink():
                if dst.resolve()!=(ROOT/'os/skills').resolve():raise ValueError('技能链接指向未登记位置：'+rel)
            else:
                inside(dst)
                if sync.fingerprint(dst)!=actual:drift.append(rel)
        return not drift,drift
    if name in ('muse_render','grok_render'):
        engine=name.split('_')[0]
        answers_path=ROOT/'os/answers.json'
        if not answers_path.is_file():raise SkipCheck('缺少 os/answers.json')
        selected=read_json(answers_path).get('engines','')
        if engine not in re.split(r'[,，\s]+',str(selected)):raise SkipCheck('未选择此引擎：'+engine)
        engine_setup.configure(engine);st=engine_setup.status()
        if st['status']=='READY':return True,'READY'
        if st['status']=='DRIFT':
            if 'MISSING' in engine_setup.sources().values():raise FailCheck(engine+' 编译来源缺失')
            return False,'DRIFT'
        if (STATE/(engine+'-settings-echo.json')).is_file():
            raise ValueError(engine+' 本地渲染已更新，原平台设置回显已失效，须重新回显')
        raise SkipCheck(engine+' 本地渲染已就绪，尚未完成外部平台设置回显（AWAITING_SETTINGS_ECHO）')
    if name=='crm':
        import crm_store as crm
        if not (unit_dir(unit,ROOT)/'clients').is_dir():raise SkipCheck('缺少客户目录 trade/clients')
        if crm.table_changes(unit=unit):raise ValueError('CRM 表有未同步编辑；保留原件，需三方合并后写回')
        if crm.load_state(unit=unit).get('conflicts'):raise ValueError('CRM 有未处理冲突')
        cards={crm.key(r):r for r in crm.card_rows(unit=unit)}
        expected=crm.load_state(unit=unit).get('baseline',{})
        return crm.table_path(unit).exists() and cards==expected,'客户卡与总表共同基线'
    if name=='send_gate':
        answers_path=ROOT/'os/answers.json'
        if not answers_path.is_file():raise SkipCheck('缺少 os/answers.json')
        policy_path=ROOT/'os/kernel/send-gate.md'
        if not policy_path.is_file():raise SkipCheck('缺少 os/kernel/send-gate.md')
        answers=read_json(answers_path)
        if answers.get('automation_level') not in ('L0+L2','L0+L1+L2','L2-only'):raise ValueError('发送闸配置非法；不自动修改主人权限')
        for spec in specs:
            expected=spec['desired_state']['send_gate']
            if expected not in ('L1','L2') or spec['send_gate']!=expected:raise FailCheck('发送级别偏离契约期望：'+spec['id'])
        policy=inside(policy_path).read_text(encoding='utf-8')
        if not all(x in policy for x in ('L1','L2','人审')):raise FailCheck('发送规则缺少人审底线')
        # 实际执行门也回放，不能只看文件名和配置存在。
        import adapt_evals
        for spec in specs:
            result=adapt_evals.admission(spec['id'],'codex-native')
            if result['status']!='PASS':raise FailCheck('发送/协议考题未通过：'+spec['id'])
        expected={s['id']:s['send_gate'] for s in specs}
        desired={'automation_level':answers['automation_level'],'contracts':expected,'human_review_required':True}
        return read_json(STATE/'send-gates.json')==desired,desired
    if name=='schedule':
        import schedule
        jobs=read_json(STATE/'schedules.json').get('jobs',{})
        if not jobs:raise SkipCheck('未选择定时任务；不自动启用')
        if schedule.sys.platform!='darwin' and any(st=='已加载' for st in jobs.values()):
            raise SkipCheck('当前系统非 macOS，无法检查/恢复 launchd 定时任务')
        drift=[]
        for job,status in jobs.items():
            if job not in schedule.SPECS or status not in ('已加载','未启用'):raise FailCheck('调度登记非法：'+job)
            active=schedule.active(job)
            if status=='已加载' and not active:drift.append(job)
            if status=='未启用' and active:raise FailCheck('已停用任务仍运行：'+job+'；需核对调度器')
        return not drift,drift
    raise FailCheck('未知期望检查：'+name)


def repair(name, detail, unit="trade"):
    import sync_engines as sync
    if name=='entries':
        saved=backup([ROOT/rel for rel in detail],name)
        sync.generate(preserve_existing=True)  # 只修复补充候选，不重写主人已有入口
        return saved
    if name=='skills':
        hashes=read_json(STATE/'skills-manifest.json')['files'];files=[]
        for rel in detail:
            target=ROOT/rel;actual=sync.fingerprint(target)
            if set(actual)-set(hashes):raise ValueError('技能副本有未登记文件，保留并转收件门：'+rel)
            files += [inside(target/f) for f,h in hashes.items() if actual.get(f)!=h]
        saved=backup(files,name)
        for p in files:
            rel=next(r for r in sync.DESTS if p.is_relative_to(ROOT/r))
            source=inside(ROOT/'os/skills'/p.relative_to(ROOT/rel));p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,p)
        return saved
    if name in ('muse_render','grok_render'):
        if detail!='DRIFT':raise ValueError('本地渲染有效，仍缺平台设置回显；不能自动伪造')
        import engine_setup
        engine=name.split('_')[0];engine_setup.configure(engine)
        folder=ROOT/'os'/engine/'export'
        saved=backup([folder/x for x in ('soul.md','memory.md','instructions.md','manifest.json')],name)
        engine_setup.render();return saved
    if name=='crm':
        import crm_store as crm
        with crm.write_lock(unit=unit):
            ok,_=observe('crm',[],unit=unit)
            if ok:return None
            table=crm.table_path(unit)
            saved=backup([table,table.with_suffix('.xlsx'),table.with_suffix('.rules.json'),crm.state_path(unit)],name,unit=unit)
            crm.refresh_view(unit=unit)
        return saved
    if name=='send_gate':
        saved=backup([STATE/'send-gates.json'],name);save_json(inside(STATE/'send-gates.json'),detail);return saved
    if name=='schedule':
        import schedule
        from health import probe
        if schedule.sys.platform!='darwin':raise ValueError('当前系统不能恢复 launchd；需原调度器处理')
        # 只有实例已登记启用的任务才恢复；schedule enable 还会拒绝覆盖不同任务。
        saved=backup([STATE/'schedules.json'],name)
        for job in detail:
            path=Path.home()/'Library/LaunchAgents'/(schedule.PREFIX+'.'+job+'.plist')
            if path.is_symlink():raise ValueError('调度文件不允许符号链接')
            if path.exists():
                dest=inside(ROOT/saved/('launchd-'+job+'.plist'));shutil.copy2(path,dest)
            ok,reason=probe('schedule.py','enable',job)
            if not ok:raise ValueError(reason)
        return saved
    raise ValueError('没有安全修复方法')


def reconcile(unit="trade"):
    import adapt
    import fcntl
    lock=inside(unit_state_dir(unit,ROOT)/'reconcile.lock');lock.parent.mkdir(parents=True,exist_ok=True)
    with lock.open('a') as stream:
        fcntl.flock(stream,fcntl.LOCK_EX)
        return _reconcile(adapt,unit=unit)


def _reconcile(adapt,unit="trade"):
    state=unit_state_dir(unit,ROOT)
    specs=[adapt.contract(p.stem) for p in sorted(adapt.BASE.joinpath('contracts').glob('*.yaml'))]
    results={};contracts=[]
    for spec in specs:
        checks=spec.get('desired_state',{}).get('checks',[])
        if not checks:checks=['missing-desired-state']
        for name in checks:
            if name in results:continue
            record={'check':name,'time':now(),'status':'OK','repaired':False}
            try:
                ok,detail=observe(name,specs,unit=unit);record['observed']=detail
                if not ok:
                    record['backup']=repair(name,detail,unit=unit);record['repaired']=True
                    try:
                        ok,detail=observe(name,specs,unit=unit);record['readback']=detail
                    except SkipCheck as exc:
                        raise ValueError(str(exc))
                    if not ok:raise FailCheck('本地修复后仍未通过：'+str(detail))
                    record['status']='FIXED'
            except SkipCheck as exc:
                record.update(status='SKIPPED',reason=str(exc))
            except FailCheck as exc:
                record.update(status='FAIL',reason=str(exc))
            except (OSError,ValueError,KeyError,TypeError) as exc:
                record.update(status='PENDING',reason=str(exc))
                record['inbox']=pending(name,str(exc),unit=unit)
            append(inside(state/'reconcile-log.jsonl'),record);results[name]=record
        statuses=[results[n]['status'] for n in checks]
        if 'FAIL' in statuses:cstatus='FAIL'
        elif 'PENDING' in statuses:cstatus='PENDING'
        elif all(s=='SKIPPED' for s in statuses):cstatus='SKIPPED'
        else:cstatus='PASS'
        entry={'contract':spec['id'],'checks':checks,'status':cstatus}
        skipped={n:results[n]['reason'] for n in checks if results[n]['status']=='SKIPPED'}
        if skipped:entry['skipped']=skipped
        failed={n:results[n]['reason'] for n in checks if results[n]['status'] in ('FAIL','PENDING')}
        if failed:entry['reasons']=failed
        contracts.append(entry)
    cstatuses=[c['status'] for c in contracts]
    if 'FAIL' in cstatuses:overall='FAIL'
    elif 'PENDING' in cstatuses:overall='PENDING'
    elif contracts and all(s=='SKIPPED' for s in cstatuses):overall='SKIPPED'
    else:overall='PASS'
    report={'time':now(),'status':overall,'contracts':contracts,'checks':list(results.values())}
    save_json(inside(state/'reconcile-latest.json'),report)
    return report
