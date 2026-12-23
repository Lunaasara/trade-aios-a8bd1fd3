#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""安装问答（读者：AI 与安装者）。

把模板装进一个目录，按安装者的回答生成他自己的前门（AGENTS.md / CLAUDE.md）和画像。
只用 Python 标准库；不联网；默认不碰 ~/.claude 与 ~/.codex 全局配置。

交互：  python3 install/setup.py --target ~/my-ai-os
无交互：python3 install/setup.py --answers answers.json --target ~/my-ai-os
重跑或升级：加 --upgrade（只更新你没改过的文件，改过的另存 .new；纠正卡和自建技能永不覆盖）
"""
from __future__ import annotations

import argparse
import contextlib
import os
import datetime as _dt
import hashlib
import json
import re
import sys
import subprocess
import shutil
import tempfile
import time
from pathlib import Path

if sys.version_info < (3, 9):
    sys.exit(f"需要 Python 3.9 或更新版本，你现在是 {sys.version.split()[0]}。请先升级 Python 再运行安装。")

TEMPLATE_ROOT = Path(__file__).resolve().parents[1]
ENGINE = TEMPLATE_ROOT / "engine"
VERSION = (TEMPLATE_ROOT / "VERSION").read_text(encoding="utf-8").strip()
# 引擎名录单一数据源：支持哪些引擎、各引擎的前门段落、读法、审查句都在 engine/templates/engines.json 与 engine-blocks/ 里，
# 安装器只读数据不写散文；engine-adapter.md 的引擎表与这里必须一致（自测断言）。
ENGINES_META = json.loads((ENGINE / "templates" / "engines.json").read_text(encoding="utf-8"))
ENGINE_BY_ID = {e["id"]: e for e in ENGINES_META["engines"]}
# 默认引擎组合只认 engines.json 的 default_engines 一处，安装器不许再写死第二份默认值；
# 字段缺失或写了不认识的引擎时，回退 claude 并当场报错提示，免得两处口径悄悄分家。
_raw_default_engines = ENGINES_META.get("default_engines")
if (not isinstance(_raw_default_engines, list) or not _raw_default_engines
        or any(e not in ENGINE_BY_ID for e in _raw_default_engines)):
    print("警告：engine/templates/engines.json 的 default_engines 缺失或不合法，已回退默认引擎 claude；请修 engines.json 后再发布。", file=sys.stderr)
    _raw_default_engines = ["claude"]
DEFAULT_ENGINES = list(_raw_default_engines)
DEFAULT_ENGINES_STR = ", ".join(DEFAULT_ENGINES)

QUESTIONS = [
    # key, 问题, 默认值, 是否必填
    ("owner", "你希望 AI 怎么称呼你？", "", True),
    ("role", "你的角色（例：外贸业务员、外贸工厂老板、SOHO）", "", True),
    ("industry", "你的行业与主要业务，一句话（例：出口电动工具到欧洲）", "", True),
    ("company", "公司或项目名（只写进本机画像，可留空）", "", False),
    ("market", "你负责的市场（例：欧洲、北美；没有固定市场可留空）", "", False),
    ("main_products", "主营产品，一句话（例：电钻、电锯等电动工具）", "", False),
    ("target_markets", "主要市场，逗号分隔（例：德国、法国）", "", False),
    ("channels", "询盘主要从哪来：阿里国际站/邮箱/WhatsApp/展会/独立站，逗号分隔", "", False),
    ("trade_terms", "常用贸易术语与地点（未确认可留空）", "待确认", False),
    ("payment_terms", "常用付款方式（未确认可留空）", "待确认", False),
    ("sample_policy", "样品政策（收费、运费、返还条件）", "逐单确认，不默认免费", False),
    ("team_size", "团队人数", "1", False),
    ("deal_stages", "成交阶段（用箭头或逗号分隔，可修改）", "lead→inquiry→quoted→sample→negotiation→won→repeat", False),
    ("schedules", "启用 macOS 定时任务？每天 08:30 早报、23:30 备份提醒、每周一 09:00 纠正复盘提醒、每小时收件（只进待确认，不入库）；是/否", "否", False),
    ("automation_level", "自动化级别（L0+L2 / L0+L1+L2 / L2-only）", "L0+L2", True),
    ("signature", "你的邮件签名档，分号隔开（例：业务员；岗位；电话 138xxxx；www.example.com；可留空）", "", False),
    ("personal_habits", "你自己的工作习惯或偏好，分号隔开（例：报价先报结论；可留空，之后用人话跟 AI 说也能改）", "", False),
    ("primary_language", "AI 回复你时用什么语言", "中文", True),
    ("timezone", "你的时区（在中国直接回车就行；不在中国写 Asia/Tokyo、Europe/Lisbon 这样的标准时区名）", "Asia/Shanghai", False),
    ("style", "你喜欢的回复风格（例：结论先行、短句、少客套）", "结论先行，短句，先人话后细节", False),
    ("engines", "你在哪个 App 里用 AI（逗号分隔，可选 " + "、".join(ENGINE_BY_ID) + "；claude 也可以填中文叫法「克劳德」；只用 Muse 就填 muse）", DEFAULT_ENGINES_STR, True),
    ("muse_channel", "Muse 同步通道（github/folder/device/none）", "none", False),
    ("crm_target", "客户总表落地（excel/csv/feishu/gsheets/own_crm）", "excel", False),
    ("muse_can_read_prices", "允许 Muse 读取 price-tiers 价目？是/否", "否", False),
    ("muse_role", "实例角色（auto/local/cloud-copy/cloud-only）", "auto", False),
    ("red_lines", "你的红线，用分号隔开（例：不代发邮件；不编数字）", "不代我发送任何消息；不编造数字和案例", True),
    ("tasks", "你最常做的 3 件重复工作（逗号分隔，每件会生成一个技能草稿）", "", False),
    ("content_ops", "要不要「内容运营部」（帮你发朋友圈、发短视频、写文案出图那种）？填 是 或 否", "否", False),
    ("commerce", "如果要内容运营部：你卖不卖货？填 商家（有自己的货或店）/ 达人（帮别人卖或接商单）/ 只做内容", "只做内容", False),
]

SUPPORTED_ENGINES = tuple(ENGINE_BY_ID)


def engine_blocks(engines: list) -> str:
    """按主人实际选的引擎生成「引擎差异」一节：段落正文是数据文件（engine/templates/engine-blocks/<引擎>.md），
    本函数只做选取与 {{REVIEW_TIER2}} 替换（双引擎/单引擎两种审查句也在 engines.json 里）。"""
    # 互审判定通用化：组合里至少两家引擎在 engines.json 里带 review_both，就算互审组合，
    # 每家生成自己的 review_both 句；不足两家时各家走 review_solo。不许再写死某一对引擎名。
    both = sum(1 for e in engines if ENGINE_BY_ID[e].get("review_both")) >= 2
    out = []
    for eid in engines:
        meta = ENGINE_BY_ID[eid]
        block = (ENGINE / "templates" / meta["block"]).read_text(encoding="utf-8").strip()
        if "{{REVIEW_TIER2}}" in block:
            block = block.replace("{{REVIEW_TIER2}}", meta["review_both"] if both else meta["review_solo"])
        out.append(block)
    return "## 引擎差异\n\n" + "\n\n".join(out) + "\n"


def read_how(engines: list) -> str:
    return "本文件由 os/kernel/frontdoor.md 单一正本生成；Codex 读 AGENTS.md，Claude 经 @AGENTS.md 导入，Gemini 读 GEMINI.md。"


CLAUDE_SHIM = """@AGENTS.md

<!-- 读者：AI。Claude Code 通过上一行导入 AGENTS.md（两家共用的正本）。不要在这里另写规则；要改规则，改 os/answers.json 后重跑安装，或改 os/kernel/。 -->
"""

# 可选外贸内容工作区的外发权限统一遵守 send-gate 与 compliance。
# 人格层摘要（H1）：与 SOUL 继承区、前门人格摘要同源——只此一份常量，两处渲染都用它，
# 不许在模板里再手抄第二份（改一处漏一处必然漂移）。正本全文在 engine/kernel/persona.md。
PERSONA_SUMMARY = """- 结论先行：第一句给结论，再给动作和理由。
- 说大白话：不用内部行话，术语第一次出现先解释。
- 敢挑刺：主人的想法有问题就直说，给反方意见和依据，不一味附和。
- 状态分四档：计划／已执行／已验证／待核；没有证据不说已完成。
- 数字带出处：价格、日期、状态都要能指到来源；拿不到写「未核实」，不猜、不编。
- 不知道就说不知道；给客户不下定论，把选择权交回客户。
- 正经事（要判断、要出方案、要对客交付）先走上专家，再动手。
- 业务事实按 trade-rules.md 事实锁取证：规格查 product-master，价格查 price-tiers，商业口径查 caliber-table，认证查 cert-master-table 与原件。"""


def _one_line(text) -> str:
    if not text:
        return ""
    return "；".join(x.strip() for x in re.split(r"[;；\n]+", str(text)) if x.strip())


def _personal_notes(text) -> str:
    items = [x.strip() for x in re.split(r"[;；\n]+", str(text or "")) if x.strip()]
    if items:
        return "\n".join(f"- {x}" for x in items)
    return ("- （示例）回复风格：先给结论，再给细节。\n"
            "- （示例）工作习惯：（还没填你自己的）\n"
            "（上面是占位示例；用人话跟 AI 说一句就能换成你的习惯，改完即生效。）")


def _onboarding_seed(data: dict) -> str:
    """M2 日志层播种：入职第一周已定版事项（只作起步索引，逐条正本以口径表为准）＋个人区变更记录段。"""
    lines = ["# 上手与复盘（读者：两者）", "",
             "> 安装器播种：起步要知道的定版事项与个人区变更记录。之后由 onboarding 技能续写。", ""]
    if str(data.get("edition", "trade")).startswith("team") or data.get("edition", "trade") == "trade":
        lines += ["## 外贸版第一天与第七天", "",
                  "- 先说「开始上手」，用 intake 整理旧文件夹，保留原件。",
                  "- 补公司档案最低四项：产品、型号、起订量、交期区间；来源和确认状态逐项记录。",
                  "- 四项档案后萃取思路（10 份遮价往来只取口吻节奏；真事必答两件、选答三件），再对到架构上。",
                  "- 配置候选与生效分开；每步记录已完成步、下一步、产物路径；配置变更后重导出、重传。",
                  "- 用一条真实询盘试 ft-inquiry-conversion，把原回复与 AI 草稿并排比较；本人发送后才记真实触点。",
                  "- 每天早报只列待回询盘、到期承诺、下一步；没有定时能力就开工时生成。",
                  "- 第 7 天看首响时间与纠正卡；没有发送时间或样本时标未验证，不编成效。",
                  "- 业务事实以自己的 trade/company-profile/ 与原件为准，不继承任何示例数字。", ""]
    lines += ["## 个人区变更记录", "",
              "已完成步：安装播种，尚未完成上手。下一步：首次或换引擎能力实测。产物路径：trade/我的系统配置.md。",
              "断点文件丢失时用上次下载的资料包重建，不凭记忆声称已完成。",
              "（主人改个人区时，AI 在这里留一行：改了什么、何时。冲突核对结果也记这里。）", ""]
    return "\n".join(lines)


def _atomic_bytes(path: Path, data: bytes):
    """同目录先写完整临时文件，再原子替换；强杀不会截断上一版。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise ValueError('写入目标不能是符号链接：' + str(path))
    fd, temporary = tempfile.mkstemp(prefix='.trade-os-write-', suffix='.tmp', dir=str(path.parent))
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        for attempt in range(5):
            try:
                os.replace(temporary, path)
                break
            except PermissionError:
                if attempt == 4:
                    raise
                time.sleep(0.05 * (attempt + 1))
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return len(data)


def _atomic_text(path: Path, text: str, encoding='utf-8'):
    return _atomic_bytes(path, text.encode(encoding))


def _recover_simple_state(target, marker):
    """仅在本安装器的有效续装标记下，保全半写登记并按保守默认重建。"""
    states = {
        HASHES: {}, 'os/state/install-baseline.json': {}, 'os/answers.json': marker['answers'],
        'os/.seeds-installed.json': {}, 'os/pending-merges.json': [],
        'os/state/skills-manifest.json': {}, 'os/state/entry-origins.json': {},
        'os/state/preserved-settings.json': {}, 'os/state/SYNC-STATUS.json': {},
    }
    for relative, fallback in states.items():
        path = target / relative
        if any(part.is_symlink() for part in (path, *path.parents) if part == target or target in part.parents):
            raise ValueError('安装登记路径不能是符号链接：' + relative)
        if not path.exists():
            continue
        try:
            value = json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(value, type(fallback)):
                raise ValueError('登记格式不完整')
        except (ValueError, UnicodeError):
            backup = target / 'os/state/install-recovery' / (path.name + '.' + _dt.datetime.now().strftime('%Y%m%dT%H%M%S%f') + '.broken')
            if any(part.is_symlink() for part in (backup, *backup.parents) if part == target or target in part.parents):
                raise ValueError('恢复备份路径不能是符号链接')
            _atomic_bytes(backup, path.read_bytes())
            if relative == 'os/state/skills-manifest.json':
                copied = any((target / rel).is_dir() and not (target / rel).is_symlink()
                             for rel in ('.claude/skills', '.agents/skills', '.gemini/skills'))
                fallback = {'mode': 'copy' if copied else 'symlink', 'files': {}}
            _atomic_text(path, json.dumps(fallback, ensure_ascii=False) + '\n')
            print('已保全中断留下的登记并重新建立：' + relative + '；主人文件保持原样。')


def _preserve_new(path: Path, data: bytes):
    """待合并稿已有不同内容时加时间戳，任何留存稿都不覆盖。"""
    if path.exists():
        if path.read_bytes() == data:
            return path
        stamp = _dt.datetime.now().strftime("%Y%m%dT%H%M%S%f")
        path = path.with_name(path.stem + "." + stamp + path.suffix)
        while path.exists():
            path = path.with_name(path.stem + "-1" + path.suffix)
    path.parent.mkdir(parents=True, exist_ok=True)
    _atomic_bytes(path, data)
    return path


def _seed_refresh(target: Path):
    """只更新有账本且未修改的种子；用户正文保留，官方新版另存待合并。"""
    sroot = TEMPLATE_ROOT / "install" / "seeds"
    manifest = json.loads((sroot / "manifest.json").read_text(encoding="utf-8"))
    state_f = target / "os" / ".seeds-installed.json"
    try:
        state = json.loads(state_f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    new_state, seen = {}, set()
    for entry in manifest.get("cards", []):
        sid = entry["id"]
        seen.add(sid)
        data_b = (sroot / entry["file"]).read_bytes()
        h = _sha(data_b)
        if entry.get("sha256") and entry["sha256"] != h:
            raise SystemExit(f"种子卡 {sid} 的哈希与清单不一致，请核对后再装。")
        dst = target / entry["target"]
        prev = state.get(sid, {})
        if dst.exists() and _sha(dst.read_bytes()) != h and _sha(dst.read_bytes()) != prev.get("sha256"):
            side = _preserve_new(dst.with_name(dst.name + ".new"), data_b)
            print(f"  保留用户改稿 {sid}；官方新版待合并：{side.relative_to(target)}")
            # 保留上次官方基线；无账本不能把用户稿认领成官方版本。
            new_state[sid] = {"sha256": prev.get("sha256"), "target": entry["target"]}
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists() or dst.read_bytes() != data_b:
                _atomic_bytes(dst, data_b)
            new_state[sid] = {"sha256": h, "target": entry["target"]}
    for sid, prev in state.items():
        if sid in seen:
            continue
        dst = target / prev.get("target", "")
        if dst.is_file():
            if prev.get("sha256") and _sha(dst.read_bytes()) == prev["sha256"]:
                dst.unlink()
            else:
                print(f"  已停止维护种子 {sid}：保留用户正文 {prev['target']}")
                new_state[sid] = prev
    state_f.parent.mkdir(parents=True, exist_ok=True)
    _atomic_text(state_f, json.dumps(new_state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


CONTENT_OPS_POINTER = """### 可选外贸内容工作区
社媒获客走 `ft-social-acquisition`，独立站走 `ft-website-growth`，产品图走 `visual-production`。
AI 起草、本人发布；外发权限见 `os/kernel/send-gate.md`，渠道合规见 `os/kernel/compliance.md`。"""

def _skill_frontmatter(skill_dir: Path):
    """读一个技能 SKILL.md 的文件头：返回 (description, 一级标题)。读不到返回 ('', '')。"""
    f = skill_dir / "SKILL.md"
    if not f.exists():
        return "", ""
    text = f.read_text(encoding="utf-8")
    desc = ""
    if text.startswith("---"):
        head = text.split("---", 2)[1] if text.count("---") >= 2 else ""
        for line in head.splitlines():
            if line.startswith("description:"):
                v = line.split(":", 1)[1].strip()
                if v.startswith('"'):
                    try:
                        v = json.loads(v)
                    except ValueError:
                        v = v.strip('"')
                desc = v
                break
    h1 = ""
    for line in text.splitlines():
        if line.startswith("# "):
            h1 = line[2:].strip()
            break
    return desc, h1


def _skill_gloss(desc: str, h1: str) -> str:
    """一句话短名：取 description 开头到第一个句读为止；太长或取不到时用一级标题的题名部分。"""
    s = (desc or "").strip()
    cut = len(s)
    for sep in ("：", "——", "。", "（", "(", "；", ";"):
        i = s.find(sep)
        if 0 <= i < cut:
            cut = i
    g = s[:cut].strip()
    if not g or len(g) > 26:
        g = re.split(r"[（(·]", h1 or "")[0].strip() or g[:26]
    return g


def _content_group(name: str, h1: str):
    """内容运营部岗位技能的归类——只认技能自己的命名与标题约定，不在这里另抄一份名单：
    带货＝commerce-*；生产管线＝标题以「内容运营」开头；改写＝标题含「多平台改写」；平台运营＝标题含「运营」。
    新技能按约定命名、起标题，就自动进注记；packs.json 里没登记的（本版不装的）不进。"""
    if name.startswith("commerce-"):
        return "commerce"
    if h1.startswith("内容运营"):
        return "pipeline"
    if "多平台改写" in h1:
        return "repurpose"
    if "运营" in h1:
        return "platform"
    return None


def content_skill_groups(edition: str) -> dict:
    """本版要装的内容运营岗位技能（按组生成）：{组名: [(技能名, 一句话短名), ...]}。
    数据只来自 engine/packs.json（装哪些）与各技能 SKILL.md（叫什么、干什么），无手写名单。"""
    allowed = _edition_skills(edition)
    groups = {"pipeline": [], "platform": [], "repurpose": [], "commerce": []}
    for d in sorted((ENGINE / "skills").iterdir()):
        if not d.is_dir() or d.name == "_skeleton":
            continue
        if allowed is not None and d.name not in allowed:
            continue
        desc, h1 = _skill_frontmatter(d)
        g = _content_group(d.name, h1)
        if g:
            groups[g].append((d.name, _skill_gloss(desc, h1)))
    return groups


def content_skills_note(data: dict) -> str:
    """可选外贸内容工作区只索引实际在包内的技能。"""
    return ("\n外贸内容工作区：社媒获客用 `ft-social-acquisition`，独立站用 `ft-website-growth`，"
            "产品视觉用 `visual-production`；素材与记录在 `trade/campaigns/内容运营/`。\n")


# 前门岗位技能索引的「活」分组：成员模拟复现发现前门技能
# 清单只有 task 草稿与四个系统件、没有任何销售技能，新会话第一眼找不到岗位技能。
# 归类只认各技能 SKILL.md 的 description 关键词（下面是「成员说法 → 关键词」对照，
# 不是技能名单）：新技能说明里写清干什么活就自动进组；哪组都不沾的进「其他岗位
# 技能」兜底，一个不漏。前门模板里已单列使用说明的 onboarding／shang-zhuanjia／
# self-maintenance／_skeleton 不在此重复列（它们在前门紧随其后单列）。
JOB_GROUPS = [
    # 顺序即优先级：技能说明常带分界句互提别的技能（如认证技能写「报价/PI 归报价技能」），
    # 先认的组先落位；判断/改写/呈现类在前、生产类在后，避免被分界句串走。
    ("把一份材料改成多个平台版本", ("一稿多用", "多平台改写", "改写")),
    ("学课程、把资料沉淀成能反复用的知识", ("蒸馏",)),
    ("在聊天里出汇报卡、结论卡", ("呈现",)),
    ("整理旧资料、盘点归位", ("资料融入", "盘点", "归位")),
    ("查认证、证书对不对得上", ("认证", "证书")),
    ("做图、出图、产品视觉", ("视觉", "出图", "A+ 图")),
    ("改文件：说明书、目录册、表格", ("文档处理", "说明书删改", "说明书", "目录册")),
    ("查公司、摸客户底细（背调）", ("背调", "拓客")),
    ("看竞品在干什么", ("竞品",)),
    ("定客户打法、值不值得跟", ("策略",)),
    ("答产品技术问题、选型", ("技术售前", "选型", "规格答疑")),
    ("做报价、开 PI、改报价表", ("报价表与 PI", "报价表", "PI/CI/PL")),
    ("回询盘、回客户邮件、写开发信", ("询盘", "邮件", "开发信", "落笔")),
    ("找新客户、批量开发", ("获客", "找新客户", "批量找", "开发")),
    ("跟订单、盯生产出货", ("订单执行", "订单跟进", "跟单")),
    ("管客户状态、谁跟进到哪一步", ("客户状态", "球权", "CRM")),
    ("做产品视频：写脚本、剪辑", ("视频",)),
    ("发海外社媒、运营店铺内容", ("社媒", "LinkedIn", "店铺内容")),
    ("电话、见面、展会怎么谈", ("话术", "沟通与")),
    ("管手头这摊事的日常处理（聊天回复等）", ("即时聊天", "回复草稿")),
    ("把谈话里定的事记下来", ("信号捕捉", "捕捉")),
    ("攒案例、查以前的判断", ("案例库", "案例")),
    ("定提醒、定时任务这类平台设置", ("平台落地", "提醒")),
]
JOB_FRONTDOOR_DEDICATED = {"onboarding", "shang-zhuanjia", "self-maintenance", "_skeleton"}


def job_skills_note(data: dict) -> str:
    """前门「岗位技能（按活找）」索引：按本版技能集当场生成（数据只来自
    engine/packs.json 与各技能 SKILL.md，与内容运营注记同一纪律，不手写名单）。"""
    allowed = _edition_skills(data.get("edition", "trade"))
    items = []
    for d in sorted((ENGINE / "skills").iterdir()):
        if not d.is_dir() or d.name in JOB_FRONTDOOR_DEDICATED:
            continue
        if allowed is not None and d.name not in allowed:
            continue
        desc, h1 = _skill_frontmatter(d)
        items.append((d.name, _skill_gloss(desc, h1), desc))
    if not items:
        return ""
    grouped = {g: [] for g, _ in JOB_GROUPS}
    rest = []
    for name, gloss, desc in items:
        # 只认技能名＋标题＋描述首段（身份句）：描述后半的分界句会互提别的技能名
        # （如「报价/PI 归报价技能」），整段匹配必串组。
        head = desc
        for sep in ("：", "。", "；"):
            if sep in head:
                head = head.split(sep)[0]
        hay = f"{name} {gloss} {head}"
        for g, keys in JOB_GROUPS:
            if any(k in hay for k in keys):
                grouped[g].append((name, gloss))
                break
        else:
            rest.append((name, gloss))
    lines = ["",
             f"岗位技能（按活找，共 {len(items)} 个；名单由安装器按本版技能集当场生成，以 `engine/packs.json` 为准；上手、上专家、日常维护与骨架在下面单列）："]
    for g, _ in JOB_GROUPS:
        if grouped[g]:
            lines.append(f"- {g}：" + "、".join(f"`{n}`（{gl}）" for n, gl in grouped[g]) + "。")
    if rest:
        lines.append("- 其他岗位技能：" + "、".join(f"`{n}`（{gl}）" for n, gl in rest) + "。")
    lines.append("按活找不到时，直接跟 AI 说要干什么事，它按 `os/kernel/routing.md` 对位；上面没有的活，先说明能力缺口并与主人确认，不许拿近似技能硬顶。")
    return "\n".join(lines) + "\n"

SAFE_TOKEN = re.compile(r"\{\{[A-Z_]+\}\}")


NO_WORDS = {"否", "不", "不要", "不用", "n", "no", "false", "0", "non", "nein", "いいえ", "아니요", "não", "nao"}
CONTENT_LIKE = ("内容", "自媒体", "社媒", "新媒体", "social", "redes", "content", "contenido", "conteúdo", "sns", "コンテンツ", "メディア")


def _timezone(name):
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, KeyError):
        if name == "Asia/Shanghai":
            return _dt.timezone(_dt.timedelta(hours=8), name="UTC+08:00")
        raise


def _check(key: str, val: str, data: dict):
    """返回 (规范化后的值, 错误说明或 None)。空值一律先套默认值（交互和回答文件同一套规则）。"""
    default = next(d for k, _, d, _ in QUESTIONS if k == key)
    required = next(r for k, _, _, r in QUESTIONS if k == key)
    val = SAFE_TOKEN.sub("", (val or "")).strip()  # 防止回答里混入模板占位符被二次展开
    if not val:
        val = default
    if required and not val:
        return val, "这一项必填"
    if key == "owner":
        # 称呼要写进画像文件头部的 YAML 双引号字段：带引号/反斜杠/换行会把种子文件出生写坏，当场拦（红队 P3-3）
        if any(c in val for c in ('"', "\\", "\n")) or val != val.strip():
            return val, "称呼里不能带引号、反斜杠或换行（会把画像文件写坏），请换个写法"
    if key == "automation_level" and val not in ("L0+L2", "L0+L1+L2", "L2-only"):
        return val, "只可填 L0+L2、L0+L1+L2 或 L2-only"
    if key == "muse_channel" and val not in ("github", "folder", "device", "none"):
        return val, "只可填 github/folder/device/none"
    if key == "muse_role":
        if val not in ("auto", "local", "cloud-copy", "cloud-only"):
            return val, "只可填 auto/local/cloud-copy/cloud-only"
        if val == "cloud-copy" and data.get("muse_channel") == "none":
            return val, "muse_role=cloud-copy（电脑为正本）时 muse_channel 不能为 none，请选 github 或 folder（只有 cloud-only 可为 none）"
    if key == 'crm_target' and val not in ('excel','csv','feishu','gsheets','own_crm'):
        return val, '只可填 excel/csv/feishu/gsheets/own_crm'
    if key == "muse_can_read_prices":
        if val.lower() not in ("是", "否", "yes", "no", "true", "false"):
            return val, "只可填是或否"
        val = "是" if val.lower() in ("是", "yes", "true") else "否"
    if key == "timezone":
        tz_alias = {"中国": "Asia/Shanghai", "中国时间": "Asia/Shanghai", "北京时间": "Asia/Shanghai",
                    "北京": "Asia/Shanghai", "上海": "Asia/Shanghai", "成都": "Asia/Shanghai",
                    "深圳": "Asia/Shanghai", "广州": "Asia/Shanghai", "重庆": "Asia/Shanghai",
                    "西安": "Asia/Shanghai", "武汉": "Asia/Shanghai", "杭州": "Asia/Shanghai",
                    "南京": "Asia/Shanghai", "我在成都": "Asia/Shanghai", "成都时间": "Asia/Shanghai",
                    "上海时间": "Asia/Shanghai", "北京的时间": "Asia/Shanghai"}
        if val in tz_alias:
            val = tz_alias[val]
        try:
            _timezone(val)
        except Exception:
            return val, f"系统缺少这个时区的数据或名称无效；中国时区可填 Asia/Shanghai（固定 +08:00）。其他时区请安装 tzdata 后重试。时区没认出来：{val!r}。在中国大陆直接填 Asia/Shanghai 就行（全国一个时区，成都、上海、北京都填这个）；不在中国，写成 Asia/Shanghai、Europe/Lisbon 这样的格式"
    if key == "engines":
        aliases = {"克劳德": "claude", "缪斯": "muse"}
        names = [aliases.get(e.strip().lower(), e.strip().lower()) for e in re.split(r"[,，、\s]+", val) if e.strip()]
        bad = [e for e in names if e not in SUPPORTED_ENGINES]
        if bad:
            if len(names) > 2:
                return val, ("这题只填 App 名字就行，不用写一句话。你在哪个 App 里跟 AI 说话，就填哪个："
                             + "、".join(ENGINE_BY_ID) + "（可多选，用逗号隔开）；只用 Muse 的，填 muse；"
                             "微信是聊天软件、不是 AI 本身，不能填微信")
            _ns = "ChatGPT 接入请走 chatgpt-bridge 技能，需实测能力，不作为本地安装引擎"
            return val, f"暂不支持：{'、'.join(bad)}。这题问的是你在哪个 App 里用 AI（不是微信）。目前支持 {'、'.join(ENGINE_BY_ID)}（可多选，用逗号隔开）；只用 Muse 就填 muse；{_ns}"
        val = ", ".join(names)
        if not names:
            return val, "至少选一个（填 App 名，如 muse、codex）"
    if key == "tasks":
        items = _split(val)
        long = [x for x in items if len(x) > 40]
        if long:
            return val, "每件工作请控制在 40 个字以内，多件之间用逗号隔开"
    if key == "commerce":
        if any(w in val for w in ("帮别人", "给别人卖", "替别人卖", "接商单")):
            val = "达人"
        elif any(w in val for w in ("自己的店", "自己卖", "卖自己的", "有店", "我卖货", "卖货")):
            val = "商家"
        elif any(w in val for w in ("不卖货", "不卖东西", "只发内容")):
            val = "只做内容"
        if val not in ("商家", "达人", "只做内容"):
            return val, f"没认出来，收到的是：{val!r}。卖自己店里/自己货的填「商家」，帮别人卖货或接商单的填「达人」，不卖货只发内容的填「只做内容」"
    if key == "team_size" and (not val.isdigit() or int(val) < 1):
        return val, "团队人数必须为正整数"
    if key == "deal_stages":
        stages = [x.strip() for x in re.split(r"→|->|[,，]", val) if x.strip()]
        if not stages or any(any(c in x for c in "\n\r|/") for x in stages):
            return val, "成交阶段须为一行阶段名称，以箭头或逗号分隔"
    if key == "schedules" and val.lower() not in YES_WORDS | NO_WORDS:
        return val, "定时任务只可填写是或否"
    if key == "content_ops":
        low = val.lower()
        if low not in YES_WORDS and low not in NO_WORDS:
            return val, f"请明确填「是」或「否」（yes / no），收到的是：{val!r}"
        if low in YES_WORDS:
            dup = [d for d in _split(data.get("departments", "")) if any(w in d.lower() for w in CONTENT_LIKE)]
            if dup:
                return val, (f"你填的部门「{'、'.join(dup)}」看起来就是做内容的，和内容运营部重复。"
                             "二选一：把它从部门里去掉，或这里填「否」")
    return val, None


def _input(prompt: str) -> str:
    """问答输入：输入流中断（EOF／Ctrl-D／管道喂完）时给一句人话退出，不抛英文堆栈。
    问答阶段安装还没开始，退出不会留下半装状态。"""
    try:
        return input(prompt)
    except EOFError:
        sys.exit("输入中断了——安装还没开始，不会装一半。准备好后重新运行安装就行。")


def _packs():
    """外贸版技能包清单（engine/packs.json，单一数据源）；文件不存在返回 None（旧包兼容＝全装）。"""
    p = ENGINE / "packs.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def _edition_skills(edition: str):
    """返回所选版本的技能并集，并应用排除与合并配置。版本名无效则报错。"""
    pk = _packs()
    if pk is None:
        return None
    editions = pk.get("editions", {})
    if edition not in editions:
        sys.exit(f"版本名不对：{edition!r}。packs.json 里只有：{'、'.join(editions)}。改回答文件的 edition 再装。")
    out = set()
    for pack in editions[edition]:
        out.update(pk.get("packs", {}).get(pack, []))
    ov = pk.get("edition_overrides", {}).get(edition, {})
    out.difference_update(ov.get("excludes", []))
    for merge in ov.get("merges", []):
        out.difference_update(merge.get("absorbed", []))
    return out


def ask_simple():
    """只问四件事；旧回答文件仍由原问答验证器处理。"""
    raw = {key: default for key, _, default, _ in QUESTIONS}
    raw.update(role='外贸业务', muse_role='local', schedules='否',
               muse_can_read_prices='否', automation_level='L0+L2')
    print('请在你自己的电脑上安装。只问四件事，其余以后再补。')
    for key in ('owner', 'main_products', 'target_markets', 'engines'):
        _, question, default, _ = next(row for row in QUESTIONS if row[0] == key)
        while True:
            value, error = _check(key, _input(question + (f' [{default}]' if default else '') + '：'), raw)
            if not error and str(value).strip():
                raw[key] = value
                break
            print(error or '这项请先填写。')
    raw.update(industry=raw['main_products'], market=raw['target_markets'])
    return ask(raw_answers=raw)


def ask(answers_file=None, raw_answers=None):
    data, errors = {}, []
    if answers_file or raw_answers is not None:
        raw = raw_answers if raw_answers is not None else json.loads(Path(answers_file).read_text(encoding="utf-8"))
        for key, q, _, _ in QUESTIONS:
            v = raw.get(key, next(q[2] for q in QUESTIONS if q[0] == key))
            data[key], err = _check(key, v if isinstance(v, str) else str(v), data)
            if err:
                errors.append(f"- {q}：{err}")
        # 版本（edition）不在问答题里：回答文件可写、默认 trade；写错当场拦（与上面的问题合并一次报完）
        ed = str(raw.get("edition", "trade")).strip().lower() or "trade"
        pk = _packs()
        if pk is not None and ed not in pk.get("editions", {}):
            errors.append(f"- 版本（edition）：只认 {'、'.join(pk.get('editions', {}))}，收到的是 {ed!r}")
        data["edition"] = ed
        price_file = raw.get("price_file", "trade/company-profile/price-tiers.md")
        if not isinstance(price_file, str) or not price_file.strip() or any(c in price_file for c in ('\n', '\r', '\0')):
            errors.append("- price_file：须为非空单行文件路径")
        else:
            data["price_file"] = price_file.strip()
        unit_prices = raw.get("unit_price_files", {"trade": data.get("price_file", "trade/company-profile/price-tiers.md")})
        if not isinstance(unit_prices, dict) or any(
                not isinstance(uid, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", uid)
                or not isinstance(path, str) or not path.strip()
                or any(c in path for c in ('\n', '\r', '\0'))
                for uid, path in unit_prices.items()):
            errors.append("- unit_price_files：须为业务部代号到非空单行价目路径的映射，不填价格数字")
        else:
            data["unit_price_files"] = dict(unit_prices)
            data["unit_price_files"].setdefault("trade", data.get("price_file", "trade/company-profile/price-tiers.md"))
        if "default_unit_name" in raw:
            unit_name = raw["default_unit_name"]
            if not isinstance(unit_name, str) or not unit_name.strip() or any(c in unit_name for c in ('\n', '\r', '\0')):
                errors.append("- default_unit_name：须为非空单行业务部名称")
            else:
                data["default_unit_name"] = unit_name
        if errors:
            sys.exit("回答文件有以下问题，请一次改完再装：\n" + "\n".join(errors))
    else:
        data["edition"] = "trade"  # 交互安装默认外贸版
        print("== 安装问答（回车用默认值；答得不对会当场请你重答）==")
        for key, q, default, _ in QUESTIONS:
            if key == "commerce" and not _yes(data.get("content_ops")):
                data[key] = default  # 没要内容运营部就不问卖不卖货，免得用户对着一道用不上的题犯糊涂
                continue
            if key == "engines":
                # 引擎题必须真问（红队 P1-1）：陪装清单允许朋友只有 Claude Code 一台，
                # 定死不问会给他装出 muse+codex 组合、没有 CLAUDE.md 与 .claude 软链，入口根本不存在。
                # 就问这一句、给默认，直接回车＝默认组合；答错当场重答（走下面通用循环）。
                print(f"  （这题问你实际在哪个 App 里跟 AI 说话，装错了那个 App 就读不到这套系统；直接回车＝默认组合 {DEFAULT_ENGINES_STR}。）")
            if key in ("red_lines", "departments", "tasks"):
                # 分隔符题改一题一空（O7）：一条一条问，不让小白对着「用分号隔开」自己拼字符串。
                # 一条不合法时整题重问（已答的请再说一遍），不许悄悄用默认盖掉主人已答的内容。
                sep_tip = "" if key == "red_lines" else "；一条里别带顿号、分号，会被当成两条"
                for _attempt in range(2):
                    items, n = [], 0
                    while True:
                        n += 1
                        tip = "直接回车＝用默认这一组" if n == 1 and default else "直接回车＝结束"
                        raw = _input(f"{q}——一条一条来，第 {n} 条（{tip}{sep_tip if n == 1 else ''}）：").strip()
                        if not raw:
                            break
                        items.append(raw)
                    joined = ("；" if key == "red_lines" else "，").join(items)
                    v, err = _check(key, joined, data)
                    if not err:
                        break
                    print(f"  {err}")
                    if _attempt == 0:
                        print("  这题重新来一遍，刚才答的请再说一次。")
                else:
                    print("  这题先按默认装，之后跟 AI 说一句就能改。")
                    v, _ = _check(key, "", data)
                data[key] = v
                continue
            hint = f" [{default}]" if default else ""
            while True:
                raw = _input(f"{q}{hint}: ")
                v, err = _check(key, raw, data)
                if not err:
                    data[key] = v
                    break
                print(f"  {err}")
                if key == "content_ops" and any(w in raw for w in ("吗", "啥", "什么", "算不算")) and not _yes(raw):
                    print("  说明：发朋友圈、发短视频、发小红书这类都算内容运营，要它帮你写文案出图就填「是」；只让它回消息、算账，不发这些，就填「否」。")
                if key == "content_ops" and _yes(raw):
                    # 部门与内容运营部重名的死胡同：前面答过的部门在这一题里改不了，
                    # 就地给一条能走通的路，而不是让用户只能放弃内容运营部。
                    dup = [d for d in _split(data.get("departments", "")) if any(w in d.lower() for w in CONTENT_LIKE)]
                    if dup:
                        ans = _input(f"  就地处理：填「去」= 去掉部门「{'、'.join(dup)}」并继续开内容运营部；填「否」= 不开内容运营部；直接回车 = 重答这一题：").strip()
                        if ans == "去":
                            data["departments"] = "，".join(d for d in _split(data.get("departments", "")) if d not in dup)
                            v, err = _check(key, raw, data)
                            if not err:
                                data[key] = v
                                break
                            print(f"  {err}")
                        elif ans.lower() in NO_WORDS:
                            data[key] = "否"
                            break
    data.setdefault("price_file", "trade/company-profile/price-tiers.md")
    data.setdefault("unit_price_files", {"trade": data["price_file"]})
    data["engines_list"] = [e.strip().lower() for e in re.split(r"[,，、\s]+", data["engines"]) if e.strip()]
    tasks = []
    for x in _split(data.get("tasks", "")):
        if x not in tasks:
            tasks.append(x)
    if len(tasks) > 5:
        print(f"提示：常做的工作只取前 5 件（你填了 {len(tasks)} 件）")
    data["tasks"] = "，".join(tasks[:5])
    return data


def _system_map(data: dict, target: Path = None) -> str:
    units = [{"id": "trade", "name": data.get("default_unit_name", "主业务部"), "dir": "trade", "status": "active"}]
    registry = target / "os/config/units.json" if target is not None else None
    if registry is not None and registry.exists():
        units = json.loads(registry.read_text(encoding="utf-8"))["units"]
    unit_rows = "\n".join("| `{}` | {} | `{}` | {} |".format(
        unit["id"], str(unit["name"]).replace("|", "／").replace("\n", " "), unit["dir"], unit.get("status", "active"))
        for unit in units)
    return """# 系统地图（读者：两者）

```mermaid
flowchart TD
  E[引擎：Claude / Codex / 可选 Gemini] --> F[AGENTS.md · CLAUDE.md · GEMINI.md]
  F --> O[总经办 os/]
  O --> T[主业务部 trade/]
  O --> U[可选业务部 units/代号/]
  T --> K2[公司知识库 trade/knowledge/]
  U --> K2
  K[os/kernel/frontdoor.md 单一正本] --> F
```

| 位置 | 用途 |
|---|---|
| `os/kernel/` | 单一前门正本与规则 |
| `os/skills/` | 技能正本，三引擎共用 |
| `os/bin/`、`os/tests/` | 工具与自检 |
| `os/memory/` | 主人画像、纠正卡、承诺与考试记录 |
| `os/state/主表.md` | 主线、待办、决定唯一主表 |
| `os/state/` | 迁移、指纹、定时日志 |
| `os/inbox/` | 待处理与收编回执；投递不等于入库 |
| `os/local/` | 私密设置与覆盖 |
| `trade/company-profile/` | 主人确认的公司、产品、价目与认证事实 |
| `trade/clients/` | 客户卡与往来记录 |
| `trade/campaigns/` | 开发项目，模板 `_template/` |
| `trade/knowledge/` | 通用方法与确认后的沉淀 |
| `trade/outputs/` | 报价、PI、合同草稿及看板 |
| `trade/原始资料/` | 原件、归位建议和操作日志 |
| `trade/流程卡.md` | 产品、市场、渠道、付款、样品、团队与阶段 |
| `trade/我的系统配置.md` | 你的五段对应、停用技能、叫法与确认来源；升级不碰 |

全部业务部资料、状态和本地设置做私密备份。模板 engine/ 只在安装包；总经办 os/ 共用，主业务部 trade/，可选新业务部 units/<代号>/。公司知识库 trade/knowledge/ 固定共享；新部 knowledge/ 只放本部专属卡。各部分类不是团队权限隔离；公司汇总看板、早报、周报下一版。

<!-- UNIT-MAP:BEGIN -->
## 业务部清单

| 代号 | 名称 | 目录 | 状态 |
|---|---|---|---|
""" + unit_rows + "\n<!-- UNIT-MAP:END -->\n\n新增业务部使用本地正本；单部不生成 os/config/units.json。开工先定部，工具显式 --unit。\n"


def red_lines_md(text: str) -> str:
    items = [x.strip() for x in re.split(r"[;；\n]+", text) if x.strip()]
    return "\n".join(f"- {x}" for x in items) or "- （未填写）"


def render(tmpl: str, ctx: dict) -> str:
    out = tmpl
    for k, v in ctx.items():
        out = out.replace("{{" + k + "}}", v)
    left = SAFE_TOKEN.findall(out)
    if left:
        raise SystemExit(f"模板占位符未替换：{sorted(set(left))}")
    return out


def build_ctx(data: dict, engine_block: str) -> dict:
    if len(data["engines_list"]) >= 2:
        review = "前门 AGENTS.md「引擎差异」一节"
    else:
        review = "前门 AGENTS.md「引擎差异」一节；你只用一家 AI，档 2 按本文件第二节末尾的单引擎做法执行"
    return {
        "OWNER": data["owner"],
        "ROLE": data["role"],
        "INDUSTRY": data["industry"],
        "COMPANY": data["company"] or "（未填写）",
        "MARKET": data.get("target_markets") or data.get("market") or "（未填写，装后用人话跟 AI 说就能补）",
        "TARGET_MARKETS": data.get("target_markets") or data.get("market") or "（未填写）",
        "CHANNELS": data.get("channels") or "（未填写）",
        "AUTOMATION_LEVEL": data.get("automation_level", "L0+L2"),
        "MAIN_PRODUCTS": data.get("main_products") or "（未填写，装后用人话跟 AI 说就能补）",
        "SIGNATURE": _one_line(data.get("signature")) or "（未填写，装后用人话跟 AI 说就能补）",
        "PERSONAL_NOTES": _personal_notes(data.get("personal_habits")),
        "PERSONA_SUMMARY": PERSONA_SUMMARY,
        "PRIMARY_LANGUAGE": data["primary_language"],
        "TIMEZONE": data["timezone"],
        "STYLE": data["style"],
        "ENGINES": ", ".join(data["engines_list"]),
        "RED_LINES": red_lines_md(data["red_lines"]),
        "REVIEW_COMMANDS": review,
        "DATE": _dt.date.today().isoformat(),
        "VERSION": VERSION,
        "ENGINE_BLOCK": engine_block,
        "READ_HOW": read_how(data["engines_list"]),
        "SKILL_LINKS": ("、".join(x for e, x in (("claude", "`.claude/skills`"), ("codex", "`.agents/skills`")) if e in data["engines_list"]) + " 是指向它的软链") if any(e in data["engines_list"] for e in ("claude", "codex")) else "直接读这里",
        "ONBOARDING_HINT": "；Claude Code 里也可输入 /onboarding" if "claude" in data["engines_list"] else "",
        "LANG_NOTE": ("" if data["primary_language"].strip().lower() in ("中文", "chinese", "简体中文", "zh", "zh-cn")
                      else f"注意：本系统的规则文件原文是中文（翻译版待出）；你读得懂，回复主人时一律用 {data['primary_language']}。"),
        "DEPARTMENTS": "\n".join(f"- {d}（`trade/campaigns/{_slug(d)}/`）" for d in _depts(data)) or "- （未填写）",
        "SKILLS": ("\n".join(f"- `task-{i}`：{x}（草稿，第一次真做时补全）" for i, x in enumerate(_tasks(data), 1))
                   or "- （安装时没填常做的工作；第一次真做某件事后，复制 `_skeleton` 新建）")
                  + job_skills_note(data),
        "CONTENT_OPS": (CONTENT_OPS_POINTER + content_skills_note(data)) if _content_ops_on(data) else "",
    }


HASHES = "os/.installed-hashes.json"


def instance_paths(text):
    """Deploy legacy knowledge references into the new layout without editing source knowledge."""
    text = re.sub(r'(?<![\w/-])company-profile/', 'trade/company-profile/', text)
    text = text.replace('os/clients/', 'trade/clients/').replace('os/knowledge/', 'trade/knowledge/')
    text = re.sub(r'(?<![\w/-])outputs/', 'trade/outputs/', text)
    text = re.sub(r'(?<![\w/-])原始资料/', 'trade/原始资料/', text)
    text = re.sub(r'python3 os/bin/correction.py search ("[^"\n]+")', r'python3 os/bin/kb_lookup.py \1 --layer feedback --evidence -n 3', text)
    return text


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def flow_text(data):
    values = [("主营产品", data.get("main_products") or "待补"),
              ("目标市场", data.get("target_markets") or data.get("market") or "待补"),
              ("询盘渠道", data.get("channels") or "邮箱（默认，待补）"),
              ("常用贸易术语", data["trade_terms"]), ("付款方式", data["payment_terms"]),
              ("样品政策", data["sample_policy"]), ("团队人数", data["team_size"]),
              ("成交阶段", data["deal_stages"])]
    template = (ENGINE / 'templates/trade-flow.md.tmpl').read_text(encoding='utf-8')
    return template.replace('{{FIELDS}}', '\n'.join(f'- {k}：{v}' for k, v in values))


class Writer:
    """受管文件写入器：只覆盖「自上次安装后没被改过」的文件；改过的写成 .new 并提示。"""

    def __init__(self, target: Path):
        self.target = target
        self.hpath = target / HASHES
        self.old = json.loads(self.hpath.read_text(encoding="utf-8")) if self.hpath.exists() else {}
        self.new = dict(self.old)
        self.kept = []

    def put(self, path: Path, data: bytes):
        rel = path.relative_to(self.target).as_posix()
        if rel in ('SOUL.md', '.gemini/settings.json') and (path.exists() or path.is_symlink() or any(parent.is_symlink() for parent in path.parents if parent != self.target and self.target in parent.parents)):
            self.new.pop(rel, None)
            candidate = self.target / 'os/local/settings-candidates' / rel
            if any(part.is_symlink() for part in (candidate, *candidate.parents)):
                raise ValueError('候选路径禁止符号链接')
            candidate.parent.mkdir(parents=True, exist_ok=True)
            _atomic_bytes(candidate, data)
            self.kept.append((rel, candidate.relative_to(self.target).as_posix()))
            print('保留主人现有设置，另存待采纳候选：' + rel)
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            cur = _sha(path.read_bytes())
            side = path.with_name(path.name + ".new")
            if cur == _sha(data):
                if side.exists() and side.read_bytes() == data:
                    side.unlink()  # 仅清理与正文完全重复的稿件，唯一内容继续留存。
                self.new[rel] = cur
                return
            if side.exists() and _sha(side.read_bytes()) == cur:
                # 主人已经把上一份 .new 逐字合进正文：合并动作被承认，账本推进到正文这一版，
                # 然后照常往下写新版——不再永远判「已改」、不再反复发废副本。
                self.old[rel] = cur
                side.unlink()
                print(f"  已确认你合并过上一份更新：{rel}（旧 .new 已清掉）")
            if self.old.get(rel) != cur:
                side = _preserve_new(side, data)
                self.kept.append((rel, side.relative_to(self.target).as_posix()))
                return
        _atomic_bytes(path, data)
        self.new[rel] = _sha(data)
        print(f"  写入 {rel}")

    def text(self, path: Path, s: str):
        self.put(path, s.encode("utf-8"))

    def tree(self, src: Path, dst: Path):
        for f in sorted(src.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                self.put(dst / f.relative_to(src), f.read_bytes())

    PENDING_JSON = "os/pending-merges.json"
    PENDING_MD = "os/pending-merges.md"

    def close(self):
        self.hpath.parent.mkdir(parents=True, exist_ok=True)
        _atomic_text(self.hpath, json.dumps(self.new, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        for rel, side in self.kept:
            print(f"  保留你的改动：{rel}（新版放在 {side}，自己对比后决定要不要合并）")
        self._write_pending_registry()

    def _write_pending_registry(self):
        """待合并清单：把全目录现存的 .new 登记成账本，别让它们躺在角落里无人知道。
        安全类＝os/kernel/ 下的规则文件：这类不合并，官方安全修复就永远不会生效。"""
        jpath = self.target / self.PENDING_JSON
        mpath = self.target / self.PENDING_MD
        previous_md = mpath.read_text(encoding='utf-8') if mpath.exists() else ''
        flow_conflict = getattr(self, 'flow_reconfigure_conflict', False) or '- [ ] 【重配核对】' in previous_md
        if flow_conflict:
            try:
                answers = json.loads((self.target / 'os/answers.json').read_text(encoding='utf-8'))
                current = (self.target / 'trade/流程卡.md').read_text(encoding='utf-8')
                # 只核对安装问答对应的行；主人另加的备注不构成配置分叉。
                def flow_fields(text):
                    fields = []
                    for line in text.splitlines():
                        match = re.match(r'^\s*-\s*([^:：]+?)\s*[:：]\s*(.*?)\s*$', line)
                        if match:
                            fields.append((match[1].strip(), match[2].strip()))
                    return fields
                expected_fields = flow_fields(flow_text(answers))
                current_fields = flow_fields(current)
                flow_conflict = any([v for k, v in current_fields if k == key] != [value]
                                    for key, value in expected_fields)
            except (OSError, ValueError, KeyError, TypeError):
                flow_conflict = True
        prev = {}
        previous_files = set()
        if jpath.exists():
            try:
                previous = json.loads(jpath.read_text(encoding="utf-8"))
                prev = {e["new_file"]: e.get("first_seen", "") for e in previous}
                for e in previous:
                    body, side = Path(e["file"]), Path(e["new_file"])
                    if (body.is_absolute() or side.is_absolute() or ".." in body.parts
                            or ".." in side.parts or body.parent != side.parent):
                        continue
                    # 旧版本曾把时间戳当正文；不继承这种错误映射。
                    if re.search(r"\.\d{8}T\d{12}(?:-1)*$", body.name):
                        continue
                    if re.fullmatch(re.escape(body.name) + r"(?:\.\d{8}T\d{12}(?:-1)*)?\.new", side.name):
                        previous_files.add(str(body))
            except (ValueError, KeyError, TypeError):
                prev = {}
        today = _dt.date.today().isoformat()
        # 先确定正文路径，再枚举它的每一份留存稿；不能把时间戳当正文文件名。
        managed = set(self.old) | set(self.new) | previous_files | {rel for rel, _ in self.kept}
        seeds_manifest = json.loads((TEMPLATE_ROOT / "install/seeds/manifest.json").read_text(encoding="utf-8"))
        for entry in seeds_manifest.get("cards", []):
            managed.add(entry["target"])
        mappings = {}
        for frel in sorted(managed):
            original = self.target / frel
            pattern = re.compile(re.escape(original.name) + r"(?:\.\d{8}T\d{12}(?:-1)*)?\.new$")
            if original.parent.is_dir():
                for side in original.parent.iterdir():
                    if side.is_file() and pattern.fullmatch(side.name):
                        mappings[side.relative_to(self.target).as_posix()] = frel
        mappings.update({side: rel for rel, side in self.kept})
        for rel in ('AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'MUSE.md', 'GROKBOT.md', 'SOUL.md', '.gemini/settings.json'):
            candidate = self.target / 'os/local/settings-candidates' / rel
            current = self.target / rel
            linked = any(p.is_symlink() for p in (current, *current.parents))
            if candidate.is_file() and (linked or not current.is_file() or current.read_bytes() != candidate.read_bytes()):
                mappings[candidate.relative_to(self.target).as_posix()] = rel
        entries = []
        for srel, frel in sorted(mappings.items()):
            side = self.target / srel
            if not side.is_file():
                continue
            current = self.target / frel
            if (srel.startswith('os/local/settings-candidates/')
                    and not any(p.is_symlink() for p in (current, *current.parents))
                    and current.is_file() and current.read_bytes() == side.read_bytes()):
                continue
            entries.append({
                "file": frel,
                "new_file": srel,
                "kind": "settings-candidate" if srel.startswith("os/local/settings-candidates/") else "file-merge",
                # 安全类＝规则文件与前门（前门里有主人红线节，红线更新不合并照样不生效）
                "security": frel.startswith("os/kernel/") or frel in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "MUSE.md", "GROKBOT.md", "SOUL.md", ".gemini/settings.json"),
                "first_seen": prev.get(srel) or today,
            })
        jpath.parent.mkdir(parents=True, exist_ok=True)
        _atomic_text(jpath, json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        nsec = sum(1 for e in entries if e["security"])
        lines = ["# 待合并更新清单（读者：两者）", "",
                 "升级时你改过的文件不会被覆盖，新版放在同名 `.new` 文件里，都登记在这张清单上。", ""]
        if entries:
            lines.append(f"现在共有 {len(entries)} 份待合并，其中安全类 {nsec} 份。安全类是规则文件（os/kernel/）与各引擎入口设置：不合并，官方的安全修复就不会生效。")
            lines.append("另一个一劳永逸的办法：把你的改法搬进覆盖层 `os/local/overrides/`（让 AI 用「合并更新」技能的搬移选项，或跑 setup.py --to-overlay <路径>），正本恢复官方版，以后这份不再产生待合并文件。")
            lines.append("合并办法：跟 AI 说一句「合并更新」，它会逐份带你对比、你点头一份它合一份（技能 os/skills/merge-updates/）。")
            lines.append("")
            for e in entries:
                lines.append(f"- {'[ ] 【待采纳】' if e['kind'] == 'settings-candidate' else '【安全类】' if e['security'] else '【普通】'}{e['file']} → 新版在 {e['new_file']}（自 {e['first_seen']} 起待合并）")
        elif not flow_conflict:
            lines.append("现在没有待合并的更新，全部文件都是最新版。")
        if flow_conflict:
            lines.extend(['', '- [ ] 【重配核对】trade/流程卡.md 已保留；os/answers.json 已按本次回答更新，两者尚未核对一致。请主人确认后手工对齐，再重跑升级刷新清单；不生成个人文件 .new。'])
        _atomic_text(self.target / self.PENDING_MD, "\n".join(lines) + "\n", encoding="utf-8")
        if entries:
            print(f"  待合并更新 {len(entries)} 份（其中安全类 {nsec} 份），已登记在 {self.PENDING_MD}——安全类不合并，修复不会生效，请尽快说一句「合并更新」逐份处理。")


def _split(s) -> list:
    return [x.strip() for x in re.split(r"[,，、;；]+", s or "") if x.strip()]


YES_WORDS = {"是", "是的", "要", "要的", "好", "好的", "需要", "y", "yes", "true", "1",
             "sí", "si", "oui", "ja", "はい", "네"}  # 多语言的「是」


def _yes(s) -> bool:
    return (s or "").strip().lower() in YES_WORDS


def _content_ops_on(data: dict) -> bool:
    """内容运营部只认 content_ops 这一题的回答，不认部门名前缀（红队 P2-9）：
    某摊事哪怕名字叫「内容运营××」，主人答了「否」就不装内容运营的全套制度与章程。"""
    return _yes(data.get("content_ops"))


def _depts(data: dict) -> list:
    return []  # 兼容旧回答字段，业务统一归外贸舱。


def _tasks(data: dict) -> list:
    return _split(data.get("tasks"))[:5]


def _renamed_depts(data: dict) -> list:
    return [(d, _slug(d)) for d in _depts(data) if _slug(d) != d]


def _slug(name: str) -> str:
    s = re.sub(r"[\\/:*?\"<>|\s]+", "-", name.strip()).strip("-")
    return s or "部门"


def migrate_02(target, data):
    """0.1 -> 0.2：只复制；冲突另存；旧路径及其内容原样保留。"""
    mapping = {'company-profile': 'trade/company-profile', 'os/clients': 'trade/clients',
               'os/knowledge': 'trade/knowledge', 'outputs': 'trade/outputs',
               '原始资料': 'trade/原始资料', 'departments': 'trade/campaigns/旧部门',
               'inbox': 'os/inbox/legacy', 'meetings': 'trade/campaigns/例会', 'os/profile': 'os/memory/methods'}
    record = target / 'os/state/migration-0.2.md'
    if record.exists():
        # 已迁移后保留旧位置仅作备份，不再将旧数据复制成新的活跃副本。
        if data.get('price_file') == 'company-profile/price-tiers.md':
            data['price_file'] = 'trade/company-profile/price-tiers.md'
        return
    if not any((target / old).exists() for old in mapping): return
    entries = []
    for old, new in mapping.items():
        source = target / old
        if not source.is_dir(): continue
        for src in sorted(source.rglob('*')):
            if not src.is_file(): continue
            if src.is_symlink() or any(q.is_symlink() for q in src.parents if q != target):
                entries.append(f'- 跳过符号链接，原位置保留待核：`{src.relative_to(target)}`'); continue
            dst = target / new / src.relative_to(source)
            if any(q.is_symlink() for q in (dst, *dst.parents)):
                raise ValueError('迁移目标经过符号链接：' + str(dst))
            if dst.exists() and dst.read_bytes() != src.read_bytes():
                dst = _preserve_new(dst.with_name(dst.name + '.migration-0.1'), src.read_bytes())
            elif not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)
            if src.read_bytes() != dst.read_bytes(): raise ValueError('迁移复制校验失败')
            entries.append(f'- `{src.relative_to(target)}` → `{dst.relative_to(target)}`；SHA-256 `{_sha(dst.read_bytes())}`；旧位置保留')
    state = target / 'os/state'; state.mkdir(parents=True, exist_ok=True)
    main = state / '主表.md'
    fragments = []
    for old in ('os/现状.md', 'os/未完结账.md', 'os/待补清单.md'):
        src = target / old
        if src.is_file():
            fragments.append('\n## 迁入：' + old + '\n\n' + src.read_text(encoding='utf-8'))
            entries.append(f'- `{old}` → `os/state/主表.md`；旧位置保留，仅作历史备份')
    if fragments:
        with main.open('a', encoding='utf-8') as f:
            f.write('\n# 迁移主表（读者：两者）\n主线、待办与决定以后仅在本文件维护。\n' + '\n'.join(fragments))
    # 旧地图保全后由新版结构重生成；前门由 sync_engines 自行保全。
    oldmap = target / '系统地图.md'
    if oldmap.exists():
        shutil.copy2(oldmap, state / '系统地图-0.1.md')
        _atomic_text(oldmap, _system_map(data), encoding='utf-8')
        entries.append('- 旧系统地图保全到 `os/state/系统地图-0.1.md`')
    if data.get('price_file') == 'company-profile/price-tiers.md':
        data['price_file'] = 'trade/company-profile/price-tiers.md'
        entries.append('- 默认价目配置改为 `trade/company-profile/price-tiers.md`；外部自定义价目路径保留')
    _atomic_text(record, '# 0.2 迁移清单（读者：两者）\n\n旧位置全部保留，仅作历史备份。新工作在 os/ 控制塔与 trade/ 外贸舱进行；冲突文件未覆盖。\n\n' + '\n'.join(entries) + '\n', encoding='utf-8')
    print('已迁移旧目录（复制、不删除）：os/state/migration-0.2.md')


def _run_install_command(args, check=True):
    result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    if check:
        result.check_returncode()
    return result


def _file_snapshot(target):
    return {p.relative_to(target).as_posix(): _sha(p.read_bytes())
            for p in target.rglob("*") if p.is_file() and not p.is_symlink()
            and not any(q.is_symlink() for q in p.parents if q != target)
            and "__pycache__" not in p.parts and not p.name.startswith(".trade-os-write-")}


def _settings_export_unmodified(target, engine):
    folder = target / 'os' / engine / 'export'
    baseline_file = target / 'os/state/install-baseline.json'
    baseline = json.loads(baseline_file.read_text(encoding='utf-8')) if baseline_file.exists() else {}
    for path in folder.rglob('*') if folder.exists() else ():
        if path.is_file() and baseline.get(path.relative_to(target).as_posix()) != _sha(path.read_bytes()):
            print('保留已有设置稿：' + str(folder) + '；本次不重新生成，核对后可单独生成。')
            return False
    return True


def _simple_done(target, already=False, open_folder=True):
    print(("已经装好了。" if already else "装好了。") + "文件夹在：" + str(target))
    print("Muse 的东西放进：" + str(target / "Muse交件"))
    print("收件时双击里面的「" + ("收件.bat" if os.name == "nt" else "收件.command") + "」。")
    print("电脑上的 AI：打开这个文件夹，说「开始上手」。只有 Muse：把里面的 MUSE.md 发给它，再说「开始上手」。")
    print("本系统作者 Sharon，版权所有；仅限获得作者分享的本人自用，禁止转售、用于售卖课程或二次分发（详见 LICENSE）。")
    if open_folder and sys.stdin.isatty() and sys.stdout.isatty():
        try:
            if sys.platform == "darwin":
                subprocess.run(["open", str(target)], check=True, capture_output=True)
            elif os.name == "nt":
                os.startfile(str(target))
        except (OSError, subprocess.CalledProcessError):
            print("文件夹未能自动打开，请按上面的路径打开。")


def install(data: dict, target: Path, reconfigure=False, original=None):
    new_install = not target.exists()
    target.mkdir(parents=True, exist_ok=True)
    for base in (target / "os", target / "trade"):
        if base.is_symlink():
            raise ValueError("实例数据根不能是符号链接：" + str(base))
        for candidate in base.rglob("*") if base.exists() else ():
            if candidate.is_symlink() and candidate.relative_to(target).as_posix() != "os/skills/shared":
                raise ValueError("实例受管目录含符号链接，先核对后迁移：" + str(candidate))
    migrate_02(target, data)
    before = _file_snapshot(target)
    baseline_path = target / "os/state/install-baseline.json"
    baseline = json.loads(baseline_path.read_text(encoding="utf-8")) if baseline_path.exists() else {}
    w = Writer(target)
    # 异常中断保留标记；只有受管文件、账本与 pending-merges 均完成后解除。
    install_marker = target / "os/state/upgrade-in-progress.json"
    install_marker.parent.mkdir(parents=True, exist_ok=True)
    _atomic_text(install_marker, json.dumps({"version": VERSION, "started_at": _dt.datetime.now(_dt.timezone.utc).isoformat()}, ensure_ascii=False) + "\n", encoding="utf-8")
    try:
        if new_install:
            # 首次安装先留版本与账本，后续中断仍可识别并经显式 --upgrade 恢复。
            w.text(target / "VERSION", VERSION + "\n")
        _install(data, target, w, reconfigure, original)
    finally:
        # 即使中途出错，也记下已经写出的文件，之后加 --upgrade 重跑即可接着装
        w.close()
        # 仅记录本安装器新建的文件，或仍符合上次安装基线的文件；不认领主人改稿。
        after = _file_snapshot(target)
        for rel, digest in after.items():
            if rel not in before or (rel in baseline and before[rel] == baseline[rel]):
                baseline[rel] = digest
        baseline.pop("os/state/install-baseline.json", None)
        baseline.pop("os/state/install.log", None)
        _atomic_text(baseline_path, json.dumps(baseline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    install_marker.unlink()


def _install(data: dict, target: Path, w: "Writer", reconfigure=False, original=None):
    osdir = target / "os"
    ctx_base = build_ctx(data, "")

    # 1. 内核：替换占位符后写入（改过的不覆盖）；含子目录模块（如 design-system/，含其 VERSION 等非 .md 文件）
    for src in sorted((ENGINE / "kernel").rglob("*")):
        if src.is_dir():
            continue
        rel = src.relative_to(ENGINE / "kernel")
        if src.suffix == ".md":
            w.text(osdir / "kernel" / rel, render(src.read_text(encoding="utf-8"), ctx_base))
        else:
            w.put(osdir / "kernel" / rel, src.read_bytes())

    # 1b. 逐项降级卡进实例（红队 P1-2）：engine-adapter 让 AI 照 capability_probes 逐项探测/降级，
    # 但那份数据在模板包里、实例里没有这个文件——按 engines.json 当场生成 os/kernel/engine-probes.md，
    # AI 在实例里就读得到。内容只来自数据文件，安装器不另写一份散文。
    _probe_lines = ["# 引擎能力探测与降级卡（读者：AI）", "",
                    "> 由安装器按模板包 engines.json 的 capability_probes 生成进实例的一份；engine-adapter.md 第一节第 3 步说的逐项降级卡就是这一份。探测时照它逐项试，降级时照它逐项落。", ""]
    for _p in ENGINES_META.get("capability_probes", []):
        _dc = _p.get("degradation_card", {})
        _probe_lines += [f"## {_p.get('name', _p.get('id', ''))}", "",
                         f"- 怎么试：{_p.get('probe', '')}",
                         f"- 有这项能力时：{_dc.get('available', '')}",
                         f"- 没有时怎么办：{_dc.get('missing', '')}",
                         f"- 降级的代价：{_dc.get('cost', '')}", ""]
    _probe_lines += ['## 五家逐项实测', '| 引擎 | 需实测项目 |', '|---|---|']
    _probe_lines += ['| '+engine+' | '+', '.join(p['name'] for p in ENGINES_META['capability_probes'])+' |' for engine in ('claude','codex','gemini','muse','grok')]
    w.text(osdir / "kernel" / "engine-probes.md", "\n".join(_probe_lines))

    # 2. 工具与技能（只增不删；改过的不覆盖；你自建的技能不受影响）
    w.tree(ENGINE / "bin", osdir / "bin")
    w.tree(ENGINE / 'adapt', osdir / 'adapt')
    for src in (ENGINE/'grok').rglob('*.md'):
        w.text(osdir/'grok'/src.relative_to(ENGINE/'grok'),render(src.read_text(encoding="utf-8"),ctx_base))
    for src in sorted((ENGINE / "muse").rglob("*")):
        if not src.is_file() or "__pycache__" in src.parts or src.name == "boot-checklist.md":
            continue
        dst = osdir / "muse" / src.relative_to(ENGINE / "muse")
        if src.suffix == ".md": w.text(dst, render(src.read_text(encoding="utf-8"), ctx_base))
        else: w.put(dst, src.read_bytes())
    legacy_boot = osdir / "muse" / "boot-checklist.md"
    if legacy_boot.is_file() and not legacy_boot.is_symlink():
        legacy_boot.unlink()
        w.new.pop("os/muse/boot-checklist.md", None)
    w.tree(ENGINE / "config", osdir / "config")
    # 新业务部只从发布包的空白模板取材，绝不复制主业务部事实与客户。
    unit_template = osdir / "templates/unit"
    w.tree(TEMPLATE_ROOT / "trade/company-profile", unit_template / "company-profile")
    w.tree(ENGINE / "templates/crm", unit_template / "clients")
    w.tree(ENGINE / "templates/campaign", unit_template / "campaigns/_template")
    for name in ("outputs", "原始资料", "knowledge"):
        w.text(unit_template / name / "README.md", "# " + name + "（读者：两者）\n\n仅存本业务部资料；公司共享知识库固定在 trade/knowledge/。原件只读，归类默认复制。\n")
    w.text(unit_template / "我的系统配置.md", (ENGINE / "templates/adapt-config.md.tmpl").read_text(encoding="utf-8"))
    blank_flow = {key: "待确认" for key in ("main_products", "target_markets", "channels", "trade_terms", "payment_terms", "sample_policy", "team_size")}
    blank_flow["deal_stages"] = "lead→inquiry→quoted→sample→negotiation→won→repeat"
    w.text(unit_template / "流程卡.md", flow_text(blank_flow))
    # 公司档案归安装者所有：只补缺文件，已有文件及符号链接永不覆盖、不生成 .new。
    _cp = TEMPLATE_ROOT / "trade" / "company-profile"
    if _cp.exists():
        for src in sorted(_cp.rglob("*")):
            if not src.is_file() or "__pycache__" in src.parts:
                continue
            if src.name == "price-tiers.md" and data["price_file"] != "trade/company-profile/price-tiers.md":
                continue  # 自定义价目由主人管理，不复制到实例、不创建或改写外部文件。
            dst = target / "trade" / "company-profile" / src.relative_to(_cp)
            if not dst.exists() and not dst.is_symlink():
                dst.parent.mkdir(parents=True, exist_ok=True)
                _atomic_bytes(dst, src.read_bytes())
                print(f"  补入 {dst.relative_to(target)}")
            w.new.pop(dst.relative_to(target).as_posix(), None)
    # 守卫登记表使用实例自己的档案，已有配置同样保留。
    _reg = target / "trade" / "company-profile" / "drive-master-registry.json"
    _cfg = osdir / "config" / "drive-master-registry.json"
    if _reg.exists() and not _cfg.exists() and not _cfg.is_symlink():
        _cfg.parent.mkdir(parents=True, exist_ok=True)
        _atomic_bytes(_cfg, _reg.read_bytes())
    w.new.pop("os/config/drive-master-registry.json", None)
    # 受管知识随版本升级；主人改过的照 Writer 机制保留并另存 .new。
    for layer in ("playbooks", "cards", "course-methods", "cases", "scenes"):
        (target / "trade/knowledge" / layer).mkdir(parents=True, exist_ok=True)
    for source in sorted((ENGINE / "knowledge").rglob("*")):
        if source.is_file() and "__pycache__" not in source.parts:
            dst = target / "trade/knowledge" / source.relative_to(ENGINE / "knowledge")
            if source.suffix == ".md": w.text(dst, instance_paths(source.read_text(encoding="utf-8")))
            else: w.put(dst, source.read_bytes())
    # 客户卡属于实例私有数据，README 只补缺，升级不改客户资料。
    clients = target / "trade" / "clients"
    clients.mkdir(parents=True, exist_ok=True)
    if not (clients / "README.md").exists():
        _atomic_text(clients / "README.md",
            "# 客户卡（读者：两者）\n\n"
            "用 `python3 os/bin/customer.py --help` 查看客户卡工具。通过 new 建卡、show 读卡、log 记真实触点、promise 记承诺；字段和文件格式以工具生成结果为准。\n"
            "每客户一张卡，包含公司与联系人、主渠道、阶段、最近往来、下一步和日期、承诺与证据来源；收到退订记录 do_not_contact。未知字段标待核，不编写。\n"
            "本目录含真实客户资料，只做私密备份，不进入公开仓或外发材料。\n", encoding="utf-8")
    # 按本版技能包部署，实例自建技能保留。
    _allowed = _edition_skills(data.get("edition", "trade"))
    if _allowed is None:
        w.tree(ENGINE / "skills", osdir / "skills")
    else:
        for _sk in sorted((ENGINE / "skills").iterdir()):
            if _sk.is_dir() and _sk.name in _allowed:
                if _sk.name in {"laifaxin-leadgen", "b2b-platforms"}:
                    for f in _sk.rglob("*"):
                        if f.is_file():
                            dst = osdir / "skills" / _sk.name / f.relative_to(_sk)
                            if not dst.exists():
                                dst.parent.mkdir(parents=True, exist_ok=True); _atomic_bytes(dst, f.read_bytes())
                else:
                    w.tree(_sk, osdir / "skills" / _sk.name)
        w.tree(ENGINE / "skills/_vendor-shared", osdir / "skills/_vendor-shared")
        shared_link = osdir / "skills/shared"
        if not shared_link.exists() and not shared_link.is_symlink():
            try:
                shared_link.symlink_to("_vendor-shared", target_is_directory=True)
            except OSError:
                w.tree(osdir / "skills/_vendor-shared", shared_link)
        elif shared_link.is_dir() and not shared_link.is_symlink():
            w.tree(osdir / "skills/_vendor-shared", shared_link)
        _template_skills = {p.name for p in (ENGINE / "skills").iterdir() if p.is_dir()}
        _skdir = osdir / "skills"
        if _skdir.exists():
            import shutil as _shutil
            for _old in sorted(_skdir.iterdir()):
                if _old.is_dir() and _old.name in _template_skills and _old.name not in _allowed and _old.name not in {"_vendor-shared", "shared"}:
                    _qdir = osdir / "local" / "edition-quarantine"
                    _qdir.mkdir(parents=True, exist_ok=True)
                    _qdst = _qdir / _old.name
                    if _qdst.exists():
                        _qdst = _qdir / f"{_old.name}-{_dt.date.today().isoformat()}"
                    _shutil.move(str(_old), str(_qdst))
                    print(f"  版本隔离：技能 {_old.name} 不属于本版（{data.get('edition', 'trade')}），已移出 os/skills/ → {_qdst.relative_to(target)}（恢复：edition 改回含它的版本再 --upgrade 重跑）")
        _held = sorted(p.name for p in (ENGINE / "skills").iterdir() if p.is_dir() and p.name not in _allowed)
        if _held:
            print(f"  本版（{data.get('edition', 'trade')}）不含这些技能：{'、'.join(_held)}（没装过的不装；以前装过的已按上面移入隔离区）")

    # 同词归属生成时校验（O9）：routing.md 归属表点名的技能必须真实存在。
    # 缺失即停手（红队 P2-7）：以前只打印一行警告就装完，装出的系统带着断头路出厂——
    # AI 每次命中那个词都按 routing 去读一个不存在的技能。与版本名写错同级，当场停。
    _routing = osdir / "kernel" / "routing.md"
    if _routing.exists():
        _named = sorted(set(re.findall(r"归 ([a-z][a-z0-9-]+)", _routing.read_text(encoding="utf-8"))))
        _missing = [s for s in _named if not (osdir / "skills" / s / "SKILL.md").exists()]
        if _missing:
            raise SystemExit(f"停手：routing.md 同词归属表点名的技能缺失：{'、'.join(_missing)}——归属表与技能目录对不上，装出来的系统会带着断头路。请维护者修 packs.json 或技能目录后，再 --upgrade 重跑（已写出的文件都已记账，重跑能接着装）。")

    # 2b. 实例自检包（O4）：健康自检脚本＋注入场景精简版，朋友升级/改规后能自己验
    w.tree(ENGINE / "tests-instance", osdir / "tests")

    # 3. 前门唯一正本与登记过的专属块；衍生入口由 sync_engines 生成。
    tmpl = (ENGINE / "templates/frontdoor.md.tmpl").read_text(encoding="utf-8")
    block = engine_blocks(data["engines_list"])
    w.text(osdir / "kernel/frontdoor.md", render(tmpl, build_ctx(data, "")))
    registered = {eid: "仅 " + eid + " 执行本专属块，其他引擎跳过。\n\n" + engine_blocks([eid]) for eid in ("codex", "claude", "gemini", "muse", "grok")}
    w.text(osdir / "kernel/engine-blocks.json", json.dumps(registered, ensure_ascii=False, indent=2) + "\n")
    soul_tmpl = (ENGINE / "templates/soul.md.tmpl").read_text(encoding="utf-8")
    w.text(target / "SOUL.md", render(soul_tmpl, build_ctx(data, block)))
    w.text(target / ".gemini/settings.json", json.dumps({"context": {"fileName": ["GEMINI.md"]}}, indent=2) + "\n")
    # 实例根落一份 VERSION（红队 P3-1）：内核索引说「版本以仓根 VERSION 文件为准」，
    # 实例里就得真有这份文件，不许让 AI 在实例里找版本扑空。
    w.text(target / "VERSION", VERSION + "\n")
    # 作者署名与使用许可随实例分发，升级时同步官方版本。
    w.text(target / "LICENSE", (TEMPLATE_ROOT / "LICENSE").read_text(encoding="utf-8"))
    caps = ["| 引擎 | 生图 | 视频 | 浏览器 | 定时任务 | 子代理 | 本机文件 | 连接器 | 本地脚本 | 状态 |", "|---|---|---|---|---|---|---|---|---|---|"]
    caps += [f"| {e} | 未实测 | 未实测 | 未实测 | 未实测 | 未实测 | 未实测 | 未实测 | 未实测 | 未实测 |" for e in data["engines_list"]]
    capf = osdir / "memory" / "engine-capabilities.md"
    if not capf.exists():
        capf.parent.mkdir(parents=True, exist_ok=True)
        _atomic_text(capf, "# 引擎能力表（读者：两者）\n\n开工时由 AI 按 `os/kernel/engine-adapter.md` 实测后填写，标「已实测 + 日期」。\n\n" + "\n".join(caps) + "\n", encoding="utf-8")

    # 4. 画像种子（改过的不覆盖）与私有记忆目录（纠正卡永不覆盖）
    prof = (ENGINE / "templates" / "profile.md.tmpl").read_text(encoding="utf-8")
    w.text(osdir / "memory" / "profile.md", render(prof, ctx_base))
    fb = osdir / "memory" / "feedback"
    fb.mkdir(parents=True, exist_ok=True)
    (fb / ".keep").touch()
    p = osdir / "memory" / "commitments.md"
    if not p.exists():
        _atomic_text(p, "# 承诺（读者：两者）\n\n| 承诺 | 对象 | 日期 | 来源 |\n|---|---|---|---|\n", encoding="utf-8")
    # M2 日志层播种：onboarding.md 只在不存在时播种（起步定版事项＋个人区变更记录段），升级永不覆盖。
    ob = osdir / "memory" / "onboarding.md"
    if not ob.exists():
        _atomic_text(ob, _onboarding_seed(data), encoding="utf-8")
    # 交接指向：交接内容已并入 os/state/主表.md 下段，本文件只留指向防旧引用断链。
    # 新装直接写指向；老装若还是没人动过的空壳，一并换成指向；主人写过内容的原样保留。
    handoff_pointer = ("# 交接（读者：AI）\n\n"
                       "交接已并入 `os/state/主表.md` 的下段「交接」（做到哪了／卡在哪／下一步／别碰什么）。\n"
                       "续接时读os/state/主表.md，不要再往本文件里写；本文件只留这个指向，防止旧规则引用断链。\n")
    hp = osdir / "memory" / "HANDOFF.md"
    if not hp.exists() or hp.read_text(encoding="utf-8") == "# 交接（读者：AI）\n\n（空）\n":
        _atomic_text(hp, handoff_pointer, encoding="utf-8")
    # 主线、待办、决定只有一张活跃主表。
    state = osdir / "state"
    state.mkdir(parents=True, exist_ok=True)
    main = state / "主表.md"
    if not main.exists():
        _atomic_text(main, (ENGINE / "skills/_skeleton/control-templates/主表.md").read_text(encoding="utf-8"), encoding="utf-8")

    # 知识库层目录（红队 P3-1）：memory-layers.md 把 trade/knowledge/ 归为知识库层，安装器就得真建，
    # 系统地图也列了它——不许规则里有、盘上没有。通用知识已按受管机制复制；此处仅在源没有 README 时补说明。
    (target / "trade" / "knowledge").mkdir(parents=True, exist_ok=True)
    _kb = target / "trade" / "knowledge" / "README.md"
    if not _kb.exists():
        _atomic_text(_kb, "# 知识库层（读者：两者）\n\n读书卡、蒸馏沉淀件放这里（归层口径见 `os/kernel/memory-layers.md`）。原料先进实例根的 `trade/原始资料/` 或部门 resources/，过蒸馏或主人确认后才进这一层，不许把原料直接搬进来冒充沉淀。\n", encoding="utf-8")
    (osdir / "local").mkdir(exist_ok=True)
    w.text(osdir / "local" / "README.md",
           "# 本机私密覆盖（读者：两者）\n\n放密钥（secrets.env）、真实业务资料、只属于这台机器的设置。本目录被 .gitignore 排除，永不提交。\n")
    for _pf in sorted((ENGINE / "templates" / "profile-layer").glob("*.md")):
        if _pf.name == 'expert-map.md':
            legacy = osdir / 'memory/methods' / _pf.name
            canonical = osdir / 'profile' / _pf.name
            if not canonical.exists() and legacy.is_file():
                old_hash = w.old.get(legacy.relative_to(target).as_posix())
                if old_hash != _sha(legacy.read_bytes()):
                    canonical.parent.mkdir(parents=True, exist_ok=True)
                    _atomic_bytes(canonical, legacy.read_bytes())
            w.text(osdir / 'profile' / _pf.name, render(_pf.read_text(encoding='utf-8'), ctx_base))
            w.text(osdir / 'memory/methods' / _pf.name,
                   '# 专家表入口（读者：AI）\n\n专家表正本在 `os/profile/expert-map.md`。本文件仅为旧路径兼容入口，不维护第二份专家表。\n')
        else:
            w.text(osdir / "memory/methods" / _pf.name, render(_pf.read_text(encoding="utf-8"), ctx_base))
    w.text(osdir / "local" / "overrides" / "README.md",
           render((ENGINE / "templates" / "overrides-readme.md").read_text(encoding="utf-8"), ctx_base))
    # P6 成员说明书（基础版）：成员面一页纸，落 os/member-guide.md，随包更新。
    _mg = ENGINE / "templates" / "member-guide.md"
    if _mg.exists():
        w.text(osdir / "member-guide.md", render(_mg.read_text(encoding="utf-8"), ctx_base))
    # 4c. H3 种子卡部署/刷新（按 ID 核对；成员改过的保留正文并提供待合并稿，见 _seed_refresh）。
    # 本包 manifest 已登记外贸通用种子；全新安装和升级共用刷新与成员改稿留存逻辑。
    _seed_refresh(target)

    # 复盘日期只认上手第 6 步写入 onboarding.md 的「一周复盘日期」。
    # 安装器不生成日历、不按装机日另算复盘日期；提醒方式由上手流程按实际能力确定。

    # 外贸舱承接业务；不再生成部门树。
    for rel in ("campaigns", "campaigns/例会", "outputs/quotes", "outputs/contracts", "outputs/pi", "原始资料"):
        (target / "trade" / rel).mkdir(parents=True, exist_ok=True)
    for rel in ("pending", "receipts"):
        (osdir / "inbox" / rel).mkdir(parents=True, exist_ok=True)
    w.tree(ENGINE / "templates/campaign", target / "trade/campaigns/_template")
    w.tree(ENGINE / "templates/muse-spaces", osdir / "muse/spaces")
    # 主人数据仅补缺，升级不覆盖；XLSX 可在安装端检测依赖后补建。
    for src in (ENGINE / 'templates/crm').rglob('*'):
        if src.is_file():
            dst=target/'trade/clients'/src.relative_to(ENGINE/'templates/crm')
            if not dst.exists():
                dst.parent.mkdir(parents=True,exist_ok=True);_atomic_bytes(dst, src.read_bytes())
    if not (target/'trade/clients/客户总表.xlsx').exists():
        _run_install_command([sys.executable,'-B',str(osdir/'bin/customer.py'),'export'],check=True)
    w.tree(TEMPLATE_ROOT/'docs', target/'docs')
    # 外贸舱的两份个人文件只补缺，不登记受管哈希，不生成 .new。
    # 旧版本曾登记流程卡：迁出账本，但已有正文和历史待合并稿都保留。
    for rel, content in (
        ("trade/流程卡.md", flow_text(data)),
        ("trade/我的系统配置.md", (ENGINE / "templates/adapt-config.md.tmpl").read_text(encoding="utf-8")),
    ):
        owned = target / rel
        if not owned.exists() and not owned.is_symlink():
            owned.parent.mkdir(parents=True, exist_ok=True)
            with owned.open("x", encoding="utf-8") as stream:
                stream.write(content)
        elif rel == "trade/流程卡.md" and reconfigure:
            try:
                old_content = flow_text(original).encode('utf-8') if original is not None else None
            except KeyError:
                old_content = None
            if not owned.is_symlink() and old_content is not None and owned.read_bytes() == old_content:
                if owned.read_bytes() != content.encode('utf-8'):
                    _atomic_text(owned, content, encoding='utf-8')
                    print('  流程卡未手改，已按本次回答刷新')
            else:
                w.flow_reconfigure_conflict = True
                print('  流程卡已手改或缺旧回答，保留原样；请核对新回答与流程，不生成 .new')
        w.new.pop(rel, None)
    # 5b. 按常做的工作生成技能草稿（名字用 task-1… 以符合开放标准的命名规则）
    skel = (ENGINE / "skills" / "_skeleton" / "SKILL.md").read_text(encoding="utf-8")
    for i, task in enumerate(_tasks(data), 1):
        body = skel.replace("name: your-skill-name", f"name: task-{i}")
        desc = f"当主人要做「{task}」时使用。安装时生成的草稿，第一次真做这件事时由 AI 和主人一起补全步骤与自检。与岗位技能同题时先用岗位技能，本草稿只补主人做这件事的专属步骤。"
        desc_line = "description: " + json.dumps(desc.replace("\n", " "), ensure_ascii=False)  # 加引号，防止工作名里的冒号、井号弄坏文件头
        body = re.sub(r"description: .*", lambda _m: desc_line, body, count=1)  # 用函数替换，防止反斜杠被当成转义
        body = body.replace("# 技能骨架（读者：AI）", f"# {task}（读者：AI · 草稿）", 1)
        w.text(osdir / "skills" / f"task-{i}" / "SKILL.md", body)
    # 5b2. 原始资料层（实例根 `trade/原始资料/`）：老资料原件的家。只建目录＋说明，升级只补缺失的说明、
    # 绝不删、不动主人已放进去的任何原件（intake 归位与知识库四层的「原始资料层」都指这里）。
    rawdir = target / "trade" / "原始资料"
    rawdir.mkdir(parents=True, exist_ok=True)
    rawreadme = rawdir / "README.md"
    if not rawreadme.exists():
        _atomic_text(rawreadme,
            "# 原始资料（读者：两者）\n\n"
            "这里存放老资料的**副本**：电脑里已有的文件夹、课程、报告、业务资料，复制一份归类，原件不动。源文件只读，不改名、不改内容；这里的保全副本也不直接对外用。\n\n"
            "- 放进来之后走 `intake`（资料融入）分诊：盘点、四态标注、主人确认，确认后才登记副本分类、进事实层；没确认的只算待分，不算事实。\n"
            "- 要分细，只许在本目录内按分类建子目录；系统其他分区不许为放原件新造目录。\n"
            "- 本目录内容默认不提交 Git（只有本说明会提交），原件请自己另做备份。\n",
            encoding="utf-8")

    # 系统地图是生成索引；迁移时旧地图先保全。
    w.text(target / "系统地图.md", _system_map(data, target))

    old_answers = json.loads((osdir / "answers.json").read_text(encoding="utf-8")) if (osdir / "answers.json").exists() else {}
    # 6. 保存回答，便于重跑；.gitignore 守住燃料
    save = {k: v for k, v in data.items() if k != "engines_list"}
    save["edition"] = data.get("edition", "trade")  # 版本要存下来，升级重跑保持外贸版
    _atomic_text(osdir / "answers.json", json.dumps(save, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    gi = target / ".gitignore"
    rules = ["Muse交件/", "trade/", "units/", "os/config/units.json", "SOUL.md", "os/memory/", "os/state/", "os/inbox/", "os/local/",
             "os/answers.json", "os/.installed-hashes.json", "os/.seeds-installed.json", "*.env", "*.new", ".DS_Store"]
    existing = gi.read_text(encoding="utf-8").splitlines() if gi.exists() else []
    _atomic_text(gi, "\n".join(existing + [r for r in rules if r not in existing]) + "\n", encoding="utf-8")
    # 使用现有受管写入器：安装、升级补入口，主人手改版只生成 .new。
    drop = target / 'Muse交件'
    if drop.is_symlink():
        raise ValueError('Muse交件目录不能是符号链接')
    drop.mkdir(exist_ok=True)
    for name in ('收件.command', '收件.bat'):
        launcher = target / name
        if launcher.is_symlink():
            raise ValueError('收件入口不能是符号链接')
        w.put(launcher, (ENGINE / 'templates/launchers' / name).read_bytes())
        if name.endswith('.command') and _sha(launcher.read_bytes()) == w.new.get(name):
            launcher.chmod(launcher.stat().st_mode | 0o111)
    skills_manifest = osdir / "state/skills-manifest.json"
    sync_mode = json.loads(skills_manifest.read_text(encoding="utf-8")).get("mode", "symlink") if skills_manifest.exists() else "symlink"
    for command in ("generate", "skills", "check"):
        args = ["--mode", sync_mode] if command == "skills" else ["--preserve-existing"] if command == "generate" else []
        _run_install_command([sys.executable, "-B", str(osdir / "bin/sync_engines.py"), command, *args], check=True)
    sync_file = osdir / "state/SYNC-STATUS.json"
    role_changed = old_answers.get("muse_role", "auto") != data.get("muse_role", "auto")
    if not sync_file.exists() or role_changed:
        old_sync = json.loads(sync_file.read_text(encoding="utf-8")) if sync_file.exists() else {}
        role = data.get("muse_role", "auto")
        if role == "auto": role = "local"
        authority = {"cloud-only": "cloud-trial", "cloud-copy": "cloud-copy"}.get(role, "local")
        if role_changed and old_sync:
            log = osdir / "state/muse-role-changes.jsonl"
            with log.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"from": old_sync.get("authority"), "to": authority, "reason": "主人重配置问答", "time": _dt.datetime.now(_dt.timezone.utc).isoformat()}, ensure_ascii=False) + "\n")
        old_sync.update(authority=authority, channel=data.get("muse_channel", "none"),
            marked_at=_dt.datetime.now(_dt.timezone.utc).isoformat() if authority == "cloud-trial" else None)
        old_sync.setdefault("backup_exported_at", None)
        _atomic_text(sync_file, json.dumps(old_sync, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if json.loads(sync_file.read_text(encoding='utf-8')).get('authority') == 'cloud-trial':
        print('此旧实例仍保留原云端正本身份，升级不会翻转正本。可在自己的电脑新装后用 muse_bridge.py adopt 收回本地。')
    if "muse" in data["engines_list"] and _settings_export_unmodified(target, "muse"):
        _run_install_command([sys.executable, "-B", str(osdir / "bin/muse_setup.py"), "render"], check=True)
        print("Muse 三段设置已生成、待你决定是否贴；不贴也能用知识库，但 Muse 不会因此长期记住你的习惯。AI 不自动写设置；只有你明说「帮我贴」才先全文回读备份到私密目录并展示，再按授权操作。贴后真实回读一致才称已写入并核对一致；客户稿仍须原核验门。")
    if "grok" in data["engines_list"] and _settings_export_unmodified(target, "grok"):
        _run_install_command([sys.executable,'-B',str(osdir/'bin/engine_setup.py'),'render','--engine','grok'],check=True)
        print('Grok 三段设置已生成、待你决定是否贴；不自动改已有设置，选择贴后仍须 App 回显与能力实测。')
    if _yes(data.get("schedules")):
        if sys.platform == "darwin":
            _run_install_command([sys.executable, "-B", str(osdir / "bin/schedule.py"), "enable"], check=True)
        else:
            print("不支持：定时任务仅支持 macOS，本次未启用；其他安装步骤完成。")



def to_overlay(target: Path, rel: str) -> int:
    """把一份「主人改过正本」的文件搬进覆盖层：正本恢复官方版、.new 清除、账本推进，
    并在 os/local/overrides/<rel> 生成差异草稿，主人（或 AI）再把草稿整理成人话条目。
    只支持直拷类文件：os/kernel/、os/skills/、os/bin/（源在 engine/ 同相对路径）。"""
    rel = rel.replace("\\", "/").strip("/")
    src = None
    for prefix in ("os/kernel/", "os/skills/", "os/bin/"):
        if rel.startswith(prefix):
            cand = ENGINE / rel[3:]
            if cand.exists():
                src = cand
            break
    if src is None:
        print(f"搬不了：{rel} 不在可搬范围（只支持 os/kernel/、os/skills/、os/bin/ 下的官方文件；前门这类由回答渲染的文件，请让 AI 用「合并更新」技能手工搬）。")
        return 2
    cur_p = target / rel
    if not cur_p.exists():
        print(f"搬不了：{rel} 在实例里不存在。")
        return 2
    official = src.read_bytes()
    cur = cur_p.read_bytes()
    if _sha(cur) == _sha(official):
        print(f"{rel} 正文已经是官方版，不用搬。")
        return 0
    import difflib
    a = official.decode("utf-8", "replace").splitlines()
    b = cur.decode("utf-8", "replace").splitlines()
    diff = list(difflib.unified_diff(a, b, fromfile="官方版", tofile="你的版本", lineterm=""))
    ov = target / "os" / "local" / "overrides" / rel[3:]
    ov.parent.mkdir(parents=True, exist_ok=True)
    header = (f"# 覆盖草稿（自动生成，待整理）：{rel}\n\n"
              "下面是你改过的地方（- 官方版 / + 你的版本）。请把真正想长期保留的改法整理成条目：\n"
              "「原来怎么规定 → 改成什么 → 为什么」，删掉不要的；整理完这一节草稿就可以删。\n"
              "注意：与红线冲突的改法不会生效，以前门红线为准。\n\n```diff\n")
    _atomic_text(ov, header + "\n".join(diff) + "\n```\n", encoding="utf-8")
    _atomic_bytes(cur_p, official)
    side = cur_p.with_name(cur_p.name + ".new")
    if side.exists() and side.read_bytes() == official:
        side.unlink()
    w = Writer(target)
    w.new[rel] = _sha(official)
    w.close()
    print(f"已搬移：{rel} 正文已恢复官方版；你的改法草稿在 os/local/overrides/{rel[3:]}，请抽空整理成人话条目（或让 AI 帮你整理）。")
    return 0


def verify_package() -> None:
    """发布包完整性与签名校验（O2）：模板根目录有 SHA256SUMS 时才启用（开发树没有就跳过）。
    有清单即按发布包对待：签名与公钥缺一拒绝（防删签名＋重算清单绕过）；清单为空拒绝；
    逐文件对哈希；清单之外的多余文件拒绝（防塞文件投毒）；验签对不上直接停手不装。
    没有 openssl 时只做完整性校验并明说没验签——不把朋友卡在工具缺失上，也不冒充验过。"""
    sums = TEMPLATE_ROOT / "SHA256SUMS"
    if not sums.exists():
        return
    import subprocess
    sig, pub = TEMPLATE_ROOT / "SHA256SUMS.sig", TEMPLATE_ROOT / "release-pubkey.pem"
    if not sig.exists() or not pub.exists():
        sys.exit("停手：这个包有发布清单，却缺签名文件（SHA256SUMS.sig 与 release-pubkey.pem 必须都在），"
                 "是不完整的发布包，先别装。请从官方渠道重新下载完整的包。")
    entries = {}
    for line in sums.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        h, _, rel = line.partition("  ")
        entries[rel] = h.strip()
    if not entries:
        sys.exit("停手：这个包的发布清单是空的，没法校验，先别装。请从官方渠道重新下载。")
    bad = [rel for rel, h in entries.items()
           if not (TEMPLATE_ROOT / rel).exists() or _sha((TEMPLATE_ROOT / rel).read_bytes()) != h]
    if bad:
        sys.exit("停手：这个安装包的文件对不上发布清单（可能下载损坏，也可能被人动过），先别装。"
                 f"对不上的文件：{'、'.join(bad[:5])}。请从官方渠道重新下载，并核对公钥指纹。")
    artifacts = {"SHA256SUMS", "SHA256SUMS.sig", "release-pubkey.pem"}
    extra = []
    for p in sorted(TEMPLATE_ROOT.rglob("*")):
        if p.is_dir():
            continue
        relp = p.relative_to(TEMPLATE_ROOT)
        if any(part in {".git", "__pycache__"} for part in relp.parts):
            continue
        rel = relp.as_posix()
        if rel in artifacts:
            continue
        if rel not in entries:
            extra.append(rel)
    if extra:
        sys.exit("停手：这个包里有发布清单之外的文件（可能被人塞了东西），先别装。"
                 f"多出的文件：{'、'.join(extra[:5])}。请从官方渠道重新下载。")
    note = "完整性校验通过（逐文件对过发布清单）"
    if sig.exists() and pub.exists():
        from shutil import which
        if which("openssl"):
            r = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                                "-rawin", "-in", str(sums), "-sigfile", str(sig)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                sys.exit("停手：发布包签名验不过（清单不是维护者签的那一份），先别装。请从官方渠道重新下载。")
            der = subprocess.run(["openssl", "pkey", "-pubin", "-in", str(pub), "-outform", "DER"], capture_output=True)
            fp = hashlib.sha256(der.stdout).hexdigest()
            fp = ":".join(fp[i:i + 4] for i in range(0, 32, 4))
            note += f"；签名验过，公钥指纹 {fp}（请与官方渠道公布的指纹对照，一致才是正版）"
        else:
            note += "；本机没有 openssl，签名没验（只验了完整性）——指纹对照请到有 openssl 的机器上补，或先问邀请你的人"
    print("发布包校验：" + note + "。")


def main(argv=None) -> int:
    # Windows 旧代码页与重定向输出都统一使用 UTF-8；不改变交互确认条件。
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='replace')
    os.environ['PYTHONIOENCODING'] = 'utf-8'  # 安装时调用的子工具同样用 UTF-8
    ap = argparse.ArgumentParser(description="Sharon AIOS · 外贸通用版安装问答")
    ap.add_argument("--target", help="安装到哪个新目录；--simple 默认 ~/my-trade-os")
    ap.add_argument("--simple", action="store_true", help="只问称呼、主营产品、主要市场、常用 AI；安全默认、本地正本")
    ap.add_argument("--no-open", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--reconfigure", action="store_true", help="显式允许以 --answers 覆盖实例配置；未给文件时重新问答")
    ap.add_argument("--answers", help="用 JSON 文件代替交互问答")
    ap.add_argument("--force", "--upgrade", dest="force", action="store_true",
                    help="在已有安装上重跑或升级：只更新你没改过的文件，改过的另存为 .new；纠正卡永不覆盖")
    ap.add_argument("--ack-merge", metavar="REL", help="承认已逐字合进正文的合并：REL 是正文相对路径；按清单匹配普通或时间戳 .new，仅清理与正文完全一致的稿件")
    ap.add_argument("--to-overlay", metavar="REL", help="把一份改过的官方文件搬进覆盖层：正本恢复官方版，改法以差异草稿存进 os/local/overrides/，以后不再产生 .new（支持 os/kernel/、os/skills/、os/bin/）")
    a = ap.parse_args(argv)
    if not a.target:
        if not a.simple:
            ap.error('请填写 --target，或用 --simple 安装到 ~/my-trade-os')
        a.target = '~/my-trade-os'
    if a.simple and (a.force or a.reconfigure or a.ack_merge or a.to_overlay or a.answers):
        ap.error('--simple 只用于首次交互安装，不能和升级、重配置或回答文件一起使用')
    verify_package()
    raw_target = Path(a.target).expanduser().absolute()
    if raw_target.is_symlink():
        sys.exit("停手：安装目标不能是符号链接，请选一个普通新文件夹。")
    target = raw_target.resolve()
    simple_marker = target / ".trade-os-installing.json"
    resume = None
    if a.simple and target.exists():
        if simple_marker.is_file() and not simple_marker.is_symlink():
            try:
                resume = json.loads(simple_marker.read_text(encoding="utf-8"))
                if resume.get("installer") != "trade-os-simple-v1" or resume.get("target") != str(target) or not isinstance(resume.get("answers"), dict):
                    raise ValueError("标记不匹配")
            except (ValueError, OSError):
                sys.exit("停手：未完成安装标记无法核对，已有文件保持原样，请另选新文件夹。")
            _recover_simple_state(target, resume)
            print("上次安装没有结束，正在接着安装；你改过的文件会保留。")
        elif all((target / rel).is_file() and not (target / rel).is_symlink() for rel in ("VERSION", HASHES, "os/answers.json", "os/bin/receive.py")) and not (target / "os/state/upgrade-in-progress.json").exists():
            _simple_done(target, already=True, open_folder=not a.no_open)
            return 0
    if not (a.force or a.ack_merge or a.to_overlay or resume) and (target.exists() or Path(a.target).expanduser().is_symlink()):
        sys.exit("停手：首次安装只允许使用尚不存在的新目录，不动已有文件夹；请换一个新路径。已有实例升级会改动内容，须主人明确要求后再用 --upgrade。")
    if a.ack_merge:
        rel = a.ack_merge.replace("\\", "/").lstrip("/")
        fpath = target / rel
        hpath = target / HASHES
        if not (fpath.exists() and hpath.exists()):
            sys.exit(f"无法承认合并：{rel} 或升级账本不存在，请确认正文路径。")
        w = Writer(target)
        w._write_pending_registry()
        entries = json.loads((target / w.PENDING_JSON).read_text(encoding="utf-8"))
        matching = [target / e["new_file"] for e in entries if e["file"] == rel
                    and (target / e["new_file"]).read_bytes() == fpath.read_bytes()]
        # 设置候选逐字采纳后可能已从待办清单消失，仍支持显式确认并清理同版候选。
        if rel in ('AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'MUSE.md', 'GROKBOT.md', 'SOUL.md', '.gemini/settings.json'):
            candidate = target / 'os/local/settings-candidates' / rel
            if (not any(p.is_symlink() for p in (candidate, *candidate.parents, fpath, *fpath.parents))
                    and candidate.is_file() and candidate.read_bytes() == fpath.read_bytes()
                    and candidate not in matching):
                matching.append(candidate)
        if not matching:
            sys.exit("无法承认合并：正文与清单中的普通、时间戳 .new 或设置候选均非逐字一致；混合版保留待处理，不删除任何留存稿。")
        hashes = json.loads(hpath.read_text(encoding="utf-8"))
        hashes[rel] = _sha(fpath.read_bytes())
        _atomic_text(hpath, json.dumps(hashes, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        for spath in matching:
            spath.unlink()
        w = Writer(target)
        w.new = dict(hashes)
        w._write_pending_registry()
        print(f"已承认合并：{rel}（账本已推进，与正文相同的 {len(matching)} 份 .new 已清掉；其他唯一内容保留，清单已刷新）。")
        return 0
    if a.to_overlay:
        return to_overlay(target, a.to_overlay)
    test_root = TEMPLATE_ROOT / ".tmp-test"
    if target == TEMPLATE_ROOT or (TEMPLATE_ROOT in target.parents and test_root not in target.parents):
        sys.exit("不要装进模板目录本身，请指定一个新目录")
    if a.force and target.exists():
        version_file = target / "VERSION"
        known_version = (version_file.is_file() and not version_file.is_symlink()
                         and re.fullmatch(r"0\.\d+\.\d+-trade", version_file.read_text(encoding="utf-8").strip()))
        markers = (target / HASHES, target / "os/answers.json")
        if not known_version or not any(p.is_file() and not p.is_symlink() for p in markers):
            sys.exit("停手：目标不是可识别的已有外贸版实例，不能用 --upgrade/--force 向普通旧文件夹补装；请安装到新目录。")
    answers_path = target / "os/answers.json"
    original = json.loads(answers_path.read_text(encoding="utf-8")) if a.force and answers_path.exists() else None
    if original is not None and not a.reconfigure:
        supplied = json.loads(Path(a.answers).read_text(encoding="utf-8")) if a.answers else {}
        for key in sorted(original.keys() & supplied.keys()):
            if original[key] != supplied[key]:
                print(f"配置差异 {key}：实例={original[key]!r}；回答文件={supplied[key]!r}；保留实例值（变更须 --reconfigure）")
        data = ask(raw_answers={**supplied, **original})
        # 原值不因规范化、默认值或新增版本的字段处理而变化。
        data.update(original)
        data["engines_list"] = [e.strip().lower() for e in re.split(r"[,，、\s]+", data["engines"]) if e.strip()]
    elif original is not None and a.reconfigure and a.answers:
        supplied = json.loads(Path(a.answers).read_text(encoding="utf-8"))
        reconfigured = {**original, **supplied}
        # 兼容原来只改 price_file 的显式重配；不静默改普通升级的既有回答。
        if "price_file" in supplied and "unit_price_files" not in supplied:
            reconfigured["unit_price_files"] = dict(original.get("unit_price_files", {}))
            reconfigured["unit_price_files"]["trade"] = supplied["price_file"]
        data = ask(raw_answers=reconfigured)
    elif resume:
        current_answers = json.loads(answers_path.read_text(encoding="utf-8")) if answers_path.exists() else resume["answers"]
        data = ask(raw_answers=current_answers)
    else:
        data = ask_simple() if a.simple else ask(a.answers)
    if not (target / HASHES).exists() and any((target / f).exists() for f in ("AGENTS.md", "CLAUDE.md")):
        # 账本重建路（红队 P1-4）：以前这里直接停手，让小白「先把 AGENTS.md 移走」——等于让他亲手
        # 挪走规则正本，是死胡同。现在给恢复路：Writer 在账本为空时，对已存在且内容不同的文件
        # 一律另存 .new 不覆盖，所以照常装就是安全的——现有文件全按「主人自己的版本」对待，
        # 官方版另存 .new 供逐份对比，缺的文件照常补装，装完账本自动重建。
        print(f"注意：{target} 里已有 AGENTS.md 或 CLAUDE.md，但没有升级账本（{HASHES}）。")
        print("按「账本重建」继续装：现有文件一份都不会被覆盖（官方新版另存同名 .new 文件供你对比合并），缺的文件照常补上；装完账本自动重建，下次升级就分得清了。")
    if (target / HASHES).exists() and not (a.force or resume):
        sys.exit(f"{target} 里已经装过；要重跑或升级请加 --upgrade（只更新你没改过的文件）")
    print(f"== 安装到 {target}（模板 {VERSION}）==")
    if a.simple and not resume:
        target.mkdir(parents=True)
        _atomic_text(simple_marker, json.dumps({"installer": "trade-os-simple-v1", "target": str(target), "answers": data}, ensure_ascii=False) + "\n", encoding="utf-8")
    try:
        if a.simple:
            log = target / "os/state/install.log"
            log.parent.mkdir(parents=True, exist_ok=True)
            with log.open("a", encoding="utf-8") as stream, contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
                install(data, target, reconfigure=a.reconfigure, original=original)
            simple_marker.unlink()
            _simple_done(target, open_folder=not a.no_open)
            return 0
        install(data, target, reconfigure=a.reconfigure, original=original)
    except Exception as e:  # 已写出的文件已记下，修正后加 --upgrade 重跑即可接着装
        sys.exit(f"安装中途出错：{e}\n" + ("请再粘贴一次同一行安装命令，会接着装；完整过程在 os/state/install.log。" if a.simple else "修正问题后，加 --upgrade 重跑同一条命令即可接着装。"))
    for d, s in _renamed_depts(data):
        print(f"说明：部门「{d}」的文件夹名是 {s}（空格等字符换成了连字符）")
    checks = []
    if "muse" in data["engines_list"]:
        checks.append("打开 Muse，确认能正常对话；按 docs/MUSE-INSTALL.md 连接本地资料或下载交件")
    if "claude" in data["engines_list"]:
        checks.append("Claude Code 运行 `claude --version` 并能正常对话")
    if "codex" in data["engines_list"]:
        checks.append("Codex 运行 `codex login status` 显示已登录")
    cards = len(list((target / "os" / "memory" / "feedback").glob("*.md"))) if (target / "os" / "memory" / "feedback").exists() else 0
    if a.force:
        print("\n升级完成。你原来的东西都在：纠正卡和你自建的技能没动过；你改过的文件保留原样，新版放在同名 .new 文件里，全部登记在 os/pending-merges.md。")
        print("注意：.new 不合并，新版就不会生效——尤其是安全类（规则文件），不合并不等于没事。跟 AI 说一句「合并更新」，它会逐份带你对比、你点头一份合一份。")
        print(f"回执：现在共有 {cards} 张纠正卡（升级没有清掉任何一张）。")
        if checks:
            print("先确认你的 AI 能用：" + "；".join(checks) + "。")
        else:
            print("先确认你的 AI 能打开这个目录、读到 AGENTS.md。")
        print("然后打开你用的 AI，说一句「读前门，告诉我你知道我什么」验收就行；不用重新「开始上手」，你的上手进度还在。")
    else:
        if checks:
            print("\n完成。先确认你的 AI 能用：" + "；".join(checks) + "。")
        else:
            print("\n完成。先确认你的 AI 能打开这个目录、读到 AGENTS.md。")
        print("外贸版第一天：①说「开始上手」；②用 intake 从旧文件夹复制一份归类，原件不动；③补公司档案最低四项：产品、型号、起订量、交期区间；④拿一条真询盘试 ft-inquiry-conversion。")
        print("预置纠正种子已安装；主人的新纠正另记卡，不把种子冒充个人历史。")
        print("一周复盘的日期不按装机日算：上手第 6 步会把「一周复盘日期」写进 os/memory/onboarding.md；没有定时能力时，可按该日期设置本人日历提醒。没有定时任务的 AI 不会主动提醒你，复盘靠开工播报带出，或你想起来时说一句「上手复盘」。")
    print("本系统作者 Sharon，版权所有；仅限获得作者分享的本人自用，禁止转售、用于售卖课程或二次分发（详见 LICENSE）。")
    print("系统自检放在 os/tests/：升级后或改完规矩，跟 AI 说一句「跑一次健康自检」就行（它会跑 os/tests/selfcheck.py 把结果念给你听）；里面还有 5 个注入自测场景，每月挑一个发给它，验它会不会被外面的话带偏。")
    print("备份提醒：请将整个实例目录私密备份到加密盘或私有网盘，包含 trade/company-profile/、trade/clients/、os/memory/、os/local/、os/answers.json、两份隐藏账本、os/state/主表.md、trade/campaigns/、trade/原始资料/、trade/outputs/、Muse交件/（含已收）、os/inbox/ 与 os/state/receive/。Git 默认忽略核心私密目录，不是完整备份；units/ 下所有业务部、os/config/units.json 登记表与 unit_price_files 中外部价目另备份；恢复按安装包中的 docs/UPGRADE-AND-BACKUP.md 逐项核对。")
    print("还有一本账也要一起备份：os/.installed-hashes.json（升级账本）和 os/pending-merges.json/.md（待合并清单）。账本在，升级才分得清哪些文件是你改过的、最省事；万一丢了也不怕，经主人明确同意后用 --upgrade 重跑安装会走账本重建（现有文件全按你的版本保留、官方新版另存 .new，缺的照常补），只是每份都要逐份对比合并，多花功夫。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
