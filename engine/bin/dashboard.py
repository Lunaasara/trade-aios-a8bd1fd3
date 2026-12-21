#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。手机友好的单文件看板；无外部脚本、字体或网络资源。"""
import sys
sys.dont_write_bytecode = True
import datetime as dt
import html
import json
from customer import ChineseParser, today_items, parse_unit_args
from muse_common import ROOT, STATE, read_json, text, sync_status, age, enabled, export_state
from trade_common import inside, main_guard, unit_dir, unit_state_dir


def esc(value): return html.escape(str(value),quote=True)

def section(title,content): return '<section><h2>'+esc(title)+'</h2>'+content+'</section>'

def listing(items): return '<ul>'+''.join('<li>'+esc(s)+'</li>' for s in items or ['暂无'])+'</ul>'

def curve(unit='trade'):
    weeks={}
    for line in text(unit_state_dir(unit, ROOT)/'health-log.jsonl').splitlines():
        try:
            r=json.loads(line); date=dt.datetime.fromisoformat(r['time']); week=date.strftime('%G-W%V');weeks[week]=r
        except (ValueError,KeyError):continue
    entries=sorted(weeks.items())[-12:]
    if not entries:return '<p>暂无历史体检数据；运行 health.py 后按周累计。</p>'
    maximum=max([r.get('correction_count',0) for _,r in entries]+[1]); paths=[]
    for key,color,scale in [('correction_count','#197a80',maximum),('exam_pass_rate','#ad5d20',1)]:
        segments=[]; segment=[]
        for i,(_,row) in enumerate(entries):
            value=row.get(key)
            if value is None:
                if segment:segments.append(segment);segment=[]
                continue
            segment.append(f'{35+i*410/max(1,len(entries)-1):.1f},{155-float(value)/scale*120:.1f}')
        if segment:segments.append(segment)
        for points in segments:
            paths.append('<polyline fill="none" stroke="'+color+'" stroke-width="3" points="'+' '.join(points)+'"/>')
            for pair in points:
                x,y=pair.split(',');paths.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')
    svg='<svg viewBox="0 0 480 190" role="img" aria-label="按周纠正卡数量与独立考题通过率"><path d="M35 20V155H450" fill="none" stroke="#a0acaf"/>'+''.join(paths)+'</svg>'
    table='<table><thead><tr><th>周</th><th>纠正卡</th><th>通过率</th></tr></thead><tbody>'
    for week,r in entries:table+='<tr><td>'+esc(week)+'</td><td>'+esc(r.get('correction_count',0))+'</td><td>'+esc(format(r['exam_pass_rate'],'.0%') if r.get('exam_pass_rate') is not None else '无独立样本')+'</td></tr>'
    return '<p>青色：纠正卡数（范围 0–'+str(maximum)+'）；橙色：考题通过率（0–100%），无样本处断开。</p>'+svg+table+'</tbody></table>'

def main():
    args = parse_unit_args(ChineseParser(description=__doc__))
    unit = args.unit
    promises,followups=today_items(unit=unit);health=read_json(unit_state_dir(unit, ROOT)/'health-latest.json');sync=sync_status(unit=unit)
    heartbeat_state=export_state(unit,'inquiry','muse')
    hb=read_json(heartbeat_state/'muse-heartbeat-received.json') or read_json(heartbeat_state/'muse-heartbeat.json')
    content=section('今天该跟谁',listing([r['name']+'：'+r['action']+'；'+'；'.join(r['reasons']) for r in followups]))
    content+=section('到期承诺',listing([r['due']+' · '+r['name']+' · '+r['promise'] for r in promises]))
    score=str(health['score'])+'/100' if 'score' in health else '未体检'
    health_html='<p class="score">'+esc(score)+'</p><p>体检时间：'+esc(health.get('time','未运行'))+'</p><ul>'
    for r in health.get('items',[]):
        color=r['color'] if r['color'] in ('red','green','yellow') else 'yellow'
        label={'red':'红','green':'绿','yellow':'黄'}[color]
        health_html+='<li><span class="'+color+'">'+label+' · '+esc(r['name'])+' '+esc(r['score'])+'/10</span><details><summary>依据</summary>'+esc(r['detail'])+'</details></li>'
    content+=section('系统健康',health_html+'</ul>')
    content+=section('Muse 同步与心跳',listing(['状态：'+('已启用' if enabled() else '未启用'),sync['label'],
        '同步：'+str(sync.get('marked_at') or '未同步')+'；'+('新鲜' if sync['fresh'] else '待核'),
        '心跳：'+str(hb.get('received_at',hb.get('time','未收到')))+'；自报内容待核',
        '备份：'+('每周导出已到期' if sync['backup_due'] else '按计划核实导出回执')]))
    content+=section('成长曲线',curve(unit=unit))
    from crm_store import status as crm_status
    crm=crm_status(unit=unit)
    content+=section('CRM 同步状态',listing(['上次导出：'+crm['last_export'],'上次导入：'+crm['last_import'],'未同步条数：'+str(crm['unsynced']),'待裁冲突：'+str(len(crm['conflicts']))]))
    from engine_status import statuses
    content+=section('五家引擎状态',listing([r['engine']+' · '+{'grey':'未启用','red':'红灯','yellow':'黄灯待核','green':'绿灯'}[r['color']]+' · '+r['setup']+' · '+r['heartbeat']+' · '+r['capability_status'] for r in statuses(unit=unit)]))
    page='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>外贸工作台</title><style>
body{font:16px/1.7 system-ui,sans-serif;margin:auto;padding:18px;max-width:860px;background:#f2f5f4;color:#183333}h1{font-size:28px}h2{font-size:20px}section{background:white;border:1px solid #dce5e1;border-radius:14px;margin:16px 0;padding:18px}li{overflow-wrap:anywhere;margin:8px 0}.score{font-size:34px;margin:8px 0}.green{color:#126a43}.yellow{color:#805600}.red{color:#b22d27}details{font-size:14px;color:#536965}svg{display:block;width:100%;height:auto}table{width:100%;text-align:left;border-collapse:collapse}td,th{padding:6px;border-bottom:1px solid #ddd}@media(max-width:480px){body{padding:10px}section{padding:14px}ul{padding-left:20px}}
</style></head><body><h1>外贸工作台</h1><p>'''+dt.date.today().isoformat()+' · 本地快照 · 草稿由主人决定发送</p>'+content+'</body></html>'
    out=inside(unit_dir(unit, ROOT)/'outputs/看板.html',unit_dir(unit, ROOT));out.parent.mkdir(parents=True,exist_ok=True);out.write_text(page,encoding='utf-8');print(out)

if __name__=='__main__':sys.exit(main_guard(main))
