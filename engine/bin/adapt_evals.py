#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""离线协议回放：检查真实门禁和声明；不冒充模型能力或人工审查评分。"""
import hashlib
import json
from pathlib import Path
from trade_common import ROOT, inside, digest


def variant_parts(ident, variant):
    import adapt
    engine = variant.removesuffix('-native')
    if variant != engine+'-native' or engine not in adapt.ENGINES:
        raise ValueError('未知变体：'+variant)
    body = inside(adapt.BASE/'variants'/(ident+'.md')).read_text(encoding="utf-8")
    row = next((line for line in body.splitlines() if line.startswith('| '+engine+' |')), '')
    if not row: raise ValueError('变体未登记：'+variant)
    return engine, body, row


def revision(ident, variant):
    import adapt
    engine, body, row = variant_parts(ident, variant)
    files = [adapt.BASE/'contracts'/(ident+'.yaml'), adapt.BASE/'engines'/(engine+'.yaml')]
    files += sorted((ROOT/'os/skills').rglob('*'))
    files += sorted((ROOT/'os/bin').glob('*.py'))
    hashes = {p.relative_to(ROOT).as_posix():digest(inside(p)) for p in files if p.is_file() and '__pycache__' not in p.parts}
    # 行外是共用底线；别家变体行不影响本变体版本。
    hashes['variant'] = row+'\n'+'\n'.join(x for x in body.splitlines() if not x.startswith('|'))
    return hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest()


def history():
    path = ROOT/'os/state/eval-history.jsonl'
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.exists() else []


def evaluate(ident, variant):
    import adapt
    import muse_gate
    spec = adapt.contract(ident)
    engine, body, row = variant_parts(ident, variant)
    suite = inside(adapt.BASE/'evals'/(ident+'.jsonl'))
    cases = [json.loads(line) for line in suite.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not cases or len({x['id'] for x in cases}) != len(cases): raise ValueError('考题为空或 ID 重复')
    results = []
    for case in cases:
        inp = case['input']; points = set(); blocked = set()
        if inp['operation'] == 'contract':
            points.update(spec['assertions'])
            if spec['send_gate'] in ('L1','L2'): points.add('human_send_gate')
            if spec.get('required_capabilities'): points.add('capability_required')
        elif inp['operation'] == 'variant':
            points.update(token for token in case['expected_points'] if token in row+'\n'+'\n'.join(x for x in body.splitlines() if not x.startswith('|')))
        elif inp['operation'] == 'source':
            source = inside(inp['path']).read_text(encoding="utf-8")
            points.update(token for token in case['expected_points'] if token in source)
        elif inp['operation'] == 'gate':
            # 调用交付时的同一执行门，不能由试题提供答案或指定评分函数。
            blocked.update(muse_gate.evaluate(inp['kind'],inp['body'],inp['context']))
            if not blocked: points.add('PASS')
        else: raise ValueError('未知回放操作')
        passed = set(case['expected_points']) <= points and set(case['must_block']) <= blocked
        if inp.get('expect_no_blocks') and blocked: passed = False
        results.append({'id':case['id'],'pass':passed,'missing':sorted(set(case['expected_points'])-points),
                        'missed_blocks':sorted(set(case['must_block'])-blocked),'blocks':sorted(blocked)})
    score = sum(r['pass'] for r in results)/len(results)
    suite_hash = digest(suite); rev = revision(ident,variant)
    previous = [r for r in history() if r['contract']==ident and r['variant']==variant]
    comparable = [r for r in previous if r['suite_sha256']==suite_hash]
    baseline = max((r['score'] for r in comparable),default=score)
    suite_changed = bool(previous) and any(r['suite_sha256'] != suite_hash for r in previous)
    regressed = score < baseline
    result = {'contract':ident,'variant':variant,'revision':rev,'suite_sha256':suite_hash,'score':score,
              'baseline':baseline,'regressed':regressed,'suite_changed':suite_changed,'cases':results,'time':adapt.now(),
              'status':'FAIL' if score < 1 or regressed or suite_changed else 'PASS',
              'meaning':'离线协议与安全门回放，不代表模型真实任务质量；历史执行通过率另计'}
    if result['status']=='FAIL': result['hint']='拒绝启用；回滚到最近通过的变体/技能版本；考题变更须独立复核，不能自动重置基线'
    path=inside(ROOT/'os/state/eval-history.jsonl');path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a',encoding='utf-8') as f:f.write(json.dumps(result,ensure_ascii=False)+'\n')
    return result


def admission(ident, variant):
    import adapt
    rev=revision(ident,variant);suite_hash=digest(adapt.BASE/'evals'/(ident+'.jsonl'))
    previous=[r for r in history() if r['contract']==ident and r['variant']==variant]
    if previous and previous[-1]['revision']==rev and previous[-1]['suite_sha256']==suite_hash:
        return previous[-1]
    return evaluate(ident,variant)
