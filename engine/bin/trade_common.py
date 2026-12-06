#!/usr/bin/env python3
"""读者：AI。实例路径、不可覆盖写入及文件校验的共享实现。"""
import sys
sys.dont_write_bytecode = True
import datetime as dt
import hashlib
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT_SUFFIXES = {'.md', '.txt', '.csv', '.json', '.yaml', '.yml', '.html', '.xml', '.tsv'}


def stamp():
    return dt.datetime.now().astimezone().strftime('%Y%m%dT%H%M%S%f')


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def inside(value, base=ROOT):
    p = Path(value).expanduser()
    p = p if p.is_absolute() else ROOT / p
    # Refuse symlink traversal even if the current link points inside.
    if any(q.is_symlink() for q in (p, *p.parents)):
        raise ValueError('目标路径不得经过符号链接：' + str(p))
    p = p.resolve()
    if p == base.resolve() or base.resolve() not in p.parents:
        raise ValueError('目标必须位于 ' + str(base))
    return p


def unique(path):
    path = Path(path)
    candidate, n = path, 1
    while candidate.exists() or candidate.is_symlink():
        candidate = path.with_name(f'{path.stem}-{n}{path.suffix}')
        n += 1
    return candidate


def copy_new(src, dst):
    dst = unique(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with src.open('rb') as source, dst.open('xb') as target:
        shutil.copyfileobj(source, target)
    if digest(src) != digest(dst):
        raise ValueError('复制校验失败，保留两份文件：' + str(dst))
    return dst


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.writing-' + stamp())
    with tmp.open('x', encoding='utf-8') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')
    os.replace(tmp, path)


def safe_name(value):
    value = str(value).strip()
    if not value or value in {'.', '..'} or re.search(r'[/\\\x00-\x1f]', value):
        raise ValueError('名称不能为空或包含路径分隔符、控制字符')
    return value


def main_guard(fn):
    try:
        return fn() or 0
    except (OSError, ValueError, UnicodeError, KeyError, TypeError, ArithmeticError) as e:
        print('未完成：' + str(e), file=sys.stderr)
        return 1
