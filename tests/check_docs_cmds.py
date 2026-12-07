#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。离线核对所有文档中的 os/bin Python 入口；不执行文档命令。"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
CALL = re.compile(r'os/bin/([A-Za-z0-9_-]+\.py)\b')
DOC_SUFFIXES = {'.md', '.txt', '.rst', '.html', '.tmpl'}


def check(root=ROOT, bin_dir=None):
    root = Path(root)
    bin_dir = Path(bin_dir) if bin_dir else root / 'engine/bin'
    errors, count = [], 0
    for path in sorted(root.rglob('*')):
        if any(p in {'.git', '.tmp-test', '__pycache__'} for p in path.relative_to(root).parts):
            continue
        if not path.is_file() or path.suffix.lower() not in DOC_SUFFIXES:
            continue
        if path.is_symlink() or any(p.is_symlink() for p in path.parents):
            continue
        for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            for name in CALL.findall(line):
                count += 1
                target = bin_dir / name
                if not target.is_file() or target.is_symlink():
                    errors.append(f'{path.relative_to(root)}:{number}: 不存在的命令 os/bin/{name}')
    return count, errors


def main():
    count, errors = check()
    for error in errors:
        print(error)
    print(f'文档命令引用 {count} 处；不存在的入口 {len(errors)} 项')
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
