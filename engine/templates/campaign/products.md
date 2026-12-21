---
doc_id: client-tpl-products
title: 客户产品线模板
description: 登记一个客户的多条产品线，及各自的目标市场、卖点和对应 ICP
layer: client
page_type: template
status: stub
created: 2026-06-27
updated: 2026-06-29
sources: []
owner: 原维护者
---

# 产品线

> 一个客户可能有多条产品线，目标市场、买家角色、话术常常不同。**仍只开一个客户目录**（同一付款方、同一批发送账号、同一个去重池、同一套合规约束），用本文件按产品线拆维度，不要给同一客户开多个 `<当前业务部目录>/campaigns/<slug>/`。

## ID 关系

`客户 slug` 是客户项目 ID，也是目录名；`产品 ID` 是该客户目录内的子 ID。两者组合才是全局唯一产品键：

```text
<client-slug>/<product-id>
```

查询关系：

1. 先用客户 ID 找客户目录：`<当前业务部目录>/campaigns/<client-slug>/`。
2. 再读产品总表：`<当前业务部目录>/campaigns/<client-slug>/products.md`。
3. 从产品总表找到产品 ID 和产品索引路径：`products/<product-id>/index.md`。
4. 进入单产品索引看已开发客群、campaign、模板计划、效果和下一步。

产品 ID 只要求在同一客户目录内唯一；不同客户可以都叫 `prod-led`，但引用时必须带客户 slug，避免跨客户串线。同一客户的 `products.md` 里不得重复登记同一个产品 ID 或同一个全局产品键；一个产品只能有一个产品索引入口。

## 放置边界

客户相关产品资料和日志都留在 `<当前业务部目录>/campaigns/<client-slug>/` 内，但职责不同：

| 层级 | 文件 | 放什么 | 不放什么 |
|---|---|---|---|
| 客户级产品总表 | `products.md` | 产品 ID、全局产品键、目标市场、ICP 指针、产品索引路径、状态 | 详细流水、联系人、发送明细 |
| 产品级索引 | `products/<product-id>/index.md` | 已开发客群、campaign 汇总、模板计划、效果快照、收件箱反馈指针、下一步 | 每日流水、联系人原文、完整邮件线程 |
| 客户级流水 | `daily-log.md` / `work-log.md` | 每天做了什么、搜筛存、模板计划、发送聚合、异常；每行带产品 ID | 产品长期结论、跨客户规则 |
| 战役明细 | `campaigns/<campaign>/` | 本轮 plan、segments、copy、send-log、review | 其他产品或其他客户的实验 |
| 效果诊断 | `effect-diagnosis.md` | 效果不好时的根因、证据、样本量、改进实验 | 未经证据支持的全局判断 |

原则：`products.md` 负责“有哪些产品”，单产品索引负责“这个产品现在做得怎么样”，日志负责“当时具体做了什么”。任何客户私有产品事实默认不进全局 `os/knowledge/`；只有脱敏、复核、证明跨客户可复用后，才升为全局规律。

不要把单产品索引当成流水账或资料仓库：它只保留能指导下一次开发的摘要、指标、判断和反查路径。官网截图、客户原始产品资料、完整邮件线程、联系人明细和导出名单不进入产品索引；能入库的原始材料放 `raw/`，联系人和名单按隐私规则留在平台或受控位置。

## 产品线清单

| 客户 slug | 产品 ID | 全局产品键 | 名称 | 目标市场 | 核心卖点 | 对应 ICP | 产品索引 | 状态 |
|---|---|---|---|---|---|---|---|---|
| `<client-slug>` | `<product-id>` | `<client-slug>/<product-id>` | 待补 | 待补 | 待补 | `icp/icp.md` 的 A 段 / `icp/icp-<product-id>.md` | `products/<product-id>/index.md` | exploring |

> 产品 ID 用 `prod-` 开头的短 slug（如 `prod-led`、`prod-cnc`）。战役和名单引用时优先写全局产品键 `<client-slug>/<product-id>`；客户目录内部表格可简写产品 ID。
> 同一客户内产品 ID 和全局产品键都必须唯一；发现产品拆分或合并时，更新原行和产品索引，不要新增一条同 ID 的第二入口。
> 状态只允许：`candidate` / `exploring` / `running` / `paused` / `needs-human` / `done` / `archived`。

## 单产品索引

每个正在开发的产品都要有一个产品索引；仅在 `products.md` 里登记、还没有实际开发动作的备选产品，可以先不建完整索引。

```text
<当前业务部目录>/campaigns/<client-slug>/products/<product-id>/index.md
```

创建方式：复制 `products/_template/index.md`，把产品 ID、ICP、campaign、标签/视图、模板/计划、发送效果、收件箱反馈和下一步填进去。

这个索引是产品级汇总页，不替代 `daily-log.md`、`work-log.md`、campaign `send-log.md` 和 `review.md`。它用来回答：

- 这个产品主动开发过哪些客户群体？
- 用过哪些关键词、种子、标签和视图？
- 创建过哪些模板和智能跟进计划？
- 发了多少、送达/阅读/回复/询盘怎么样？
- 来发信收件箱里有哪些聚合反馈或 thread 指针？
- 效果不好时，是产品周期、客群、关键词、模板、发送、账号还是样本量问题？

任一 campaign 已经开始搜客、保存、建模板、发送或复盘后，必须回填到对应产品索引；未回填时，本产品状态不得标为 `done`，下一次续跑必须先补索引再扩新客群。

## 产品线与战役的对应

- 每个战役 `campaigns/<YYYY-MM-slug>/plan.md` 必须写明 `产品` 字段，指向上表某个产品 ID。
- 战役命名建议带产品：`2026-07-led-us-distributors`。
- 每个 campaign 必须回填到对应产品索引的 `campaign 索引` 表。

## ICP 怎么放

- **产品间 ICP 差异小**：共用一份 `icp/icp.md`，在「买家角色」表按产品分行即可。
- **产品间 ICP 差异大**（不同行业/市场/角色）：每个产品单独建 `icp/icp-<产品ID>.md`，本表「对应 ICP」列指过去。

## 去重与账号（跨产品共享，务必统一）

- 去重池是**客户级**：同一联系人不要因为分属两个产品被重复触达，名单去重在客户层做，不按产品各做各的。
- 发送账号、域名、点数额度是客户级资源，跨产品统一调度，记录在 `work-log.md`。
