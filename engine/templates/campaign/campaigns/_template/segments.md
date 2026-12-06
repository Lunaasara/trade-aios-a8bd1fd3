---
doc_id: client-tpl-campaign-segments
title: 战役分段模板
description: 战役分段标准与排除条件
layer: client
page_type: template
status: stub
created: 2026-06-27
updated: 2026-06-29
sources: []
owner: 原维护者
---

# 战役分段

| segment | 公司标准 | 联系人标准 | 痛点假设 | 证据字段 | 排除条件 |
|---|---|---|---|---|---|

真实 campaign 进入 template / plan / send / reply 阶段前，至少要有一行真实 segment；不能只有表头。`segment` 是本 campaign 的稳定分组 ID，后续 `send-log.md` 的 `segment` 必须逐字引用这里已登记的值，不能临时另起分组名。
