#!/usr/bin/env python3
"""读者：两者。离线检查全仓 Markdown 技能引用及技能/工具数量。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# 这些反引号词是状态、研究文件名或普通术语，不是技能引用。
TERMS = set('benchmark-seeds cad-or-real channel-support concept-only content-ops do-not-send expert-map game-changer pixel-preserved qualify-light real-capture review-thresholds role-based route-finding long-line product-line sharon-aios-trade win-win owner-confirmed-sent'.split())


def references(line):
    found = set(re.findall(r'(?<![\w-])(?:ft|content|overseas)-[a-z0-9]+(?:-[a-z0-9]+)*(?![a-z0-9.-])', line))
    found.update(re.findall(r'(?:engine/|os/)?skills/([a-z_][a-z0-9_-]*)(?=[/`\s)])', line))
    found.update(t for t in re.findall(r'`([a-z][a-z0-9]*(?:-[a-z0-9]+)+)`', line) if t not in TERMS)
    found.update(re.findall(r'(?:技能|交给|交|调用|走|→)\s*[`「]?([a-z][a-z0-9]*(?:-[a-z0-9]+)+)(?![a-z0-9.-])', line))
    return found - TERMS


def check(root=ROOT):
    skills = {p.name for p in (root / 'engine/skills').iterdir() if (p / 'SKILL.md').is_file()}
    errors = []
    count = 0
    for path in sorted(root.rglob('*.md')):
        if any(part in {'.git', '.tmp-test', '__pycache__'} for part in path.relative_to(root).parts):
            continue
        count += 1
        for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            for ref in sorted(references(line) - skills):
                errors.append(f'{path.relative_to(root)}:{number}: 不存在的技能 {ref}')
    packs = json.loads((root / 'engine/packs.json').read_text(encoding='utf-8'))
    selected = {s for p in packs['editions']['trade'] for s in packs['packs'][p]}
    for ref in sorted(selected - skills):
        errors.append('packs.json: 不存在的技能 ' + ref)
    tools = len(list((root / 'engine/bin').glob('*.py')))
    expected = f'一共有 {len(selected)} 个技能和 {tools} 个后台小工具'
    if expected not in (root / 'docs/SKILLS.md').read_text(encoding='utf-8'):
        errors.append('docs/SKILLS.md: 数量与 packs.json/实际工具不一致')
    return count, errors


def main():
    count, errors = check()
    for error in errors:
        print(error)
    print(f'Markdown {count} 份；技能引用错误 {len(errors)} 项')
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
