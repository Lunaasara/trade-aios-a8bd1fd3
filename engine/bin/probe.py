#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。生成引擎 8 项能力探测清单、登记实测结果并列出未测项。"""
import sys
sys.dont_write_bytecode = True
import datetime as dt
import json
import re
from pathlib import Path
import adapt
from customer import ChineseParser, atomic_write
from trade_common import ROOT, inside, main_guard

ITEMS = [
    {
        'id': 'local_script',
        'label': '本地脚本',
        'name': '本地脚本执行',
        'probe': '跑一条无害命令（例如打印当前目录）并回读结果，对得上才算有。',
    },
    {
        'id': 'local_files',
        'label': '本机文件',
        'name': '本机文件读写',
        'probe': '在 os/ 下写一个测试文件、回读核对、再删掉，三步都成才算有。',
    },
    {
        'id': 'schedule',
        'label': '定时任务',
        'name': '定时任务',
        'probe': '建一个已禁用的测试任务再删掉，或列出现有任务能列全，才算有。',
    },
    {
        'id': 'browser',
        'label': '浏览器',
        'name': '浏览器（联网查资料）',
        'probe': '搜一个公开页面并读回它的标题与正文首段，对得上才算有。',
    },
    {
        'id': 'subagent',
        'label': '子代理',
        'name': '子代理（多会话）',
        'probe': '另开一个独立会话交一件小事，能拿回结果才算有。',
    },
    {
        'id': 'image',
        'label': '生图',
        'name': '生图',
        'probe': '生成一张极小的测试图，能拿到图文件才算有。',
    },
    {
        'id': 'video',
        'label': '视频',
        'name': '视频（生成或剪辑）',
        'probe': '把一张静帧做成几秒片段，或用本机工具剪一小段，能导出文件才算有。',
    },
    {
        'id': 'connectors',
        'label': '连接器',
        'name': '连接器（邮件、网盘、GitHub 等）',
        'probe': '对一个已接通的连接器做一次只读调用（例如读最新一条邮件的标题），能返回才算有。',
    },
]
ITEM_BY_ID = {x['id']: x for x in ITEMS}
DEFAULT_HEADER = ['引擎', '生图', '视频', '浏览器', '定时任务', '子代理', '本机文件', '连接器', '本地脚本', '状态']
PROBES_DOC = ROOT / 'os/kernel/engine-probes.md'
PROBE_DIR = ROOT / 'os/state/probes'


def _load_probe_guides():
    guides = {x['id']: dict(x) for x in ITEMS}
    if not PROBES_DOC.is_file():
        return guides
    sections = re.split(r'^##\s+', PROBES_DOC.read_text(encoding='utf-8'), flags=re.M)
    by_name = {x['name']: x['id'] for x in ITEMS}
    for sec in sections[1:]:
        lines = sec.splitlines()
        title = lines[0].strip()
        ident = by_name.get(title)
        if not ident:
            continue
        for line in lines[1:]:
            if line.startswith('- 怎么试：'):
                guides[ident]['probe'] = line.split('：', 1)[1].strip()
            elif line.startswith('- 没有时怎么办：'):
                guides[ident]['missing'] = line.split('：', 1)[1].strip()
            elif line.startswith('- 降级的代价：'):
                guides[ident]['cost'] = line.split('：', 1)[1].strip()
    return guides


def _parse_cap_table():
    path = adapt.CAP_FILE
    if not path.is_file():
        prefix = [
            '# 引擎能力表（读者：两者）',
            '',
            '开工时由 AI 按 `os/kernel/engine-adapter.md` 实测后填写，标「通过 YYYY-MM-DD 证据:路径」。',
            '',
        ]
        return prefix, list(DEFAULT_HEADER), [], []
    lines = path.read_text(encoding='utf-8').splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith('|')), None)
    if start is None:
        return lines + [''], list(DEFAULT_HEADER), [], []
    end = start
    while end < len(lines) and lines[end].startswith('|'):
        end += 1
    table_lines = lines[start:end]
    rows = [[c.strip() for c in line.strip('|').split('|')] for line in table_lines]
    header = rows[0]
    data_rows = []
    for r in rows[1:]:
        if r and all(re.fullmatch(r':?-{2,}:?', c or '---') for c in r):
            continue
        if len(r) < len(header):
            r = r + [''] * (len(header) - len(r))
        data_rows.append(r[:len(header)])
    return lines[:start], header, data_rows, lines[end:]


def _write_cap_table(prefix, header, rows, suffix):
    adapt.CAP_FILE.parent.mkdir(parents=True, exist_ok=True)
    out = list(prefix)
    out.append('| ' + ' | '.join(header) + ' |')
    out.append('|' + '|'.join('---' for _ in header) + '|')
    for r in rows:
        padded = r + [''] * (len(header) - len(r))
        out.append('| ' + ' | '.join(padded[:len(header)]) + ' |')
    out.extend(suffix)
    atomic_write(adapt.CAP_FILE, '\n'.join(out).rstrip() + '\n')


def run_probe(engine):
    guides = _load_probe_guides()
    states = adapt.capability_states(engine)
    checklist = []
    md_lines = [
        f'# {engine} 引擎能力探测清单（读者：AI）',
        '',
        '请按下列 8 项逐项实测，禁止猜测；每项测完后立即执行对应 `record` 命令记入 `os/memory/engine-capabilities.md`。',
        '',
    ]
    for item in ITEMS:
        ident = item['id']
        guide = guides[ident]
        cmd = (f"python3 os/bin/probe.py record --engine {engine} --item {ident} "
               f"--result ok|missing|degraded --note \"<实测现象与结果>\"")
        entry = {
            'item': ident,
            'label': item['label'],
            'name': guide['name'],
            'probe': guide['probe'],
            'current_status': states[ident],
            'record_command': cmd,
        }
        if guide.get('missing'):
            entry['missing_fallback'] = guide['missing']
        checklist.append(entry)
        md_lines.append(f"## {guide['name']}（{ident}）")
        md_lines.append(f"- 当前状态：{states[ident]}")
        md_lines.append(f"- 怎么试：{guide['probe']}")
        md_lines.append(f"- 登记命令：`{cmd}`")
        md_lines.append('')
    PROBE_DIR.mkdir(parents=True, exist_ok=True)
    checklist_path = inside(PROBE_DIR / f'{engine}-checklist.md')
    atomic_write(checklist_path, '\n'.join(md_lines))
    untested = [x['item'] for x in checklist if x['current_status'] == 'untested']
    return {
        'engine': engine,
        'total': len(checklist),
        'untested': untested,
        'checklist_file': checklist_path.relative_to(ROOT).as_posix(),
        'checklist': checklist,
        'next': f'逐项实测后运行 probe.py record --engine {engine} --item <项> --result ok|missing|degraded --note <说明>',
    }


def record_probe(engine, item, result, note, evidence=None):
    clean_note = re.sub(r'[\r\n]+', ' ', str(note or '')).replace('|', '/').strip()
    if not clean_note:
        raise ValueError('--note 说明不能为空')
    today = dt.date.today().isoformat()
    if evidence:
        ev = inside(evidence)
        if not ev.is_file():
            raise ValueError('指定证据文件不存在：' + str(evidence))
        ev_rel = ev.relative_to(ROOT).as_posix()
    else:
        PROBE_DIR.mkdir(parents=True, exist_ok=True)
        ev = inside(PROBE_DIR / f'{engine}-{item}.md')
        atomic_write(ev, (
            f"# 能力实测记录\n\n"
            f"- 引擎：{engine}\n"
            f"- 能力项：{item}（{ITEM_BY_ID[item]['name']}）\n"
            f"- 结果：{result}\n"
            f"- 日期：{today}\n"
            f"- 说明：{clean_note}\n"
        ))
        ev_rel = ev.relative_to(ROOT).as_posix()
    prefix_word = {'ok': '通过', 'missing': '没有', 'degraded': '降级'}[result]
    cell = f'{prefix_word} {today} 证据:{ev_rel} {clean_note}'
    prefix, header, rows, suffix = _parse_cap_table()
    col_label = ITEM_BY_ID[item]['label']
    if col_label not in header:
        raise ValueError('能力表缺少列：' + col_label)
    col_idx = header.index(col_label)
    row = next((r for r in rows if r and r[0] == engine), None)
    if row is None:
        row = [engine] + ['未实测'] * (len(header) - 1)
        rows.append(row)
    row[col_idx] = cell
    _write_cap_table(prefix, header, rows, suffix)
    # 写入后回读状态并更新状态汇总列
    states = adapt.capability_states(engine)
    untested = [x['id'] for x in ITEMS if states[x['id']] == 'untested']
    if '状态' in header:
        st_idx = header.index('状态')
        row[st_idx] = f'已实测 {today}' if not untested else f'部分实测 {len(ITEMS) - len(untested)}/{len(ITEMS)} {today}'
        _write_cap_table(prefix, header, rows, suffix)
    return {
        'engine': engine,
        'item': item,
        'result': result,
        'cell': cell,
        'evidence': ev_rel,
        'capabilities': sorted(adapt.capabilities(engine)),
        'untested': untested,
        'states': adapt.capability_states(engine),
    }


def status_probe(engine=None):
    answers_path = ROOT / 'os/answers.json'
    if engine:
        engines = [engine]
    elif answers_path.is_file():
        selected = re.split(r'[,，\s]+', str(adapt.read(answers_path).get('engines', '')))
        engines = [e for e in selected if e in adapt.ENGINES] or list(adapt.ENGINES)
    else:
        engines = list(adapt.ENGINES)
    details = []
    untested_map = {}
    for eng in engines:
        states = adapt.capability_states(eng)
        untested = [x['id'] for x in ITEMS if states[x['id']] == 'untested']
        ok = [x['id'] for x in ITEMS if states[x['id']] == 'ok']
        missing = [x['id'] for x in ITEMS if states[x['id']] == 'missing']
        degraded = [x['id'] for x in ITEMS if states[x['id']] == 'degraded']
        untested_map[eng] = untested
        details.append({
            'engine': eng,
            'complete': not untested,
            'tested_count': len(ITEMS) - len(untested),
            'total': len(ITEMS),
            'ok': ok,
            'missing': missing,
            'degraded': degraded,
            'untested': untested,
            'untested_labels': [ITEM_BY_ID[k]['name'] for k in untested],
        })
    return {
        'cap_file': adapt.CAP_FILE.relative_to(ROOT).as_posix(),
        'all_tested': all(d['complete'] for d in details),
        'untested': untested_map,
        'engines': details,
    }


def main():
    p = ChineseParser(description=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run', help='生成指定引擎 8 项能力探测清单')
    r.add_argument('--engine', choices=adapt.ENGINES, required=True)
    rec = sub.add_parser('record', help='登记一项能力实测结果到能力表')
    rec.add_argument('--engine', choices=adapt.ENGINES, required=True)
    rec.add_argument('--item', choices=[x['id'] for x in ITEMS], required=True)
    rec.add_argument('--result', choices=['ok', 'missing', 'degraded'], required=True)
    rec.add_argument('--note', required=True)
    rec.add_argument('--evidence')
    st = sub.add_parser('status', help='列出各引擎未测项与已测状态')
    st.add_argument('--engine', choices=adapt.ENGINES)
    a = p.parse_args()
    if a.cmd == 'run':
        out = run_probe(a.engine)
    elif a.cmd == 'record':
        out = record_probe(a.engine, a.item, a.result, a.note, a.evidence)
    else:
        out = status_probe(a.engine)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main_guard(main))
