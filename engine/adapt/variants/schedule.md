# 定时任务：五家实现变体
读者：AI。结果契约不变，能力须实测；自评不算验收。

| 引擎 | 原生做法 | 验收与缺席处理 |
|---|---|---|
| claude | 按 `.claude/skills` 与钩子在 macOS 本机调用 `schedule.py enable/status` 管理 launchd 定时，并用子代理复核触发回执与日志 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| codex | 按 `AGENTS.md` 在沙箱审批下运行 `schedule.py enable/disable/status`，独立子进程核验 `os/state/schedules.json` 与实际加载状态 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| gemini | 按 `GEMINI.md` 核对本机 `schedule.py` 状态或批量生成早报/周报草稿；无原生定时能力时降级为开工播报＋日历提醒 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| muse | 用平台定时任务按 `os/muse/cron.md` 建只读/起草定时（早报、每日 DRIFT 同步、每周训练、每日 SDR），配合 Soul/动态指令与连接器回读任务 ID，回执投 outbox → 本地 import/accept | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| grok | 命令行按 `AGENTS.md` 走本机 `schedule.py`；App 形态用平台 Routine/工作流跑 X 舆情与客户巡检（无原生定时标未启用），回执写回同 Muse（投 outbox → 本地 import/accept） | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |

定时均无能力：开工播报＋日历提醒，明确未自动触发。独立审查无合格审者：停在未经独立审查的草稿。上专家时选该引擎独立调用方式，不用角色扮演或自评代替；执行件记录委派单。
降级交付第一行复制 plan 的 first_line；完成后 verify，再 record 回执与返工数。L1/L2 不因变体改变。
