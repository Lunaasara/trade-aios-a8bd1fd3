#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。CRM 文件适配；在线传输仅在明确调用并配置凭证后启用。"""
import csv
import io
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import crm_store as crm
from customer import ChineseParser, parse_unit_args, cli_unit
from trade_common import unit_dir

TARGETS=('excel','csv','feishu','gsheets','hubspot','generic','own_crm')

def mappings(target,kind='clients', unit='trade'):
    if kind not in ('clients','registry'):raise ValueError('未知映射类型：'+str(kind))
    actual='generic' if target=='own_crm' else target
    schema=crm.REGISTRY if kind=='registry' else crm.FIELDS
    keys=[k for _,k in schema]
    candidates=[unit_dir(unit, crm.ROOT)/'clients/mappings'/(actual+'-registry.csv')] if kind=='registry' else []
    candidates.append(unit_dir(unit, crm.ROOT)/'clients/mappings'/(actual+'.csv'))
    for p in candidates:
        if p.exists():
            with p.open(encoding='utf-8-sig') as f:
                raw={r['key']:r['column'] for r in csv.DictReader(f) if r.get('key')}
            return {k:raw.get(k,k) for k in keys}
    return {k:k for k in keys}

def baseline_key(target, origin=None, unit='trade'):
    # 只持久化目标标识的摘要；不把地址或凭证写入同步账本。
    import hashlib
    identity=str(Path(origin).resolve()) if origin is not None else os.environ.get(remote_variable('FEISHU_TABLE_URL', unit),'') if target=='feishu' else os.environ.get(remote_variable('GOOGLE_SHEET_ID', unit),'') if target=='gsheets' else 'online-unconfigured'
    return target+':'+hashlib.sha256(identity.encode()).hexdigest()[:16]

def get_baseline(target,origin=None, unit='trade'):return crm.load_state(unit=unit).get('external_baselines',{}).get(baseline_key(target,origin,unit=unit),{})
def set_baseline(target,rows,origin=None, unit='trade'):
    state=crm.load_state(unit=unit);state.setdefault('external_baselines',{})[baseline_key(target,origin,unit=unit)]={crm.key(r):r for r in rows};crm.save_state(state, unit=unit)

def export(target,out=None, unit='trade'):
    folder=unit_dir(unit, crm.ROOT)/'outputs/crm';folder.mkdir(parents=True,exist_ok=True)
    out=Path(out) if out else folder/(target+('.xlsx' if target=='excel' else '.csv'))
    crm.protect_export(out, unit=unit)
    if target=='excel':result=crm.export(out, unit=unit)
    else:
        client_maps=mappings(target,'clients', unit=unit);reg_maps=mappings(target,'registry', unit=unit)
        # 外部表列名按映射原样写，不附加英文键；总表与登记台各自使用对应列映射。
        def write(path,rows,maps):
            stream=io.StringIO(newline='');w=csv.writer(stream);w.writerow(list(maps.values()))
            for row in rows:w.writerow([("'"+str(row.get(k,''))) if str(row.get(k,'')).startswith(('=','+','-','@')) else row.get(k,'') for k in maps])
            path.parent.mkdir(parents=True,exist_ok=True);crm.c.atomic_write(path,'\ufeff'+stream.getvalue())
        write(out,crm.card_rows(unit=unit),client_maps);reg=out.with_name(out.stem+'-registry.csv');write(reg,crm.read_rows(crm.registry_path(unit),crm.REGISTRY, unit=unit),reg_maps)
        result={'file':out.name,'registry':reg.name,'target':target}
    state=crm.load_state(unit=unit);state['last_export']=crm.dt.datetime.now(crm.dt.timezone.utc).isoformat();crm.save_state(state, unit=unit);set_baseline(target,crm.card_rows(unit=unit),out, unit=unit)
    return result

def import_file(path,target,kind='clients', unit='trade'):
    maps=mappings(target,kind, unit=unit)
    rows=crm.read_rows(path,crm.REGISTRY if kind=='registry' else crm.FIELDS,{v:k for k,v in maps.items()},sheet='客户登记台' if kind=='registry' else '客户总表', unit=unit)
    if kind=='registry':
        from registry import validate, save_rows
        existing=crm.read_rows(crm.registry_path(unit),crm.REGISTRY, unit=unit);indexed={crm.key(r):r for r in existing};conflicts=[];count=0
        for row in rows:
            identity=crm.key(row)
            if identity in indexed and row!=indexed[identity]:conflicts.append({'account':row.get('account_name'),'local':indexed[identity],'external':row});continue
            validate(row, unit=unit)
            if identity not in indexed:indexed[identity]=row;count+=1
        save_rows(list(indexed.values()), unit=unit)
        return {'imported':count,'conflicts':conflicts}
    result=crm.import_rows(rows,baseline=get_baseline(target,path, unit=unit), unit=unit)
    if not result['conflicts']:set_baseline(target,rows,path, unit=unit)
    return result

def remote_variable(key, unit='trade'):
    unit_dir(unit, crm.ROOT)
    return key if unit == 'trade' else 'UNIT_' + unit.upper().replace('-', '_') + '_' + key


def credentials(target, unit='trade'):
    if target=='feishu':
        keys=['FEISHU_APP_ID','FEISHU_APP_SECRET','FEISHU_TABLE_URL']
    elif target=='gsheets':keys=['GOOGLE_SERVICE_ACCOUNT_JSON','GOOGLE_SHEET_ID']
    else:raise ValueError('此目标仅支持 export/import，不直连第三方 CRM')
    endpoint = 'FEISHU_TABLE_URL' if target == 'feishu' else 'GOOGLE_SHEET_ID'
    envkeys = {k: remote_variable(k, unit) if k == endpoint else k for k in keys}
    if not all(os.environ.get(k) for k in envkeys.values()):
        raise ValueError('未配置在线凭证或本部独立在线目标（' + envkeys[endpoint] + '），请用 export/import')
    return {k:os.environ[value] for k,value in envkeys.items()}

def request_json(url,method='GET',data=None,token=None):
    headers={'Content-Type':'application/json'}
    if token:headers['Authorization']='Bearer '+token
    req=Request(url,data=json.dumps(data).encode() if data is not None else None,headers=headers,method=method)
    try:
        with urlopen(req,timeout=30) as response:return json.load(response)
    except Exception:raise ValueError('在线传输失败；凭证与响应内容不写入日志，请核对权限和表格地址')

def transport(target,operation,rows=None, unit='trade'):
    """可替换边界；selftest 注入假函数，不调用真实网络。"""
    cfg=credentials(target,unit=unit)
    if target=='feishu':
        import re
        url=urlsplit(cfg['FEISHU_TABLE_URL']);match=re.search(r'/base/([A-Za-z0-9]+)',url.path)
        from urllib.parse import parse_qs
        table=parse_qs(url.query).get('table',[''])[0]
        if not match or not table:raise ValueError('表格地址须含 /base/应用标识 与 table 参数')
        auth=request_json('https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal','POST',{'app_id':cfg['FEISHU_APP_ID'],'app_secret':cfg['FEISHU_APP_SECRET']})
        token=auth.get('tenant_access_token')
        if not token:raise ValueError('飞书授权失败')
        endpoint='https://open.feishu.cn/open-apis/bitable/v1/apps/'+match[1]+'/tables/'+table+'/records'
        if operation=='pull':
            allrows=[];page=''
            while True:
                result=request_json(endpoint+'?page_size=500'+('&page_token='+page if page else ''),token=token)
                if result.get('code')!=0:raise ValueError('飞书读取失败')
                data=result.get('data',{});allrows.extend(dict(r['fields'],_remote_id=r['record_id']) for r in data.get('items',[]))
                if not data.get('has_more'):return allrows
                page=data.get('page_token','')
                if not page:raise ValueError('飞书分页不完整，停止同步')
        for row in rows or []:
            record=dict(row);ident=record.pop('_remote_id',None)
            result=request_json(endpoint+('/'+ident if ident else ''),'PUT' if ident else 'POST',{'fields':record},token)
            if result.get('code')!=0:raise ValueError('飞书写入失败；可能已有部分记录，请 pull 核对后重试')
        return {'written':len(rows or [])}
    try:
        from google.oauth2 import service_account
        from google.auth.transport.requests import Request as AuthRequest
    except ImportError:raise ValueError('在线同步缺 Google 授权依赖，请用 export/import；本工具不自动安装')
    creds=service_account.Credentials.from_service_account_file(cfg['GOOGLE_SERVICE_ACCOUNT_JSON'],scopes=['https://www.googleapis.com/auth/spreadsheets']);creds.refresh(AuthRequest())
    from urllib.parse import quote
    sheet=cfg['GOOGLE_SHEET_ID']
    if not __import__('re').fullmatch(r'[\w-]+',sheet):raise ValueError('Google 表格 ID 非法')
    endpoint='https://sheets.googleapis.com/v4/spreadsheets/'+sheet+'/values/'+quote('CRM!A1:ZZ',safe='')
    if operation=='pull':
        values=request_json(endpoint,token=creds.token).get('values',[])
        return [dict(zip(values[0],r)) for r in values[1:]] if values else []
    columns=list(mappings(target, unit=unit).values());values=[columns]+[[r.get(k,'') for k in columns] for r in rows or []]
    return request_json(endpoint+'?valueInputOption=RAW','PUT',{'values':values},creds.token)

def online(target,operation,send=transport, unit='trade'):
    maps=mappings(target, unit=unit);reverse={v:k for k,v in maps.items()}
    raw=send(target,'pull',unit=unit) if send is transport else send(target,'pull');remote=[{reverse.get(k,k):v for k,v in r.items() if k!='_remote_id'} for r in raw]
    base=get_baseline(target, unit=unit)
    if operation=='pull':
        result=crm.import_rows(remote,baseline=base, unit=unit)
        if not result['conflicts']:set_baseline(target,remote, unit=unit)
        return result
    local={crm.key(r):r for r in crm.card_rows(unit=unit)};conflicts=[]
    for r in remote:
        identity=crm.key(r)
        if identity not in local:conflicts.append({'account':r.get('account_name'),'reason':'外部独有记录，先 pull'})
        else:
            proposed=dict(base.get(identity,local[identity]));proposed.update(r)
            merged,issues=crm.merge(base.get(identity,{}),local[identity],proposed)
            if issues or merged!=local[identity]:conflicts.append({'account':r['account_name'],'reason':'外部已修改（清空也算修改），先 pull 解决冲突'})
    if conflicts:return {'conflicts':conflicts,'written':0}
    ids={crm.key(r):raw[i].get('_remote_id') for i,r in enumerate(remote)}
    payload=[]
    for identity,row in local.items():
        mapped={v:row.get(k,'') for k,v in maps.items()}
        if ids.get(identity):mapped['_remote_id']=ids[identity]
        payload.append(mapped)
    result=send(target,'push',payload,unit=unit) if send is transport else send(target,'push',payload)
    set_baseline(target,list(local.values()), unit=unit);state=crm.load_state(unit=unit);state['last_export']=crm.dt.datetime.now(crm.dt.timezone.utc).isoformat();crm.save_state(state, unit=unit)
    return result

def main():
    p=ChineseParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    e=sub.add_parser('export');e.add_argument('--target',choices=TARGETS);e.add_argument('--out')
    i=sub.add_parser('import');i.add_argument('--from',dest='file',required=True);i.add_argument('--target',choices=TARGETS,default='generic');i.add_argument('--kind',choices=['clients','registry'],default='clients')
    for name in ('push','pull'):
        s=sub.add_parser(name);s.add_argument('--target',choices=TARGETS,required=True)
    a=parse_unit_args(p);unit=a.unit
    if a.cmd=='export':
        answers=crm.ROOT/'os/answers.json';default=json.loads(answers.read_text(encoding="utf-8")).get('crm_target','excel') if answers.exists() else 'excel'
        result=export(a.target or default,a.out, unit=unit)
    elif a.cmd=='import':result=import_file(a.file,a.target,a.kind, unit=unit)
    else:result=online(a.target,a.cmd, unit=unit)
    print(json.dumps(result,ensure_ascii=False,indent=2));return int(bool(result.get('conflicts')))
if __name__=='__main__':
    from trade_common import main_guard
    def run_cli():
        unit, _ = cli_unit()
        with crm.write_lock(unit=unit):return main()
    sys.exit(main_guard(run_cli))
