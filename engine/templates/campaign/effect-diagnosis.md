---
doc_id: client-tpl-effect-diagnosis
title: 客户效果诊断模板
description: 按客户、产品、campaign 倒查询盘慢、回复低、客群不准、模板弱或账号问题的根因
layer: client
page_type: log
status: stub
created: 2026-06-28
updated: 2026-07-02
sources: [raw/user_inputs/2026-07-01-diagnosis-routing-structured-requirement.md, raw/research/2026-07-01-laifaxin-marketing-tasks-tracks-current-iab-diagnosis.md, raw/research/2026-07-02-laifaxin-mass-send-sequence-preflight-current-chrome-iab.md, raw/research/2026-07-02-laifaxin-mails-list-classification-folder-fresh-tab-iab-1624.md, raw/research/2026-07-02-laifaxin-marketing-tracks-refresh-read-pairing-iab-1754.md]
owner: 原维护者
---

# 效果诊断

本文件回答“为什么效果不好”。不要只写“没询盘”；要拆成产品、客群、关键词、筛选、模板、发送、账号、市场周期和样本量。

智能跟进计划每轮继续前都可以产生诊断。诊断不是等整个 8-12 轮结束后才写；只要出现阅读异常、回复低、退信高、客群不准、询盘慢或样本量不足，就先记录假设，下一轮用模板角度、客群或搜索方式验证。

## 诊断总览

| 日期 | 提出人 | 复核人 | 客户 slug | 产品 ID | 全局产品键 | 产品/产品线 | 产品索引 | campaign | 观察窗口 | 样本量 | 当前结论 | 置信度 | 状态 | 下一步 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

状态可用：`missing_task_pointer` / `hypothesis` / `triaged` / `accepted` / `rejected` / `implemented` / `verified` / `archived`。

真实诊断行必须填写 campaign、观察窗口、样本量、当前结论、置信度、状态和下一步；样本量必须是正整数，且不能大于同一全局产品键、同一 campaign 的漏斗指标发送数合计。`low` 置信度只能停留在 `missing_task_pointer` / `hypothesis` / `triaged` / `rejected` / `archived`，不能直接进入 accepted / implemented / verified。诊断进入 `accepted` / `implemented` / `verified` 时，复核人不能等于提出人，避免员工自证根因后污染产品索引或全局知识库。

若当前客户日志缺少 `mass_task:<id>` 或 `sequence:<id>`，先登记 `状态=missing_task_pointer`，不要判断阅读率、CTA、客群或时间根因。当前平台空态只能说明“当前筛选/当前账号没有可读任务行”，不能证明某个 campaign 没有发送、阅读、点击或回复。

## 用户问题复盘入口

| 日期时间 | 问题类型 | 用户问题 | run id / campaign | 任务/计划指针 | 必读证据 | 当前状态 | 输出位置 |
|---|---|---|---|---|---|---|---|

问题类型只用 `open_rate_low` / `cta_low` / `audience_wrong` / `timing_wrong` / `reply_low` / `bounce_high` / `inquiry_slow` / `sample_too_small` / `other`。后续 skill 收到“阅读率低了？”“CTA 少了？”“客群不对？”“时间不对？”这类问题时，先在这里登记，再按证据顺序读取 `run-state.md`、`brief.md`、`products.md`、`daily-log.md`、`work-log.md`、当前 campaign 的 `plan.md` / `segments.md` / `copy.md` / `send-log.md` / `review.md`，必要时打开来发信任务页读取最新聚合。

`任务/计划指针` 必填 `mass_task:<id>`、`sequence:<id>`、`report:<id>` 或 `missing_task_pointer`。只有 `missing_task_pointer` 时，当前状态只能写 `missing_task_pointer` / `triaged`，输出位置写“待补任务/计划指针”，不能进入根因矩阵。

## 诊断路由

| 问题类型 | 先看什么 | 平台补证入口 | 必填指标 | 能否下结论 |
|---|---|---|---|---|
| `open_rate_low` | `send-log.md`、`copy.md`、`segments.md`、`work-log.md` | `/marketing/tracks`、任务/序列报告 | sent、delivered、opened、主题/模板指针、客群准确度 | 发送量和观察窗口足够才可下中高置信结论 |
| `cta_low` | `send-log.md`、`copy.md`、`review.md` | `/marketing/tracks filter.act=click/download`、`/mails/list` | opened、clicked/downloaded、reply_count、cta_type | opened 为 0 时先归因到阅读问题 |
| `audience_wrong` | `work-log.md`、`segments.md`、`brief.md`、`icp/icp.md` | `company-list`、CRM 联系人/公司聚合 | page_accuracy、boundary、saved count、tag/view pointer | 无产品上下文或无 JSON 判页时不能下结论 |
| `timing_wrong` | `send-log.md`、`plan.md`、`daily-log.md` | 序列 `schedule-list/report-data`、任务报告 | send_time、timezone、work_window、country、opened_by_day | 缺时区/发送窗口时只写待补 |
| `reply_low` | `send-log.md`、`copy.md`、`segments.md` | `/mails/list`、`/marketing/tracks`、sequence `report-data` | opened、replied、positive_reply、cta_type、buyer_role | opened > 0 才单独判断回复问题 |
| `bounce_high` | `send-log.md`、`work-log.md`、`account-analysis.md` | `/mails/list` 系统/退订/风险、CRM 验证状态 | sent、bounced、verify_status_counts、channel | 必须有退信数和发送数 |
| `inquiry_slow` | `brief.md`、`products.md`、`send-log.md`、`review.md` | `/mails/list inquiry`、追踪/序列报告 | observation_days、positive_reply、inquiry_count、product_cycle | 观察窗口不足时不能定责 |
| `sample_too_small` | `send-log.md`、`daily-log.md`、`run-state.md` | 任务/序列聚合 | sent、delivered、opened、observation_days、target_test_size | 低于测试量只给方向，不下强结论 |

测试复盘一般至少需要 `sent >= 4000` 才能给中高置信结论；低于该量级时可以记录假设和下一步，但不要把根因写死。若客户 `run-state.md` 写了不同授权或测试量，以客户项目为准，并在结论里写清样本限制。

## 指标公式

| 指标 | 公式 | 备注 |
|---|---|---|
| 送达率 | `delivered / sent` | send-log 没有 delivered 时写 `unknown` |
| 阅读率 | `opened / delivered` | 若平台只有 sent/opened，则写 `opened / sent` 并标记平台口径限制 |
| 点击/下载率 | `clicked_or_downloaded / opened` | opened 为 0 时不计算 |
| 回复率 | `replied / delivered` | 若缺 delivered，标记口径限制 |
| 正向回复/询盘率 | `positive_reply_or_inquiry / delivered` | 正向分类必须有 thread/inbox/聚合指针 |
| 退信率 | `bounced / sent` | 退信数不得超过发送数 |
| 客群准确度 | `on_target / sampled_rows` | 必须来自 work-log/segments 的 JSON 判页或抽样证据 |

## 诊断读取状态

| 日期时间 | 问题类型 | client/product/campaign/run | 任务/计划指针 | browser_surface | 必读文件完成 | 平台刷新 | 样本足够 | 窗口足够 | 可下结论 | 缺口 |
|---|---|---|---|---|---|---|---|---|---|---|

`任务/计划指针` 写 `mass_task:<id>`、`sequence:<id>`、`report:<id>` 或 `missing_task_pointer`。`必读文件完成` 写 `run-state,brief,products,work-log,segments,copy,send-log,review,effect-diagnosis` 的完成情况；`平台刷新` 写 route/API 和聚合，不写行值；`可下结论=否` 时，诊断总览只能写 `missing_task_pointer`、`hypothesis` 或 `triaged`。

平台刷新字段示例：`/marketing/tasks tasks_show_total=0/current_empty_sample=true; /marketing/tracks act=read total=0/request_response_pairing=requestId+request_body; /mails/list tagsId=inquiry total=0/unseen=0/list_length=0/classification_mapping_verified=true/folder_area_state=collapsed_after_classification; creditCount=present-redacted`。这类空态只用于证明“当前没有可读任务/追踪/收件箱行”，不能替代任务指针或发送聚合。若本轮只看到空 UI 且没有捕获业务 API，平台刷新必须写 `current_empty_ui_sample/no_business_api_events_captured`；若追踪页响应体无法和当前 `tracks/show` 请求体配对，平台刷新必须写 `response_body_unpaired`；若从 IAB 切 Chrome，`browser_surface` 写 `chrome_fallback` 并在缺口中写 fallback 原因。

## 自动诊断决策闸门

| 日期时间 | 问题类型 | run id | run_id 连贯 | 任务/计划指针 | 样本 gate | 窗口 gate | 客群 gate | 文案 gate | 平台刷新 gate | 允许结论级别 | stop_reason | 下一步 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

本表是回答用户效果问题前的强制闸门。`允许结论级别` 只用 `none` / `hypothesis` / `triaged` / `medium_confidence` / `high_confidence`。只有 `medium_confidence` 或 `high_confidence` 才能把诊断总览推进到 `accepted`、`implemented` 或 `verified`；`none` 只能回答缺口，`hypothesis` / `triaged` 只能写假设和补证动作。

`样本 gate` 必须机器可读。推荐格式：`sent=4000 threshold=4000 pass`；样本不足写 `sent=1200 threshold=4000 fail sample_too_small`。没有客户项目覆盖阈值时，`sent < 4000` 不允许 `medium_confidence` / `high_confidence`，也不允许把诊断总览状态推进到 `accepted` / `implemented` / `verified`。

`stop_reason` 只用 `missing_task_pointer` / `run_id_mismatch` / `sample_too_small` / `window_too_short` / `missing_audience_evidence` / `missing_copy_evidence` / `response_body_unpaired` / `none`。若 `stop_reason` 不是 `none`，不得在根因矩阵写确定结论。

## 收件箱读取状态

| 日期时间 | 问题类型 | route | 读取类型 | filter / folder | classification_mapping_verified | folder_area_state | total/unseen/list_length | empty_sample_proves_no_replies_or_bounces | 任务/计划指针 | 可下结论 | 缺口 |
|---|---|---|---|---|---|---|---|---|---|---|---|

读取类型只用 `mails_search` / `mails_classification` / `mails_folder`。分类映射固定按当前已验证口径记录：`inquiry/system/ad/reject/risk`；文件夹映射固定按 `INBOX/OUTBOX/Drafts/Deleted/Spam` 记录。分类后若文件夹区收缩，写 `folder_area_state=collapsed_after_classification`，需要复核文件夹时先重置路由或重新展开账号节点。

`empty_sample_proves_no_replies_or_bounces` 默认必须写 `false`。只有同时具备 `mass_task:<id>` 或 `sequence:<id>`、发送窗口、邮箱/任务搜索条件和匹配 campaign 的平台聚合，才允许把收件箱结果纳入回复、询盘、退信、退订或风险诊断；否则 `可下结论=否`，状态只能是 `missing_task_pointer` / `triaged` / `hypothesis`。

## 证据读取记录

| 日期时间 | 诊断键 | 证据类型 | 文件或平台指针 | 读到的聚合 | 是否足够 | 缺口 |
|---|---|---|---|---|---|---|

证据类型只用 `run_state` / `brief` / `product_index` / `search_log` / `segment` / `copy` / `send_log` / `review` / `platform_report` / `inbox` / `account`。`读到的聚合` 只写数字和状态，例如 `sent=4000/open_rate=.../reply=...`，不写联系人、邮箱、原始回复全文或公司行。

## 漏斗指标

| 日期 | 客户 slug | 产品 ID | 全局产品键 | 产品/产品线 | campaign | segment/视图 | 保存公司数 | 保存联系人聚合数 | 发送数 | 送达率 | 阅读率 | 点击/下载 | 回复率 | 正向回复/询盘率 | 退信率 | 口径 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

漏斗指标行必须绑定 campaign；「诊断总览」每一条真实诊断都必须有同一全局产品键和同一 campaign 的漏斗指标行，否则属于有结论没数据。`发送数`、`送达率`、`阅读率`、`点击/下载`、`回复率`、`正向回复/询盘率`、`退信率` 必须能和对应 campaign `send-log.md` 聚合对上。`点击/下载` 可填数量或百分比，数量必须等于 send-log 点击/下载合计，百分比按点击/下载除以发送量计算。若平台口径不同，先在 `口径` 写清来源，并同步修正 send-log 或 review，不能留下无法复算的诊断数字。

## 根因矩阵

| 维度 | 判断问题 | 证据 | 结论 | 下一步 |
|---|---|---|---|---|
| 产品 | 需求是否低频、客单价高、决策周期长、替代方案强 | 待补 | 待补 | 调整观察窗口或目标角色 |
| 市场 | 目标国家/行业是否存在采购周期、认证门槛、淡旺季 | 待补 | 待补 | 换市场或延长周期 |
| 客群 | 保存客户是否真是买家、渠道、集成商或终端 | 抽样命中率、AI 评分、客户反馈 | 待补 | 重做 ICP/segment |
| 关键词 | 搜词是否搜到同行、内容站、服务商或无关公司 | daily-log 搜词、抽样页 | 待补 | 换词、排除词、找相似 |
| 筛选 | 是否跳过抽样、AI 评分、排除视图 | work-log、segments | 待补 | 补筛选和保存上限 |
| 模板 | 主题/正文是否相关、是否单 CTA、变量是否正常 | copy.md、测试结果、阅读/回复差 | 待补 | 改模板或切角 |
| 发送 | 发送窗口、频率、单域名上限、通道是否合理 | send-log、计划设置 | 待补 | 调整节奏/通道 |
| 账号 | 退信、投诉、域名信誉、点数/额度是否异常 | account-analysis.md | 待补 | 先修账号健康 |
| 样本量 | 是否样本太少或观察窗口太短 | 发送数、观察天数 | 待补 | 继续观察或小批扩量 |

## 智能跟进轮次诊断

| 日期 | campaign | 轮次 | 搜客方式/关键词 | 客群准确度 | 模板角度 | 发送/阅读/回复/询盘 | 初判根因 | 下一轮动作 |
|---|---|---|---|---|---|---|---|---|

本表用于每轮前评估：记录本轮怎么搜的、搜了什么、筛得准不准、模板从哪个角度写、效果指标如何，以及下一轮是否继续、换角度、换客群、换搜索方式或延长观察。`日期` 必须是诊断已经发生的真实日期，不能提前填写未来计划日期。真实行必须绑定真实 campaign 和 send-log 里存在的轮次；`搜客方式/关键词` 必须能在同 campaign 的 `work-log.md` 搜筛存操作里找到对应证据；`客群准确度` 固定写百分比或 0-1 小数，并且必须等于该 work-log 证据行的 `匹配率`；`模板角度` 必须等于同 campaign、同轮次 send-log 实际发送模板在 `copy.md` 模板池里登记的角度；`发送/阅读/回复/询盘` 固定写 `发送数/阅读数/回复数/正向回复或询盘数`，且必须能和同 campaign、同轮次、同模板角度的 `send-log.md` 聚合对上，不能把多角度整轮总量当成单一角度效果。

## 诊断判定树

```mermaid
flowchart LR
  A["效果不好"] --> B{"送达正常?"}
  B -->|否| C["账号/邮箱/名单质量"]
  B -->|是| D{"阅读正常?"}
  D -->|否| E["主题/送达位置/客群相关性"]
  D -->|是| F{"回复正常?"}
  F -->|否| G["客群/模板/CTA/产品周期"]
  F -->|是| H{"询盘慢?"}
  H -->|是| I["产品决策周期/报价门槛/样本量"]
  H -->|否| J["可放量或复用"]
```

## 改进实验

| 实验 ID | 来源诊断键 | 全局产品键 | campaign | 假设 | 改动 | 对照组 | 指标 | 观察窗口 | 结果 | 结论 | 状态 | 证据位置 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

改进实验不是新结论页，只能验证「诊断总览」里已经存在的诊断。实验 ID 格式为 `exp-YYYY-MM-DD-<slug>`；来源诊断键格式为 `<日期>__<全局产品键>__<campaign>`，必须对应「诊断总览」中唯一存在的诊断行；全局产品键和 campaign 必须与来源诊断一致。状态只用：`planned` / `running` / `invalid` / `verified` / `archived`。`verified` / `archived` 必须填写观察窗口、结果、结论和客户目录内真实存在的证据位置；`planned` / `running` 不能写成最终结论，结论只能写 `待验证` 或 `观察中`。`invalid` 必须写清为什么作废，并保留证据位置或关联日志。

## 客户/运营反馈关联

| feedback ID | 反馈摘要 | 对应根因维度 | 处理状态 | 是否影响下一轮 |
|---|---|---|---|---|

反馈关联行必须引用客户 `feedback.md` 中真实存在的 feedback ID。对应根因维度只用：产品 / 市场 / 客群 / 关键词 / 筛选 / 模板 / 发送 / 账号 / 样本量。处理状态必须等于 feedback 台账中同一 ID 的状态，只能是：`new` / `triaged` / `accepted` / `rejected` / `implemented` / `verified`。是否影响下一轮只填 `是` / `否`。

## 可回填全局

| 来源诊断键 | 发现 | 证据 | 适用范围 | 不适用范围 | 是否脱敏 | 复核人 | 回填位置 | 状态 |
|---|---|---|---|---|---|---|---|---|

可回填全局的发现必须引用来源诊断键、写证据、适用范围、不适用范围、是否脱敏=`是`、复核人和回填位置；证据必须是客户目录内结构化可追溯指针，例如 `campaign:<id>`、`review:<id>`、`thread:<id>`、`list:<id>`、`inbox:<id>`、客户目录内真实存在的 `.md` 相对路径、Markdown 链接，或能反查来发信/收件箱/复盘/诊断的聚合指针，不能只写“客户验证过”“效果不错”“campaign 2026-06-xx”这类自然语言判断。证据还必须显式包含完整来源诊断键作为完整 token，或用 `campaign:<campaign-id>` / `campaigns/<campaign-id>/...` / `[send-log](campaigns/<campaign-id>/send-log.md)` / 以同一 campaign ID 作为完整 token 的 review 指针精确绑定同一个 campaign；若证据使用 `diagnosis:<来源诊断键>`，每个 diagnosis 指针都必须存在于本客户 `effect-diagnosis.md` 的「诊断总览」，且必须等于当前来源诊断键；每个 `campaign:<campaign-id>` 都必须存在于本客户 `campaigns/<campaign-id>/plan.md`，每个 `review:<campaign-id>` 都必须存在于本客户 `campaigns/<campaign-id>/review.md`，每个 `feedback:<feedback-id>` 都必须存在于本客户 `feedback.md` 的「反馈台账」；`campaign:` / `review:` / `feedback:` / `diagnosis:` 后面的 ID 必须是完整精确 token，不能追加 `.extra`、`/extra`、`:extra` 或其他后缀冒充真实记录。平台外部指针如 `thread:<id>` / `list:<id>` / `view:<id>` / `inbox:<id>` / `run:<id>` 必须写真正可反查的 ID；同一证据里每个外部平台指针都必须合格，不能用一个真实 ID 夹带空值、`todo`、`待补`、`unknown`、`placeholder`、`sample`、`test`、`demo`、这些占位词的后缀变体、尖括号占位、路径或上跳路径；URL 证据必须指向真实外部页面，不能用根域名、`localhost`、`127.0.0.1`、私网地址、`example.*` / `.example` / `test.*` / `.test` 示例或保留域，不能带 userinfo、`%40` 编码 @、方括号 IPv6 或反斜杠伪装，也不能用 `/todo`、`/unknown`、`/placeholder`、`/sample` 等占位首段路径及其子路径；同一证据里的每个 URL 都必须合格；同一证据里不能混入其他 diagnosis/campaign/review 指针，避免拿别的诊断、别的战役、前缀相似战役或后缀追加战役证据冒充本诊断证据。若证据写本地 `.md` 路径或 Markdown 链接，同一证据里的每个本地 `.md` 都必须真实存在，不能用一个合法指针夹带悬空路径、绝对路径、外部路径或上跳路径。回填位置只能是全局 `os/knowledge/`，或唯一的治理入口 `os/kernel/feedback-return.md`；不得把客户经验直接回填到检查脚本、隐私规则、执行 SOP 或其他规则/脚本。来源诊断键格式为 `<日期>__<全局产品键>__<campaign>`，必须对应「诊断总览」中唯一存在的诊断行；该来源诊断必须是 `verified` 且置信度为 `medium` / `high`。复核人不能等于该来源诊断行的提出人，避免诊断提出人自复核后污染全局。状态只用：`待评估` / `待回填` / `已回填` / `不回填`；状态为 `已回填` 时，目标文件必须已经存在，并记录本次回填的来源指针、目标位置、复核人和回读结果；未取得维护者收编回执的共享内容只能记「待回填」，不以本地写入代替共享收编。

## 产品索引回填

| 日期 | 产品索引 | 回填内容 | 状态 |
|---|---|---|---|

产品索引回填行必须写真实日期、客户目录内存在的 `products/<product-id>/index.md`、具体回填内容和状态。状态只用：`待回填` / `已回填` / `不回填`。状态写 `已回填` 时，对应产品索引必须已经写入同 campaign 的「效果快照」或「诊断和改进」摘要，不能只在本表声称已回填。不得把产品索引写成 archive、外部路径、上跳路径或不存在文件。

## 压缩和归档

| 日期 | 被压缩内容 | 保留摘要位置 | 明细归档位置 | 负责人 |
|---|---|---|---|---|
