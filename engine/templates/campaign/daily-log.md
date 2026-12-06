---
doc_id: client-tpl-daily-log
title: 客户每日操作日志模板
description: 按日记录客户、产品、来发信用户 ID、关键词、模板、计划、发送量、反馈和下一步
layer: client
page_type: log
status: stub
created: 2026-06-28
updated: 2026-07-02
sources: [raw/research/2026-07-01-laifaxin-marketing-tasks-tracks-current-iab-diagnosis.md, raw/user_inputs/2026-07-02-fresh-tab-per-round-browser-rule.md, raw/research/2026-07-02-laifaxin-mass-send-sequence-preflight-current-chrome-iab.md, raw/research/2026-07-02-laifaxin-mails-list-classification-folder-fresh-tab-iab-1624.md, raw/research/2026-07-02-laifaxin-marketing-tracks-refresh-read-pairing-iab-1754.md]
owner: 原维护者
---

# 每日操作日志

本文件回答“之前操作了什么”。每天每个客户至少追加一行。只记录操作、平台指针和聚合结果，不记录联系人明细。

多产品客户下，产品相关流水必须显式写 `产品 ID`、`全局产品键` 和 `产品索引`；不要只靠 run id、campaign 或聊天上下文倒查。

## 日汇总

| 日期 | 操作人 | 来发信用户 ID | 客户 slug | 产品 ID | 全局产品键 | 产品/产品线 | 产品索引 | campaign | run id | 阶段 | 今日目标 | 今日结果 | 下一步 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

日汇总是真实接手入口。每条真实日汇总必须写清客户 slug、产品锚点、阶段、今日目标、今日结果和下一步；阶段只能用 `intake` / `search` / `filter` / `save` / `template` / `plan` / `send` / `reply` / `review` / `paused` / `needs-human` / `blocked` / `done`。

## 搜筛存记录

| 日期 | run id | 产品 ID | 全局产品键 | 产品索引 | 搜客方式 | 关键词/种子/域名 | 筛选条件 | 抽样页/样本 | 命中率 | 保存范围 | 保存公司数 | 保存联系人聚合数 | 标签/视图/列表名或 ID | 备注 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

搜筛存记录一旦填写保存公司数，必须写清搜客方式、关键词/种子/域名、筛选条件、命中率、保存范围、保存联系人聚合数和标签/视图/列表名或 ID。标签/视图/列表只能写客户本地可反查指针，例如 `tag:<id>` / `view:<id>` / `list:<id>` / `crm_alias:<slug>`；不能写“预检”“弹窗已开”“可见选中”。命中率写 `0-100%` 或 `0-1` 小数。

搜客方式只用稳定枚举：`domain_direct_similar` / `product_role_keyword` / `ai_inference` / `seed_similar` / `domain_search` / `name_search` / `linkedin` / `google_maps` / `imported_list`。如果是直接搜索精准客户域名找相似，必须写 `domain_direct_similar`；不要写成抽屉相似公司。

## JSON 和任务指针日账

| 日期 | run id | 阶段 | API / 页面 | 关键指针 | 聚合结果 | 下一步 |
|---|---|---|---|---|---|---|

阶段只用 `search_loaded` / `page_judged` / `boundary_found` / `save_task_created` / `crm_checked` / `mass_send_preflight` / `mass_send_submitted` / `sequence_created` / `sequence_activated` / `review_ready` / `diagnosis_ready`。关键指针可以写 `query:<id>`、`save_task:<id>`、`tag:<id>`、`view:<id>`、`template:<id>`、`mass_task:<id>`、`sequence:<id>`、`report:<id>` 等客户本地可反查指针，不写联系人实体。

发信或复盘相关行优先写 `mass_task:<id>` 或 `sequence:<id>`。如果只读到当前平台空态，且客户日志里没有任务/计划指针，关键指针写 `missing_task_pointer`，聚合结果可写 `tasks_show_total=0/tracks_total=0/mails_total=0/current_empty_sample=true/creditCount=present-redacted`，追踪页必须补写 `request_response_pairing=requestId+request_body` 或 `response_body_unpaired`，下一步必须写“补任务/计划指针后再诊断”。不得把当前空任务、空追踪或空收件箱解释为真实 campaign 未发送、未阅读、未回复、未退信或无风险。

邮件页相关日账要写清 `mails_search` / `mails_classification` / `mails_folder`：分类映射用 `tagsId=inquiry/system/ad/reject/risk`，文件夹映射用 `boxName=INBOX/OUTBOX/Drafts/Deleted/Spam`，分类后文件夹区收缩要写 `folder_area_state=collapsed_after_classification`。若未绑定任务/计划指针，收件箱空态只能作为当前页面证据，不能作为效果结论。

## 浏览器阶段日账

| 日期 | run id | browser_surface | 阶段 | 起始 route | 结束 route | 收口状态 | fallback | 下一步 |
|---|---|---|---|---|---|---|---|---|

收口状态示例：`fresh_tab_finalized/dialog=0/popper=0/selection=0/pending=false/keep=[]`。若 `browser_surface=chrome_fallback`，fallback 必须写 IAB 的具体失败原因；若没有真实 API 响应，只能写 `current_empty_ui_sample` 或 `no_business_api_events_captured`，不能改写成接口空数据。

## 模板和计划记录

| 日期 | run id | 产品 ID | 全局产品键 | 产品索引 | 模板目录 | 模板名/版本 | 主题 | 变量字段 | 测试结果 | 计划名/ID | 计划状态 | 备注 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

模板和计划记录出现真实行时，必须写清模板目录、模板名/版本、主题、变量字段、测试结果、计划名/ID 和计划状态；计划状态只用 `draft` / `testing` / `ready` / `active` / `paused` / `archived`。

## 发送和追踪记录

| 日期 | run id | 产品 ID | 全局产品键 | 产品索引 | campaign | 计划名/ID | segment/视图 | 发送通道 | 发送数 | 送达数 | 阅读数 | 点击/下载 | 回复数 | 正向回复/询盘数 | 退信数 | 不发送原因 | 下一步 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

发送和追踪记录一旦填写发送数，必须绑定产品锚点和 campaign；产品 ID、全局产品键和产品索引必须与对应 `campaigns/<campaign>/plan.md` 一致。发送数、送达数、阅读数、点击/下载、回复数、正向回复/询盘数、退信数要能和对应 `campaigns/<campaign>/send-log.md` 的聚合合计对上。真实发送行必须填写下一步；若已有回复或正向回复/询盘，下一步必须写清人工接管、收件箱分诊、回复、询盘、报价、索样、转介绍或归档动作，不能只写“继续观察”。未发送时发送数填 `0`，并写明不发送原因。

真实发送行的 `计划名/ID` 必须能反查到 `mass_task:<id>` 或 `sequence:<id>`；普通群发写 `mass_task:<id>`，智能跟进写 `sequence:<id>`。如果缺任务/计划指针，本表只能记 `发送数=0` 和不发送原因，或在 JSON 日账/效果诊断里写 `missing_task_pointer`，不能填真实发送指标。

## 效果诊断线索

| 日期 | 产品 ID | 全局产品键 | 产品索引 | 产品/产品线 | campaign | 现象 | 初判维度 | 证据 | effect-diagnosis 状态/诊断键 |
|---|---|---|---|---|---|---|---|---|---|

效果诊断线索行必须写清现象、初判维度、证据和是否更新 `effect-diagnosis.md`；证据必须是强可追溯指针，例如客户目录内真实文件 `campaigns/<campaign>/send-log.md` / `campaigns/<campaign>/review.md` / `work-log.md`，或真实平台指针 `thread:<id>` / `list:<id>` / `view:<id>` / `inbox:<id>`。URL、平台指针、本地 `.md`、`campaign:` / `review:` / `feedback:` / `diagnosis:` 指针都执行和全局回填一致的强证据规则；不能只写“感觉不准”“数据不好”“收件箱待补”这类自然语言，也不能使用 `example.*`、`thread:todo`、悬空文件或夹带坏指针。最后一列只允许 `否` 或真实诊断键 `<日期>__<全局产品键>__<campaign>`。写成诊断键时，必须能在本客户 `effect-diagnosis.md` 的「诊断总览」中找到同一键，不能只写 `是`。

若现象来自当前平台空态 API，证据必须同时写 `missing_task_pointer` 和读取到的空态聚合，例如 `tasks_show_total=0/tracks_total=0/current_empty_sample=true`；初判维度只能写 `样本量` 或 `任务指针缺失`，effect-diagnosis 状态只能是 `missing_task_pointer` / `triaged`，不能直接写客群、模板、时间或 CTA 根因。

## 产品索引更新

| 日期 | 产品 ID | 全局产品键 | 产品/产品线 | 产品索引 | 更新内容 | 下一步 |
|---|---|---|---|---|---|---|

产品索引更新行必须写清真实更新内容和下一步，不能只写日期、产品锚点或 `已更新` 这类不可审计占位。

## 异常和更正

| 日期 | run id | 来源 | 问题 | 影响 | 处理 | feedback 状态/ID |
|---|---|---|---|---|---|---|

异常和更正出现真实行时，必须写清来源、问题、影响、处理和是否进入 `feedback.md`；最后一列只允许 `否` 或真实 `feedback ID`（`fb-YYYY-MM-DD-<slug>`）。写成 ID 时，必须能在本客户 `feedback.md` 的「反馈台账」中找到，不能只写 `是`。
