#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。生成、校验与导出 Muse/Grok 知识库单包（12 件套 + manifest + 导出抽查题 challenges.json）。"""
import sys
sys.dont_write_bytecode = True
import argparse
import datetime as dt
import json
import random
import re
import secrets
import shutil
from pathlib import Path
from muse_common import ROOT, inside, now, read_json, sha, write_json, pack_path, export_state, export_identity, scope_book, parse_export_args, challenge_ledger_rel, all_price_paths, scoped_rules_text
from trade_common import unit_rel, price_paths
from trade_common import main_guard

KBPACK_DIR = ROOT / 'os/muse/kbpack'
CHALLENGES_STATE = ROOT / 'os/state/muse-gate/challenges.json'
USED_LEDGER_STATE = ROOT / 'os/state/muse-gate/used-challenges.json'
USED_LEDGER_REL = 'outbox/used-challenges.md'
CHALLENGE_BATCH_SIZE = 20
LOW_CHALLENGES_THRESHOLD = 5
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
    '我的系统配置.md': 'AC',
    'approved-prices.md': 'QP',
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


def collect_sources(unit='trade', purpose='inquiry', recipient='muse'):
    """收集知识库包依赖的全部源文件及其 sha256，用于 DRIFT 判定。"""
    export_identity(unit, purpose, recipient)
    rel_unit = unit_rel(unit, root=ROOT)
    src = {}
    for _, rel in RULE_SOURCES:
        p = ROOT / rel
        src[rel] = sha(inside(p).read_bytes()) if p.is_file() else 'MISSING'
    for rel in ('os/kernel/presentation.md', 'os/muse/presentation-standard.md', 'os/muse/errorbook.json', rel_unit + '/我的系统配置.md', rel_unit + '/流程卡.md', 'VERSION'):
        p = ROOT / rel
        src[rel] = sha(inside(p).read_bytes()) if p.is_file() else 'MISSING'
    for rel in DESIGN_SYSTEM_FILES:
        p = ROOT / rel
        if p.is_file():
            src[rel] = sha(inside(p).read_bytes())
    for _, sf in _skill_files():
        rel = sf.relative_to(ROOT).as_posix()
        src[rel] = sha(inside(sf).read_bytes())
    src['os/muse/errorbook.json'] = sha(json.dumps(scope_book(unit), sort_keys=True, ensure_ascii=False))
    registered_prices = price_paths(root=ROOT)
    for rel in src:
        if (ROOT / rel).resolve() in all_price_paths():
            raise ValueError('价目路径与公共规则或配置文件重叠，拒绝打包')
    if purpose == 'quote':
        price = registered_prices[unit]
        src['approved-price-source'] = sha(price.read_bytes()) if price.is_file() else 'MISSING'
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


def sample_read_proofs(manifest, pack_dir=None, count=3, exclude=(), require_rules=False, unit='trade', purpose='inquiry', recipient='muse'):
    """随机抽取读证锚点，跳过含 | / ｜ / \" / `、段首被「；」「;」「，」截断后不足 8 字的段、表格、代码块及少于 8 字的段。"""
    pack_dir = pack_path(unit, purpose, recipient) if pack_dir is None else pack_dir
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
    if require_rules:
        core = next((item for item in pool if item["file"] == "MUSE-CORE.md" and anchors_meta[item["anchor"]].get("len", 0) >= 30), None)
        if core is None:
            return []
        chosen.append(core)
        seen_files.add(core["file"])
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


def skill_sentence_hint(sentence, length=6):
    return re.sub(r'\s+', ' ', sentence).strip()[:length].strip()


def unique_skill_sentence_hint(sentence, sentences, min_len=6, max_len=20, raw_text=None):
    """从 6 字起逐字加长提示，直到没有别的句子以同样开头、且在整篇原文（空白归一后）只出现一次；
    最多加到 20 字（即引文长度）。无脚本的 Muse 按提示在原文里搜，出现多次就可能定位错句。"""
    others = [skill_sentence_prefix(c) for c in sentences if c != sentence]
    norm_raw = re.sub(r'\s+', ' ', raw_text) if raw_text else None
    hint = skill_sentence_hint(sentence, min_len)
    for n in range(min_len, max_len + 1):
        hint = skill_sentence_hint(sentence, n)
        if any(o.startswith(hint) for o in others):
            continue
        if norm_raw is not None and norm_raw.count(hint) > 1:
            continue
        return hint
    return hint


_WHEN_HEADING_RE = re.compile(r'^(#{1,6})\s+(.*)$')
_WHEN_STOP_LINE_RE = re.compile(r'^(?:[-*+]\s+)?\*{0,2}(?:什么时候不用|不用)\*{0,2}(?:[（(][^）)]*[）)])?\s*[:：]')
_WHEN_LABEL_PREFIX_RE = re.compile(r'^(?:\*{0,2}(?:什么时候用|用)\*{0,2}(?:[（(][^）)]*[）)])?\s*[:：]\s*)')


def extract_skill_when_first_sentence(raw_text):
    """提取技能 SKILL.md「什么时候用」节的首句；用于正文可抽句少于 3 句时的降级。"""
    prose = _strip_frontmatter(raw_text)
    in_section = False
    sec_level = 0
    section_lines = []
    open_fence = None
    fence_open_re = re.compile(r'^\s*(`{3,}|~{3,})(.*)$')
    fence_close_re = re.compile(r'^\s*(`{3,}|~{3,})\s*$')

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
                if in_section:
                    section_lines.append('')
                open_fence = (marker[0], len(marker))
                continue
        s = line.strip()
        hm = _WHEN_HEADING_RE.match(s)
        if hm:
            lvl = len(hm.group(1))
            title = hm.group(2).strip()
            if '什么时候用' in title:
                in_section = True
                sec_level = lvl
                section_lines = []
                continue
            if in_section:
                if lvl <= sec_level or '不用' in title:
                    break
                section_lines.append('')
            continue
        if not in_section:
            continue
        if _WHEN_STOP_LINE_RE.match(s):
            break
        if not s or s.startswith('>') or s.startswith('|') or re.fullmatch(r'[-*_]{3,}', s):
            section_lines.append('')
            continue
        lm = re.match(r'^(?:[-*+]\s+|\d{1,3}(?:\.\s+|[)）]\s*|、\s*))(.*)$', s)
        if lm:
            section_lines.append('')
            item = _WHEN_LABEL_PREFIX_RE.sub('', lm.group(1).strip()).strip()
            if item:
                section_lines.append(item)
            continue
        cleaned_line = _WHEN_LABEL_PREFIX_RE.sub('', s).strip()
        if cleaned_line:
            section_lines.append(cleaned_line)
        else:
            section_lines.append('')

    if not section_lines:
        return None
    blocks = []
    buf = []
    for sl in section_lines:
        if not sl:
            if buf:
                blocks.append(' '.join(buf))
                buf = []
        else:
            buf.append(sl)
    if buf:
        blocks.append(' '.join(buf))

    candidates = []
    for raw_block in blocks:
        para = re.sub(r'\s+', ' ', raw_block).strip()
        if not para:
            continue
        pos = 0
        for m in _SKILL_SENTENCE_END_RE.finditer(para):
            seg = para[pos:m.end()].strip()
            if seg and re.search(r'[A-Za-z0-9\u4e00-\u9fff]', seg):
                candidates.append(seg)
            pos = m.end()
        tail = para[pos:].strip()
        if tail and re.search(r'[A-Za-z0-9\u4e00-\u9fff]', tail):
            candidates.append(tail)
    for c in candidates:
        if _char_count(c) >= 8:
            return c
    return candidates[0] if candidates else None


def resolve_skill_challenge_candidates(raw_text, sc):
    """根据抽查定位目标（mode / sentence_index / hint）解析允许匹配的 SKILL.md 候选句列表。"""
    if not isinstance(sc, dict):
        return []
    sents = extract_skill_sentences(raw_text)
    if sc.get('mode') == 'when_to_use':
        when_sent = extract_skill_when_first_sentence(raw_text)
        return [when_sent] if when_sent else []
    out = []
    sidx = sc.get('sentence_index')
    if isinstance(sidx, int) and 1 <= sidx <= len(sents):
        out.append(sents[sidx - 1])
        return out
    hint = str(sc.get('hint') or '').strip()
    if hint:
        for cand in sents:
            if (skill_sentence_prefix(cand).startswith(hint) or skill_sentence_hint(cand) == hint) and cand not in out:
                out.append(cand)
    return out


def resolve_skill_challenge_sentence(raw_text, sc):
    """根据抽查定位目标（mode / sentence_index / hint）解析对应的 SKILL.md 句子。"""
    cands = resolve_skill_challenge_candidates(raw_text, sc)
    return cands[0] if cands else None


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


def _build_skill_challenge_entry(sname, raw_text, sents=None, recent_picks=None, prev_pick=None, rng=None):
    """生成单个技能抽查目标：含目标技能名与前 6 字定位提示；正文不足 3 句时降级为「什么时候用」节首句。"""
    sents = extract_skill_sentences(raw_text) if sents is None else sents
    if len(sents) < 3:
        when_sent = extract_skill_when_first_sentence(raw_text)
        if when_sent:
            sidx = sents.index(when_sent) + 1 if when_sent in sents else 1
            return {
                'skill': sname,
                'hint': unique_skill_sentence_hint(when_sent, sents, raw_text=raw_text),
                'mode': 'when_to_use',
                'sentence_index': sidx,
            }
    if not sents:
        return None
    excl = set(recent_picks or ())
    idx = sample_skill_sentence_index(sents, exclude=excl, rng=rng)
    if idx is None:
        return None
    if recent_picks is not None and len(excl) >= len(sents):
        recent_picks.clear()
        if prev_pick is not None and len(sents) >= 2:
            recent_picks.add(prev_pick)
        idx = sample_skill_sentence_index(sents, exclude=recent_picks, rng=rng) or idx
    norm_raw = re.sub(r'\s+', ' ', raw_text)
    def _hint_ok(i):
        return norm_raw.count(unique_skill_sentence_hint(sents[i - 1], sents, raw_text=raw_text)) == 1
    if not _hint_ok(idx):
        # 原文里整句重复的句子提示无法唯一定位，换一句（没有可换的才保留）
        alt = [i for i in range(1, len(sents) + 1) if i != idx and i not in (recent_picks or ()) and _hint_ok(i)]
        alt = alt or [i for i in range(1, len(sents) + 1) if i != idx and _hint_ok(i)]
        if alt:
            idx = (rng or random.SystemRandom()).choice(alt)
    if recent_picks is not None:
        recent_picks.add(idx)
    return {
        'skill': sname,
        'hint': unique_skill_sentence_hint(sents[idx - 1], sents, raw_text=raw_text),
        'sentence_index': idx,
    }


def sample_skill_challenges(skill_files=None, exclude=None):
    """为指定（或全部）已安装技能随机抽取抽查句（含目标技能名与前 6 字定位提示）。"""
    files = _skill_files() if skill_files is None else skill_files
    excl_map = exclude or {}
    rng = random.SystemRandom()
    out = {}
    for sname, sf in files:
        try:
            raw_text = sf.read_text(encoding='utf-8')
        except (OSError, UnicodeError):
            continue
        entry = _build_skill_challenge_entry(
            sname,
            raw_text,
            recent_picks=set(excl_map.get(sname, ())),
            rng=rng,
        )
        if entry is not None:
            out[sname] = entry
    return out


def render_boot_checklist(version, sample_proofs=None, sample_skill_sha12=None, sample_skill_quote=None, unit='trade', purpose='inquiry', recipient='muse'):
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
        f'版本：{version}｜包规格：12 件套（12 份知识库文件＋`manifest.json`；导出时附带一次性 `challenges.json`）\n\n'
        '> 核心原则：**开工不靠口头声称「已读」，必须按顺序核对包指纹、运行号或一次性抽查题、段落锚点读证明与技能正文 sha256，写出固定开工帧后再干活。**\n\n'
        '未贴设置：开工显式加载规矩并按抽样提交 MUSE-CORE.md 的当前段落读证，只替代设置回显；其余出门检查全部保留。有效状态仅限当前草稿，不写入长期设置。无脚本须等本地 verify 复算，未复算不称就绪。\n\n'
        '## 一、八步开工硬顺序（不可跳过、不可颠倒）\n\n'
        '1. **读入口卡与镜像新鲜度**：先读 `MUSE.md`（或 `GROKBOT.md`）、`MUSE-CORE.md`、`os/state/SYNC-STATUS.json`、`os/kernel/frontdoor.md`、`os/memory/profile.md`、`trade/流程卡.md`。镜像 `SYNC-STATUS.json` 的 `marked_at` 缺失、不可解析或超过 26 小时均视为过期，商业事实锁待核，`customer` / `pi` / `report` 一律判 FAIL。\n'
        '2. **核对知识库 12 件套包指纹（按内容漂移判断）**：核对本次明确选用的包指纹与 `manifest.json`（动态指令是否贴由主人决定，不自动改设置）（含 12 份文件：`MUSE.md`、`MUSE-CORE.md`、`trade-rules.md`、`send-gate.md`、`compliance.md`、`self-improvement.md`、`anti-laziness.md`、`skills-index.md`、`errorbook.json`、`presentation-standard.md`、`boot-checklist.md`、`我的系统配置.md`）。有脚本环境运行 `python3 os/bin/kbpack.py status`；知识库包只按内容漂移（`DRIFT`）判断，不按生成时间 26 小时过期；缺清单、状态为空或 `DRIFT` 时禁止产出 `customer` / `pi` / `report`。\n'
        '3. **运行开工门命令或领取一次性抽查题**：有脚本环境运行 `python3 os/bin/muse_gate.py start --type <类型>`（或 `engine_gate.py start --engine <引擎> --type <类型>`），获取唯一 `run_id`、一次性 `random_code`、3 个段落锚点读证目标（已跳过含 `|`/`｜`/`"`/`` ` ``、段首被 `；`/`;`/`，` 截断致不足 8 字的段、表格、代码块及少于 8 个字的段）及各技能抽查定位提示 `skill_challenges`（直接给出目标技能名与前 6 个字 `hint`，无需数「第几句」）。无脚本环境严禁伪造 `run_id` 或复用固定锚点/固定 `NO_CODE`/旧抽句：导出 `challenges.json` 内每道题均带连续题号 `seq`，开工前须先读工作副本固定台账 `outbox/used-challenges.md`（每行一个题号与日期，如 `1 | 2026-12-07`），**按题号从小到大顺序取最大已用题号之后的下一道未用题**，用后立即向 `outbox/used-challenges.md` 追加一行题号与日期；固定写 `NO_RUN` 与该题一次性 `code`（只禁止同一道题重复使用，同一技能句子可在不同题中重复出现）、按该题指定的 3 个锚点读证，态写 `态:降(无脚本)`，并在交付中标注「待本地复算」。本地 `cloud_bridge.py` / `muse_bridge.py pull` 会把 `outbox/used-challenges.md` 同步回本地已用状态；若本地 `muse_gate.py verify` 遇到已用题，将拒绝签发并给出明确重做路径（取台账中最大题号之后的下一题重新开工）；剩余可用题少于 5 道时，本地 `status` 与 `heartbeat` 会提示重新运行 `kbpack.py export` 导出新题包。任何降级对 `customer` 与 `pi` 在 `check` 阶段一律 FAIL 不出回执，只有纯无脚本降级经本地 `muse_gate.py verify --draft <草稿> --type <类型>` 复算通过才出回执。\n'
        '4. **按段落锚点精准读证**：打开包内目标文件定位到指定锚点（如 `〔K-MC-001〕`），原样摘录该段前 20 个字（若前 20 字含 `；` / `;` / `，`，只取首个分隔符之前的不含分隔符部分）填进 `读证:<锚点>="<引文>"`，禁止凭记忆默写或跨轮复用旧锚点。\n'
        '5. **加载命中技能正文并算 sha256**：先查 `skills-index.md`（仅目录）；技能正文不入知识库包，命中技能后必须读取镜像或本地 `os/skills/<技能名>/SKILL.md` 全文并计算原始字节 `sha256` 前 12 位，写入 `技能:<技能名>@<sha前12位>`。声称「按/用/调用/依据 <技能名>」却未加载 sha 判 FAIL；纯转交或建议用其他技能不触发拦截。无脚本平台已读取技能正文但无法运行脚本算 sha256 时，不要求数「第几句」：按 `gate start` 或 `challenges.json` 中 `skill_challenges` 给出的目标技能名与该句前 6 个字定位提示（`hint`），在对应 `SKILL.md` 中找到整句并摘录前 20 字填进 `技能:<技能名>@待算="<该句前20字>"`，配 `态:降(无脚本)` / `降（无脚本）`（正文可抽句少于 3 句时降级为引用该技能「什么时候用」节的首句；同一技能句子可在不同题中重复出现，不因句子少而耗尽题目，只禁止同一道题重复使用；引标题、引非指定句或不带引文一律判 FAIL），此时视为纯无脚本降级（不叠加技能降级锁），`check` 阶段仍不出回执、交付须标「待本地复算」，由本地 `muse_gate.py verify --draft <草稿> --type <类型>` 核对引文一致并复算 sha256 后才出回执，该题用后作废。无法读取技能正文时写 `技能:<技能名>@降(<原因>)` 与 `态:降(<原因>)`（全角括号 `降（…）` 同认），对 `customer` / `pi` 一律判 FAIL 不出回执，停在草稿并标「待本地复算」/「待核」。\n'
        '6. **加载个人配置**：`trade/我的系统配置.md` 生效段（知识库对应 `我的系统配置.md`）；遵守停用与同义词确认，候选不生效。把实际读取路径记入 routing 开工记录的「加载」栏，不向下面严格格式的 BOOT 帧添加新字段。配置一变就重导出到新目录、在独立版本位置新增上传，指纹候选交主人决定是否贴；不覆盖旧包，并把未完成同步写入 onboarding 断点。\n'
        '7. **逐条对照错题本与呈现标准**：核对 `errorbook.json`（特别注意 `E01`、`E02`、`E06`、`E10`、`E11`、`E12`、`E20`、`E31`、`E32`；`E02` 跳过与字母相连的代号如 `B2B`/`L2`/`CD-20`/`ISO9001`/`40HQ`/SKU 编码及 `%` 以外单位符号内嵌情形，`[source:...]` 允许写在同一表格行最后一列或紧随段落末尾）与 `presentation-standard.md`（`mermaid` 流程图后接 `1. ` / `1、` / `1）` 编号步骤或带来源「结论：」；数据表不计表头分隔行 ≤3 列×8 数据行×12 字，算字前先剥 `[source:...]` 标记、链接语法去掉、英文单词计 1 字；`customer` 类型不做表格限制）。\n'
        '8. **输出唯一格式开工帧后才干活**：开工帧只认内部说明**第一行**（第一行之后的任何行哪怕以 `读证:`/`技能:`/`错题:`/`降级:`/`态:` 开头均一律算正文，照常做 `E01`/`E02`/错题本/呈现检查；绝不放进客户正文 ` ```draft `），交付末尾附真实具象的「过程透明卡」（写明具体文件/锚点、动作、证据与未核实项；空洞卡如只写「读了什么：流程卡」不带锚点或有效信息比 < 0.5 判 WARN，连续 3 次 WARN 升 FAIL）。\n\n'
        '## 二、boot-template（开工帧唯一正本：只认交付第一行，字段仅以 ` ; ` 分隔，禁止换行、禁止未知/重复/多余段，禁止用 `|` 切分字段值）\n\n'
        '> 白名单字段仅限 `[BOOT|...]` 头、`读证:`、`技能:`、`错题:`、`态:`；除读证引文、已校验技能名/引文、已校验锚点编号与错题编号外，开工帧内其余自由文字（如 `错题` 等字段自由文字）与正文一样跑全部错题本规则（`E01`、`E02`、`E05`、`E11` 及其余正则规则）；`E02` 提取数字前会剔除已校验的技能名与锚点编号，并跳过代号与非百分号单位符号内嵌情形；无脚本判定只读取 `态` 字段的值，不在整行或其他字段搜索「降(无脚本)」。\n\n'
        '```text\n'
        '[BOOT|<运行号>|<版本>|<包指纹前12位>|<随机码>] 读证:<锚点1>="<该段前20字>" <锚点2>="<该段前20字>" <锚点3>="<该段前20字>" ; 技能:<技能名>@<sha前12位>|<技能名>@待算="<该句前20字>"|无|降(<原因>) ; 错题:<E编号列表或无> ; 态:常|降(无脚本)|降(<原因>)\n'
        '```\n\n'
        '### 开工帧示例（虚构场景，格式可直接对照）\n\n'
        '```text\n'
        f'[BOOT|a1b2c3d4e5f60718293a4b5c6d7e8f90|{version}|9f8e7d6c5b4a|a1b2c3d4] 读证:{proof_ex} ; 技能:ft-chat-reply@{sk_sha} ; 错题:E01,E02,E06,E10,E11,E12,E20,E31 ; 态:常\n'
        '```\n\n'
        '无脚本平台降级示例（`c001a2b3` 仅作字段位置示意，实际须先读 `outbox/used-challenges.md` 已用题号台账，再从随包导出的 `challenges.json` 按 `seq` 连续题号顺序取最大已用题号之后的下一道未用题，填其 `code` 与 `read_proof` 锚点，用后在 `outbox/used-challenges.md` 追加一行 `<题号> | <YYYY-MM-DD>`；技能 `@待算` 不要求数「第几句」，按该题 `skill_challenges` 给出的目标技能名与前 6 字定位提示 `hint` 在对应 `SKILL.md` 找到整句并摘录前 20 字，正文可抽句少于 3 句时降级引用该技能「什么时候用」节的首句，同一技能句子可在不同题中复用、只禁止同一题复用；`check` 不出回执，交付正文须标「待本地复算」，由本地 `python3 os/bin/muse_gate.py verify --draft <草稿路径> --type <类型>` 核对引文一致并复算通过后才出回执，每题用后作废；遇已用题按台账最大题号之后的下一题重做）：\n\n'
        '```text\n'
        f'[BOOT|NO_RUN|{version}|9f8e7d6c5b4a|c001a2b3] 读证:{proof_ex} ; 技能:ft-chat-reply@待算="{sk_quote}" ; 错题:E01,E11,E12,E20 ; 态:降(无脚本)\n'
        '```\n\n'
        '## 三、长会话重锚与交付门\n\n'
        '1. **每满 8 轮或读入大文件重锚**：门禁累计对话轮次（`check` 传 `--turn` 或写入运行状态文件 `<运行号>.state.json` 自动累计），距上次重锚达 `≥ 8` 轮未重锚直接 FAIL。必须运行 `python3 os/bin/muse_gate.py reanchor --run <运行号>`，**重锚后立即在运行状态文件作废旧随机码与旧锚点**，并换用新随机码与新抽出的 3 个锚点；`start` 生成的运行记录 `<运行号>.json` 保持不可变。\n'
        '2. **交付门与本地复算**：有脚本环境运行 `python3 os/bin/muse_gate.py check --type <类型> --draft <草稿文件> --run <运行号>`（或 `engine_gate.py check --engine <引擎> ...`），回执记录签发时的运行快照哈希与当时生效的开工码，`verify` 按回执内快照与签发时开工码核对（同一运行号先通过的回执不因后续 `check` 或重锚而失效）；无脚本环境交付标「待本地复算」交本地 `muse_gate.py verify --draft <草稿> --type <类型>` 复算签发回执。机器 `PASS` 不代表人工审查或发送授权。\n'
    )


def _pack_fingerprint(version, files_meta):
    payload = {
        'version': version,
        'files': {k: v['sha256'] for k, v in sorted(files_meta.items())},
    }
    return sha(json.dumps(payload, sort_keys=True))


def build(unit='trade', purpose='inquiry', recipient='muse'):
    src = collect_sources(unit=unit, purpose=purpose, recipient=recipient)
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
    from adapt_config import export_config
    raw_contents['我的系统配置.md'] = export_config(ROOT, unit=unit)
    raw_contents['skills-index.md'] = render_skills_index()
    raw_contents['errorbook.json'] = json.dumps(scope_book(unit), ensure_ascii=False, indent=2)
    raw_contents['presentation-standard.md'] = render_presentation_standard()

    if purpose == 'quote':
        from pre_send_check import registered_rows
        raw_price = price_paths(root=ROOT)[unit].read_text(encoding='utf-8')
        approved = list(registered_rows(raw_price))
        if not approved:
            raise ValueError('本部没有有效已批价目；报价包不导出未批或过期价格')
        headings = [line for line in raw_price.splitlines() if '型号/配置' in line and '批准状态' in line]
        raw_contents['approved-prices.md'] = '# 本部有效已批价目\n\n' + '\n'.join(headings[:1] + [str(row) for row, _ in approved]) + '\n'
    raw_contents = {name:scoped_rules_text(body,unit,purpose,recipient) for name,body in raw_contents.items()}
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
    unit=unit, purpose=purpose, recipient=recipient)
    boot_raw = ('资料范围：业务部=' + unit + '；用途=' + purpose + '；接收方=' + recipient + '。每次调用工具须显式传相同 --unit、--purpose、--recipient。\n\n' + boot_raw).replace('trade/流程卡.md', unit_rel(unit, root=ROOT) + '/流程卡.md').replace('trade/我的系统配置.md', unit_rel(unit, root=ROOT) + '/我的系统配置.md').replace('outbox/used-challenges.md', challenge_ledger_rel(unit,purpose,recipient))
    boot_raw = scoped_rules_text(boot_raw,unit,purpose,recipient)
    boot_rendered, boot_anchors, _ = _inject_md_anchors('boot-checklist.md', boot_raw)
    anchored_bytes['boot-checklist.md'] = boot_rendered.encode('utf-8')
    anchors_meta.update(boot_anchors)

    pack_dir = inside(pack_path(unit=unit, purpose=purpose, recipient=recipient))
    pack_dir.mkdir(parents=True, exist_ok=True)
    # 隐藏文件不参与包；其他旧文件移存保留，避免阻塞后续补题与重建。
    expected_names = set(anchored_bytes) | {'manifest.json'}
    archived = []
    archive_dir = None
    for existing in list(pack_dir.iterdir()):
        if existing.is_symlink():
            raise ValueError('知识库包目录禁止符号链接：' + existing.name)
        if existing.name.startswith('.'):
            continue
        if existing.name not in expected_names:
            if archive_dir is None:
                archive_dir = inside(ROOT / 'os/muse/kbpack-旧文件' / dt.datetime.now().strftime('%Y%m%dT%H%M%S%f'))
                archive_dir.mkdir(parents=True, exist_ok=False)
            saved = archive_dir / existing.name
            shutil.move(str(existing), str(saved))
            archived.append(saved.relative_to(ROOT).as_posix())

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
        'scope': export_identity(unit, purpose, recipient),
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
        'archived': archived,
    }


def load_manifest(unit='trade', purpose='inquiry', recipient='muse'):
    p = pack_path(unit=unit, purpose=purpose, recipient=recipient) / 'manifest.json'
    if not p.is_file() or p.is_symlink():
        return {}
    try:
        data = read_json(p)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def challenge_seq(item, fallback_idx=None):
    """提取抽查题连续整数题号，兼容历史无 seq 字段的旧记录。"""
    if isinstance(item, dict) and isinstance(item.get('seq'), int) and not isinstance(item.get('seq'), bool):
        return item['seq']
    cid = str((item or {}).get('challenge_id', ''))
    m = re.match(r'^C0*(\d+)-', cid)
    if m:
        return int(m.group(1))
    return fallback_idx


def _strip_frontmatter_for_ledger(raw_text):
    normalized = raw_text.replace('\r\n', '\n')
    if normalized.startswith('---\n'):
        if '\n---\n' in normalized:
            return normalized.split('\n---\n', 1)[1]
        if normalized.endswith('\n---'):
            return ''
    return normalized


def parse_used_challenges_ledger(raw_text):
    """解析 outbox/used-challenges.md 已用题号台账，每行一个题号与日期。"""
    body = _strip_frontmatter_for_ledger(raw_text)
    entries = []
    line_re = re.compile(
        r'^(?:第\s*)?(?:C0*(\d+)-[A-Za-z0-9]+|(\d+))\s*(?:号)?'
        r'(?:\s*[|｜,，;；:\s]+\s*(\d{4}-\d{2}-\d{2}(?:[T\s]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)?))'
        r'(?:\s*[|｜,，;；\s]+\s*([A-Za-z0-9_-]*))?.*$'
    )
    for lineno, raw_line in enumerate(body.splitlines(), 1):
        s = raw_line.strip()
        if not s or s.startswith(('#', '>')) or re.fullmatch(r'[-*=]{3,}', s):
            continue
        if s.startswith('|') and s.endswith('|'):
            s = s.strip('|').strip()
            if not s or re.fullmatch(r'(?:\s*:?-+:?\s*\|?)+\s*', raw_line.strip().strip('|')):
                continue
            if re.match(r'^(?:题号|编号|seq|challenge)', s, re.I):
                continue
        s = re.sub(r'^(?:[-*+•]\s+)', '', s).strip()
        if not s:
            continue
        m = line_re.match(s)
        if not m:
            raise ValueError(f'已用题号台账第 {lineno} 行格式非法（须为 <题号> | <YYYY-MM-DD>）：{raw_line[:60]}')
        seq = int(m.group(1) or m.group(2))
        if seq < 1:
            raise ValueError(f'已用题号台账第 {lineno} 行题号必须 >= 1：{seq}')
        date_str = m.group(3)
        try:
            dt.date.fromisoformat(date_str[:10])
        except ValueError as exc:
            raise ValueError(f'已用题号台账第 {lineno} 行日期非法：{date_str}') from exc
        extra = (m.group(4) or '').lower()
        fp12 = extra if re.fullmatch(r'[a-f0-9]{12}', extra) else ''
        entries.append({'seq': seq, 'date': date_str, 'fp12': fp12})
    return entries


def max_used_challenge_seq(cdata=None, unit='trade', purpose='inquiry', recipient='muse'):
    """计算已用题号最大值（综合本地 challenges.json、已同步台账与工作区台账）。"""
    max_seq = 0
    if cdata is None and (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/challenges.json').is_file():
        try:
            cdata = read_json((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/challenges.json'))
        except (OSError, ValueError):
            cdata = None
    cur_fp = ''
    if isinstance(cdata, dict):
        cur_fp = str(cdata.get('kbpack_fingerprint') or '')
        max_seq = max(max_seq, int(cdata.get('ledger_max_seq', 0) or 0))
        for idx, item in enumerate(cdata.get('challenges', []), 1):
            if item.get('used'):
                s = challenge_seq(item, idx)
                if isinstance(s, int):
                    max_seq = max(max_seq, s)
    if (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/used-challenges.json').is_file():
        try:
            ldata = read_json((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/used-challenges.json'))
            if isinstance(ldata, dict) and (not cur_fp or not ldata.get('kbpack_fingerprint') or ldata.get('kbpack_fingerprint') == cur_fp):
                for s in ldata.get('seqs', []):
                    if isinstance(s, int):
                        max_seq = max(max_seq, s)
        except (OSError, ValueError):
            pass
    local_ledger = ROOT / USED_LEDGER_REL if (unit, purpose, recipient) == ('trade', 'inquiry', 'muse') else export_state(unit, purpose, recipient) / 'used-challenges.md'
    if local_ledger.is_file() and not local_ledger.is_symlink():
        try:
            for e in parse_used_challenges_ledger(local_ledger.read_text(encoding='utf-8')):
                if not cur_fp or not e['fp12'] or e['fp12'] == cur_fp[:12]:
                    max_seq = max(max_seq, e['seq'])
        except (OSError, ValueError):
            pass
    return max_seq


def challenge_status(manifest=None, unit='trade', purpose='inquiry', recipient='muse'):
    """统计本地抽查题剩余情况；当已导出且剩余少于 5 题时给出重导出提示。"""
    manifest = load_manifest(unit=unit, purpose=purpose, recipient=recipient) if manifest is None else manifest
    if not manifest or not (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/challenges.json').is_file():
        return None
    try:
        cdata = read_json((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/challenges.json'))
    except (OSError, ValueError):
        return None
    if not isinstance(cdata, dict):
        return None
    cur_fp = str(manifest.get('fingerprint') or '')
    if cdata.get('kbpack_fingerprint') != cur_fp:
        return {
            'total': 0,
            'used': 0,
            'remaining': 0,
            'max_used_seq': 0,
            'next_seq': 1,
            'low': True,
            'hint': '当前知识库包尚未导出抽查题（剩余 0 道 < 5），请本地重新运行 python3 os/bin/kbpack.py export --to <目录> 导出新题包',
        }
    items = cdata.get('challenges', [])
    total = len(items)
    used = sum(1 for item in items if item.get('used') or item.get('claimed'))
    remaining = total - used
    max_used = max_used_challenge_seq(cdata, unit=unit, purpose=purpose, recipient=recipient)
    unused_seqs = sorted(
        s for s in (challenge_seq(it, idx) for idx, it in enumerate(items, 1) if not it.get('used') and not it.get('claimed'))
        if isinstance(s, int)
    )
    after_max = [s for s in unused_seqs if s > max_used]
    next_seq = after_max[0] if after_max else (unused_seqs[0] if unused_seqs else max_used + 1)
    low = remaining < LOW_CHALLENGES_THRESHOLD
    hint = (
        f'剩余可用抽查题仅 {remaining} 道（少于 {LOW_CHALLENGES_THRESHOLD} 道），请本地重新运行 python3 os/bin/kbpack.py export --to <目录> 导出新题包'
        if low else None
    )
    return {
        'total': total,
        'used': used,
        'remaining': remaining,
        'max_used_seq': max_used,
        'next_seq': next_seq,
        'low': low,
        'hint': hint,
    }


def sync_used_challenges_ledger(raw_text, source=USED_LEDGER_REL, unit='trade', purpose='inquiry', recipient='muse'):
    """将云端 outbox/used-challenges.md 台账同步回本地抽查题已用状态。"""
    entries = parse_used_challenges_ledger(raw_text)
    manifest = load_manifest(unit=unit, purpose=purpose, recipient=recipient)
    cur_fp = str(manifest.get('fingerprint') or '') if manifest else ''
    cur_fp12 = cur_fp[:12]
    if (unit,purpose,recipient) != ('trade','inquiry','muse'):
        if source != challenge_ledger_rel(unit,purpose,recipient) or not cur_fp12 or any(e['fp12'] != cur_fp12 for e in entries):
            raise ValueError('非默认范围台账必须使用本部用途接收方专名，逐行包含当前包指纹前12位')
    relevant = [e for e in entries if not e['fp12'] or not cur_fp12 or e['fp12'] == cur_fp12]
    seq_dates = {}
    for e in relevant:
        seq_dates[e['seq']] = e['date']
    write_json((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/used-challenges.json'), {
        'kbpack_fingerprint': cur_fp,
        'updated_at': now(),
        'source': source,
        'entries': relevant,
        'seqs': sorted(seq_dates),
    })
    newly_marked = []
    if (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/challenges.json').is_file():
        cdata = read_json((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/challenges.json'))
        if isinstance(cdata, dict) and (not cur_fp or cdata.get('kbpack_fingerprint') == cur_fp):
            for idx, item in enumerate(cdata.get('challenges', []), 1):
                s = challenge_seq(item, idx)
                if isinstance(s, int) and 'seq' not in item:
                    item['seq'] = s
                # 台账只表示「云端已领用」，不等于作废：领用题的合格稿仍须能在本地 verify 签回执，
                # 真正作废（used）只在本地签发回执时由 muse_gate 消费写入。
                if s in seq_dates and not item.get('used') and not item.get('claimed'):
                    item['claimed'] = True
                    item['claimed_at'] = seq_dates[s]
                    item['claimed_via'] = source
                    newly_marked.append(s)
            cdata['ledger_max_seq'] = max(int(cdata.get('ledger_max_seq', 0) or 0), max(seq_dates, default=0))
            cdata['updated_at'] = now()
            write_json((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/challenges.json'), cdata)
    ch_st = challenge_status(manifest, unit=unit, purpose=purpose, recipient=recipient) if manifest else None
    out = {
        'synced_seqs': sorted(seq_dates),
        'newly_marked': sorted(newly_marked),
        'max_seq': max(seq_dates, default=0),
    }
    if ch_st is not None:
        out['challenges'] = ch_st
        if ch_st.get('low'):
            out['reexport_hint'] = ch_st['hint']
    return out


def status(unit='trade', purpose='inquiry', recipient='muse'):
    if pack_path(unit=unit, purpose=purpose, recipient=recipient).is_symlink():
        return {'status': 'DRIFT', 'reasons': ['kbpack 目录为符号链接']}
    manifest = load_manifest(unit=unit, purpose=purpose, recipient=recipient)
    if not manifest or not isinstance(manifest.get('files'), dict) or not isinstance(manifest.get('anchors'), dict) or not manifest.get('files') or not manifest.get('anchors'):
        return {'status': 'DRIFT', 'reasons': ['缺少或损坏 os/muse/kbpack/manifest.json']}

    reasons = []
    if manifest.get('scope', {'unit':'trade','purpose':'inquiry','recipient':'muse'}) != export_identity(unit, purpose, recipient):
        reasons.append('包业务部、用途或接收方不一致')
    files_meta = manifest.get('files', {})
    anchors_meta = manifest.get('anchors', {})
    expected_names = set(files_meta) | {'manifest.json'}
    if pack_path(unit=unit, purpose=purpose, recipient=recipient).exists():
        for entry in sorted(pack_path(unit=unit, purpose=purpose, recipient=recipient).iterdir()):
            if entry.is_symlink():
                reasons.append('包内存在符号链接：' + entry.name)
            elif entry.name.startswith('.'):
                continue
            elif entry.is_file() and entry.name not in expected_names:
                reasons.append('包内存在未登记文件：' + entry.name)
            elif entry.is_dir():
                reasons.append('包内存在未登记目录：' + entry.name)
    else:
        reasons.append('缺少 os/muse/kbpack 目录')

    actual_anchors_by_file = {}
    for name, info in sorted(files_meta.items()):
        p = pack_path(unit=unit, purpose=purpose, recipient=recipient) / name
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

    current_sources = collect_sources(unit=unit, purpose=purpose, recipient=recipient)
    recorded_sources = manifest.get('sources', {})
    if 'MISSING' in current_sources.values():
        missing = sorted(k for k, v in current_sources.items() if v == 'MISSING')
        reasons.append('源文件缺失：' + ', '.join(missing))
    if current_sources != recorded_sources:
        changed = sorted(k for k in set(current_sources) | set(recorded_sources)
                         if current_sources.get(k) != recorded_sources.get(k))
        reasons.append('源文件变化：' + ', '.join(changed[:10]))

    # 知识库包只按内容漂移判断，不按生成时间 26 小时过期。
    out = {
        'status': 'DRIFT' if reasons else 'READY',
        'reasons': reasons,
        'version': manifest.get('version'),
        'generated_at': manifest.get('generated_at'),
        'fingerprint': manifest.get('fingerprint'),
        'fresh': not reasons,
        'expired': False,
    }
    ch_st = challenge_status(manifest, unit=unit, purpose=purpose, recipient=recipient)
    if ch_st is not None:
        out['challenges'] = ch_st
        if ch_st.get('low'):
            out['reexport_hint'] = ch_st['hint']
    return out


def _historic_max_seq(existing_state, unit='trade', purpose='inquiry', recipient='muse'):
    """跨指纹的历史最大题号：旧题包、已同步台账、工作区台账（不看指纹）。"""
    m = 0
    if isinstance(existing_state, dict):
        m = max(m, int(existing_state.get('ledger_max_seq', 0) or 0))
        for idx, item in enumerate(existing_state.get('challenges', []) or [], 1):
            s = challenge_seq(item, idx)
            if isinstance(s, int):
                m = max(m, s)
    if (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/used-challenges.json').is_file():
        try:
            ldata = read_json((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/used-challenges.json'))
            for s in (ldata.get('seqs', []) if isinstance(ldata, dict) else []):
                if isinstance(s, int):
                    m = max(m, s)
        except (OSError, ValueError):
            pass
    local_ledger = ROOT / USED_LEDGER_REL if (unit, purpose, recipient) == ('trade', 'inquiry', 'muse') else export_state(unit, purpose, recipient) / 'used-challenges.md'
    if local_ledger.is_file() and not local_ledger.is_symlink():
        try:
            for e in parse_used_challenges_ledger(local_ledger.read_text(encoding='utf-8')):
                m = max(m, e['seq'])
        except (OSError, ValueError):
            pass
    return m


def _generate_export_challenges(manifest, batch_size=CHALLENGE_BATCH_SIZE, unit='trade', purpose='inquiry', recipient='muse'):
    fp = manifest.get('fingerprint', '')
    ver = manifest.get('version', '')
    generated_now = now()
    existing_state = read_json((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/challenges.json'), default={})
    if isinstance(existing_state, dict) and existing_state.get('kbpack_fingerprint') == fp:
        all_records = list(existing_state.get('challenges', []))
        ledger_max_seq = int(existing_state.get('ledger_max_seq', 0) or 0)
        consumed_skill_sentences = {
            k: list(v) for k, v in (existing_state.get('consumed_skill_sentences') or {}).items()
            if isinstance(v, list)
        }
    else:
        # 换了知识库包指纹：题号不归零，接着历史最大题号往后编（全局单调），
        # 否则云端旧台账里不带指纹的「1 | 日期」会误命中新包同号题。
        all_records = []
        ledger_max_seq = _historic_max_seq(existing_state, unit=unit, purpose=purpose, recipient=recipient)
        consumed_skill_sentences = {}
    used_codes = {str(item.get('code', '')) for item in all_records}
    for idx, item in enumerate(all_records, 1):
        if 'seq' not in item:
            item['seq'] = challenge_seq(item, idx)
    max_existing_seq = max((challenge_seq(item, idx) or 0 for idx, item in enumerate(all_records, 1)), default=0)
    next_idx = max(max_existing_seq, ledger_max_seq) + 1
    skill_files = _skill_files()
    skill_raw_map = {sname: sf.read_text(encoding='utf-8') for sname, sf in skill_files}
    skill_sents_map = {
        sname: extract_skill_sentences(raw_text)
        for sname, raw_text in skill_raw_map.items()
    }
    rng = random.SystemRandom()
    recent_skill_picks = {sname: set() for sname, _ in skill_files}
    prev_skill_pick = {}
    for rec in all_records:
        for sname, sc in (rec.get('skill_challenges') or {}).items():
            if isinstance(sc, dict) and isinstance(sc.get('sentence_index'), int):
                recent_skill_picks.setdefault(sname, set()).add(sc['sentence_index'])
                prev_skill_pick[sname] = sc['sentence_index']
    new_batch = []
    for _ in range(batch_size):
        proofs = sample_read_proofs(manifest, pack_dir=None, count=3, require_rules=True, unit=unit, purpose=purpose, recipient=recipient)
        if len(proofs) < 3:
            raise ValueError('知识库包可用抽查段落不足 3 个，无法生成 challenges.json')
        skill_challenges = {}
        for sname, _ in skill_files:
            entry = _build_skill_challenge_entry(
                sname,
                skill_raw_map[sname],
                sents=skill_sents_map.get(sname, []),
                recent_picks=recent_skill_picks.setdefault(sname, set()),
                prev_pick=prev_skill_pick.get(sname),
                rng=rng,
            )
            if entry is not None:
                prev_skill_pick[sname] = entry['sentence_index']
                skill_challenges[sname] = entry
        code = secrets.token_hex(4)
        while code in used_codes:
            code = secrets.token_hex(4)
        used_codes.add(code)
        seq_num = next_idx
        cid = f'C{seq_num:03d}-{code[:4]}'
        next_idx += 1
        rec = {
            'seq': seq_num,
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
            'seq': seq_num,
            'challenge_id': cid,
            'code': code,
            'read_proof': proofs,
            'skill_challenges': skill_challenges,
        })
    write_json((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate/challenges.json'), {
        'schema': 1,
        'scope': export_identity(unit, purpose, recipient),
        'kbpack_version': ver,
        'kbpack_fingerprint': fp,
        'updated_at': generated_now,
        'ledger_max_seq': ledger_max_seq,
        'consumed_skill_sentences': consumed_skill_sentences,
        'challenges': all_records,
    })
    return {
        'schema': 1,
        'scope': export_identity(unit, purpose, recipient),
        'kbpack_version': ver,
        'kbpack_fingerprint': fp,
        'kbpack_fingerprint_12': fp[:12],
        'generated_at': generated_now,
        'seq_start': new_batch[0]['seq'] if new_batch else 0,
        'seq_end': new_batch[-1]['seq'] if new_batch else 0,
        'usage': ('非默认范围每行必须第三列记录当前包指纹前12位；台账文件：' + challenge_ledger_rel(unit,purpose,recipient) + '。无脚本平台每次开工前先读 ' + challenge_ledger_rel(unit,purpose,recipient) + '（每行一个题号与日期，如 1 | 2026-12-07），按 seq 连续题号顺序取最大已用题号之后的下一道未用题，用后立即追加到 outbox/used-challenges.md；填 [BOOT|NO_RUN|<版本>|<包指纹前12位>|<code>]，按 read_proof 的 3 个锚点摘录原文前 20 字（含「；」「;」「，」时只取首个分隔符前部分），并按 skill_challenges 给出的目标技能名与前 6 字定位提示 hint 在对应 SKILL.md 找到整句（不要求数「第几句」；正文可抽句少于 3 句时降级引用该技能「什么时候用」节的首句；同一技能句子可在不同题中复用，只禁止同一道题重复使用）摘录前 20 字填入 <技能名>@待算="<该句前20字>"；每题一次性，本地 muse_gate.py verify 通过后作废。'),
        'challenges': new_batch,
    }


def export_pack(to_dir, unit='trade', purpose='inquiry', recipient='muse'):
    st = status(unit=unit, purpose=purpose, recipient=recipient)
    if st['status'] != 'READY':
        raise ValueError('知识库包未就绪（' + st['status'] + '）：' + '；'.join(st.get('reasons', [])))
    manifest = load_manifest(unit=unit, purpose=purpose, recipient=recipient)
    raw_dst = Path(to_dir).expanduser()
    if any(p.is_symlink() for p in (raw_dst, *raw_dst.parents)):
        raise ValueError('导出目标路径不得经过符号链接')
    dst = raw_dst.resolve()
    pack_resolved = pack_path(unit=unit, purpose=purpose, recipient=recipient).resolve()
    if dst == pack_resolved or pack_resolved in dst.parents or dst in pack_resolved.parents:
        raise ValueError('导出目标不得与 os/muse/kbpack 重叠')
    archived = []
    if dst.exists() and any(dst.iterdir()):
        identity = export_identity(unit, purpose, recipient)
        default_identity = {'unit': 'trade', 'purpose': 'inquiry', 'recipient': 'muse'}
        if identity != default_identity:
            raise ValueError('导出目录含未知文件或不是默认范围；不同业务部、用途或接收方不可混装旧文件')
        try:
            previous = json.loads((dst / 'manifest.json').read_text(encoding='utf-8'))
        except (OSError, ValueError) as exc:
            raise ValueError('重导出须有可核对范围的 manifest.json，原目录已保留') from exc
        # 0.3.2 只支持默认范围，旧 manifest 未写 scope。
        if not isinstance(previous, dict) or previous.get('scope', default_identity) != identity:
            raise ValueError('导出目录 manifest 的资料范围不同，原目录已保留')
        previous_files = previous.get('files', {})
        if not isinstance(previous_files, (dict, list)) or not all(isinstance(name, str) for name in previous_files):
            raise ValueError('导出目录 manifest 的 files 格式异常，原目录已保留')
        known_names = set(manifest['files']) | set(previous_files) | {'manifest.json', 'challenges.json'}
        existing = [p for p in dst.iterdir() if not p.name.startswith('.')]
        if any(p.is_symlink() or not p.is_file() or p.name not in known_names for p in existing):
            raise ValueError('导出目录含未知文件，原目录已保留')
        current_names = set(manifest['files']) | {'manifest.json', 'challenges.json'}
        obsolete = [p for p in existing if p.name not in current_names]
        if obsolete:
            archive_dir = dst / ('.kbpack-previous-' + dt.datetime.now().strftime('%Y%m%dT%H%M%S%f'))
            archive_dir.mkdir(exist_ok=False)
            for old in obsolete:
                saved = archive_dir / old.name
                old.rename(saved)
                archived.append(str(saved))
    dst.mkdir(parents=True, exist_ok=True)
    copied = []
    for name in list(sorted(manifest['files'])) + ['manifest.json']:
        src = inside(pack_path(unit=unit, purpose=purpose, recipient=recipient) / name)
        target = dst / name
        if target.is_symlink():
            raise ValueError('导出目标文件为符号链接：' + name)
        shutil.copy2(src, target)
        if sha(target.read_bytes()) != sha(src.read_bytes()):
            raise ValueError('导出回读校验失败：' + name)
        copied.append(name)
    challenges_payload = _generate_export_challenges(manifest, unit=unit, purpose=purpose, recipient=recipient)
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
        'archived': archived,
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
    for parser in sub.choices.values():
        parser.add_argument('--unit', default=None)
        parser.add_argument('--purpose', choices=['inquiry', 'quote'], default='inquiry')
        parser.add_argument('--recipient', default='muse')
    a = parse_export_args(p, write=lambda a: a.cmd != "status")
    if a.cmd == 'build':
        result = build(unit=a.unit, purpose=a.purpose, recipient=a.recipient)
    elif a.cmd == 'status':
        result = status(unit=a.unit, purpose=a.purpose, recipient=a.recipient)
    else:
        result = export_pack(a.to, unit=a.unit, purpose=a.purpose, recipient=a.recipient)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result.get('status') == 'DRIFT' else 0


if __name__ == '__main__':
    sys.exit(main_guard(main))
