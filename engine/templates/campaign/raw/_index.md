---
doc_id: client-tpl-raw-index
title: 客户 raw 索引模板
description: 客户原始材料登记表
layer: client
page_type: index
status: stub
created: 2026-06-27
updated: 2026-06-29
sources: []
owner: 原维护者
---

# raw 索引

客户原始材料，只增不改。

「被引用」只能填本客户目录内路径，例如本客户 brief、products、effect-diagnosis 等文件。不要直接指向其他客户目录或全局 `os/knowledge/` / `os/kernel/` / `os/skills/`；可复用规律先在客户内脱敏、复核，再按回填流程进入全局。

审计列必填：文件、类型、原件位置、来源URL/来源指针、说明、被引用、录入人。客户官网/网页必须写真 URL，且必须是可复核的具体页面，不能写根域、示例域或保留域、localhost、`.local`、私网/链路本地/CGNAT 地址、`/todo`、`/unknown`、`/placeholder` 等占位路径；PPT/PDF/产品目录等离线原件写 `网盘:`、`来发信:`、`客户提供:` 或 `本机外部路径:` 指针。不能写空、`待补`、`-` 或只写“见附件”。

| 日期 | 文件 | 类型 | 原件位置(指针) | 来源URL/来源指针 | 说明 | 被引用 | 录入人 |
|---|---|---|---|---|---|---|---|
