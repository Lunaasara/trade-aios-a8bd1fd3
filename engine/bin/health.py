#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。十二项健康检查；只修派生物，不能自动改规则、技能和主人资料。"""
import sys
sys.dont_write_bytecode = True
import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
from muse_common import *
from trade_common import main_guard, unit_dir, unit_state_dir, scoped_entries
from customer import parse_unit_args


def probe(tool,*args):
    p=ROOT/'os/bin'/tool
    if not p.exists(): return False,'缺少执行件'
    r=subprocess.run([sys.executable,'-B',str(p),*args],cwd=ROOT,capture_output=True,text=True,encoding="utf-8",timeout=60)
    return r.returncode==0,(r.stdout+r.stderr)[-1200:]

def exam_records(unit='trade'):
    records=[]
    for block in re.findall(r'```json\s*(.*?)```',text(ROOT/'os/memory/exam-log.md'),re.S):
        try:records.append(json.loads(block))
        except ValueError:continue
    return scoped_entries(records, unit=unit, root=ROOT)

def measure(unit='trade'):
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
    active=enabled(); muse=status(unit=unit) if active else {'status':'DISABLED'}; sync=sync_status(unit=unit)
    item('Muse 渲染漂移',10 if not active or muse['status']=='READY' else 5 if muse['status']=='AWAITING_SETTINGS_ECHO' else 0,muse['status'])
    item('镜像新鲜度',10 if not active or sync['fresh'] else 0,('Muse 未启用' if not active else sync['label']+'；'+('26 小时内' if sync['fresh'] else '超过 26 小时或未同步')))
    pending=backlog(unit=unit); item('收件门积压',0 if pending['blocked'] else 10,'待审 '+str(pending['count'])+' 件'+('；报警：仅交心跳' if pending['blocked'] else ''))
    from receive import health_status
    received = health_status(unit)
    item('本地收件', 5 if received['issues'] else 10,
         f"待确认 {received['pending']} 件；最旧件时间 {received['oldest']}；上次收件 {received['last_collect']}" +
         ('；黄灯：收件异常，请双击收件查看原因' if received['issues'] else ''))
    from correction import _cards
    cards=_cards(unit=unit)
    recent=sum((dt.datetime.now().timestamp()-p.stat().st_mtime)<30*86400 for p in cards)
    item('纠正卡活跃度',10 if recent else 5,'近 30 天有变动 '+str(recent)+' 张；没有变动不表示没有学到')
    exams=[r for r in exam_records(unit=unit) if r.get('result') in ('pass','fail') and r.get('reviewer') not in (None,'','待复核','muse','self')]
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
    config = unit_dir(unit, ROOT) / '我的系统配置.md'
    if not config.exists() and not config.is_symlink():
        item('我的系统配置',5,'未配置：请说「开始上手」确认五段对应')
    else:
        ok,detail=probe('adapt_config.py','check','--unit',unit)
        item('我的系统配置',5 if ok else 0,detail + ('；部分：未核验停用技能的实际路由执行记录' if ok and '未配置' not in detail else ''))
    from engine_status import statuses
    engines=statuses(unit=unit)
    silent=[]
    for line in text(unit_state_dir(unit, ROOT)/'adapt-log.jsonl').splitlines():
        record=json.loads(line)
        if record.get('degraded') and not record.get('disclosed'):silent.append(record.get('run_id','未知'))
    score=max(0,round(100*sum(r['score'] for r in rows)/sum(r['max'] for r in rows))-min(20,5*len(silent))-sum(2 for r in engines if r['active'] and r['color']=='red'))
    return {'unit':unit,'time':now(),'score':score,'items':rows,'engines':engines,'silent_degradation':silent,'muse':muse['status'],'sync':sync,'authority':sync.get('authority','未登记'),'adopted_at':sync.get('adopted_at'),'correction_count':len(cards),'exam_pass_rate':rate}

def safe_fix(unit='trade'):
    from muse_setup import render
    actions=[]
    def action(name,fn):
        record={'time':now(),'action':name}
        try:record.update(status='fixed',result=fn())
        except Exception as exc: record.update(status='failed',reason=str(exc))
        append(unit_state_dir(unit, ROOT)/'health-fix.jsonl',record); actions.append(record)
    def regenerate():
        ok,detail=probe('sync_engines.py','generate')
        if not ok: raise ValueError(detail)
        return detail
    action('重生成引擎规则文件',regenerate)
    if enabled():
        def muse_render():
            export=ROOT/'os/muse/export'
            if export.exists():shutil.copytree(export,inside(STATE/'backup'/('render-'+stamp())))
            return render(unit=unit)
        action('重渲染 Muse 设置，仍须回显',muse_render)
    # 0.4 起资料按业务部、用途与接收方分包。旧粗重建会破坏来源清单，
    # 因而只登记待重建，不在体检修复中覆盖主人已审核的导出资料。
    record = {'time': now(), 'action': '重建零安装包', 'status': 'pending',
              'unit': unit, 'reason': '须按已有资料范围核对后运行正式打包；现有包原样保留',
              'next': 'python3 os/bin/kbpack.py build --unit ' + unit + ' --purpose inquiry --recipient muse'}
    append(unit_state_dir(unit, ROOT)/'health-fix.jsonl', record); actions.append(record)
    def archive():
        moves=[]
        for folder,field in [('runs','started'),('receipts','time')]:
            for p in (export_state(unit, 'inquiry', 'muse')/'muse-gate'/folder).glob('*.json'):
                if age(read_json(p).get(field))>90*24:
                    dst=inside(export_state(unit, 'inquiry', 'muse')/'muse-gate/archive'/stamp()/folder/p.name); dst.parent.mkdir(parents=True,exist_ok=True); shutil.move(p,dst); moves.append(dst.relative_to(ROOT).as_posix())
        return moves
    action('归档超过九十天运行记录',archive)
    return actions

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',nargs='?',choices=['reconcile']);p.add_argument('--fix',action='store_true');a=parse_unit_args(p);unit=a.unit
    if a.action=='reconcile':
        from health_reconcile import reconcile
        report=reconcile(unit=unit);print(json.dumps(report,ensure_ascii=False,indent=2));return int(report['status'] in ('FAIL','PENDING'))
    fixes=safe_fix(unit=unit) if a.fix else []
    report=measure(unit=unit);report['fixes']=fixes
    out=inside(unit_dir(unit, ROOT)/'outputs/health.md');out.parent.mkdir(parents=True,exist_ok=True)
    lines=['# 系统健康（读者：两者）','',str(report['score'])+'/100；'+report['time'],'']
    lines += ['- '+r['name']+'：'+str(r['score'])+'/10 · '+r['color']+' · '+r['detail'].strip().replace('\n','；') for r in report['items']]
    lines += ['- 正本位置：'+str(report['authority'])+'；收回本地：'+('已记录接管 '+str(report['adopted_at'])+'；仍须核对云端停写' if report['adopted_at'] else '初始本地正本，无需接管' if report['authority']=='local' else '未记录接管回执')]
    lines += ['- 引擎 '+r['engine']+'：'+r['color']+'；入口 '+str(r['entry'])+'；技能 '+str(r['skills'])+'；设置 '+r['setup']+'；心跳 '+r['heartbeat'] for r in report['engines']]
    for fix in fixes:
        if fix['status'] == 'pending': lines.append('- 待处理：' + fix['reason'] + '；下一步：' + fix['next'])
    if report['silent_degradation']:lines.append('静默降级扣分：'+','.join(report['silent_degradation']))
    out.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    append(unit_state_dir(unit, ROOT)/'health-log.jsonl',report);write_json(unit_state_dir(unit, ROOT)/'health-latest.json',report)
    print('\n'.join(lines));return int(report['score']<60 or any(r['status']=='failed' for r in fixes))

if __name__=='__main__':sys.exit(main_guard(main))
