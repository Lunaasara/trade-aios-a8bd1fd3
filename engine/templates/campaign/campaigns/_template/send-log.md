---
doc_id: client-tpl-campaign-send-log
title: 战役发送记录模板
description: 每轮发送、送达、阅读、点击、退信和回复的聚合记录
layer: client
page_type: log
status: stub
created: 2026-06-27
updated: 2026-07-03
sources: [raw/user_inputs/2026-07-01-full-outreach-json-log-review-goal.md, raw/user_inputs/2026-07-02-fresh-tab-per-round-browser-rule.md, raw/research/2026-07-02-laifaxin-mass-send-sequence-preflight-current-chrome-iab.md, raw/research/2026-07-02-laifaxin-mails-list-classification-folder-fresh-tab-iab-1624.md, raw/research/2026-07-02-laifaxin-marketing-tracks-refresh-read-pairing-iab-1754.md]
owner: 原维护者
---

# 发送记录

> ⚠ 只记**聚合计数**，不记单个收件人。「发送账号」只填账号别名/编号，不填凭证。要标识具体回复用来发信 thread ID，不写人名邮箱。

## campaign 指针

| 字段 | 内容 |
|---|---|
| 客户 slug | <client-slug> |
| 产品 ID | <product-id> |
| 全局产品键 | <client-slug>/<product-id> |
| 产品索引 | ../../products/<product-id>/index.md |
| campaign | 待补 |
| run id | 待补 |
| 受众来源 | tag/view/list/save_task |
| 保存任务 ID | 待补 |
| 标签/视图指针 | 待补 |
| L3 执行包 | l3-execution-packet.md |

## run_id 连贯性检查

| 日期时间 | run id | run-state | work-log | campaign plan | JSON 账本 | 任务/计划指针 | 结果 | 下一步 |
|---|---|---|---|---|---|---|---|---|

本表进入 preflight、提交、发送、追踪或复盘前必须先写一行。`run-state`、`work-log`、`campaign plan` 和 `JSON 账本` 只用 `match` / `missing` / `mismatch`。`任务/计划指针` 写 `mass_task:<id>`、`sequence:<id>`、`missing_task_pointer` 或 `not_started`。`结果` 只用 `pass` / `fail`。结果不是 `pass` 时，不得点击 `提交`、`定时`、`确认添加`、`添加联系人` 或激活开关，也不得把追踪/收件箱空态写成当前 campaign 的效果。

## 发送前检查

| 字段 | 内容 |
|---|---|
| 授权等级 | L3 |
| 真实卖方身份 | 待补 |
| 模板是否批准 | 待补 |
| 受众指针 | 待补 |
| 排除无效邮箱 | 是 / 否 |
| 排除黑名单 | 是 / 否 |
| 排除退订 | 是 / 否 |
| 排除已回复/活跃机会 | 是 / 否 |
| 最大发送数 | 待补 |
| 单域名发送上限 | 待补 |
| 预计点数 | 待补 |

真实群发或智能跟进激活前，本表不能保留 `待补`。如果缺真实卖方身份、已批准模板、受众指针、发送上限、单域名上限或排除规则，只能停在 preflight，不能提交或激活。

## L3 执行动作闸门

| 日期时间 | run id | 动作 | 身份 | 模板 | 受众 | 发送上限 | 单域名上限 | 排除规则 | 点数上限 | 停止条件 | tab 收口预案 | 是否允许点击 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

动作只用 `mass_submit` / `mass_schedule` / `sequence_add_customer` / `sequence_activate`。`是否允许点击` 只用 `是` / `否`。只有全部闸门都有真实证据且该列为 `是` 时，才允许点击 `提交`、`定时`、`确认添加`、`添加联系人` 或激活开关。点击后必须立即在「发信 JSON 证据账本」记录提交 endpoint、request shape、response shape、任务/计划指针和点数/验证口径；没有这些证据时，不能把状态升级为 submitted、customer_enrolled 或 active。

若闸门不通过，必须在对应任务表写 preflight 行：普通群发停在 `final_settings_pre_submit`；智能跟进加客户停在 `tag_select_count_preflight` 或 `view_select_count_preflight`；激活停在 `activation_preflight`。不要为了“跑通流程”越过闸门。

## 普通群发任务

| 日期时间 | run id | mass task ID | API / route | 受众指针 | 模板 ID | mass-count | creditCount | 提交状态 | 实际发送数 | 备注 |
|---|---|---|---|---|---|---|---|---|---|---|

`mass-count` 来自平台聚合，不写收件人；`creditCount` 属于账号/点数相关字段，只写 `present-redacted` 或区间估算，不写具体账户值。提交状态只用 `preflight` / `submitted` / `pending` / `done` / `failed` / `stopped` / `missing_task_pointer` / `triaged`。

若来发信 `/marketing/tasks` 当前为空，且本表没有 `mass_task:<id>` 或 `sequence:<id>`，必须新增一行 `提交状态=missing_task_pointer` 或 `triaged`。此时不能把空任务列表、空追踪列表或空收件箱写成“没有发送/没有阅读/没有回复”，只能写“缺任务/计划指针，无法复盘”。

## 智能跟进计划

| 日期时间 | run id | sequence ID | 计划状态 | 受众指针 | 轮次 | 模板 ID | 间隔 | 时区/发送窗口 | 激活状态 | 备注 |
|---|---|---|---|---|---|---|---|---|---|---|

计划状态只用 `draft` / `ready` / `active` / `paused` / `archived` / `failed`。计划创建、加客户和激活都属于 L3 发送链路；没有完整 preflight 不得激活。

## 发信 JSON 证据账本

| 日期时间 | run id | 类型 | route | API endpoint | request shape | response shape | 聚合结果 | 任务/报告指针 | 隐私检查 |
|---|---|---|---|---|---|---|---|---|---|

类型只用 `mass_count` / `mass_preview` / `mass_final_settings_pre_submit` / `mass_task_create` / `mass_task_status` / `sequence_add_customer_select_count` / `sequence_create` / `sequence_add_customer` / `sequence_activate` / `sequence_report` / `tracks_show` / `mails_search` / `mails_classification` / `mails_folder`。`request shape` 只写字段名、页码、数量、状态和脱敏条件，例如 `current=1/pageSize=20/filter.status=""`、`match_count=1/exclusions=true`，不要写真实标签名、视图名、模板名、任务名或联系人行。`response shape` 只写 `data_keys`、`list_length`、`total`、`count`、`creditCount`、`status` 等聚合字段。`任务/报告指针` 只能写客户本地可反查指针，例如 `mass_task:<id>`、`sequence:<id>`、`report:<id>`、`tracks:<filter>`、`inbox:<search>`；不要把全局知识库 当作客户任务指针。

普通群发类型细分建议：`mass_count` 只证明收件人聚合和点数预估；`mass_preview` 只证明 `task-preview` 返回预览；`mass_final_settings_pre_submit` 只证明账号选择和其他设置到提交前；`mass_task_create` 只能在点击 `提交` 或 `定时` 并有创建/提交证据后填写。优质通道免费验证、自动过滤无效和 AI 智能拦截不扣点，未真实提交前只能写 `visible_claim_only`。

智能跟进类型细分建议：`sequence_add_customer_select_count` 只证明 `contacts/select-count {tags,views}` 的候选人数；`sequence_add_customer` 只能在最终添加成功后填写；`sequence_activate` 只能在激活开关点击并返回成功后填写。`contactsCount=0` 时复盘状态只能是 `sequence_configured_not_running/missing_sequence_contacts/no_send_sample`。

字段升级规则：

- `mass_task_create` 必须同时有 `submit_clicked=true` 或 `schedule_clicked=true`、提交/定时 endpoint、成功响应、`mass_task:<id>` 或客户本地等价指针。
- `sequence_add_customer` 必须同时有最终添加按钮点击、成功响应、加入后的联系人聚合或计划详情刷新证据。
- `sequence_activate` 必须同时有激活控件点击、成功响应、后续 `sequence-details/status` 或列表聚合变化。
- `sequence_report` 只有在已有 `sequence:<id>` 且报告窗口匹配 campaign 时，才能进入效果复盘；`contact-list=0/email-list=0/report-data=0` 只能证明无发送样本。
- `tracks_show` 必须记录 `request_response_pairing=requestId+request_body` 或 `response_body_unpaired`。只有确认 response body 与当前 `filter.act`、时间窗口、国家和关键词请求体配对后，才能把 `total/list_length` 写入聚合结果；未配对时不得把旧响应归因到当前 tab、当前分类或当前 campaign。

## 浏览器收口证据

| 日期时间 | run id | browser_surface | phase | route | tab mode | cleanup result | submit/activate clicked | fallback reason |
|---|---|---|---|---|---|---|---|---|

每次普通群发或智能跟进 preflight 后都要写收口证据。`cleanup result` 至少写 `dialog=0/popper=0/selection=0/pending_side_effect=false/keep=[]`；如果弹窗未清理干净，不能继续下一步。

`mails_search` 只用于按客户本地脱敏关键词或任务指针查回复、退信和风险邮件；不得记录邮件正文、主题、发件人/收件人、附件、链接、`storeUrl` 或 `trackUrl` 实值。`tracks_show` 只记录阅读、点击、下载等聚合，不写真实收件人、邮箱、主题或链接。

`tracks_show` 记录 `filter.act=total/read/click/download` 时，必须同步写 `request_response_pairing=requestId+request_body`。如果只看到页面空态、只捕获账户预加载接口，或 response body 无法配对当前请求，结论边界写 `preload_only_not_tracking_empty_proof` 或 `response_body_unpaired`，不能写成当前 campaign 无阅读、无点击或无下载。

`mails_classification` 记录 `询盘/系统/广告/退订/风险 -> tagsId=inquiry/system/ad/reject/risk` 是否在当前轮次复核；`mails_folder` 记录 `收件箱/已发送/草稿箱/已删除/垃圾邮件 -> INBOX/OUTBOX/Drafts/Deleted/Spam` 是否复核。分类点击后若左侧文件夹区收缩，必须写 `folder_area_state=collapsed_after_classification`，并在重置路由或重新展开账号节点后再记录文件夹映射。空态 `total=0/unseen=0/list_length=0` 只能证明当前筛选为空，不能证明本 campaign 没有回复、询盘、退信、退订或风险邮件。

## 收件箱和分类复盘

| 日期时间 | run id | route | 类型 | filter / folder | total | unseen | list_length | folder_area_state | 任务/计划指针 | 隐私检查 | 结论边界 |
|---|---|---|---|---|---|---|---|---|---|---|---|

类型只用 `mails_search` / `mails_classification` / `mails_folder`。`filter / folder` 只写脱敏枚举，例如 `tagsId=inquiry`、`boxName=OUTBOX` 或 `keyword_length=8`，不写邮件主题、正文、人名、邮箱、附件、链接、发件人或收件人。`任务/计划指针` 优先绑定 `mass_task:<id>` 或 `sequence:<id>`；只有 `inbox:<search>` 时只能作为补充证据。`结论边界` 必须写 `empty_sample_not_no_replies`、`classification_mapping_verified`、`folder_mapping_verified`、`missing_task_pointer` 或 `triaged` 之一。

## 任务状态轮询

| 日期时间 | run id | 任务类型 | 任务/计划 ID | route / API | 状态 | sent | delivered | opened | replied | bounced | clicked/downloaded | next check |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

任务类型只用 `mass_send` / `sequence` / `sequence_step` / `tracks` / `inbox`。状态只用 `preflight` / `submitted` / `pending` / `running` / `done` / `failed` / `stopped` / `active` / `paused`。`submitted` 只代表平台已接收提交，不代表发送完成；只有状态轮询或报告聚合能证明 `done`、`active`、`failed` 或 `stopped`。`next check` 必须写下一次复核时间、触发条件或 `done-no-more-check`，不能写“后续观察”这类不可执行描述。

状态轮询只能记录聚合数。若平台行里出现真实联系人、邮箱、公司名、邮件主题或回复内容，只在本表写 `row_values_seen_not_persisted=true`，不得复制行值。

## 复盘入口指针

| 日期时间 | run id | 问题类型 | route / API | 指针 | 读取聚合 | 写回目标 |
|---|---|---|---|---|---|---|

问题类型只用 `open_rate_low` / `cta_low` / `audience_wrong` / `timing_wrong` / `reply_low` / `bounce_high` / `inquiry_slow` / `sample_too_small` / `other`。`指针` 写 `mass_task:<id>`、`sequence:<id>`、`report:<id>`、`tracks:<filter>`、`inbox:<search>`、`review:<campaign>` 或客户目录内真实 `.md` 证据文件。`写回目标` 固定指向本 campaign 的 `review.md` 或客户 `effect-diagnosis.md`；进入全局知识库 前必须走脱敏和复核，不得把客户私有效果结论直接写全局。

复盘入口必须优先写 `mass_task:<id>` 或 `sequence:<id>`；`tracks:<filter>` 和 `inbox:<search>` 是补充证据，不能单独替代发送任务/计划指针。若只能读到当前空态 API，`读取聚合` 写 `tasks_show_total=0/tracks_total=0/current_empty_sample=true/request_response_pairing=requestId+request_body`；如果没配对成功，写 `response_body_unpaired`。指针写 `missing_task_pointer`，`写回目标` 指向 `effect-diagnosis.md` 的待补项。

## 发送聚合

| 日期 | segment | 轮次 | 模板 ID | 域名/域名组 | 数量 | 送达 | 阅读 | 点击/下载 | 发送账号(别名) | 退信 | 回复 | 正向回复/询盘 | thread 指针/聚合反馈 | 备注 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

真实 campaign 进入 send / reply 阶段后，必须至少有一行发送聚合记录；只记聚合数量、域名/域名组和账号别名，不写联系人。`日期` 必须是已经发生的真实发送日期，不能填写未来计划日期。发送聚合的 `segment` 必须逐字引用同目录 `segments.md` 已登记的分组 ID，不能在发送记录里临时创造新客群；`轮次` 必须使用 `R1` / `R2` 这类格式，`轮次 + 模板 ID` 必须能在同目录 `copy.md` 的模板池里找到，方便后续按轮次、角度和模板归因。发送聚合的 `数量` 必须是正整数，`送达` / `阅读` / `点击/下载` / `退信` / `回复` / `正向回复/询盘` 必须是非负整数；`送达`、`退信` 和 `回复` 不能超过本行 `数量`，`阅读` 不能超过 `送达`，`点击/下载` 不能超过 `阅读`，`正向回复/询盘` 不能超过 `回复`。`回复` 或 `正向回复/询盘` 大于 0 时，必须填写强可追溯的 `thread 指针/聚合反馈`，例如 `thread:<id>`、`inbox:<id>`、`list:<id>`、`view:<id>` 或客户目录内真实 `.md` 证据文件；不能只写“有回复”“已处理”“收件箱待补”这类自然语言，也不能写联系人姓名、邮箱、电话或回复原文。发送聚合的 `数量` 合计不得超过 `run-state.md` 的 `最大发送数`，同一 `域名/域名组` 的数量合计不得超过 `单域名发送上限`。
