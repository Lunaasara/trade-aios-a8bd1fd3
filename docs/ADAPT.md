# 跨引擎结果契约（读者：两者）

契约定目标与验收，变体定做法。默认五家只代表安装了入口，未实测能力按没有处理。契约与画像为 JSON 语法的 YAML，无需额外解析库；主人可读、可改，变更后原回执失效。

1. 首次按 `os/kernel/engine-probes.md` 实测八项，原始输出保存为实例内证据文件；能力表单元格写 `通过 YYYY-MM-DD 证据:相对路径`。没有成功回读就写未实测或失败，不能从功能介绍猜可用。
2. `python3 os/bin/adapt.py plan --contract delivery --engine codex`，上专家加 `--expert`。选择同能力中历史质量更好的变体；缺席顶替写进收件门的委派单，只算请求，不算对方已接手。
3. 按计划执行，缺能力的交付第一行必须逐字说明 plan 的 first_line。脚本复验与非作者审查分开，不把自评包装成他评。
4. `python3 os/bin/adapt.py verify --contract delivery --evidence evidence.json`；然后 `python3 os/bin/adapt.py record --receipt os/state/adapt-receipts/<回执>.json --reworks 0`。同回执只计分一次，证据变了必须重验。

证据 JSON 公共字段：run_id、engine（发起引擎）、artifact（实例相对路径）。delivery 另需 gate_receipt、level（L2）、human_review（pending/reviewed）、delivery_state（DRAFT_ONLY）、kb（path/line/quote 数组）。先 `engine_gate.py start --type customer --engine codex`，再 check 取得 gate_receipt，检查和验收时产物不可变。

其他契约按 plan 列的断言加字段：pre_send 要 client/to/mode；crm 要 account_name/next_action/due_date 与期待写回字段；sources 要 snapshot/url/date；独立审查要 review 包装 JSON（reviewer/verdict/artifact_sha256/gate_receipt/review_draft）。被 gate 绑定的 review_draft 头部必须逐行含 artifact_sha256、plan_run_id、executor、verdict、reviewer；审查类型为 review，审者必须不同于发起人与执行者，不能拿无关旧回执套新稿。专家留痕三行「匹配了谁：」「用了哪条判据：」「改了哪一处：」必须在正文，且另有独立审查。

定时验收必须有已登记 task_id、启用状态、合法 triggered_at、实际回读文件与独立复核；仅创建建议任务不通过。记忆写入依赖已登记的本地验收回执；投递不算收编。所有回执为本地机器复验，不认证云端账号身份，也不授权外发。

本地定时机检复查 macOS 调度器：登记值须为「已加载」，只读查询也须通过。云端回执另写 provider（muse/grok）和 inbox_meta；收件门须已 accepted，来源须匹配，回读 JSON 须含同一 provider、enabled=true、snapshot 路径，快照摘要须匹配收件元数据。独立审查正文另须包含 schedule_receipt_sha256 与 schedule_readback_sha256 两行，绑定定时回执和回读文件。先实际触发、读取平台结果、经本地收件门收编并由另一引擎复查，再验收；只有云端自述或离线假实现不能证明真实平台已运行。

`score` 按契约/变体算通过率与每次平均返工次数，plan 降权低分变体，grow weekly 提建议，不自动改规则。health 抽查降级日志与第一行披露。没有真实平台能力或商业结果，始终保留未验证状态。
