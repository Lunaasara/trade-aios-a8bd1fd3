---
doc_id: client-tpl-campaign-ai-rating-execution-packet
title: AI 评分执行包模板
description: 记录 AI 评分点击前必须补齐的产品画像、评分范围、公司上限、点数上限和收口证据
layer: client
page_type: template
status: stub
created: 2026-07-03
updated: 2026-07-03
sources: [raw/user_inputs/2026-07-01-full-outreach-json-log-review-goal.md]
owner: 原维护者
---

# AI 评分执行包

本文件只做 AI 评分点击前准备，不代表已授权点击。补齐后仍必须运行：

```bash
python3 ops/laifaxin-ai-rating-readiness.py clients/<slug> --fail-if-not-ready
```

返回 0 前，不得点击 `AI评分`、`开始评分` 或 `立即获取名单`。

## 当前状态

| 字段 | 内容 |
|---|---|
| run id | 待补 |
| campaign | 待补 |
| 产品 ID | prod-a |
| 全局产品键 | client-a/prod-a |
| 当前 readiness | ready_actions=[] |
| 当前授权等级 | 待补 |
| 当前阻断 | 待补 |
| 当前可用产品证据 | 待补 |
| 当前不可用证据 | 评分产品档案、评分范围、公司上限、skip 已评分模式、评分点数上限、评分停止条件、提交后任务指针和轮询计划 |

## AI 评分总闸门填充表

| 闸门 | 需要填写的真实证据 | 当前值 | 结果 |
|---|---|---|---|
| 产品上下文 | 当前客户产品/ICP 足以让 AI 评分判断买家匹配 | 待补 | pass / fail |
| 评分产品档案 | `profile:<id>` / `product_profile:<id>` 或客户本地评分产品档案创建证据 | 待补 | pass / fail |
| 评分范围 | 本页、前 N 条、已验证边界、标签、视图、列表或保存任务范围 | 待补 | pass / fail |
| 公司上限 | 数字，且不超过本轮授权保存/评分范围 | 待补 | pass / fail |
| 跳过已评分 | 默认 `skip_already_scored=true` / 智能扫描；全面扫描需写理由 | 待补 | pass / fail |
| 点数上限 | 数字；AI 评分按 1 公司 = 1 点估算，不超过预算 | 待补 | pass / fail |
| 停止条件 | 产品档案为空、点数异常、范围不符、登录/验证码、弹窗冲突等 | 待补 | pass / fail |
| tab 收口预案 | 提交后记录 `rating_task:<id>`、任务列表/轮询入口和 `keep=[]` | 待补 | pass / fail |

## 动作级执行包

| 动作 | 当前可点击 | 点击前还缺什么 | 成功后必须写入 |
|---|---|---|---|
| ai_rating_submit | 否 | AI 评分总闸门全部 pass；产品档案非空；评分范围、公司上限、skip 模式和点数上限明确 | `rating_task:<id>`、提交 endpoint、request/response shape、success response、任务列表或轮询入口 |

## 填写规范

- 只记录平台指针、聚合数、字段名和本地批准记录，不写公司行、联系人、邮箱、电话、账号余额或 UID。
- AI 评分点数规则为 `1 公司 = 1 点`；能跳过已评分时默认优先智能扫描，避免重复扣点。
- `profile/product-list total=0`、空产品下拉、可见弹窗或评分资源加载，都不能替代评分产品档案。
- `评分范围` 必须和当前搜索边界、保存任务、标签、视图或列表绑定；不能写无边界的 `all`。
- 点击后只有捕获 submit endpoint、成功响应和 `rating_task:<id>` 或等价客户本地指针，才能把状态升级为 `rating_task_created`。
- 补齐本文件后，同步回写 `run-state.md` 的 `AI 评分闸门`、`work-log.md` 的 `AI 评分闸门记录`、`daily-log.md` 的 JSON 和任务指针日账。

## 下一步

1. 在来发信内创建或选择本产品评分产品档案，记录为 `profile:<id>` / `product_profile:<id>` 或客户本地证据。
2. 明确评分范围，例如前 N 公司、目标标签、目标视图或保存任务范围。
3. 明确公司上限、`skip_already_scored=true` / 智能扫描模式、点数上限和停止条件。
4. 再运行 `python3 ops/laifaxin-ai-rating-readiness.py clients/<slug> --format markdown`。
5. 只有 readiness 返回 `ai_rating_submit` 可点击后，才打开浏览器执行评分提交。
