#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。通用工作簿交付质量门：基线差分、链接、样式与派生断言；内容错误只报告。"""
import argparse, json, re, sys
from platform_compat import configure_output
configure_output()
sys.dont_write_bytecode = True
try:
    from openpyxl import load_workbook
except ImportError:
    print("SKIP：无 openpyxl，无法验 XLSX；请使用 CSV，不称 XLSX 已通过")
    sys.exit(2)

CJK = re.compile(r'[一-鿿]')
BAD_TARGET_CHARS = re.compile(r'[\s()（）【】\[\]<>"]')
fails = []

def report(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    if not ok:
        fails.append(name)

def rgb(c):
    """只认真 RGB 色；theme/indexed 色返回 None（不许把报错字符串当颜色）。"""
    if c is None or getattr(c, 'type', None) != 'rgb':
        return None
    v = c.rgb
    if not isinstance(v, str) or v == '00000000':
        return None
    return v

def norm6(v):
    if not v:
        return None
    return str(v)[-6:].upper()

def hexnorm(s):
    """规则色值归一：去 # 前缀、校验 6 位十六进制，非法直接报错（防静默假 PASS）。"""
    t = str(s).lstrip('#').upper()
    if len(t) == 8:
        t = t[-6:]
    if not re.fullmatch(r'[0-9A-F]{6}', t):
        raise ValueError(f'规则色值非法: {s!r}')
    return t

def fillof(cell):
    f = cell.fill
    if f is not None and f.patternType:
        return rgb(f.fgColor)
    return None

def links_of(ws):
    out = {}
    for row in ws.iter_rows():
        for c in row:
            if c.hyperlink:
                out[c.coordinate] = (c.hyperlink.target, c.hyperlink.location)
    return out

def loc_sheet(loc):
    if not loc:
        return None
    m = re.match(r"^'?([^'!]+)'?!", loc)
    return m.group(1) if m else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['check'])
    ap.add_argument('file')
    ap.add_argument('--baseline')
    ap.add_argument('--rules')
    ap.add_argument('--allow')
    a = ap.parse_args()

    rules = json.load(open(a.rules, encoding='utf-8')) if a.rules else {}
    allow = json.load(open(a.allow, encoding='utf-8')) if a.allow else {}
    allow_val = set(allow.get('value_changes', []))
    allow_link = set(allow.get('link_changes', []))
    allow_hyg = set(allow.get('target_hygiene_allow', []))
    allow_pt = set(allow.get('plaintext_url_allow', []))

    wb = load_workbook(a.file)
    base = load_workbook(a.baseline) if a.baseline else None

    # 0) 工作表集与顺序（防新增/删改表蒙混或 KeyError）
    if base is not None:
        same = wb.sheetnames == base.sheetnames
        report('工作表集', same, '一致' if same else f"成品 {wb.sheetnames} vs 基线 {base.sheetnames}")

    # 1) 内链完整性：External 伪内链+ location 指向的工作表必须存在
    bad, badloc = [], []
    for name in wb.sheetnames:
        for coord, (t, loc) in links_of(wb[name]).items():
            if t and not t.startswith(('http://', 'https://', 'mailto:')):
                bad.append(f"{name}!{coord}")
            if loc:
                s = loc_sheet(loc)
                if s and s not in wb.sheetnames:
                    badloc.append(f"{name}!{coord}->{s}")
    report('内链关系类型', not bad, f"External 伪内链 {len(bad)} 个 {bad[:5]}")
    report('内链目标存在', not badloc, f"指向不存在工作表 {len(badloc)} 个 {badloc[:5]}")

    # 2) 链接目标卫生：外部目标含中文/空白/括号/多网址 = 注记混入或拼接
    bad = []
    for name in wb.sheetnames:
        for coord, (t, loc) in links_of(wb[name]).items():
            if not t or t.startswith('#'):
                continue
            if (CJK.search(t) or BAD_TARGET_CHARS.search(t) or t.count('http') > 1) \
                    and f"{name}!{coord}" not in allow_hyg:
                bad.append(f"{name}!{coord}")
    report('链接目标卫生', not bad, f"目标不洁 {len(bad)} 个 {bad[:5]}")

    if base is not None:
        # 3) 基线值差分（带类型比较，防 1/True 混同）
        def key(v):
            if isinstance(v, bool):
                return ('bool', v)
            if isinstance(v, (int, float)):
                return ('num', float(v))
            return (type(v).__name__, v)
        diffs = []
        for name in base.sheetnames:
            if name not in wb.sheetnames:
                continue
            x, y = base[name], wb[name]
            for r in range(1, max(x.max_row, y.max_row) + 1):
                for col in range(1, max(x.max_column, y.max_column) + 1):
                    if key(x.cell(r, col).value) != key(y.cell(r, col).value):
                        coord = y.cell(r, col).coordinate
                        if f"{name}!{coord}" not in allow_val:
                            diffs.append(f"{name}!{coord}")
        report('基线值差分', not diffs, f"意料外值变化 {len(diffs)} 处 {diffs[:5]}")

        # 4) 基线链接差分（双向：丢失、改动、新增都要在清单内）
        lost = []
        for name in base.sheetnames:
            if name not in wb.sheetnames:
                continue
            bl, nl = links_of(base[name]), links_of(wb[name])
            for coord in set(bl) | set(nl):
                if bl.get(coord) != nl.get(coord) and f"{name}!{coord}" not in allow_link:
                    lost.append(f"{name}!{coord}")
        report('基线链接保全', not lost, f"意料外链接变化 {len(lost)} 处 {lost[:5]}")

    # 5) 斑马纹：行集与基线一致 + 无空格洞（含显式白）+ 非斑马行无溢出灰
    for spec in rules.get('banding', []):
        ws = wb[spec['sheet']]
        fill = hexnorm(spec['fill'])
        banded = {r for r in range(2, ws.max_row + 1)
                  if norm6(fillof(ws.cell(r, spec['band_col']))) == fill}
        holes = sum(1 for r in banded for col in range(1, ws.max_column + 1)
                    if norm6(fillof(ws.cell(r, col))) in (None, 'FFFFFF'))
        stray = sum(1 for r in range(2, ws.max_row + 1) if r not in banded
                    for col in range(1, ws.max_column + 1)
                    if norm6(fillof(ws.cell(r, col))) == fill)

        def maxrun(s):
            best = cur = 0
            prev = None
            for r in sorted(s):
                cur = cur + 1 if prev is not None and r == prev + 1 else 1
                best = max(best, cur)
                prev = r
            return best

        ok = holes == 0 and len(banded) > 0 and stray == 0
        msg = f"斑马行 {len(banded)}、空格洞 {holes}、最长连灰 {maxrun(banded)}、非斑马行溢出灰 {stray}"
        if base is not None and spec['sheet'] in base.sheetnames:
            bws = base[spec['sheet']]
            bset = {r for r in range(2, bws.max_row + 1)
                    if norm6(fillof(bws.cell(r, spec['band_col']))) == fill}
            same = banded == bset
            ok = ok and same
            msg += f"、与基线行集一致 {same}"
        report(f"斑马纹[{spec['sheet']}]", ok, msg)

    # 6) 状态值→样式映射（精确优先+最长前缀；companion 双向；forbid_fill）
    for spec in rules.get('status_styles', []):
        ws = wb[spec['sheet']]
        col = spec['col']
        mp = spec['map']
        keys_sorted = sorted(mp.keys(), key=len, reverse=True)
        bad = []
        for r in range(2, ws.max_row + 1):
            c = ws.cell(r, col)
            v = c.value
            if v is None:
                continue
            hit = v if v in mp else next((k for k in keys_sorted
                                           if isinstance(v, str) and v.startswith(k)), None)
            if hit is None:
                bad.append(f"{c.coordinate}(值不在映射表:{v})")
                continue
            want = mp[hit]
            if 'fill' in want and norm6(fillof(c)) != hexnorm(want['fill']):
                bad.append(f"{c.coordinate}(填充 {norm6(fillof(c))}≠{want['fill']})")
            for fb in want.get('forbid_fill', []):
                if norm6(fillof(c)) == hexnorm(fb):
                    bad.append(f"{c.coordinate}(禁用填充 {fb})")
            if 'font' in want and norm6(rgb(c.font.color)) != hexnorm(want['font']):
                bad.append(f"{c.coordinate}(字色不符)")
            if 'bold' in want and bool(c.font.bold) != want['bold']:
                bad.append(f"{c.coordinate}(粗体不符)")
            comp = spec.get('companion')
            if comp:
                cc = ws.cell(r, comp['col'])
                has = norm6(fillof(cc)) == hexnorm(comp['fill'])
                if v == comp['when'] and not has:
                    bad.append(f"{cc.coordinate}(伴随列应有填充)")
                if v != comp['when'] and has:
                    bad.append(f"{cc.coordinate}(伴随列残留填充)")
        report(f"状态样式[{spec['sheet']}!{col}]", not bad, f"违规 {len(bad)} 处 {bad[:5]}")

    # 7) 派生断言：字面值 / 词边界包含 / 跨表计数（计数从明细算，防派生数据遗漏）
    bad = []
    for s in rules.get('assertions', []):
        if 'count_where' in s:
            cw, tg = s['count_where'], s['target']
            n = sum(1 for r in range(2, wb[cw['sheet']].max_row + 1)
                    if wb[cw['sheet']].cell(r, cw['col']).value == cw['value'])
            v = wb[tg['sheet']][tg['cell']].value
            if v != n:
                bad.append(f"{tg['sheet']}!{tg['cell']}={v}≠明细计数{n}")
            continue
        v = wb[s['sheet']][s['cell']].value
        if isinstance(v, str) and v.startswith('='):
            bad.append(f"{s['sheet']}!{s['cell']} 是公式格，字面断言未验（须回 Excel 复核）")
            continue
        if 'equals' in s and v != s['equals']:
            bad.append(f"{s['sheet']}!{s['cell']}={v}≠{s['equals']}")
        if 'contains' in s:
            pat = s['contains']
            rx = re.compile(r'(?<!\d)' + re.escape(pat) + r'(?!\d)') if pat.isdigit() else None
            found = (rx.search(str(v)) if rx else (pat in str(v)))
            if not found:
                bad.append(f"{s['sheet']}!{s['cell']} 不含 '{pat}'")
    if rules.get('assertions'):
        report('派生数字断言', not bad, f"不符 {len(bad)} 处 {bad[:5]}")

    # 8) 固定行高截断风险
    for spec in rules.get('row_heights', []):
        ws = wb[spec['sheet']]
        start = 1 if spec.get('include_header') else 2
        n = 0
        for r in range(start, ws.max_row + 1):
            if ws.row_dimensions[r].height is not None:
                if any(isinstance(c.value, str) and len(c.value) > spec.get('chars', 60)
                       for c in ws[r]):
                    n += 1
        report(f"行高截断[{spec['sheet']}]", n == 0, f"固定行高且含长文本的行 {n} 行")

    # 9) 纯文本网址未挂链接
    for spec in rules.get('plaintext_urls', []):
        ws = wb[spec['sheet']]
        n, ex = 0, []
        for r in range(2, ws.max_row + 1):
            c = ws.cell(r, spec['col'])
            if c.hyperlink or not isinstance(c.value, str):
                continue
            if re.match(r'^\s*(https?://|www\.|linkedin\.com/)', c.value) \
                    and f"{spec['sheet']}!{c.coordinate}" not in allow_pt:
                n += 1
                ex.append(c.coordinate)
        report(f"纯文本网址[{spec['sheet']}!{spec['col']}]", n == 0, f"未挂链接 {n} 格 {ex[:5]}")

    print('结论:', 'FAIL' if fails else 'PASS', f"({len(fails)} 项未过)" if fails else '')
    sys.exit(1 if fails else 0)

if __name__ == '__main__':
    main()
