---
doc_id: client-tpl-campaign-plan
title: 战役计划模板
description: 单轮拓客战役的目标与计划
layer: client
page_type: template
status: stub
created: 2026-06-27
updated: 2026-07-03
sources: [raw/user_inputs/2026-07-01-full-outreach-json-log-review-goal.md, raw/research/2026-07-01-laifaxin-marketing-tasks-tracks-current-iab-diagnosis.md, raw/research/2026-07-02-laifaxin-mass-send-sequence-preflight-current-chrome-iab.md, raw/research/2026-07-02-laifaxin-mails-list-classification-folder-fresh-tab-iab-1624.md]
owner: 原维护者
---

# 战役计划

## 基本信息

| 项 | 内容 |
|---|---|
| 战役名称 | 待补 |
| 客户 slug | <client-slug> |
| 产品 ID | <product-id> |
| 全局产品键 | <client-slug>/<product-id> |
| 产品索引 | ../../products/<product-id>/index.md |
| campaign | 待补 |
| 产品/产品线 | 待补（单产品客户填主产品） |
| 时间 | 待补 |
| 目标市场 | 待补 |
| 目标角色 | 待补 |
| 名单规模 | 待补 |
| 成功口径 | 待补 |

真实 campaign 创建后，目标市场、目标角色、名单规模、成功口径必须填写，不能保留 `待补`。否则后续 send-log 和 review 虽有路径锚点，也无法判断本轮是否跑偏。

## 平台指针和复盘前置

| 项 | 内容 |
|---|---|
| run id | 待补 |
| 保存任务/列表指针 | 待补 |
| 标签/视图指针 | 待补 |
| 普通群发任务指针 | 待补 |
| 智能跟进计划指针 | 待补 |
| 报告/追踪/收件箱指针 | 待补 |
| 发信记录路径 | `send-log.md` |
| L3 执行包 | `l3-execution-packet.md` |
| AI 评分执行包 | `ai-rating-execution-packet.md` |
| 复盘记录路径 | `review.md` |
| 效果诊断路径 | `../../effect-diagnosis.md` |
| 缺指针处理 | `missing_task_pointer` |
| 浏览器面 | 待补 |
| 最近 tab 收口 | 待补 |

本节用于让后续 skill 能从计划页倒查实际任务。普通群发必须写 `mass_task:<id>`，智能跟进必须写 `sequence:<id>`；两者至少有一个后，才能把平台追踪、收件箱和报告聚合解释为本 campaign 的效果。报告/追踪/收件箱指针可写 `report:<id>`、`tracks:<filter>`、`inbox:<search>`，但它们只能作为补充证据，不能替代发送任务/计划指针。若缺少 `mass_task:<id>` 和 `sequence:<id>`，复盘只能进入 `missing_task_pointer` / `triaged`，不能判断阅读率、CTA、客群、时间、回复、退信或风险根因。

`浏览器面` 写最后一次执行或复核的实际入口：`codex_in_app_browser` / `chrome` / `chrome_fallback`。`最近 tab 收口` 写 `fresh_tab_finalized`、`anchor_tab_finalized` 或 `pending_cleanup`；若为 `pending_cleanup`，不得继续提交、激活或诊断。

`run id` 必须与 `../../run-state.md`、`../../work-log.md`、`send-log.md` 和 JSON 证据账本中的同一轮操作一致。若计划页还未建立平台任务指针，本页仍要先写同一个 run id；后续保存、发信、智能跟进和复盘都沿用它，不能为每个页面刷新临时新造 run id。

## 目标

- 业务目标：
- 学习目标：
- 不做什么：
- AI 评分不做什么：未创建或选择评分产品档案、评分范围、公司上限、skip 已评分模式、点数上限和收口计划前，不点击 `AI评分`、`开始评分` 或 `立即获取名单`。

## 轮次和智能跟进计划

| 项 | 内容 |
|---|---|
| 计划名/ID | 待补 |
| 总轮次 | 8-12 轮 / 其他需写原因 |
| 默认间隔 | Day 1 / 7 / 15 / 30，后续每 30 天 |
| 每轮模板数 | 待补 |
| 每轮前是否必须复盘 | 是 |
| 暂停条件 | 待补 |
| 继续条件 | 待补 |

智能跟进计划每轮可以挂多个模板随机发送，但每轮必须有明确策略目标和角度。进入下一轮前，先看上一轮发送、阅读、点击/下载、回复、询盘、退信、未发送原因、客群命中率和模板表现；未复盘不得盲目继续。

## 每轮策略表

| 轮次 | 间隔 | 策略目标 | 模板数量 | 角度池 | 继续/暂停判据 |
|---|---|---|---|---|---|
| R1 | Day 1 | 建立相关性 | 待补 | 待补 | 待补 |
| R2 | Day 7 | 补充价值 | 待补 | 待补 | 待补 |
| R3 | Day 15 | 信任/证据 | 待补 | 待补 | 待补 |
| R4 | Day 30 | 换角度触达 | 待补 | 待补 | 待补 |

## 分段

| segment | 规则 | 预期痛点 | 主话术 |
|---|---|---|---|

## 节奏

| 触达 | 时间 | 目的 | 素材 |
|---|---|---|---|
| R1 / Email 1 | Day 1 | 建立相关性 | `copy.md` |
| R2 / Follow-up 1 | Day 7 | 补充价值 | `copy.md` |
| R3 / Follow-up 2 | Day 15 | 信任/证据 | `copy.md` |
| R4 / Follow-up 3 | Day 30 | 换角度触达 | `copy.md` |

R4 之后默认每 30 天一轮。若实际计划使用更密或更疏的节奏，必须在「轮次和智能跟进计划」写原因，并在每轮前评估里记录继续依据。
「每轮策略表」里的 `间隔` 字段默认按 `Day 1` / `Day 7` / `Day 15` / `Day 30` 填写；R5 起可写 `Day 60` / `Day 90`，或写 `每30天`。默认节奏被改动时，必须先人工确认并记录原因。
