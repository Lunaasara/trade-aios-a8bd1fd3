---
doc_id: client-tpl-readme
title: 客户项目模板说明
description: 如何复制本模板开新客户项目
layer: client
page_type: index
status: draft
created: 2026-06-27
updated: 2026-06-29
sources: []
owner: 原维护者
---

# 客户拓客项目模板

复制本目录为 `<当前业务部目录>/campaigns/<client-slug>/`，一个开发项目一个目录。客户 slug 必须是 kebab-case，只用英文小写、数字和 `-`，例如 `acme-tools`。客户目录内只放该客户相关材料、研究、名单规则、战役和交付物；真实联系人和名单实体只留在来发信平台。

## 目录职责

| 路径 | 用途 |
|---|---|
| `brief.md` | 客户背景、产品、目标市场、约束 |
| `products.md` | 客户产品线总表，每个产品指向自己的产品索引 |
| `products/<product-id>/index.md` | 单产品开发索引：客群、campaign、模板计划、效果和询盘反馈 |
| `raw/` | 客户原始材料，只增不改 |
| `research/` | 针对该客户的市场、行业、竞品、目标公司研究 |
| `icp/` | 该客户的 ICP、排除条件、买家角色 |
| `prospect_lists/` | 潜客名单规则、筛选口径、来源记录和来发信列表指针，不放联系人实体 |
| `campaigns/` | 每一轮拓客战役 |
| `deliverables/` | 给客户看的交付物 |
| `work-log.md` | 来发信搜索、筛选、保存、异常和 AI 操作日志 |
| `memory.md` | 当前项目临时记忆和下一次继续时的上下文 |
| `run-state.md` | 无人值守续跑状态、授权范围、下一步和停止条件 |
| `daily-log.md` | 按日记录关键词、模板、计划、发送量、用户 ID 和下一步 |
| `feedback.md` | 客户/运营/销售/负责人修正意见和改进闭环 |
| `effect-diagnosis.md` | 效果不好时按产品、客群、关键词、模板、发送、账号、周期拆因 |
| `log.md` | 客户项目时间线 |
| `archive/` | 已压缩旧流水、旧实验和旧 campaign 明细，默认续跑不读 |

## 客户内放置边界

客户相关的产品信息和操作日志都放在这个客户目录内，但按粒度分层，不混成一个大文件：

| 内容 | 放置位置 | 说明 |
|---|---|---|
| 客户级背景和约束 | `brief.md` | 公司、主营、禁用说法、目标市场和约束 |
| 产品总表 | `products.md` | 一客户多产品时的主索引，登记产品 ID、全局产品键和产品索引路径 |
| 单产品长期状态 | `products/<product-id>/index.md` | 汇总该产品已开发客群、campaign、模板计划、效果、询盘反馈和下一步 |
| 客户级日常流水 | `daily-log.md` / `work-log.md` | 每行必须带客户 slug、产品 ID 和全局产品键，便于按产品倒查 |
| campaign 明细 | `campaigns/<campaign>/` | 单轮战役的计划、segment、文案、发送记录和复盘 |
| 效果根因 | `effect-diagnosis.md` | 跨 campaign 诊断产品、客群、关键词、模板、发送、账号和样本量问题 |
| 客户反馈 | `feedback.md` | 客户、运营、销售、负责人对产品/客群/话术/账号的修正意见 |
| 对外交付 | `deliverables/` | 给客户看的内容，不放内部判断和未确认假设 |
| 旧流水 | `archive/` | 已压缩后的冷存材料，默认续跑不读 |

裁决：客户相关的产品信息和操作日志都属于这个客户目录，但不能堆到同一个文件里。`products.md` 管“有哪些产品”，`products/<product-id>/index.md` 管“这个产品的长期摘要和指针”，`daily-log.md` / `work-log.md` 管“当天和当次发生了什么”，campaign 目录管“单轮实验细节”，`effect-diagnosis.md` 管“效果差时的根因判断”。

产品索引和日志互为锚点：产品索引用来快速判断下一步，日志和 campaign 用来证明当时做过什么。不能只写产品索引不留操作证据，也不能只写流水不把关键结论回填到产品索引。

查某个产品时，先走 `products.md` 找 `products/<product-id>/index.md`；查原因时，再从产品索引回到 `daily-log.md`、`work-log.md`、campaign `send-log.md` / `review.md` 和 `effect-diagnosis.md`。不要把客户产品页放到全局 `os/knowledge/`，也不要为同一客户的不同产品另开客户目录。

真实 campaign 目录必须命名为 `YYYY-MM-slug`，例如 `2026-07-led-us-distributors`；每个真实 campaign 目录必须有 `plan.md`，否则发送记录和复盘没有计划锚点。

## 使用规则

- 开工先读 `<当前业务部目录>/流程卡.md` 与 `os/memory/profile.md`，必跑 `python3 os/bin/kb_lookup.py --unit <业务部代号> "<场景词>" --layer all -n 5`（替换为本轮真实场景词）；命中 `os/kernel/routing.md` 上专家触发总表即走 `shang-zhuanjia`。
- 客户分级固定为价值 `A/B/C/D` ＋ 温度 `T1–T5` 两字段，不使用匹配分、实验 A/B 或权限类别替代。
- 本壳没有来源的自动评分检查器、schema 或回填检查脚本；各表须逐项核对证据，实际动作按 `os/skills/ft-sales-router/SKILL.md` 与 `os/kernel/send-gate.md` 执行。
- 全局知识回填先按 `os/skills/knowledge-distillation/SKILL.md` 复核；共享规则变更走 `os/kernel/feedback-return.md` 留草稿，维护者收编回执到手才标共享已回填。

- 复制模板后，真实客户目录内的 `doc_id` 不能继续使用 `client-tpl-*`；必须改成带客户 slug 的唯一 ID。
- 复制模板后，必须替换所有 `<client-slug>`、`<client-slug>/<product-id>`、`<client-slug>`、`<product-id>`、`<campaign>` 等占位符。
- 不同客户材料不要互相复制，除非已经脱敏并沉淀到全局 `os/knowledge/`。
- 客户隐私、名单实体、邮箱、联系方式不落本库；本目录只写规则、聚合数量和来发信列表名/ID 指针。
- 可复用的方法、模板、行业规律，提炼后回填到全局 `os/knowledge/`。
- 每次执行前先确认当前客户目录，避免把 A 客户的资料、名单或话术写进 B 客户。
- 客户只给官网或产品名时，先做官网摄入，把网页内容存入 `raw/`，再提炼 `brief.md` 和 ICP。
- 要一句话继续开发客户时，必须先维护 `run-state.md`；AI 只按其中授权范围执行，不按聊天记忆盲跑。
- 多人协作时，先看 `run-state.md` 的协作锁和 `daily-log.md` 的今日记录，避免两个人同时保存或发送。
- 客户或运营提出修正意见时，必须写入 `feedback.md`，再决定是否改 ICP、模板、计划或全局知识库。
- 每个正在开发的产品必须有 `products/<product-id>/index.md`，否则后续无法按产品倒查客群、模板、发送和效果。
- 旧流水和已关闭实验先压缩到产品索引、campaign review 或 effect-diagnosis，再移入 `archive/`；不要让默认续跑上下文无限变长。
