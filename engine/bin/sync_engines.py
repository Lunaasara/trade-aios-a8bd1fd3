#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。单一前门正本生成三引擎入口，技能同步及指纹核验。"""
import sys
sys.dont_write_bytecode = True
import json
import shutil
from pathlib import Path
from customer import ChineseParser
from trade_common import ROOT, digest, stamp, save_json, unique, inside, main_guard

START, END = '<!-- shared:start -->\n', '<!-- shared:end -->\n'
DESTS = ['.claude/skills', '.agents/skills', '.gemini/skills']


def rendered():
    master = (ROOT / 'os/kernel/frontdoor.md').read_text(encoding='utf-8')
    if START.strip() in master or END.strip() in master:
        raise ValueError('正本不应含生成标记')
    config = json.loads((ROOT / 'os/kernel/engine-blocks.json').read_text(encoding='utf-8'))
    out = {}
    for name, engine in [('AGENTS.md', 'codex'), ('CLAUDE.md', 'claude'), ('GEMINI.md', 'gemini'), ('MUSE.md','muse'), ('GROKBOT.md','grok')]:
        if engine not in config or not isinstance(config[engine], str): raise ValueError('专属块未登记：' + engine)
        shared = '@AGENTS.md\n\n' if engine == 'claude' else START + master.rstrip('\n') + '\n' + END
        out[name] = shared + f'<!-- engine:{engine}:start -->\n' + config[engine].rstrip('\n') + f'\n<!-- engine:{engine}:end -->\n'
        if name=='AGENTS.md': out[name]+='\n<!-- engine:grok:start -->\n'+config['grok'].rstrip('\n')+'\n<!-- engine:grok:end -->\n'
    return out


def _load_state(name):
    path = inside(ROOT / 'os/state' / name)
    return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}


def register_candidates():
    """与安装器共用待合并账；正文一致才算已采纳，不能因候选存在报完成。"""
    import datetime
    start, end = '<!-- settings-candidates:start -->', '<!-- settings-candidates:end -->'
    jp = inside(ROOT / 'os/pending-merges.json')
    mp = inside(ROOT / 'os/pending-merges.md')
    entries = json.loads(jp.read_text(encoding="utf-8")) if jp.exists() else []
    prior = {r['new_file']: r for r in entries}
    entries = [r for r in entries if r.get('kind') != 'settings-candidate'
               and not r.get('new_file', '').startswith('os/local/settings-candidates/')]
    additions = []
    for rel in list(rendered()) + ['SOUL.md', '.gemini/settings.json']:
        candidate = inside(ROOT / 'os/local/settings-candidates' / rel)
        target = ROOT / rel
        if not candidate.is_file():
            continue
        try:
            adopted = inside(target).is_file() and target.read_bytes() == candidate.read_bytes()
        except ValueError:
            adopted = False
        if adopted:
            continue
        cr = candidate.relative_to(ROOT).as_posix()
        additions.append(dict(file=rel, new_file=cr, kind='settings-candidate', security=True,
                              first_seen=prior.get(cr, {}).get('first_seen') or datetime.date.today().isoformat()))
    save_json(jp, entries + additions)
    body = mp.read_text(encoding='utf-8') if mp.exists() else '读者：两者。\n\n# 待合并更新清单\n'
    import re
    body = re.sub(re.escape(start) + r'.*?' + re.escape(end), '', body, flags=re.S).rstrip()
    # 安装器可能已登记同一候选，统一用本节展示，避免重复计数。
    body = '\n'.join(line for line in body.splitlines() if '→ 新版在 os/local/settings-candidates/' not in line)
    # 汇总句也从同一账本重算，避免采纳后仍显示旧数量。
    body = '\n'.join(line for line in body.splitlines() if not line.startswith((
        '现在共有 ', '现在没有待合并的更新', '常规文件无待合并；设置候选见下方')))
    total = entries + additions
    summary = ('现在共有 ' + str(len(total)) + ' 份待合并／待采纳，其中安全类 '
               + str(sum(bool(r.get('security')) for r in total)) + ' 份。') if total else '现在没有待合并或待采纳的更新。'
    lines = [start, '## 设置候选' + ('（黄色：待采纳）' if additions else ''), summary]
    lines += ['- [ ] 【待采纳】' + r['file'] + ' → ' + r['new_file'] + '；请主人核对语义后决定' for r in additions]
    if not additions:
        lines.append('当前无待采纳设置候选。')
    lines.append(end)
    mp.write_text(body + '\n\n' + '\n'.join(lines) + '\n', encoding='utf-8')


def generate(preserve_existing=True):
    """首次生成前已有才登记 preexisting；之后生成的入口永不重新认领。"""
    origins = _load_state('entry-origins.json')
    preserved = _load_state('preserved-settings.json')
    known_generation = bool(origins) or (ROOT / 'os/state/preserved-settings.json').exists() or (ROOT / 'os/state/skills-manifest.json').exists()
    for rel, body in rendered().items():
        p = ROOT / rel
        exists = p.exists() or p.is_symlink()
        if rel not in origins:
            origins[rel] = {'origin': 'unknown' if known_generation else 'preexisting' if exists else 'generated'}
            if exists and not known_generation:
                preserved[rel] = {'symlink': str(p.readlink())} if p.is_symlink() else {'original': digest(p)}
        # 迁移老登记时不能证明创建前已存在，不继承成原有设置。
        if origins[rel]['origin'] != 'preexisting':
            preserved.pop(rel, None)
        if exists:
            if p.is_file() and not p.is_symlink() and p.read_bytes() != body.encode('utf-8'):
                backup = inside(ROOT / 'os/state/engine-backups' / digest(p) / rel)
                if not backup.exists():
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, backup)
                if backup.read_bytes() != p.read_bytes():
                    raise ValueError('入口备份回读失败：' + rel)
            candidate = inside(ROOT / 'os/local/settings-candidates' / rel)
            candidate.parent.mkdir(parents=True, exist_ok=True)
            candidate.write_text(body, encoding='utf-8')
            print('保留现有入口，补充候选另存：' + rel)
        else:
            inside(p).write_text(body, encoding='utf-8')
            origins[rel] = {'origin': 'generated'}
            preserved.pop(rel, None)
    save_json(ROOT / 'os/state/entry-origins.json', origins)
    save_json(ROOT / 'os/state/preserved-settings.json', preserved)
    note = inside(ROOT / 'os/local/settings-candidates/additions-conflicts.md')
    note.parent.mkdir(parents=True, exist_ok=True)
    note.write_text('读者：两者。\n\n# 新增项／与原有冲突项\n\n- 新增项：外贸规矩、出门检查与技能入口，均为补充候选。\n- 与原有冲突项：尚未分析原设置的语义冲突，建议保留原有；不能把内容差异当成主人同意。\n- 表达习惯按原有；业务规则列出让主人选；安全限制不改设置，只停相关动作。\n- 冲突一次最多5条，其余默认按原有；主人点头才加建议。\n- 候选一致不代表已加载，未采纳项登记 os/pending-merges.md 并显示黄色。\n', encoding='utf-8')
    register_candidates()
    for warning in entry_warnings():
        print('黄色告警：' + warning)
    print('入口候选已从 os/kernel/frontdoor.md 生成；已有入口原样保留')


def fingerprint(folder):
    return {p.relative_to(folder).as_posix(): digest(p) for p in sorted(folder.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts
            and p.relative_to(folder).parts[0] != 'shared'}  # shared 是 _vendor-shared 的兼容别名，内容已在真目录计入


def _copy_skill_tree(src, dst, hashes, old, label):
    for name, sha in hashes.items():
        target = inside(dst / name)
        if target.exists() and digest(target) not in (sha, old.get(name)):
            raise ValueError('引擎副本有本地改动，拒绝覆盖：' + str(target))
    for name in hashes:
        target = inside(dst / name)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / name, target)
    for name in set(old) - set(hashes):
        target = inside(dst / name)
        if target.exists():
            backup = unique(ROOT / 'os/state/skill-retired' / label / name)
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(target), str(backup))


def skills(mode='symlink'):
    src = ROOT / 'os/skills'
    hashes = fingerprint(src)
    olddata = _load_state('skills-manifest.json')
    old = olddata.get('files', {})
    # 曾经因为权限不足退回复制的实例，重跑与升级继续使用复制。
    if olddata.get('mode') == 'copy':
        mode = 'copy'
    actual_modes, aliases = {}, {}
    for rel in DESTS:
        dst = ROOT / rel
        inside(dst.parent)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.is_symlink():
            if dst.resolve() != src.resolve():
                raise ValueError('已有不同技能链接，先归并：' + rel)
            actual_modes[rel] = 'symlink'
            continue
        if mode == 'symlink' and not dst.exists():
            try:
                dst.symlink_to(Path('../os/skills'), target_is_directory=True)
                actual_modes[rel] = 'symlink'
                continue
            except OSError:
                # Windows 未启用开发者模式时，创建链接可能无权限；复制仍可工作。
                mode = 'copy'
        if mode == 'symlink' and dst.exists() and olddata.get('target_modes', {}).get(rel) != 'copy':
            raise ValueError('已有技能目录，使用 --mode copy 合并或先归并：' + rel)
        _copy_skill_tree(src, dst, hashes, old, Path(rel).parts[0])
        actual_modes[rel] = 'copy'
        vendor = dst / '_vendor-shared'
        alias = dst / 'shared'
        if vendor.is_dir():
            if alias.is_symlink():
                if alias.resolve() != vendor.resolve():
                    raise ValueError('shared 兼容入口有冲突：' + str(alias))
                aliases[rel] = 'symlink'
            else:
                if not alias.exists():
                    try:
                        alias.symlink_to('_vendor-shared', target_is_directory=True)
                        aliases[rel] = 'symlink'
                        continue
                    except OSError:
                        pass
                shared_hashes = fingerprint(vendor)
                shared_old = {name[len('_vendor-shared/'):]: digest for name, digest in old.items()
                              if name.startswith('_vendor-shared/')}
                _copy_skill_tree(vendor, alias, shared_hashes, shared_old, Path(rel).parts[0] + '-shared')
                aliases[rel] = 'copy'
    mode = 'copy' if 'copy' in actual_modes.values() else 'symlink'
    save_json(ROOT / 'os/state/skills-manifest.json', {'mode': mode, 'target_modes': actual_modes,
              'shared_modes': aliases, 'targets': DESTS, 'files': hashes, 'time': stamp()})
    print(f'技能已同步：{len(hashes)} 个文件，模式 {mode}')


def shared_matches(rel, body):
    p = ROOT / rel
    if p.is_symlink() or not p.is_file():
        return False
    current = p.read_text(encoding='utf-8')
    if rel == 'CLAUDE.md':
        return '@AGENTS.md' in current.splitlines() and shared_matches('AGENTS.md', rendered()['AGENTS.md'])
    shared = body.split(END, 1)[0] + END
    return current.count(START) == 1 and current.count(END) == 1 and shared in current


def entry_warnings():
    warnings = []
    for rel, body in rendered().items():
        if not shared_matches(rel, body):
            warnings.append(rel + ' 共享红线块缺失或已变化；只报不改，候选待主人核对采纳')
        elif not entry_matches(rel, body):
            warnings.append(rel + ' 入口与当前候选不同；待采纳，不代表新规则生效')
    return warnings


def entry_matches(rel, body):
    p = ROOT / rel
    return not p.is_symlink() and p.is_file() and p.read_text(encoding='utf-8') == body


def check():
    errors = []
    for rel, body in rendered().items():
        if entry_matches(rel, body):
            continue
        candidate = ROOT / 'os/local/settings-candidates' / rel
        if not candidate.is_file() or candidate.is_symlink() or candidate.read_text(encoding='utf-8') != body:
            errors.append(rel + ' 补充候选缺失或与当前规则不一致（已过期），须重新生成并核对')
        else:
            print('现有设置保留，候选未自动生效：' + rel)
    for warning in entry_warnings():
        print('黄色告警：' + warning)
    manifest = ROOT / 'os/state/skills-manifest.json'
    if not manifest.exists(): errors.append('缺少技能指纹清单')
    else:
        data = json.loads(manifest.read_text(encoding='utf-8'))
        expected = data['files']
        if fingerprint(ROOT / 'os/skills') != expected: errors.append('os/skills 指纹不符，需核对后重新同步')
        if data.get('targets') != DESTS: errors.append('技能目标登记不完整')
        for rel in DESTS:
            dst = ROOT / rel
            if not dst.exists() or fingerprint(dst) != expected: errors.append(rel + ' 技能指纹不符')
            alias, vendor = dst / 'shared', dst / '_vendor-shared'
            if vendor.is_dir():
                if alias.is_symlink():
                    if alias.resolve() != vendor.resolve(): errors.append(rel + ' shared 链接目标不符')
                elif not alias.is_dir() or fingerprint(alias) != fingerprint(vendor):
                    errors.append(rel + ' shared 复制内容不符')
        alias, vendor = ROOT / 'os/skills/shared', ROOT / 'os/skills/_vendor-shared'
        if vendor.is_dir() and not alias.is_symlink() and (not alias.is_dir() or fingerprint(alias) != fingerprint(vendor)):
            errors.append('os/skills/shared 复制内容不符')
    for e in errors: print('报警：' + e)
    if not errors: print('候选及技能指纹校验通过；入口状态以黄色告警及待采纳清单为准' if entry_warnings() else '前门共享块、专属块登记、三引擎技能指纹校验通过')
    return bool(errors)


def main():
    p = ChineseParser(description=__doc__); sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('generate').add_argument('--preserve-existing', action='store_true', default=True); sub.add_parser('check')
    a = sub.add_parser('skills'); a.add_argument('--mode', choices=['symlink', 'copy'], default='symlink')
    a = p.parse_args()
    if a.cmd == 'generate': generate(a.preserve_existing)
    elif a.cmd == 'skills': skills(a.mode)
    else: return check()

if __name__ == '__main__': sys.exit(main_guard(main))
