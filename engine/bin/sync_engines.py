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


def generate():
    for rel, body in rendered().items():
        p = ROOT / rel
        if p.is_symlink(): raise ValueError('入口不允许符号链接：' + rel)
        if p.exists() and p.read_text(encoding='utf-8') != body:
            backup = ROOT / 'os/state/engine-backups' / stamp() / rel
            backup.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, backup)
            print('旧入口已保全：' + str(backup.relative_to(ROOT)))
        p.write_text(body, encoding='utf-8')
    print('五家入口已从 os/kernel/frontdoor.md 生成；Claude 经 @AGENTS.md 共享同一块，Grok 命令行共用 AGENTS.md')


def fingerprint(folder):
    return {str(p.relative_to(folder)): digest(p) for p in sorted(folder.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts
            and p.relative_to(folder).parts[0] != 'shared'}  # shared 是 _vendor-shared 的兼容别名，内容已在真目录计入


def skills(mode='symlink'):
    src = ROOT / 'os/skills'; hashes = fingerprint(src)
    for rel in DESTS:
        dst = ROOT / rel
        inside(dst.parent)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if mode == 'symlink':
            if dst.is_symlink():
                if dst.resolve() == src.resolve(): continue
                raise ValueError('已有不同技能链接，先归并：' + rel)
            if dst.exists(): raise ValueError('已有技能目录，使用 --mode copy 合并或先归并：' + rel)
            dst.symlink_to(Path('../os/skills'), target_is_directory=True)
        else:
            if dst.is_symlink(): raise ValueError('已有技能链接，切换复制模式前先移走链接：' + rel)
            oldpath = ROOT / 'os/state/skills-manifest.json'
            old = json.loads(oldpath.read_text()).get('files', {}) if oldpath.exists() else {}
            for name, sha in hashes.items():
                target = inside(dst / name)
                if target.exists() and digest(target) not in (sha, old.get(name)):
                    raise ValueError('引擎副本有本地改动，拒绝覆盖：' + str(target))
            for name in hashes:
                target = inside(dst / name); target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src / name, target)
            for name in set(old) - set(hashes):
                target = inside(dst / name)
                if target.exists():
                    backup = unique(ROOT / 'os/state/skill-retired' / Path(rel).parts[0] / name)
                    backup.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(target), str(backup))
        alias = dst / 'shared'
        if mode == 'copy' and (src / '_vendor-shared').is_dir():
            if alias.exists() or alias.is_symlink():
                if not alias.is_symlink() or alias.resolve() != (dst / '_vendor-shared').resolve():
                    raise ValueError('shared 兼容入口有冲突：' + str(alias))
            else: alias.symlink_to('_vendor-shared', target_is_directory=True)
    save_json(ROOT / 'os/state/skills-manifest.json', {'mode': mode, 'targets': DESTS, 'files': hashes, 'time': stamp()})
    print(f'技能已同步：{len(hashes)} 个文件，模式 {mode}')


def check():
    errors = []
    for rel, body in rendered().items():
        p = ROOT / rel
        if not p.is_file() or p.read_text(encoding='utf-8') != body:
            errors.append(rel + ' 共享块或已登记专属块不一致')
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
    for e in errors: print('报警：' + e)
    if not errors: print('前门共享块、专属块登记、三引擎技能指纹校验通过')
    return bool(errors)


def main():
    p = ChineseParser(description=__doc__); sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('generate'); sub.add_parser('check')
    a = sub.add_parser('skills'); a.add_argument('--mode', choices=['symlink', 'copy'], default='symlink')
    a = p.parse_args()
    if a.cmd == 'generate': generate()
    elif a.cmd == 'skills': skills(a.mode)
    else: return check()

if __name__ == '__main__': sys.exit(main_guard(main))
