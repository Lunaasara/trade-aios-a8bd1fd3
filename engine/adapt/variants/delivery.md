# 交付前检查：五家实现变体
读者：AI。结果契约不变，能力须实测；自评不算验收。

| 引擎 | 原生做法 | 验收与缺席处理 |
|---|---|---|
| claude | 通过钩子与 `.claude/skills` 核对事实锁与过程透明卡，权限档拦越权外发，关键对外稿先派独立子代理预审 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| codex | 按 `AGENTS.md` 在沙箱审批下运行 `engine_gate.py` 与交付校验脚本，起独立子进程复核正文、来源引用与文件哈希 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| gemini | 按 `GEMINI.md` 对批量生成草稿逐份核验来源标注、待核项与透明卡，开新会话完成非作者复核 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| muse | 按 Soul/动态指令与硬核卡执行 `muse_gate.py start/check` 生成证据包，定时或连接器产出的草稿一律投 outbox → 本地 import/accept | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| grok | 命令行按 `AGENTS.md` 跑 `engine_gate.py --engine grok`；App 工作流输出带过程透明卡与 X 检索原帖链接的草稿，写回同 Muse（投 outbox → 本地 import/accept） | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |

定时均无能力：开工播报＋日历提醒，明确未自动触发。独立审查无合格审者：停在未经独立审查的草稿。上专家时选该引擎独立调用方式，不用角色扮演或自评代替；执行件记录委派单。
降级交付第一行复制 plan 的 first_line；完成后 verify，再 record 回执与返工数。L1/L2 不因变体改变。
