---
doc_id: client-tpl-campaign-review
title: 战役复盘模板
description: 战役结果、根因诊断与复盘
layer: client
page_type: template
status: stub
created: 2026-06-27
updated: 2026-06-29
sources: []
owner: 原维护者
---

# 战役复盘

## 结果

| 字段 | 内容 |
|---|---|
| 客户 slug | <client-slug> |
| 产品 ID | <product-id> |
| 全局产品键 | <client-slug>/<product-id> |
| 产品索引 | ../../products/<product-id>/index.md |
| campaign | 待补 |

| 指标 | 数值 | 口径 | 来源 |
|---|---|---|---|
| 保存公司数 | 待补 | - | `work-log.md` / `daily-log.md` |
| 保存联系人聚合数 | 待补 | - | `work-log.md` / `daily-log.md` |
| 发送量 | 待补 | - | `send-log.md` / `daily-log.md` |
| 送达率 | 待补 | - | `send-log.md` |
| 阅读率 | 待补 | - | `send-log.md` |
| 点击/下载 | 待补 | 数量或点击率 | `send-log.md` |
| 回复率 | 待补 | - | `send-log.md` |
| 正向回复/询盘率 | 待补 | - | `send-log.md` |
| 退信率 | 待补 | - | `send-log.md` |
| 观察窗口 | 待补 | 例如 3/7/14 天 | `daily-log.md` |

## 产品索引回填

| 项 | 内容 |
|---|---|
| 客户 slug | <client-slug> |
| 产品 ID | <product-id> |
| 全局产品键 | <client-slug>/<product-id> |
| 产品索引 | ../../products/<product-id>/index.md |
| 本轮新增客群 | 待补 |
| 本轮模板/计划 | 待补 |
| 本轮效果结论 | 待补 |
| 是否已回填产品索引 | 是 / 否 |

`是否已回填产品索引 = 是` 只在对应 `products/<product-id>/index.md` 的 `campaign 索引` 已有本 campaign 行、阶段已收口为 `review` / `done`、当前结论已经写成真实复盘结论，并且「效果快照」已有同 campaign 行时才能填写；否则必须保持 `否`，并先补产品索引。

真实 review 创建后，保存公司数、发送量、观察窗口、本轮新增客群、本轮模板/计划、本轮效果结论不能保留 `待补`。根因诊断至少要有一行真实结论和证据，不能整表都是模板占位。

一旦 `是否已回填产品索引 = 是`，对应 campaign 视为已收口；若 `run-state.md` 仍指向本 campaign，不得继续保持 `ready` / `running`，阶段不得停在 search / filter / save / template / plan / send / reply。

一旦 `是否已回填产品索引 = 是`，还必须在客户 `effect-diagnosis.md` 的「诊断总览」登记同一全局产品键和同一 campaign 的诊断行；否则后续无法按产品和 campaign 倒查根因。

复盘指标必须能反查到底层日志：`发送量` 必须等于 `send-log.md` 的发送聚合 `数量` 合计；`送达率` / `阅读率` / `退信率` / `回复率` / `正向回复/询盘率` 若填写百分比，必须分别按 `send-log.md` 的送达、阅读、退信、回复、正向回复/询盘聚合除以发送量计算；`点击/下载` 可填数量或百分比，数量必须等于 send-log 点击/下载合计，百分比按点击/下载除以发送量计算。若平台口径与本地 send-log 不一致，先补齐 send-log 或在根因诊断里记录差异来源，不能直接写一个无法对账的效果数字。

## 根因诊断

| 维度 | 结论 | 证据 | 下一步 |
|---|---|---|---|
| 产品/周期 | 待补 | 是否低频、高客单价、决策周期长 | 延长观察或换切角 |
| 客群/ICP | 待补 | 抽样命中率、客户反馈、AI 评分 | 改 ICP/segment |
| 关键词/搜索源 | 待补 | 搜词、种子、域名、排除词 | 换词或找相似 |
| 筛选/保存 | 待补 | 保存范围、标签、视图 | 补筛选或清理视图 |
| 模板/CTA | 待补 | 主题、正文、变量、阅读/回复差 | 改模板 |
| 发送/账号 | 待补 | 退信、送达、通道、发送窗口 | 查 `account-analysis.md` |
| 样本量/时间 | 待补 | 发送数、观察天数 | 继续观察或小批扩量 |

## 判断

- 哪个 segment 最好：
- 哪个话术最好：
- 最大问题：
- 最大不确定性：
- 下一轮调整：
- 是否更新 `effect-diagnosis.md`：

## 下一轮前评估

| 维度 | 本轮证据 | 结论 | 下一轮动作 |
|---|---|---|---|
| 搜客方式 | 待补 | 待补 | 继续 / 换方式 / 暂停 |
| 关键词/种子/域名 | 待补 | 待补 | 保留 / 替换 / 加排除词 |
| 客群准确度 | 待补 | 待补 | 扩量 / 重筛 / 换 segment |
| 模板角度 | 待补 | 待补 | 保留 / 换角度 / A-B |
| 发送与送达 | 待补 | 待补 | 继续 / 降速 / 查账号 |
| 阅读/点击 | 待补 | 待补 | 改主题 / 改资料 / 继续观察 |
| 回复/询盘 | 待补 | 待补 | 人工跟进 / 改 CTA / 暂停 |
| 样本量/观察窗口 | 待补 | 待补 | 继续观察 / 扩样本 / 不下结论 |

进入下一轮智能跟进计划前，必须完整填写本表 8 个维度。若本表仍是 `待补`，不得把 campaign 标为 `review` / `done`，也不得把产品索引写成“已复盘”。`本轮证据` 必须是强可追溯指针，例如同 campaign 的 `send-log.md` / `segments.md` / `copy.md` / `work-log.md`、`review:<id>`、`thread:<id>`、`list:<id>`、`view:<id>`、`inbox:<id>`、`run:<id>`、真实 URL 或客户目录内真实存在的 `.md`；不能只写“已检查”“效果还行”“客户反馈”“人工判断”这类自然语言。`campaign:<id>` 只能作为辅助锚点，不能单独证明具体维度；凡是 `campaign:`、`review:` 或 `campaigns/<id>/...` 证据，`<id>` 必须等于当前 campaign，旧 campaign 的 review 只能写进结论背景，不能当作本轮证据。`review:<当前 campaign>` 或 `campaigns/<当前 campaign>/review.md` 属于自引用，也不能证明本 review 自己的下一轮判断。证据还必须匹配维度：搜客和关键词看 `work-log.md` / `daily-log.md` / `plan.md`，客群准确度看 `segments.md` / ICP / list / view / 搜筛日志，模板角度看 `copy.md` / review，发送、阅读、回复、样本窗口看 `send-log.md` / review / inbox / thread / daily-log，不能八行全部挂同一个泛证据。

## 可回填全局知识

| 类型 | 发现 | 证据 | 适用范围 | 不适用范围 | 是否脱敏 | 复核人 | 回填位置 | 状态 |
|---|---|---|---|---|---|---|---|---|

类型可用：`行业洞察` / `买家角色洞察` / `邮件送达经验` / `可复用话术` / `可复用问题模式`。只有已脱敏、写清证据、适用范围、不适用范围并经复核的内容，才可以从 campaign review 回填全局；证据必须是结构化可追溯指针，并精确绑定当前 campaign，例如 `campaign:<campaign-id>`、`campaigns/<campaign-id>/send-log.md`、`[send-log](campaigns/<campaign-id>/send-log.md)` 或以当前 campaign ID 作为完整 token 的 review 指针，且每个 `campaign:<campaign-id>` 都必须存在于本客户 `campaigns/<campaign-id>/plan.md`，每个 `review:<campaign-id>` 都必须存在于本客户 `campaigns/<campaign-id>/review.md`，每个 `diagnosis:<来源诊断键>` 都必须存在于本客户 `effect-diagnosis.md` 的「诊断总览」，每个 `feedback:<feedback-id>` 都必须存在于本客户 `feedback.md` 的「反馈台账」。`campaign:` / `review:` / `feedback:` / `diagnosis:` 后面的 ID 必须是完整精确 token，不能追加 `.extra`、`/extra`、`:extra` 或其他后缀冒充真实记录。平台外部指针如 `thread:<id>` / `list:<id>` / `view:<id>` / `inbox:<id>` / `run:<id>` 必须写真正可反查的 ID；同一证据里每个外部平台指针都必须合格，不能用一个真实 ID 夹带空值、`todo`、`待补`、`unknown`、`placeholder`、`sample`、`test`、`demo`、这些占位词的后缀变体、尖括号占位、路径或上跳路径。URL 证据必须指向真实外部页面，不能用根域名、`localhost`、`127.0.0.1`、私网地址、`example.*` / `.example` / `test.*` / `.test` 示例或保留域，不能带 userinfo、`%40` 编码 @、方括号 IPv6 或反斜杠伪装，也不能用 `/todo`、`/unknown`、`/placeholder`、`/sample` 等占位首段路径及其子路径；同一证据里的每个 URL 都必须合格。不得写成“客户验证过”“campaign 2026-06-xx”这类自然语言，也不得用前缀相同、后缀追加或混入其他 campaign/review 指针的证据冒充。若证据写本地 `.md` 路径或 Markdown 链接，同一证据里的每个本地 `.md` 都必须真实存在，不能用一个合法指针夹带悬空路径、绝对路径、外部路径或上跳路径。回填位置只能是全局 `os/knowledge/`，或唯一的治理入口 `os/kernel/feedback-return.md`，不得把客户经验直接回填到检查脚本、隐私规则、执行 SOP 或其他规则/脚本。状态只用：`待评估` / `待回填` / `已回填` / `不回填`；状态为 `已回填` 时，目标文件必须已经存在，并记录本次回填的来源指针、目标位置、复核人和回读结果；未取得维护者收编回执的共享内容只能记「待回填」，不以本地写入代替共享收编。
