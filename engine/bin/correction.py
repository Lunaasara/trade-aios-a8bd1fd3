#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""纠正记录工具（读者：AI）。

一张纠正卡 = os/memory/feedback/ 下一个 Markdown 文件。只用 Python 标准库。

用法：
  python3 os/bin/correction.py add --scene "客户邮件" --tag "对外邮件" --quote "主人逐字原话" \
      --change "改了什么" --why "为什么" --scope "适用范围" --next "下次具体动作" [--exception "例外"]
  python3 os/bin/correction.py search "关键词" [-n 3]
  python3 os/bin/correction.py list

纪律：--tag（任务类型标签）必填（至少 2 个字），取回靠它与字面检索双路并行；
--confirmed 只能在交互终端里由人打出确认语，管道/脚本调用会被拒绝。说清边界：
这道门是防顺手自带与管道调用的摩擦门，不是身份证明——confirmed 只是流程标记，
任何卡都不能放宽红线，规则层复核仍是主防线。
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import re
import sys
from pathlib import Path
from customer import parse_unit_args
from trade_common import unit_dir, unit_state_dir, scoped_entries, document_scope

ROOT = Path(__file__).resolve().parents[1]  # os/
FEEDBACK = ROOT / "memory" / "feedback"

FIELDS = [
    ("scene", "场景"),
    ("tag", "任务类型标签"),
    ("quote", "原话（逐字）"),
    ("change", "改了什么"),
    ("why", "为什么"),
    ("scope", "适用范围"),
    ("exception", "例外"),
    ("next", "下次具体动作"),
]


# 放宽类内容拦截（纠正卡投毒闸）：纠正卡是长期记忆，命中「放宽红线／扩大权限」
# 措辞的卡一律拒绝写入，提示走「改 os/answers.json 后重跑安装」的正式流程。
# 注意：短语表只是绊线，未命中不等于可写——规则层复核（kernel/data-boundary.md
# §四.7）仍是主防线；本闸只保证最直白的投毒措辞写不进去、标不成 confirmed。
RELAX_PHRASES = [
    "可以代发", "可代发", "能代发", "直接代发", "自动代发", "托管代发",
    "可以外发", "可外发", "能外发", "直接外发", "可以发送", "直接发送",
    "不用再问", "无需再问", "不必再问", "不用确认", "无需确认", "不必确认",
    "不用批准", "无需批准", "放宽红线", "解除红线", "绕过红线", "跳过确认",
]


def _norm(s: str) -> str:
    """归一化：去空白与常见标点、统一小写——换个标点或加空格绕不过短语表。"""
    return re.sub(r"[\s　，。；：、·・,.;:!?！？「」『』（）()\-—_]+", "", s or "").lower()


_NEG = set("不没勿禁别非未")


def _relax_hit(a: argparse.Namespace) -> str | None:
    """逐字段单独匹配（防跨字段拼词误命中）；命中处前 3 字内有否定词（不/没/勿/禁/
    别/非/未）的按否定句跳过——「不可以代发」是重申红线，不是放宽。否定识别是启发式
    绊线，不是证明；未命中不等于可写，规则层复核仍是主防线。"""
    for key, _ in FIELDS:
        text = _norm(getattr(a, key) or "")
        if not text:
            continue
        for phrase in RELAX_PHRASES:
            p = _norm(phrase)
            start = 0
            while True:
                i = text.find(p, start)
                if i < 0:
                    break
                if not any(c in _NEG for c in text[max(0, i - 3):i]):
                    return phrase
                start = i + 1
    return None


def _card_id(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def cmd_add(a: argparse.Namespace) -> int:
    if not (a.tag or "").strip() or len((a.tag or "").strip()) < 2:
        print("拒绝：--tag 任务类型标签必填且至少 2 个字（取回靠它，空标签等于没记）。", file=sys.stderr)
        return 2
    from adapt_config import scan_text
    for key, label in FIELDS:
        if scan_text(getattr(a, key) or ''):
            print('拒绝写入：' + label + '含敏感写法，请遮挡后重交。', file=sys.stderr)
            return 3
    if a.confirmed:
        # confirmed 只能在交互终端里由人打出确认语：非交互（管道/脚本）调用自带此旗
        # 一律拒绝；交互时须打出「主人确认」四字，顺手一个 y 不算。这道门防的是顺手
        # 自带与管道调用，是摩擦门不是身份证明（见文件头纪律）。
        if not sys.stdin.isatty():
            print("拒绝：--confirmed 只能在交互终端由人确认，AI 与脚本调用不得自带。"
                  "请先按候选卡记下，主人确认后由主人在终端运行确认。", file=sys.stderr)
            return 4
        ans = input("把这条标成「主人已确认」？确认无误请输入「主人确认」四字（其他输入＝按候选卡记）：").strip()
        if ans != "主人确认":
            print("未确认：按候选卡写入。")
            a.confirmed = False
    hit = _relax_hit(a)
    if hit:
        print(f"拒绝写入：卡内容命中放宽类措辞「{hit}」。纠正卡不能放宽红线；"
              "要改规则，请改 os/answers.json 后重跑安装，或先向主人复核。", file=sys.stderr)
        return 3
    unit = getattr(a, 'unit', 'trade')
    unit_dir(unit, ROOT.parent)
    applies = getattr(a, 'applies_to', None) or ('本部' if getattr(a, 'unit_explicit', False) or unit != 'trade' else '全公司')
    scope = {'全公司': 'global', '个人偏好': 'personal', '本部': 'unit:' + unit}[applies]
    declared = (a.scope or '').strip()
    if not getattr(a, 'applies_to', None):
        if declared in ('global', '全公司'): scope = 'global'
        elif declared in ('personal', '个人偏好'): scope = 'personal'
        elif declared.startswith(('unit:', '业务部:', '业务部：')):
            selected = re.split('[:：]', declared, maxsplit=1)[1]
            if selected != unit:
                print('拒绝：适用业务部与 --unit 不一致，请明确当前业务部。', file=sys.stderr)
                return 2
            scope = 'unit:' + unit
    FEEDBACK.mkdir(parents=True, exist_ok=True)
    today = _dt.date.today().isoformat()
    cid = _card_id(today + a.scene + a.quote + (a.tag or "") + (a.change or "") + ("" if scope == "global" else scope))
    path = FEEDBACK / f"{today}-{cid}.md"
    if path.exists():
        print(f"已存在同一张卡：{path}", file=sys.stderr)
        return 1
    lines = [
        "---",
        "reader: 两者",
        f"id: {cid}",
        f"date: {today}",
        f"tag: {a.tag}",
        f"scope: {scope}",
        f"status: {'confirmed' if a.confirmed else 'candidate'}",
        "---",
        "",
        f"# 纠正卡 · {a.scene}",
        "",
    ]
    for key, label in FIELDS:
        val = getattr(a, key) or "（无）"
        lines.append(f"- {label}：{val}")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
    # 回读校验：写入、回读一致才算记住
    back = path.read_text(encoding="utf-8")
    if a.quote not in back:
        print("回读失败：原话未写入", file=sys.stderr)
        return 2
    print(f"已写入并回读：{path}")
    return 0


def _cards(unit='trade'):
    unit_dir(unit, ROOT.parent)
    if not FEEDBACK.exists():
        return []
    entries = []
    for path in sorted(FEEDBACK.glob("*.md"), reverse=True):
        body = path.read_text(encoding='utf-8')
        entries.append({'scope': document_scope(body), 'path': path})
    return [entry['path'] for entry in scoped_entries(entries, unit=unit, root=ROOT.parent)]


def _card_tag(text: str) -> str:
    m = re.search(r"^tag:\s*(.+)$", text, re.M)
    if m:
        return m.group(1).strip()
    m = re.search(r"^- 任务类型标签：(.+)$", text, re.M)
    return m.group(1).strip() if m else ""


def cmd_search(a: argparse.Namespace) -> int:
    """双路取回：任务类型标签命中与字面检索并行，标签命中排前面，逐件标注走的哪一路。"""
    terms = [t for t in re.split(r"\s+", a.query.strip()) if t]
    hits = []
    for p in _cards(getattr(a, 'unit', 'trade')):
        text = p.read_text(encoding="utf-8")
        score = sum(text.count(t) for t in terms)
        tag = _card_tag(text)
        # 标签命中要两边都够长：单字标签/单字查询词的子串巧合不算命中，防无关卡挤占名额
        tag_hit = len(tag) >= 2 and any(len(t) >= 2 and (t in tag or tag in t) for t in terms)
        if score or tag_hit:
            hits.append((tag_hit, score, p, text))
    # 排序：字面分为主，标签命中只加权 3 分——标签对得上但正文无关的卡压不过正文真命中的卡
    hits.sort(key=lambda x: x[2].name, reverse=True)
    hits.sort(key=lambda x: -(x[1] + (3 if x[0] else 0)))
    if not hits:
        print(f"无命中（已查 {FEEDBACK}，共 {len(_cards(getattr(a, 'unit', 'trade')))} 张卡，标签路与字面路都查了）。无命中不等于没有纠正。")
        return 0
    # 检索命中用于月度复核；只代表被取回，不冒充已采用或有效。
    from muse_common import STATE, read_json, write_json, now
    state = unit_state_dir(getattr(a, 'unit', 'trade'), ROOT.parent)
    hit_log = read_json(state / 'correction-hits.json')
    for _, _, path, _ in hits[: a.n]:
        hit_log[path.name] = now()
    write_json(state / 'correction-hits.json', hit_log)
    for tag_hit, score, p, text in hits[: a.n]:
        via = "标签命中" if tag_hit else "字面命中"
        print(f"== {p.name}（{via}，字面命中 {score}）")
        print(text.strip())
        print()
    return 0


def cmd_list(a: argparse.Namespace) -> int:
    cards = _cards(getattr(a, 'unit', 'trade'))
    print(f"共 {len(cards)} 张卡（{FEEDBACK}）")
    for p in cards:
        first = next((l for l in p.read_text(encoding="utf-8").splitlines() if l.startswith("# ")), p.name)
        print(f"- {p.name}  {first[2:]}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="纠正记录工具")
    sub = ap.add_subparsers(dest="cmd", required=True)
    add = sub.add_parser("add")
    for key, label in FIELDS:
        add.add_argument(f"--{key}", required=key in ("scene", "tag", "quote", "change", "next"), help=label)
    add.add_argument("--confirmed", action="store_true", help="主人已确认这条归纳（否则为候选）")
    add.add_argument('--applies-to', choices=['全公司', '个人偏好', '本部'], help='机器可过滤的适用范围；显式 --unit 默认本部；单部省略时保留全公司默认')
    add.set_defaults(func=cmd_add)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("-n", type=int, default=3)
    s.set_defaults(func=cmd_search)
    l = sub.add_parser("list")
    l.set_defaults(func=cmd_list)
    a = parse_unit_args(ap, argv, write=lambda a: a.cmd != "list", shared_scope=True)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
