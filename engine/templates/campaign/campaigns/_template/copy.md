---
doc_id: client-tpl-campaign-copy
title: 战役文案模板
description: 战役邮件文案与语气
layer: client
page_type: template
status: stub
created: 2026-06-27
updated: 2026-06-29
sources: []
owner: 原维护者
---

# 拓客文案

## 语气

- 语言：
- 语气：
- 禁用词：
- 必须出现的信息：

## 模板池

| 轮次 | 模板 ID | 角度 | 目标角色 | 主要卖点 | 证据来源 | CTA | 状态 | 交付物/诱饵指针 |
|---|---|---|---|---|---|---|---|---|

每一轮可有多个模板随机发送，但同一轮模板必须服务同一个策略目标。角度可以不同，例如降本、交期、认证、替代供应商、目录/样品、区域合作、案例证明；不能为了“多角度”而写没有证据的卖点。证据来源必须是强可追溯指针，例如客户目录内真实 `.md`（`brief.md`、`products.md`、`raw/<file>.md`、PPT/产品目录提炼文件）、强 URL、或 `campaign:` / `review:` / `feedback:` / `diagnosis:` / `thread:` / `list:` / `view:` / `inbox:` 这类真实指针；不能只写“官网”“人工确认”“客户说过”这类无法倒查的自然语言。CTA 字段只写一个动作家族，例如“回复索取目录”或“回复确认是否需要样品”，不能同时要目录、报价、会议和样品。若 CTA 或正文承诺 catalog、brochure、report、checklist、spec、drawing、sample、mockup、video、目录、报告、清单、规格、图纸、样品、色卡等可交付诱饵，`交付物/诱饵指针` 必须指向已经准备好的强可追溯资产，例如客户目录内真实 `.md`、`deliverables/<file>.md`、`raw/<file>.md`、真实 URL、或已经在 `deliverables/README.md` / `raw/_index.md` / 产品索引 / campaign review 登记过的 `asset:` / `delivery:` 指针；不能只写“有资料”“客户会给”“待准备”。状态只用 `draft` / `testing` / `ready` / `active`；`send-log.md` 只能引用 `ready` 或 `active` 的模板，不能把草稿当成已发送实验。

## tpl-r1-a

Subject:

Body:

```text
待补
```

## tpl-r2-a

Subject:

Body:

```text
待补
```

## tpl-r3-a

Subject:

Body:

```text
待补
```

## 后续轮次

默认智能跟进计划按 8-12 轮准备。R4 后每轮间隔通常为 30 天，可继续添加 `R4`-`R12` 模板块；每轮至少写清模板 ID、角度、CTA、证据来源和需要交付的诱饵指针。每个模板池里的 `模板 ID` 都必须在本文有同名二级标题，例如 `## tpl-r1-a`，标题下写 `Subject:` 和正文。Subject 和正文必须是可直接进入发送池的真实文案，不能使用 `test` / `sample` / `demo` / `TODO` / `placeholder` / `待补` 这类占位词，也不能只写一个短词或空泛一句话；正文还必须落到模板池声明的角度、目标角色、主要卖点或 CTA 上，避免写成字数够但与本轮策略无关的通用套话。正文只允许一个 CTA 动作家族，不能在同一封里同时要求 catalog、quote、meeting、sample、demo、report/spec 等多个动作。真实发送正文不能残留 `{first_name}`、`[company]`、`<contact>` 这类手写变量，也不能夹带中文对照、策略意图、风险提示、请替换、do not send 等内部备注；变量必须在来发信编辑器里用系统变量重新插入。群发模板正文默认保持干净：不直接放 URL、Markdown/HTML 链接、图片、附件名、见附件、重免责声明、退订文案或社媒链接；确需链接/附件时先走人工批准并在 plan/review 记录原因，不默认进入发送池。若只先跑 3-4 轮，必须在 `plan.md` 写明扩展条件。

## 变量

| 变量 | 说明 | 示例 |
|---|---|---|
| `{first_name}` | 名 | Jane |
| `{company}` | 公司 | ACME |
| `{reason}` | 个性化切入点 | saw your new distributor page |

真实 campaign 进入 template / send / reply 阶段前，本文不能保留 `待补`；模板池每个模板 ID 都必须有同名正文块，且有非占位 subject、达到可发送密度、能对应模板池策略锚点、无未渲染变量、无内部备注污染、无默认送达风险项的正文；凡承诺资料、报告、图纸、清单、目录、样品或视频，必须有可交付资产指针。
