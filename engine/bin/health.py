#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。十一项健康检查；只修派生物，不能自动改规则、技能和主人资料。"""
import sys
sys.dont_write_bytecode = True
import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
from muse_common import *
from trade_common import main_guard


def probe(tool,*args):
    p=ROOT/'os/bin'/tool
    if not p.exists(): return False,'缺少执行件'
    r=subprocess.run([sys.executable,'-B',str(p),*args],cwd=ROOT,capture_output=True,text=True,timeout=60)
    return r.returncode==0,(r.stdout+r.stderr)[-1200:]

def exam_records():
    records=[]
    for block in re.findall(r'```json\s*(.*?)```',text(ROOT/'os/memory/exam-log.md'),re.S):
        try:records.append(json.loads(block))
        except ValueError:continue
    return records

def measure():
    from sync_engines import fingerprint as skill_fingerprint
    from muse_setup import status
    rows=[]
    def item(name,points,detail):rows.append({'name':name,'score':points,'max':10,'color':'green' if points==10 else 'yellow' if points>=5 else 'red','detail':detail})
    ok,detail=probe('sync_engines.py','check')
    from sync_engines import entry_warnings
    warnings = entry_warnings()
    item('规则一致',5 if warnings else 10 if ok else 0, '；'.join(warnings) if warnings else detail)
    actual=skill_fingerprint(ROOT/'os/skills'); manifest=read_json(STATE/'skills-manifest.json')
    item('技能指纹',10 if actual and manifest.get('files')==actual else 0,'按安装登记表核对技能源文件')
    active=enabled(); muse=status() if active else {'status':'DISABLED'}; sync=sync_status()
    item('Muse 渲染漂移',10 if not active or muse['status']=='READY' else 5 if muse['status']=='AWAITING_SETTINGS_ECHO' else 0,muse['status'])
    item('镜像新鲜度',10 if not active or sync['fresh'] else 0,('Muse 未启用' if not active else sync['label']+'；'+('26 小时内' if sync['fresh'] else '超过 26 小时或未同步')))
    pending=backlog(); item('收件门积压',0 if pending['blocked'] else 10,'待审 '+str(pending['count'])+' 件'+('；报警：仅交心跳' if pending['blocked'] else ''))
    cards=list((ROOT/'os/memory/feedback').glob('*.md'))
    recent=sum((dt.datetime.now().timestamp()-p.stat().st_mtime)<30*86400 for p in cards)
    item('纠正卡活跃度',10 if recent else 5,'近 30 天有变动 '+str(recent)+' 张；没有变动不表示没有学到')
    exams=[r for r in exam_records() if r.get('result') in ('pass','fail') and r.get('reviewer') not in (None,'','待复核','muse','self')]
    rate=sum(r['result']=='pass' for r in exams)/len(exams) if exams else None
    item('考题通过率',round(rate*10) if rate is not None else 5,format(rate,'.0%') if rate is not None else '无独立复核样本')
    from morning_brief import pending_updates
    updates=pending_updates(); item('待合并更新',10 if updates==0 else 5,'待合并／待采纳 '+str(updates)+' 项')
    ok,detail=probe('kb_check.py'); item('知识库断链',10 if ok else 0,detail)
    jobs=read_json(STATE/'schedules.json').get('jobs',{})
    if jobs:
        ok,detail=probe('schedule.py','status'); good=ok and '有文件但未加载' not in detail and '未启用' not in detail and '不支持' not in detail
        item('定时任务状态',10 if good else 0,detail)
    else:item('定时任务状态',5,'尚未启用；建议任务不等于真实触发')
    config = ROOT / 'trade/我的系统配置.md'
    if not config.exists() and not config.is_symlink():
        item('我的系统配置',5,'未配置：请说「开始上手」确认五段对应')
    else:
        ok,detail=probe('adapt_config.py','check')
        item('我的系统配置',5 if ok else 0,detail + ('；部分：未核验停用技能的实际路由执行记录' if ok and '未配置' not in detail else ''))
    from engine_status import statuses
    engines=statuses()
    silent=[]
    for line in text(STATE/'adapt-log.jsonl').splitlines():
        record=json.loads(line)
        if record.get('degraded') and not record.get('disclosed'):silent.append(record.get('run_id','未知'))
    score=max(0,round(100*sum(r['score'] for r in rows)/sum(r['max'] for r in rows))-min(20,5*len(silent))-sum(2 for r in engines if r['active'] and r['color']=='red'))
    return {'time':now(),'score':score,'items':rows,'engines':engines,'silent_degradation':silent,'muse':muse['status'],'sync':sync,'authority':sync.get('authority','未登记'),'adopted_at':sync.get('adopted_at'),'correction_count':len(cards),'exam_pass_rate':rate}

def safe_fix():
    from muse_setup import render
    actions=[]
    def action(name,fn):
        record={'time':now(),'action':name}
        try:record.update(status='fixed',result=fn())
        except Exception as exc: record.update(status='failed',reason=str(exc))
        append(STATE/'health-fix.jsonl',record); actions.append(record)
    def regenerate():
        ok,detail=probe('sync_engines.py','generate')
        if not ok: raise ValueError(detail)
        return detail
    action('重生成引擎规则文件',regenerate)
    if enabled():
        def muse_render():
            export=ROOT/'os/muse/export'
            if export.exists():shutil.copytree(export,inside(STATE/'backup'/('render-'+stamp())))
            return render()
        action('重渲染 Muse 设置，仍须回显',muse_render)
    def rebuild():
        # 先核对原包由本工具生成且未被改动，再完整重建；不认领主人放入的文件。
        target=inside('os/muse/zero-install'); backup=inside(STATE/'backup'/('zero-'+stamp()))
        if target.exists():
            previous=read_json(inside(target/'manifest.json')).get('files',{})
            actual={p.relative_to(target).as_posix() for p in target.rglob('*') if p.is_file() or p.is_symlink()}
            if not previous or actual!=set(previous)|{'manifest.json'}:
                raise ValueError('零安装目录含未登记内容，保留原件；不自动覆盖')
            for rel,h in previous.items():
                p=inside(target/rel)
                if not p.is_file() or sha(p.read_bytes())!=h: raise ValueError('零安装副本被修改，保留原件：'+rel)
        payload={}
        for p in sorted((ROOT/'trade/knowledge').rglob('*.md')):
            if len(payload)>=35:break
            body=text(inside(p))
            if re.search(r'(?i)(?:USD|EUR|GBP|RMB|\$|￥)\s*\d|\d\s*(?:美元|欧元|元)|\d+(?:\.\d+)?\s*%',body):continue
            payload['knowledge-'+str(len(payload)+1)+'.md']=body
        payload['README.md']='读者：AI。只读知识副本；无业务实时事实。\n'+'\n'.join(payload)+'\n'
        staging=inside(STATE/'backup'/('zero-build-'+stamp()));staging.mkdir(parents=True)
        for rel,body in payload.items():inside(staging/rel).write_text(body,encoding='utf-8')
        write_json(staging/'manifest.json',{'files':{name:sha(body) for name,body in payload.items()},'time':now()})
        if target.exists():shutil.move(target,backup)
        target.parent.mkdir(parents=True,exist_ok=True)
        try:shutil.move(staging,target)
        except OSError:
            if backup.exists() and not target.exists():shutil.move(backup,target)
            raise
        return {'files':len(payload),'backup':backup.relative_to(ROOT).as_posix() if backup.exists() else None}
    action('重建零安装包',rebuild)
    def archive():
        moves=[]
        for folder,field in [('runs','started'),('receipts','time')]:
            for p in (STATE/'muse-gate'/folder).glob('*.json'):
                if age(read_json(p).get(field))>90*24:
                    dst=inside(STATE/'muse-gate/archive'/stamp()/folder/p.name); dst.parent.mkdir(parents=True,exist_ok=True); shutil.move(p,dst); moves.append(dst.relative_to(ROOT).as_posix())
        return moves
    action('归档超过九十天运行记录',archive)
    return actions

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',nargs='?',choices=['reconcile']);p.add_argument('--fix',action='store_true');a=p.parse_args()
    if a.action=='reconcile':
        from health_reconcile import reconcile
        report=reconcile();print(json.dumps(report,ensure_ascii=False,indent=2));return int(report['status'] in ('FAIL','PENDING'))
    fixes=safe_fix() if a.fix else []
    report=measure();report['fixes']=fixes
    out=inside('trade/outputs/health.md');out.parent.mkdir(parents=True,exist_ok=True)
    lines=['# 系统健康（读者：两者）','',str(report['score'])+'/100；'+report['time'],'']
    lines += ['- '+r['name']+'：'+str(r['score'])+'/10 · '+r['color']+' · '+r['detail'].strip().replace('\n','；') for r in report['items']]
    lines += ['- 正本位置：'+str(report['authority'])+'；收回本地：'+('已记录接管 '+str(report['adopted_at'])+'；仍须核对云端停写' if report['adopted_at'] else '初始本地正本，无需接管' if report['authority']=='local' else '未记录接管回执')]
    lines += ['- 引擎 '+r['engine']+'：'+r['color']+'；入口 '+str(r['entry'])+'；技能 '+str(r['skills'])+'；设置 '+r['setup']+'；心跳 '+r['heartbeat'] for r in report['engines']]
    if report['silent_degradation']:lines.append('静默降级扣分：'+','.join(report['silent_degradation']))
    out.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    append(STATE/'health-log.jsonl',report);write_json(STATE/'health-latest.json',report)
    print('\n'.join(lines));return int(report['score']<60 or any(r['status']=='failed' for r in fixes))

if __name__=='__main__':sys.exit(main_guard(main))
