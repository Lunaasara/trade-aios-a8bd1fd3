#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。客户登记台唯一写入口；双门通过只可进审信队列。"""
import datetime as dt
import json
import re
import sys
from urllib.parse import urlsplit
import crm_store as crm
from customer import ChineseParser, single_line, parse_unit_args, cli_unit
from cadence_check import check_row, touches

def gates(row, unit='trade'):
    missing=[label for field,label in [('account_name','公司'),('website','官网'),('company_size','规模'),('channel_type','渠道'),('contact_name','采购决策人'),('decision_evidence','决策人证据')] if not row.get(field) or row[field] in ('未知','待核')]
    coverage='通过' if not missing else '未过：'+'、'.join(missing)
    email=row.get('email','').lower();bad=[]
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email):bad.append('无有效邮箱')
    local,_,domain=email.partition('@')
    if local in ('info','sales','contact','support','hello','admin','office') or domain in ('gmail.com','outlook.com','hotmail.com','yahoo.com','qq.com'):bad.append('公共邮箱')
    website=urlsplit(row.get('website','') if '://' in row.get('website','') else '//'+row.get('website','')).hostname or ''
    if not website or not (domain==website.removeprefix('www.') or domain.endswith('.'+website.removeprefix('www.'))):bad.append('邮箱域名与官网不符')
    if row.get('email_status')!='已核':bad.append('收件人邮箱未核，推断不得放行')
    if row.get('decision_verified')!='是' or not row.get('decision_evidence') or not row.get('contact_role'):bad.append('采购决策人未核')
    if row.get('status')=='勿扰' or row.get('do_not_contact') in ('yes','是'):bad.append('勿扰')
    if any(r.get('do_not_contact') in ('yes','是') and (crm.key(r)==crm.key(row) or r.get('account_name','').casefold()==row.get('account_name','').casefold()) for r in crm.card_rows(unit=unit)):bad.append('客户卡已标勿扰')
    return coverage, ('通过' if not bad else '未过：'+'、'.join(bad))

def validate(row, unit='trade'):
    if not row.get('account_name'):raise ValueError('公司必填')
    if any('\n' in str(v) or '\r' in str(v) for v in row.values()):raise ValueError('登记字段不得换行')
    if row.get('status') not in ('待背调','待审信','已放行','已发','已回复','降级','归档','勿扰'):raise ValueError('登记状态不在允许值内')
    if row.get('temperature') and row['temperature'] not in ('T1','T2','T3','T4','T5'):raise ValueError('温度须为 T1–T5')
    if row.get('status') in ('已放行','已发') and not row.get('reviewer'):raise ValueError('缺审信人')
    if row.get('status')=='已发' and (not row.get('evidence_locator') or not row.get('last_sent')):raise ValueError('已发缺真实发送证据或日期')
    if row.get('last_sent'):
        if dt.date.fromisoformat(row['last_sent'])>dt.date.today():raise ValueError('真实发送日期不能在未来')
    if row.get('next_action')=='继续跟进':raise ValueError('下一步必须具体')
    if row.get('email_status','').startswith('推断'):
        samples=set(filter(None,re.split(r'[,;，；\s]+',row.get('email_samples',''))))
        patterns=set()
        for mail in samples:
            local,sep,domain=mail.partition('@')
            if not sep:raise ValueError('已知邮箱样本格式错误')
            patterns.add((domain.lower(),re.sub(r'[a-zA-Z]+','w',local)))
        if len(samples)<3 or len(patterns)!=1:raise ValueError('只有同公司 ≥3 个已知邮箱格式一致才许推断；推断仍不得触达')
    scores=[row.get(k,'') for k in crm.SCORE_FIELDS]
    if any(scores):
        if not all(scores) or not row.get('score_evidence'):raise ValueError('五维评分必须齐全并写逐项依据')
        if any(v not in ('0','1','2') for v in scores):raise ValueError('五维各 0–2')
        total=sum(map(int,scores));row.update(total=str(total),icp_score=str(total),grade='A' if total>=8 else 'B' if total>=5 else 'C')
    row['coverage_gate'],row['reach_gate']=gates(row, unit=unit)
    if row.get('status') in ('待审信','已放行','已发') and (row['coverage_gate']!='通过' or row['reach_gate']!='通过'):raise ValueError('双门未过不得进待审信或后续状态')

def save_rows(rows, unit='trade'):
    """所有导入与 CLI 共用；历史发送事实按事件去重计入节流账。"""
    from cadence_check import record_touch
    for row in rows:validate(row, unit=unit)
    for row in rows:
        if row.get('last_sent') and row.get('evidence_locator'):
            record_touch(row['account_name'],row.get('email',''),row['last_sent'],not int(row.get('step') or 0),row['evidence_locator'], unit=unit)
    crm.write_csv(crm.registry_path(unit),rows,crm.REGISTRY)

def queue(unit='trade'):
    accepted=[];blocked=[];events=touches(unit=unit)
    for row in sorted(crm.read_rows(crm.registry_path(unit),crm.REGISTRY, unit=unit),key=lambda r:(r.get('temperature') or 'T5',r.get('due_date',''))):
        if row.get('status') not in ('待审信','已放行'):continue
        cov,reach=gates(row, unit=unit);report=check_row(row,events=events, unit=unit)
        if cov!='通过' or reach!='通过' or report['errors']:
            blocked.append({'account':row['account_name'],'coverage':cov,'reach':reach,'cadence':report['errors']});continue
        if row['due_date']>dt.date.today().isoformat():continue
        accepted.append(row)
        # 对本次候选预占节流额度，防同批队列整体超限；不写发送账。
        events=events+[{'date':dt.date.today().isoformat(),'account_name':row['account_name'],'email':row.get('email'),'new':not int(row.get('step') or 0)}]
    return {'queue':accepted,'blocked':blocked,'boundary':'仅审信队列草稿；全部交 L1/L2 人审，不发送'}

def main():
    p=ChineseParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('list','gate','queue','stats'):sub.add_parser(cmd)
    for cmd in ('add','update'):
        x=sub.add_parser(cmd);x.add_argument('account',type=single_line);x.add_argument('--set',action='append',default=[])
    a=parse_unit_args(p, write=lambda a: a.cmd in ("add", "update", "gate"));unit=a.unit;rows=crm.read_rows(crm.registry_path(unit),crm.REGISTRY, unit=unit)
    if a.cmd in ('add','update'):
        found=[r for r in rows if r.get('account_name')==a.account]
        if a.cmd=='add' and found:raise ValueError('重复公司，请 update；同名不同主体须先核域名')
        if a.cmd=='update' and len(found)!=1:raise ValueError('须匹配唯一登记行')
        row=dict(found[0]) if found else {'account_name':a.account,'status':'待背调','created_at':dt.date.today().isoformat(),'step':'0','temperature':'T4'}
        old=dict(row)
        for pair in a.set:
            if '=' not in pair:raise ValueError('--set 需为 KEY=VALUE')
            k,v=pair.split('=',1)
            if k not in dict(crm.REGISTRY).values():raise ValueError('未知登记字段：'+k)
            row[k]=v
        validate(row, unit=unit)
        if row.get('status') in ('已放行','已发') and not row.get('reviewer'):raise ValueError('缺审信人；自动化不能自批')
        if found:rows[rows.index(found[0])]=row
        else:rows.append(row)
        save_rows(rows, unit=unit);result=row
    elif a.cmd=='gate':
        for row in rows:row['coverage_gate'],row['reach_gate']=gates(row, unit=unit)
        crm.write_csv(crm.registry_path(unit),rows,crm.REGISTRY);result=rows
    elif a.cmd=='queue':result=queue(unit=unit)
    elif a.cmd=='stats':
        count=len(rows);result={'新增':sum(r.get('created_at')==dt.date.today().isoformat() for r in rows),'覆盖门过率':sum(gates(r, unit=unit)[0]=='通过' for r in rows)/count if count else 0,'触达门过率':sum(gates(r, unit=unit)[1]=='通过' for r in rows)/count if count else 0,'入册数':count}
    else:result=rows
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':
    from trade_common import main_guard
    def run_cli():
        unit, arguments = cli_unit(write=lambda args: bool(args) and args[0] in ('add','update','gate'))
        if arguments and arguments[0] in ('add','update','gate'):
            with crm.write_lock(unit=unit):
                result=main_guard(main)
                if not result:crm.refresh_view(unit=unit)
            return result
        return main_guard(main)
    sys.exit(main_guard(run_cli))
