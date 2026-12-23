#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。订单转 PI 草稿；逐行核价、Decimal 复算，不发送。"""
import sys
sys.dont_write_bytecode = True
import csv
import os
import datetime as dt
import json
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from customer import ChineseParser, parse_unit_args
from pre_send_check import registered_rows, price_text, matching_price_rows
from trade_common import ROOT, inside, unique, safe_name, main_guard, unit_dir


def scalar(s):
    s = s.strip()
    if s.startswith(('"', "'")):
        if s.startswith('"'): return json.loads(s)
        if not s.endswith("'"): raise ValueError('YAML 引号未闭合')
        return s[1:-1].replace("''", "'")
    if any(c in s for c in '{}[]&*!|>'):
        raise ValueError('简易 YAML 只支持普通键值与 items 列表；复杂 YAML 请转换 JSON')
    return re.split(r'\s+#', s, 1)[0].strip()


def load_order(path):
    text = Path(path).read_text(encoding='utf-8')
    try: return json.loads(text, parse_float=Decimal)
    except json.JSONDecodeError: pass
    # Deliberately limited, deterministic YAML subset: root mapping + items list of flat mappings.
    result, current, in_items = {}, None, False
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith('#') or line.strip() in ('---', '...'): continue
        indent = len(line) - len(line.lstrip())
        clean = line.strip()
        if clean == 'items:' and indent == 0:
            result['items'] = []; in_items = True; continue
        is_item = clean.startswith('- ')
        if is_item:
            if not in_items: raise ValueError('YAML 列表只允许在 items 中')
            current = {}; result['items'].append(current); clean = clean[2:]
        if ':' not in clean: raise ValueError('YAML 行需要 key: value')
        key, value = clean.split(':', 1)
        if indent == 0 and not is_item: in_items = False; target = result
        else:
            if not in_items or current is None: raise ValueError('YAML 缩进或 items 结构错误')
            target = current
        if key.strip() in target: raise ValueError('YAML 重复字段：' + key)
        target[key.strip()] = scalar(value)
    return result


def number(value, positive=False):
    try: x = Decimal(str(value))
    except InvalidOperation: raise ValueError('金额或数量不是有效数字')
    if not x.is_finite() or x < 0 or (positive and x <= 0): raise ValueError('金额和数量必须为有限非负数，数量/单价须大于零')
    return x


def money(x): return x.quantize(Decimal('.01'), rounding=ROUND_HALF_UP)


def qty_matches(condition, qty):
    nums = re.findall(r'\d+(?:\.\d+)?', condition.replace(',', ''))
    if len(nums) == 2 and re.search(r'[-~～至]', condition): return Decimal(nums[0]) <= qty <= Decimal(nums[1])
    if len(nums) != 1: return False
    n = Decimal(nums[0])
    if re.search(r'>=|≥|以上|起|MOQ|minimum|\+', condition, re.I): return qty >= n
    if re.search(r'<=|≤|以下|maximum', condition, re.I): return qty <= n
    if re.search(r'>|大于|超过', condition): return qty > n
    if re.search(r'<|小于|低于', condition): return qty < n
    if not re.fullmatch(r'\s*\d+(?:\.\d+)?\s*(?:台|件|套|pcs|units)?\s*', condition, re.I): return False
    return qty == n


def make(order, unit="trade"):
    unit_dir(unit)
    if order.get("unit", unit) != unit: raise ValueError("订单业务部与当前任务不一致")
    aliases = {'客户':'customer','型号':'model','数量':'quantity','单价':'unit_price','币种':'currency','术语':'terms','付款':'payment','有效期':'valid_until'}
    order = {aliases.get(k,k):v for k,v in order.items()}
    for k in ('customer','currency','terms','payment','valid_until'):
        if not str(order.get(k, '')).strip(): raise ValueError('缺少订单字段：' + k)
    customer = safe_name(order['customer']); currency = str(order['currency']).upper()
    terms, payment = str(order['terms']).strip(), str(order['payment']).strip()
    expiry = dt.date.fromisoformat(str(order['valid_until']))
    if expiry < dt.date.today(): raise ValueError('订单有效期已过')
    raw_items = order.get('items', [order])
    if not isinstance(raw_items, list) or not raw_items: raise ValueError('items 必须为非空列表')
    rows = list(registered_rows(price_text(unit=unit))); items = []
    for raw in raw_items:
        raw = {aliases.get(k,k):v for k,v in raw.items()}
        model = safe_name(raw['model']); qty = number(raw['quantity'], True); price = number(raw['unit_price'], True)
        if str(raw.get('currency',currency)).upper() != currency: raise ValueError('同一 PI 不允许混币种')
        if qty != qty.to_integral_value(): raise ValueError('数量必须为正整数')
        matches = matching_price_rows(model, currency, price, rows)
        valid = False
        for row in matches:
            def cell(key): return row.fields.get(key, '')
            normalized = lambda s: re.sub(r'\s+', ' ', s).casefold().strip()
            if qty_matches(cell('数量条件'), qty) and normalized(cell('贸易术语及地点')) == normalized(terms) and expiry <= dt.date.fromisoformat(cell('有效期')):
                config = str(raw.get('configuration', '')).strip()
                registered_model = cell('型号/配置')
                suffix = re.sub(r'^' + re.escape(model) + r'(?=\s|$)', '', registered_model, flags=re.I).strip()
                if config != suffix: continue
                valid = True; break
        if not valid: raise ValueError(f'未登记价或适用条件不匹配：{model} {currency} {price}；请核对配置、数量、术语地点及有效期')
        amount = money(qty * price)
        if 'amount' in raw and number(raw['amount']) != amount: raise ValueError('行金额与独立复算不符')
        items.append([model, str(raw.get('configuration','')), str(qty), str(price), currency, str(amount)])
    total = sum((Decimal(i[-1]) for i in items), Decimal(0))
    if 'total' in order and number(order['total']) != total: raise ValueError('总额与独立复算不符')
    percent = order.get('deposit_percent')
    if percent is None:
        m = re.search(r'(\d+(?:\.\d+)?)\s*%\s*(?:deposit|定金|预付)', payment, re.I)
        if m: percent = m.group(1)
        else: raise ValueError('请明确 deposit_percent（0–100），不得从模糊付款条件猜定金')
    percent = number(percent)
    if percent > 100: raise ValueError('定金比例不得大于100%')
    m = re.search(r'(\d+(?:\.\d+)?)\s*%\s*(?:deposit|定金|预付)', payment, re.I)
    if m and number(m.group(1)) != percent: raise ValueError('付款条款与定金比例不一致')
    m = re.search(r'(\d+(?:\.\d+)?)\s*%\s*(?:balance|尾款)', payment, re.I)
    if m and number(m.group(1)) != 100-percent: raise ValueError('付款条款与尾款比例不一致')
    deposit = money(total * percent / 100); balance = total - deposit
    for k,v in [('deposit', deposit), ('balance', balance)]:
        if k in order and number(order[k]) != v: raise ValueError(k + ' 与独立复算不符')
    outdir = inside(unit_dir(unit) / 'outputs/quotes' / customer, unit_dir(unit)); outdir.mkdir(parents=True, exist_ok=True)
    stem = str(dt.date.today()) + '-' + safe_name(items[0][0]); base = outdir / stem
    n = 0
    while True:
        reservation = base.with_name('.' + base.name + '.reserve')
        try:
            fd = os.open(str(reservation), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            n += 1; base = outdir / (stem + '-' + str(n)); continue
        os.close(fd)
        if any(base.with_name(base.name + ext).exists() for ext in ('.md','.csv','.xlsx','.pdf')):
            reservation.unlink()
            n += 1; base = outdir / (stem + '-' + str(n)); continue
        break
    try:
        headers = ['型号','配置','数量','单价','币种','行金额']
        meta = [('客户',customer),('贸易术语及地点',terms),('付款',payment),('有效期',str(expiry)),('总额',str(total)),('定金',str(deposit)),('尾款',str(balance))]
        esc = lambda v: str(v).replace('|','\\|').replace('\n',' ')
        md = '# PI 草稿（读者：两者）\n\nDRAFT_ONLY / NOT_SENT · 金额已复算，尚需主体、银行与交期核验及人审。\n\n'
        md += '\n'.join(f'- {k}：{v}' for k,v in meta) + '\n\n|'+'|'.join(headers)+'|\n|'+'|'.join(['---']*6)+'|\n'
        md += '\n'.join('|'+'|'.join(esc(v) for v in row)+'|' for row in items)+'\n'
        with base.with_name(base.name + '.md').open('x', encoding='utf-8') as f: f.write(md)
        csvsafe = lambda v: "'"+str(v) if str(v).startswith(('=','+','-','@')) else str(v)
        with base.with_name(base.name + '.csv').open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f); w.writerow(headers); w.writerows([[csvsafe(v) for v in row] for row in items]); w.writerow([]); w.writerows([[csvsafe(v) for v in row] for row in meta])
        try:
            from openpyxl import Workbook
        except ImportError: print('可选 XLSX：python3 -m pip install openpyxl')
        else:
            wb=Workbook(); ws=wb.active; ws.title='PI 草稿'; ws.append(headers)
            for row in items: ws.append([csvsafe(v) for v in row])
            ws.append([])
            for row in meta: ws.append([csvsafe(v) for v in row])
            ws.append(['DRAFT_ONLY / NOT_SENT'])
            xlsx=base.with_name(base.name+'.xlsx');rules=base.with_name(base.name+'.rules.json')
            rules.write_text(json.dumps({'assertions':[{'sheet':'PI 草稿','cell':'B'+str(len(items)+7),'equals':str(total)}],
                'row_heights':[{'sheet':'PI 草稿','chars':60}]},ensure_ascii=False,indent=2)+'\n', encoding="utf-8")
            wb.save(xlsx);wb.close()
            import subprocess
            qa=subprocess.run([sys.executable,'-B',str(ROOT/'os/bin/workbook_qa.py'),'check',str(xlsx),'--rules',str(rules)],capture_output=True,text=True,encoding="utf-8")
            if qa.returncode:
                xlsx.unlink();raise ValueError('PI 工作簿质量门未过：'+qa.stdout)
            print(xlsx)
        try:
            from reportlab.pdfgen import canvas
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.cidfonts import UnicodeCIDFont
            from reportlab.lib.utils import simpleSplit
        except ImportError: print('可选 PDF：python3 -m pip install reportlab')
        else:
            pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
            c=canvas.Canvas(str(base.with_name(base.name + '.pdf'))); y=800
            for line in md.splitlines():
                for segment in simpleSplit(line, 'STSong-Light', 10, 500) or ['']:
                    if y < 45: c.showPage(); y=800
                    c.setFont('STSong-Light',10); c.drawString(40,y,segment); y-=16
            c.save(); print(base.with_name(base.name + '.pdf'))
        print(f'总额 {currency} {total}；定金 {deposit}；尾款 {balance}\n{base.with_name(base.name + ".md")}\n{base.with_name(base.name + ".csv")}')
    finally:
        reservation.unlink(missing_ok=True)


def main():
    p=ChineseParser(description=__doc__); p.add_argument('order'); a=parse_unit_args(p); make(load_order(a.order),unit=a.unit)

if __name__ == '__main__': sys.exit(main_guard(main))
