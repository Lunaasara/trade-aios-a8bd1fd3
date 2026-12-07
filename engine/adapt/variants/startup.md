# 开工注入：五家实现变体
读者：AI。结果契约不变，能力须实测；自评不算验收。

| 引擎 | 原生做法 | 验收与缺席处理 |
|---|---|---|
| claude | 通过 `CLAUDE.md` 导入 `AGENTS.md`，用原生钩子注入开工帧、按 `.claude/skills` 加载岗位技能并由权限档约束边界，复杂前置核查派子代理 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| codex | 直接按 `AGENTS.md` 开工读序加载控制塔与 `.agents/skills`，沙箱与审批门约束文件与命令范围，需隔离核查时起独立子进程 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| gemini | 读 `GEMINI.md`（及 `.gemini/settings.json` 指向）与 `.gemini/skills`，在权限白名单内加载上下文与批量生成模板 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| muse | 读 `MUSE.md` 与 `SYNC-STATUS.json`，通过 Soul/Memory/动态指令完成开工注入并核对定时与连接器状态；云端状态写回一律投 outbox → 本地 import/accept | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| grok | 命令行读 `AGENTS.md` 与 `.claude/skills`；App/bot 读 `GROKBOT.md` 及渲染后的人物设定/共享记忆/工作流，按需用 X 检索核外部动态；云端写回同 Muse（投 outbox → 本地 import/accept） | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |

定时均无能力：开工播报＋日历提醒，明确未自动触发。独立审查无合格审者：停在未经独立审查的草稿。上专家时选该引擎独立调用方式，不用角色扮演或自评代替；执行件记录委派单。
降级交付第一行复制 plan 的 first_line；完成后 verify，再 record 回执与返工数。L1/L2 不因变体改变。
