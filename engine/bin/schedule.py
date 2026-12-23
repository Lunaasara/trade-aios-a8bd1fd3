#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。macOS 可选 launchd 任务；默认不启用，提醒不是备份。"""
import sys
sys.dont_write_bytecode = True
import hashlib
import os
import plistlib
import subprocess
from pathlib import Path
from customer import ChineseParser
from trade_common import ROOT, stamp, save_json, main_guard

PREFIX = 'local.tradeos.' + hashlib.sha256(str(ROOT).encode()).hexdigest()[:12]
SPECS = {'reconcile': {'Hour':7,'Minute':45}, 'morning': {'Hour':8,'Minute':30}, 'backup': {'Hour':23,'Minute':30},
         'review': {'Weekday':1,'Hour':9,'Minute':0},
         'growth': {'Weekday':1,'Hour':9,'Minute':15}, 'prune': {'Day':1,'Hour':9,'Minute':30}, 'collect': {'Minute': 0}}


def command(*args):
    return subprocess.run(['launchctl', *args], capture_output=True, text=True, encoding="utf-8")

def active(job):
    """验收时只读复查实际调度器；登记文件不等于任务已加载。"""
    return sys.platform=='darwin' and job in SPECS and command('print','gui/'+str(os.getuid())+'/'+PREFIX+'.'+job).returncode==0


def main():
    p=ChineseParser(description=__doc__); p.add_argument('action',choices=['enable','disable','status','_run']); p.add_argument('job',nargs='?',choices=list(SPECS)); a=p.parse_args()
    if sys.platform != 'darwin': print('不支持：定时任务仅支持 macOS；当前系统不启用 launchd。'); return 0 if a.action=='status' else 1
    state=ROOT/'os/state'; state.mkdir(parents=True,exist_ok=True)
    if a.action == '_run':
        if not a.job: raise ValueError('缺少 job')
        if a.job == 'collect':
            return subprocess.run([sys.executable, '-B', str(ROOT/'os/bin/receive.py'), 'collect', '--background']).returncode
        print(stamp(), flush=True)
        if a.job == 'morning':
            for tool in ['morning_brief.py','dashboard.py']:
                subprocess.run([sys.executable,'-B',str(ROOT/'os/bin'/tool)],check=True)
        elif a.job == 'reconcile':
            return subprocess.run([sys.executable,'-B',str(ROOT/'os/bin/health.py'),'reconcile']).returncode
        elif a.job == 'growth':
            subprocess.run([sys.executable,'-B',str(ROOT/'os/bin/health.py')],check=False)
            subprocess.run([sys.executable,'-B',str(ROOT/'os/bin/grow.py'),'weekly'],check=True)
        elif a.job == 'prune':
            subprocess.run([sys.executable,'-B',str(ROOT/'os/bin/grow.py'),'monthly'],check=True)
        elif a.job == 'backup': print('备份提醒：请备份完整实例与外部价目；此任务不执行备份。')
        else: print('每周纠正复盘提醒：运行 exam.py list，选纠正卡回放并登记结果。')
        return
    domain='gui/'+str(os.getuid()); agents=Path.home()/'Library/LaunchAgents'
    if a.action == 'enable' and a.job in (None, 'collect'):
        protected = [Path.home() / name for name in ('Desktop', 'Documents', 'Downloads', 'Library/Mobile Documents')]
        if any(ROOT == p or p in ROOT.parents for p in protected):
            print('提醒：此实例在桌面、文稿、下载或 iCloud 中，系统可能拦截后台读取。建议先放到家目录下的新文件夹；出现权限错误时请双击收件处理。')
    results={}
    for job,calendar in SPECS.items():
        if a.action == 'enable' and not a.job and job in ('growth','prune','reconcile'): continue
        if a.job and a.job != job: continue
        label=PREFIX+'.'+job; path=agents/(label+'.plist'); target=domain+'/'+label
        if a.action=='status':
            r=command('print',target); results[job]='已加载' if r.returncode==0 else ('有文件但未加载' if path.exists() else '未启用')
        elif a.action=='enable':
            agents.mkdir(parents=True,exist_ok=True)
            payload={'Label':label,'ProgramArguments':[sys.executable,'-B',str(Path(__file__).resolve()),'_run',job],
                     'WorkingDirectory':str(ROOT),'StartCalendarInterval':calendar,
                     'EnvironmentVariables': {'PATH': '/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin'},
                     'StandardOutPath':str(state/(job+'.log')),'StandardErrorPath':str(state/(job+'.error.log'))}
            if path.exists() and plistlib.loads(path.read_bytes()).get('ProgramArguments') != payload['ProgramArguments']:
                raise ValueError('已有不同任务，拒绝覆盖：'+str(path))
            path.write_bytes(plistlib.dumps(payload))
            if command('print',target).returncode != 0:
                r=command('bootstrap',domain,str(path))
                if r.returncode: raise ValueError('launchd 加载失败：'+r.stderr.strip())
            if command('print',target).returncode: raise ValueError('加载后复查失败：'+job)
            results[job]='已加载'
        else:
            if command('print',target).returncode==0:
                r=command('bootout',target)
                if r.returncode: raise ValueError('停用失败：'+r.stderr.strip())
            if path.exists():
                dest=state/(label+'.disabled-'+stamp()+'.plist'); path.rename(dest)
            results[job]='未启用'
    if a.action!='status':
        from muse_common import read_json
        previous=read_json(state/'schedules.json').get('jobs',{}); previous.update(results)
        save_json(state/'schedules.json',{'updated':stamp(),'jobs':previous})
    for job,status in results.items(): print(job+'：'+status)

if __name__ == '__main__': sys.exit(main_guard(main))
