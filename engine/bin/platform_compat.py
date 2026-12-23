#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。标准库跨平台文件操作；不降低链接、互斥与保留原件边界。"""
import os
import stat
import sys
import time
from contextlib import contextmanager
from pathlib import Path


def configure_output():
    # Windows 管道和旧控制台代码页不能可靠表示中文；统一工具输出为 UTF-8。
    if os.name == 'nt':
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, 'reconfigure'):
                stream.reconfigure(encoding='utf-8', errors='backslashreplace')


def linklike(path):
    """同时拒绝 Windows junction/reparse points，不能只检查符号链接。"""
    path = Path(path)
    if path.is_symlink():
        return True
    try:
        return bool(getattr(path.lstat(), 'st_file_attributes', 0) &
                    getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0x400))
    except FileNotFoundError:
        return False


def lock_stream(stream, unlock=False):
    if os.name == 'nt':
        import msvcrt
        stream.seek(0)
        if unlock:
            msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            return
        if not stream.read(1):
            stream.write(b'\0'); stream.flush()
        deadline = time.monotonic() + 60
        while True:
            stream.seek(0)
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                return
            except OSError as exc:
                if time.monotonic() >= deadline:
                    raise ValueError('另一项操作正在使用这些文件，请等它完成后重试。') from exc
                time.sleep(0.1)
    else:
        import fcntl
        fcntl.flock(stream, fcntl.LOCK_UN if unlock else fcntl.LOCK_EX)


@contextmanager
def file_lock(path):
    path = Path(path)
    if any(linklike(p) for p in (path, *path.parents)):
        raise ValueError('锁文件路径不得经过链接：' + str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_RDWR | os.O_CREAT | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_BINARY', 0)
    with os.fdopen(os.open(path, flags, 0o600), 'r+b') as stream:
        opened, current = os.fstat(stream.fileno()), path.lstat()
        if (not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1 or linklike(path)
                or (opened.st_dev, opened.st_ino) != (current.st_dev, current.st_ino)):
            raise ValueError('锁文件须是未改动的普通文件，不得使用链接：' + str(path))
        lock_stream(stream)
        try:
            yield
        finally:
            lock_stream(stream, unlock=True)


class FileBusyError(ValueError):
    """文件占用或权限不足；候选文件须保留供再次处理。"""


def replace_file(source, target):
    """失败不删除任一文件；调用方也须保留临时文件供重试或检查。"""
    try:
        os.replace(source, target)
    except OSError as exc:
        if isinstance(exc, PermissionError) or getattr(exc, 'winerror', None) in (32, 33):
            raise FileBusyError('文件正在使用或没有写入权限，请关闭打开它的程序并检查权限后重试。'
                             '原文件保持不变；待写入文件保留在：' + str(source)) from exc
        raise


def private_mode(path, mode):
    # Windows chmod 只有只读位，不能提供 POSIX 私密权限；保留目录已有 ACL。
    if os.name != 'nt':
        os.chmod(path, mode)
