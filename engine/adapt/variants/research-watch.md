# 外部检索与客户动态监控：五家实现变体
读者：AI。结果契约不变，能力须实测；自评不算验收。

| 引擎 | 原生做法 | 验收与缺席处理 |
|---|---|---|
| claude | 按 `.claude/skills` 核官网与公开原文，派独立子代理交叉验证主体锚与供应链信息，钩子核查日期与未核项 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| codex | 按 `AGENTS.md` 在沙箱审批下抓取并留存原文快照，跑 `watch.py plan/record` 落地信号，独立子进程复核链接与日期 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| gemini | 按 `GEMINI.md` 用原生搜索读原文并批量生成多客户/竞品动态对比表，区分已核原文与待核项 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| muse | 按 Soul/动态指令经每周定时与连接器巡检客户官网、新品与公开动态，仅产出待审信号草稿，写回一律投 outbox → 本地 import/accept | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| grok | 主力承担 X 与社媒实时检索（命令行按 `AGENTS.md`，App 走工作流/Routine），逐条核原帖链接与日期，写回同 Muse（投 outbox → 本地 import/accept） | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |

定时均无能力：开工播报＋日历提醒，明确未自动触发。独立审查无合格审者：停在未经独立审查的草稿。上专家时选该引擎独立调用方式，不用角色扮演或自评代替；执行件记录委派单。
降级交付第一行复制 plan 的 first_line；完成后 verify，再 record 回执与返工数。L1/L2 不因变体改变。
