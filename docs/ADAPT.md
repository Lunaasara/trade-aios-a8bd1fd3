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


## 我的系统配置与文字地图

`trade/我的系统配置.md` 是你的资料：阶段来自 `trade/流程卡.md` 的「成交阶段」；普通升级只补缺，不覆盖、不产生 `.new`；显式 `--reconfigure` 仅刷新与旧回答生成物逐字节相同的流程卡，手改流程卡保留并提示。配置永不覆盖。改流程后须核对映射。旧版已有 `.new` 保留给主人处理，不自动删除。

配置只有一个 JSON 数据块。空生效段表示「未配置」，不编造确认；存在任一生效条目后，五段必须完整。五段固定为「获客、询盘接待、转化、落地交付、复购与管理」，每段一条，`阶段` 是文字列表：所有成交阶段各出现一次。七个成交阶段可以分到五段，不要求把本人流程改成五个阶段。

每条生效项都要真实 `原话`、`来源`、带时区的 `确认时间`；停用项填实际存在的 `技能`，同义词填 `叫法` 与 `技能`。候选多两个字段 `类型`、`提出时间`，`确认时间` 为 null；点头后由 AI 在获授权的正本位置更新，propose 不会替你确认。云端点头只试用，本地正式收编仍须确认。配置、判断卡、口吻卡与地图不得放价格数字、银行或联系方式；只硬拦高置信敏感写法；单独的收款、价格、电话等词不拦，纯业务阶段名「报价」可保留，但带数字的报价即使没写币种也会被拦。

```bash
python3 os/bin/adapt_config.py check
python3 os/bin/adapt_config.py show
python3 os/bin/adapt_config.py propose --kind 停用技能 --skill ft-trade-show --quote "我暂时不参加展会" --source "你原话（虚构示范）"
python3 os/bin/adapt_config.py scan trade/我的系统配置.md
```

虚构示范（只说明写法，不能当本人确认）：蓝牙耳机商经营 TWS 真无线耳机、头戴式耳机；流程卡阶段为「找线索→接需求→核方案→执行→老客」。第一条映射可以写：

```json
{"阶段": ["找线索"], "五段": "获客", "原话": "我先找合适的买家", "来源": "你原话（虚构示范）", "确认时间": "2026-12-19T12:00:00+08:00"}
```

其余四段也必须由主人确认并覆盖真实阶段，示范不能直接填满。停用技能不删除文件，命中时先问「你没开这个，要开吗」；叫法只补近失召回，确认一次，不改变路由优先序或客户正文用词。

scan 接受文件或目录，只读，不移动文件；命中列位置和类别并退出 1，未命中退出 0。不读取的文件同样退出 1，不能把图片或压缩包当安全；须先遮挡、转文字或解包。DOCX/XLSX/PPTX 的 XML 文本用标准库读取，包含图片/嵌入对象即标未完整读取；PDF、图片需人工或已实测工具转文字。扫描不保证识别所有变体，仍须人工核对。收件命中副本隔离到 `trade/原始资料/_待确认隔离/`，保留原件，重新遮挡并通过扫描后才继续。

配置、卡片写入前与地图生成前共用扫描门，show 自带扫描。配置一变，知识库会标漂移：重新 build、export、重传并更新置顶指纹；配镜像的同步刷新。网页地图当前仅提供本地手工对照底板 `docs/系统架构-介绍版.html`，没有自动生成或注入命令；手工整理后，先扫描输入与输出再展示。体检增加「我的系统配置」，十一项按比例折算百分制；无文件或空模板只提示未配置，不扣失败。体检验证结构和路由约束文字已接线，不证明模型每次真实遵守停用规则。

候选确认：仅在主人明确确认指定条目后运行 `python3 os/bin/adapt_config.py confirm --index 1 --quote "主人本次确认原话" --time "带时区的确认时间"`。编号从 1 开始；完整校验通过才原子写入。首次五段可用 `--index 1 2 3 4 5` 一次确认五条候选；不完整时整批拒绝，原候选保留。确认后重导出并重传。

confirm 保留候选的业务「原话」与「来源」，把本次点头单独存入「确认原话」并更新确认时间；同一批次同键冲突整批拒绝且不改文件。

`--reconfigure` 若保留手改流程卡而新回答与卡片不一致，会在 `os/pending-merges.md` 登记「重配核对」，体检的「待合并更新」显示黄色；个人文件不生成 `.new`。经主人确认手工对齐后重跑升级刷新清单。
