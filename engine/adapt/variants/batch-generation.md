# 批量生成：五家实现变体
读者：AI。结果契约不变，能力须实测；自评不算验收。

| 引擎 | 原生做法 | 验收与缺席处理 |
|---|---|---|
| claude | 按 `.claude/skills` 锁口径与红线，派子代理并行生成有边界批次草稿，钩子检查逐封 L1/L2 人审标识与节流上限 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| codex | 按 `AGENTS.md` 在沙箱审批下用脚本批处理模板渲染与逐行校验，起独立子进程跑 `workbook_qa.py` 与 `pre_send_check.py` | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| gemini | 主力执行原生批量生成与多语种/多版本改写，按 `GEMINI.md` 统一事实口径与退订句，批量草稿标 `DRAFT_ONLY` 后交新会话抽检 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| muse | 按 Soul/动态指令经定时任务与连接器批量整理 SDR 审信队列草稿，严禁自动群发，产物写回一律投 outbox → 本地 import/accept | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| grok | 命令行按 `AGENTS.md` 批量整理调研摘要；App 工作流结合 X 检索批量生成社媒破冰与行业动态草稿，写回同 Muse（投 outbox → 本地 import/accept） | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |

定时均无能力：开工播报＋日历提醒，明确未自动触发。独立审查无合格审者：停在未经独立审查的草稿。上专家时选该引擎独立调用方式，不用角色扮演或自评代替；执行件记录委派单。
降级交付第一行复制 plan 的 first_line；完成后 verify，再 record 回执与返工数。L1/L2 不因变体改变。
