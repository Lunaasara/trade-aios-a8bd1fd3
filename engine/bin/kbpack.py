#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。生成、校验与导出 Muse/Grok 知识库单包（11 件套 + manifest + 导出抽查题 challenges.json）。"""
import sys
sys.dont_write_bytecode = True
import argparse
import json
import random
import re
import secrets
import shutil
from pathlib import Path
from muse_common import ROOT, inside, now, read_json, sha, write_json
from trade_common import main_guard

KBPACK_DIR = ROOT / 'os/muse/kbpack'
CHALLENGES_STATE = ROOT / 'os/state/muse-gate/challenges.json'
CHALLENGE_BATCH_SIZE = 20
FORBIDDEN_SAMPLE_CHARS = ('|', '｜', '"', '`')
SAMPLE_QUOTE_SEPS = ('；', ';', '，')

RULE_SOURCES = (
    ('MUSE.md', 'os/muse/MUSE.md'),
    ('MUSE-CORE.md', 'os/muse/MUSE-CORE.md'),
    ('trade-rules.md', 'os/kernel/trade-rules.md'),
    ('send-gate.md', 'os/kernel/send-gate.md'),
    ('compliance.md', 'os/kernel/compliance.md'),
    ('self-improvement.md', 'os/kernel/self-improvement.md'),
    ('anti-laziness.md', 'os/muse/anti-laziness.md'),
)

DESIGN_SYSTEM_FILES = (
    'os/kernel/design-system/layout-tokens.md',
    'os/kernel/design-system/scene-templates.md',
    'os/kernel/design-system/image-rules.md',
    'os/kernel/design-system/checklist.md',
)

FILE_ABBR = {
    'MUSE.md': 'MUSE',
    'MUSE-CORE.md': 'MC',
    'trade-rules.md': 'TR',
    'send-gate.md': 'SG',
    'compliance.md': 'CP',
    'self-improvement.md': 'SI',
    'anti-laziness.md': 'AL',
    'skills-index.md': 'SK',
    'errorbook.json': 'EB',
    'presentation-standard.md': 'PS',
    'boot-checklist.md': 'BC',
}


def _version():
    p = ROOT / 'VERSION'
    return p.read_text(encoding='utf-8').strip() if p.is_file() else '0.3.0-trade'


def _skill_files():
    skills_dir = ROOT / 'os/skills'
    if not skills_dir.is_dir():
        return []
    out = []
    for d in sorted(skills_dir.iterdir()):
        if d.is_symlink() or not d.is_dir():
            continue
        sf = d / 'SKILL.md'
        if sf.is_file() and not sf.is_symlink():
            out.append((d.name, sf))
    return out


def collect_sources():
    """收集知识库包依赖的全部源文件及其 sha256，用于 DRIFT 判定。"""
    src = {}
    for _, rel in RULE_SOURCES:
        p = ROOT / rel
        src[rel] = sha(inside(p).read_bytes()) if p.is_file() else 'MISSING'
    for rel in ('os/kernel/presentation.md', 'os/muse/presentation-standard.md', 'os/muse/errorbook.json', 'VERSION'):
        p = ROOT / rel
        src[rel] = sha(inside(p).read_bytes()) if p.is_file() else 'MISSING'
    for rel in DESIGN_SYSTEM_FILES:
        p = ROOT / rel
        if p.is_file():
            src[rel] = sha(inside(p).read_bytes())
    for _, sf in _skill_files():
        rel = sf.relative_to(ROOT).as_posix()
        src[rel] = sha(inside(sf).read_bytes())
    return src


def _parse_skill_meta(skill_name, raw_text):
    name = skill_name
    desc = ''
    if raw_text.startswith('---'):
        parts = raw_text.split('---', 2)
        if len(parts) >= 3:
            for line in parts[1].splitlines():
                if line.startswith('name:'):
                    val = line.split(':', 1)[1].strip().strip('"\'')
                    if val:
                        name = val
                elif line.startswith('description:'):
                    val = line.split(':', 1)[1].strip()
                    if val.startswith('"') and val.endswith('"'):
                        try:
                            val = json.loads(val)
                        except ValueError:
                            val = val.strip('"')
                    else:
                        val = val.strip("'")
                    desc = val
    return name, desc


def render_skills_index():
    """仅输出技能名字与一句话描述，不夹带正文。"""
    lines = [
        '# 技能索引（仅名字与描述，读者：AI）',
        '',
        '技能正文不入知识库包；命中任务后必须读取镜像或本地 `os/skills/<技能名>/SKILL.md` 全文，并在开工帧附正文 sha256 前 12 位；声称已用却未加载判 FAIL。',
        '',
    ]
    for folder_name, sf in _skill_files():
        name, desc = _parse_skill_meta(folder_name, sf.read_text(encoding='utf-8'))
        lines.append(f'- `{name}`：{desc or "（无描述）"}')
    return '\n'.join(lines) + '\n'


def render_presentation_standard():
    parts = []
    muse_pres = ROOT / 'os/muse/presentation-standard.md'
    if muse_pres.is_file():
        parts.append(inside(muse_pres).read_text(encoding='utf-8').rstrip())
    pres = ROOT / 'os/kernel/presentation.md'
    if pres.is_file():
        parts.append(inside(pres).read_text(encoding='utf-8').rstrip())
    for rel in DESIGN_SYSTEM_FILES:
        p = ROOT / rel
        if p.is_file():
            parts.append(inside(p).read_text(encoding='utf-8').rstrip())
    return '\n\n'.join(parts) + '\n'


def _normalize_para_text(s):
    return re.sub(r'\s+', ' ', s).strip()


def _char_count(clean):
    return len(re.sub(r'\s+', '', clean))


def sample_quote_prefix(clean_text):
    """取段首 20 字中首个「；」「;」「，」分隔符之前的不含分隔符部分。"""
    head = clean_text[:20]
    cut = len(head)
    for sep in SAMPLE_QUOTE_SEPS:
        idx = head.find(sep)
        if 0 <= idx < cut:
            cut = idx
    return head[:cut].strip()


def _balanced_brackets(q):
    return (
        q.count('（') == q.count('）')
        and q.count('(') == q.count(')')
        and q.count('「') == q.count('」')
        and q.count('〔') == q.count('〕')
    )


def is_sampleable_block(raw_block, clean_text):
    """读证抽样仅允许纯文本段落：跳过含 | / ｜ / \" / `、段首 20 字被「；」「;」「，」截断后不足 8 字的段、表格、代码块及少于 8 字的段。"""
    if not clean_text or _char_count(clean_text) < 8:
        return False
    if any(ch in clean_text for ch in FORBIDDEN_SAMPLE_CHARS):
        return False
    if _char_count(sample_quote_prefix(clean_text)) < 8:
        return False
    if raw_block is not None:
        if any(ch in raw_block for ch in FORBIDDEN_SAMPLE_CHARS):
            return False
        for ln in raw_block.splitlines():
            if ln.strip().startswith(('```', '~~~', '|')):
                return False
    return True


def _split_md_blocks(raw_text):
    blocks = []
    buf = []
    in_fence = False
    for line in raw_text.splitlines():
        stripped = line.strip()
        if stripped.startswith('```'):
            in_fence = not in_fence
            buf.append(line)
        elif not in_fence and not stripped:
            if buf:
                blocks.append('\n'.join(buf))
                buf = []
        else:
            buf.append(line)
    if buf:
        blocks.append('\n'.join(buf))
    return blocks


def _inject_md_anchors(name, raw_text):
    abbr = FILE_ABBR[name]
    blocks = _split_md_blocks(raw_text)
    out_blocks = []
    anchors_meta = {}
    prefix20_map = {}
    for idx, block in enumerate(blocks, 1):
        anchor = f'〔K-{abbr}-{idx:03d}〕'
        lines = block.splitlines()
        first = lines[0]
        stripped_first = first.strip()
        if stripped_first.startswith('```') or stripped_first.startswith('|'):
            out_blocks.append(f'{anchor}\n{block}')
            if stripped_first.startswith('```') and len(lines) >= 2 and lines[-1].strip().startswith('```'):
                inner = lines[1:-1]
            else:
                inner = lines
            clean = _normalize_para_text('\n'.join(inner))
        elif re.match(r'^#{1,6}\s+\S', first):
            m = re.match(r'^(#{1,6})\s+(.*)$', first)
            out_lines = [f'{m.group(1)} {anchor} {m.group(2)}'] + lines[1:]
            out_blocks.append('\n'.join(out_lines))
            clean = _normalize_para_text('\n'.join([m.group(2)] + lines[1:]))
        elif re.match(r'^>\s*\S', first):
            m = re.match(r'^(>\s*)(.*)$', first)
            out_lines = [f'{m.group(1)}{anchor} {m.group(2)}'] + lines[1:]
            out_blocks.append('\n'.join(out_lines))
            clean = _normalize_para_text('\n'.join([m.group(2)] + [re.sub(r'^>\s*', '', ln) for ln in lines[1:]]))
        else:
            out_blocks.append(f'{anchor} {block}')
            clean = _normalize_para_text(block)
        anchors_meta[anchor] = {
            'file': name,
            'sha256': sha(clean),
            'len': _char_count(clean),
            'sampleable': is_sampleable_block(block, clean),
        }
        prefix20_map[anchor] = sample_quote_prefix(clean)
    rendered = ('\n\n'.join(out_blocks) + '\n') if out_blocks else ''
    return rendered, anchors_meta, prefix20_map


def _inject_json_anchors(raw_text):
    data = json.loads(raw_text)
    anchors_meta = {}
    prefix20_map = {}
    for idx, entry in enumerate(data.get('entries', []), 1):
        anchor = f'〔K-EB-{idx:03d}〕'
        summary = f"{entry.get('id', '')}：{entry.get('description', '')}、{entry.get('answer', '')}"
        clean = _normalize_para_text(summary)
        entry['anchor'] = anchor
        entry['anchor_text'] = clean
        anchors_meta[anchor] = {
            'file': 'errorbook.json',
            'sha256': sha(clean),
            'len': _char_count(clean),
            'sampleable': is_sampleable_block(None, clean),
        }
        prefix20_map[anchor] = sample_quote_prefix(clean)
    rendered = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    return rendered, anchors_meta, prefix20_map


def extract_anchor_blocks(name, raw_text):
    """从已打包文件中解析全部段落锚点及 (规范化文本, 原始段落文本)。"""
    if name not in FILE_ABBR:
        return {}
    if name == 'errorbook.json':
        data = json.loads(raw_text)
        return {
            entry['anchor']: (
                _normalize_para_text(entry.get('anchor_text', '')),
                entry.get('anchor_text', ''),
            )
            for entry in data.get('entries', [])
            if entry.get('anchor') and entry.get('anchor_text') is not None
        }
    abbr = FILE_ABBR[name]
    out = {}
    bare_re = re.compile(rf'^〔(K-{re.escape(abbr)}-\d+)〕$')
    head_re = re.compile(rf'^#{{1,6}}\s+(〔K-{re.escape(abbr)}-\d+〕)\s+(.*)$')
    quote_re = re.compile(rf'^>\s*(〔K-{re.escape(abbr)}-\d+〕)\s+(.*)$')
    plain_re = re.compile(rf'^(〔K-{re.escape(abbr)}-\d+〕)\s+(.*)$')
    for block in _split_md_blocks(raw_text):
        lines = block.splitlines()
        if not lines:
            continue
        first = lines[0]
        s_first = first.strip()
        if bare_re.fullmatch(s_first):
            anchor = s_first
            inner = lines[1:]
            raw_inner = '\n'.join(inner)
            if inner and inner[0].strip().startswith('```') and len(inner) >= 2 and inner[-1].strip().startswith('```'):
                inner = inner[1:-1]
            out[anchor] = (_normalize_para_text('\n'.join(inner)), raw_inner)
        elif head_re.match(first):
            m = head_re.match(first)
            raw_clean = '\n'.join([m.group(2)] + lines[1:])
            out[m.group(1)] = (_normalize_para_text(raw_clean), block)
        elif quote_re.match(first):
            m = quote_re.match(first)
            raw_clean = '\n'.join([m.group(2)] + [re.sub(r'^>\s*', '', ln) for ln in lines[1:]])
            out[m.group(1)] = (_normalize_para_text(raw_clean), block)
        elif plain_re.match(first):
            m = plain_re.match(first)
            raw_clean = '\n'.join([m.group(2)] + lines[1:])
            out[m.group(1)] = (_normalize_para_text(raw_clean), block)
    return out


def extract_anchors(name, raw_text):
    """从已打包文件中解析全部段落锚点与对应规范化段落文本。"""
    return {anchor: clean for anchor, (clean, _) in extract_anchor_blocks(name, raw_text).items()}


def sample_read_proofs(manifest, pack_dir=KBPACK_DIR, count=3, exclude=()):
    """随机抽取读证锚点，跳过含 | / ｜ / \" / `、段首被「；」「;」「，」截断后不足 8 字的段、表格、代码块及少于 8 字的段。"""
    anchors_meta = manifest.get('anchors', {})
    if not anchors_meta:
        return []
    excl = set(exclude)
    blocks_cache = {}
    pool = []
    for anchor, info in sorted(anchors_meta.items()):
        if anchor in excl or info.get('len', 0) < 8 or info.get('sampleable') is False:
            continue
        fname = info.get('file', '')
        p = Path(pack_dir) / fname
        if not p.is_file() or p.is_symlink():
            continue
        if fname not in blocks_cache:
            try:
                blocks_cache[fname] = extract_anchor_blocks(fname, p.read_text(encoding='utf-8'))
            except (OSError, ValueError):
                blocks_cache[fname] = {}
        clean, raw_block = blocks_cache[fname].get(anchor, ('', ''))
        if not is_sampleable_block(raw_block, clean):
            continue
        pool.append({'anchor': anchor, 'file': fname})
    if not pool:
        return []
    rng = random.SystemRandom()
    rng.shuffle(pool)
    chosen = []
    seen_files = set()
    for item in pool:
        if item['file'] not in seen_files:
            chosen.append(item)
            seen_files.add(item['file'])
            if len(chosen) >= count:
                return chosen
    chosen_anchors = {x['anchor'] for x in chosen}
    for item in pool:
        if item['anchor'] not in chosen_anchors:
            chosen.append(item)
            chosen_anchors.add(item['anchor'])
            if len(chosen) >= count:
                break
    return chosen


def _pick_sample_proofs(anchors_meta, prefix20_map):
    preferred_files = ('MUSE-CORE.md', 'trade-rules.md', 'send-gate.md', 'MUSE.md', 'compliance.md')
    chosen = []
    for require_balanced in (True, False):
        for fname in preferred_files:
            if any(anchors_meta[a]['file'] == fname for a, _ in chosen):
                continue
            for anchor, info in anchors_meta.items():
                if info['file'] != fname or info['len'] < 8 or not info.get('sampleable'):
                    continue
                q = prefix20_map.get(anchor, '')
                if q and not any(ch in q for ch in FORBIDDEN_SAMPLE_CHARS) and (not require_balanced or _balanced_brackets(q)):
                    chosen.append((anchor, q))
                    break
            if len(chosen) >= 3:
                return chosen
    if len(chosen) < 3:
        for require_balanced in (True, False):
            for anchor, info in anchors_meta.items():
                if any(a == anchor for a, _ in chosen) or info['len'] < 8 or not info.get('sampleable'):
                    continue
                q = prefix20_map.get(anchor, '')
                if q and not any(ch in q for ch in FORBIDDEN_SAMPLE_CHARS) and (not require_balanced or _balanced_brackets(q)):
                    chosen.append((anchor, q))
                if len(chosen) >= 3:
                    return chosen
    return chosen


def _strip_frontmatter(raw_text):
    normalized = raw_text.replace('\r\n', '\n')
    if normalized.startswith('---\n'):
        if '\n---\n' in normalized:
            return normalized.split('\n---\n', 1)[1]
        if normalized.endswith('\n---'):
            return ''
    return normalized


_SKILL_SENTENCE_END_RE = re.compile(r'(?:[。！？!?]+|\.(?=\s|$))[”"」』）)]*')


def extract_skill_sentences(raw_text):
    """提取技能 SKILL.md 正文候选句（跳过 frontmatter、标题行、引用行、代码块、表格、列表符号与少于 8 字的句子）。"""
    prose = _strip_frontmatter(raw_text)
    blocks = []
    buf = []
    open_fence = None
    fence_open_re = re.compile(r'^\s*(`{3,}|~{3,})(.*)$')
    fence_close_re = re.compile(r'^\s*(`{3,}|~{3,})\s*$')

    def flush_buf():
        if buf:
            blocks.append(' '.join(buf))
            buf.clear()

    for line in prose.splitlines():
        if open_fence is not None:
            cm = fence_close_re.match(line)
            if cm and cm.group(1)[0] == open_fence[0] and len(cm.group(1)) >= open_fence[1]:
                open_fence = None
            continue
        fm = fence_open_re.match(line)
        if fm:
            marker, info = fm.group(1), fm.group(2).strip()
            if not (marker[0] == '`' and '`' in info):
                flush_buf()
                open_fence = (marker[0], len(marker))
                continue
        s = line.strip()
        if not s:
            flush_buf()
            continue
        if re.match(r'^#{1,6}(?:\s|$)', s) or s.startswith('>') or s.startswith('|') or re.fullmatch(r'[-*_]{3,}', s):
            flush_buf()
            continue
        lm = re.match(r'^(?:[-*+]\s+|\d{1,3}(?:\.\s+|[)）]\s*|、\s*))(.*)$', s)
        if lm:
            flush_buf()
            item = lm.group(1).strip()
            if item:
                buf.append(item)
            continue
        buf.append(s)
    flush_buf()

    sentences = []
    for raw_block in blocks:
        para = re.sub(r'\s+', ' ', raw_block).strip()
        if not para:
            continue
        pos = 0
        for m in _SKILL_SENTENCE_END_RE.finditer(para):
            seg = para[pos:m.end()].strip()
            if seg and _char_count(seg) >= 8:
                sentences.append(seg)
            pos = m.end()
        tail = para[pos:].strip()
        if tail and _char_count(tail) >= 8:
            sentences.append(tail)
    return sentences


def skill_sentence_prefix(sentence):
    return re.sub(r'\s+', ' ', sentence).strip()[:20].strip()


def sample_skill_sentence_index(sentences, exclude=(), rng=None):
    """从候选句中随机抽 1 个 1-based 句序号，优先避开含双引号/竖线及已排除序号。"""
    if not sentences:
        return None
    rng = rng or random.SystemRandom()
    excl = set(exclude or ())
    all_idx = list(range(1, len(sentences) + 1))
    safe_idx = [
        i for i in all_idx
        if not any(ch in skill_sentence_prefix(sentences[i - 1]) for ch in ('"', '|', '｜'))
    ]
    base_pool = safe_idx or all_idx
    rem = [i for i in base_pool if i not in excl]
    pool = rem or base_pool
    return rng.choice(pool)


def sample_skill_challenges(skill_files=None, exclude=None):
    """为指定（或全部）已安装技能随机抽取 SKILL.md 正文指定句序号（1-based，不含引文原文）。"""
    files = _skill_files() if skill_files is None else skill_files
    excl_map = exclude or {}
    rng = random.SystemRandom()
    out = {}
    for sname, sf in files:
        try:
            sents = extract_skill_sentences(sf.read_text(encoding='utf-8'))
        except (OSError, UnicodeError):
            sents = []
        idx = sample_skill_sentence_index(sents, exclude=excl_map.get(sname, ()), rng=rng)
        if idx is not None:
            out[sname] = {'sentence_index': idx}
    return out


def render_boot_checklist(version, sample_proofs=None, sample_skill_sha12=None, sample_skill_quote=None):
    proofs = sample_proofs or [
        ('〔K-MC-001〕', 'Muse 硬核卡（读者：AI）'),
        ('〔K-TR-001〕', '外贸四反射与事实锁（读者：AI）'),
        ('〔K-MUSE-001〕', 'Muse 开工卡（读者：AI）'),
    ]
    proof_ex = ' '.join(f'{a}="{q}"' for a, q in proofs)
    sk_sha = sample_skill_sha12 or '3c4d5e6f7a8b'
    sk_quote = sample_skill_quote or '读者：AI。'
    return (
        '# 开工清单与开工帧唯一正本（读者：AI）\n\n'
        f'版本：{version}｜包规格：11 件套（11 份知识库文件＋`manifest.json`；导出时附带一次性 `challenges.json`）\n\n'
        '> 核心原则：**开工不靠口头声称「已读」，必须按顺序核对包指纹、运行号或一次性抽查题、段落锚点读证明与技能正文 sha256，写出固定开工帧后再干活。**\n\n'
        '## 一、七步开工硬顺序（不可跳过、不可颠倒）\n\n'
        '1. **读入口卡与镜像新鲜度**：先读 `MUSE.md`（或 `GROKBOT.md`）、`MUSE-CORE.md`、`os/state/SYNC-STATUS.json`、`os/kernel/frontdoor.md`、`os/memory/profile.md`、`trade/流程卡.md`。镜像 `SYNC-STATUS.json` 的 `marked_at` 缺失、不可解析或超过 26 小时均视为过期，商业事实锁待核，`customer` / `pi` / `report` 一律判 FAIL。\n'
        '2. **核对知识库 11 件套包指纹（按内容漂移判断）**：核对置顶指纹与 `manifest.json`（含 11 份文件：`MUSE.md`、`MUSE-CORE.md`、`trade-rules.md`、`send-gate.md`、`compliance.md`、`self-improvement.md`、`anti-laziness.md`、`skills-index.md`、`errorbook.json`、`presentation-standard.md`、`boot-checklist.md`）。有脚本环境运行 `python3 os/bin/kbpack.py status`；知识库包只按内容漂移（`DRIFT`）判断，不按生成时间 26 小时过期；缺清单、状态为空或 `DRIFT` 时禁止产出 `customer` / `pi` / `report`。\n'
        '3. **运行开工门命令或领取一次性抽查题**：有脚本环境运行 `python3 os/bin/muse_gate.py start --type <类型>`（或 `engine_gate.py start --engine <引擎> --type <类型>`），获取唯一 `run_id`、一次性 `random_code`、3 个段落锚点读证目标（已跳过含 `|`/`｜`/`"`/`` ` ``、段首被 `；`/`;`/`，` 截断致不足 8 字的段、表格、代码块及少于 8 个字的段）及各技能的随机指定句序号 `skill_challenges`。无脚本环境严禁伪造 `run_id` 或复用固定锚点/固定 `NO_CODE`/旧抽句：从随包导出的 `challenges.json` 领取 1 道未用抽查题，固定写 `NO_RUN` 与该题一次性 `code`（每题用后作废）、按该题指定的 3 个锚点读证，态写 `态:降(无脚本)`，并在交付中标注「待本地复算」。任何降级对 `customer` 与 `pi` 在 `check` 阶段一律 FAIL 不出回执，只有纯无脚本降级经本地 `muse_gate.py verify --draft <草稿> --type <类型>` 复算通过才出回执。\n'
        '4. **按段落锚点精准读证**：打开包内目标文件定位到指定锚点（如 `〔K-MC-001〕`），原样摘录该段前 20 个字（若前 20 字含 `；` / `;` / `，`，只取首个分隔符之前的不含分隔符部分）填进 `读证:<锚点>="<引文>"`，禁止凭记忆默写或跨轮复用旧锚点。\n'
        '5. **加载命中技能正文并算 sha256**：先查 `skills-index.md`（仅目录）；技能正文不入知识库包，命中技能后必须读取镜像或本地 `os/skills/<技能名>/SKILL.md` 全文并计算原始字节 `sha256` 前 12 位，写入 `技能:<技能名>@<sha前12位>`。声称「按/用/调用/依据 <技能名>」却未加载 sha 判 FAIL；纯转交或建议用其他技能不触发拦截。无脚本平台已读取技能正文但无法运行脚本算 sha256 时，不再使用固定首句，必须在 `@待算` 后附 `gate start` 或 `challenges.json` 为该技能随机指定的 `SKILL.md` 正文句（跳过 frontmatter、标题行、引用行、列表符号与少于 8 字的句子）前 20 字引文，写为 `技能:<技能名>@待算="<该句前20字>"` 并配 `态:降(无脚本)` / `降（无脚本）`（引标题、引非指定句、复用旧抽句或不带引文一律判 FAIL），视为纯无脚本降级（不叠加技能降级锁），`check` 阶段仍不出回执、交付须标「待本地复算」，由本地 `muse_gate.py verify --draft <草稿> --type <类型>` 按记录句序号核对引文一致并复算 sha256 后才出回执，用后作废。无法读取技能正文时写 `技能:<技能名>@降(<原因>)` 与 `态:降(<原因>)`（全角括号 `降（…）` 同认），对 `customer` / `pi` 一律判 FAIL 不出回执，停在草稿并标「待本地复算」/「待核」。\n'
        '6. **逐条对照错题本与呈现标准**：核对 `errorbook.json`（特别注意 `E01`、`E02`、`E06`、`E10`、`E11`、`E12`、`E20`、`E31`、`E32`）与 `presentation-standard.md`（`mermaid` 流程图后接 `1. ` / `1、` / `1）` 编号步骤或带来源「结论：」；数据表不计表头分隔行 ≤3 列×8 数据行×12 字，链接语法去掉、英文单词计 1 字；`customer` 类型不做表格限制）。\n'
        '7. **输出唯一格式开工帧后才干活**：开工帧只认内部说明**第一行**（第一行之后的任何行哪怕以 `读证:`/`技能:`/`错题:`/`降级:`/`态:` 开头均一律算正文，照常做 `E01`/`E02`/错题本/呈现检查；绝不放进客户正文 ` ```draft `），交付末尾附真实具象的「过程透明卡」（写明具体文件/锚点、动作、证据与未核实项；空洞卡如只写「读了什么：流程卡」不带锚点或有效信息比 < 0.5 判 WARN，连续 3 次 WARN 升 FAIL）。\n\n'
        '## 二、boot-template（开工帧唯一正本：只认交付第一行，字段仅以 ` ; ` 分隔，禁止换行、禁止未知/重复/多余段，禁止用 `|` 切分字段值）\n\n'
        '> 白名单字段仅限 `[BOOT|...]` 头、`读证:`、`技能:`、`错题:`、`态:`；除读证引文、已校验技能名/引文、已校验锚点编号与错题编号外，开工帧内其余自由文字（如 `错题` 等字段自由文字）与正文一样跑全部错题本规则（`E01`、`E02`、`E05`、`E11` 及其余正则规则）；`E02` 提取数字前会剔除已校验的技能名与锚点编号；无脚本判定只读取 `态` 字段的值，不在整行或其他字段搜索「降(无脚本)」。\n\n'
        '```text\n'
        '[BOOT|<运行号>|<版本>|<包指纹前12位>|<随机码>] 读证:<锚点1>="<该段前20字>" <锚点2>="<该段前20字>" <锚点3>="<该段前20字>" ; 技能:<技能名>@<sha前12位>|<技能名>@待算="<该句前20字>"|无|降(<原因>) ; 错题:<E编号列表或无> ; 态:常|降(无脚本)|降(<原因>)\n'
        '```\n\n'
        '### 开工帧示例（虚构场景，格式可直接对照）\n\n'
        '```text\n'
        f'[BOOT|a1b2c3d4e5f60718293a4b5c6d7e8f90|{version}|9f8e7d6c5b4a|a1b2c3d4] 读证:{proof_ex} ; 技能:ft-chat-reply@{sk_sha} ; 错题:E01,E02,E06,E10,E11,E12,E20,E31 ; 态:常\n'
        '```\n\n'
        '无脚本平台降级示例（`c001a2b3` 仅作字段位置示意，实际须填随包导出的 `challenges.json` 中未用题目的 `code` 与对应 `read_proof` 锚点，技能 `@待算` 须按该题 `skill_challenges` 指定的 `sentence_index` 摘录对应 `SKILL.md` 正文句前 20 字；`check` 不出回执，交付正文须标「待本地复算」，由本地 `python3 os/bin/muse_gate.py verify --draft <草稿路径> --type <类型>` 按记录句序号核对并复算通过后才出回执，每题与抽句用后作废）：\n\n'
        '```text\n'
        f'[BOOT|NO_RUN|{version}|9f8e7d6c5b4a|c001a2b3] 读证:{proof_ex} ; 技能:ft-chat-reply@待算="{sk_quote}" ; 错题:E01,E11,E12,E20 ; 态:降(无脚本)\n'
        '```\n\n'
        '## 三、长会话重锚与交付门\n\n'
        '1. **每满 8 轮或读入大文件重锚**：门禁累计对话轮次（`check` 传 `--turn` 或从运行记录自动累计），距上次重锚达 `≥ 8` 轮未重锚直接 FAIL。必须运行 `python3 os/bin/muse_gate.py reanchor --run <运行号>`，**重锚后立即作废旧随机码与旧锚点**，并换用新随机码与新抽出的 3 个锚点。\n'
        '2. **交付门与本地复算**：有脚本环境运行 `python3 os/bin/muse_gate.py check --type <类型> --draft <草稿文件> --run <运行号>`（或 `engine_gate.py check --engine <引擎> ...`）；无脚本环境交付标「待本地复算」交本地 `muse_gate.py verify --draft <草稿> --type <类型>` 复算签发回执。机器 `PASS` 不代表人工审查或发送授权。\n'
    )


def _pack_fingerprint(version, files_meta):
    payload = {
        'version': version,
        'files': {k: v['sha256'] for k, v in sorted(files_meta.items())},
    }
    return sha(json.dumps(payload, sort_keys=True))


def build():
    src = collect_sources()
    required_missing = [
        rel for _, rel in RULE_SOURCES if src.get(rel) == 'MISSING'
    ] + [
        rel for rel in ('os/kernel/presentation.md', 'os/muse/errorbook.json')
        if src.get(rel) == 'MISSING'
    ]
    if required_missing:
        raise ValueError('缺少知识库包源文件：' + ', '.join(required_missing))

    version = _version()
    raw_contents = {}
    for target_name, rel in RULE_SOURCES:
        raw_contents[target_name] = inside(ROOT / rel).read_text(encoding='utf-8')
    raw_contents['skills-index.md'] = render_skills_index()
    raw_contents['errorbook.json'] = inside(ROOT / 'os/muse/errorbook.json').read_text(encoding='utf-8')
    raw_contents['presentation-standard.md'] = render_presentation_standard()

    anchored_bytes = {}
    anchors_meta = {}
    prefix20_map = {}

    for name in sorted(raw_contents):
        if name == 'errorbook.json':
            rendered, f_anchors, f_p20 = _inject_json_anchors(raw_contents[name])
        else:
            rendered, f_anchors, f_p20 = _inject_md_anchors(name, raw_contents[name])
        anchored_bytes[name] = rendered.encode('utf-8')
        anchors_meta.update(f_anchors)
        prefix20_map.update(f_p20)

    sample_proofs = _pick_sample_proofs(anchors_meta, prefix20_map)
    sample_skill = ROOT / 'os/skills/ft-chat-reply/SKILL.md'
    sample_skill_bytes = inside(sample_skill).read_bytes() if sample_skill.is_file() else None
    sample_skill_sha12 = sha(sample_skill_bytes)[:12] if sample_skill_bytes is not None else None
    sample_sents = extract_skill_sentences(sample_skill_bytes.decode('utf-8')) if sample_skill_bytes is not None else []
    sample_skill_quote = skill_sentence_prefix(sample_sents[0]) if sample_sents else None
    boot_raw = render_boot_checklist(
        version,
        sample_proofs=sample_proofs,
        sample_skill_sha12=sample_skill_sha12,
        sample_skill_quote=sample_skill_quote,
    )
    boot_rendered, boot_anchors, _ = _inject_md_anchors('boot-checklist.md', boot_raw)
    anchored_bytes['boot-checklist.md'] = boot_rendered.encode('utf-8')
    anchors_meta.update(boot_anchors)

    pack_dir = inside(KBPACK_DIR)
    pack_dir.mkdir(parents=True, exist_ok=True)
    # 清理不再属于本次清单的旧打包文件，避免残留旧文件干扰读证。
    expected_names = set(anchored_bytes) | {'manifest.json'}
    for existing in list(pack_dir.iterdir()):
        if existing.is_symlink():
            raise ValueError('知识库包目录禁止符号链接：' + existing.name)
        if existing.is_file() and existing.name not in expected_names:
            existing.unlink()

    files_meta = {}
    for name in sorted(anchored_bytes):
        raw = anchored_bytes[name]
        p = inside(pack_dir / name)
        p.write_bytes(raw)
        lines = raw.decode('utf-8').splitlines()
        file_anchor_count = sum(1 for info in anchors_meta.values() if info['file'] == name)
        files_meta[name] = {
            'lines': len(lines),
            'anchors': file_anchor_count,
            'sha256': sha(raw),
        }

    generated_at = now()
    fp = _pack_fingerprint(version, files_meta)
    manifest = {
        'schema': 2,
        'version': version,
        'generated_at': generated_at,
        'fingerprint': fp,
        'files': files_meta,
        'anchors': anchors_meta,
        'sources': src,
    }
    write_json(pack_dir / 'manifest.json', manifest)
    return {
        'status': 'BUILT',
        'dir': pack_dir.relative_to(ROOT).as_posix(),
        'version': version,
        'generated_at': generated_at,
        'fingerprint': fp,
        'files': files_meta,
        'anchor_count': len(anchors_meta),
    }


def load_manifest():
    p = KBPACK_DIR / 'manifest.json'
    if not p.is_file() or p.is_symlink():
        return {}
    try:
        data = read_json(p)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def status():
    if KBPACK_DIR.is_symlink():
        return {'status': 'DRIFT', 'reasons': ['kbpack 目录为符号链接']}
    manifest = load_manifest()
    if not manifest or not isinstance(manifest.get('files'), dict) or not isinstance(manifest.get('anchors'), dict) or not manifest.get('files') or not manifest.get('anchors'):
        return {'status': 'DRIFT', 'reasons': ['缺少或损坏 os/muse/kbpack/manifest.json']}

    reasons = []
    files_meta = manifest.get('files', {})
    anchors_meta = manifest.get('anchors', {})
    expected_names = set(files_meta) | {'manifest.json'}
    if KBPACK_DIR.exists():
        for entry in sorted(KBPACK_DIR.iterdir()):
            if entry.is_symlink():
                reasons.append('包内存在符号链接：' + entry.name)
            elif entry.is_file() and entry.name not in expected_names:
                reasons.append('包内存在未登记文件：' + entry.name)
            elif entry.is_dir():
                reasons.append('包内存在未登记目录：' + entry.name)
    else:
        reasons.append('缺少 os/muse/kbpack 目录')

    actual_anchors_by_file = {}
    for name, info in sorted(files_meta.items()):
        p = KBPACK_DIR / name
        if not p.is_file() or p.is_symlink():
            reasons.append('缺失或非普通文件：' + name)
            continue
        raw = p.read_bytes()
        if sha(raw) != info.get('sha256'):
            reasons.append('包文件 sha256 变化：' + name)
        text_val = raw.decode('utf-8', errors='replace')
        if len(text_val.splitlines()) != info.get('lines'):
            reasons.append('包文件行数变化：' + name)
        try:
            actual_anchors_by_file[name] = extract_anchors(name, text_val)
        except (ValueError, KeyError):
            reasons.append('包文件锚点解析失败：' + name)
            actual_anchors_by_file[name] = {}

    for anchor, ainfo in sorted(anchors_meta.items()):
        fname = ainfo.get('file')
        extracted = actual_anchors_by_file.get(fname, {})
        if anchor not in extracted:
            reasons.append(f'缺少段落锚点：{fname} {anchor}')
        elif sha(extracted[anchor]) != ainfo.get('sha256'):
            reasons.append(f'段落锚点内容漂移：{fname} {anchor}')

    expected_fp = _pack_fingerprint(manifest.get('version', ''), files_meta)
    if manifest.get('fingerprint') != expected_fp:
        reasons.append('整包指纹与文件清单不一致')

    current_sources = collect_sources()
    recorded_sources = manifest.get('sources', {})
    if 'MISSING' in current_sources.values():
        missing = sorted(k for k, v in current_sources.items() if v == 'MISSING')
        reasons.append('源文件缺失：' + ', '.join(missing))
    if current_sources != recorded_sources:
        changed = sorted(k for k in set(current_sources) | set(recorded_sources)
                         if current_sources.get(k) != recorded_sources.get(k))
        reasons.append('源文件变化：' + ', '.join(changed[:10]))

    # 知识库包只按内容漂移判断，不按生成时间 26 小时过期。
    return {
        'status': 'DRIFT' if reasons else 'READY',
        'reasons': reasons,
        'version': manifest.get('version'),
        'generated_at': manifest.get('generated_at'),
        'fingerprint': manifest.get('fingerprint'),
        'fresh': not reasons,
        'expired': False,
    }


def _generate_export_challenges(manifest, batch_size=CHALLENGE_BATCH_SIZE):
    fp = manifest.get('fingerprint', '')
    ver = manifest.get('version', '')
    generated_now = now()
    existing_state = read_json(CHALLENGES_STATE, default={})
    if isinstance(existing_state, dict) and existing_state.get('kbpack_fingerprint') == fp:
        all_records = list(existing_state.get('challenges', []))
        consumed_skill_sentences = {
            k: list(v) for k, v in (existing_state.get('consumed_skill_sentences') or {}).items()
            if isinstance(v, list)
        }
    else:
        all_records = []
        consumed_skill_sentences = {}
    used_codes = {str(item.get('code', '')) for item in all_records}
    next_idx = len(all_records) + 1
    skill_files = _skill_files()
    skill_sents_map = {
        sname: extract_skill_sentences(sf.read_text(encoding='utf-8'))
        for sname, sf in skill_files
    }
    rng = random.SystemRandom()
    recent_skill_picks = {
        sname: set(consumed_skill_sentences.get(sname, []))
        for sname, _ in skill_files
    }
    prev_skill_pick = {}
    for rec in all_records:
        for sname, sc in (rec.get('skill_challenges') or {}).items():
            if isinstance(sc, dict) and isinstance(sc.get('sentence_index'), int):
                recent_skill_picks.setdefault(sname, set()).add(sc['sentence_index'])
                prev_skill_pick[sname] = sc['sentence_index']
    new_batch = []
    for _ in range(batch_size):
        proofs = sample_read_proofs(manifest, pack_dir=KBPACK_DIR, count=3)
        if len(proofs) < 3:
            raise ValueError('知识库包可用抽查段落不足 3 个，无法生成 challenges.json')
        skill_challenges = {}
        for sname, _ in skill_files:
            sents = skill_sents_map.get(sname, [])
            if not sents:
                continue
            excl = recent_skill_picks.setdefault(sname, set())
            idx = sample_skill_sentence_index(sents, exclude=excl, rng=rng)
            if idx is None:
                continue
            if len(excl) >= len(sents):
                excl.clear()
                excl.update(consumed_skill_sentences.get(sname, []))
                if sname in prev_skill_pick and len(sents) >= 2:
                    excl.add(prev_skill_pick[sname])
                idx = sample_skill_sentence_index(sents, exclude=excl, rng=rng) or idx
            excl.add(idx)
            prev_skill_pick[sname] = idx
            skill_challenges[sname] = {'sentence_index': idx}
        code = secrets.token_hex(4)
        while code in used_codes:
            code = secrets.token_hex(4)
        used_codes.add(code)
        cid = f'C{next_idx:03d}-{code[:4]}'
        next_idx += 1
        rec = {
            'challenge_id': cid,
            'code': code,
            'read_proof': proofs,
            'skill_challenges': skill_challenges,
            'used': False,
            'created_at': generated_now,
            'used_at': None,
            'receipt_id': None,
        }
        all_records.append(rec)
        new_batch.append({
            'challenge_id': cid,
            'code': code,
            'read_proof': proofs,
            'skill_challenges': skill_challenges,
        })
    write_json(CHALLENGES_STATE, {
        'schema': 1,
        'kbpack_version': ver,
        'kbpack_fingerprint': fp,
        'updated_at': generated_now,
        'consumed_skill_sentences': consumed_skill_sentences,
        'challenges': all_records,
    })
    return {
        'schema': 1,
        'kbpack_version': ver,
        'kbpack_fingerprint': fp,
        'kbpack_fingerprint_12': fp[:12],
        'generated_at': generated_now,
        'usage': '无脚本平台每次开工从 challenges 中任选 1 道未用题，填 [BOOT|NO_RUN|<版本>|<包指纹前12位>|<code>]，按 read_proof 的 3 个锚点摘录原文前 20 字（含「；」「;」「，」时只取首个分隔符前部分），并按 skill_challenges 中对应技能的 sentence_index 摘录 SKILL.md 正文指定句前 20 字填入 <技能名>@待算="<该句前20字>"；每题与抽句一次性，本地 muse_gate.py verify 通过后作废。',
        'challenges': new_batch,
    }


def export_pack(to_dir):
    st = status()
    if st['status'] != 'READY':
        raise ValueError('知识库包未就绪（' + st['status'] + '）：' + '；'.join(st.get('reasons', [])))
    manifest = load_manifest()
    raw_dst = Path(to_dir).expanduser()
    if any(p.is_symlink() for p in (raw_dst, *raw_dst.parents)):
        raise ValueError('导出目标路径不得经过符号链接')
    dst = raw_dst.resolve()
    pack_resolved = KBPACK_DIR.resolve()
    if dst == pack_resolved or pack_resolved in dst.parents or dst in pack_resolved.parents:
        raise ValueError('导出目标不得与 os/muse/kbpack 重叠')
    dst.mkdir(parents=True, exist_ok=True)
    copied = []
    for name in list(sorted(manifest['files'])) + ['manifest.json']:
        src = inside(KBPACK_DIR / name)
        target = dst / name
        if target.is_symlink():
            raise ValueError('导出目标文件为符号链接：' + name)
        shutil.copy2(src, target)
        if sha(target.read_bytes()) != sha(src.read_bytes()):
            raise ValueError('导出回读校验失败：' + name)
        copied.append(name)
    challenges_payload = _generate_export_challenges(manifest)
    challenges_target = dst / 'challenges.json'
    if challenges_target.is_symlink():
        raise ValueError('导出目标文件为符号链接：challenges.json')
    challenges_bytes = (json.dumps(challenges_payload, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    challenges_target.write_bytes(challenges_bytes)
    if sha(challenges_target.read_bytes()) != sha(challenges_bytes):
        raise ValueError('导出回读校验失败：challenges.json')
    copied.append('challenges.json')
    return {
        'status': 'EXPORTED',
        'to': str(dst),
        'count': len(copied),
        'files': copied,
        'challenges_count': len(challenges_payload['challenges']),
        'version': manifest.get('version'),
        'fingerprint': manifest.get('fingerprint'),
        'generated_at': manifest.get('generated_at'),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('build')
    sub.add_parser('status')
    exp = sub.add_parser('export')
    exp.add_argument('--to', required=True)
    a = p.parse_args()
    if a.cmd == 'build':
        result = build()
    elif a.cmd == 'status':
        result = status()
    else:
        result = export_pack(a.to)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result.get('status') == 'DRIFT' else 0


if __name__ == '__main__':
    sys.exit(main_guard(main))
