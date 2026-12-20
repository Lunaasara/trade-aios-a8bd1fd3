#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。真实入口全新安装与 0.1 布局迁移；原始结果只输出，不留报告。"""
import os
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path
sys.dont_write_bytecode = True
import selftest as t
import v02_suite
ROOT = Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--baseline',help='离线 0.2.0-trade 发布模板目录');args=parser.parse_args()
    root=ROOT/'.tmp-test';root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root,prefix='upgrade-verify-') as tmp:
        work=Path(tmp); fresh=work/'fresh'
        cmd=[sys.executable,'-B',str(ROOT/'install/setup.py'),'--answers',str(ROOT/'examples/trade-answers.example.json'),'--target',str(fresh)]
        print('执行：'+' '.join(cmd),flush=True)
        r=subprocess.run(cmd,cwd=ROOT,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),capture_output=True,text=True)
        print(r.stdout,end='');print(r.stderr,end='');print('退出码：',r.returncode)
        t.expect('真实全新安装',r)
        t.verify('新实例不生成旧部门和根业务目录',all(not (fresh/p).exists() for p in ['departments','company-profile','outputs','os/clients','os/knowledge']))
        t.expect('新安装共享前门与技能一致',t.run(fresh,'sync_engines','check'))
        t.verify('新装 CRM 登记台监控架构全部到位',all((fresh/p).exists() for p in ('trade/clients/客户总表.csv','trade/clients/客户登记台.csv','trade/clients/监控清单.csv','docs/ARCHITECTURE.html')))
        for query in ('压价', '信用证', '样品'):
            result = t.run(fresh, 'kb_lookup', query, '--layer', 'all', '-n', '5')
            print('全新安装知识检索：' + query)
            print(result.stdout, end='')
            t.expect('真实知识命中 ' + query, result, includes=('路径：trade/knowledge/',))
        import adapt_config_suite
        personal=work/'personal';personal.mkdir()
        adapt_config_suite.upgrade_suite(t,personal)
        v02_suite.migration_suite(t,work)
        import v03_suite
        v3work=work/"v03";v3work.mkdir()
        v03_suite.suite(t,v3work)
        if args.baseline: v03_suite.upgrade_suite(t,work,Path(args.baseline).resolve())
        else: print('0.2→0.3 真实升级需 --baseline 指向离线 0.2 发布包；本轮未提供。')
    print('通过 {} / 失败 {}'.format(t.PASSED,t.FAILED))
    print('演练临时目录已删除；未生成报告文件。')
    return bool(t.FAILED)

if __name__=='__main__':raise SystemExit(main())
