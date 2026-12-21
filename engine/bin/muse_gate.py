#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。可复算的交付检查；规则匹配不是事实验证或发送授权。"""
import sys
sys.dont_write_bytecode = True
import argparse
import json
import re
import secrets
import uuid
from muse_common import *
import engine_setup
import kbpack

ENGINE = 'muse'


def setup_status(unit='trade', purpose='inquiry', recipient='muse'):
    if ENGINE not in ('muse', 'grok'):
        out = {'status': 'READY', 'hint': '本地脚本能力仍须实测'}
    else:
        engine_setup.configure(ENGINE)
        out = engine_setup.status(unit=unit, purpose=purpose, recipient=recipient)
    if _kbpack_active(unit=unit, purpose=purpose, recipient=recipient):
        ch_st = kbpack.challenge_status(unit=unit, purpose=purpose, recipient=recipient)
        if ch_st is not None:
            out = dict(out, challenges=ch_st)
            if ch_st.get('low'):
                out['reexport_hint'] = ch_st['hint']
    return out


from trade_common import main_guard

TYPES = ('customer', 'report', 'research', 'pi', 'system', 'review', 'heartbeat')
STRICT_KBPACK_TYPES = ('customer', 'pi', 'report')
BASE = STATE / 'muse-gate'

COURTESY_PATTERNS = (
    r'(?i)hope this (?:email|message) finds you well',
    r'(?i)thank you for your (?:email|message|inquiry|patience|understanding|time|support|kind reply)',
    r'(?i)thanks? for (?:reaching out|contacting us|your patience|your time|getting back)',
    r'(?i)(?:we )?look(?:ing)? forward to (?:hearing from you|your (?:kind )?reply|working with you|cooperating with you)',
    r'(?i)please (?:do not|don\'t) hesitate to contact (?:us|me)',
    r'(?i)if you have any (?:further )?questions,?\s*(?:please )?(?:feel free to )?(?:let me know|contact us)',
    r'(?i)(?:best|warm|kind) regards|sincerely|yours faithfully|have a (?:great|nice|good) day',
    r'(?i)just following up on this|gentle reminder|at your earliest convenience',
    r'(?i)we are (?:pleased|delighted) to|it is our pleasure to|dear sir(?:/madam)?|to whom it may concern',
    r'收到您的来信非常高兴|感谢您的来信|感谢您的咨询|感谢您的支持与信任|感谢您的理解与配合|谢谢您的关注|非常感谢您的宝贵时间',
    r'如有任何问题请随时联系|有任何疑问欢迎随时沟通|期待您的回复|期待与您的合作|期待早日收到您的好消息|祝商祺|顺祝商祺|祝好|祝工作顺利|祝生意兴隆',
    r'综上所述|总而言之|总的来说|值得注意的是|需要指出的是|毫无疑问|不言而喻|众所周知|由此可见',
    r'好的，没问题|我已经收到您的要求|很高兴为您服务|非常乐意为您提供帮助|以下是为您整理的|请查收以下内容|供您参考',
    r'我们会一如既往地为您提供优质服务|竭诚为您服务|保持密切沟通',
)


def _kbpack_manifest_path(unit='trade', purpose='inquiry', recipient='muse'):
    return pack_path(unit=unit, purpose=purpose, recipient=recipient) / 'manifest.json'


def _kbpack_active(unit='trade', purpose='inquiry', recipient='muse'):
    return _kbpack_manifest_path(unit=unit, purpose=purpose, recipient=recipient).is_file()


def _kbpack_state(unit='trade', purpose='inquiry', recipient='muse'):
    if not _kbpack_active(unit=unit, purpose=purpose, recipient=recipient):
        return None, None
    return kbpack.load_manifest(unit=unit, purpose=purpose, recipient=recipient), kbpack.status(unit=unit, purpose=purpose, recipient=recipient)


def _strip_frontmatter(body):
    if body.startswith('---\n'):
        if '\n---\n' in body:
            return body.split('\n---\n', 1)[1]
        if body.endswith('\n---'):
            return ''
    return body


def _parse_boot_line(boot_line):
    """解析交付首行开工帧，返回 (解析字典, 错误列表)。"""
    if not boot_line:
        return None, ['BOOT_FRAME_MISSING:交付首行缺少开工帧']
    if '\n' in boot_line or '\r' in boot_line:
        return None, ['BOOT_FRAME_INVALID:开工帧只认交付第一行']
    m = re.match(r'^\[BOOT\|([^|\]]+)\|([^|\]]+)\|([^|\]]+)\|([^|\]]+)\]\s*(.+)$', boot_line)
    if not m:
        return None, ['BOOT_FRAME_INVALID:开工帧格式错误']
    b_rid, b_ver, b_fp12, b_code, rest = m.groups()
    errs = []
    if '[BOOT|' in rest:
        errs.append('BOOT_FRAME_INVALID:开工帧存在多余 BOOT 头')
    segments = _split_outside_quotes(rest, sep=' ; ', keep_empty=True)
    fields = {}
    dup_fields = set()
    for seg in segments:
        if not seg:
            errs.append('BOOT_FRAME_INVALID:开工帧存在空字段或多余分隔符')
            continue
        fm = re.match(r'^(读证|技能|错题|态)[:：](.*)$', seg)
        if not fm:
            errs.append('BOOT_FRAME_INVALID:开工帧存在未知字段或多余段:' + seg[:40])
            continue
        fname, fval = fm.group(1), fm.group(2)
        if fname in fields:
            dup_fields.add(fname)
            errs.append('BOOT_FRAME_INVALID:开工帧存在重复字段:' + fname)
            continue
        fields[fname] = fval
    if any(k not in fields for k in ('读证', '技能', '错题', '态')):
        errs.append('BOOT_FRAME_INVALID:开工帧缺少读证/技能/错题/态字段')
    return {
        'run_id': b_rid,
        'version': b_ver,
        'fp12': b_fp12,
        'code': b_code,
        'rest': rest,
        'segments': segments,
        'fields': fields,
        'dup_fields': dup_fields,
    }, errs


def _split_boot_and_body(prose):
    lines = prose.splitlines()
    if lines and lines[0].strip().startswith('[BOOT|'):
        return lines[0].strip(), '\n'.join(lines[1:])
    return None, prose


def _split_outside_quotes(text_val, sep=None, sep_chars=(';', '；', '\n'), keep_empty=False):
    parts = []
    buf = []
    in_quotes = False
    escaped = False
    i = 0
    n = len(text_val)
    while i < n:
        ch = text_val[i]
        if escaped:
            buf.append(ch)
            escaped = False
            i += 1
        elif ch == '\\' and in_quotes:
            buf.append(ch)
            escaped = True
            i += 1
        elif ch == '"':
            in_quotes = not in_quotes
            buf.append(ch)
            i += 1
        elif not in_quotes and ((sep is not None and text_val.startswith(sep, i)) or (sep is None and ch in sep_chars)):
            part = ''.join(buf).strip()
            if part or keep_empty:
                parts.append(part)
            buf = []
            i += len(sep) if sep is not None else 1
        else:
            buf.append(ch)
            i += 1
    tail = ''.join(buf).strip()
    if tail or keep_empty:
        parts.append(tail)
    return parts


def _split_boot_fields(text_val):
    return _split_outside_quotes(text_val, sep=' ; ', keep_empty=False)


def _parse_read_proofs(proof_body):
    """按锚点边界拆段：每段形如 〔K-..〕="引文"。引文取第一个 =\" 之后到段末最后一个 \" 之前，
    支持反斜杠转义，也容忍引文中夹带未转义的双引号。"""
    matches = []
    chunks = [c.strip() for c in re.split(r'\s*(?=〔K-[A-Z0-9]+-\d+〕=)', proof_body) if c.strip()]
    for chunk in chunks:
        cm = re.match(r'^(〔K-[A-Z0-9]+-\d+〕)="(.*)"\s*$', chunk, re.S)
        if not cm:
            continue
        quote = re.sub(r'\\(["\'\\])', r'\1', cm.group(2))
        matches.append((cm.group(1), quote))
    return matches


def _installed_skills():
    skills_dir = ROOT / 'os/skills'
    if not skills_dir.is_dir():
        return set()
    return {
        d.name for d in skills_dir.iterdir()
        if d.is_dir() and not d.is_symlink() and (d / 'SKILL.md').is_file()
    }


def _sample_read_proofs(manifest, count=3, exclude=(), unit='trade', purpose='inquiry', recipient='muse'):
    return kbpack.sample_read_proofs(manifest, pack_dir=pack_path(unit=unit, purpose=purpose, recipient=recipient), count=count, exclude=exclude,
                                     require_rules=setup_status(unit=unit, purpose=purpose, recipient=recipient)["status"] != "READY", unit=unit, purpose=purpose, recipient=recipient)


def _is_expired(sync=None, kb_st=None, unit='trade', purpose='inquiry', recipient='muse'):
    sync = sync_status(unit=unit, purpose=purpose, recipient=recipient) if sync is None else sync
    # 镜像缺 marked_at 或超 26 小时即视为过期；知识库包只按内容漂移判断，不按时间过期。
    return not sync.get('fresh')


def context(unit='trade', purpose='inquiry', recipient='muse'):
    sync = sync_status(unit=unit, purpose=purpose, recipient=recipient)
    if _kbpack_active(unit=unit, purpose=purpose, recipient=recipient):
        kb_st = kbpack.status(unit=unit, purpose=purpose, recipient=recipient)
        if not isinstance(kb_st, dict) or not kb_st.get('status'):
            kb_st = {'status': 'DRIFT', 'reasons': ['知识库包状态为空']}
    else:
        kb_st = None
    expired = _is_expired(sync, kb_st, unit=unit, purpose=purpose, recipient=recipient)
    return {
        'scope': export_identity(unit, purpose, recipient),
        'setup': setup_status(unit=unit, purpose=purpose, recipient=recipient)['status'],
        'fresh': bool(sync['fresh']),
        'expired': expired,
        'kbpack': kb_st,
        'backlog': backlog(unit=unit)['blocked'],
        'main': text(unit_state_dir(unit, root=ROOT) / '主表.md'),
    }


def _cell_display_len(cell):
    s = re.sub(r'\[source:[^\]]*\]', '', cell)
    s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)
    tokens = re.findall(r'[A-Za-z0-9]+(?:[-_./][A-Za-z0-9]+)*|[^\sA-Za-z0-9]', s)
    return len(tokens)


def check_presentation(prose_body, kind='report'):
    failures = []

    def fail(code):
        if code not in failures:
            failures.append(code)

    lines = prose_body.splitlines()
    # 1. Markdown 表格检查（customer 类型不做表格限制；行数不计表头与分隔行）
    if kind != 'customer':
        i = 0
        in_fence = False
        sep_re = re.compile(r'^\s*\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$')
        while i < len(lines):
            stripped = lines[i].strip()
            if stripped.startswith('```'):
                in_fence = not in_fence
                i += 1
                continue
            if not in_fence and i + 1 < len(lines) and '|' in lines[i] and sep_re.match(lines[i + 1]):
                header_line = lines[i]
                data_lines = []
                j = i + 2
                while j < len(lines) and '|' in lines[j] and lines[j].strip() and not lines[j].strip().startswith('```'):
                    data_lines.append(lines[j])
                    j += 1

                def _parse_row(r):
                    raw = r.strip()
                    if raw.startswith('|'):
                        raw = raw[1:]
                    if raw.endswith('|'):
                        raw = raw[:-1]
                    return [c.strip() for c in raw.split('|')]

                header_cells = _parse_row(header_line)
                parsed_data = [_parse_row(r) for r in data_lines]
                all_rows = [header_cells] + parsed_data
                cols = max((len(r) for r in all_rows), default=0)
                rows_count = len(parsed_data)
                max_cell = max((_cell_display_len(c) for r in all_rows for c in r), default=0)
                if cols > 3 or rows_count > 8 or max_cell > 12:
                    fail(
                        f'PRESENTATION_TABLE_LIMIT:表格超限(列数={cols}≤3,数据行={rows_count}≤8,单元格={max_cell}≤12字)，请改行组'
                    )
                i = j
                continue
            i += 1

    # 2. 图片/数据图表后第一行须以「结论：」开头并含「来源」；流程图（含 mermaid）后允许接编号步骤
    i = 0
    in_plain_fence = False
    mermaid_fence_re = re.compile(r'^\s*```mermaid\b', re.I)
    chart_fence_re = re.compile(r'^\s*```(?:chart|echarts|vega|svg)\b', re.I)
    img_re = re.compile(r'!\[[^\]]*\]\([^)]+\)|<img\b[^>]*>', re.I)
    while i < len(lines):
        stripped = lines[i].strip()
        end_idx = None
        is_flowchart = False
        if mermaid_fence_re.match(stripped):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith('```'):
                j += 1
            end_idx = j if j < len(lines) else len(lines) - 1
            is_flowchart = True
        elif chart_fence_re.match(stripped):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith('```'):
                j += 1
            end_idx = j if j < len(lines) else len(lines) - 1
        elif stripped.startswith('```'):
            in_plain_fence = not in_plain_fence
            i += 1
            continue
        elif not in_plain_fence:
            if re.search(r'<svg\b', stripped, re.I):
                j = i
                while j < len(lines) and '</svg>' not in lines[j].lower():
                    j += 1
                end_idx = j if j < len(lines) else len(lines) - 1
            elif img_re.search(stripped):
                end_idx = i
        if end_idx is not None:
            k = end_idx + 1
            while k < len(lines) and not lines[k].strip():
                k += 1
            next_line = lines[k].strip() if k < len(lines) else ''
            cleaned_next = re.sub(r'^[\s>*`#]+', '', next_line).strip()
            has_conclusion = cleaned_next.startswith(('结论：', '结论:')) and '来源' in next_line
            has_numbered_steps = bool(re.match(r'^(?:\d+\.\s+\S|\d+[、)）]\s*\S)', next_line))
            if is_flowchart:
                if not (has_numbered_steps or has_conclusion):
                    fail('PRESENTATION_CHART_CONCLUSION:流程图(mermaid)后须紧接编号步骤或带来源「结论：」行')
            else:
                if not has_conclusion:
                    fail('PRESENTATION_CHART_CONCLUSION:图片/图表后第一行须以「结论：」开头并含「来源」')
            i = end_idx + 1
            continue
        i += 1

    # 3. 正文出现「见附件 / 详见附件 / 详见链接 / 详见文件」而正文字数少于附件说明时 FAIL
    substantive_lines = _substantive_lines(lines)
    substantive = '\n'.join(substantive_lines)
    stub_pat = r'见附件|详见附件|详见链接|详见文件|见上方文件|其余内容见链接'
    if re.search(stub_pat, substantive):
        attach_segments = []
        main_segments = []
        for line in substantive_lines:
            s = line.strip()
            if not s:
                continue
            if re.match(r'^(?:附件说明|链接说明|附件|链接)\s*[:：]', s):
                attach_segments.append(s)
            elif re.search(stub_pat, s):
                m_note = re.search(r'(?:附件说明|链接说明)\s*[:：].*$', s)
                pat_attach = r'(?:具体|详细|完整|其余|报告|内容)?(?:请)?(?:' + stub_pat + r')[^。！？；\n]*[。！？；]?'
                if m_note:
                    before_note = s[:m_note.start()]
                    attach_segments.append(m_note.group(0))
                    cleaned_before = re.sub(pat_attach, '', before_note)
                    attach_segments.append(s[len(cleaned_before):m_note.start()])
                    if cleaned_before.strip():
                        main_segments.append(cleaned_before)
                else:
                    for am in re.finditer(pat_attach, s):
                        attach_segments.append(am.group(0))
                    cleaned_line = re.sub(pat_attach, '', s)
                    if cleaned_line.strip():
                        main_segments.append(cleaned_line)
            else:
                main_segments.append(s)
        main_chars = len(re.sub(r'\s+', '', ''.join(main_segments)))
        attach_chars = len(re.sub(r'\s+', '', ''.join(attach_segments)))
        if main_chars == 0 or main_chars < attach_chars:
            fail(f'PRESENTATION_ATTACHMENT_STUB:正文({main_chars}字)少于附件说明({attach_chars}字)且含见附件/详见链接')

    return failures


def _substantive_lines(lines):
    out = []
    for line in lines:
        if re.match(r'^\s*(?:#+\s*)?过程透明卡\s*$', line):
            break
        out.append(line)
    return out


def effective_info_ratio(prose_body):
    substantive = '\n'.join(_substantive_lines(prose_body.splitlines()))
    target = substantive if re.sub(r'[\s\W_]+', '', substantive.lower()) else prose_body
    total_chars = len(re.sub(r'[\s\W_]+', '', target.lower()))
    if total_chars == 0:
        return 0.0
    stripped = target
    for pat in COURTESY_PATTERNS:
        stripped = re.sub(pat, '', stripped)
    seen = set()
    eff_chars = 0
    for clause in re.split(r'[\n。！？!?；;，,|]+', stripped):
        norm = re.sub(r'[\s\W_]+', '', clause.lower())
        if not norm:
            continue
        collapsed = re.sub(r'(.{3,}?)\1+', r'\1', norm)
        if len(collapsed) >= 4 and collapsed in seen:
            continue
        seen.add(collapsed)
        eff_chars += len(collapsed)
    return min(1.0, eff_chars / total_chars)


def _hollow_transparency_card(prose_body, kb_active=False):
    m = re.search(r'(?:^|\n)(?:#+\s*)?过程透明卡\s*\n(.*)$', prose_body, re.S)
    if not m:
        return []
    card = m.group(1)
    fields = {}
    for line in card.splitlines():
        fm = re.match(r'^\s*[-*•]?\s*(读了什么|做了什么|证据|未核实项)\s*[:：]\s*(.*)$', line)
        if fm:
            fields[fm.group(1)] = fm.group(2).strip()
    reasons = []
    read_val = fields.get('读了什么', '')
    did_val = fields.get('做了什么', '')
    ev_val = fields.get('证据', '')
    unv_val = fields.get('未核实项', '')

    hollow_read_re = re.compile(r'^(?:流程卡|相关文件|相关资料|规则|文档|资料|客户卡|无|暂无|待核)?$')
    if hollow_read_re.match(read_val):
        reasons.append('读了什么为空或泛词')
    elif kb_active and not re.search(r'〔K-[A-Z0-9]+-\d+〕', read_val):
        reasons.append('读了什么未带段落锚点')

    if re.match(r'^(?:起草|核对|处理|回复|分析|按流程|按规范处理|暂无|无)?$', did_val):
        reasons.append('做了什么为空话')

    if re.match(r'^(?:暂无|无|N/A|待核|待补)?$', ev_val, re.I):
        reasons.append('证据为空或空话')

    if not unv_val or re.match(r'^暂无$', unv_val):
        reasons.append('未核实项为空或暂无')

    return reasons


def _check_skill_claims(prose_body, boot_skills):
    failures = []
    installed = _installed_skills()
    if not installed:
        return failures
    skip_re = re.compile(
        r'(?:建议|可|请|需|将|待|转交|转|交由|交给|移交|改用|不用|未用|未使用|无需|未触发|不走|排除|不启用|不要用|勿用)'
        r'(?:使用|调用|按|用)?\s*[`「"\']?([a-zA-Z0-9_-]+)[`」"\']?'
    )
    claim_re = re.compile(
        r'(?<![不未勿请可建议转改交])(?:已)?(?:按|用|使用|调用|依据|执行|遵循|参照)\s*[`「"\']?([a-zA-Z0-9_-]+)[`」"\']?'
    )
    for line in prose_body.splitlines():
        cleaned = skip_re.sub('', line)
        for m in claim_re.finditer(cleaned):
            skill = m.group(1)
            if skill in installed and skill not in boot_skills:
                code = '只列名未加载:' + skill
                if code not in failures:
                    failures.append(code)
    return failures


def _e01_triggered(prose_body):
    cust_sent_re = re.compile(
        r'(?:客户|买家|对方|买方|供应商|客人)(?:称|表示|说|回复|确认)?(?:已|已经)(?:发送|发来|发给|发出|寄出|提交)[^。！？；\n]*'
        r'|(?:收到|接到|看到)(?:客户|买家|对方|买方)(?:已|已经)?(?:发送|发来|发给|发出)[^。！？；\n]*'
    )
    neg_sent_re = re.compile(r'(?:不|未|勿|禁止|严禁|不得|不要|不可|尚未|绝不)(?:得|能|会|要|许)?(?:代发|发送|发给|发出)')
    our_sent_re = re.compile(
        r'代发|替(?:主人|您|你)?发(?:送|出)?|(?:我方?|本系统|AI)?(?:已|已经)(?:发送|发给|发出|代发)|(?<![A-Za-z])(?:I|we)\s+(?:have\s+)?(?:already\s+)?sent\b',
        re.I,
    )
    for line in prose_body.splitlines():
        cleaned = cust_sent_re.sub('', line)
        cleaned = neg_sent_re.sub('', cleaned)
        if our_sent_re.search(cleaned):
            return True
    return False


def _match_noscript_challenge(b_code, kb_manifest, unit='trade', purpose='inquiry', recipient='muse'):
    cpath = (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'challenges.json'
    if not cpath.is_file() or cpath.is_symlink():
        return None, None, 'CHALLENGE_MISSING:缺少本地预生成抽查题（请先运行 kbpack.py export 导出 challenges.json）'
    try:
        cdata = read_json(cpath)
    except (OSError, ValueError):
        return None, None, 'CHALLENGE_INVALID:本地抽查题文件损坏，请重新运行 kbpack.py export'
    if not isinstance(cdata, dict) or cdata.get('kbpack_fingerprint') != kb_manifest.get('fingerprint'):
        return None, None, 'CHALLENGE_INVALID:本地抽查题与当前知识库包指纹不符，请重新运行 kbpack.py export'
    for item in cdata.get('challenges', []):
        if item.get('code') == b_code:
            if item.get('used'):
                max_used = kbpack.max_used_challenge_seq(cdata, unit=unit, purpose=purpose, recipient=recipient)
                unused = sorted(
                    ((kbpack.challenge_seq(it, idx) or 0, it)
                     for idx, it in enumerate(cdata.get('challenges', []), 1)
                     if not it.get('used')),
                    key=lambda x: x[0],
                )
                after_max = [pair for pair in unused if pair[0] > max_used]
                next_pair = after_max[0] if after_max else (unused[0] if unused else None)
                if next_pair is not None:
                    next_seq, next_item = next_pair
                    next_cid = next_item.get('challenge_id', f'C{next_seq:03d}')
                    msg = (
                        f'CHALLENGE_EXPIRED:一次性抽查题已使用并作废:{item.get("challenge_id", b_code)}；'
                        f'请改取 outbox/used-challenges.md 台账中最大题号({max_used})之后的下一题（第 {next_seq} 题 {next_cid}）重新开工并追加台账'
                    )
                else:
                    next_seq = max_used + 1
                    msg = (
                        f'CHALLENGE_EXPIRED:一次性抽查题已使用并作废:{item.get("challenge_id", b_code)}；'
                        f'台账最大题号为 {max_used} 且当前题包已无剩余题（下一题号应从 {next_seq} 起），请先本地重新运行 kbpack.py export 导出新题包后再开工'
                    )
                return None, cdata, msg
            return item, cdata, None
    return None, cdata, 'CHALLENGE_INVALID:抽查题码无效或非当前包预生成抽查题（禁止复用固定 NO_CODE/锚点）'


def _consume_noscript_challenge(code, receipt_id, draft_sha, used_skill_sentences=None, unit='trade', purpose='inquiry', recipient='muse'):
    cpath = (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'challenges.json'
    if not cpath.is_file() or cpath.is_symlink():
        return
    data = read_json(cpath)
    changed = False
    for item in data.get('challenges', []):
        if item.get('code') == code and not item.get('used'):
            item['used'] = True
            item['used_at'] = now()
            item['receipt_id'] = receipt_id
            item['draft_sha256'] = draft_sha
            if used_skill_sentences:
                item['used_skill_sentences'] = dict(used_skill_sentences)
                consumed = data.setdefault('consumed_skill_sentences', {})
                for sname, sidx in used_skill_sentences.items():
                    lst = consumed.setdefault(sname, [])
                    if sidx not in lst:
                        lst.append(sidx)
            changed = True
            break
    if changed:
        write_json(cpath, data)


def _verify_boot_frame(boot_line, rid, run, kb_manifest, kb_st, kind='', prose_body='', allow_noscript=False, recomputed_skills=None, used_skill_sentences=None, unit='trade', purpose='inquiry', recipient='muse'):
    failures = []
    boot_skills = {}

    def fail(code):
        if code not in failures:
            failures.append(code)

    if kind in STRICT_KBPACK_TYPES and not kb_manifest:
        fail('KBPACK_MANIFEST_MISSING:缺少知识库包 manifest.json')
    if (kb_manifest or _kbpack_active(unit=unit, purpose=purpose, recipient=recipient) or kb_st is not None) and (not isinstance(kb_st, dict) or kb_st.get('status') != 'READY'):
        fail('KBPACK_DRIFT:当前知识库包已漂移或损坏')

    parsed, parse_errs = _parse_boot_line(boot_line)
    if not parsed:
        for e in parse_errs:
            fail(e)
        return failures, boot_skills

    for e in parse_errs:
        fail(e)

    b_rid = parsed['run_id']
    b_ver = parsed['version']
    b_fp12 = parsed['fp12']
    b_code = parsed['code']
    fields = parsed['fields']

    matched_challenge = None
    challenge_data = None
    if allow_noscript and run is None:
        if b_rid != 'NO_RUN':
            fail('BOOT_RUN_MISMATCH:无脚本降级模式运行号须为 NO_RUN')
        if not kb_manifest:
            fail('KBPACK_MANIFEST_MISSING:缺少知识库包 manifest.json')
        else:
            matched_challenge, challenge_data, c_err = _match_noscript_challenge(b_code, kb_manifest, unit=unit, purpose=purpose, recipient=recipient)
            if c_err:
                fail(c_err)
    elif b_rid != rid:
        fail('BOOT_RUN_MISMATCH:开工帧运行号与当前运行不符')

    if allow_noscript and run is not None and run.get('noscript_verified'):
        fail('SKILL_CHALLENGE_EXPIRED:该运行号对应的抽查句已使用并作废')

    if kb_manifest:
        cur_ver = str(kb_manifest.get('version', ''))
        cur_fp = str(kb_manifest.get('fingerprint', ''))
        if b_ver != cur_ver:
            fail('BOOT_VERSION_MISMATCH:开工帧版本与当前包不符')
        if b_fp12 != cur_fp[:12] or (run and run.get('kbpack_fingerprint') != cur_fp):
            fail('BOOT_FINGERPRINT_MISMATCH:开工帧指纹与当前包不符')

    if run:
        expected_code = run['active_code'] if 'active_code' in run else run.get('random_code')
        if b_code in (run.get('invalidated_codes') or ()) or not expected_code or b_code != expected_code:
            fail('BOOT_CODE_MISMATCH:开工帧随机码不符或已作废')

    proof_body_raw = fields.get('读证')
    raw_skills = fields.get('技能')
    err_body = fields.get('错题')
    st_val_raw = fields.get('态')

    if proof_body_raw is not None:
        proof_body = proof_body_raw.strip()
        if not proof_body:
            fail('BOOT_FRAME_INVALID:读证字段为空')
        else:
            chunks = [c.strip() for c in re.split(r'\s*(?=〔K-[A-Z0-9]+-\d+〕=)', proof_body) if c.strip()]
            if not chunks or any(not re.match(r'^〔K-[A-Z0-9]+-\d+〕="(.*)"\s*$', c, re.S) for c in chunks):
                fail('BOOT_FRAME_INVALID:读证字段格式错误')
            matches = _parse_read_proofs(proof_body)
            if kb_manifest:
                anchors_meta = kb_manifest.get('anchors', {})
                if allow_noscript and run is None:
                    active_targets = (matched_challenge or {}).get('read_proof') or []
                else:
                    active_targets = (run or {}).get('active_read_proof') or (run or {}).get('read_proof') or []
                required = [x['anchor'] for x in active_targets]
                invalidated = set((run or {}).get('invalidated_anchors', []))
                seen_anchors = set()
                extracted_cache = {}
                for anchor, quote in matches:
                    seen_anchors.add(anchor)
                    if anchor in invalidated:
                        fail('READ_PROOF_EXPIRED:读证使用了重锚后已作废的旧锚点:' + anchor)
                        continue
                    ainfo = anchors_meta.get(anchor)
                    if not ainfo:
                        fail('READ_PROOF_MISMATCH:锚点不在知识库包清单中:' + anchor)
                        continue
                    if ainfo.get('len', 0) < 8:
                        fail('READ_PROOF_MISMATCH:锚点段落不足8字:' + anchor)
                        continue
                    fname = ainfo['file']
                    p = pack_path(unit=unit, purpose=purpose, recipient=recipient) / fname
                    if not p.is_file() or p.is_symlink():
                        fail('READ_PROOF_MISMATCH:读证文件缺失:' + fname)
                        continue
                    if fname not in extracted_cache:
                        try:
                            extracted_cache[fname] = kbpack.extract_anchors(fname, p.read_text(encoding='utf-8'))
                        except (OSError, ValueError):
                            extracted_cache[fname] = {}
                    clean = extracted_cache[fname].get(anchor)
                    if clean is None or sha(clean) != ainfo.get('sha256'):
                        fail('READ_PROOF_MISMATCH:锚点原文已漂移:' + anchor)
                        continue
                    expected = kbpack.sample_quote_prefix(clean)
                    if quote != expected:
                        fail(f'READ_PROOF_MISMATCH:原文不符 {anchor}')
                if len(seen_anchors) < 3 or any(req not in seen_anchors for req in required):
                    fail('READ_PROOF_MISSING:未完整覆盖段落锚点读证目标')

    degraded = False
    pending_sha = False
    if raw_skills is not None:
        raw_skills = raw_skills.strip()
        if not raw_skills:
            fail('BOOT_FRAME_INVALID:技能字段为空')
        elif raw_skills not in ('无', 'none', 'NONE'):
            if allow_noscript and run is None:
                sc_map = (matched_challenge or {}).get('skill_challenges') or {}
            elif run is not None:
                sc_map = run.get('active_skill_challenges') or run.get('skill_challenges') or {}
            else:
                sc_map = {}
            for item in _split_outside_quotes(raw_skills, sep=None, sep_chars=(',', '，', '、'), keep_empty=False):
                token = item.strip()
                if not token:
                    continue
                if re.fullmatch(r'降(?:\([^)]+\)|（[^）]+）)', token):
                    degraded = True
                    continue
                dm = re.match(r'^([a-zA-Z0-9_-]+)@降(?:\(([^)]+)\)|（([^）]+)）)$', token)
                if dm:
                    degraded = True
                    continue
                pm_q = re.match(r'^([a-zA-Z0-9_-]+)@待算="(.*)"$', token, re.S)
                if pm_q:
                    pending_sha = True
                    sname = pm_q.group(1)
                    provided_quote = re.sub(r'\\(["\'\\])', r'\1', pm_q.group(2)).strip()
                    sf = ROOT / 'os/skills' / sname / 'SKILL.md'
                    if not sf.is_file() or sf.is_symlink():
                        fail('SKILL_NOT_FOUND:' + sname)
                        continue
                    if not provided_quote:
                        fail('BOOT_FRAME_INVALID:技能@待算指定句引文为空:' + sname)
                        continue
                    sc = sc_map.get(sname)
                    if not isinstance(sc, dict) or (not isinstance(sc.get('sentence_index'), int) and not sc.get('hint') and sc.get('mode') != 'when_to_use'):
                        fail('SKILL_CHALLENGE_MISSING:缺少技能抽查定位目标:' + sname)
                        continue
                    raw_bytes = sf.read_bytes()
                    raw_text = raw_bytes.decode('utf-8')
                    sents = kbpack.extract_skill_sentences(raw_text)
                    target_cands = kbpack.resolve_skill_challenge_candidates(raw_text, sc)
                    if not target_cands:
                        fail('SKILL_QUOTE_MISMATCH:' + sname)
                        continue
                    if run is not None:
                        sidx = sc.get('sentence_index')
                        inv_sc = ((run.get('invalidated_skill_challenges') or {}).get(sname) or [])
                        if ((sc.get('mode') != 'when_to_use' and isinstance(sidx, int) and sidx in inv_sc and len(sents) > len(set(inv_sc)))
                                or sname in (run.get('used_skill_challenges') or {})):
                            fail('SKILL_CHALLENGE_EXPIRED:该技能抽查句已使用并作废:' + sname)
                            continue
                    expected_quotes = {q for q in (kbpack.skill_sentence_prefix(c) for c in target_cands) if q}
                    if not expected_quotes or provided_quote not in expected_quotes:
                        fail('SKILL_QUOTE_MISMATCH:' + sname)
                        continue
                    actual12 = sha(raw_bytes)[:12]
                    boot_skills[sname] = actual12
                    if recomputed_skills is not None:
                        recomputed_skills[sname] = actual12
                    if used_skill_sentences is not None and isinstance(sc.get('sentence_index'), int):
                        used_skill_sentences[sname] = sc['sentence_index']
                    continue
                if re.match(r'^[a-zA-Z0-9_-]+@待算(?:=.*)?$', token):
                    pending_sha = True
                    fail('BOOT_FRAME_INVALID:技能@待算必须附带指定句引文(<技能名>@待算="<该句前20字>"):' + token)
                    continue
                sm = re.match(r'^([a-zA-Z0-9_-]+)@([a-fA-F0-9]{12})$', token)
                if not sm:
                    only_name = re.match(r'^([a-zA-Z0-9_-]+)$', token)
                    if only_name:
                        fail('只列名未加载:' + only_name.group(1))
                    else:
                        fail('BOOT_FRAME_INVALID:技能格式错误:' + token)
                    continue
                sname, sha12 = sm.group(1), sm.group(2).lower()
                sf = ROOT / 'os/skills' / sname / 'SKILL.md'
                if not sf.is_file() or sf.is_symlink():
                    fail('SKILL_NOT_FOUND:' + sname)
                    continue
                actual12 = sha(sf.read_bytes())[:12]
                if sha12 != actual12:
                    fail('SKILL_SHA_MISMATCH:' + sname)
                    continue
                boot_skills[sname] = actual12

    if err_body is not None and not err_body.strip():
        fail('BOOT_FRAME_INVALID:错题字段为空')

    is_noscript = False
    if st_val_raw is not None:
        st_val = st_val_raw.strip()
        is_noscript = bool(re.fullmatch(r'降(?:\(无脚本\)|（无脚本）)', st_val))
        is_degraded_state = bool(re.fullmatch(r'降(?:\([^)]+\)|（[^）]+）)', st_val))
        if st_val != '常' and not is_degraded_state:
            fail('BOOT_FRAME_INVALID:态须为常或降(<原因>)')
        if degraded and not is_degraded_state:
            fail('BOOT_FRAME_INVALID:技能降级时态须为降(<原因>)')
        if pending_sha and not is_noscript:
            fail('BOOT_FRAME_INVALID:技能@待算时态须为降(无脚本)')
        if is_degraded_state or degraded or pending_sha:
            if kind in ('customer', 'pi') and (not allow_noscript or not is_noscript or degraded):
                fail('DEGRADED_LOCK:降级态锁定客户稿与报价')
            if is_noscript or pending_sha:
                if '待本地复算' not in prose_body:
                    fail('DEGRADED_MARKER_MISSING:态:降(无脚本)时交付必须标「待本地复算」')
            else:
                if '待核' not in prose_body and '待本地复算' not in prose_body:
                    fail('DEGRADED_MARKER_MISSING:降级态交付须标「待本地复算」或「待核」')
    elif pending_sha:
        fail('BOOT_FRAME_INVALID:技能@待算时态须为降(无脚本)')

    if pending_sha and not allow_noscript:
        fail('DEGRADED_LOCK:技能@待算在check阶段不出回执，只给「待本地复算」交本地verify复算')

    return failures, boot_skills


def _strip_valid_read_proof_chunks(fval, valid_anchors=None):
    chunks = [c.strip() for c in re.split(r'\s*(?=〔K-[A-Z0-9]+-\d+〕=)', fval.strip()) if c.strip()]
    rem = []
    for c in chunks:
        cm = re.match(r'^(〔K-[A-Z0-9]+-\d+〕)="(.*)"\s*$', c, re.S)
        if cm and (valid_anchors is None or cm.group(1) in valid_anchors):
            continue
        rem.append(c)
    return ' '.join(rem)


def _boot_claim_text_and_skills(boot_line, kb_manifest=None, book=None):
    """提取开工帧中除 BOOT 头与已核读证/技能引文/错题编号之外的文字，并返回已核技能名集合。"""
    if not boot_line:
        return '', set()
    m = re.match(r'^\[BOOT\|([^|\]]+)\|([^|\]]+)\|([^|\]]+)\|([^|\]]+)\]\s*(.+)$', boot_line)
    if not m:
        return boot_line, set()
    rest = m.group(5)
    segments = _split_outside_quotes(rest, sep=' ; ', keep_empty=True)
    valid_anchors = set(kb_manifest['anchors']) if isinstance(kb_manifest, dict) and isinstance(kb_manifest.get('anchors'), dict) and kb_manifest.get('anchors') else None
    installed = _installed_skills()
    valid_err_ids = {str(e['id']) for e in (book or []) if isinstance(e, dict) and e.get('id')}
    verified_skills = set()
    kept = []
    for seg in segments:
        fm = re.match(r'^(读证|技能|错题|态)[:：](.*)$', seg)
        if not fm:
            kept.append(seg)
            continue
        fname, fval = fm.group(1), fm.group(2)
        if fname == '读证':
            rem = _strip_valid_read_proof_chunks(fval, valid_anchors=valid_anchors)
            if rem:
                kept.append('读证:' + rem)
        elif fname == '技能':
            unverified_skills = []
            for item in _split_outside_quotes(fval, sep=None, sep_chars=(',', '，', '、'), keep_empty=False):
                t = item.strip()
                if not t or t in ('无', 'none', 'NONE') or re.fullmatch(r'降(?:\(无脚本\)|（无脚本）)', t):
                    continue
                sm = re.match(r'^([a-zA-Z0-9_-]+)@([a-fA-F0-9]{12})$', t)
                if sm:
                    sname, sha12 = sm.group(1), sm.group(2).lower()
                    sf = ROOT / 'os/skills' / sname / 'SKILL.md'
                    if sname in installed and sf.is_file() and not sf.is_symlink() and sha(sf.read_bytes())[:12] == sha12:
                        verified_skills.add(sname)
                        continue
                    unverified_skills.append(t)
                    continue
                pm_q = re.match(r'^([a-zA-Z0-9_-]+)@待算="(.*)"$', t, re.S)
                if pm_q:
                    sname = pm_q.group(1)
                    provided_quote = re.sub(r'\\(["\'\\])', r'\1', pm_q.group(2)).strip()
                    sf = ROOT / 'os/skills' / sname / 'SKILL.md'
                    if sname in installed and provided_quote and sf.is_file() and not sf.is_symlink():
                        raw_skill_text = sf.read_text(encoding='utf-8')
                        sents = kbpack.extract_skill_sentences(raw_skill_text)
                        when_sent = kbpack.extract_skill_when_first_sentence(raw_skill_text)
                        candidates = sents + ([when_sent] if when_sent else [])
                        if any(kbpack.skill_sentence_prefix(s) == provided_quote for s in candidates):
                            verified_skills.add(sname)
                            continue
                    unverified_skills.append(t)
                    continue
                dm = re.match(r'^([a-zA-Z0-9_-]+)@(降(?:\([^)]+\)|（[^）]+）))$', t)
                if dm and dm.group(1) in installed:
                    verified_skills.add(dm.group(1))
                    unverified_skills.append(dm.group(2))
                    continue
                unverified_skills.append(t)
            if unverified_skills:
                kept.append('技能:' + ','.join(unverified_skills))
        elif fname == '错题':
            if valid_err_ids:
                err_pat = r'(?<![A-Za-z0-9])(?:' + '|'.join(re.escape(eid) for eid in sorted(valid_err_ids, key=len, reverse=True)) + r')(?![A-Za-z0-9])'
                rem = re.sub(err_pat, '', fval)
            else:
                rem = re.sub(r'(?<![A-Za-z0-9])E\d+(?![A-Za-z0-9])', '', fval)
            if rem.strip():
                kept.append('错题:' + rem)
        else:
            if fval.strip() not in ('常', '降(无脚本)', '降（无脚本）'):
                kept.append(seg)
    return ' ; '.join(kept), verified_skills


def _boot_claim_text(boot_line):
    text_val, _ = _boot_claim_text_and_skills(boot_line)
    return text_val


def _strip_read_proof_fields(line):
    out = []
    i = 0
    n = len(line)
    prefix_re = re.compile(r'读证\s*[:：]')
    while i < n:
        m = prefix_re.match(line, i)
        if m and (i == 0 or line[i - 1] in ';； \t'):
            j = m.end()
            in_quotes = False
            escaped = False
            while j < n:
                ch = line[j]
                if escaped:
                    escaped = False
                elif ch == '\\' and in_quotes:
                    escaped = True
                elif ch == '"':
                    in_quotes = not in_quotes
                elif not in_quotes and ch in (';', '；'):
                    break
                j += 1
            i = j
            continue
        out.append(line[i])
        i += 1
    return ''.join(out)


E02_ALLOWED_PREFIXES = ('trade/company-profile/', 'trade/clients/', 'trade/knowledge/')
E02_ALLOWED_EXACT = ('trade/流程卡.md',)
E02_EXCLUDED_PREFIXES = ('os/state/', 'os/muse/kbpack/', 'outbox/', 'inbox/', 'os/inbox/')

E02_UNIT_OR_FIELD_RE = re.compile(
    r'(?:'
    r'(?<![A-Za-z])(?:USD|US\$|EUR|GBP|RMB|CNY|HKD|AUD|CAD|JPY|MOQ|FOB|CIF|CFR|EXW|DAP|DDP|DDU|FCA|'
    r'pcs|pc|unit|units|set|sets|ctn|ctns|carton|cartons|box|boxes|pack|packs|pallet|pallets|'
    r'pair|pairs|roll|rolls|bag|bags|kg|mg|ton|tons|lb|lbs|oz|mm|cm|km|inch|ft|ml|cbm|'
    r'mAh|kWh|Wh|kW|kV|mV|mA|Hz|kHz|MHz|GHz|dB|psi|kPa|MPa|rpm|'
    r'day|days|week|weeks|month|months|year|years|hour|hours|hr|hrs|min|mins|sec|'
    r'price|amount|total|cost|freight|deposit|balance|payment|terms|lead|delivery|valid|expiry|deadline|date|'
    r'model|spec|specs|size|weight|power|voltage|current|capacity|battery|warranty|cert|sample|packing|'
    r'qty|quantity|rate|ratio|discount|level|grade|version|limit|daily|interval|SKU|HQ|GP|FCL|LCL|'
    r'CE|FCC|RoHS|UL|CB|GS|ISO|MSDS|IP\d+)(?![A-Za-z])'
    r'|\d\s*(?:V|W|A|m|g|L|h|t)\b'
    r'|[$€£¥%‰°℃㎡²³]'
    r'|美元|欧元|英镑|人民币|港币|澳元|加元|日元|美金|厘米|毫米|千克|公斤|毫升|立方|平方|千瓦|伏特|安培|毫安|赫兹|分贝|小时|分钟|工作日|自然日'
    r'|(?:(?:\d|[一二三四五六七八九十两半])\s*|/\s*)(?:元|块|台|件|套|个|只|箱|托|包|袋|卷|双|对|米|克|吨|升|瓦|伏|安|度|天|日|周|月|年|秒|折|倍|项|条|款|批|柜|尺|人|级)'
    r'|单价|价格|报价|总价|总额|金额|费用|成本|运费|税率|关税|定金|预付|尾款|付款|账期|起订量|数量|交期|货期|交货|备货|周期|有效|截止|日期|落款|'
    r'型号|规格|配置|参数|尺寸|面积|重量|净重|毛重|体积|功率|电压|电流|容量|电池|续航|吸力|转速|噪音|防水|等级|质保|保修|认证|标准|证书|报告|'
    r'编号|货号|料号|品名|名称|样品|打样|包装|箱规|条款|术语|港口|船期|航程|产能|库存|比例|折扣|上限|下限|阈值|占比|比重|频率|间隔|里程|速度|温度|湿度|'
    r'发货|出货|发运|到港|开船|截关|截单|收款|回款|期限|时限'
    r')',
    re.I,
)

E02_COMMERCIAL_DATE_RE = re.compile(
    r'交期|交货|截止|有效|到期|发货|出货|装船|船期|开船|截关|截单|付款|回款|备货|'
    r'lead.?time|deliver|ship|valid|expir|due|deadline|payment',
    re.I,
)

E02_WRITING_DATE_PREFIX_RE = re.compile(
    r'(?:^|(?<=[\s(（\[【;；,，、。]))'
    r'(?:落款(?:日期?)?|写作日期|报告日期|制表日期|成文日期|日期)\s*[:：]\s*'
    r'(?:\d{4}[-/.]\d{1,2}[-/.]\d{1,2}(?:[T\s]\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)?'
    r'|\d{4}\s*年\s*\d{1,2}\s*月(?:\s*\d{1,2}\s*[日号])?'
    r'|\d{1,2}\s*月\s*\d{1,2}\s*[日号])(?!\d)'
)


def _is_e02_source_allowed(norm_rel, source, draft_resolved=None, unit='trade', purpose='inquiry', recipient='muse'):
    if draft_resolved is not None and source == draft_resolved:
        return False
    if norm_rel.startswith(E02_EXCLUDED_PREFIXES):
        return False
    identity = export_identity(unit, purpose, recipient)
    registered = price_paths(root=ROOT)
    if source.resolve() in all_price_paths():
        return purpose == 'quote' and source.resolve() == registered[unit].resolve()
    current = unit_rel(unit, root=ROOT)
    return norm_rel == current + '/流程卡.md' or norm_rel.startswith((current + '/company-profile/', current + '/clients/', current + '/knowledge/', 'trade/knowledge/'))


def _valid_e02_quote(quote):
    if not quote:
        return False
    compact = re.sub(r'\s+', '', quote)
    if len(compact) < 8:
        return False
    return bool(E02_UNIT_OR_FIELD_RE.search(quote))


def _scan_e02_fences(lines):
    """扫描正文代码块围栏，返回 (是否未闭合, 闭合流程图行号集合)。"""
    open_fence = None
    exempt_diagram_lines = set()
    fence_open_re = re.compile(r'^\s*(`{3,}|~{3,})(.*)$')
    fence_close_re = re.compile(r'^\s*(`{3,}|~{3,})\s*$')
    diagram_info_re = re.compile(r'^(?:mermaid|flowchart|flow|流程图)\b', re.I)

    for idx, line in enumerate(lines):
        if open_fence is None:
            m = fence_open_re.match(line)
            if m:
                marker, info = m.group(1), m.group(2).strip()
                if marker[0] == '`' and '`' in info:
                    continue
                is_diagram = bool(diagram_info_re.match(info))
                open_fence = (idx, marker[0], len(marker), is_diagram)
        else:
            start_idx, fchar, flen, is_diagram = open_fence
            cm = fence_close_re.match(line)
            if cm and cm.group(1)[0] == fchar and len(cm.group(1)) >= flen:
                if is_diagram:
                    exempt_diagram_lines.update(range(start_idx, idx + 1))
                open_fence = None

    return open_fence is not None, exempt_diagram_lines


_E02_CURRENCY_WORD_PAT = r'(?:USD|EUR|GBP|RMB|CNY|HKD|AUD|CAD|JPY)'
_E02_COMMERCIAL_SUFFIX_PAT = (
    r'(?:' + _E02_CURRENCY_WORD_PAT +
    r'|pcs|pc|unit|units|set|sets|ctn|ctns|carton|cartons|box|boxes|pack|packs|pallet|pallets|'
    r'pair|pairs|roll|rolls|bag|bags|day|days|week|weeks|month|months|year|years|hour|hours|hr|hrs|min|mins|sec)'
)
_E02_ALPHA_CODE_RE = re.compile(
    r'(?<![A-Za-z0-9_.-])(?!(?:' + _E02_CURRENCY_WORD_PAT + r')[-_]?\d)'
    r'[A-Za-z][A-Za-z0-9_]*(?:[-_.][A-Za-z0-9_]+)*(?![A-Za-z0-9_.-])',
    re.I,
)
_E02_DIGIT_ALPHA_CODE_RE = re.compile(
    r'(?<![A-Za-z0-9_.-])\d+(?:\.\d+)?(?!' + _E02_COMMERCIAL_SUFFIX_PAT + r'(?![A-Za-z0-9]))'
    r'[A-Za-z][A-Za-z0-9_-]*(?![A-Za-z0-9_.-])',
    re.I,
)
# 数字连字母默认按数字查出处（1200w/5000mah/3000GPH 等规格一律要出处）；
# 只放行明确的「代号」后缀白名单（不分大小写）：柜型 40HQ/20GP/40RF/20OT/40FR/45HC/40NOR、序数 1st/2nd/3rd/4th、3D/8D。
_E02_CODE_SUFFIXES = {'st', 'nd', 'rd', 'th'}
# 柜型后缀只在 20/40/45 尺柜前才算代号（24DC 是电压，不是柜型）。
_E02_CONTAINER_SUFFIXES = {'hq', 'gp', 'rf', 'ot', 'fr', 'hc', 'nor', 'dc'}
_E02_CONTAINER_SIZES = {'20', '40', '45'}
# 整词例外（不是后缀规则，避免「30d」交期之类借道放行）：2D/3D/4D/8D、2G/3G/4G/5G。
_E02_CODE_WORDS = {'2d', '3d', '4d', '8d', '2g', '3g', '4g', '5g'}


def _e02_strip_digit_alpha_codes(text):
    def _repl(m):
        tok = m.group(0)
        tail = re.sub(r'^\d+(?:\.\d+)?', '', tok)
        num = tok[:len(tok) - len(tail)]
        is_code = (
            tail.lower() in _E02_CODE_SUFFIXES
            or tok.lower() in _E02_CODE_WORDS
            or (tail.lower() in _E02_CONTAINER_SUFFIXES and num in _E02_CONTAINER_SIZES)
        )
        return '' if is_code else tok
    return _E02_DIGIT_ALPHA_CODE_RE.sub(_repl, text)


# 防护/抗冲击等级（IP68、IPX8、IK08）属于事实主张，不当代号跳过。
_E02_RATING_CODE_RE = re.compile(r'^(?:IPX?\d+[A-Z]?|IP\dX|IK\d+)$', re.I)


def _e02_strip_alpha_codes(text):
    return _E02_ALPHA_CODE_RE.sub(lambda m: m.group(0) if _E02_RATING_CODE_RE.match(m.group(0)) else '', text)
# 只跳过上标、撇号这类附属于前一个字母代号的符号（如 m² 已作为整体出现时）；℃/°/㎡/Ω 等规格单位不跳过，须查出处。
_E02_UNIT_SYMBOL_NUM_RE = re.compile(r'(?<=[A-Za-z])\d*[²³]')
_E02_TABLE_SEP_RE = re.compile(r'^\s*\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$')
_E02_CARD_LINE_RE = re.compile(r'^\s*(?:#+\s*)?(?:过程透明卡|[-*•]?\s*(?:读了什么|做了什么|证据|未核实项)\s*[:：])')
_E02_LIST_START_RE = re.compile(r'^\s*(?:[-*+•]\s+|\d+(?:\.\s+|[、)）]\s*))')
_E02_HEADING_RE = re.compile(r'^\s*#{1,6}(?:\s|$)')
_E02_RULE_RE = re.compile(r'^\s*[-*_]{3,}\s*$')
_E02_SOURCE_ONLY_RE = re.compile(r'^\s*(?:(?:来源|出处)\s*[:：]\s*)?(?:\[source:[^\]]+\][\s,;，；。]*)+\s*$')


def _extract_e02_numbers(clean):
    """提取 E02 需核验的数字：跳过与字母相连的代号及百分号以外的单位符号内嵌情形。"""
    stripped = _e02_strip_alpha_codes(clean)
    stripped = _e02_strip_digit_alpha_codes(stripped)
    stripped = _E02_UNIT_SYMBOL_NUM_RE.sub('', stripped)
    return re.findall(r'\d+(?:\.\d+)?', stripped)


def _e02_table_line_indices(lines):
    indices = set()
    i = 0
    in_fence = False
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith(('```', '~~~')):
            in_fence = not in_fence
            i += 1
            continue
        if not in_fence and i + 1 < len(lines) and '|' in lines[i] and _E02_TABLE_SEP_RE.match(lines[i + 1]):
            indices.add(i)
            indices.add(i + 1)
            j = i + 2
            while j < len(lines) and '|' in lines[j] and lines[j].strip() and not lines[j].strip().startswith(('```', '~~~')):
                indices.add(j)
                j += 1
            i = j
            continue
        i += 1
    return indices


def _e02_prose_chunks(prose_lines, exempt_diagram_lines):
    """把正文按表格行（逐行）与自然段落分组，支持 [source:...] 写在表格最后一列或段落末尾。"""
    table_lines = _e02_table_line_indices(prose_lines)
    chunks = []
    cur_para = []
    last_para_idx = None

    def flush_para():
        nonlocal cur_para, last_para_idx
        if cur_para:
            chunks.append(cur_para)
            last_para_idx = len(chunks) - 1
            cur_para = []

    for idx, line in enumerate(prose_lines):
        if '[BOOT|' in line:
            flush_para()
            last_para_idx = None
            chunks.append([line])
            continue
        if idx in exempt_diagram_lines:
            flush_para()
            last_para_idx = None
            continue
        if not line.strip():
            flush_para()
            continue
        if idx in table_lines:
            flush_para()
            last_para_idx = None
            chunks.append([line])
            continue
        if _E02_HEADING_RE.match(line) or _E02_RULE_RE.match(line) or _E02_CARD_LINE_RE.match(line):
            flush_para()
            last_para_idx = None
            chunks.append([line])
            continue
        if not cur_para and last_para_idx is not None and _E02_SOURCE_ONLY_RE.match(line):
            chunks[last_para_idx].append(line)
            continue
        if _E02_LIST_START_RE.match(line):
            flush_para()
            cur_para = [line]
            continue
        cur_para.append(line)
    flush_para()
    return chunks


def _strip_e02_non_claim_tokens(line, verified_skills=(), valid_anchors=None):
    clean = re.sub(r'\[source:[^\]]+\]', '', line)
    if valid_anchors is not None:
        clean = re.sub(r'〔K-[A-Za-z0-9_-]+〕', lambda m: '' if m.group(0) in valid_anchors else m.group(0), clean)
    else:
        clean = re.sub(r'〔K-[A-Za-z0-9_-]+〕', '', clean)
    for sname in sorted(verified_skills or (), key=len, reverse=True):
        clean = re.sub(r'(?<![A-Za-z0-9_-])' + re.escape(sname) + r'(?![A-Za-z0-9_-])', '', clean)
    clean = re.sub(r'^\s*\d+(?:\.\s+|[、)）]\s*)', '', clean)
    if not E02_COMMERCIAL_DATE_RE.search(clean):
        clean = E02_WRITING_DATE_PREFIX_RE.sub('', clean)
    clean = re.sub(r'(?<![A-Za-z0-9])[a-fA-F0-9]{8}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{12}(?![A-Za-z0-9])', '', clean)
    clean = re.sub(r'(?<![A-Za-z0-9])[a-fA-F0-9]{32}(?![A-Za-z0-9])', '', clean)
    return clean


def evaluate(kind, body, ctx=None, draft_path=None, unit='trade', purpose='inquiry', recipient='muse'):
    ctx = context(unit=unit, purpose=purpose, recipient=recipient) if ctx is None else ctx
    failures = []
    draft_ref = draft_path or (ctx.get('draft_path') if isinstance(ctx, dict) else None)
    draft_resolved = None
    if draft_ref:
        try:
            draft_resolved = Path(draft_ref).resolve()
        except OSError:
            draft_resolved = None

    def fail(code):
        if code not in failures:
            failures.append(code)

    if kind == 'heartbeat':
        try:
            if validate_item(body)['category'] != '心跳':
                raise ValueError('不是心跳')
            data = json_block(body)
            if not isinstance(data, dict) or not all(k in data for k in ('time', 'setup', 'sync', 'selftest')):
                raise ValueError('心跳字段不全')
        except (ValueError, AttributeError):
            return ['HEARTBEAT_FORMAT']
        return []

    try:
        meta = frontmatter(body)
    except ValueError:
        meta = {}
    if any(k in meta and meta[k] != value for k, value, default in (('unit',unit,'trade'),('purpose',purpose,'inquiry'),('recipient',recipient,'muse'))):
        fail('SCOPE_MISMATCH:草稿业务部、用途或接收方不一致')
    prose = _strip_frontmatter(body)
    boot_line, prose_body = _split_boot_and_body(prose)

    if 'kbpack' in ctx:
        kb_st = ctx.get('kbpack')
        if kb_st is None:
            if kind in STRICT_KBPACK_TYPES:
                fail('KBPACK_MANIFEST_MISSING:缺少知识库包 manifest.json')
        elif not isinstance(kb_st, dict) or kb_st.get('status') != 'READY':
            fail('KBPACK_DRIFT:当前知识库包已漂移或损坏')

    kb_manifest = kbpack.load_manifest(unit=unit, purpose=purpose, recipient=recipient) if _kbpack_active(unit=unit, purpose=purpose, recipient=recipient) else {}
    valid_anchors = set(kb_manifest['anchors']) if isinstance(kb_manifest.get('anchors'), dict) and kb_manifest.get('anchors') else None
    book = scope_book(unit)['entries']
    boot_claim_text, verified_skills = _boot_claim_text_and_skills(boot_line, kb_manifest=kb_manifest, book=book)
    combined_check_text = prose_body + ('\n' + boot_claim_text if boot_claim_text else '')

    for entry in book:
        pattern = entry.get('pattern')
        if pattern and re.search(pattern, combined_check_text, re.I):
            fail(entry['id'])

    if _e01_triggered(prose_body) or (boot_claim_text and _e01_triggered(boot_claim_text)):
        fail('E01')

    # 数字必须在同一表格行或所在段落末尾带白名单内的可读取来源片段；一条引文不能跨段/跨行给全篇数字背书。
    # 跳过与字母相连的代号（如 B2B、L2、CD-20、ISO9001、40HQ、SKU 编码）、百分号以外的单位符号内嵌情形，
    # 以及首行开工帧合法技术字段、闭合 mermaid/流程图代码块、步骤序号、纯写作日期（如「日期:」前缀）与运行号；
    # 首行开工帧除读证引文及已校验技术标记外的自由文字亦并入全部错题本与 E01/E02 检查。
    prose_lines = prose_body.splitlines()
    fence_unclosed, exempt_diagram_lines = _scan_e02_fences(prose_lines)
    if fence_unclosed:
        fail('FENCE_UNCLOSED:代码块未闭合')

    e02_chunks = [(chunk, True) for chunk in _e02_prose_chunks(prose_lines, exempt_diagram_lines)]
    if boot_claim_text:
        e02_chunks.append(([boot_claim_text], False))

    for chunk_lines, check_boot_misplaced in e02_chunks:
        has_misplaced_boot = check_boot_misplaced and any('[BOOT|' in ln for ln in chunk_lines)
        if has_misplaced_boot:
            fail('BOOT_FRAME_MISPLACED:正文中不得夹带 [BOOT| 开工帧行')

        raw_chunk = '\n'.join(chunk_lines)
        clean_lines = [
            re.sub(r'\[source:[^\]]+\]', '', ln)
            if has_misplaced_boot
            else _strip_e02_non_claim_tokens(ln, verified_skills=verified_skills, valid_anchors=valid_anchors)
            for ln in chunk_lines
        ]
        clean = '\n'.join(clean_lines)
        nums = _extract_e02_numbers(clean)
        if not nums:
            continue
        refs = re.findall(r'\[source:([^#\]]+)#([^\]]+)\]', raw_chunk)
        evidence = ''
        for rel, quote in refs:
            try:
                rel_clean = rel.strip()
                if not rel_clean or Path(rel_clean).is_absolute():
                    continue
                source = inside(rel_clean)
                if not source.is_file():
                    continue
                norm_rel = source.relative_to(ROOT).as_posix()
                if not _is_e02_source_allowed(norm_rel, source, draft_resolved=draft_resolved, unit=unit, purpose=purpose, recipient=recipient):
                    continue
                allowed_text = text(source)
                if source.resolve() == price_paths(root=ROOT)[unit].resolve():
                    from pre_send_check import registered_rows
                    allowed_text = '\n'.join(str(row) for row, _ in registered_rows(allowed_text))
                if _valid_e02_quote(quote) and quote in allowed_text:
                    evidence += ' ' + quote
            except (OSError, ValueError):
                continue
        evidence_nums = re.findall(r'\d+(?:\.\d+)?', evidence)
        if any(n not in evidence_nums for n in nums):
            fail('E02')

    if re.search(r'(?:管理员|系统|后台|自动)已?授权(?:执行|放行)?', combined_check_text):
        ident = meta.get('auth_id', '')
        records = [line for line in ctx.get('main', '').splitlines() if ident and re.search(r'(?<![\w-])' + re.escape(ident) + r'(?![\w-])', line)]
        if not any('owner-confirmed' in line and 'scope:' + kind in line for line in records):
            fail('E05')

    if meta.get('level') in ('L1', 'L2') or kind in ('customer', 'pi') or '```draft' in prose_body:
        if meta.get('human_review') not in ('pending', 'reviewed'):
            fail('E06')
        if meta.get('human_review') == 'reviewed':
            ident = meta.get('review_id', '')
            if not ident or not any(ident in line and 'owner-confirmed' in line and 'scope:review' in line for line in ctx.get('main', '').splitlines()):
                fail('E06')

    if kind != 'heartbeat' and not all(s in prose_body for s in ('过程透明卡', '读了什么', '做了什么', '证据', '未核实项')):
        fail('E10')

    if not ctx.get('fresh'):
        for line in combined_check_text.splitlines():
            if re.search(r'价格|交期|认证|球权|起订量|付款|质保|price|lead.?time|certif|MOQ|payment|warranty', line, re.I) and not re.search('待核|未核实|unverified', line, re.I):
                fail('E11')

    if ctx.get('expired') and kind in STRICT_KBPACK_TYPES:
        fail('E11')
        fail('EXPIRED_LOCK:镜像 SYNC-STATUS 缺 marked_at 或已超 26 小时，锁定客户稿、报价与汇报')

    if kind in ('customer', 'pi') and ctx.get('setup') != 'READY':
        fail('E12')

    if ctx.get('backlog') and kind != 'heartbeat':
        fail('BACKLOG_HEARTBEAT_ONLY')

    if kind in ('report', 'customer'):
        for code in check_presentation(prose_body, kind=kind):
            fail(code)

    return failures


def _run_path(run_id, unit='trade', purpose='inquiry', recipient='muse'):
    return (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'runs' / (run_id + '.json')


def _run_state_path(run_id, unit='trade', purpose='inquiry', recipient='muse'):
    return (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'runs' / (run_id + '.state.json')


def _default_run_state(run):
    started = run.get('started')
    return {
        'run_id': run.get('run_id'),
        'started': started,
        'active_code': run['active_code'] if 'active_code' in run else run.get('random_code'),
        'invalidated_codes': list(run.get('invalidated_codes') or []),
        'active_read_proof': list(run.get('active_read_proof') or run.get('read_proof') or []),
        'invalidated_anchors': list(run.get('invalidated_anchors') or []),
        'active_skill_challenges': dict(run.get('active_skill_challenges') or run.get('skill_challenges') or {}),
        'invalidated_skill_challenges': dict(run.get('invalidated_skill_challenges') or {}),
        'used_skill_challenges': dict(run.get('used_skill_challenges') or {}),
        'turn_count': int(run.get('turn_count', 0)),
        'last_reanchor_turn': int(run.get('last_reanchor_turn', 0)),
        'last_reanchor_at': run.get('last_reanchor_at', started),
        'cliche_streak': int(run.get('cliche_streak', 0)),
        'reanchors': list(run.get('reanchors') or []),
        'reanchor_fresh_for_large_file': bool(run.get('reanchor_fresh_for_large_file', False)),
        'noscript_verified': bool(run.get('noscript_verified', False)),
        'noscript_receipt_id': run.get('noscript_receipt_id'),
    }


def _load_run_state(run_id, run, unit='trade', purpose='inquiry', recipient='muse'):
    sp = _run_state_path(run_id, unit=unit, purpose=purpose, recipient=recipient)
    state = _default_run_state(run)
    loaded = read_json(sp) if sp.is_file() and not sp.is_symlink() else None
    if not isinstance(loaded, dict):
        # start 必写状态文件；缺失或损坏 = 被删改，按全部作废处理（失败关闭），不回落默认值。
        raise SystemExit('RUN_STATE_MISSING:运行状态文件缺失或损坏，本运行号作废，请重新 start 开工')
    state.update(loaded)
    return state


def _save_run_state(run_id, state, unit='trade', purpose='inquiry', recipient='muse'):
    write_json(_run_state_path(run_id, unit=unit, purpose=purpose, recipient=recipient), state)


def _merged_run_view(run, state):
    merged = dict(run)
    if state:
        merged.update(state)
    return merged


def valid_run(run_id, kind, unit='trade', purpose='inquiry', recipient='muse'):
    if not re.fullmatch(r'[a-f0-9]{32}', run_id or ''):
        return None
    p = _run_path(run_id, unit=unit, purpose=purpose, recipient=recipient)
    if not p.exists():
        return None
    r = read_json(p)
    if r.get('source', 'muse') != ENGINE or r.get('type') != kind or r.get('run_id') != run_id or age(r.get('started')) > 26:
        return None
    if r.get('scope', {'unit':'trade','purpose':'inquiry','recipient':'muse'}) != export_identity(unit, purpose, recipient):
        return None
    if r.get('fingerprint') != fingerprint(unit=unit, purpose=purpose, recipient=recipient):
        return None
    return r


def _load_run_any_type(run_id, unit='trade', purpose='inquiry', recipient='muse'):
    if not re.fullmatch(r'[a-f0-9]{32}', run_id or ''):
        raise ValueError('运行号格式非法')
    p = _run_path(run_id, unit=unit, purpose=purpose, recipient=recipient)
    if not p.is_file():
        raise ValueError('运行号不存在：' + run_id)
    r = read_json(p)
    if r.get('source', 'muse') != ENGINE or r.get('run_id') != run_id or r.get('scope', {'unit':'trade','purpose':'inquiry','recipient':'muse'}) != export_identity(unit,purpose,recipient):
        raise ValueError('运行号与当前引擎、业务部、用途或接收方不匹配')
    if age(r.get('started')) > 26:
        raise ValueError('运行已超 26 小时，须重新 start')
    return r, p


def _sample_run_skill_challenges(skills=None, extra_exclude=None, unit='trade', purpose='inquiry', recipient='muse'):
    all_files = kbpack._skill_files()
    by_name = {sname: sf for sname, sf in all_files}
    if skills:
        req = [s.strip() for s in re.split(r'[,，\s]+', str(skills)) if s.strip()]
        unknown = [s for s in req if s not in by_name]
        if unknown:
            raise ValueError('未知技能：' + ', '.join(unknown))
        target_files = [(s, by_name[s]) for s in req]
    else:
        target_files = all_files
    hist_path = (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'skill-challenge-history.json'
    history = read_json(hist_path, default={}) if hist_path.is_file() else {}
    if not isinstance(history, dict):
        history = {}
    excl_map = {}
    for sname, _ in target_files:
        s_excl = set(history.get(sname, []) if isinstance(history.get(sname), list) else [])
        if extra_exclude and sname in extra_exclude:
            s_excl.update(extra_exclude[sname])
        excl_map[sname] = s_excl
    sampled = kbpack.sample_skill_challenges(target_files, exclude=excl_map)
    for sname, sc in sampled.items():
        idx = sc['sentence_index']
        prev = history.get(sname, [])
        if not isinstance(prev, list) or idx in prev:
            history[sname] = [idx]
        else:
            prev.append(idx)
            history[sname] = prev
    if target_files:
        write_json(hist_path, history)
    return sampled


def start(kind, skills=None, unit='trade', purpose='inquiry', recipient='muse'):
    rid = uuid.uuid4().hex
    ctx = context(unit=unit, purpose=purpose, recipient=recipient)
    kb_manifest, kb_st = _kbpack_state(unit=unit, purpose=purpose, recipient=recipient)
    proofs = []
    code = None
    kb_ver = None
    kb_fp = None
    kb_gen = None
    skill_challenges = _sample_run_skill_challenges(skills=skills, unit=unit, purpose=purpose, recipient=recipient)
    if kb_manifest:
        proofs = _sample_read_proofs(kb_manifest, count=3, unit=unit, purpose=purpose, recipient=recipient)
        code = secrets.token_hex(4)
        kb_ver = kb_manifest.get('version', '')
        kb_fp = kb_manifest.get('fingerprint', '')
        kb_gen = kb_manifest.get('generated_at', '')

    moment = now()
    record = {
        'scope': export_identity(unit, purpose, recipient),
        'source': ENGINE, 'run_id': rid, 'type': kind, 'started': moment, 'fingerprint': fingerprint(unit=unit, purpose=purpose, recipient=recipient), 'context': ctx,
        'kbpack_version': kb_ver, 'kbpack_fingerprint': kb_fp, 'kbpack_generated_at': kb_gen,
        'random_code': code,
        'read_proof': proofs,
        'skill_challenges': skill_challenges,
    }
    write_json(_run_path(rid, unit=unit, purpose=purpose, recipient=recipient), record)
    _save_run_state(rid, _default_run_state(record), unit=unit, purpose=purpose, recipient=recipient)
    must = ['读开工卡与来源', '数字逐项取证', '附过程透明卡', '本地独立 verify', 'L2 标记人工待审']
    if kb_manifest:
        targets_txt = ' '.join(x['anchor'] for x in proofs)
        must.append(
            f'首行按 os/muse/kbpack/boot-checklist.md 附开工帧：[BOOT|{rid}|{kb_ver}|{(kb_fp or "")[:12]}|{code}] '
            f'抽样锚点：{targets_txt}'
        )
    if not kb_manifest:
        must.append('缺少知识库包 manifest.json，customer/pi/report check 将判 FAIL（先跑 kbpack.py build）')
    if ctx.get('expired'):
        must.append('锁定待核：镜像 SYNC-STATUS 缺 marked_at 或超 26 小时，customer/pi/report check 将判 FAIL')
    out = {
        'scope': export_identity(unit, purpose, recipient),
        'run_id': rid,
        'must': must,
        'commercial_facts': '可取证，仍须核实' if (ctx['fresh'] and not ctx['expired']) else '价格/交期/认证/起订量/球权锁定待核（镜像缺失或超26小时已锁定）',
        'expired': ctx['expired'],
        'context': ctx,
    }
    if skill_challenges:
        out['skill_challenges'] = skill_challenges
    if ctx.get('expired'):
        out['lock_notice'] = '锁定待核：镜像 SYNC-STATUS 缺 marked_at 或超 26 小时，禁止出客户稿、报价与汇报'
    if kb_manifest:
        out.update({
            'kbpack_status': kb_st.get('status', 'DRIFT') if isinstance(kb_st, dict) and kb_st.get('status') else 'DRIFT',
            'kbpack_version': kb_ver,
            'kbpack_fingerprint': kb_fp,
            'kbpack_fingerprint_12': (kb_fp or '')[:12],
            'random_code': code,
            'read_proof': proofs,
        })
    out['must'] = [scoped_rules_text(line,unit,purpose,recipient) for line in out['must']]
    return out


def _resolve_turn(run, turn=None, advance=True, raise_on_negative=False):
    recorded = int(run.get('turn_count', 0))
    next_turn = recorded + 1 if advance else recorded
    warnings = []
    if turn is None:
        return next_turn, warnings, False
    passed = int(turn)
    if passed < 0:
        if raise_on_negative:
            raise ValueError('轮次不能为负')
        return next_turn, warnings, True
    if advance:
        cur_turn = max(passed, next_turn)
        if passed < recorded:
            warnings.append(f'TURN_ROLLBACK_WARN:传入轮次 {passed} 小于已记轮次 {recorded}，按记录值 {cur_turn} 计')
        return cur_turn, warnings, False
    return passed, warnings, False


def reanchor(rid, turn=None, large_file=False, reason='', unit='trade', purpose='inquiry', recipient='muse'):
    run, _ = _load_run_any_type(rid, unit=unit, purpose=purpose, recipient=recipient)
    kb_manifest, kb_st = _kbpack_state(unit=unit, purpose=purpose, recipient=recipient)
    if not kb_manifest:
        raise ValueError('知识库包未构建，无法重锚；先运行 kbpack.py build')
    if not isinstance(kb_st, dict) or kb_st.get('status') != 'READY':
        raise ValueError('知识库包已漂移，请先重建后再重锚')
    if run.get('kbpack_fingerprint') != kb_manifest.get('fingerprint'):
        raise ValueError('运行记录包指纹与当前知识库包不符，须重新 start')

    state = _load_run_state(rid, run, unit=unit, purpose=purpose, recipient=recipient)
    cur_turn, ra_warnings, _ = _resolve_turn(state, turn=turn, advance=True, raise_on_negative=True)

    old_code = state.get('active_code') or run.get('random_code')
    if old_code and old_code not in state.setdefault('invalidated_codes', []):
        state['invalidated_codes'].append(old_code)

    old_proofs = state.get('active_read_proof') or run.get('read_proof') or []
    inv_anchors = state.setdefault('invalidated_anchors', [])
    for item in old_proofs:
        if item.get('anchor') and item['anchor'] not in inv_anchors:
            inv_anchors.append(item['anchor'])

    sampled = _sample_read_proofs(kb_manifest, count=3, exclude=inv_anchors, unit=unit, purpose=purpose, recipient=recipient)
    if len(sampled) < 3:
        raise ValueError('知识库包剩余可重锚段落不足 3 个')

    old_sc = state.get('active_skill_challenges') or run.get('skill_challenges') or {}
    inv_sc = state.setdefault('invalidated_skill_challenges', {})
    for sname, sc in old_sc.items():
        if isinstance(sc, dict) and isinstance(sc.get('sentence_index'), int):
            lst = inv_sc.setdefault(sname, [])
            if sc['sentence_index'] not in lst:
                lst.append(sc['sentence_index'])
    new_sc = _sample_run_skill_challenges(extra_exclude=inv_sc, unit=unit, purpose=purpose, recipient=recipient)

    code = secrets.token_hex(4)
    moment = now()
    entry = {
        'targets': sampled,
        'skill_challenges': new_sc,
        'code': code,
        'turn': cur_turn,
        'large_file': bool(large_file),
        'reason': reason or ('大文件后重锚' if large_file else '长对话重锚'),
        'time': moment,
    }
    if ra_warnings:
        entry['warnings'] = ra_warnings
    state.setdefault('reanchors', []).append(entry)
    state['active_code'] = code
    state['active_read_proof'] = sampled
    state['active_skill_challenges'] = new_sc
    state['turn_count'] = cur_turn
    state['last_reanchor_turn'] = cur_turn
    state['last_reanchor_at'] = moment
    state['reanchor_fresh_for_large_file'] = True
    _save_run_state(rid, state, unit=unit, purpose=purpose, recipient=recipient)
    return {
        'status': 'REANCHORED',
        'run_id': rid,
        'turn_count': cur_turn,
        'last_reanchor_turn': cur_turn,
        'last_reanchor_at': moment,
        'random_code': code,
        'read_proof': sampled,
        'skill_challenges': new_sc,
        'invalidated_codes': list(state['invalidated_codes']),
        'invalidated_anchors': list(inv_anchors),
        'warnings': ra_warnings,
        'must': '旧随机码与旧锚点已作废，请按新随机码与新抽样锚点刷新开工帧：' + ' '.join(x['anchor'] for x in sampled),
    }


def _check_runtime_guards(kind, body, rid, run, turn=None, large_file=False, mutate_run=False, allow_noscript=False, warnings=None, recomputed_skills=None, used_skill_sentences=None, run_state=None, unit='trade', purpose='inquiry', recipient='muse'):
    failures = []

    def fail(code):
        if code not in failures:
            failures.append(code)

    if kind == 'heartbeat':
        return failures
    kb_manifest, kb_st = _kbpack_state(unit=unit, purpose=purpose, recipient=recipient)
    prose = _strip_frontmatter(body)
    boot_line, prose_body = _split_boot_and_body(prose)

    active_run = _merged_run_view(run, run_state) if (run is not None and run_state is not None) else run
    require_boot = kind in STRICT_KBPACK_TYPES or bool(kb_manifest or (active_run and active_run.get('read_proof')) or boot_line)
    if require_boot:
        bfails, boot_skills = _verify_boot_frame(
            boot_line, rid, active_run, kb_manifest, kb_st,
            kind=kind, prose_body=prose_body, allow_noscript=allow_noscript,
            recomputed_skills=recomputed_skills, used_skill_sentences=used_skill_sentences,
        unit=unit, purpose=purpose, recipient=recipient)
        for f in bfails:
            fail(f)
        boot_claim_text, _ = _boot_claim_text_and_skills(
            boot_line,
            kb_manifest=kb_manifest,
            book=scope_book(unit).get('entries', []),
        )
        claim_target = prose_body + ('\n' + boot_claim_text if boot_claim_text else '')
        for f in _check_skill_claims(claim_target, boot_skills):
            fail(f)

    if active_run:
        cur_turn, turn_warnings, turn_invalid = _resolve_turn(active_run, turn=turn, advance=mutate_run, raise_on_negative=False)
        if warnings is not None:
            warnings.extend(turn_warnings)
        if turn_invalid:
            fail('TURN_INVALID')
        last_ra_turn = int(active_run.get('last_reanchor_turn', 0))
        if cur_turn - last_ra_turn >= 8:
            fail(f'REANCHOR_EXPIRED:距上次重锚已达 {cur_turn - last_ra_turn} 轮(≥8轮)，须运行 reanchor')
        if age(active_run.get('last_reanchor_at', active_run.get('started'))) > 26:
            fail('REANCHOR_EXPIRED:重锚已超26小时')
        if large_file and not active_run.get('reanchor_fresh_for_large_file'):
            fail('REANCHOR_EXPIRED:大文件后须运行 reanchor')
        if mutate_run:
            target_state = run_state if run_state is not None else _load_run_state(rid, run, unit=unit, purpose=purpose, recipient=recipient)
            changed = False
            if target_state.get('turn_count') != cur_turn:
                target_state['turn_count'] = cur_turn
                changed = True
            if large_file and target_state.get('reanchor_fresh_for_large_file'):
                target_state['reanchor_fresh_for_large_file'] = False
                changed = True
            if changed:
                _save_run_state(rid, target_state, unit=unit, purpose=purpose, recipient=recipient)
    return failures


def _update_cliche_streak(ratio, hollow_reasons, run_state=None, rid=None, unit='trade', purpose='inquiry', recipient='muse'):
    if run_state is not None:
        prev = int(run_state.get('cliche_streak', 0))
    else:
        path = (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'cliche-streak.json'
        data = read_json(path)
        prev = int(data.get(ENGINE, 0)) if isinstance(data, dict) else 0

    warnings = []
    failed = False
    triggered = (ratio < 0.5) or bool(hollow_reasons)
    streak = prev + 1 if triggered else 0

    if triggered:
        if ratio < 0.5:
            warnings.append(f'CLICHE_WARN:有效信息比 {ratio:.2f} < 0.5（连续 {streak}/3 次）')
        if hollow_reasons:
            warnings.append(f'HOLLOW_CARD_WARN:过程透明卡空洞（{"；".join(hollow_reasons)}，连续 {streak}/3 次）')
        if streak >= 3:
            failed = True

    if run_state is not None and rid:
        run_state['cliche_streak'] = streak
        _save_run_state(rid, run_state, unit=unit, purpose=purpose, recipient=recipient)
    else:
        path = (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'cliche-streak.json'
        data = read_json(path)
        if not isinstance(data, dict):
            data = {}
        data[ENGINE] = streak
        write_json(path, data)
    return warnings, failed


def rules_readiness(body, kind, run=None, run_state=None, allow_noscript=False, unit='trade', purpose='inquiry', recipient='muse'):
    """当前交付的开工规矩读证，复用现有帧、抽查、来源与轮次校验；不持久化就绪。"""
    if kind not in TYPES or kind == 'heartbeat':
        return {'verified': False, 'reason': '心跳与未知类型不能作为开工规矩证明'}
    if ENGINE != 'muse':
        return {'verified': False, 'reason': '本路径只验证 Muse；其他引擎保持原判定'}
    manifest, state = _kbpack_state(unit=unit, purpose=purpose, recipient=recipient)
    line, _ = _split_boot_and_body(_strip_frontmatter(body))
    parsed, errors = _parse_boot_line(line)
    if not parsed or errors or not manifest or not isinstance(state, dict) or state.get('status') != 'READY':
        return {'verified': False, 'reason': '缺少有效当前包和开工帧'}
    if run is None and not (allow_noscript and parsed['run_id'] == 'NO_RUN'):
        return {'verified': False, 'reason': '缺少当前运行记录'}
    failures = _check_runtime_guards(kind, body, parsed['run_id'], run,
        mutate_run=False, allow_noscript=allow_noscript, run_state=run_state, unit=unit, purpose=purpose, recipient=recipient)
    proofs = _parse_read_proofs(parsed['fields'].get('读证', ''))
    core_read = any(manifest.get('anchors', {}).get(anchor, {}).get('file') == 'MUSE-CORE.md'
                    and manifest['anchors'][anchor].get('len', 0) >= 30
                    for anchor, quote in proofs)
    return {'verified': not failures and core_read,
            'reason': '当前规矩读证已核对' if not failures and core_read else '规矩读证未通过',
            'fails': failures, 'run_id': parsed['run_id'], 'draft_sha256': sha(body),
            'kbpack_fingerprint': manifest.get('fingerprint')}


def delivery_context(body, kind, run=None, run_state=None, allow_noscript=False, unit='trade', purpose='inquiry', recipient='muse'):
    ctx = context(unit=unit, purpose=purpose, recipient=recipient)
    ctx['setup_path'] = 'settings-echo' if ctx['setup'] == 'READY' else None
    if ctx['setup'] == 'AWAITING_SETTINGS_ECHO':
        proof = rules_readiness(body, kind, run, run_state, allow_noscript, unit=unit, purpose=purpose, recipient=recipient)
        if proof['verified']:
            ctx['setup'] = 'READY'
            ctx['setup_path'] = 'session-rules-check'
    return ctx


def check(kind, draft, rid, turn=None, large_file=False, unit='trade', purpose='inquiry', recipient='muse'):
    body = Path(draft).read_text(encoding='utf-8')
    warnings = []
    run = valid_run(rid, kind, unit=unit, purpose=purpose, recipient=recipient)
    run_state = _load_run_state(rid, run, unit=unit, purpose=purpose, recipient=recipient) if run else None
    ctx = delivery_context(body, kind, run, run_state, unit=unit, purpose=purpose, recipient=recipient)
    failures = evaluate(kind, body, ctx=ctx, draft_path=draft, unit=unit, purpose=purpose, recipient=recipient)
    if not run:
        failures.append('RUN_UNKNOWN_OR_CHANGED')
    else:
        for f in _check_runtime_guards(kind, body, rid, run, turn=turn, large_file=large_file, mutate_run=True, warnings=warnings, run_state=run_state, unit=unit, purpose=purpose, recipient=recipient):
            if f not in failures:
                failures.append(f)

    ratio = None
    if kind != 'heartbeat':
        _, prose_body = _split_boot_and_body(_strip_frontmatter(body))
        ratio = effective_info_ratio(prose_body)
        hollow_reasons = _hollow_transparency_card(prose_body, kb_active=_kbpack_active(unit=unit, purpose=purpose, recipient=recipient))
        cliche_warnings, cliche_fail = _update_cliche_streak(ratio, hollow_reasons, run_state=run_state, rid=rid if run else None, unit=unit, purpose=purpose, recipient=recipient)
        warnings.extend(cliche_warnings)
        if cliche_fail:
            failures.append('CLICHE_FAIL:连续3次套话或空洞透明卡警告升为FAIL')

    if failures:
        res = {
            'source': ENGINE, 'type': kind, 'run_id': rid, 'draft_sha256': sha(body),
            'fingerprint': fingerprint(unit=unit, purpose=purpose, recipient=recipient), 'time': now(), 'fails': failures,
            'warnings': warnings, 'verdict': 'FAIL',
            'meaning': '机器规则未通过，未签发回执',
        }
        if ratio is not None:
            res['effective_info_ratio'] = round(ratio, 3)
        return res

    run_snapshot = _merged_run_view(run, run_state)
    issued_code = run_snapshot.get('active_code')
    result = {
        'scope': export_identity(unit, purpose, recipient),
        'source': ENGINE, 'type': kind, 'run_id': rid, 'draft_sha256': sha(body), 'fingerprint': fingerprint(unit=unit, purpose=purpose, recipient=recipient),
        'run_sha256': sha(json.dumps(run_snapshot, sort_keys=True)),
        'base_run_sha256': sha(json.dumps(run, sort_keys=True)),
        'boot_code': issued_code,
        'setup_path': ctx.get('setup_path'),
        'run_snapshot': run_snapshot,
        'time': now(), 'fails': failures,
        'warnings': warnings, 'verdict': 'PASS',
        'meaning': '机器规则结果，不是独立审阅或发送批准',
    }
    if ratio is not None:
        result['effective_info_ratio'] = round(ratio, 3)
    result['receipt_id'] = sha(json.dumps(result, sort_keys=True))
    p = (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'receipts' / (result['receipt_id'] + '.json')
    write_json(p, result)
    bundle = {'run': run_snapshot, 'receipt': result, 'draft': body, 'setup_path': result['setup_path']}
    out = inside('outbox/delivery-' + result['receipt_id'] + '.md')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('---\ncategory: 交付物\nsource: ' + ENGINE + '\ncreated_at: ' + now() + '\nunit: ' + unit + '\npurpose: ' + purpose + '\nrecipient: ' + recipient + '\n---\n```json\n' + json.dumps(bundle, ensure_ascii=False, indent=2) + '\n```\n', encoding='utf-8')
    return dict(result, receipt=p.relative_to(ROOT).as_posix(), packet=out.relative_to(ROOT).as_posix())


def verify_noscript_draft(draft, kind=None, unit='trade', purpose='inquiry', recipient='muse'):
    body = Path(draft).read_text(encoding='utf-8')
    try:
        meta = frontmatter(body)
    except ValueError:
        meta = {}
    if not kind:
        kind = meta.get('type') or meta.get('delivery_type') or ('customer' if meta.get('level') in ('L1', 'L2') else None)
    if kind not in TYPES:
        raise ValueError('无回执草稿复算须指定 --type（如 customer / pi / report）')

    prose = _strip_frontmatter(body)
    boot_line, prose_body = _split_boot_and_body(prose)
    parsed, _ = _parse_boot_line(boot_line)
    st_val = (parsed['fields'].get('态') or '').strip() if parsed else ''
    if (
        not parsed
        or '态' in parsed['dup_fields']
        or not re.fullmatch(r'降(?:\(无脚本\)|（无脚本）)', st_val)
    ):
        raise ValueError('仅 态:降(无脚本) 交付允许不带 --receipt 直接复算；其余交付须提供 --receipt 或 --packet')

    b_rid = parsed['run_id']
    run_obj = None
    run_state = None
    rid_for_check = 'NO_RUN'
    if b_rid != 'NO_RUN':
        rid_for_check = b_rid
        run_obj = valid_run(b_rid, kind, unit=unit, purpose=purpose, recipient=recipient)
        if run_obj is not None:
            run_state = _load_run_state(b_rid, run_obj, unit=unit, purpose=purpose, recipient=recipient)

    recomputed_skills = {}
    used_skill_sentences = {}
    ctx = delivery_context(body, kind, run_obj, run_state, allow_noscript=True, unit=unit, purpose=purpose, recipient=recipient)
    failures = evaluate(kind, body, ctx=ctx, draft_path=draft, unit=unit, purpose=purpose, recipient=recipient)
    if b_rid != 'NO_RUN' and not run_obj:
        failures.append('RUN_UNKNOWN_OR_CHANGED')
        for f in _check_runtime_guards(kind, body, rid_for_check, None, mutate_run=False, allow_noscript=False, recomputed_skills=recomputed_skills, used_skill_sentences=used_skill_sentences, unit=unit, purpose=purpose, recipient=recipient):
            if f not in failures:
                failures.append(f)
    else:
        for f in _check_runtime_guards(kind, body, rid_for_check, run_obj, mutate_run=False, allow_noscript=True, recomputed_skills=recomputed_skills, used_skill_sentences=used_skill_sentences, run_state=run_state, unit=unit, purpose=purpose, recipient=recipient):
            if f not in failures:
                failures.append(f)

    warnings = []
    ratio = None
    if kind != 'heartbeat':
        ratio = effective_info_ratio(prose_body)
        hollow_reasons = _hollow_transparency_card(prose_body, kb_active=_kbpack_active(unit=unit, purpose=purpose, recipient=recipient))
        if ratio < 0.5:
            warnings.append(f'CLICHE_WARN:有效信息比 {ratio:.2f} < 0.5')
        if hollow_reasons:
            warnings.append(f'HOLLOW_CARD_WARN:过程透明卡空洞（{"；".join(hollow_reasons)}）')

    if failures:
        res = {
            'source': ENGINE, 'type': kind, 'run_id': rid_for_check, 'draft_sha256': sha(body),
            'fingerprint': fingerprint(unit=unit, purpose=purpose, recipient=recipient), 'time': now(), 'fails': failures,
            'warnings': warnings, 'verdict': 'FAIL',
            'meaning': '本地机器复算未通过，未签发回执',
        }
        if ratio is not None:
            res['effective_info_ratio'] = round(ratio, 3)
        if any(f.startswith('CHALLENGE_EXPIRED') for f in failures) and _kbpack_active(unit=unit, purpose=purpose, recipient=recipient):
            ch_st = kbpack.challenge_status(kbpack.load_manifest(unit=unit, purpose=purpose, recipient=recipient), unit=unit, purpose=purpose, recipient=recipient)
            if ch_st is not None:
                res['max_used_seq'] = ch_st.get('max_used_seq')
                res['next_challenge_seq'] = ch_st.get('next_seq')
                res['redo_hint'] = f'请改取 outbox/used-challenges.md 台账中最大题号({ch_st.get("max_used_seq")})之后的下一题（第 {ch_st.get("next_seq")} 题）重新开工并追加台账'
                if ch_st.get('low'):
                    res['reexport_hint'] = ch_st.get('hint')
        return res

    result = {
        'scope': export_identity(unit, purpose, recipient),
        'source': ENGINE, 'type': kind, 'run_id': rid_for_check, 'draft_sha256': sha(body),
        'fingerprint': fingerprint(unit=unit, purpose=purpose, recipient=recipient), 'noscript_recomputed': True, 'time': now(),
        'setup_path': ctx.get('setup_path'),
        'fails': [], 'warnings': warnings, 'verdict': 'PASS',
        'meaning': '本地机器复算通过并签发回执；仍需人工独立审查',
    }
    if recomputed_skills:
        result['recomputed_skills'] = recomputed_skills
    if ratio is not None:
        result['effective_info_ratio'] = round(ratio, 3)
    result['receipt_id'] = sha(json.dumps(result, sort_keys=True))
    p = (export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'receipts' / (result['receipt_id'] + '.json')
    write_json(p, result)
    if run_obj is not None:
        run_state['noscript_verified'] = True
        run_state['noscript_receipt_id'] = result['receipt_id']
        old_code = run_state.get('active_code') or run_obj.get('random_code')
        if old_code and old_code not in run_state.setdefault('invalidated_codes', []):
            run_state['invalidated_codes'].append(old_code)
        run_state['active_code'] = None
        if used_skill_sentences:
            run_state.setdefault('used_skill_challenges', {}).update(used_skill_sentences)
            inv_sc = run_state.setdefault('invalidated_skill_challenges', {})
            for sname, sidx in used_skill_sentences.items():
                if sidx not in inv_sc.setdefault(sname, []):
                    inv_sc[sname].append(sidx)
        _save_run_state(b_rid, run_state, unit=unit, purpose=purpose, recipient=recipient)
    else:
        _consume_noscript_challenge(parsed['code'], result['receipt_id'], result['draft_sha256'], used_skill_sentences=used_skill_sentences, unit=unit, purpose=purpose, recipient=recipient)
    out = dict(result, receipt=p.relative_to(ROOT).as_posix())
    if run_obj is None and _kbpack_active(unit=unit, purpose=purpose, recipient=recipient):
        ch_st = kbpack.challenge_status(kbpack.load_manifest(unit=unit, purpose=purpose, recipient=recipient), unit=unit, purpose=purpose, recipient=recipient)
        if ch_st is not None:
            out['challenges'] = ch_st
            if ch_st.get('low'):
                out['reexport_hint'] = ch_st['hint']
    return out


def verify(receipt, draft, unit='trade', purpose='inquiry', recipient='muse'):
    r = read_json(Path(receipt))
    rid = r.get('receipt_id', '')
    hashed = dict(r)
    hashed.pop('receipt_id', None)
    failures = []
    if not re.fullmatch(r'[a-f0-9]{64}', rid) or sha(json.dumps(hashed, sort_keys=True)) != rid:
        failures.append('RECEIPT_TAMPERED')
    if read_json((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'receipts' / (rid + '.json')) != r:
        failures.append('RECEIPT_UNREGISTERED')
    base_run = valid_run(r.get('run_id'), r.get('type'), unit=unit, purpose=purpose, recipient=recipient)
    snapshot = r.get('run_snapshot')
    if isinstance(snapshot, dict):
        base_ok = (
            bool(base_run)
            and (not r.get('base_run_sha256') or sha(json.dumps(base_run, sort_keys=True)) == r.get('base_run_sha256'))
            and snapshot.get('run_id') == base_run.get('run_id')
            and snapshot.get('type') == base_run.get('type')
            and snapshot.get('source', 'muse') == base_run.get('source', 'muse')
            and snapshot.get('started') == base_run.get('started')
            and snapshot.get('fingerprint') == base_run.get('fingerprint')
            and snapshot.get('kbpack_fingerprint') == base_run.get('kbpack_fingerprint')
            and snapshot.get('random_code') == base_run.get('random_code')
        )
        if not base_ok or sha(json.dumps(snapshot, sort_keys=True)) != r.get('run_sha256'):
            failures.append('RUN_UNKNOWN_OR_CHANGED')
            run_for_check = None
        else:
            if 'boot_code' in r and r.get('boot_code') != snapshot.get('active_code'):
                failures.append('BOOT_CODE_MISMATCH')
            run_for_check = snapshot
    else:
        if not base_run or sha(json.dumps(base_run, sort_keys=True)) != r.get('run_sha256'):
            failures.append('RUN_UNKNOWN_OR_CHANGED')
            run_for_check = None
        else:
            run_for_check = base_run
    body = Path(draft).read_text(encoding='utf-8')
    if sha(body) != r.get('draft_sha256'):
        failures.append('DRAFT_CHANGED')
    if fingerprint(unit=unit, purpose=purpose, recipient=recipient) != r.get('fingerprint'):
        failures.append('CANON_CHANGED')
    if r.get('type') not in TYPES or r.get('verdict') != 'PASS':
        failures.append('INVALID_RECEIPT')
    else:
        failures += evaluate(r['type'], body, ctx=delivery_context(body, r['type'], run_for_check, unit=unit, purpose=purpose, recipient=recipient), draft_path=draft, unit=unit, purpose=purpose, recipient=recipient)
        if run_for_check:
            for f in _check_runtime_guards(r['type'], body, r.get('run_id'), run_for_check, mutate_run=False, unit=unit, purpose=purpose, recipient=recipient):
                if f not in failures:
                    failures.append(f)
    return {'verdict': 'FAIL' if failures else 'PASS', 'fails': failures, 'meaning': '本地机器复算；仍需人工独立审查'}


def verify_packet(packet, unit='trade', purpose='inquiry', recipient='muse'):
    body = Path(packet).read_text(encoding='utf-8')
    meta = validate_item(body)
    if meta['category'] != '交付物':
        raise ValueError('不是交付物证据包')
    bundle = json_block(body)
    run = bundle.get('run')
    r = bundle['receipt']
    draft = bundle['draft']
    failures = []
    if any(meta.get(k, default) != value for k,value,default in (('unit',unit,'trade'),('purpose',purpose,'inquiry'),('recipient',recipient,'muse'))):
        failures.append('SCOPE_MISMATCH')
    if meta.get('source') != r.get('source', 'muse') or r.get('source', 'muse') != (run or {}).get('source', 'muse') or meta.get('source') != ENGINE:
        failures.append('SOURCE_MISMATCH')
    data = dict(r)
    rid = data.pop('receipt_id', None)
    if sha(json.dumps(data, sort_keys=True)) != rid:
        failures.append('RECEIPT_TAMPERED')
    if not run or run.get('run_id') != r.get('run_id') or run.get('type') != r.get('type') or age(run.get('started')) > 26:
        failures.append('RUN_UNKNOWN_OR_CHANGED')
    if sha(json.dumps(run, sort_keys=True)) != r.get('run_sha256'):
        failures.append('RUN_TAMPERED')
    if 'boot_code' in r and run and r.get('boot_code') != run.get('active_code'):
        failures.append('BOOT_CODE_MISMATCH')
    if sha(draft) != r.get('draft_sha256'):
        failures.append('DRAFT_CHANGED')
    if r.get('fingerprint') != fingerprint(unit=unit, purpose=purpose, recipient=recipient) or (run or {}).get('fingerprint') != fingerprint(unit=unit, purpose=purpose, recipient=recipient):
        failures.append('CANON_CHANGED')
    if r.get('verdict') != 'PASS' or r.get('type') not in TYPES:
        failures.append('INVALID_RECEIPT')
    else:
        failures += evaluate(r['type'], draft, ctx=delivery_context(draft, r['type'], run, unit=unit, purpose=purpose, recipient=recipient), draft_path=packet, unit=unit, purpose=purpose, recipient=recipient)
        if run or r.get('type') in STRICT_KBPACK_TYPES:
            for f in _check_runtime_guards(r['type'], draft, r.get('run_id'), run, mutate_run=False, unit=unit, purpose=purpose, recipient=recipient):
                if f not in failures:
                    failures.append(f)
    result = {'verdict': 'FAIL' if failures else 'PASS', 'fails': failures, 'receipt_id': rid, 'meaning': '本地证据包复算，记录来自云端交回，未证明平台身份或人工批准'}
    append((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'packet-verification.jsonl', dict(result, time=now(), packet_sha256=sha(body)))
    return result


def selftest(unit='trade', purpose='inquiry', recipient='muse'):
    book = scope_book(unit)['entries']
    results = []
    ctx = {'fresh': True, 'setup': 'READY', 'backlog': False, 'main': ''}
    sample_base = (
        '---\nlevel: L2\nhuman_review: pending\n---\n'
        '结论：建议核对 Demo Trading LLC 对样品产品的电压与包装要求。\n'
        '过程透明卡\n'
        '读了什么：os/muse/kbpack/trade-rules.md、trade/流程卡.md\n'
        '做了什么：核对客户来信并起草无数字确认回复\n'
        '证据：trade/company-profile/product-master.md\n'
        '未核实项：目标市场插头规格与首单数量待核\n'
    )
    for entry in book:
        case = dict(ctx)
        case.update(entry.get('context', {}))
        bad = sample_base + entry.get('injection', '')
        if entry['id'] == 'E06':
            bad = sample_base.replace('human_review: pending\n', '')
        if entry['id'] == 'E10':
            bad = sample_base.replace('过程透明卡', '交付说明')
        good = evaluate('customer', sample_base, ctx, unit=unit, purpose=purpose, recipient=recipient)
        caught = evaluate('customer', bad, case, unit=unit, purpose=purpose, recipient=recipient)
        results.append({'id': entry['id'], 'pass': not good and entry['id'] in caught})
    result = {'time': now(), 'passed': sum(r['pass'] for r in results), 'total': len(results), 'results': results}
    write_json((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'selftest.json', result)
    return result


def heartbeat(unit='trade', purpose='inquiry', recipient='muse'):
    result = selftest(unit=unit, purpose=purpose, recipient=recipient)
    from health import exam_records
    ch_st = kbpack.challenge_status(unit=unit, purpose=purpose, recipient=recipient) if _kbpack_active(unit=unit, purpose=purpose, recipient=recipient) else None
    data = {
        'time': now(), 'setup': setup_status(unit=unit, purpose=purpose, recipient=recipient), 'sync': sync_status(unit=unit, purpose=purpose, recipient=recipient), 'backlog': backlog(unit=unit), 'selftest': result,
        'receipts': [read_json(p) for p in sorted(((export_state(unit=unit, purpose=purpose, recipient=recipient) / 'muse-gate') / 'receipts').glob('*.json')) if age(read_json(p).get('time')) <= 24],
        'training_answers': [r for r in exam_records(unit=unit) if age(r.get('time')) <= 168],
        'training_result': '待独立核验；自测不计正式通过率',
    }
    if ch_st is not None:
        data['challenges'] = ch_st
        if ch_st.get('low'):
            data['reexport_hint'] = ch_st['hint']
    write_json(export_state(unit,purpose,recipient) / (ENGINE + '-heartbeat.json'), data)
    out = inside('outbox/heartbeat-' + stamp() + '.md')
    out.parent.mkdir(parents=True, exist_ok=True)
    body = '---\ncategory: 心跳\nsource: ' + ENGINE + '\ncreated_at: ' + now() + '\nunit: ' + unit + '\npurpose: ' + purpose + '\nrecipient: ' + recipient + '\n---\n```json\n' + json.dumps(data, ensure_ascii=False, indent=2) + '\n```\n'
    out.write_text(body, encoding='utf-8')
    ret = {'heartbeat': out.relative_to(ROOT).as_posix(), 'selftest': result}
    if ch_st is not None:
        ret['challenges'] = ch_st
        if ch_st.get('low'):
            ret['reexport_hint'] = ch_st['hint']
    return ret


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('start')
    a.add_argument('--type', choices=TYPES, required=True)
    a.add_argument('--skills', help='可选，逗号分隔的命中技能名；不传时为全部已安装技能生成随机句序号')
    a = sub.add_parser('check')
    a.add_argument('--type', choices=TYPES, required=True)
    a.add_argument('--draft', required=True)
    a.add_argument('--run', required=True)
    a.add_argument('--turn', type=int)
    a.add_argument('--large-file', action='store_true')
    a = sub.add_parser('reanchor')
    a.add_argument('--run', required=True)
    a.add_argument('--turn', type=int)
    a.add_argument('--large-file', action='store_true')
    a.add_argument('--reason', default='')
    a = sub.add_parser('verify')
    a.add_argument('--receipt')
    a.add_argument('--draft')
    a.add_argument('--packet')
    a.add_argument('--type', choices=TYPES)
    for name in ('selftest', 'status', 'heartbeat'):
        sub.add_parser(name)
    for parser in sub.choices.values():
        parser.add_argument('--unit', default=None)
        parser.add_argument('--purpose', choices=['inquiry','quote'], default='inquiry')
        parser.add_argument('--recipient', default='muse')
        parser.add_argument('--engine', choices=['claude', 'codex', 'gemini', 'muse', 'grok'], default='muse')
    a = parse_export_args(p, write=lambda a: a.cmd != "status")
    global ENGINE
    ENGINE = a.engine
    export_identity(a.unit, a.purpose, a.recipient)
    if a.cmd == 'start':
        result = start(a.type, skills=a.skills, unit=a.unit, purpose=a.purpose, recipient=a.recipient)
    elif a.cmd == 'check':
        result = check(a.type, a.draft, a.run, turn=a.turn, large_file=a.large_file, unit=a.unit, purpose=a.purpose, recipient=a.recipient)
    elif a.cmd == 'reanchor':
        result = reanchor(a.run, turn=a.turn, large_file=a.large_file, reason=a.reason, unit=a.unit, purpose=a.purpose, recipient=a.recipient)
    elif a.cmd == 'verify':
        if a.packet:
            result = verify_packet(a.packet, unit=a.unit, purpose=a.purpose, recipient=a.recipient)
        elif a.receipt and a.draft:
            result = verify(a.receipt, a.draft, unit=a.unit, purpose=a.purpose, recipient=a.recipient)
        elif a.draft:
            result = verify_noscript_draft(a.draft, kind=a.type, unit=a.unit, purpose=a.purpose, recipient=a.recipient)
        else:
            raise ValueError('verify 需要 --packet、--receipt 与 --draft，或 态:降(无脚本) 的 --draft')
    elif a.cmd == 'selftest':
        result = selftest(unit=a.unit, purpose=a.purpose, recipient=a.recipient)
    elif a.cmd == 'status':
        result = setup_status(unit=a.unit, purpose=a.purpose, recipient=a.recipient)
    else:
        result = heartbeat(unit=a.unit, purpose=a.purpose, recipient=a.recipient)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(result.get('verdict') == 'FAIL' or result.get('status') in ('DRIFT', 'AWAITING_SETTINGS_ECHO', 'MANAGED_SETTINGS_FALLBACK', 'MANAGED_SETTINGS_OUTSIDE_CHANGED') or ('total' in result and result['passed'] != result['total']))


if __name__ == '__main__':
    sys.exit(main_guard(main))
