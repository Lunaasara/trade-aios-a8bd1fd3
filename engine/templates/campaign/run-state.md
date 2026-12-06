---
doc_id: client-tpl-run-state
title: 无人值守续跑状态模板
description: 记录客户、产品、campaign、来发信用户 ID、授权范围、当前阶段、下一步和恢复条件
layer: client
page_type: log
status: stub
created: 2026-06-28
updated: 2026-07-02
sources: [raw/user_inputs/2026-07-01-full-outreach-json-log-review-goal.md, raw/research/2026-07-01-laifaxin-marketing-tasks-tracks-current-iab-diagnosis.md, raw/user_inputs/2026-07-02-fresh-tab-per-round-browser-rule.md, raw/research/2026-07-01-laifaxin-crm-contact-batch-verify-submit-chrome.md, raw/research/2026-07-02-laifaxin-mass-send-sequence-preflight-current-chrome-iab.md, raw/research/2026-07-02-laifaxin-mails-list-classification-folder-fresh-tab-iab-1624.md]
owner: 原维护者
---

# 无人值守续跑状态

本文件是“一句话继续开发客户”的唯一状态源。AI 下次继续时先读这里，再读 `brief.md`、`products.md`、`icp/icp.md`、`work-log.md` 和当前 campaign 文件。

> 红线：只写状态、授权、标签、视图、计划名、列表名/ID、thread ID 指针和聚合结果；不写联系人姓名、邮箱、电话、社媒或导出名单。

## 当前指针

| 字段 | 内容 |
|---|---|
| 客户 slug | client-a |
| 产品/产品线 | 待补 |
| 产品 ID | prod-a |
| 全局产品键 | client-a/prod-a |
| 产品索引 | products/prod-a/index.md |
| campaign | - |
| 来发信账号/空间 | 待补（只写别名，不写凭证） |
| 预期来发信用户 ID | 待补 |
| 当前操作人 | 待补 |
| 当前状态 | ready |
| 当前阶段 | intake |
| 最近 run id | 待补 |
| 最近一次操作 | 待补 |
| 下一步 | 待补 |
| 当前保存任务 | 待补 |
| 当前邮箱验证任务 | 待补 |
| 当前普通群发任务 | 待补 |
| 当前智能跟进计划 | 待补 |
| 当前报告/追踪指针 | 待补 |
| 当前 AI 评分任务 | 待补 |
| 当前诊断状态 | 待补 |
| 当前浏览器面 | 待补 |
| 最近标签页收口 | 待补 |
| IAB fallback 原因 | 无 |

`当前保存任务` 写 `save_task:<id>`、`list:<id>` 或 `待补`；`当前邮箱验证任务` 写 `validation_task:<id>` 或 `待补`，只用于 CRM 单独邮箱验证续跑，不代表普通群发任务；`当前普通群发任务` 写 `mass_task:<id>` 或 `待补`；`当前智能跟进计划` 写 `sequence:<id>` 或 `待补`；`当前报告/追踪指针` 写 `report:<id>`、`tracks:<filter>`、`inbox:<search>` 或 `待补`。进入 `send` / `reply` / `review` 阶段前，至少必须有 `mass_task:<id>` 或 `sequence:<id>` 之一；如果缺失，当前状态只能改为 `needs-human` / `blocked`，或在诊断里登记 `missing_task_pointer` / `triaged`，不得把当前平台空态解释成“没有发送、没有阅读、没有回复、没有退信或没有风险邮件”。

`当前浏览器面` 只用 `codex_in_app_browser` / `chrome` / `chrome_fallback` / `other`。`最近标签页收口` 写最近一次阶段 tab 的状态，例如 `fresh_tab_finalized/dialog=0/popper=0/selection=0/pending_side_effect=false/keep=[]`。如果从 Codex 内置浏览器切到 Chrome，`IAB fallback 原因` 必须写可复核错误或现象，例如 `tab_not_part_of_browser_session`；未 fallback 写 `无`。

## run_id 连贯性闸门

| 检查项 | 预期 | 实际 | 结果 |
|---|---|---|---|
| run-state 最近 run id | 与本轮唯一 `run_id` 一致 | 待补 | pass / fail |
| work-log run id | `work-log.md` 同阶段行一致 | 待补 | pass / fail |
| daily-log run id | `daily-log.md` 同日行一致 | 待补 | pass / fail |
| campaign plan run id | `campaigns/<campaign>/plan.md` 一致，未建 campaign 时写 `not_started` | 待补 | pass / fail |
| campaign send-log run id | `campaigns/<campaign>/send-log.md` 一致，未到发送阶段写 `not_started` | 待补 | pass / fail |
| JSON 证据账本 run id | 搜索、保存、CRM、发信、复盘 JSON 行一致 | 待补 | pass / fail |

本表用于防止不同浏览器轮次、不同客户或不同 campaign 的证据串线。真实续跑前，除明确 `not_started` 的下游文件外，所有已产生证据的行必须使用同一个 `run_id`。任一已产生证据的文件 run id 不一致，当前状态必须改为 `needs-human`，下一步写“先做 run_id 对账”，不得继续保存、加客户、提交、激活或诊断。

## 操作前校验

每次接管浏览器前必须核对；任一不匹配，状态改为 `needs-human` 或 `blocked`，不得继续。下表 8 个校验项不能删除或改名。真实校验行的结果必填，且只能写 `pass` / `fail`，不能留空、写 `待补`、`-` 或保留模板占位 `pass / fail`；写 `pass` 时预期和实际都必须是真值且一致，不能用 `待补` 或 `-` 充数；写 `fail` 时必须填写预期、实际，并同步写清 `下一步` 和「恢复前置条件」。

| 校验项 | 预期 | 实际 | 结果 |
|---|---|---|---|
| 来发信用户 ID | 待补 | 待补 | pass / fail |
| 账号/空间别名 | 待补 | 待补 | pass / fail |
| 客户 slug | 待补 | 待补 | pass / fail |
| 产品/产品线 | 待补 | 待补 | pass / fail |
| 产品 ID | 待补 | 待补 | pass / fail |
| 全局产品键 | 待补 | 待补 | pass / fail |
| campaign | 待补 | 待补 | pass / fail |
| 授权是否过期 | 未过期 | 待补 | pass / fail |

## 协作锁

多人协作时，同一客户同一 campaign 同一时间只能一个执行者跑无人值守。

| 字段 | 内容 |
|---|---|
| lock 状态 | unlocked |
| lock owner | 待补 |
| lock started_at | 待补 |
| lock expires_at | 待补 |
| lock scope | 待补 |
| handoff 给谁 | 待补 |

锁规则：`lock 状态` 只能是 `unlocked` / `locked`。`当前状态=running` 时必须是 `locked`，且「当前操作人」必须填真实值。`locked` 时必须填写 owner、started_at、expires_at 和 scope；lock owner 必须等于「当前操作人」；started_at / expires_at 用 `YYYY-MM-DD` 或 `YYYY-MM-DD HH:MM`，started_at 不能晚于当前时间，不得跨天，expires_at 必须晚于 started_at，且不得早于今天；scope 只能用 `search` / `filter` / `save` / `template` / `plan` / `send` / `reply` / `review`，组合用 `/` 串联且必须按这个顺序递增，例如 `search/filter/save`、`template/plan/send/reply`。`当前状态=running` 时，scope 必须覆盖当前阶段：例如 `当前阶段=send` 不能只持有 `search/filter/save` 锁。`unlocked` 时不要残留 owner、started_at、expires_at 和 scope。

## 浏览器标签页卫生

| 字段 | 内容 |
|---|---|
| browser_surface | 待补 |
| tab_hygiene.mode | fresh_tab / anchor_tab |
| tab_hygiene.phase_scope | independent_round / same_phase_anchor / recovery |
| opened_at | 待补 |
| finalized_at | 待补 |
| modal_state_cleared | 待补 |
| active_selection_cleared | 待补 |
| pending_side_effect | 待补 |
| keep_tabs | [] |
| reuse_reason | none |
| iab_fallback_reason | 无 |

每个独立验证轮次、跨模块检查或异常恢复都默认新开 tab。只有同一搜索上下文从判页、边界收敛到保存预检这类连续阶段，才允许 `anchor_tab`。离开阶段前必须确认无待确认保存、评分、验证、模板、序列、群发、发送按钮或弹窗；`pending_side_effect=true` 时不得进入下一模块。

## 授权范围

| 字段 | 内容 |
|---|---|
| 授权等级 | L0 |
| 授权人 | 待补 |
| 授权时间 | 待补 |
| 授权过期时间 | 待补 |
| 目标市场 | 待补 |
| 目标角色 | 待补 |
| 允许搜客方式 | AI 数据库 / 找相似 / 域名搜客 / 名称搜客 / 谷歌地图插件 / 其他 |
| 最大翻页 | 待补 |
| 最大保存公司数 | 待补 |
| 单家公司邮箱上限 | 待补 |
| 最大发送数 | 待补 |
| 单域名发送上限 | 待补 |
| 点数预算上限 | 待补 |
| 发送通道 | 待补 |
| 模板版本 | 待补 |
| 计划名 | 待补 |
| daily-log 路径 | `daily-log.md` |
| feedback 路径 | `feedback.md` |
| effect-diagnosis 路径 | `effect-diagnosis.md` |
| 产品索引路径 | `products/<product-id>/index.md` |

授权规则：`L0` 只允许 intake / 规划，不得进入 `running`，也不得进入 search、filter、save、template、plan、send、reply、review 阶段。`L1` 起必须填写授权人、授权时间、授权过期时间、目标市场、目标角色、允许搜客方式、最大翻页、最大保存公司数、单家公司邮箱上限；过期后 `ready` / `running` / `paused` 都不能继续。授权时间不能晚于当前时间；授权过期时间必须晚于授权时间。授权过期时间可写 `YYYY-MM-DD` 或 `YYYY-MM-DD HH:MM`；写到分钟时按分钟过期，只写日期时默认当天结束前有效。`允许搜客方式` 必须选定本轮允许的方法，不能保留模板全集。模板和计划阶段需要 `L2+`，发送阶段需要 `L3+`。`L3+` 必须填写最大发送数、单域名发送上限和发送通道。

## L3 提交/激活闸门

真实普通群发提交、定时发送、智能跟进加客户或激活前，必须先把下表全部填为 `pass`。任何一项是 `fail` / `待补` / 空值，本轮只能停在 `mass_send_preflight`、`final_settings_pre_submit`、`sequence_preflight`、`tag_select_count_preflight`、`view_select_count_preflight` 或 `activation_preflight`，不能写 `submitted`、`customer_enrolled`、`active`、`sent_or_activated`。

| 闸门 | 预期证据 | 实际证据 | 结果 |
|---|---|---|---|
| 真实卖方身份 | 已确认公司/产品/发件身份 | 待补 | pass / fail |
| 已批准模板 | `template:<id>` 或客户本地批准记录 | 待补 | pass / fail |
| 受众指针 | `tag:<id>` / `view:<id>` / `list:<id>` / `save_task:<id>` | 待补 | pass / fail |
| 发送上限 | 不超过授权的最大发送数 | 待补 | pass / fail |
| 单域名上限 | 不超过授权的单域名发送上限 | 待补 | pass / fail |
| 排除规则 | 无效/退订/黑名单/已回复/风险联系人处理明确 | 待补 | pass / fail |
| 点数上限 | 预计点数不超过预算且异常弹窗停机 | 待补 | pass / fail |
| 停止条件 | 登录/验证码/点数异常/客群异常/弹窗冲突等已写清 | 待补 | pass / fail |
| tab 收口预案 | 提交后任务指针、轮询入口和收口字段已明确 | 待补 | pass / fail |

普通群发：只有点击 `提交` 或 `定时` 并捕获创建/提交成功证据后，才能把状态从 `final_settings_pre_submit` 改成 `submitted`，并写入 `mass_task:<id>`。`task-preview`、`mass-count`、账号选择、其他设置和 AI 智能拦截文案都不是提交证据。

智能跟进：`contacts/select-count`、可见人数、候选标签/视图和 enabled 按钮都只是 preflight。只有最终 `确认添加` / `添加联系人` 成功后才能写 `customer_enrolled`；只有激活开关提交成功并有后续状态/报告证据后才能写 `active` 或 `sent_or_activated`。

## 标签、视图和平台指针

| 类型 | 名称 / ID | 用途 | 最近更新 |
|---|---|---|---|
| 公司标签 | 待补 | `tag:<id>` / `crm_alias:<slug>`；未落地只写 `crm_grouping_pending` | 待补 |
| 联系人标签 | 待补 | `tag:<id>` / `crm_alias:<slug>`；未落地只写 `crm_grouping_pending` | 待补 |
| 目标视图 | 待补 | `view:<id>` / `list:<id>` / `crm_alias:<slug>`；不能写弹窗预检 | 待补 |
| 排除视图 | 待补 | `view:<id>` / `list:<id>` / `crm_alias:<slug>`；不能写弹窗预检 | 待补 |
| 来发信列表 | 待补 | 只写列表名/ID，不写联系人 | 待补 |
| 保存任务 | 待补 | `save_task:<id>`；只写客户本地可反查指针 | 待补 |
| 邮箱验证任务 | 待补 | `validation_task:<id>`；只写 CRM 单独验证后台任务指针 | 待补 |
| 普通群发任务 | 待补 | `mass_task:<id>`；用于发信复盘入口 | 待补 |
| 智能跟进计划 | 待补 | 待补 | 待补 |
| 报告/追踪指针 | 待补 | `report:<id>` / `tracks:<filter>` / `inbox:<search>` | 待补 |

平台指针只写客户本地可反查 ID 或脱敏筛选条件，不写真实联系人、邮箱、任务名、模板正文、私有标签名或账号 UID。`crm_grouping_pending` 只能用于保存已完成但标签/视图尚未真正应用的过渡状态；一旦当前状态写到 `crm_grouped` 或进入模板、计划、发送、复盘阶段，公司标签和联系人标签必须是 `tag:<id>` / `crm_alias:<slug>` 这类真实指针。若读取到 `creditCount`、余额、账号点数等字段，只能写 `present-redacted` 或区间估算，不能写具体账户值。

## AI 评分闸门

真实点击 `AI评分`、`开始评分` 或 `立即获取名单` 前，必须先把下表全部填为 `pass`，并运行 `python3 ops/laifaxin-ai-rating-readiness.py clients/<slug> --fail-if-not-ready`。任何一项是 `fail` / `待补` / 空值，本轮只能停在 `ai_rating_preflight` 或 `ai_rating_blocked_by_empty_product_profile`，不能写 `rating_task_created`、`scored` 或 `points_deducted`。

| 闸门 | 预期证据 | 实际证据 | 结果 |
|---|---|---|---|
| 产品上下文 | 当前客户产品/ICP 足以让 AI 评分判断买家匹配 | 待补 | pass / fail |
| 评分产品档案 | `profile:<id>` / `product_profile:<id>` 或已创建/已选择的客户本地评分产品档案指针 | 待补 | pass / fail |
| 评分范围 | 本页/前 N 条/已验证边界/标签/列表等明确范围 | 待补 | pass / fail |
| 公司上限 | 数字，且不超过本轮授权保存/评分范围 | 待补 | pass / fail |
| 跳过已评分 | 优先智能扫描或明确 skip_already_scored=true；若全面扫描需写理由 | 待补 | pass / fail |
| 点数上限 | 数字；按 AI 评分 1 公司 = 1 点估算，不超过预算 | 待补 | pass / fail |
| 停止条件 | 产品档案为空、点数异常、范围不符、登录/验证码、弹窗冲突等停机条件明确 | 待补 | pass / fail |
| tab 收口预案 | 提交后评分任务指针、任务列表/轮询入口和 keep=[] 收口字段已明确 | 待补 | pass / fail |

评分规则：AI 评分按公司扣点，当前规则为 `1 家公司 = 1 点`；能跳过已评分客户时默认优先智能扫描，避免重复扣点。`/api/profile/product-list` 为空、只看到空产品下拉或只有 AI 推演产品时，不得提交评分；AI 推演的 `inference-product-list` 不能替代 AI 评分的 `profile/product-list`。

## 停止条件

| 条件 | 阈值 / 说明 | 触发后状态 |
|---|---|---|
| 命中率过低 | 待补，例如连续低于 60% | `paused` 或 `needs-human` |
| 达到保存上限 | 待补 | `paused` |
| 达到发送上限 | 待补 | `paused` |
| 退信异常 | 待补 | `needs-human` |
| 出现正向回复 / 询盘 | 任一真实询盘 | `needs-human` |
| 登录/验证码/权限问题 | 任一出现 | `blocked` |
| 页面与 SOP 不一致 | 任一出现 | `needs-human` |
| 点数/费用异常 | 任一出现 | `needs-human` |

## 执行摘要

| 日期 | run id | 阶段 | 做了什么 | 聚合结果 | 下一步 |
|---|---|---|---|---|---|

## 状态收口规则

- `当前阶段 = template` / `plan` / `send` / `reply` / `review` 或 `当前状态 = done` 时，`campaign` 不能是 `-`。
- 如果 `campaign` 不是 `-`，对应产品索引的 `当前主 campaign` 必须等于本文件 `campaign`；不要让续跑入口和产品首页指向不同战役。
- `template` / `plan` / `send` / `reply` 阶段必须存在对应 `campaigns/<campaign>/segments.md` 和 `campaigns/<campaign>/copy.md`。
- `send` / `reply` 阶段必须存在对应 `campaigns/<campaign>/send-log.md`。
- `run_id 连贯性闸门` 中所有已产生证据的文件必须是 `pass`；否则不得进入 `save`、`send`、`reply` 或 `review`，也不得把平台聚合解释为当前 campaign 效果。
- `send` / `reply` / `review` 阶段必须在「当前指针」或「标签、视图和平台指针」里存在 `mass_task:<id>` 或 `sequence:<id>`；否则只能登记 `missing_task_pointer` / `triaged` 并等待补指针。
- 对应 `campaigns/<campaign>/review.md` 必须存在。
- `review.md` 的「是否已回填产品索引」必须是 `是`，否则不得把 `run-state.md` 标为结束态。
- 如果当前 campaign 的 `review.md` 已经「是否已回填产品索引 = 是」，本文件不能继续保持 `ready` / `running` 或 search / filter / save / template / plan / send / reply 阶段；必须收口到 `done` / `paused` / `needs-human` / `blocked` 并写清下一步。
- 如果当前 campaign 的 `send-log.md` 出现 `正向回复/询盘 > 0`，本文件不能继续保持 `ready` / `running` 或 search / filter / save / template / plan / send / reply 阶段；必须改为 `needs-human` 或收口状态，并写清人工跟进下一步。
- 如果 campaign 已结束但产品索引未回填，先补 `products/<product-id>/index.md` 的 campaign 索引、效果快照、收件箱/询盘反馈和下一步，再把状态改为 `done`。
- 如果产品总表或产品索引已把当前产品标为 `archived`，`run-state.md` 不能继续保持 `ready` / `running` / `paused`；必须先切换到新的产品键，或把 run-state 收口到 `blocked` / `needs-human` 并说明恢复前置条件。
- 如果 `run-state.md` 是 `ready` / `running`，对应产品生命周期只能是 `exploring` / `running`；若产品是 `candidate` / `paused` / `needs-human` / `done` / `archived`，必须先恢复产品状态或停止续跑。
- 如果 `clients/README.md` 把客户标为 `archived` / `done`，本文件不能是 `ready` / `running` / `paused`；如果客户标为 `paused`，本文件不能是 `running`。

## 今日账本指针

| 日期 | daily-log 行/摘要 | product index 摘要 | work-log 行/摘要 | send-log 行/摘要 | feedback ID | effect-diagnosis 摘要 |
|---|---|---|---|---|---|---|

## 恢复前置条件

如果当前状态是 `paused` / `needs-human` / `blocked`，必须至少写一条真实恢复前置条件，不能保留 `待补`、`待补。`、`TODO` 或只写标点；`下一步` 也必须写清楚谁处理什么。当前状态不是 `ready` 时，恢复前必须完成：

- 待补。

---

## laifaxin-outreach-e2e Skill State（schema-mapped · BLOCK-6 fix 2026-07-04 · BLOCK-22 消歧 round 3）

> **本 section 是 skill dot-path 权威源** · 每字段与 `references/schema/run-state.schema.json` 一一对应 · fresh AI 走 skill 各 Step 时**先写本 section · 再镜像到上方通用表**
>
> **BLOCK-22 双写规则**（2026-07-04 round 3）：
>
> | Skill 字段 | 通用表位置 | 镜像方向 |
> |---|---|---|
> | `account_pointers.uid` | 「当前指针·预期来发信用户 ID」line 30-31 | Skill Step 0 写完 skill section 后 · 立即镜像到通用表 |
> | `platform_pointers.sequence_id` | 「标签、视图和平台指针·智能跟进计划」 | Skill Step 6 · 双写 |
> | `platform_pointers.sequence_status` | 「当前指针·当前智能跟进计划」（例 `sequence:12345 · active`）| Skill Step 7 · 双写 |
> | `platform_pointers.save_task_ids` | 「当前指针·当前保存任务」 | Skill Step 4 · 双写 |
> | `platform_pointers.template_ids`（含 count） | 「标签、视图和平台指针·智能跟进计划·模板池 count」 | Skill Step 5 · 双写 |
> | `gates.blocker_verify_raw_path` | 「L3 提交/激活闸门·已批准模板 / 停止条件」 | Skill Step 7.5 · 双写 |
> | `activated_at` | 「当前指针·最近一次操作」（`YYYY-MM-DD HH:MM sequence activated seqId=X`）| Skill Step 7 · 双写 |
> | `decision_log[latest].bucket` | 「当前指针·当前状态 / 当前阶段」 | Skill Step 9 · 双写 |
>
> **run_id 连贯性闸门（line 55-64）**：每次 skill Step 完成后，`最近 run id` 字段必须**同步更新**为本轮 run_id · 否则闸门永久 fail · Step 3+ 拒执行。
>
> **通用「当前状态 / 当前阶段」镜像规则**：
> - Skill Step 0/1 done → 通用表 `当前阶段: intake` · `当前状态: ready`
> - Skill Step 3.5 done → 通用表 `当前阶段: save` · `当前状态: running`
> - Skill Step 7 sequence 激活 → 通用表 `当前阶段: send` · `当前状态: running`
> - Skill Step 9.5 Bucket E auto-pause → 通用表 `当前阶段: reply` · `当前状态: paused` + `恢复前置条件` 写清 pause_reason

### account_pointers · Step 0 落地

- `uid`: 待补（Step 0 bootstrap 拿）
- `sales_rep_name`: 待补（brief.md.sales_rep_name 镜像）
- `account_alias`: 待补

### platform_pointers · Step 3-9 陆续落地

**tag 命名统一 `<product_code>-<audience_id>-<YYYYMMDD>` 前缀 · sub-tag 加 `-<language>-` 中缀**

- `tag_names`: []（Step 3）
- `save_task_ids`: []（Step 4）
- `view_ids`: []（Step 4）
- `language_sub_tags`: []（Step 4.5 · 每 language 一条 `{language, sub_tag_name, sub_tag_id, contact_count, view_id?}`）
- `template_ids`: []（Step 5）
- `folder_id`: null（Step 5 foid）
- `sequence_id`: null（Step 6）
- `step_ids`: []（Step 6）
- `sequence_status`: `draft` / `active` / `paused`（Step 7）
- `activated_at`: null（Step 7 · ISO timestamp · T+24h/48h/72h 计时起点）
- `last_monitor_check`: null（Step 9.2 · execution-monitor 每次跑更新）
- `last_inbox_check`: null（Step 9.3 · inbox-check 每次跑更新）
- `reply_rate_R1`: null（Step 9.3 · R1 回复率 %）
- `bounce_rate`: null（Step 9.3 · %）
- `not_sent_ratio`: null（Step 9.2 · not_sent / total · % · **统一分母：active+finished+not_sent+paused**）
- `expected_finish_date`: null（Step 9.2 · 预计 finish 日期）
- `pause_reason`: null（Step 9.2/9.5 · `auto_pause_bounce_over_10` / `auto_pause_not_sent_over_20` / `manual` / `positive_reply_stop` / `tony_override`）

### gates · 硬闸门 artifact 指针

- `l3_gate_pass_count`: 待补（Step 7 · 例 `8/8`）
- `blocker_verify_raw_path`: null（Step 7.5 · path 到 `raw/<date>-blocker-verify.md` · Layer B JS pre-flight 读的 artifact）
- `precision_audit_raw_paths`: []（Step 3.5 · 每 audience 一条 path 到 `raw/<date>-precision-audit-*.md` · company-save JS pre-flight 读的 artifact）

### decision_log · Step 9.4/9.5 · analytics 决策记录

- []（每次 data-analysis-recipe 输出追加一条：`{timestamp, window, metrics_snapshot, bucket, action, codex_review_needed, raw_artifact_path}`）
- bucket enum: `A_escalate` / `B_hold` / `C_refine` / `D_rewrite_audience` / `E_immediate_pause`
