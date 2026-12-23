#!/usr/bin/env python3
"""系统健康自检（读者：主人或 AI）。

升级之后、或者改完规矩之后，跑一次：
  python3 os/tests/selfcheck.py
它只读不改，查完用人话报一遍：哪几样正常、哪几样要处理。
有问题时，把整段输出发给邀请你装系统的人看就行。
"""
from __future__ import annotations

import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "bin"))
import platform_compat
platform_compat.configure_output()

import datetime as _dt
import json
from pathlib import Path

OS = Path(__file__).resolve().parents[1]  # os/
TARGET = OS.parent
problems = []
notes = []


def age_days(p: Path) -> int:
    return int((_dt.datetime.now().timestamp() - p.stat().st_mtime) // 86400)


# 1. 前门在不在
if (TARGET / "AGENTS.md").exists():
    notes.append("前门 AGENTS.md 在。")
else:
    problems.append("前门 AGENTS.md 不见了——系统等于没装好，先别用，找邀请你的人。")

# 2. 待合并更新积压
pm = OS / "pending-merges.json"
if pm.exists():
    try:
        entries = json.loads(pm.read_text(encoding="utf-8"))
        if not isinstance(entries, list):
            problems.append("待合并清单 pending-merges.json 的结构不对（不是一份清单），找邀请你的人看，别自己动它。")
        elif entries:
            problems.append(f"你有 {len(entries)} 份未合并的更新（os/pending-merges.md 里有清单）：跟 AI 说一句「合并更新」逐份处理，安全类不合并不生效。")
        else:
            notes.append("没有积压的待合并更新。")
    except Exception:
        problems.append("待合并清单 pending-merges.json 读不出来，可能损坏了，找邀请你的人看。")

# 3. 学习状态：纠正卡数量与画像新鲜度
fb = OS / "memory" / "feedback"
cards = len(list(fb.glob("*.md"))) if fb.exists() else 0
prof = OS / "memory" / "profile.md"
if cards == 0:
    problems.append("纠正卡还是 0 张：AI 还没开始学你的习惯。下次它做得不对，直接说一句，它会记下来。")
else:
    notes.append(f"纠正卡共 {cards} 张，AI 在学你的习惯。")
if prof.exists():
    d = age_days(prof)
    if d > 30:
        problems.append(f"画像已经 {d} 天没更新了：跟 AI 说一句「上手复盘」或补答一题问诊，让它把新情况记上。")
    else:
        notes.append(f"画像 {d} 天内更新过。")
else:
    problems.append("画像 profile.md 不见了，找邀请你的人看。")

# 4. 覆盖层与档案层在不在
if (OS / "local" / "overrides").exists():
    notes.append("覆盖层在（你的长期改法不会被升级冲掉）。")
else:
    problems.append("覆盖层目录不见了（os/local/overrides/），你写过的长期改法可能受影响，找邀请你的人看。")

# 5. 回存守卫与母版登记表（报价/文档回存 Drive 前的保护件）
import subprocess
import sys

_guard = OS / "bin" / "drive_guard.py"
_reg_candidates = [OS / "config" / "drive-master-registry.json",
                   TARGET / "trade" / "company-profile" / "drive-master-registry.json"]
_reg = next((p for p in _reg_candidates if p.exists()), None)
if not _guard.exists():
    problems.append("回存守卫 drive_guard.py 不在（os/bin/）：回存 Drive 的保护件没装上，找邀请你的人看。")
else:
    try:
        _r = subprocess.run([sys.executable, str(_guard)],
                            capture_output=True, text=True, encoding="utf-8", timeout=30)
        if _r.returncode == 6 and "回存守卫" in (_r.stdout or ""):
            notes.append("回存守卫在、能响应。")
        else:
            problems.append("回存守卫在，但跑起来不对劲（没有给出应有的说明）：找邀请你的人看。")
    except Exception:
        problems.append("回存守卫跑不起来：找邀请你的人看。")
if _reg is None:
    problems.append("母版登记表还没到位（os/config/drive-master-registry.json）：回存守卫会拒绝回存——找负责人按登记口径把登记表放好后，报价/文档回存才能用。")
else:
    try:
        _reg_data = json.loads(_reg.read_text(encoding="utf-8"))
        if isinstance(_reg_data, dict) and "masters" in _reg_data:
            notes.append("母版登记表在、结构对。")
        else:
            problems.append("母版登记表在，但结构不对（缺 masters 清单）：找邀请你的人看，别自己改。")
    except Exception:
        problems.append("母版登记表读不出来，可能损坏了，找邀请你的人看。")

_sync = subprocess.run([sys.executable, "-B", str(OS / "bin/sync_engines.py"), "check"], capture_output=True, text=True, encoding="utf-8")
if _sync.returncode:
    problems.append("前门或技能指纹校验失败：" + _sync.stdout.strip())
else:
    if "黄色告警" in _sync.stdout:
        problems.append("入口规则待核对或采纳：" + _sync.stdout.strip())
    else:
        notes.append("三引擎共享前门与技能指纹一致。")
for rel in ("trade/流程卡.md", "os/state/主表.md"):
    if not (TARGET / rel).is_file(): problems.append("缺少 " + rel)

print("== 系统健康自检 ==")
for s in notes:
    print("  正常：" + s)
for s in problems:
    print("  要处理：" + s)
print("自检结论：" + ("有上面几件要处理，处理完再跑一次。" if problems else "都正常，放心用。"))

raise SystemExit(1 if problems else 0)
