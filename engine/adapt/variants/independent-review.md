# 独立审查：五家实现变体
读者：AI。结果契约不变，能力须实测；自评不算验收。

| 引擎 | 原生做法 | 验收与缺席处理 |
|---|---|---|
| claude | 派 fresh-context 独立子代理按 `.claude/skills` 的 `red-team` 与钩子规范挑错（不继承起草上下文），逐条输出裁定 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| codex | 按 `AGENTS.md` 启动只读沙箱独立子进程审查冻结成品，核对 `artifact_sha256`、`plan_run_id` 与验收断言并签发回执 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| gemini | 按 `GEMINI.md` 开全新无历史会话做非作者补充或异构审查，批量核查格式、来源出处与占位符 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| muse | 按 Soul/动态指令开全新子任务作同构档 1 审查，重大件经连接器转本地另一家做档 2 异构审，审查结论写回一律投 outbox → 本地 import/accept | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| grok | 命令行按 `AGENTS.md` 开独立会话审；App 工作流用 X 检索复核社媒事实，重大交付委派本地 Claude/Codex 异构审，结论写回同 Muse（投 outbox → 本地 import/accept） | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |

定时均无能力：开工播报＋日历提醒，明确未自动触发。独立审查无合格审者：停在未经独立审查的草稿。上专家时选该引擎独立调用方式，不用角色扮演或自评代替；执行件记录委派单。
降级交付第一行复制 plan 的 first_line；完成后 verify，再 record 回执与返工数。L1/L2 不因变体改变。
