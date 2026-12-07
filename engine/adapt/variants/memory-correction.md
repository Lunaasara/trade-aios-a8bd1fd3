# 记忆写入与纠正：五家实现变体
读者：AI。结果契约不变，能力须实测；自评不算验收。

| 引擎 | 原生做法 | 验收与缺席处理 |
|---|---|---|
| claude | 按 `.claude/skills` 与钩子先修本轮再用 `correction.py add` 落纠正卡并回读（内置自动记忆仅作缓存），合成规则前可派子代理核冲突 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| codex | 按 `AGENTS.md` 在沙箱审批下运行 `correction.py add`/`kb_lookup.py`/`exam.py`，独立子进程核验新卡不放宽红线且可双路取回 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| gemini | 按 `GEMINI.md` 批量整理多张纠正卡的定期合成草案与错题对照表，在白名单内落候选卡，升格规则待主人确认 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| muse | 按 Soul/动态指令将纠正写成带 `owner_quote` 与 `scene` 的学习记录或规则建议，严禁直改本地正本，写回一律投 outbox → 本地 import/accept；再经定时检测 `DRIFT` 与 `muse_setup.py train` 重渲染回显闭环 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| grok | 命令行按 `AGENTS.md` 调 `correction.py`；App 工作流把纠正或 X 检索新知标 `source: grok` 形成学习记录/知识卡，写回同 Muse（投 outbox → 本地 import/accept），随 `engine_setup.py --engine grok` 训练重渲染闭环 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |

定时均无能力：开工播报＋日历提醒，明确未自动触发。独立审查无合格审者：停在未经独立审查的草稿。上专家时选该引擎独立调用方式，不用角色扮演或自评代替；执行件记录委派单。
降级交付第一行复制 plan 的 first_line；完成后 verify，再 record 回执与返工数。L1/L2 不因变体改变。
