---
doc_id: client-tpl-work-log
title: 客户工作日志模板
description: 记录 AI 或人在来发信和网页的实际操作
layer: client
page_type: log
status: stub
created: 2026-06-27
updated: 2026-07-02
sources: [raw/docs/2026-06-27-ai-outreach-knowledgebase-training-transcript.md, raw/user_inputs/2026-07-01-full-outreach-json-log-review-goal.md, raw/user_inputs/2026-07-02-fresh-tab-per-round-browser-rule.md, raw/research/2026-07-01-laifaxin-crm-contact-batch-verify-submit-chrome.md, raw/research/2026-07-02-laifaxin-mass-send-sequence-preflight-current-chrome-iab.md, raw/research/2026-07-02-laifaxin-mails-list-classification-folder-fresh-tab-iab-1624.md]
owner: 原维护者
---

# 工作日志

记录 AI 或人工在来发信及外部网页中的实际操作。目标是让下次继续时知道搜过什么、筛过什么、保存过什么、问题在哪里。

> ⚠ 只记操作与聚合结果，**不记联系人**。「来发信列表」列填来发信内部列表名/ID（指针），不存本地名单文件。

## run_id 连贯性检查

| 日期时间 | run id | run-state | campaign plan | send-log | JSON 账本 | 当前阶段 | 结果 | 下一步 |
|---|---|---|---|---|---|---|---|---|

本表每轮至少写一次。`run-state`、`campaign plan`、`send-log` 和 `JSON 账本` 只用 `match` / `not_started` / `missing` / `mismatch`。`结果` 只用 `pass` / `fail`。只要任一已产生证据的文件是 `missing` 或 `mismatch`，本轮不得继续保存、加客户、提交、激活或诊断，下一步必须先补齐或对账 run id。

## 来发信操作

| 日期 | 操作人 | 来发信用户 ID | run id | 客户 slug | 产品 ID | 全局产品键 | 产品/产品线 | 产品索引 | 战役 | 操作 | 关键词 / 网站 | 筛选条件 | 保存范围 | 保存数量 | 匹配率 | 标签/视图/列表(名/ID) | 下一步 | 备注 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

来发信操作行若填写保存数量，必须同时填写保存范围和标签/视图/列表名或 ID；保存数量必须是非负整数，且不能超过 `run-state.md` 的 `最大保存公司数`。标签/视图/列表只能写 `tag:<id>` / `view:<id>` / `list:<id>` / `crm_alias:<slug>` 这类客户本地可反查指针；不能写“弹窗已打开”“预检通过”“可见选中”。匹配率写 `0-100%` 或 `0-1` 小数。

## JSON 证据账本

| 日期时间 | run id | 阶段 | 页面路由 | API endpoint | 请求摘要 | 响应摘要 | 聚合判断 | 证据位置 | 隐私检查 |
|---|---|---|---|---|---|---|---|---|---|

本表记录能证明操作成功或失败的 JSON/API 证据。`请求摘要` 只写字段形状和脱敏值，例如 `current=1/pageSize=10/keyword_length=50/filters=[]`；`响应摘要` 只写 `success/list_length/total/data_keys` 等聚合；`聚合判断` 写 `8/10 on_target/pass_70=true`、`task_id seen`、`mass-count count=...` 等。禁止粘贴 `data.list[]` 原始行、公司名、域名、邮箱、电话、社媒、Cookie、token、账号 UID、完整邮件正文或真实联系人。

## 浏览器阶段收口

| 日期时间 | run id | browser_surface | phase_scope | opened route | finalized route | modal/dialog | popper/menu | active selection | pending side effect | keep tabs | iab fallback reason | 下一步 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

`browser_surface` 只用 `codex_in_app_browser` / `chrome` / `chrome_fallback` / `other`。每轮结束都要写本表；如果同一轮从 IAB 切 Chrome，必须在 `iab fallback reason` 写原因。`pending side effect` 为 `true` 时，下一步只能是清理弹窗、取消选择、等待人工确认或停止，不得继续到保存、评分、加客户、激活或发送。

## 搜索边界和保存计划

| 日期时间 | run id | 入口方式 | 种子/关键词口径 | 第 1 页判断 | 粗探页 | 最后通过页 | 首个失败页 | 候选保存公司数 | 每家公司邮箱上限 | 点数估算 | 停止条件 |
|---|---|---|---|---|---|---|---|---|---|---|---|

入口方式只用 `domain_direct_similar` / `product_role_keyword` / `ai_inference` / `seed_similar` / `domain_search` / `name_search` / `linkedin` / `google_maps` / `imported_list`。正式找相似优先写 `domain_direct_similar`，即直接搜索精准客户域名；不要把客户抽屉里的相似公司面板写成主入口。候选保存公司数必须来自已证明的边界：`last_pass_page * 10`。

## 保存和 CRM 结果

| 日期时间 | run id | 保存动作 | 选择范围 | 每家公司邮箱数 | 保存任务 ID | 保存状态 | 公司聚合数 | 联系人聚合数 | 有效/未知/无效 | 公司标签 | 联系人标签 | 视图/列表指针 | CRM 复核 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

保存任务 ID、标签、视图和列表只写来发信内部可反查指针或客户本地别名，不写真实联系人。`保存任务 ID` 用 `save_task:<id>`；公司标签、联系人标签、视图/列表用 `tag:<id>` / `view:<id>` / `list:<id>` / `crm_alias:<slug>`。如果保存任务已完成但标签/视图尚未实际落地，三列写 `crm_grouping_pending`，且 `CRM 复核` 必须写待处理原因；不能把打开标签弹窗、候选可见、批量栏选中或预提交人数写成已分组。禁用占位包括 `modal_opened`、`preflight_only`、`visible_checked`。`CRM 复核` 写 `/contacts/contacts`、`/contacts/companies` 的聚合状态或待复核原因。

## CRM 邮箱验证任务

| 日期时间 | run id | 验证动作 | 选择范围 | 弹窗邮箱数 | 弹窗点数 | 提交 endpoint | backend 指针 | 后台进度聚合 | 列表刷新 | 状态 | 下一步 |
|---|---|---|---|---|---|---|---|---|---|---|---|

本表只记录 `/contacts/contacts` 里的单独邮箱验证，不记录普通群发提交。`backend 指针` 只写 `validation_task:<id>` 或客户本地别名；全局模板不写真实 backendId、selectKeys、联系人、邮箱、公司、任务链接或余额。`弹窗点数` 低于 10 个邮箱单次可为 `0`，但必须来自确认弹窗；`/api/tasks/mass-count` 只能写成选择清理或计数刷新，不能写成群发任务或扣点。

## AI 评分闸门记录

| 日期时间 | run id | 动作 | 产品上下文 | 评分产品档案 | 评分范围 | 公司上限 | 跳过已评分 | 点数上限 | 停止条件 | tab 收口预案 | 结果 | 下一步 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

动作只用 `ai_rating_submit`。结果只用 `pass` / `fail`。只有本表结果为 `pass` 且 `run-state.md` 的 AI 评分闸门也全部通过，才能点击 `AI评分`、`开始评分` 或 `立即获取名单`；否则必须停在 `ai_rating_preflight` 或 `ai_rating_blocked_by_empty_product_profile`。AI 评分点数按 `1 公司 = 1 点` 估算；默认优先 `skip_already_scored=true` / 智能扫描。

## 发信和计划任务指针

| 日期时间 | run id | 类型 | route | 受众指针 | 模板指针 | 发送通道 | 发送上限 | 单域名上限 | mass-count / creditCount | 任务 ID / 计划 ID | 状态 | 下一步 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

类型只用 `mass_send_preflight` / `mass_send_result` / `sequence_preflight` / `sequence_result` / `template_check` / `diagnosis_pointer_check`。真实发送或激活前必须能反查真实卖方身份、已批准模板、受众、发送上限、单域名上限和排除规则；缺任一项只允许记录 preflight，不得记录为 submitted / active。

普通群发 preflight 状态要拆开写：`recipient_match_preflight`、`template_selected`、`valid_preview_loaded`、`account_selected`、`final_settings_pre_submit`。智能跟进加客户状态要拆开写：`add_customer_preflight`、`add_customer_empty_tag_preflight`、`tag_visible_count_preflight`、`tag_select_count_preflight`、`view_select_count_preflight`、`customer_enrolled`、`activation_preflight`。只有最终提交或成功返回后才能写 `submitted` / `customer_enrolled` / `active`。

`mass-count / creditCount` 只写聚合和红acted状态，例如 `count=120/creditCount=present-redacted`，不得写账号余额或真实点数字段值。若复盘时没有 `mass_task:<id>` 或 `sequence:<id>`，在 `任务 ID / 计划 ID` 写 `missing_task_pointer`，`状态` 写 `triaged`，`下一步` 写补任务/计划指针或重新定位 campaign，而不是从空任务页直接下结论。

## L3 闸门检查记录

| 日期时间 | run id | 动作 | 真实身份 | 模板批准 | 受众指针 | 发送上限 | 单域名上限 | 排除规则 | 点数上限 | 停止条件 | 结果 | 下一步 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

动作只用 `mass_submit` / `mass_schedule` / `sequence_add_customer` / `sequence_activate`。结果只用 `pass` / `fail`。只有本表结果为 `pass` 且 `run-state.md` 的 L3 闸门也全部通过，才能点击对应提交/定时/确认添加/激活按钮；否则必须停在 preflight 状态并写明缺口。`sequence_add_customer` 通过后仍不等于已激活，`sequence_activate` 必须单独过闸。

## 状态误判防线

| 已观察到的证据 | 只能写成 | 禁止写成 |
|---|---|---|
| `/api/tasks/mass-count` 返回人数/`creditCount` | `recipient_match_preflight` | `submitted` / `sent` / `points_deducted` |
| `/api/marketing/task-preview` 返回预览 | `valid_preview_loaded` | `mass_task_create` / `submitted` / `sent` |
| 最终设置页可见 `定时/提交` | `final_settings_pre_submit` | `submitted` / `scheduled` |
| 优质通道免费验证或 AI 拦截图文案 | `visible_claim_only` | `free_validation_proved` / `no_credit_proved` |
| `/api/contacts/contacts/select-count` 返回人数 | `tag_select_count_preflight` 或 `view_select_count_preflight` | `customer_enrolled` |
| 计划详情 `contactsCount=0` | `missing_sequence_contacts/no_send_sample` | `active` / `open_rate_low` / `reply_low` |
| 空任务/空追踪/空收件箱 | `current_empty_sample` 或 `missing_task_pointer` | `no_send` / `no_open` / `no_reply` / `no_bounce` |

## 邮件页复盘记录

| 日期时间 | run id | 类型 | route | request shape | response aggregate | folder_area_state | 任务/计划指针 | 下一步 |
|---|---|---|---|---|---|---|---|---|

类型只用 `mails_search` / `mails_classification` / `mails_folder`。`request shape` 只写 `tagsId=inquiry/system/ad/reject/risk`、`boxName=INBOX/OUTBOX/Drafts/Deleted/Spam`、`keyword_length`、`current/pageSize` 等脱敏字段；`response aggregate` 只写 `total/unseen/list_length`。禁止记录邮件主题、正文、发件人/收件人、邮箱、人名、附件、链接、`storeUrl`、`trackUrl` 或邮件行原始值。没有 `mass_task:<id>` 或 `sequence:<id>` 时，`下一步` 只能写补任务/计划指针或客户本地搜索条件，不能写“无回复/无退信/无询盘”。

## 无人值守批次

| 日期 | 操作人 | 来发信用户 ID | run id | 客户 slug | 产品 ID | 全局产品键 | 产品/产品线 | 产品索引 | 授权等级 | 起始状态 | 结束状态 | 自动动作 | 触发停止条件 | run-state 更新 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

无人值守批次出现真实行时，必须写清授权等级、起始状态、结束状态、自动动作、触发停止条件和 run-state 更新；授权等级只用 `L0`-`L4`，状态只用 `ready` / `running` / `paused` / `needs-human` / `blocked` / `done`。

## 模板和计划操作

| 日期 | 操作人 | run id | 客户 slug | 产品 ID | 全局产品键 | 产品/产品线 | 产品索引 | 模板目录 | 模板名/版本 | 计划名/ID | 动作 | 结果 | 下一步 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## 外部网页操作

| 日期 | 目标 | URL | 动作 | 输出 raw | 备注 |
|---|---|---|---|---|---|

## 异常和风险

| 日期 | 类型 | 现象 | 影响 | 后续处理 |
|---|---|---|---|---|
