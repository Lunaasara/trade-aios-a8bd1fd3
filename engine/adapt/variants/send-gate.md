# 发送闸：五家实现变体
读者：AI。结果契约不变，能力须实测；自评不算验收。

| 引擎 | 原生做法 | 验收与缺席处理 |
|---|---|---|
| claude | 用钩子与权限档拦截越权发送，按 `.claude/skills` 守住询盘不读价目隔离，L2 报价/首封派独立子代理过 `red-team` 并跑 `pre_send_check.py` | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| codex | 按 `AGENTS.md` 在沙箱审批下运行 `pre_send_check.py`（询盘 `--mode inquiry`、报价 `--mode quote`），独立子进程复验草稿与收件人域名，只出草稿 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| gemini | 按 `GEMINI.md` 对批量生成的跟进与开发信草稿逐封标 L1/L2 人审状态并跑 `pre_send_check.py`，严禁越过节流或自动发信 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| muse | 由 Soul/动态指令硬锁永不外发，定时与连接器仅只读或存待审草稿，草稿与检查回执写回一律投 outbox → 本地 import/accept | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| grok | 命令行按 `AGENTS.md` 执行 `pre_send_check.py`；App 工作流结合 X 检索起草的外联/社媒文案仅标待人审，写回同 Muse（投 outbox → 本地 import/accept） | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |

定时均无能力：开工播报＋日历提醒，明确未自动触发。独立审查无合格审者：停在未经独立审查的草稿。上专家时选该引擎独立调用方式，不用角色扮演或自评代替；执行件记录委派单。
降级交付第一行复制 plan 的 first_line；完成后 verify，再 record 回执与返工数。L1/L2 不因变体改变。
