# 报价 PI：五家实现变体
读者：AI。结果契约不变，能力须实测；自评不算验收。

| 引擎 | 原生做法 | 验收与缺席处理 |
|---|---|---|
| claude | 在独立报价会话按 `.claude/skills` 的 `ft-quotation-pi` 读 `price_file`，钩子与权限档隔离询盘上下文，派本引擎独立子代理审报价/PI 并跑 `pre_send_check.py --mode quote` | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| codex | 按 `AGENTS.md` 在沙箱审批下运行 `pi_make.py` 与 `quote_calc.py` 独立复算总额/定金/尾款，起独立子进程过 `pre_send_check.py --mode quote` 与 `workbook_qa.py` | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| gemini | 仅在独立报价会话按 `GEMINI.md` 批量整理多型号规格表与报价附信草稿，不编造未批价，最终金额交本地脚本复算与人审 | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| muse | 默认不读价目（`muse_can_read_prices` 默认否），按 Soul/动态指令经连接器仅整理询价需求与缺项清单，不在云端直发报价；产出草稿或需求包写回一律投 outbox → 本地 import/accept | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |
| grok | 命令行按 `AGENTS.md` 仅在独立报价会话调本地计算脚本；App 工作流不存底价表，仅用 X 检索补充买家背景，建议与草稿写回同 Muse（投 outbox → 本地 import/accept） | 同一 engine_gate + adapt verify；缺能力委派已实测下一家，仍无则待核不放行 |

定时均无能力：开工播报＋日历提醒，明确未自动触发。独立审查无合格审者：停在未经独立审查的草稿。上专家时选该引擎独立调用方式，不用角色扮演或自评代替；执行件记录委派单。
降级交付第一行复制 plan 的 first_line；完成后 verify，再 record 回执与返工数。L1/L2 不因变体改变。
