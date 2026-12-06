---
doc_id: client-tpl-archive-readme
title: 客户项目归档目录说明
description: 存放已压缩的旧流水、旧实验、旧 campaign 明细和过期判断，避免客户项目主入口无限膨胀
layer: client
page_type: index
status: stub
created: 2026-06-28
updated: 2026-06-28
sources: []
owner: 原维护者
---

# 归档目录

本目录只放冷存材料：已压缩进产品索引、campaign review、effect-diagnosis 或全局 wiki 后，仍需保留但不应出现在默认续跑上下文里的旧明细。

## 可归档

| 内容 | 前置条件 |
|---|---|
| 旧 daily-log 明细 | 已压缩到产品索引或 campaign review |
| 旧 work-log 明细 | 已保留关键词、segment、保存数量和结论摘要 |
| 已关闭实验 | `effect-diagnosis.md` 已写结论 |
| 过期 campaign 明细 | campaign `review.md` 已完成，产品索引已回填 |
| 旧客户反馈处理过程 | `feedback.md` 已进入 verified / rejected / archived |

## 不可归档

- 当前 `run-state.md`。
- 当前活跃产品索引。
- 未完成的 feedback。
- 未复核的诊断。
- 含联系人、邮箱、电话、公司行、导出名单或未脱敏截图的材料。

## 使用规则

- 默认续跑不读 archive；只有复盘、争议、审计或查历史原因时才读。
- 归档前必须在原主文件留摘要和归档路径，并登记到 `archive/_index.md`。
- 归档不是删除。若要删除客户材料，必须由客户项目负责人确认。
