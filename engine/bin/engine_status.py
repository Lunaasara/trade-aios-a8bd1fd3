#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。五家入口、技能、设置回显与云端心跳分项状态。"""
import json
import re
from muse_common import ROOT, STATE, read_json, age, answers, export_state

def statuses(unit='trade'):
    state_dir=export_state(unit)
    from sync_engines import rendered,fingerprint
    import engine_setup
    expected=rendered();selected=re.split(r'[,，\s]+',answers().get('engines',''))
    skills=fingerprint(ROOT/'os/skills');result=[]
    for engine,entry,skilldir in [('claude','CLAUDE.md','.claude/skills'),('codex','AGENTS.md','.agents/skills'),('gemini','GEMINI.md','.gemini/skills'),('muse','MUSE.md',None),('grok','GROKBOT.md','.claude/skills')]:
        active=engine in selected
        p=ROOT/entry;entry_ok=p.exists() and p.read_text(encoding="utf-8")==expected[entry]
        skill_ok=(not skilldir or fingerprint(ROOT/skilldir)==skills)
        setup='LOCAL';heartbeat='不适用'
        if engine in ('muse','grok'):
            engine_setup.configure(engine);setup=engine_setup.status(unit=unit)['status'] if active else 'DISABLED'
            hb=read_json(state_dir/(engine+'-heartbeat-received.json')) or read_json(state_dir/(engine+'-heartbeat.json'))
            heartbeat='新鲜（自报待核）' if age(hb.get('received_at',hb.get('time')))<=26 else '过期或未收到'
        color='grey' if not active else 'red' if not entry_ok or not skill_ok or setup=='DRIFT' else 'yellow' if setup=='AWAITING_SETTINGS_ECHO' or heartbeat=='过期或未收到' else 'green'
        from adapt import capabilities
        measured=capabilities(engine)
        if active and color=='green' and not measured:color='yellow'
        result.append({'engine':engine,'active':active,'entry':entry_ok,'skills':skill_ok,'setup':setup,'heartbeat':heartbeat,'color':color,'capabilities':sorted(measured),'capability_status':'已登记实测 '+str(len(measured))+'/8' if measured else '能力未实测'})
    engine_setup.configure('muse')
    return result
