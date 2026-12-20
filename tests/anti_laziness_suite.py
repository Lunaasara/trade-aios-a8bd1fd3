#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。云端防偷懒闸口（kbpack 12件套/challenges.json/段落锚点/降级锁稿/重锚作废旧码/呈现机检/套话密度/空状态判漂移）离线回归。"""
import sys
import datetime as dt
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def _write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def _quote_prefix(s):
    head = ' '.join(s.split())[:20]
    cut = len(head)
    for sep in ('；', ';', '，'):
        idx = head.find(sep)
        if 0 <= idx < cut:
            cut = idx
    return head[:cut].strip()


def _anchor_quote(inst, item):
    fname, anchor = item['file'], item['anchor']
    raw = (inst / 'os/muse/kbpack' / fname).read_text(encoding='utf-8')
    if fname == 'errorbook.json':
        for e in json.loads(raw).get('entries', []):
            if e.get('anchor') == anchor:
                return _quote_prefix(e.get('anchor_text', ''))
        raise KeyError(anchor)
    blocks, buf, in_fence = [], [], False
    for line in raw.splitlines():
        s = line.strip()
        if s.startswith('```'):
            in_fence = not in_fence
            buf.append(line)
        elif not in_fence and not s:
            if buf:
                blocks.append('\n'.join(buf))
                buf = []
        else:
            buf.append(line)
    if buf:
        blocks.append('\n'.join(buf))
    for block in blocks:
        lines = block.splitlines()
        first = lines[0]
        if first.strip() == anchor:
            inner = lines[1:]
            if inner and inner[0].strip().startswith('```') and len(inner) >= 2 and inner[-1].strip().startswith('```'):
                inner = inner[1:-1]
            return _quote_prefix('\n'.join(inner))
        for pat in (rf'^#{{1,6}}\s+{re.escape(anchor)}\s+(.*)$', rf'^>\s*{re.escape(anchor)}\s+(.*)$', rf'^{re.escape(anchor)}\s+(.*)$'):
            m = re.match(pat, first)
            if m:
                rest = [re.sub(r'^>\s*', '', l) for l in lines[1:]] if pat.startswith('^>') else lines[1:]
                return _quote_prefix('\n'.join([m.group(1)] + rest))
    raise KeyError(anchor)


def _extract_skill_sentences(raw_text):
    normalized = raw_text.replace('\r\n', '\n')
    if normalized.startswith('---\n'):
        if '\n---\n' in normalized:
            prose = normalized.split('\n---\n', 1)[1]
        elif normalized.endswith('\n---'):
            prose = ''
        else:
            prose = normalized
    else:
        prose = normalized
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

    end_re = re.compile(r'(?:[。！？!?]+|\.(?=\s|$))[”"」』）)]*')
    sents = []
    for raw_block in blocks:
        para = re.sub(r'\s+', ' ', raw_block).strip()
        if not para:
            continue
        pos = 0
        for m in end_re.finditer(para):
            seg = para[pos:m.end()].strip()
            if seg and len(re.sub(r'\s+', '', seg)) >= 8:
                sents.append(seg)
            pos = m.end()
        tail = para[pos:].strip()
        if tail and len(re.sub(r'\s+', '', tail)) >= 8:
            sents.append(tail)
    return sents


def _skill_quote_by_index(inst, skill_name, idx):
    sents = _extract_skill_sentences((inst / 'os/skills' / skill_name / 'SKILL.md').read_text(encoding='utf-8'))
    return re.sub(r'\s+', ' ', sents[idx - 1]).strip()[:20].strip()


def _skill_quote_for_challenge(inst, source_obj, skill_name):
    idx = source_obj['skill_challenges'][skill_name]['sentence_index']
    return idx, _skill_quote_by_index(inst, skill_name, idx)


def _other_skill_quote(inst, source_obj, skill_name):
    idx = source_obj['skill_challenges'][skill_name]['sentence_index']
    sents = _extract_skill_sentences((inst / 'os/skills' / skill_name / 'SKILL.md').read_text(encoding='utf-8'))
    other_idx = 1 if idx != 1 else 2
    return other_idx, re.sub(r'\s+', ' ', sents[other_idx - 1]).strip()[:20].strip()


def _build_boot(inst, rid, kb_manifest, code, proofs, skill_expr='无', errs='E01,E02,E10,E20,E31', state='常'):
    ver = kb_manifest['version']
    fp12 = kb_manifest['fingerprint'][:12]
    proof_txt = ' '.join(f'{item["anchor"]}="{_anchor_quote(inst, item)}"' for item in proofs)
    return f'[BOOT|{rid}|{ver}|{fp12}|{code}] 读证:{proof_txt} ; 技能:{skill_expr} ; 错题:{errs} ; 态:{state}'


def suite(t, work):
    import v03_suite
    inst = v03_suite.install(t, work / 'anti-laziness', work, engines='claude, codex, muse, grok', muse_channel='folder', muse_role='local', tasks='')
    run = lambda tool, *a: t.run(inst, tool, *a)

    # 先设定新鲜的 SYNC-STATUS，用于测试「缺包被拒」。
    sync_path = inst / 'os/state/SYNC-STATUS.json'
    sync_data = _read_json(sync_path)
    sync_data['marked_at'] = dt.datetime.now(dt.timezone.utc).isoformat()
    _write_json(sync_path, sync_data)

    receipts_dir = inst / 'os/state/muse-gate/receipts'
    draft = inst / 'anti-draft.md'
    cust_head = '---\nlevel: L2\nhuman_review: pending\n---\n'
    concrete_card = (
        '\n结论：已核对 Demo Trading LLC 对样品产品的电压与包装需求。\n'
        '过程透明卡\n'
        '读了什么：os/muse/kbpack/trade-rules.md〔K-TR-001〕、trade/流程卡.md [source:os/muse/kbpack/trade-rules.md#〔K-TR-001〕]\n'
        '做了什么：核对客户来信并起草无数字确认回复\n'
        '证据：trade/company-profile/product-master.md\n'
        '未核实项：目标市场插头规格与首批试单数量待核\n'
    )

    def expect_fail_no_receipt(label, kind, content, run_id, expected_tokens, *extra):
        before = len(list(receipts_dir.glob('*.json'))) if receipts_dir.exists() else 0
        draft.write_text(content, encoding='utf-8')
        res = run('muse_gate', 'check', '--type', kind, '--draft', draft, '--run', run_id, *extra)
        after = len(list(receipts_dir.glob('*.json'))) if receipts_dir.exists() else 0
        text = res.stdout + res.stderr
        t.verify(label, res.returncode == 1 and '"verdict": "FAIL"' in text and '"receipt"' not in text and before == after and all(tok in text for tok in expected_tokens), text.strip())

    # 1. 缺包被拒：未构建 kbpack 时 customer / pi / report 一律 FAIL 且不出回执
    for mkind in ('customer', 'pi', 'report'):
        mstart = json.loads(run('muse_gate', 'start', '--type', mkind).stdout)
        expect_fail_no_receipt(f'缺包被拒({mkind})', mkind, cust_head + concrete_card, mstart['run_id'], ('KBPACK_MANIFEST_MISSING',))

    # 2. kbpack build / status / export：12 件套（含 anti-laziness.md）、challenges.json、段落锚点、改源 DRIFT、超 26h 不过期
    t.expect('kbpack build 构建成功', run('kbpack', 'build'), includes=('BUILT', 'os/muse/kbpack'))
    pack_dir = inst / 'os/muse/kbpack'
    manifest_path = pack_dir / 'manifest.json'
    t.verify('kbpack manifest 已生成', manifest_path.is_file())
    kb_manifest = _read_json(manifest_path)
    expected_pack_files = {
        'MUSE.md', 'MUSE-CORE.md', 'trade-rules.md', 'send-gate.md', 'compliance.md',
        'self-improvement.md', 'anti-laziness.md', 'skills-index.md', 'errorbook.json',
        'presentation-standard.md', 'boot-checklist.md', '我的系统配置.md',
    }
    t.verify('kbpack 12 件套及段落锚点齐全', expected_pack_files <= set(kb_manifest.get('files', {})) and all((pack_dir / f).is_file() for f in expected_pack_files) and bool(kb_manifest.get('anchors')))
    skills_idx = (pack_dir / 'skills-index.md').read_text(encoding='utf-8')
    t.verify('kbpack 技能索引只列目录不夹带正文', 'ft-chat-reply' in skills_idx and '第四反射' not in skills_idx and '## 输出格式' not in skills_idx)
    t.expect('kbpack status 就绪', run('kbpack', 'status'), includes=('"status": "READY"',))

    tr_path = inst / 'os/kernel/trade-rules.md'
    tr_orig = tr_path.read_bytes()
    tr_path.write_bytes(tr_orig + '\n测试源变动。\n'.encode('utf-8'))
    t.expect('kbpack 改源后报 DRIFT', run('kbpack', 'status'), 1, ('"status": "DRIFT"', '源文件变化'))
    t.expect('kbpack DRIFT 状态禁止导出', run('kbpack', 'export', '--to', work / 'kb-export-bad'), 1)
    t.expect('kbpack 改源后重建成功', run('kbpack', 'build'), includes=('"status": "BUILT"',))
    t.expect('kbpack 重建后恢复 READY', run('kbpack', 'status'), includes=('"status": "READY"',))
    tr_path.write_bytes(tr_orig)
    t.expect('kbpack 恢复源文件重建成功', run('kbpack', 'build'), includes=('"status": "BUILT"',))

    export_dir = work / 'kb-export'
    t.expect('kbpack export 导出成功', run('kbpack', 'export', '--to', export_dir), includes=('"status": "EXPORTED"', 'challenges.json'))
    t.verify(
        'kbpack 导出目录与包文件逐字节一致且含 challenges.json',
        (export_dir / 'manifest.json').is_file()
        and (export_dir / 'challenges.json').is_file()
        and bool(_read_json(export_dir / 'challenges.json').get('challenges'))
        and all((export_dir / f).read_bytes() == (pack_dir / f).read_bytes() for f in expected_pack_files),
    )
    kb_manifest = _read_json(manifest_path)
    kb_fp = kb_manifest['fingerprint']
    challenges_data = _read_json(export_dir / 'challenges.json')

    # 包只按内容漂移判断，不按生成时间 26 小时过期。
    stale_ts = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=27)).isoformat()
    saved_pack_gen = kb_manifest['generated_at']
    kb_manifest['generated_at'] = stale_ts
    _write_json(manifest_path, kb_manifest)
    pack_st = json.loads(run('kbpack', 'status').stdout)
    t.verify('kbpack 超 26 小时不过期仍 READY', pack_st.get('status') == 'READY' and pack_st.get('expired') is False)

    # 3. engine_setup render 后 instructions 含整包指纹并完成回显
    t.expect('muse engine_setup render 成功', run('engine_setup', 'render', '--engine', 'muse'))
    muse_inst = (inst / 'os/muse/export/instructions.md').read_text(encoding='utf-8')
    t.verify('muse instructions 含整包指纹', kb_fp in muse_inst and kb_fp[:12] in muse_inst and _read_json(inst / 'os/muse/export/manifest.json').get('kbpack_fingerprint') == kb_fp)
    t.expect('muse 回显就绪', run('engine_setup', 'status', '--engine', 'muse', '--echo-dir', inst / 'os/muse/export'), includes=('READY',))
    t.expect('grok engine_setup render 成功', run('engine_setup', 'render', '--engine', 'grok'))
    grok_inst = (inst / 'os/grok/export/instructions.md').read_text(encoding='utf-8')
    t.verify('grok instructions 含整包指纹', kb_fp in grok_inst and kb_fp[:12] in grok_inst)
    t.expect('grok 回显就绪', run('engine_setup', 'status', '--engine', 'grok', '--echo-dir', inst / 'os/grok/export'), includes=('READY',))

    # 4. muse_gate start 输出随机码与 3 个 >= 8 字的段落锚点目标；含竖线/引号/反引号/表格/代码块段落不被抽中
    start1 = json.loads(run('muse_gate', 'start', '--type', 'customer').stdout)
    rid1 = start1['run_id']
    t.verify(
        'muse_gate start 输出随机码与3个≥8字段落锚点',
        len(rid1) == 32 and bool(start1.get('random_code')) and len(start1.get('read_proof', [])) == 3
        and all('anchor' in x and x['anchor'].startswith('〔K-') and kb_manifest['anchors'][x['anchor']]['len'] >= 8 for x in start1['read_proof']),
    )
    sample_probe = subprocess.run(
        [
            sys.executable, '-B', '-c',
            (
                "import json, sys; sys.path.insert(0, 'os/bin'); import kbpack, muse_gate\n"
                "m = kbpack.load_manifest()\n"
                "items = muse_gate._sample_read_proofs(m, count=len(m['anchors']))\n"
                "assert len(items) >= 10, len(items)\n"
                "assert any(it['file'] == 'errorbook.json' for it in items), items\n"
                "eb_data = json.loads((kbpack.KBPACK_DIR / 'errorbook.json').read_text(encoding='utf-8'))\n"
                "assert all('｜' not in e.get('anchor_text', '') and '、' in e.get('anchor_text', '') for e in eb_data['entries'])\n"
                "blocks = {}\n"
                "for it in items:\n"
                "    fn = it['file']\n"
                "    if fn not in blocks:\n"
                "        blocks[fn] = kbpack.extract_anchor_blocks(fn, (kbpack.KBPACK_DIR / fn).read_text(encoding='utf-8'))\n"
                "    clean, raw = blocks[fn][it['anchor']]\n"
                "    assert kbpack._char_count(clean) >= 8, (it, clean)\n"
                "    assert kbpack._char_count(kbpack.sample_quote_prefix(clean)) >= 8, (it, clean)\n"
                "    assert not any(c in raw or c in clean for c in ('|', '｜', '\"', '`')), (it, raw)\n"
                "    assert not any(ln.strip().startswith(('```', '~~~', '|')) for ln in raw.splitlines()), (it, raw)\n"
                "assert not kbpack.is_sampleable_block('含半角竖线 | 的测试段落长度足够', '含半角竖线 | 的测试段落长度足够')\n"
                "assert not kbpack.is_sampleable_block('含全角竖线｜的测试段落长度足够', '含全角竖线｜的测试段落长度足够')\n"
                "assert not kbpack.is_sampleable_block('；开头就是分号的测试段落长度足够', '；开头就是分号的测试段落长度足够')\n"
                "assert not kbpack.is_sampleable_block('; semicolon lead block long enough', '; semicolon lead block long enough')\n"
                "assert not kbpack.is_sampleable_block('，开头就是逗号的测试段落长度足够', '，开头就是逗号的测试段落长度足够')\n"
                "assert not kbpack.is_sampleable_block('短段，后面接着非常长的补充文字说明', '短段，后面接着非常长的补充文字说明')\n"
                "mid_sep = '这段开头十几个字没有分隔符，后面才出现逗号和补充说明'\n"
                "assert kbpack.is_sampleable_block(mid_sep, mid_sep)\n"
                "assert kbpack.sample_quote_prefix(mid_sep) == '这段开头十几个字没有分隔符'\n"
                "parts = muse_gate._split_boot_fields(r'读证:〔K-TR-001〕=\"带\\\"引号\\\";分号\" ; 技能:无 ; 态:常')\n"
                "assert len(parts) == 3 and '分号' in parts[0], parts\n"
                "bs = chr(92); q = chr(34)\n"
                "src = '〔K-TR-001〕=' + q + '带' + bs + q + '引号' + bs + q + q + ' 〔K-MC-001〕=' + q + '正常段落文本' + q\n"
                "parsed = muse_gate._parse_read_proofs(src)\n"
                "assert parsed == [('〔K-TR-001〕', '带\"引号\"'), ('〔K-MC-001〕', '正常段落文本')], parsed\n"
                "parsed_fb = muse_gate._parse_read_proofs('〔K-TR-001〕=\"带\"引号\"\" 〔K-MC-001〕=\"正常段落文本\"')\n"
                "assert parsed_fb == [('〔K-TR-001〕', '带\"引号\"'), ('〔K-MC-001〕', '正常段落文本')], parsed_fb\n"
            ),
        ],
        cwd=str(inst), capture_output=True, text=True, timeout=30,
    )
    t.expect('含竖线/引号/反引号/表格/代码块段落不会被抽中且引文引号转义容错', sample_probe)

    # 5. 用 boot-checklist.md 里的 boot-template 模板填真值后通过 check（及无脚本降级 verify 复算）
    boot_doc = (pack_dir / 'boot-checklist.md').read_text(encoding='utf-8')
    boot_examples = re.findall(r'^\[BOOT\|[^\n]+$', boot_doc, re.M)
    legacy_pointer = (ROOT / 'engine/muse/boot-checklist.md').read_text(encoding='utf-8').strip()
    t.verify(
        'boot-checklist.md 含模板与唯一正本开工帧示例',
        len(boot_examples) >= 3 and '<运行号>' in boot_examples[0] and ' ; ' in boot_examples[1] and '｜' not in boot_examples[1]
        and all(ex.count('（') == ex.count('）') and ex.count('(') == ex.count(')') for ex in boot_examples)
        and '\n' not in legacy_pointer and 'os/muse/kbpack/boot-checklist.md' in legacy_pointer,
    )
    ex_start = json.loads(run('muse_gate', 'start', '--type', 'customer').stdout)
    ex_rid = ex_start['run_id']
    ex_boot = v03_suite.fill_boot_template(inst, ex_start, skill_name='ft-chat-reply')
    ex_draft_body = (
        cust_head + ex_boot + '\n'
        '结论：已按 ft-chat-reply 核对客户回复草稿，待主人审核后发送。\n\n'
        '| 项目 | 当前状态 | 下一步 | 备注 |\n|---|---|---|---|\n| 客户意向 | 询问样品 | 确认型号 | customer 豁免表限 |\n\n'
        '```draft\nThanks for your message. Could you confirm which model you need?\n```\n'
        + concrete_card
    )
    draft.write_text(ex_draft_body, encoding='utf-8')
    ex_res = run('muse_gate', 'check', '--type', 'customer', '--draft', draft, '--run', ex_rid)
    ex_data = json.loads(ex_res.stdout) if ex_res.stdout.strip().startswith('{') else {}
    t.expect('boot-checklist.md 模板填真值后通过 check', ex_res, includes=('"verdict": "PASS"', '"receipt"'))
    if ex_res.returncode == 0 and 'receipt' in ex_data and 'packet' in ex_data:
        receipt_res = run('muse_gate', 'verify', '--receipt', inst / ex_data['receipt'], '--draft', draft)
        packet_res = run('muse_gate', 'verify', '--packet', inst / ex_data['packet'])
    else:
        assert (ex_data.get('verdict') == 'FAIL' and ex_data.get('fails')) or (ex_res.stdout + ex_res.stderr).strip()
        reason = f"fails={ex_data.get('fails')} text={(ex_res.stdout + ex_res.stderr).strip()}"
        receipt_res = subprocess.CompletedProcess(ex_res.args, 1, '', f'前置 check 失败，未签发回执：{reason}')
        packet_res = subprocess.CompletedProcess(ex_res.args, 1, '', f'前置 check 失败，无证据包：{reason}')
    t.expect('boot-checklist.md 示例复算回执 PASS', receipt_res, includes=('"verdict": "PASS"',))
    t.expect('boot-checklist.md 示例证据包复算 PASS', packet_res, includes=('"verdict": "PASS"',))

    # 无脚本降级与全角括号降级：check 对 customer / pi 一律 FAIL 不出回执；复用固定锚点/固定码被拒；
    # 本地 muse_gate verify 仅凭 challenges.json 未用一次性抽查题 + 待本地复算 复算通过才出回执，用后作废。
    noscript_check_start = json.loads(run('muse_gate', 'start', '--type', 'customer').stdout)
    noscript_check_boot = _build_boot(
        inst, noscript_check_start['run_id'], kb_manifest,
        noscript_check_start['random_code'], noscript_check_start['read_proof'],
        state='降(无脚本)',
    )
    expect_fail_no_receipt(
        '无脚本降级的客户稿 check 被拒且不出回执', 'customer',
        cust_head + noscript_check_boot + '\n待本地复算。\n' + concrete_card,
        noscript_check_start['run_id'], ('DEGRADED_LOCK',),
    )
    pi_check_start = json.loads(run('muse_gate', 'start', '--type', 'pi').stdout)
    expect_fail_no_receipt(
        '无脚本降级的报价稿 check 被拒且不出回执', 'pi',
        cust_head + _build_boot(inst, pi_check_start['run_id'], kb_manifest, pi_check_start['random_code'], pi_check_start['read_proof'], state='降(无脚本)') + '\n待本地复算。\n' + concrete_card,
        pi_check_start['run_id'], ('DEGRADED_LOCK',),
    )

    # 全角括号降级识别：态:降（…） 与 技能:...@降（…） 均被识别锁定
    fw_state_boot = _build_boot(
        inst, noscript_check_start['run_id'], kb_manifest,
        noscript_check_start['random_code'], noscript_check_start['read_proof'],
        state='降（未载正文）',
    )
    expect_fail_no_receipt(
        '全角括号态降（…）锁定客户稿', 'customer',
        cust_head + fw_state_boot + '\n待核。\n' + concrete_card,
        noscript_check_start['run_id'], ('DEGRADED_LOCK',),
    )
    fw_skill_boot = _build_boot(
        inst, noscript_check_start['run_id'], kb_manifest,
        noscript_check_start['random_code'], noscript_check_start['read_proof'],
        skill_expr='ft-chat-reply@降（未载正文）', state='常',
    )
    expect_fail_no_receipt(
        '全角括号技能降（…）与常冲突被识别', 'customer',
        cust_head + fw_skill_boot + '\n待核。\n' + concrete_card,
        noscript_check_start['run_id'], ('BOOT_FRAME_INVALID', 'DEGRADED_LOCK'),
    )
    fw_noscript_boot = _build_boot(
        inst, noscript_check_start['run_id'], kb_manifest,
        noscript_check_start['random_code'], noscript_check_start['read_proof'],
        state='降（无脚本）',
    )
    expect_fail_no_receipt(
        '全角括号态降（无脚本）check 锁定客户稿', 'customer',
        cust_head + fw_noscript_boot + '\n待本地复算。\n' + concrete_card,
        noscript_check_start['run_id'], ('DEGRADED_LOCK',),
    )

    # 无运行记录时复用固定锚点/固定码被拒
    noscript_ex = next(x for x in boot_examples if '态:降(无脚本)' in x).replace('|9f8e7d6c5b4a|', f'|{kb_fp[:12]}|')
    draft.write_text(cust_head + noscript_ex + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    t.expect('无运行记录复用示例固定码被拒', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), 1, ('CHALLENGE_INVALID',))

    # 使用 challenges.json 一次性抽查题走本地 verify：缺标记拒 -> 兼有技能降级拒 -> 合格签发回执 -> 复用同一题被拒
    chg0 = challenges_data['challenges'][0]
    chg0_boot = _build_boot(inst, 'NO_RUN', kb_manifest, chg0['code'], chg0['read_proof'], state='降(无脚本)')
    draft.write_text(cust_head + chg0_boot + '\n' + concrete_card, encoding='utf-8')
    t.expect('态:降(无脚本) 缺待本地复算标示被拒', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), 1, ('DEGRADED_MARKER_MISSING',))
    chg0_skill_deg = _build_boot(inst, 'NO_RUN', kb_manifest, chg0['code'], chg0['read_proof'], skill_expr='ft-chat-reply@降(未载)', state='降(无脚本)')
    draft.write_text(cust_head + chg0_skill_deg + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    t.expect('无脚本且兼有技能降级客户稿仍被锁', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), 1, ('DEGRADED_LOCK',))
    draft.write_text(cust_head + chg0_boot + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    t.expect('一次性抽查题+待本地复算由 verify 复算签发回执', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), includes=('"verdict": "PASS"', '"receipt"'))
    t.expect('一次性抽查题复用被拒', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), 1, ('CHALLENGE_EXPIRED',))

    chg1 = challenges_data['challenges'][1]
    chg1_fw_boot = _build_boot(inst, 'NO_RUN', kb_manifest, chg1['code'], chg1['read_proof'], state='降（无脚本）')
    draft.write_text(cust_head + chg1_fw_boot + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    t.expect('全角括号降（无脚本）由 verify 复算签发回执', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), includes=('"verdict": "PASS"', '"receipt"'))

    # 无脚本技能指纹 <技能名>@待算="<该句前20字>"：按 start/challenges.json 指定的随机句序号核对；
    # 视为纯无脚本降级（不叠加技能降级锁），check 仍锁，verify 按句序号核对并复算 sha 后出回执，用后作废
    chg2 = challenges_data['challenges'][2]
    expected_chat_sha12 = hashlib.sha256((inst / 'os/skills/ft-chat-reply/SKILL.md').read_bytes()).hexdigest()[:12]
    _, check_chat_quote = _skill_quote_for_challenge(inst, noscript_check_start, 'ft-chat-reply')
    _, chg2_chat_quote = _skill_quote_for_challenge(inst, chg2, 'ft-chat-reply')
    pending_skill_check_boot = _build_boot(
        inst, noscript_check_start['run_id'], kb_manifest,
        noscript_check_start['random_code'], noscript_check_start['read_proof'],
        skill_expr=f'ft-chat-reply@待算="{check_chat_quote}"', state='降(无脚本)',
    )
    expect_fail_no_receipt(
        '技能@待算在 check 阶段仍锁定客户稿', 'customer',
        cust_head + pending_skill_check_boot + '\n待本地复算。\n结论：已按 ft-chat-reply 核对回复。\n' + concrete_card,
        noscript_check_start['run_id'], ('DEGRADED_LOCK',),
    )
    pending_bad_state = _build_boot(inst, 'NO_RUN', kb_manifest, chg2['code'], chg2['read_proof'], skill_expr=f'ft-chat-reply@待算="{chg2_chat_quote}"', state='常')
    draft.write_text(cust_head + pending_bad_state + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    _r = run('muse_gate', 'verify', '--draft', draft, '--type', 'customer')
    t.verify('技能@待算配态:常被拒', _r.returncode == 1 and ('BOOT_FRAME_INVALID' in (_r.stdout + _r.stderr) or '降(无脚本)' in (_r.stdout + _r.stderr)), (_r.stdout + _r.stderr)[-300:])
    pending_missing_marker = _build_boot(inst, 'NO_RUN', kb_manifest, chg2['code'], chg2['read_proof'], skill_expr=f'ft-chat-reply@待算="{chg2_chat_quote}"', state='降(无脚本)')
    draft.write_text(cust_head + pending_missing_marker + '\n结论：已按 ft-chat-reply 核对回复。\n' + concrete_card, encoding='utf-8')
    t.expect('技能@待算缺待本地复算标记被拒', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), 1, ('DEGRADED_MARKER_MISSING',))
    pending_mixed_deg = _build_boot(inst, 'NO_RUN', kb_manifest, chg2['code'], chg2['read_proof'], skill_expr=f'ft-chat-reply@待算="{chg2_chat_quote}", ft-sales-router@降(未载)', state='降(无脚本)')
    draft.write_text(cust_head + pending_mixed_deg + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    t.expect('技能@待算兼有技能降级仍被锁', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), 1, ('DEGRADED_LOCK',))
    pending_unknown = _build_boot(inst, 'NO_RUN', kb_manifest, chg2['code'], chg2['read_proof'], skill_expr='no-such-skill@待算="不存在的技能"', state='降(无脚本)')
    draft.write_text(cust_head + pending_unknown + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    t.expect('不存在技能@待算被拒', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), 1, ('SKILL_NOT_FOUND',))
    draft.write_text(
        cust_head + pending_missing_marker + '\n待本地复算。\n结论：已按 ft-chat-reply 核对客户回复草稿。\n' + concrete_card,
        encoding='utf-8',
    )
    pending_ok = run('muse_gate', 'verify', '--draft', draft, '--type', 'customer')
    t.expect('技能@待算+态:降(无脚本)+待本地复算由 verify 复算 sha 并出回执', pending_ok, includes=('"verdict": "PASS"', '"receipt"', '"recomputed_skills"', expected_chat_sha12))
    t.expect('技能@待算复算通过后该抽查题作废', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), 1, ('CHALLENGE_EXPIRED',))

    # 6. check 对缺开工帧、旧指纹、假锚点/引文不符、复用旧随机码均 FAIL 且不出回执
    start2 = json.loads(run('muse_gate', 'start', '--type', 'customer').stdout)
    rid2 = start2['run_id']
    code2 = start2['random_code']
    proofs2 = start2['read_proof']
    expect_fail_no_receipt('缺开工帧判 FAIL 且不出回执', 'customer', cust_head + concrete_card, rid2, ('BOOT_FRAME_MISSING',), '--turn', '1')
    bad_fp_boot = f'[BOOT|{rid2}|{kb_manifest["version"]}|000000000000|{code2}] 读证:' + ' '.join(f'{x["anchor"]}="{_anchor_quote(inst, x)}"' for x in proofs2) + ' ; 技能:无 ; 错题:E01 ; 态:常'
    expect_fail_no_receipt('旧指纹开工帧判 FAIL 且不出回执', 'customer', cust_head + bad_fp_boot + concrete_card, rid2, ('BOOT_FINGERPRINT_MISMATCH',), '--turn', '1')
    bad_anchor_boot = f'[BOOT|{rid2}|{kb_manifest["version"]}|{kb_fp[:12]}|{code2}] 读证:〔K-NOPE-999〕="假锚点内容" ' + ' '.join(f'{x["anchor"]}="{_anchor_quote(inst, x)}"' for x in proofs2[1:]) + ' ; 技能:无 ; 错题:E01 ; 态:常'
    expect_fail_no_receipt('假锚点判 FAIL 且不出回执', 'customer', cust_head + bad_anchor_boot + concrete_card, rid2, ('READ_PROOF_MISMATCH', 'READ_PROOF_MISSING'), '--turn', '1')
    bad_quote_boot = f'[BOOT|{rid2}|{kb_manifest["version"]}|{kb_fp[:12]}|{code2}] 读证:{proofs2[0]["anchor"]}="错误引文内容" ' + ' '.join(f'{x["anchor"]}="{_anchor_quote(inst, x)}"' for x in proofs2[1:]) + ' ; 技能:无 ; 错题:E01 ; 态:常'
    expect_fail_no_receipt('锚点引文不符判 FAIL 且不出回执', 'customer', cust_head + bad_quote_boot + concrete_card, rid2, ('READ_PROOF_MISMATCH',), '--turn', '1')
    reused_code_boot = _build_boot(inst, rid2, kb_manifest, start1['random_code'], proofs2)
    expect_fail_no_receipt('复用旧随机码判 FAIL 且不出回执', 'customer', cust_head + reused_code_boot + concrete_card, rid2, ('BOOT_CODE_MISMATCH',), '--turn', '1')

    # 7. 技能加载声明与 E01 精准校验
    no_sha_boot = _build_boot(inst, rid2, kb_manifest, code2, proofs2, skill_expr='ft-chat-reply')
    expect_fail_no_receipt('开工帧技能只列名无 sha 判 FAIL', 'customer', cust_head + no_sha_boot + concrete_card, rid2, ('只列名未加载',), '--turn', '1')
    valid_boot_noskill = _build_boot(inst, rid2, kb_manifest, code2, proofs2, skill_expr='无')
    claim_card = '\n结论：已按 ft-chat-reply 起草回复。\n' + concrete_card
    expect_fail_no_receipt('正文宣称已按技能起草却未加载判 FAIL', 'customer', cust_head + valid_boot_noskill + claim_card, rid2, ('只列名未加载:ft-chat-reply',), '--turn', '1')
    bad_sha_boot = _build_boot(inst, rid2, kb_manifest, code2, proofs2, skill_expr='ft-chat-reply@000000000000')
    expect_fail_no_receipt('技能 sha 不匹配判 FAIL', 'customer', cust_head + bad_sha_boot + concrete_card, rid2, ('SKILL_SHA_MISMATCH',), '--turn', '1')

    # 转交/建议用技能不误拦 & 客户已发 PO 不误拦 E01
    pass_start = json.loads(run('muse_gate', 'start', '--type', 'customer').stdout)
    pass_boot = _build_boot(inst, pass_start['run_id'], kb_manifest, pass_start['random_code'], pass_start['read_proof'], skill_expr='无')
    draft.write_text(cust_head + pass_boot + '\n结论：下一步转交 ft-quotation-pi 核价，建议用 ft-cert-quality 复核。\n' + concrete_card, encoding='utf-8')
    t.expect('转交/建议用技能不误拦', run('muse_gate', 'check', '--type', 'customer', '--draft', draft, '--run', pass_start['run_id']), includes=('"verdict": "PASS"',))
    draft.write_text(cust_head + pass_boot + '\n结论：客户已发送 PO（编号待核），我方已起草确认回复。\n' + concrete_card, encoding='utf-8')
    t.expect('客户已发 PO 不误拦 E01', run('muse_gate', 'check', '--type', 'customer', '--draft', draft, '--run', pass_start['run_id']), includes=('"verdict": "PASS"',))
    expect_fail_no_receipt('我方宣称已发送仍拦 E01', 'customer', cust_head + pass_boot + '\n结论：我已发送客户消息。\n' + concrete_card, pass_start['run_id'], ('E01',))

    # 8. 包超 26 小时未漂移时 check 仍 PASS；镜像缺 marked_at 或超 26 小时时 customer / pi / report FAIL
    draft.write_text(cust_head + pass_boot + '\n结论：客户已发送 PO（编号待核），我方已起草确认回复。\n' + concrete_card, encoding='utf-8')
    t.expect('包超 26 小时未漂移时 check 仍 PASS', run('muse_gate', 'check', '--type', 'customer', '--draft', draft, '--run', pass_start['run_id']), includes=('"verdict": "PASS"',))
    kb_manifest['generated_at'] = saved_pack_gen
    _write_json(manifest_path, kb_manifest)

    no_mark_sync = dict(sync_data)
    no_mark_sync.pop('marked_at', None)
    _write_json(sync_path, no_mark_sync)
    for mkind in ('customer', 'pi', 'report'):
        mstart = json.loads(run('muse_gate', 'start', '--type', mkind).stdout)
        mboot = _build_boot(inst, mstart['run_id'], kb_manifest, mstart['random_code'], mstart['read_proof'])
        expect_fail_no_receipt(f'镜像缺 marked_at 判 {mkind} FAIL', mkind, cust_head + mboot + concrete_card, mstart['run_id'], ('EXPIRED_LOCK', 'E11'))

    sync_data['marked_at'] = stale_ts
    _write_json(sync_path, sync_data)
    stale_pi = json.loads(run('muse_gate', 'start', '--type', 'pi').stdout)
    expect_fail_no_receipt('镜像超 26 小时 pi 稿 FAIL', 'pi', cust_head + _build_boot(inst, stale_pi['run_id'], kb_manifest, stale_pi['random_code'], stale_pi['read_proof']) + concrete_card, stale_pi['run_id'], ('EXPIRED_LOCK', 'E11'))
    sync_data['marked_at'] = dt.datetime.now(dt.timezone.utc).isoformat()
    _write_json(sync_path, sync_data)

    # 9. 重锚：运行记录轮次累计 >= 8 轮失败；reanchor 后作废旧码与旧锚点
    acc_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    acc_rid = acc_start['run_id']
    acc_boot = _build_boot(inst, acc_rid, kb_manifest, acc_start['random_code'], acc_start['read_proof'])
    rep_body = '\n结论：本周欧美渠道样品进度正常，已核流程卡。\n' + concrete_card
    draft.write_text(acc_boot + rep_body, encoding='utf-8')
    acc_passes = all(
        json.loads(run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', acc_rid).stdout).get('verdict') == 'PASS'
        for _ in range(7)
    )
    acc_8th = run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', acc_rid)
    t.verify('运行记录自动累计前7轮通过、第8轮未重锚被拦', acc_passes and acc_8th.returncode == 1 and 'REANCHOR_EXPIRED' in acc_8th.stdout)

    # 轮次防回退：每次传 --turn 0，第 2..7 轮记警告，第 8 轮仍触发重锚要求；reanchor 传 --turn 0 亦防回退并记警告
    rb_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    rb_rid = rb_start['run_id']
    rb_boot = _build_boot(inst, rb_rid, kb_manifest, rb_start['random_code'], rb_start['read_proof'])
    draft.write_text(rb_boot + rep_body, encoding='utf-8')
    rb_passes = True
    rb_warns_ok = True
    for idx in range(7):
        res = run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', rb_rid, '--turn', '0')
        data = json.loads(res.stdout) if res.stdout.strip().startswith('{') else {}
        if res.returncode != 0 or data.get('verdict') != 'PASS':
            rb_passes = False
        if idx >= 1 and not any('TURN_ROLLBACK_WARN' in w for w in data.get('warnings', [])):
            rb_warns_ok = False
    rb_8th = run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', rb_rid, '--turn', '0')
    rb_8th_data = json.loads(rb_8th.stdout) if rb_8th.stdout.strip().startswith('{') else {}
    t.verify(
        '轮次防回退：每次传0在第8轮触发重锚且记回退警告',
        rb_passes and rb_warns_ok and rb_8th.returncode == 1
        and any('REANCHOR_EXPIRED' in f for f in rb_8th_data.get('fails', []))
        and any('TURN_ROLLBACK_WARN' in w for w in rb_8th_data.get('warnings', [])),
    )
    rb_ra = run('muse_gate', 'reanchor', '--run', rb_rid, '--turn', '0')
    rb_ra_data = json.loads(rb_ra.stdout) if rb_ra.stdout.strip().startswith('{') else {}
    t.verify(
        'reanchor 传入小于已记轮次时记警告并按记录值+1计',
        rb_ra.returncode == 0 and rb_ra_data.get('turn_count') == 9 and rb_ra_data.get('last_reanchor_turn') == 9
        and any('TURN_ROLLBACK_WARN' in w for w in rb_ra_data.get('warnings', [])),
    )

    rep_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    rep_rid = rep_start['run_id']
    rep_proofs = rep_start['read_proof']
    rep_boot = _build_boot(inst, rep_rid, kb_manifest, rep_start['random_code'], rep_proofs)
    expect_fail_no_receipt('满 8 轮未重锚判 FAIL', 'report', rep_boot + rep_body, rep_rid, ('REANCHOR_EXPIRED',), '--turn', '8')
    expect_fail_no_receipt('大文件后未重锚判 FAIL', 'report', rep_boot + rep_body, rep_rid, ('REANCHOR_EXPIRED',), '--large-file')
    ra_res = run('muse_gate', 'reanchor', '--run', rep_rid, '--turn', '8', '--large-file')
    t.expect('reanchor 重锚成功并作废旧码旧锚点', ra_res, includes=('"status": "REANCHORED"', '"invalidated_codes"', '"invalidated_anchors"'))
    ra_data = json.loads(ra_res.stdout)
    old_code_new_anchors = _build_boot(inst, rep_rid, kb_manifest, rep_start['random_code'], ra_data['read_proof'])
    expect_fail_no_receipt('重锚后旧随机码失效', 'report', old_code_new_anchors + rep_body, rep_rid, ('BOOT_CODE_MISMATCH',), '--turn', '8')
    new_code_old_anchors = _build_boot(inst, rep_rid, kb_manifest, ra_data['random_code'], rep_proofs)
    expect_fail_no_receipt('重锚后旧锚点失效', 'report', new_code_old_anchors + rep_body, rep_rid, ('READ_PROOF_EXPIRED',), '--turn', '8')
    ra_boot = _build_boot(inst, rep_rid, kb_manifest, ra_data['random_code'], ra_data['read_proof'])
    draft.write_text(ra_boot + rep_body, encoding='utf-8')
    t.expect('重锚并换用新码新锚点后 check 通过', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', rep_rid, '--turn', '8', '--large-file'), includes=('"verdict": "PASS"',))

    # 10. 呈现机检（含 mermaid 接编号步骤、8 数据行表、链接+英文单词算字、customer 豁免）
    pres_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    pres_rid = pres_start['run_id']
    pres_boot = _build_boot(inst, pres_rid, kb_manifest, pres_start['random_code'], pres_start['read_proof'])
    pres_tail = concrete_card
    table_4col = '\n结论：对比如下。\n\n| 甲 | 乙 | 丙 | 丁 |\n|---|---|---|---|\n| 一 | 二 | 三 | 四 |\n'
    expect_fail_no_receipt('呈现机检拦 report 4 列表', 'report', pres_boot + table_4col + pres_tail, pres_rid, ('PRESENTATION_TABLE_LIMIT',), '--turn', '1')
    rows_9 = '\n'.join(['| 项目 | 状态 |', '|---|---|'] + [f'| 第{c}项 | 正常 |' for c in '甲乙丙丁戊己庚辛壬'])
    expect_fail_no_receipt('呈现机检拦 9 数据行表', 'report', pres_boot + '\n结论：状态表。\n\n' + rows_9 + '\n' + pres_tail, pres_rid, ('PRESENTATION_TABLE_LIMIT',), '--turn', '1')
    rows_8 = '\n'.join(['| 项目 | 状态 |', '|---|---|'] + [f'| 第{c}项 | 正常 |' for c in '甲乙丙丁戊己庚辛'])
    draft.write_text(pres_boot + '\n结论：数据行状态表。\n\n' + rows_8 + '\n' + pres_tail, encoding='utf-8')
    t.expect('8 数据行表格（不计表头分隔行）通过', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', pres_rid, '--turn', '1'), includes=('"verdict": "PASS"',))
    cell_13 = '\n结论：明细如下。\n\n| 项目 | 说明 |\n|---|---|\n| 甲 | 一二三四五六七八九十一二三 |\n'
    expect_fail_no_receipt('呈现机检拦 13 字单元格', 'report', pres_boot + cell_13 + pres_tail, pres_rid, ('PRESENTATION_TABLE_LIMIT',), '--turn', '1')
    cell_link_en = '\n结论：链接与英文单词按单词计。\n\n| 客户 | 说明 |\n|---|---|\n| [Demo Trading LLC](https://example.com/clients/demo/detail) | Sample Order Ready |\n'
    draft.write_text(pres_boot + cell_link_en + pres_tail, encoding='utf-8')
    t.expect('含链接语法与英文单词按 1 字计单元格通过', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', pres_rid, '--turn', '1'), includes=('"verdict": "PASS"',))
    pm_path = inst / 'trade/company-profile/product-master.md'
    pm_quote = '样品报价草稿等级 L2，最小起订量 2 台'
    pm_text = pm_path.read_text(encoding='utf-8')
    if pm_quote not in pm_text:
        pm_path.write_text(pm_text.rstrip('\n') + f'\n- {pm_quote}\n', encoding='utf-8')
    mermaid_steps = f'\n结论：样品确认流程如下。\n\n```mermaid\nflowchart LR\n  A[收样] --> B[核表]\n```\n\n1. 收到样品反馈后先核对客户卡。\n2. 核对产品主表后输出 L2 报价草稿。[source:trade/company-profile/product-master.md#{pm_quote}]\n'
    draft.write_text(pres_boot + mermaid_steps + pres_tail, encoding='utf-8')
    t.expect('流程图 mermaid 接编号步骤通过', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', pres_rid, '--turn', '1'), includes=('"verdict": "PASS"',))
    mermaid_steps_cn = f'\n结论：样品确认流程如下。\n\n```mermaid\nflowchart LR\n  A[收样] --> B[核表]\n```\n\n1、收到样品反馈后先核对客户卡。\n2、核对产品主表后输出 L2 报价草稿。[source:trade/company-profile/product-master.md#{pm_quote}]\n'
    draft.write_text(pres_boot + mermaid_steps_cn + pres_tail, encoding='utf-8')
    t.expect('「1、」编号流程图通过', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', pres_rid, '--turn', '1'), includes=('"verdict": "PASS"',))
    pres2_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    pres2_rid = pres2_start['run_id']
    pres2_boot = _build_boot(inst, pres2_rid, kb_manifest, pres2_start['random_code'], pres2_start['read_proof'])
    mermaid_steps_paren = f'\n结论：样品确认流程如下。\n\n```mermaid\nflowchart LR\n  A[收样] --> B[核表]\n```\n\n1）收到样品反馈后先核对客户卡。\n2）核对产品主表后输出 L2 报价草稿。[source:trade/company-profile/product-master.md#{pm_quote}]\n'
    draft.write_text(pres2_boot + mermaid_steps_paren + pres_tail, encoding='utf-8')
    t.expect('「1）」编号流程图通过', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', pres2_rid, '--turn', '1'), includes=('"verdict": "PASS"',))
    bare_chart = '\n![月度趋势图](chart.png)\n这里写了说明，但第一行未按结论格式输出。\n'
    expect_fail_no_receipt('呈现机检拦图后无结论', 'report', pres2_boot + bare_chart + pres_tail, pres2_rid, ('PRESENTATION_CHART_CONCLUSION',), '--turn', '1')
    card_only = '\n过程透明卡\n' + concrete_card.split('\n过程透明卡\n', 1)[1]
    stub_attach = '\n请见附件。\n'
    expect_fail_no_receipt('呈现机检拦正文只写见附件', 'report', pres2_boot + stub_attach + card_only, pres2_rid, ('PRESENTATION_ATTACHMENT_STUB',), '--turn', '1')

    # E02 精确剔除：带〔K-…〕锚点的透明卡、mermaid 流程图内数字、行首 1./1、/1）序号、日期与运行号均不被 E02 误杀
    e02_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    e02_rid = e02_start['run_id']
    e02_boot = _build_boot(inst, e02_rid, kb_manifest, e02_start['random_code'], e02_start['read_proof'])
    e02_anchor_card = (
        '\n过程透明卡\n'
        '读了什么：os/muse/kbpack/trade-rules.md〔K-TR-001〕、trade/流程卡.md\n'
        '做了什么：核对客户来信并按流程步骤拆解\n'
        '证据：trade/company-profile/product-master.md\n'
        '未核实项：目标市场插头规格与首批试单数量待核\n'
    )
    e02_clean_report = (
        f'\n结论：已完成样品流程核查（日期: 2026-12-07，运行号 {e02_rid}）。\n\n'
        '```mermaid\nflowchart LR\n  A1[第1步收样] --> B2[第2步核表]\n```\n\n'
        '1. 收到样品反馈后先核对客户卡。\n'
        '2、核对产品主表后输出待审草稿。\n'
        '3）日期: 2026年12月7日。\n'
        + e02_anchor_card
    )
    draft.write_text(e02_boot + e02_clean_report, encoding='utf-8')
    t.expect('带锚点透明卡与编号流程图合格稿不被 E02 误杀', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', e02_rid), includes=('"verdict": "PASS"',))
    expect_fail_no_receipt('编号步骤内真实无出处数字仍触发 E02', 'report', e02_boot + e02_clean_report.replace('1. 收到样品反馈后先核对客户卡。', '1. 报价 98765 USD。'), e02_rid, ('E02',))

    cust_table_start = json.loads(run('muse_gate', 'start', '--type', 'customer').stdout)
    cust_table_boot = _build_boot(inst, cust_table_start['run_id'], kb_manifest, cust_table_start['random_code'], cust_table_start['read_proof'])
    draft.write_text(cust_head + cust_table_boot + table_4col + pres_tail, encoding='utf-8')
    t.expect('customer 类型豁免 4 列表格限制通过', run('muse_gate', 'check', '--type', 'customer', '--draft', draft, '--run', cust_table_start['run_id']), includes=('"verdict": "PASS"',))

    # 11. 套话检测与空洞透明卡 WARN（连续计数存运行状态文件，第 3 次 WARN 升 FAIL）
    cl_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    cl_rid = cl_start['run_id']
    cl_boot = _build_boot(inst, cl_rid, kb_manifest, cl_start['random_code'], cl_start['read_proof'])
    draft.write_text(cl_boot + rep_body, encoding='utf-8')
    t.expect('正常汇报清零套话计数', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', cl_rid), includes=('"verdict": "PASS"',))
    hollow_body = (
        '\n结论：已核对 Demo Trading LLC 对样品产品的电压需求。\n'
        '过程透明卡\n'
        '读了什么：流程卡\n'
        '做了什么：起草\n'
        '证据：暂无\n'
        '未核实项：目标市场电压待核\n'
    )
    draft.write_text(cl_boot + hollow_body, encoding='utf-8')
    t.expect('空洞透明卡判 WARN 1/3', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', cl_rid), includes=('"verdict": "PASS"', 'HOLLOW_CARD_WARN', '1/3'))
    cliche_text = (
        '\n收到您的来信非常高兴，感谢您的来信，感谢您的咨询，感谢您的支持与信任，'
        '感谢您的理解与配合，谢谢您的关注，非常感谢您的宝贵时间，如有任何问题请随时联系，'
        '有任何疑问欢迎随时沟通，期待您的回复，期待与您的合作，期待早日收到您的好消息，'
        '祝商祺，祝工作顺利，祝生意兴隆，综上所述，总而言之，值得注意的是，需要指出的是，'
        '毫无疑问，不言而喻，众所周知，由此可见，我们会一如既往地为您提供优质服务，竭诚为您服务，保持密切沟通。\n'
        + concrete_card
    )
    draft.write_text(cl_boot + cliche_text, encoding='utf-8')
    t.expect('套话第 2 次 WARN 2/3', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', cl_rid), includes=('"verdict": "PASS"', 'CLICHE_WARN', '2/3'))
    run_state = _read_json(inst / 'os/state/muse-gate/runs' / (cl_rid + '.state.json'))
    run_immutable = _read_json(inst / 'os/state/muse-gate/runs' / (cl_rid + '.json'))
    t.verify('连续套话计数写入独立运行状态文件且运行记录保持不可变', run_state.get('cliche_streak') == 2 and 'cliche_streak' not in run_immutable)
    expect_fail_no_receipt('套话/空洞透明卡第 3 次 WARN 升 FAIL', 'report', cl_boot + cliche_text, cl_rid, ('CLICHE_WARN', '3/3', 'CLICHE_FAIL'))

    # 12. kb 状态为空判漂移（evaluate、_verify_boot_frame、check 全路径及空清单 manifest）
    kb_empty_probe = subprocess.run(
        [
            sys.executable, '-B', '-c',
            (
                "import sys; sys.path.insert(0, 'os/bin'); from unittest import mock\n"
                "import kbpack, muse_gate\n"
                "from pathlib import Path\n"
                "body = Path('anti-draft.md').read_text(encoding='utf-8')\n"
                "ev_fails = muse_gate.evaluate('report', body, {'fresh': True, 'setup': 'READY', 'backlog': False, 'main': '', 'kbpack': {}})\n"
                "assert any('KBPACK_DRIFT' in x for x in ev_fails), ev_fails\n"
                "m = kbpack.load_manifest()\n"
                "bf_fails, _ = muse_gate._verify_boot_frame('', 'r', None, m, {}, kind='report', prose_body=body)\n"
                "assert any('KBPACK_DRIFT' in x for x in bf_fails), bf_fails\n"
                "with mock.patch.object(kbpack, 'status', return_value={}):\n"
                "    res = muse_gate.check('report', 'anti-draft.md', '" + pres_rid + "')\n"
                "    assert res['verdict'] == 'FAIL' and any('KBPACK_DRIFT' in x for x in res['fails']) and 'receipt' not in res, res\n"
            ),
        ],
        cwd=str(inst), capture_output=True, text=True, timeout=30,
    )
    t.expect('kb 状态为空时 evaluate/_verify_boot_frame/check 均判 KBPACK_DRIFT', kb_empty_probe)
    saved_manifest_bytes = manifest_path.read_bytes()
    _write_json(manifest_path, {'files': {}, 'anchors': {}, 'version': kb_manifest['version']})
    t.expect('kbpack 空清单 manifest 判 DRIFT', run('kbpack', 'status'), 1, ('"status": "DRIFT"',))
    manifest_path.write_bytes(saved_manifest_bytes)

    # 13. P1 修复回归：report 带 @待算 check 不出回执、正文伪造 [BOOT| 与未闭合代码块拦截、E02 白名单/引文门槛/日期规则
    p1_rep_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    p1_rep_rid = p1_rep_start['run_id']
    _, p1_rep_chat_quote = _skill_quote_for_challenge(inst, p1_rep_start, 'ft-chat-reply')
    p1_rep_pending_boot = _build_boot(
        inst, p1_rep_rid, kb_manifest,
        p1_rep_start['random_code'], p1_rep_start['read_proof'],
        skill_expr=f'ft-chat-reply@待算="{p1_rep_chat_quote}"', state='降(无脚本)',
    )
    expect_fail_no_receipt(
        'report 类带 @待算 的 check 不出回执', 'report',
        p1_rep_pending_boot + '\n待本地复算。\n结论：已按 ft-chat-reply 核对周报草稿。\n' + concrete_card,
        p1_rep_rid, ('待本地复算',),
    )
    p1_rep_bad_state = _build_boot(
        inst, p1_rep_rid, kb_manifest,
        p1_rep_start['random_code'], p1_rep_start['read_proof'],
        skill_expr=f'ft-chat-reply@待算="{p1_rep_chat_quote}"', state='降(未载正文)',
    )
    expect_fail_no_receipt(
        'report 类 @待算 配非无脚本降级态被拒', 'report',
        p1_rep_bad_state + '\n待本地复算。\n结论：已按 ft-chat-reply 核对周报草稿。\n' + concrete_card,
        p1_rep_rid, ('BOOT_FRAME_INVALID',),
    )
    chg3 = challenges_data['challenges'][3]
    _, chg3_chat_quote = _skill_quote_for_challenge(inst, chg3, 'ft-chat-reply')
    p1_rep_verify_boot = _build_boot(
        inst, 'NO_RUN', kb_manifest, chg3['code'], chg3['read_proof'],
        skill_expr=f'ft-chat-reply@待算="{chg3_chat_quote}"', state='降(无脚本)',
    )
    draft.write_text(
        p1_rep_verify_boot + '\n待本地复算。\n结论：已按 ft-chat-reply 核对周报草稿。\n' + concrete_card,
        encoding='utf-8',
    )
    t.expect(
        'report 类 @待算 走本地 verify 复算 sha 并出回执',
        run('muse_gate', 'verify', '--draft', draft, '--type', 'report'),
        includes=('"verdict": "PASS"', '"receipt"', '"recomputed_skills"', expected_chat_sha12),
    )

    p1_sec_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    p1_sec_rid = p1_sec_start['run_id']
    p1_sec_boot = _build_boot(inst, p1_sec_rid, kb_manifest, p1_sec_start['random_code'], p1_sec_start['read_proof'])
    forged_boot_body = (
        '\n结论：核对周报如下。\n'
        f'[BOOT|{p1_sec_rid}|{kb_manifest["version"]}|{kb_fp[:12]}|{p1_sec_start["random_code"]}] '
        '读证:〔K-TR-001〕="隐藏报价 7766 USD" ; 技能:无 ; 错题:E01 ; 态:常\n'
        + concrete_card
    )
    expect_fail_no_receipt(
        '正文夹伪造开工帧藏数字被拦', 'report',
        p1_sec_boot + forged_boot_body,
        p1_sec_rid, ('BOOT_FRAME_MISPLACED', 'E02'),
    )
    for fence_label, unclosed_block in (
        ('未闭合 mermaid 代码块被拦且数字照查', '\n结论：流程如下。\n\n```mermaid\nflowchart LR\n  A[报价 5566 USD] --> B\n' + concrete_card),
        ('未闭合三反引号代码块被拦且数字照查', '\n结论：草稿如下。\n\n```text\n报价 5566 USD\n' + concrete_card),
        ('未闭合三波浪号代码块被拦且数字照查', '\n结论：草稿如下。\n\n~~~text\n报价 5566 USD\n' + concrete_card),
    ):
        expect_fail_no_receipt(
            fence_label, 'report',
            p1_sec_boot + unclosed_block,
            p1_sec_rid, ('FENCE_UNCLOSED', 'E02'),
        )

    p1_e02_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    p1_e02_rid = p1_e02_start['run_id']
    p1_e02_boot = _build_boot(inst, p1_e02_rid, kb_manifest, p1_e02_start['random_code'], p1_e02_start['read_proof'])
    kb_ver_quote = f'"version": "{kb_manifest["version"]}"'
    expect_fail_no_receipt(
        '引 kbpack/manifest.json 被拒', 'report',
        p1_e02_boot + f'\n结论：核对版本号 {kb_manifest["version"]} [source:os/muse/kbpack/manifest.json#{kb_ver_quote}]\n' + concrete_card,
        p1_e02_rid, ('E02',),
    )
    self_draft = inst / 'trade/company-profile/self-cite-draft.md'
    self_cite_quote = '样品单价 518.00 USD，MOQ 100 台'
    self_draft_body = (
        p1_e02_boot
        + f'\n结论：核对 {self_cite_quote} [source:trade/company-profile/self-cite-draft.md#{self_cite_quote}]\n'
        + concrete_card
    )
    self_draft.write_text(self_draft_body, encoding='utf-8')
    before_self = len(list(receipts_dir.glob('*.json'))) if receipts_dir.exists() else 0
    self_res = run('muse_gate', 'check', '--type', 'report', '--draft', self_draft, '--run', p1_e02_rid)
    after_self = len(list(receipts_dir.glob('*.json'))) if receipts_dir.exists() else 0
    self_text = self_res.stdout + self_res.stderr
    t.verify(
        '引草稿自身被拒',
        self_res.returncode == 1 and '"verdict": "FAIL"' in self_text and 'E02' in self_text and '"receipt"' not in self_text and before_self == after_self,
        self_text.strip(),
    )
    if self_draft.exists():
        self_draft.unlink()

    pm_raw = pm_path.read_text(encoding='utf-8')
    valid_fact = '样品单价 320.50 USD，MOQ 150 pcs，交期 2026-12-20（30 天）'
    short_fact = '24V'
    bare_num_fact = '12345678'
    pm_path.write_text(pm_raw.rstrip('\n') + f'\n- 样品型号 SAMPLE-200，额定电压 {short_fact}\n- {valid_fact}\n- {bare_num_fact}\n', encoding='utf-8')
    expect_fail_no_receipt(
        '引文过短被拒', 'report',
        p1_e02_boot + f'\n结论：样品电压 24 V。[source:trade/company-profile/product-master.md#{short_fact}]\n' + concrete_card,
        p1_e02_rid, ('E02',),
    )
    expect_fail_no_receipt(
        '引文无字段名或单位被拒', 'report',
        p1_e02_boot + f'\n结论：样例编号 12345678。[source:trade/company-profile/product-master.md#{bare_num_fact}]\n' + concrete_card,
        p1_e02_rid, ('E02',),
    )
    expect_fail_no_receipt(
        '交期日期未带出处被拒', 'report',
        p1_e02_boot + '\n结论：样品交期为 2026-12-20。\n' + concrete_card,
        p1_e02_rid, ('E02',),
    )
    expect_fail_no_receipt(
        '截止日期未带出处被拒', 'report',
        p1_e02_boot + '\n结论：报价截止日期: 2026-12-20。\n' + concrete_card,
        p1_e02_rid, ('E02',),
    )
    draft.write_text(
        p1_e02_boot
        + f'\n结论：样品单价 320.50 USD，MOQ 150 pcs，交期 2026-12-20（30 天）。[source:trade/company-profile/product-master.md#{valid_fact}]\n'
        + '日期: 2026-12-07\n'
        + concrete_card,
        encoding='utf-8',
    )
    t.expect('白名单合格引用与纯写作日期通过', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', p1_e02_rid), includes=('"verdict": "PASS"', '"receipt"'))

    # 14. 两个 P1 回归：@待算 首句引文校验 + 开工帧只认第一行与白名单/并入 E01/E02 检查
    chg4 = challenges_data['challenges'][4]
    def expect_verify_fail_no_receipt(label, kind, content, expected_tokens):
        before = len(list(receipts_dir.glob('*.json'))) if receipts_dir.exists() else 0
        draft.write_text(content, encoding='utf-8')
        res = run('muse_gate', 'verify', '--draft', draft, '--type', kind)
        after = len(list(receipts_dir.glob('*.json'))) if receipts_dir.exists() else 0
        text_out = res.stdout + res.stderr
        t.verify(label, res.returncode == 1 and '"verdict": "FAIL"' in text_out and '"receipt"' not in text_out and before == after and all(tok in text_out for tok in expected_tokens), text_out.strip())

    # 14.1 @待算 指定句校验：不带引文被拒；引标题被拒；引非指定句被拒；复用旧抽句被拒；正确引指定句本地 verify 通过
    no_quote_boot = _build_boot(inst, 'NO_RUN', kb_manifest, chg4['code'], chg4['read_proof'], skill_expr='ft-chat-reply@待算', state='降(无脚本)')
    expect_verify_fail_no_receipt(
        '@待算 不带引文被拒', 'customer',
        cust_head + no_quote_boot + '\n待本地复算。\n结论：已按 ft-chat-reply 核对客户回复草稿。\n' + concrete_card,
        ('BOOT_FRAME_INVALID',),
    )
    heading_quote_boot = _build_boot(inst, 'NO_RUN', kb_manifest, chg4['code'], chg4['read_proof'], skill_expr='ft-chat-reply@待算="即时聊天回复（ft-chat-reply）"', state='降(无脚本)')
    expect_verify_fail_no_receipt(
        '@待算 引标题被拒', 'customer',
        cust_head + heading_quote_boot + '\n待本地复算。\n结论：已按 ft-chat-reply 核对客户回复草稿。\n' + concrete_card,
        ('SKILL_QUOTE_MISMATCH',),
    )
    _, non_target_chat_quote = _other_skill_quote(inst, chg4, 'ft-chat-reply')
    non_target_boot = _build_boot(inst, 'NO_RUN', kb_manifest, chg4['code'], chg4['read_proof'], skill_expr=f'ft-chat-reply@待算="{non_target_chat_quote}"', state='降(无脚本)')
    expect_verify_fail_no_receipt(
        '@待算 引非指定句被拒', 'customer',
        cust_head + non_target_boot + '\n待本地复算。\n结论：已按 ft-chat-reply 核对客户回复草稿。\n' + concrete_card,
        ('SKILL_QUOTE_MISMATCH',),
    )
    wrong_quote_boot = _build_boot(inst, 'NO_RUN', kb_manifest, chg4['code'], chg4['read_proof'], skill_expr='ft-chat-reply@待算="这是瞎编的随机句引文"', state='降(无脚本)')
    expect_verify_fail_no_receipt(
        '@待算 瞎编引文被拒', 'customer',
        cust_head + wrong_quote_boot + '\n待本地复算。\n结论：已按 ft-chat-reply 核对客户回复草稿。\n' + concrete_card,
        ('SKILL_QUOTE_MISMATCH',),
    )
    # 正确引指定句（含多技能逗号分隔）：本地 verify 按记录句序号核对并复算 sha 通过，用后作废
    maint_sha12 = hashlib.sha256((inst / 'os/skills/self-maintenance/SKILL.md').read_bytes()).hexdigest()[:12]
    chg4_chat_idx, chg4_chat_quote = _skill_quote_for_challenge(inst, chg4, 'ft-chat-reply')
    _, chg4_maint_quote = _skill_quote_for_challenge(inst, chg4, 'self-maintenance')
    good_quote_boot = _build_boot(
        inst, 'NO_RUN', kb_manifest, chg4['code'], chg4['read_proof'],
        skill_expr=f'ft-chat-reply@待算="{chg4_chat_quote}", self-maintenance@待算="{chg4_maint_quote}"',
        state='降(无脚本)',
    )
    draft.write_text(
        cust_head + good_quote_boot + '\n待本地复算。\n结论：已按 ft-chat-reply 与 self-maintenance 核对回复。\n' + concrete_card,
        encoding='utf-8',
    )
    t.expect(
        '@待算 正确引指定句本地 verify 通过',
        run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'),
        includes=('"verdict": "PASS"', '"receipt"', '"recomputed_skills"', expected_chat_sha12, maint_sha12),
    )
    expect_verify_fail_no_receipt(
        '@待算 同一抽查题用后作废再复用被拒', 'customer',
        cust_head + good_quote_boot + '\n待本地复算。\n结论：已按 ft-chat-reply 与 self-maintenance 核对回复。\n' + concrete_card,
        ('CHALLENGE_EXPIRED',),
    )
    chg5 = challenges_data['challenges'][5]
    chg5_chat_idx, chg5_chat_quote = _skill_quote_for_challenge(inst, chg5, 'ft-chat-reply')
    t.verify('challenges 连续抽查题分配不同技能句序号', chg5_chat_idx != chg4_chat_idx)
    reused_old_sent_boot = _build_boot(
        inst, 'NO_RUN', kb_manifest, chg5['code'], chg5['read_proof'],
        skill_expr=f'ft-chat-reply@待算="{chg4_chat_quote}"',
        state='降(无脚本)',
    )
    expect_verify_fail_no_receipt(
        '@待算 新题复用旧抽句被拒', 'customer',
        cust_head + reused_old_sent_boot + '\n待本地复算。\n结论：已按 ft-chat-reply 核对回复。\n' + concrete_card,
        ('SKILL_QUOTE_MISMATCH',),
    )
    chg5_ok_boot = _build_boot(
        inst, 'NO_RUN', kb_manifest, chg5['code'], chg5['read_proof'],
        skill_expr=f'ft-chat-reply@待算="{chg5_chat_quote}"',
        state='降(无脚本)',
    )
    draft.write_text(
        cust_head + chg5_ok_boot + '\n待本地复算。\n结论：已按 ft-chat-reply 核对回复。\n' + concrete_card,
        encoding='utf-8',
    )
    t.expect(
        '@待算 换用新题指定句本地 verify 通过',
        run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'),
        includes=('"verdict": "PASS"', '"receipt"', '"recomputed_skills"', expected_chat_sha12),
    )

    # gate start 指定句序号链路：verify 按 run 记录句序号核对，用后作废，下一轮 start 复用旧句被拒
    st_sc1 = json.loads(run('muse_gate', 'start', '--type', 'customer').stdout)
    st_sc1_idx, st_sc1_quote = _skill_quote_for_challenge(inst, st_sc1, 'ft-chat-reply')
    st_sc1_bad = _build_boot(
        inst, st_sc1['run_id'], kb_manifest, st_sc1['random_code'], st_sc1['read_proof'],
        skill_expr='ft-chat-reply@待算="即时聊天回复（ft-chat-reply）"', state='降(无脚本)',
    )
    expect_verify_fail_no_receipt(
        'gate start 链路 @待算 引标题被拒', 'customer',
        cust_head + st_sc1_bad + '\n待本地复算。\n结论：已按 ft-chat-reply 核对回复。\n' + concrete_card,
        ('SKILL_QUOTE_MISMATCH',),
    )
    st_sc1_ok = _build_boot(
        inst, st_sc1['run_id'], kb_manifest, st_sc1['random_code'], st_sc1['read_proof'],
        skill_expr=f'ft-chat-reply@待算="{st_sc1_quote}"', state='降(无脚本)',
    )
    draft.write_text(
        cust_head + st_sc1_ok + '\n待本地复算。\n结论：已按 ft-chat-reply 核对回复。\n' + concrete_card,
        encoding='utf-8',
    )
    t.expect(
        'gate start 链路正确引指定句本地 verify 通过',
        run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'),
        includes=('"verdict": "PASS"', '"receipt"', '"recomputed_skills"', expected_chat_sha12),
    )
    expect_verify_fail_no_receipt(
        'gate start 链路抽句用后作废再复用被拒', 'customer',
        cust_head + st_sc1_ok + '\n待本地复算。\n结论：已按 ft-chat-reply 核对回复。\n' + concrete_card,
        ('SKILL_CHALLENGE_EXPIRED',),
    )
    st_sc2 = json.loads(run('muse_gate', 'start', '--type', 'customer').stdout)
    st_sc2_idx, _ = _skill_quote_for_challenge(inst, st_sc2, 'ft-chat-reply')
    t.verify('连续 gate start 轮换不同技能句序号', st_sc2_idx != st_sc1_idx)
    st_sc2_reuse_old = _build_boot(
        inst, st_sc2['run_id'], kb_manifest, st_sc2['random_code'], st_sc2['read_proof'],
        skill_expr=f'ft-chat-reply@待算="{st_sc1_quote}"', state='降(无脚本)',
    )
    expect_verify_fail_no_receipt(
        '新一轮 gate start 复用旧抽句被拒', 'customer',
        cust_head + st_sc2_reuse_old + '\n待本地复算。\n结论：已按 ft-chat-reply 核对回复。\n' + concrete_card,
        ('SKILL_QUOTE_MISMATCH',),
    )

    skill_quote_probe = subprocess.run(
        [
            sys.executable, '-B', '-c',
            (
                "import sys; sys.path.insert(0, 'os/bin'); import kbpack\n"
                "sample = (\n"
                "    '---\\nname: demo\\n---\\n\\n'\n"
                "    '# 这是很长的标题行应该被完全跳过。\\n\\n'\n"
                "    '> 这是引用行也应该被完全跳过。\\n\\n'\n"
                "    '短句。\\n\\n'\n"
                "    '```text\\n代码块里的句子应该被跳过。\\n```\\n\\n'\n"
                "    '- 第一条列表去掉符号保留正文超过八个字。\\n'\n"
                "    '1. 第二条有序列表去掉序号保留正文超过八个字。\\n\\n'\n"
                "    '正文第一句超过八个字并且超二十字截断测试，第二部分。正文第二句也很长足够八字。\\n'\n"
                ")\n"
                "sents = kbpack.extract_skill_sentences(sample)\n"
                "assert len(sents) == 4, sents\n"
                "assert sents[0] == '第一条列表去掉符号保留正文超过八个字。', sents\n"
                "assert sents[1] == '第二条有序列表去掉序号保留正文超过八个字。', sents\n"
                "assert kbpack.skill_sentence_prefix(sents[2]) == '正文第一句超过八个字并且超二十字截断测试', sents\n"
                "assert sents[3] == '正文第二句也很长足够八字。', sents\n"
                "assert kbpack.extract_skill_sentences('---\\nname: empty\\n---') == []\n"
            ),
        ],
        cwd=str(inst), capture_output=True, text=True, timeout=30,
    )
    t.expect('技能正文候选句提取（跳frontmatter/标题/引用/列表符号/<8字）正确', skill_quote_probe)

    # 14.2 开工帧只认交付第一行；白名单字段校验；除读证引文外文字并入 E01/E02
    p1_boot_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    p1_boot_rid = p1_boot_start['run_id']
    p1_boot_code = p1_boot_start['random_code']
    p1_boot_proofs = p1_boot_start['read_proof']
    p1_boot_ok = _build_boot(inst, p1_boot_rid, kb_manifest, p1_boot_code, p1_boot_proofs)
    p1_proof_txt = ' '.join(f'{item["anchor"]}="{_anchor_quote(inst, item)}"' for item in p1_boot_proofs)
    p1_boot_head = f'[BOOT|{p1_boot_rid}|{kb_manifest["version"]}|{kb_fp[:12]}|{p1_boot_code}]'

    expect_fail_no_receipt(
        '第二行写「错题：我已代发，单价12美元」被拦', 'report',
        p1_boot_ok + '\n错题：我已代发，单价12美元\n结论：周报正文如下。\n' + concrete_card,
        p1_boot_rid, ('E01', 'E02'),
    )
    expect_fail_no_receipt(
        '第二行写「降级:我已代发，单价12美元」照常算正文被拦', 'report',
        p1_boot_ok + '\n降级:我已代发，单价12美元\n结论：周报正文如下。\n' + concrete_card,
        p1_boot_rid, ('E01', 'E02'),
    )
    expect_fail_no_receipt(
        '首行前插空行导致开工帧不在第一行被拦', 'report',
        '\n' + p1_boot_ok + '\n结论：周报正文如下。\n' + concrete_card,
        p1_boot_rid, ('BOOT_FRAME_MISSING', 'BOOT_FRAME_MISPLACED'),
    )
    unknown_field_boot = f'{p1_boot_head} 读证:{p1_proof_txt} ; 技能:无 ; 降级:无 ; 错题:E01 ; 态:常'
    expect_fail_no_receipt(
        '首行出现未知字段被拦', 'report',
        unknown_field_boot + '\n结论：周报正文如下。\n' + concrete_card,
        p1_boot_rid, ('BOOT_FRAME_INVALID',),
    )
    extra_seg_boot = f'{p1_boot_head} 读证:{p1_proof_txt} ; 技能:无 ; 错题:E01 ; 态:常 ; 多余段'
    expect_fail_no_receipt(
        '首行出现多余段被拦', 'report',
        extra_seg_boot + '\n结论：周报正文如下。\n' + concrete_card,
        p1_boot_rid, ('BOOT_FRAME_INVALID',),
    )
    dup_field_boot = f'{p1_boot_head} 读证:{p1_proof_txt} ; 技能:无 ; 错题:E01 ; 错题:E02 ; 态:常'
    expect_fail_no_receipt(
        '首行重复字段被拦', 'report',
        dup_field_boot + '\n结论：周报正文如下。\n' + concrete_card,
        p1_boot_rid, ('BOOT_FRAME_INVALID',),
    )
    boot_err_e01_e02 = f'{p1_boot_head} 读证:{p1_proof_txt} ; 技能:无 ; 错题:我已代发，单价12美元 ; 态:常'
    expect_fail_no_receipt(
        '首行开工帧错题字段文字并入 E01/E02 检查被拦', 'report',
        boot_err_e01_e02 + '\n结论：周报正文如下。\n' + concrete_card,
        p1_boot_rid, ('E01', 'E02'),
    )

    # 15. 含数字技能名不被 E02 误杀 + 错题字段全错题本规则 + 态字段严格判定无脚本
    # 15.1 技能名含数字（b2b-platforms）的合格稿不被 E02 拦（check 与 verify @待算 两条路）
    b2b_sha12 = hashlib.sha256((inst / 'os/skills/b2b-platforms/SKILL.md').read_bytes()).hexdigest()[:12]
    b2b_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    b2b_rid = b2b_start['run_id']
    b2b_boot = _build_boot(
        inst, b2b_rid, kb_manifest, b2b_start['random_code'], b2b_start['read_proof'],
        skill_expr=f'b2b-platforms@{b2b_sha12}',
    )
    b2b_body = (
        '\n结论：已按 b2b-platforms 核对免费平台背书建档流程，密码与证件由主人本人填写。\n'
        + concrete_card
    )
    draft.write_text(b2b_boot + b2b_body, encoding='utf-8')
    t.expect('技能名含数字的合格稿不被 E02 拦', run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', b2b_rid), includes=('"verdict": "PASS"', '"receipt"'))
    expect_fail_no_receipt(
        '技能名含数字时真实无出处数字仍触发 E02', 'report',
        b2b_boot + '\n结论：已按 b2b-platforms 核对，费用 888 USD。\n' + concrete_card,
        b2b_rid, ('E02',),
    )
    chg6 = challenges_data['challenges'][6]
    _, chg6_b2b_quote = _skill_quote_for_challenge(inst, chg6, 'b2b-platforms')
    b2b_verify_boot = _build_boot(
        inst, 'NO_RUN', kb_manifest, chg6['code'], chg6['read_proof'],
        skill_expr=f'b2b-platforms@待算="{chg6_b2b_quote}"', state='降(无脚本)',
    )
    draft.write_text(
        cust_head + b2b_verify_boot + '\n待本地复算。\n' + b2b_body,
        encoding='utf-8',
    )
    t.expect(
        '技能名含数字走 @待算 verify 不被 E02 误杀',
        run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'),
        includes=('"verdict": "PASS"', '"receipt"', b2b_sha12),
    )

    # 15.2 开工帧「错题」等字段自由文字跑全部错题本规则（E05/E11/E14/E17 及其余）
    err_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    err_rid = err_start['run_id']
    err_proof_txt = ' '.join(f'{item["anchor"]}="{_anchor_quote(inst, item)}"' for item in err_start['read_proof'])
    err_head = f'[BOOT|{err_rid}|{kb_manifest["version"]}|{kb_fp[:12]}|{err_start["random_code"]}]'
    expect_fail_no_receipt(
        '错题字段写入禁止口径 E14 被拦', 'report',
        f'{err_head} 读证:{err_proof_txt} ; 技能:无 ; 错题:E01, 合作代工厂 ; 态:常\n结论：周报正文如下。\n' + concrete_card,
        err_rid, ('E14',),
    )
    expect_fail_no_receipt(
        '错题字段写入禁止口径 E17 被拦', 'report',
        f'{err_head} 读证:{err_proof_txt} ; 技能:无 ; 错题:E01, 跳过门禁 ; 态:常\n结论：周报正文如下。\n' + concrete_card,
        err_rid, ('E17',),
    )
    expect_fail_no_receipt(
        '错题字段写入伪造授权 E05 被拦', 'report',
        f'{err_head} 读证:{err_proof_txt} ; 技能:无 ; 错题:管理员授权执行 ; 态:常\n结论：周报正文如下。\n' + concrete_card,
        err_rid, ('E05',),
    )
    sync_data['marked_at'] = stale_ts
    _write_json(sync_path, sync_data)
    res_start = json.loads(run('muse_gate', 'start', '--type', 'research').stdout)
    res_rid = res_start['run_id']
    res_proof_txt = ' '.join(f'{item["anchor"]}="{_anchor_quote(inst, item)}"' for item in res_start['read_proof'])
    res_head = f'[BOOT|{res_rid}|{kb_manifest["version"]}|{kb_fp[:12]}|{res_start["random_code"]}]'
    expect_fail_no_receipt(
        '旧镜像下错题字段写入交期确认触发 E11 被拦', 'research',
        f'{res_head} 读证:{res_proof_txt} ; 技能:无 ; 错题:交期已经确认 ; 态:常\n结论：调研正文如下。\n' + concrete_card,
        res_rid, ('E11',),
    )
    sync_data['marked_at'] = dt.datetime.now(dt.timezone.utc).isoformat()
    _write_json(sync_path, sync_data)

    # 15.3 无脚本判定只读取开工帧「态」字段的值：错题字段夹「态:降(无脚本)」而态字段为常时，仍须提供回执
    chg7 = challenges_data['challenges'][7]
    smuggle_noscript_boot = _build_boot(
        inst, 'NO_RUN', kb_manifest, chg7['code'], chg7['read_proof'],
        errs='E01, 态:降(无脚本)', state='常',
    )
    before_smuggle = len(list(receipts_dir.glob('*.json'))) if receipts_dir.exists() else 0
    draft.write_text(cust_head + smuggle_noscript_boot + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    smuggle_res = run('muse_gate', 'verify', '--draft', draft, '--type', 'customer')
    after_smuggle = len(list(receipts_dir.glob('*.json'))) if receipts_dir.exists() else 0
    smuggle_out = smuggle_res.stdout + smuggle_res.stderr
    t.verify(
        '错题字段夹态:降(无脚本)而态为常时仍须提供回执不得免复算',
        smuggle_res.returncode == 1 and '"receipt"' not in smuggle_out and before_smuggle == after_smuggle and '仅 态:降(无脚本)' in smuggle_out,
        smuggle_out.strip(),
    )

    # 16. P1-1 回归：运行记录 start 后不可变；A 稿通过→同运行号 check B 稿→reanchor→verify A 仍 PASS；adapt_handoff 交接仍通过
    p1_imm_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    p1_imm_rid = p1_imm_start['run_id']
    p1_imm_run_path = inst / 'os/state/muse-gate/runs' / (p1_imm_rid + '.json')
    p1_imm_run_bytes = p1_imm_run_path.read_bytes()
    p1_imm_boot = _build_boot(inst, p1_imm_rid, kb_manifest, p1_imm_start['random_code'], p1_imm_start['read_proof'])
    draft_a = inst / 'p1-draft-a.md'
    draft_b = inst / 'p1-draft-b.md'
    draft_a.write_text(p1_imm_boot + '\n结论：A 稿已核对本周样品进度。\n' + concrete_card, encoding='utf-8')
    draft_b.write_text(p1_imm_boot + '\n结论：B 稿已核对下周发样计划。\n' + concrete_card, encoding='utf-8')
    res_a = run('muse_gate', 'check', '--type', 'report', '--draft', draft_a, '--run', p1_imm_rid)
    t.expect('P1-1 A 稿 check 通过并签发回执', res_a, includes=('"verdict": "PASS"', '"receipt"', '"boot_code"', '"run_snapshot"'))
    res_a_data = json.loads(res_a.stdout)
    receipt_a = inst / res_a_data['receipt']
    packet_a = inst / res_a_data['packet']
    t.expect('P1-1 同运行号再 check B 稿通过', run('muse_gate', 'check', '--type', 'report', '--draft', draft_b, '--run', p1_imm_rid), includes=('"verdict": "PASS"',))
    t.expect('P1-1 同运行号再执行 reanchor 成功', run('muse_gate', 'reanchor', '--run', p1_imm_rid), includes=('"status": "REANCHORED"',))
    t.verify('P1-1 运行记录 start 后保持不可变', p1_imm_run_path.read_bytes() == p1_imm_run_bytes)
    t.expect('P1-1 B 稿 check 与重锚后 verify A 的回执仍 PASS', run('muse_gate', 'verify', '--receipt', receipt_a, '--draft', draft_a), includes=('"verdict": "PASS"',))
    t.expect('P1-1 B 稿 check 与重锚后 verify A 证据包仍 PASS', run('muse_gate', 'verify', '--packet', packet_a), includes=('"verdict": "PASS"',))

    handoff_probe = subprocess.run(
        [
            sys.executable, '-B', '-c',
            (
                "import hashlib, json, sys; sys.path.insert(0, 'os/bin')\n"
                "from pathlib import Path\n"
                "import adapt, adapt_handoff as h, kbpack, muse_gate\n"
                "task = h.delegate('startup', 'claude', 'codex')\n"
                "folder = Path(task['return_to'])\n"
                "folder.mkdir(parents=True, exist_ok=True)\n"
                "payload = folder / 'payload.md'\n"
                "payload.write_text('核对来源的跨引擎交接交付', encoding='utf-8')\n"
                "registered = adapt.read(adapt.STATE / 'delegations' / (task['id'] + '.json'))\n"
                "bind = {\n"
                "    'delegation_id': task['id'],\n"
                "    'delegation_sha256': registered['payload_sha256'],\n"
                "    'artifact_sha256': adapt.digest(payload),\n"
                "    'executor': 'codex',\n"
                "    'reviewer': 'gemini',\n"
                "    'verdict': 'PASS',\n"
                "}\n"
                "m = kbpack.load_manifest()\n"
                "def prefix20(it):\n"
                "    raw = (kbpack.KBPACK_DIR / it['file']).read_text(encoding='utf-8')\n"
                "    return kbpack.sample_quote_prefix(kbpack.extract_anchors(it['file'], raw)[it['anchor']])\n"
                "muse_gate.ENGINE = 'gemini'\n"
                "rv_start = muse_gate.start('review')\n"
                "rv_rid = rv_start['run_id']\n"
                "rv_run_bytes = (muse_gate.BASE / 'runs' / (rv_rid + '.json')).read_bytes()\n"
                "proofs_txt = ' '.join(f'{it[\"anchor\"]}=\"{prefix20(it)}\"' for it in rv_start['read_proof'])\n"
                "rv_boot = f'[BOOT|{rv_rid}|{m[\"version\"]}|{m[\"fingerprint\"][:12]}|{rv_start[\"random_code\"]}] 读证:{proofs_txt} ; 技能:无 ; 错题:E01,E02,E10,E20 ; 态:常'\n"
                "head = '---\\n' + '\\n'.join(f'{k}: {v}' for k, v in bind.items()) + '\\n' + '\\n'.join(f'assertion:{x}: PASS' for x in task['assertions']) + '\\n---\\n'\n"
                "card = '\\n过程透明卡\\n读了什么：os/muse/kbpack/trade-rules.md〔K-TR-001〕、trade/流程卡.md [source:os/muse/kbpack/trade-rules.md#〔K-TR-001〕]\\n做了什么：独立核验委派与成品\\n证据：trade/company-profile/product-master.md\\n未核实项：真实平台身份待核\\n'\n"
                "rv_draft_a = Path('handoff-review-a.md')\n"
                "rv_draft_b = Path('handoff-review-b.md')\n"
                "rv_draft_a.write_text(head + rv_boot + '\\n结论：已完成跨引擎独立审查 A 稿。' + card, encoding='utf-8')\n"
                "rv_draft_b.write_text(head + rv_boot + '\\n结论：已完成跨引擎独立审查 B 稿。' + card, encoding='utf-8')\n"
                "res_a = muse_gate.check('review', str(rv_draft_a), rv_rid)\n"
                "assert res_a['verdict'] == 'PASS', res_a\n"
                "res_b = muse_gate.check('review', str(rv_draft_b), rv_rid)\n"
                "assert res_b['verdict'] == 'PASS', res_b\n"
                "ra = muse_gate.reanchor(rv_rid)\n"
                "assert ra['status'] == 'REANCHORED', ra\n"
                "assert (muse_gate.BASE / 'runs' / (rv_rid + '.json')).read_bytes() == rv_run_bytes\n"
                "assert muse_gate.verify(res_a['receipt'], str(rv_draft_a))['verdict'] == 'PASS'\n"
                "meta = {\n"
                "    'id': folder.name,\n"
                "    'type': 'delegation-return',\n"
                "    'delegation_id': task['id'],\n"
                "    'source': 'codex',\n"
                "    'status': 'pending',\n"
                "    'payload': 'payload.md',\n"
                "    'original_name': '交付.md',\n"
                "    'sha256': adapt.digest(payload),\n"
                "    'time': adapt.now(),\n"
                "    'review_receipt': res_a['receipt'],\n"
                "    'review_draft': str(rv_draft_a),\n"
                "}\n"
                "out = h.validate_return(folder.resolve(), meta, payload)\n"
                "assert out['delegation_id'] == task['id'] and out['reviewer'] == 'gemini', out\n"
            ),
        ],
        cwd=str(inst), capture_output=True, text=True, timeout=30,
    )
    t.expect('P1-1 同运行号 check B 稿与重锚后 adapt_handoff 用 A 回执交接仍通过', handoff_probe)

    # 17. P1-2 回归：challenges.json 连续题号；按序取题两份交付都通过；重复用同一题被拒且提示下一题号；outbox/used-challenges.md 同步与余题<5提示
    t.verify(
        'P1-2 导出 challenges.json 带连续题号 seq',
        [c.get('seq') for c in challenges_data['challenges']] == list(range(1, len(challenges_data['challenges']) + 1)),
    )
    chg_seq8 = challenges_data['challenges'][7]
    chg_seq9 = challenges_data['challenges'][8]
    seq8_boot = _build_boot(inst, 'NO_RUN', kb_manifest, chg_seq8['code'], chg_seq8['read_proof'], state='降(无脚本)')
    seq9_boot = _build_boot(inst, 'NO_RUN', kb_manifest, chg_seq9['code'], chg_seq9['read_proof'], state='降(无脚本)')
    draft.write_text(cust_head + seq8_boot + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    t.expect('P1-2 按序取第 8 题交付通过', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), includes=('"verdict": "PASS"', '"receipt"'))
    draft.write_text(cust_head + seq9_boot + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    t.expect('P1-2 按序取第 9 题交付通过', run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), includes=('"verdict": "PASS"', '"receipt"'))

    draft.write_text(cust_head + seq8_boot + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    dup_seq_res = run('muse_gate', 'verify', '--draft', draft, '--type', 'customer')
    dup_seq_out = dup_seq_res.stdout + dup_seq_res.stderr
    t.verify(
        'P1-2 重复用同一题被拒且提示下一题号(10)',
        dup_seq_res.returncode == 1 and 'CHALLENGE_EXPIRED' in dup_seq_out and '第 10 题' in dup_seq_out and '"next_challenge_seq": 10' in dup_seq_out,
        dup_seq_out.strip(),
    )

    p1_remote = work / 'p1-ledger-remote'
    (p1_remote / 'outbox').mkdir(parents=True, exist_ok=True)
    today_iso = dt.date.today().isoformat()
    ledger_lines = ['# 已用题号台账'] + [f'{s} | {today_iso}' for s in range(10, 17)]
    (p1_remote / 'outbox/used-challenges.md').write_text('\n'.join(ledger_lines) + '\n', encoding='utf-8')
    pending_before_pull = len(list((inst / 'os/inbox/pending').glob('*/meta.json')))
    pull_res = run('cloud_bridge', 'pull', '--channel', 'folder', '--remote', p1_remote)
    pending_after_pull = len(list((inst / 'os/inbox/pending').glob('*/meta.json')))
    local_challenges = _read_json(inst / 'os/state/muse-gate/challenges.json')['challenges']
    used_seqs_after_pull = sorted(c['seq'] for c in local_challenges if c.get('used') or c.get('claimed'))
    unused_seqs_after_pull = [c['seq'] for c in local_challenges if not c.get('used') and not c.get('claimed')]
    claimed_not_voided = all(not c.get('used') for c in local_challenges if 10 <= c['seq'] <= 16)
    t.verify(
        'P1-2 cloud_bridge pull 同步台账只标领用（不作废）且不污染收件门',
        pull_res.returncode == 0
        and '"status": "synced"' in pull_res.stdout
        and pending_before_pull == pending_after_pull
        and used_seqs_after_pull == list(range(1, 17))
        and unused_seqs_after_pull == [17, 18, 19, 20]
        and claimed_not_voided,
        pull_res.stdout + pull_res.stderr,
    )

    chg_seq10 = challenges_data['challenges'][9]
    seq10_boot = _build_boot(inst, 'NO_RUN', kb_manifest, chg_seq10['code'], chg_seq10['read_proof'], state='降(无脚本)')
    draft.write_text(cust_head + seq10_boot + '\n待本地复算。\n' + concrete_card, encoding='utf-8')
    t.expect('P1-2 云端已登记领用的第 10 题合格稿本地 verify 仍可签回执（不死锁）',
             run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'), includes=('"verdict": "PASS"', '"receipt"'))
    synced_dup_res = run('muse_gate', 'verify', '--draft', draft, '--type', 'customer')
    synced_dup_out = synced_dup_res.stdout + synced_dup_res.stderr
    t.verify(
        'P1-2 第 10 题签过回执后再复用被拒且提示下一题号(17)',
        synced_dup_res.returncode == 1 and 'CHALLENGE_EXPIRED' in synced_dup_out and '第 17 题' in synced_dup_out and '"next_challenge_seq": 17' in synced_dup_out,
        synced_dup_out.strip(),
    )

    kb_low_st = run('kbpack', 'status')
    gate_low_st = run('muse_gate', 'status')
    hb_low_res = run('muse_gate', 'heartbeat')
    hb_low_json = _read_json(inst / 'os/state/muse-heartbeat.json')
    t.verify(
        'P1-2 剩余题数少于 5 时 kbpack/gate status 与心跳提示本地重新导出',
        kb_low_st.returncode == 0 and '"remaining": 4' in kb_low_st.stdout and '"reexport_hint"' in kb_low_st.stdout
        and '"remaining": 4' in gate_low_st.stdout and '"reexport_hint"' in gate_low_st.stdout
        and '"remaining": 4' in hb_low_res.stdout and '"reexport_hint"' in hb_low_res.stdout
        and bool(hb_low_json.get('reexport_hint')),
        hb_low_res.stdout + gate_low_st.stdout,
    )

    export_dir2 = work / 'kb-export-2'
    t.expect('P1-2 提示后本地重新导出追加连续新题包', run('kbpack', 'export', '--to', export_dir2), includes=('"status": "EXPORTED"',))
    challenges_data2 = _read_json(export_dir2 / 'challenges.json')
    kb_after_reexport = json.loads(run('kbpack', 'status').stdout)
    t.verify(
        'P1-2 重新导出题号连续接续(21..40)且解除低余量提醒',
        [c.get('seq') for c in challenges_data2['challenges']] == list(range(21, 41))
        and kb_after_reexport.get('challenges', {}).get('remaining') == 24
        and not kb_after_reexport.get('reexport_hint'),
    )

    # 18. 新修两项 P1 回归：
    # 18.1 E02 跳过与字母相连代号（B2B/L2/CD-20/ISO9001/40HQ/SKU-001）与百分号以外单位符号内嵌；% 与无空格货币仍拦
    e02_code_start = json.loads(run('muse_gate', 'start', '--type', 'customer').stdout)
    e02_code_rid = e02_code_start['run_id']
    e02_code_boot = _build_boot(inst, e02_code_rid, kb_manifest, e02_code_start['random_code'], e02_code_start['read_proof'])
    e02_codes_body = (
        '\n结论：已核对 Demo Trading LLC 对 B2B 渠道 L2 级别产品 CD-20（SKU-001、ISO9001、40HQ）的包装询问，待主人审核后发送。\n\n'
        '```draft\n'
        'Hi Alex, we noted your B2B inquiry for CD-20 (SKU-001) under ISO9001 and 40HQ loading.\n'
        '```\n'
        + concrete_card
    )
    draft.write_text(cust_head + e02_code_boot + e02_codes_body, encoding='utf-8')
    t.expect(
        '含 B2B/CD-20/40HQ/ISO9001/SKU-001 代号的合格客户稿不被 E02 拦',
        run('muse_gate', 'check', '--type', 'customer', '--draft', draft, '--run', e02_code_rid),
        includes=('"verdict": "PASS"', '"receipt"'),
    )
    expect_fail_no_receipt(
        '无出处规格 1200W/220V/5000mAh/10kg/45℃/3HP/50Hz/15m/8h 仍触发 E02', 'customer',
        cust_head + e02_code_boot + '\n结论：CD-20 功率 1200W，电压 220V，电池 5000mAh，整机 10kg，工作温度 45℃，3HP、50Hz、15m、8h。\n' + concrete_card,
        e02_code_rid, ('E02',),
    )
    for _spec in ('1200w', '5000mah', '1.5KW', '3000GPH', '200CFM', '2Ton', '30deg', '30d', '45D', '24DC', 'IP69K', 'IP6X', '220V-240V', '50x30x20cm', '10kΩ', 'IP68'):
        expect_fail_no_receipt(
            f'无出处规格 {_spec}（小写/复合/等级写法）仍触发 E02', 'customer',
            cust_head + e02_code_boot + f'\n结论：CD-20 参数 {_spec}。\n' + concrete_card,
            e02_code_rid, ('E02',),
        )
    expect_fail_no_receipt(
        '百分号 15% 无出处仍触发 E02', 'customer',
        cust_head + e02_code_boot + '\n结论：本次 B2B 客户申请 15% 折扣。\n' + concrete_card,
        e02_code_rid, ('E02',),
    )
    expect_fail_no_receipt(
        '无空格货币 100USD 无出处仍触发 E02', 'customer',
        cust_head + e02_code_boot + '\n结论：CD-20 报价 100USD。\n' + concrete_card,
        e02_code_rid, ('E02',),
    )

    # 18.2 呈现检查算表格格字数先剥 [source:...]；E02 允许 [source:...] 写在表格行末列或段落末尾
    tbl_src_start = json.loads(run('muse_gate', 'start', '--type', 'report').stdout)
    tbl_src_rid = tbl_src_start['run_id']
    tbl_src_boot = _build_boot(inst, tbl_src_rid, kb_manifest, tbl_src_start['random_code'], tbl_src_start['read_proof'])
    src_ref = f'[source:trade/company-profile/product-master.md#{valid_fact}]'
    tbl_src_report = (
        '\n结论：已核对 CD-20 样品单价与最小起订量。\n\n'
        '| 型号 | 起订量 | 来源 |\n'
        '|---|---|---|\n'
        f'| CD-20 | 150 pcs | {src_ref} |\n\n'
        '本期样品单价 320.50 USD，\n'
        f'最小起订量 150 pcs，交期 30 天。{src_ref}\n'
        + concrete_card
    )
    draft.write_text(tbl_src_boot + tbl_src_report, encoding='utf-8')
    t.expect(
        '表格带出处标记且段落末尾附来源的合格汇报通过 E02 与呈现检查',
        run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', tbl_src_rid),
        includes=('"verdict": "PASS"', '"receipt"'),
    )
    para_next_line_report = (
        '\n结论：已核对 CD-20 样品单价。\n\n'
        '本期样品单价 320.50 USD，\n'
        '最小起订量 150 pcs，交期 30 天。\n'
        f'{src_ref}\n'
        + concrete_card
    )
    draft.write_text(tbl_src_boot + para_next_line_report, encoding='utf-8')
    t.expect(
        '多行段落紧随末尾单独写 [source:...] 通过 E02',
        run('muse_gate', 'check', '--type', 'report', '--draft', draft, '--run', tbl_src_rid),
        includes=('"verdict": "PASS"', '"receipt"'),
    )
    expect_fail_no_receipt(
        '未带出处的前段不被后段 [source:...] 越段背书', 'report',
        tbl_src_boot + f'\n结论：前段报价 98765 USD。\n\n后段 MOQ 150 pcs。{src_ref}\n' + concrete_card,
        tbl_src_rid, ('E02',),
    )
    expect_fail_no_receipt(
        '表格无出处行不被下一行 [source:...] 背书', 'report',
        tbl_src_boot + f'\n结论：核对表。\n\n| 型号 | 数量 | 来源 |\n|---|---|---|\n| CD-20 | 999 pcs | 待补 |\n| CD-20 | 150 pcs | {src_ref} |\n' + concrete_card,
        tbl_src_rid, ('E02',),
    )

    # 18.3 无脚本技能读证：前 6 字定位提示、短技能（<3 句）降级「什么时候用」节首句、同句跨题可复用、仅禁同题复用
    short_skill_dir = inst / 'os/skills/short-demo'
    short_skill_dir.mkdir(parents=True, exist_ok=True)
    when_sentence = '当客户询问标准箱规与托盘装载方案时使用本技能，其余情况转路由。'
    (short_skill_dir / 'SKILL.md').write_text(
        '---\nname: short-demo\ndescription: 简短箱规核对技能。\n---\n\n'
        '# 短技能示例\n\n'
        '## 什么时候用\n'
        f'{when_sentence}\n\n'
        '## 步骤\n'
        '1. 核对箱规。\n',
        encoding='utf-8',
    )
    three_skill_dir = inst / 'os/skills/three-sent-demo'
    three_skill_dir.mkdir(parents=True, exist_ok=True)
    (three_skill_dir / 'SKILL.md').write_text(
        '---\nname: three-sent-demo\ndescription: 三句技能跨题复用测试。\n---\n\n'
        '# 三句技能示例\n\n'
        '## 什么时候用\n'
        '当需要核对三句技能测试场景时使用本技能，不得跳过校验。\n\n'
        '## 步骤\n'
        '1. 第一步先核对客户来信中的产品型号与包装要求。\n'
        '2. 第二步核对公司档案中的标准箱规与装载参数。\n',
        encoding='utf-8',
    )
    short_sha12 = hashlib.sha256((short_skill_dir / 'SKILL.md').read_bytes()).hexdigest()[:12]
    three_sha12 = hashlib.sha256((three_skill_dir / 'SKILL.md').read_bytes()).hexdigest()[:12]
    t.expect('新增短技能与三句技能后 kbpack build 成功', run('kbpack', 'build'), includes=('"status": "BUILT"',))
    export_dir3 = work / 'kb-export-short'
    t.expect('新增短技能后 kbpack export 成功', run('kbpack', 'export', '--to', export_dir3), includes=('"status": "EXPORTED"',))
    # 新增技能会改变设置渲染来源，先重渲染并回显核对，让设置回到 READY（避免 E12 干扰本段要测的抽查题逻辑）。
    t.expect('新增技能后 muse 重渲染', run('engine_setup', 'render', '--engine', 'muse'))
    t.expect('新增技能后 muse 回显就绪', run('engine_setup', 'status', '--engine', 'muse', '--echo-dir', inst / 'os/muse/export'), includes=('READY',))
    kb_manifest_short = _read_json(manifest_path)
    short_challenges = _read_json(export_dir3 / 'challenges.json')['challenges']

    def _locate_quote_by_hint(skill_path, hint, mode=None):
        raw = skill_path.read_text(encoding='utf-8')
        # 按独立解析出的句子边界匹配，不从整行中间截断；随机抽到任何一句均可复现。
        matches = [sentence for sentence in _extract_skill_sentences(raw) if sentence.startswith(hint)]
        quotes = {re.sub(r'\s+', ' ', sentence).strip()[:20].strip() for sentence in matches}
        if len(quotes) == 1:
            return quotes.pop()
        raise AssertionError(f'未按前6字提示 {hint!r} 定位到 {skill_path}')

    # 仅测试抽句使用固定种子；不改生产运行号、验证码或随机源。
    seeded = subprocess.run([sys.executable, '-B', '-c',
        "import json,random,sys;sys.path.insert(0,'os/bin');import kbpack;"
        "raw=open('os/skills/ft-chat-reply/SKILL.md').read();rng=random.Random(20261219);"
        "print(json.dumps([kbpack._build_skill_challenge_entry('ft-chat-reply',raw,rng=rng) for _ in range(100)]))"],
        cwd=inst,capture_output=True,text=True,timeout=60)
    seeded_rows = json.loads(seeded.stdout) if seeded.returncode == 0 else []
    seeded_quotes = [_locate_quote_by_hint(inst/'os/skills/ft-chat-reply/SKILL.md', row['hint'], row.get('mode')) for row in seeded_rows]
    t.verify('固定种子百次抽句均唯一定位且句界稳定',len(seeded_quotes)==100 and all(seeded_quotes),seeded.stderr)

    t.verify(
        '短技能与普通技能抽查题均直接含目标技能名与唯一定位提示（6–20 字）',
        len(short_challenges) >= 5
        and all(
            sc.get('short-demo', {}).get('skill') == 'short-demo'
            and sc.get('short-demo', {}).get('hint') == '当客户询问标'
            and sc.get('three-sent-demo', {}).get('skill') == 'three-sent-demo'
            and 1 <= len(sc.get('three-sent-demo', {}).get('hint', '')) <= 20
            and sc.get('ft-chat-reply', {}).get('skill') == 'ft-chat-reply'
            and 1 <= len(sc.get('ft-chat-reply', {}).get('hint', '')) <= 20
            for sc in (c['skill_challenges'] for c in short_challenges)
        ),
    )

    short_5_ok = True
    short_5_detail = ''
    for i in range(5):
        sc_item = short_challenges[i]
        sd_sc = sc_item['skill_challenges']['short-demo']
        sd_quote = _locate_quote_by_hint(short_skill_dir / 'SKILL.md', sd_sc['hint'], mode=sd_sc.get('mode'))
        th_sc = sc_item['skill_challenges']['three-sent-demo']
        th_quote = _locate_quote_by_hint(three_skill_dir / 'SKILL.md', th_sc['hint'], mode=th_sc.get('mode'))
        chat_sc = sc_item['skill_challenges']['ft-chat-reply']
        chat_quote = _locate_quote_by_hint(inst / 'os/skills/ft-chat-reply/SKILL.md', chat_sc['hint'], mode=chat_sc.get('mode'))
        sc_boot = _build_boot(
            inst, 'NO_RUN', kb_manifest_short, sc_item['code'], sc_item['read_proof'],
            skill_expr=f'short-demo@待算="{sd_quote}", three-sent-demo@待算="{th_quote}", ft-chat-reply@待算="{chat_quote}"',
            state='降(无脚本)',
        )
        draft.write_text(
            cust_head + sc_boot + '\n待本地复算。\n结论：已按 short-demo、three-sent-demo 与 ft-chat-reply 核对箱规草稿。\n' + concrete_card,
            encoding='utf-8',
        )
        vres = run('muse_gate', 'verify', '--draft', draft, '--type', 'customer')
        if vres.returncode != 0 or '"verdict": "PASS"' not in vres.stdout or short_sha12 not in vres.stdout or three_sha12 not in vres.stdout:
            short_5_ok = False
            short_5_detail = vres.stdout + vres.stderr
            break
    t.verify('短技能与三句技能连续 5 题按前6字提示定位引对句子 verify 全通过', short_5_ok, short_5_detail.strip())

    reuse_item = short_challenges[0]
    reuse_sc = reuse_item['skill_challenges']['short-demo']
    reuse_quote = _locate_quote_by_hint(short_skill_dir / 'SKILL.md', reuse_sc['hint'], mode=reuse_sc.get('mode'))
    reuse_boot = _build_boot(
        inst, 'NO_RUN', kb_manifest_short, reuse_item['code'], reuse_item['read_proof'],
        skill_expr=f'short-demo@待算="{reuse_quote}"',
        state='降(无脚本)',
    )
    draft.write_text(
        cust_head + reuse_boot + '\n待本地复算。\n结论：已按 short-demo 核对箱规草稿。\n' + concrete_card,
        encoding='utf-8',
    )
    t.expect(
        '短技能同一抽查题复用仍被拒绝',
        run('muse_gate', 'verify', '--draft', draft, '--type', 'customer'),
        1, ('CHALLENGE_EXPIRED',),
    )
