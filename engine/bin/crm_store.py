#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。客户表边界、字段映射与逐字段三方合并；不访问网络。"""
import csv
import datetime as dt
import hashlib
import io
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit
import customer as c
from contextlib import contextmanager
from trade_common import unit_dir, unit_state_dir, unit_registry, inside

@contextmanager
def write_lock(unit='trade'):
    import fcntl
    p=unit_state_dir(unit, ROOT)/'crm.lock';p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        try:yield
        finally:fcntl.flock(f,fcntl.LOCK_UN)

ROOT = c.ROOT
FIELDS = list(zip('客户编号 公司 官网 国家/市场 客户类型 企业规模 联系人 角色 意向产品 来源渠道 ICP评分 价值 温度 阶段 阶段证据 意向类型 风险卡点 下一步 负责人 截止日 最近有效互动 球在谁 证据位置 复购动作 勿扰 备注'.split(),
    'id account_name website country_market channel_type company_size contact_name contact_role product_interest source icp_score value_tier temperature current_stage stage_exit_evidence intent_type risk_blocker next_action owner due_date last_meaningful_touch ball evidence_locator expansion_next_action do_not_contact notes'.split()))
ALIASES = dict(account_name='name', website='domain', country_market='country', current_stage='stage', due_date='next_due', last_meaningful_touch='last_touch')
STAGES = dict(zip('线索 询盘 已报价 样品 谈判 成交 复购 流失 休眠'.split(), 'lead inquiry quoted sample negotiation won repeat lost dormant'.split()))
REGISTRY = list(zip('批次 公司 官网 国家 客户类型 规模 来源 ICP分 覆盖门 触达门 邮箱 邮箱状态 决策人 职位 温度 序列 当前第几封 下次日期 状态 审信人 备注 主营产品 产品匹配 客户类型评分 市场匹配 企业规模评分 合作潜力 总分 等级 下一步 评分依据 基点日期 计龄 已知邮箱样本 决策人证据 采购决策人已核 创建日期 最近触达 阶段证据 风险卡点 球在谁 证据位置 最近有效互动'.split(),
    'batch account_name website country_market channel_type company_size source icp_score coverage_gate reach_gate email email_status contact_name contact_role temperature sequence step due_date status reviewer notes main_products product_fit channel_fit market_fit size_fit potential total grade next_action score_evidence anchor_date age_days email_samples decision_evidence decision_verified created_at last_sent stage_exit_evidence risk_blocker ball evidence_locator last_meaningful_touch'.split()))
FIELDS.append(('关联标识', 'linked_account_id'))
REGISTRY.append(('关联标识', 'linked_account_id'))
SCORE_FIELDS = ['product_fit','channel_fit','market_fit','size_fit','potential']
TABLE = ROOT / 'trade/clients/客户总表.csv'
REGFILE = ROOT / 'trade/clients/客户登记台.csv'
STATE = ROOT / 'os/state/crm-sync.json'

def business_path(path, unit='trade'):
    """外部原表可读写；实例内其他业务部的托管数据不得被当前上下文打开或覆盖。"""
    unit_dir(unit, ROOT)
    path = Path(path).expanduser()
    resolved = path.resolve()
    for row in unit_registry(ROOT)['units']:
        folder = (ROOT / row['dir']).resolve()
        if resolved == folder or folder in resolved.parents or path.absolute() == folder or folder in path.absolute().parents:
            if row['id'] != unit:
                raise ValueError('资料属于其他业务部，停止跨部读写')
            return inside(path, folder)
    return path


def table_path(unit='trade'):
    folder = unit_dir(unit, ROOT)
    return business_path(TABLE if unit == 'trade' else folder / 'clients/客户总表.csv', unit)

def registry_path(unit='trade'):
    folder = unit_dir(unit, ROOT)
    return business_path(REGFILE if unit == 'trade' else folder / 'clients/客户登记台.csv', unit)

def state_path(unit='trade'):
    folder = unit_state_dir(unit, ROOT)
    return STATE if unit == 'trade' else folder / 'crm-sync.json'


def xlsx_available():
    try:import openpyxl
    except ImportError:return False
    return True

def key(row):
    site = row.get('website','').strip().lower()
    domain = urlsplit(site if '://' in site else '//'+site).hostname or site
    return row.get('account_name','').strip().casefold()+'|'+domain.removeprefix('www.')

def headers(fields): return [label+' '+name if label != name else name for label,name in fields]

def export_fields(rows, fields):
    """未映射列保持原表头和顺序；标准字段仍用既有双语表头。"""
    result = list(fields); known = {name for _, name in result}
    for row in rows:
        for name in row:
            if name not in known:
                result.append((name, name)); known.add(name)
    return result

def mapping(fields=FIELDS, include_adapt=True, unit='trade', root=ROOT):
    result = {alias:key for label,key in fields for alias in (label,key,label+' '+key)}
    p = inside(unit_dir(unit, root) / 'clients/字段映射.csv', unit_dir(unit, root))
    if p.exists():
        with p.open(encoding='utf-8-sig') as stream:
            for r in csv.DictReader(stream):
                if r.get('表头') and r.get('英文键'): result[r['表头']] = r['英文键']
    if include_adapt:
        from adapt_config import data_mappings
        try:
            result.update(data_mappings(root, unit=unit)['fields'])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print('黄色提示：自适配映射配置损坏，回退已有基础字段映射；请核对配置：' + str(exc), file=sys.stderr)
    return result

def read_rows(path, fields=FIELDS, aliases=None, sheet=None, unit='trade'):
    path = business_path(path, unit)
    if not path.exists(): return []
    if path.suffix.lower() == '.xlsx':
        try: import openpyxl
        except ImportError: raise ValueError('缺少 openpyxl，请使用 CSV')
        wb = openpyxl.load_workbook(path, read_only=True, data_only=False)
        try:
            ws = wb[sheet] if sheet and sheet in wb.sheetnames else wb.worksheets[0]
            values = list(ws.values)
        finally: wb.close()
        if not values: return []
        columns = [str(k) if k is not None else None for k in values[0]]
        raw = [dict(zip(columns,r)) for r in values[1:]]
    else:
        with path.open(encoding='utf-8-sig',newline='') as f:
            reader = csv.DictReader(f); columns = reader.fieldnames or []; raw = list(reader)
        # Export escapes spreadsheet formulas; a hash-bound sidecar restores exact values.
        metadata = path.with_suffix(path.suffix + '.roundtrip.json')
        if metadata.exists():
            saved = json.loads(metadata.read_text(encoding='utf-8'))
            if saved.get('sha256') == hashlib.sha256(path.read_bytes()).hexdigest():
                for item in saved.get('escaped', []):
                    raw[item['row']][item['column']] = item['value']
    maps = mapping(fields, unit=unit); maps.update(aliases or {})
    canonical = [maps.get(k, k) for k in columns if k is not None]
    if len(canonical) != len(set(canonical)):
        raise ValueError('多个表头指向同一字段，停止导入防止丢列；请主人确认对应关系')
    return [{maps.get(str(k),str(k)): (v.isoformat()[:10] if isinstance(v,(dt.datetime,dt.date)) and maps.get(str(k),str(k)) in {name for _, name in FIELDS + REGISTRY} | set(ALIASES.values())
              else v.isoformat() if isinstance(v,(dt.datetime,dt.date)) else str(v) if v is not None else '')
             for k,v in r.items() if k is not None} for r in raw if any(v not in ('',None) for v in r.values())]

def write_csv(path, rows, fields=FIELDS):
    rows = list(rows); fields = export_fields(rows, fields)
    path = Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    out = io.StringIO(newline=''); writer = csv.writer(out)
    writer.writerow(headers(fields))
    escaped = []
    for index, r in enumerate(rows):
        values = []
        for column, (_, k) in zip(headers(fields), fields):
            value = r.get(k, '')
            if str(value).startswith(('=', '+', '-', '@', '\t', '\r')):
                escaped.append({'row': index, 'column': column, 'value': value})
                value = "'" + str(value)
            values.append(value)
        writer.writerow(values)
    c.atomic_write(path,'\ufeff'+out.getvalue())
    metadata = path.with_suffix(path.suffix + '.roundtrip.json')
    if escaped or metadata.exists():
        c.atomic_write(metadata, json.dumps({'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                                            'escaped': escaped}, ensure_ascii=False))

def card_rows(skipped=None, unit='trade'):
    """坏卡身份单独返回，调用方不得把跳过误当作卡已删除。"""
    rows=[]
    for path,data,body in c.cards(unit=unit):
        row={key:data.get(ALIASES.get(key,key),'') for _,key in FIELDS}
        try:
            extra = json.loads(data.get('crm_extra_fields_json', '{}'))
            if isinstance(extra, dict) and 'linked_account_id' in extra and not row['linked_account_id']:
                row['linked_account_id'] = extra.pop('linked_account_id')
            if not isinstance(extra, dict) or any(k in row for k in extra):
                raise ValueError('附加字段格式有误或与标准字段冲突')
        except (ValueError, TypeError) as exc:
            if skipped is not None:
                skipped[key(row)] = {'account': row.get('account_name', ''), 'path': str(path), 'reason': str(exc)}
            print('黄色提示：跳过客户卡 ' + str(path) + '：' + str(exc), file=sys.stderr)
            continue
        row.update(extra)
        row['id']=row['id'] or hashlib.sha256(key(row).encode()).hexdigest()[:12]
        rows.append(row)
    return rows

def validate(row, previous=None, unit='trade'):
    previous=previous or {}
    if any('\n' in str(row.get(k, '')) or '\r' in str(row.get(k, '')) for _, k in FIELDS):raise ValueError('客户字段不允许换行；长内容请放卡正文')
    if not row.get('account_name','').strip(): raise ValueError('缺 account_name，不建在跟商机')
    if row.get('stage_exit_evidence','').strip().lower() in ('待核','待补','未知','todo','tbd','none','无'):raise ValueError('阶段证据不能是待核或占位内容')
    if row.get('next_action','').strip() in ('继续跟进','跟进','follow up'): raise ValueError('next_action 必须是具体动作，不能写继续跟进')
    for field in ('due_date','last_meaningful_touch'):
        if row.get(field): c.date_value(row[field])
    for field,choices in [('temperature',['T1','T2','T3','T4','T5']),('value_tier',list('ABCD')),('channel_type','零售 经销 品牌 进口商 平台卖家 工厂 未知'.split())]:
        if row.get(field) and row[field] not in choices: raise ValueError(field+' 不在允许值中')
    if row.get('icp_score') and not 0 <= float(row['icp_score']) <= 10: raise ValueError('ICP 分须为 0–10')
    old=STAGES.get(previous.get('current_stage','lead'),previous.get('current_stage','lead'))
    new=STAGES.get(row.get('current_stage','lead'),row.get('current_stage','lead')) or 'lead'
    if new not in c.stages(unit): raise ValueError('未知阶段：'+new)
    if old!=new and new not in ('lost','dormant','lead') and (not row.get('stage_exit_evidence','').strip() or row.get('stage_exit_evidence')==previous.get('stage_exit_evidence')):
        raise ValueError('无阶段证据不得上移阶段')
    row['current_stage']=new

def apply_row(row, previous=None, unit='trade'):
    validate(row,previous, unit=unit)
    found=[x for x in c.cards(unit=unit) if key({k:x[1].get(ALIASES.get(k,k),'') for _,k in FIELDS})==key(row)]
    if found: path,data,body=found[0]
    else:
        path=unit_dir(unit, ROOT)/'clients'/('client-'+hashlib.sha256(key(row).encode()).hexdigest()[:16]+'.md')
        path.parent.mkdir(parents=True,exist_ok=True); data={};body='# '+row['account_name']+'\n\n读者：两者\n\n## 触点\n\n## 六维研究\n\n## 切入点\n\n## 动态\n\n## 30 天计划\n'
    for _,k in FIELDS:
        if k in row: data[ALIASES.get(k,k)]=row[k]
    extra={k:v for k,v in row.items() if k not in dict(FIELDS).values()}
    if extra or data.get('crm_extra_fields_json'):
        existing = json.loads(data.get('crm_extra_fields_json', '{}'))
        if 'linked_account_id' in row: existing.pop('linked_account_id', None)
        existing.update(extra)
        # ASCII escaping also keeps Unicode line separators inside the one-line card header.
        data['crm_extra_fields_json'] = json.dumps(existing, ensure_ascii=True)
    c.save_card(path,data,body)

def merge(base, local, remote):
    """双方改同一字段且值不同才冲突；不以文件 mtime 吞掉并发修改。"""
    merged=dict(local); conflicts=[]
    for field in set(remote)|set(local):
        b=base.get(field,'');l=local.get(field,'');r=remote.get(field,'')
        if r==b or r==l: continue
        if l==b: merged[field]=r
        else: conflicts.append({'field':field,'base':b,'card':l,'table':r})
    return merged,conflicts

def load_state(unit='trade'): return json.loads(state_path(unit).read_text()) if state_path(unit).exists() else {}
def save_state(state, unit='trade'):
    from trade_common import save_json
    save_json(state_path(unit),state)

def import_rows(rows, baseline=None, unit='trade'):
    skipped={}
    local={key(r):r for r in card_rows(skipped, unit=unit)}; baseline=load_state(unit=unit).get('baseline',{}) if baseline is None else baseline
    seen=set();duplicates=[];conflicts=[];pending=[]
    for row in rows:
        if '示例' in row.get('account_name',''): continue
        identity=key(row)
        if identity in seen: duplicates.append(row.get('account_name'));continue
        seen.add(identity)
        if identity in skipped:
            reason = '客户卡未通过读取校验，保留卡片原文，不覆盖' if identity in baseline else '无可用基线且客户卡未通过读取校验，跳过导入，不覆盖'
            print('黄色提示：' + skipped[identity]['path'] + '：' + reason, file=sys.stderr)
            continue
        old=local.get(identity,{})
        if old:
            proposed=dict(old);proposed.update(row)
            result,issues=merge(baseline.get(identity,old),old,proposed)
            # 无共同基线的外部导入不得覆盖已登记的非空事实。
            if identity not in baseline:
                issues=[{'field':f,'card':old.get(f),'table':v} for f,v in row.items() if old.get(f) and v!=old[f]]
            if issues: conflicts.append({'account':row['account_name'],'conflicts':issues});continue
            row=result
        validate(row,old, unit=unit);pending.append((row,old))
    for row,old in pending: apply_row(row,old, unit=unit)
    state=load_state(unit=unit);state['last_import']=dt.datetime.now(dt.timezone.utc).isoformat();state['conflicts']=conflicts;save_state(state, unit=unit)
    return {'imported':len(pending),'duplicates':duplicates,'conflicts':conflicts,'skipped':list(skipped.values())}

def write_workbook(path, rows, registry=None):
    try: import openpyxl
    except ImportError: return False
    from openpyxl.styles import Font,PatternFill,Alignment
    from openpyxl.worksheet.datavalidation import DataValidation
    wb=openpyxl.Workbook();wb.remove(wb.active)
    notes=[{'field':label+' '+k,'meaning':label,'missing':('缺失不建在跟商机' if k=='account_name' else '无证据不得上移阶段' if k in ('current_stage','stage_exit_evidence') else '必须写具体动作；不能写继续跟进' if k=='next_action' else '标待核，不编造；补原始证据后录入')} for label,k in FIELDS+REGISTRY]
    for title,records,fields in [('客户总表',rows,FIELDS),('客户登记台',registry or [],REGISTRY),('字段说明',notes,[('字段','field'),('含义','meaning'),('缺失处理','missing')])]:
        fields = export_fields(records, fields)
        ws=wb.create_sheet(title);ws.append(headers(fields));ws.freeze_panes='C2'
        for record in records: ws.append([record.get(k,'') for _,k in fields])
        ws.auto_filter.ref=ws.dimensions
        for cell in ws[1]: cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='244C62');cell.alignment=Alignment(wrap_text=True,vertical='center')
        ws.row_dimensions[1].height=44
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment=Alignment(wrap_text=True,vertical='top')
                cell.fill=PatternFill('solid',fgColor='EDF3F6' if cell.row%2==0 else 'FFFFFF')
                if isinstance(cell.value,str):
                    cell.data_type='s'
                    if re.fullmatch(r'https?://[^\s<>（）]+',cell.value): cell.hyperlink=cell.value
        for n,(_,keyname) in enumerate(fields,1):
            col=openpyxl.utils.get_column_letter(n);ws.column_dimensions[col].width=32 if keyname in ('notes','next_action','missing','score_evidence') else 23
            choices={'temperature':'T1,T2,T3,T4,T5','channel_type':'零售,经销,品牌,进口商,平台卖家,工厂,未知','value_tier':'A,B,C,D'}.get(keyname)
            if choices:
                dv=DataValidation(type='list',formula1='"'+choices+'"');dv.errorTitle='请使用允许值';dv.showErrorMessage=True;dv.errorStyle='stop';ws.add_data_validation(dv);dv.add(f'{col}2:{col}1048576')
        ws.sheet_properties.pageSetUpPr.fitToPage=True;ws.page_setup.orientation='landscape';ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0
    import subprocess
    import sys
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name('.'+path.stem+'.qa.xlsx')
    wb.save(temporary);wb.close()
    rules=path.with_suffix('.rules.json')
    specification={'row_heights':[{'sheet':name,'chars':60} for name in ('客户总表','客户登记台','字段说明')],
        'plaintext_urls':[{'sheet':name,'col':3} for name in ('客户总表','客户登记台')]}
    if not rules.exists():rules.write_text(json.dumps(specification,ensure_ascii=False,indent=2)+'\n')
    qa=Path(__file__).with_name('workbook_qa.py')
    if qa.exists():
        result=subprocess.run([sys.executable,'-B',str(qa),'check',str(temporary),'--rules',str(rules)],capture_output=True,text=True)
        if result.returncode:
            temporary.unlink();raise ValueError('工作簿质量门未过：'+result.stdout)
    temporary.replace(path)
    return True

def protect_export(path, unit='trade'):
    business_path(path, unit)
    if Path(path).resolve()==registry_path(unit).resolve():raise ValueError('客户总表不能覆盖客户登记台；请导出到新文件')
    if Path(path).resolve() in (table_path(unit).resolve(),table_path(unit).with_suffix('.xlsx').resolve(),registry_path(unit).resolve()) and table_changes(unit=unit):
        raise ValueError('总表有未同步编辑，请先 sync；未覆盖')

def export(path=None, force=False, unit='trade'):
    skipped={}
    path=business_path(path or table_path(unit), unit);rows=card_rows(skipped, unit=unit);registry=read_rows(registry_path(unit),REGISTRY, unit=unit)
    if not force:protect_export(path, unit=unit)
    if skipped:
        # 坏卡保持总表当前行（含未映射列）；无现行表时退回共同基线。
        preserved, issues = combined_tables(unit=unit)
        if any(issue['identity'] in skipped for issue in issues):
            raise ValueError('被跳过客户卡的总表行存在冲突；保留所有原表，请先核对冲突')
        rows = [r for r in rows if key(r) not in skipped]
        rows.extend(r for r in preserved if key(r) in skipped)
        retained = {key(r) for r in rows}
        for identity, info in skipped.items():
            print('黄色提示：' + info['path'] + ('：已保留总表原行' if identity in retained else '：无总表原行或基线可保留，未编造记录'), file=sys.stderr)
    if path.suffix=='.xlsx':
        if not write_workbook(path,rows,registry): raise ValueError('缺少 openpyxl，请导出 CSV')
    else: write_csv(path,rows)
    if path.resolve()==table_path(unit).resolve():
        write_workbook(table_path(unit).with_suffix('.xlsx'),rows,registry)
        state=load_state(unit=unit)
        baseline={key(r):r for r in rows if key(r) not in skipped}
        baseline.update({k:v for k,v in state.get('baseline',{}).items() if k in skipped})
        state.update(last_export=dt.datetime.now(dt.timezone.utc).isoformat(),baseline=baseline,registry_baseline={key(r):r for r in registry});save_state(state, unit=unit)
    return {'exported':len(rows),'file':str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else path.name,
            'skipped':list(skipped.values())}

def sync(path=None, unit='trade'):
    if path:
        if Path(path).resolve() not in (table_path(unit).resolve(),table_path(unit).with_suffix('.xlsx').resolve()):return import_rows(read_rows(path, unit=unit), unit=unit)
    rows,conflicts=combined_tables(unit=unit)
    registry,regconflicts=combined_registry(unit=unit)
    conflicts+=regconflicts
    if conflicts:return {'imported':0,'conflicts':conflicts}
    report=import_rows(rows, unit=unit)
    if not report['conflicts']:
        from registry import save_rows
        save_rows(registry, unit=unit)
        export(force=True, unit=unit)
    return report

def combined_registry(unit='trade'):
    base=load_state(unit=unit).get('registry_baseline',{});local={key(r):r for r in read_rows(registry_path(unit),REGISTRY, unit=unit)};conflicts=[]
    workbook=table_path(unit).with_suffix('.xlsx')
    if workbook.exists() and xlsx_available():
        from registry import validate as validate_registry
        for row in read_rows(workbook,REGISTRY,sheet='客户登记台', unit=unit):
            identity=key(row)
            if identity not in local:
                validate_registry(row, unit=unit);local[identity]=row
            else:
                result,issues=merge(base.get(identity,{}),local[identity],row)
                if issues:conflicts.append({'account':row.get('account_name'),'registry_conflicts':issues})
                else:validate_registry(result, unit=unit);local[identity]=result
    return list(local.values()),conflicts

def combined_tables(unit='trade'):
    base=load_state(unit=unit).get('baseline',{});merged={k:dict(v) for k,v in base.items()};conflicts=[]
    for p in (table_path(unit),table_path(unit).with_suffix('.xlsx')):
        if not p.exists():continue
        if p.suffix=='.xlsx' and not xlsx_available():continue
        for row in read_rows(p, unit=unit):
            identity=key(row)
            if identity not in merged:merged[identity]=row;continue
            value,issues=merge(base.get(identity,{}),merged[identity],row)
            if issues:conflicts.append({'identity':identity,'account':row.get('account_name'),'conflicts':issues,'source':p.name})
            else:merged[identity]=value
    return list(merged.values()),conflicts

def table_changes(unit='trade'):
    base=load_state(unit=unit).get('baseline',{})
    for p in (table_path(unit),table_path(unit).with_suffix('.xlsx')):
        if p.suffix=='.xlsx' and not xlsx_available():continue
        if p.exists() and {key(r):r for r in read_rows(p, unit=unit)}!=base:return True
    workbook=table_path(unit).with_suffix('.xlsx')
    if workbook.exists() and xlsx_available() and {key(r):r for r in read_rows(workbook,REGISTRY,sheet='客户登记台', unit=unit)}!=load_state(unit=unit).get('registry_baseline',{}):return True
    return False

def refresh_view(unit='trade'):
    if table_changes(unit=unit):return '表格有尚未同步的编辑；客户卡已保存，请 sync 后更新总表'
    export(force=True, unit=unit)
    return 'CRM 总表已更新'

def view_rows(unit='trade'):
    local={key(r):r for r in card_rows(unit=unit)};base=load_state(unit=unit).get('baseline',{})
    rows,issues=combined_tables(unit=unit)
    for row in rows:
        if '示例' in row.get('account_name',''): continue
        identity=key(row)
        if identity not in local: local[identity]=row
        else:
            combined,conflicts=merge(base.get(identity,local[identity]),local[identity],row)
            if not conflicts: local[identity]=combined
    return list(local.values())

def status(unit='trade'):
    state=load_state(unit=unit);base=state.get('baseline',{})
    current={key(r):r for r in view_rows(unit=unit)}
    return {'last_export':state.get('last_export','未导出'),'last_import':state.get('last_import','未导入'),
            'unsynced':sum(current.get(k)!=base.get(k) for k in set(current)|set(base)), 'conflicts':state.get('conflicts',[])}
