#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。标准库跨平台真实子进程冒烟；Windows 另执行两个 bat，不伪造终端确认。"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
ENV = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1', GITHUB_TOKEN='')


def run(args, cwd, label, input=None, expected=0, env=None):
    result = subprocess.run([str(a) for a in args], cwd=str(cwd), input=input,
                            capture_output=True, text=True, encoding='utf-8', errors='strict',
                            env=env or ENV, timeout=240)
    print(f'{label}｜退出码 {result.returncode}', flush=True)
    print(result.stdout, end='')
    print(result.stderr, end='')
    assert result.returncode == expected, (label, result.returncode, result.stdout, result.stderr)
    assert 'Traceback (most recent call last)' not in result.stdout + result.stderr
    assert '\ufffd' not in result.stdout + result.stderr, '中文输出出现替换字符'
    return result


def tool(instance, name, *args, **kwargs):
    return run([sys.executable, '-B', instance / 'os/bin' / (name + '.py'), *args],
               instance, name + ' ' + ' '.join(map(str, args)), **kwargs)


def metas(instance):
    return [json.loads(p.read_text(encoding='utf-8'))
            for p in sorted((instance / 'os/inbox/pending').glob('*/meta.json'))]


def put(instance, name, text):
    path = instance / 'Muse交件' / name
    path.write_text(text, encoding='utf-8')
    os.utime(path, (time.time() - 10, time.time() - 10))
    return path


def confirm(instance, row, target):
    decision = 'smoke-' + row['id']
    table = instance / 'os/state/主表.md'
    with table.open('a', encoding='utf-8') as stream:
        stream.write(f"\n- {decision} | owner-confirmed | scope:accept | item:{row['id']} | sha256:{row['sha256']} | target:{target}\n")
    return decision


def main():
    with tempfile.TemporaryDirectory(prefix='外贸 冒烟 ') as temp:
        base = Path(temp).resolve()
        instance = base / '本地 正本'
        answers = '虚构用户\n蓝牙耳机（虚构）\n欧洲\nmuse\n'
        install = [sys.executable, '-B', ROOT / 'install/setup.py', '--simple', '--target', instance]
        result = run(install, ROOT, 'simple 首装', input=answers)
        assert '装好了' in result.stdout
        assert (instance / 'os/state/install.log').is_file()
        assert (instance / '收件.command').is_file() and (instance / '收件.bat').is_file()
        result = run(install, ROOT, 'simple 再次安装', input='')
        assert '已经装好了' in result.stdout
        assert str(instance) in result.stdout
        originals = {}
        for number in range(1, 4):
            body = f'---\nsource: muse\ncategory: 报告\n---\n蓝牙耳机虚构报告，第 {number} 份。\n'
            name = f'交件 {number}.md'
            originals[name] = body
            put(instance, name, body)
        tool(instance, 'receive', 'collect')
        rows = metas(instance)
        assert len(rows) == 3 and all(row['status'] == 'pending' for row in rows)
        assert not list((instance / 'os/inbox/receipts').glob('*.json'))
        first = next(row for row in rows if row['original_name'] == '交件 1.md')
        second = next(row for row in rows if row['original_name'] == '交件 2.md')
        target = 'trade/outputs/已核 蓝牙耳机.md'
        failed = tool(instance, 'inbox', 'accept', first['id'], '--to', target, expected=1)
        assert '确认' in failed.stdout + failed.stderr
        assert not (instance / target).exists()
        decision = confirm(instance, first, target)
        tool(instance, 'inbox', 'accept', first['id'], '--to', target, '--decision', decision)
        assert hashlib.sha256((instance / target).read_bytes()).hexdigest() == first['sha256']
        receipt = json.loads((instance / 'os/inbox/receipts' / (first['id'] + '.json')).read_text(encoding='utf-8'))
        assert receipt['action'] == 'accept' and receipt['target'] == target
        tool(instance, 'inbox', 'reject', second['id'], '主人选择不收（虚构）')
        assert next(row for row in metas(instance) if row['id'] == second['id'])['status'] == 'rejected'
        put(instance, '再次提交 已收.md', originals[first['original_name']])
        result = tool(instance, 'receive', 'collect')
        assert '之前已收' in result.stdout
        assert len(metas(instance)) == 3
        put(instance, '再次提交 不收.md', originals[second['original_name']])
        result = tool(instance, 'receive', 'collect')
        assert '之前已不收' in result.stdout
        assert any(row['sha256'] == second['sha256'] and row['status'] == 'pending' for row in metas(instance))
        # 入库后由主人改名、移走均属正常使用，不妨碍后续收件。
        (instance / target).rename(base / '主人移走.md')
        put(instance, '后续新件.md', '蓝牙耳机后续报告（虚构）。')
        tool(instance, 'receive', 'collect')
        assert any(row['original_name'] == '后续新件.md' for row in metas(instance))
        # 真实子进程管道不会变成终端；没有自动确认的测试捷径。
        result = tool(instance, 'receive', input='1\n\n\n', expected=1)
        assert '真实终端' in result.stdout
        tool(instance, 'health')
        tool(instance, 'sync_engines', 'check')
        run([sys.executable, '-B', instance / 'os/tests/selfcheck.py'], instance, '实例 selfcheck')
        if os.name == 'nt':
            # 将默认家目录限定在临时目录，绝不在运行者真实家目录安装。
            home = base / '批处理 家目录'; home.mkdir()
            env = dict(ENV, USERPROFILE=str(home), HOME=str(home))
            result = run(['cmd', '/d', '/s', '/c', f'call "{ROOT / "安装-Windows.bat"}"'], ROOT,
                         'cmd 安装 bat', input=answers + '\n', env=env)
            assert '装好了' in result.stdout
            batch_instance = home / 'my-trade-os'
            assert (batch_instance / 'os/answers.json').is_file()
            result = run(['cmd', '/d', '/s', '/c', f'call "{batch_instance / "收件.bat"}"'], batch_instance,
                         'cmd 收件 bat（管道须拒绝确认）', input='\n', expected=1, env=env)
            assert '真实终端' in result.stdout
        else:
            print('跳过 Windows cmd/bat 真机检查：当前系统不是 Windows。')
    print('跨平台冒烟通过；本地结果不替代 Windows 真机回执。')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
