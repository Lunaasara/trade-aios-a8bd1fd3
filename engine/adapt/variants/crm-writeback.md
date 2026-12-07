# CRM 写回：五家实现变体
读者：AI。结果契约不变，能力须实测；自评不算验收。

| 引擎 | 原生做法 | 验收与缺席处理 |
|---|---|---|
| claude | 按 `.claude/skills` 客户反射与钩子提示调用 `customer.py`/`registry.py` 单一写入口，复杂阶段变更前派子代理核验往来证据 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| codex | 按 `AGENTS.md` 在沙箱审批下运行 `customer.py`/`registry.py`/`crm_adapter.py`，独立子进程复核共同基线与冲突表，禁止手改 CSV/XLSX | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| gemini | 按 `GEMINI.md` 批量整理客户字段与映射行，在权限白名单内调 `customer.py`/`registry.py` 写回，草稿只记 `note` 不改真实触点 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| muse | 按 Soul/动态指令经定时与连接器收集进展或 SDR 登记行，严禁直改本地表，写回一律投 outbox → 本地 import/accept（本地 pull 后用 `registry.py import` 或 `customer.py` 入库） | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| grok | 命令行按 `AGENTS.md` 调本地 `customer.py`/`registry.py`；App 工作流基于 X 检索整理客户动态更新行，写回同 Muse（投 outbox → 本地 import/accept） | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |

定时均无能力：开工播报＋日历提醒，明确未自动触发。独立审查无合格审者：停在未经独立审查的草稿。上专家时选该引擎独立调用方式，不用角色扮演或自评代替；执行件记录委派单。
降级交付第一行复制 plan 的 first_line；完成后 verify，再 record 回执与返工数。L1/L2 不因变体改变。
