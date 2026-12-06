---
doc_id: client-tpl-brief
title: 客户 Brief 模板
description: 记录客户基本信息、产品、卖点、市场和禁用说法 · 兼客户 config（供 laifaxin-outreach-e2e skill 直接消费）
layer: client
page_type: template
status: stub
created: 2026-06-27
updated: 2026-07-04
sources: []
owner: 原维护者

# === client-config (per skills/laifaxin-outreach-e2e/references/schema/client-config.schema.json) ===
# 复制本模板后填入所有 12 字段；laifaxin-outreach-e2e skill 会直接 read frontmatter 消费。
client_slug: ""              # kebab-case unique，例 zj-pawbag-packaging
product:
  name: ""                   # 例 Custom pet food packaging bags
  category: ""               # 例 pet-food-packaging（用于 wiki 查找 + 9-lens 实例化）
  product_code: ""           # 3-12 char kebab-case，例 pet-food / boat / ham-radio / sushi-gear / pfbag。DEFINE HERE，别拖到 Step 3；一旦定死不改。pattern `^[a-z][a-z0-9]*(-[a-z0-9]+)*$`
  primary_language: en       # en/zh/ja/fr/de/ru/es/ar/ko —— 买家侧主导语言（决定 DESC_FIELD_CANDIDATES 首字段）
sales_rep_name: ""           # 单西方 first name，例 示例称呼 / 示例称呼。签名注入源；禁硬编码 原维护者/示例称呼
target_market: []            # ["EU","US","AU-NZ"] 从 enum: EU/US/AU-NZ/SEA/JP/CN/LATAM/MENA
target_roles: []             # ["distributor","retailer","rental"] 从 enum: importer/distributor/wholesaler/retailer/rental/OEM_brand/private_label/potential_cross_category_user
product_truth:
  moq: 0
  sample_lead_days: 0
  mass_lead_days: 0
  payment_terms: ""          # 例 "30/70 T/T"
  fob_port: ""               # 例 "Ningbo"
  certifications: []         # 例 ["FDA 21 CFR 177","EU Reg 10/2011","BPA-free"]
  differentiators: []        # 例 ["1-8 color flexo","recyclable BOPP"]
uid: ""                      # laifaxin 账号 uid：Step 0 bootstrap 后填
excluded_countries: ["CN","HK","MO","TW","IN","PK","BD"]   # MVP default 排除 · 客户可指定覆盖（若明确要打 CN 则清空）· Step 3.5 Layer A Bash 前置检查依赖
primary_language_pool: ["en"]  # Step 4.5 sub-tag 优先入选语言 · 即使分布不在 top 也保留 · 数组内 language 需与 country-language-map.json enum 对齐
boundary_threshold_override: null  # Step 3.5 命中率 threshold override（默认 70% · 见 precision-audit-config.boundary_threshold）· 特殊品类可临时提到 75/80 或降到 60
sequence_cadence_tier: MVP   # MVP / Standard / Extended · 完全新客户 = MVP
sequence_timezone: London    # UTC/London/NewYork/LosAngeles/Sydney/Tokyo/Shanghai
sender_company_address: ""   # CAN-SPAM 邮件底部地址；由 原维护者 在平台 profile 里配。**Step 7.5 B1 blocker verify 会用**：未填 → Step 1 Gate 停等 原维护者（不是 Step 7.5 才发现）
sender_email: ""             # 已 SPF/DKIM 完配的发件邮箱。**Step 7.5 B1/B2 blocker + Step 5 签名域**：未填 → Step 1 Gate 停
# audience_config 稍后 Step 2 生成完 audience 后回填这里的数组
# ═══ Gate: 12 项 required 全非空才能进 Step 2（口径 = client-config.schema.json required = SKILL Step 1 Gate 表） ═══
# client_slug · product{name,category,product_code,primary_language} · sales_rep_name · target_market · product_truth · uid · excluded_countries · primary_language_pool · sequence_cadence_tier · sequence_timezone · sender_company_address · sender_email
---

# 客户 Brief

## 基本信息

> frontmatter 里的 client-config 字段是**权威源**（供 skill 消费）；下表是**人可读镜像**。两者必须一致，冲突以 frontmatter 为准。

| 项 | 内容 |
|---|---|
| 客户名称 | 待补 |
| 客户 slug | 待补（同 frontmatter.client_slug） |
| 行业 | 待补 |
| 产品或服务 | 待补（同 frontmatter.product.name；多产品线见 `products.md`） |
| 产品短码（product_code） | 待补（同 frontmatter.product.product_code · 3-5 char kebab-case） |
| 产品品类（category） | 待补（同 frontmatter.product.category） |
| 买家主导语言 | 待补（同 frontmatter.product.primary_language） |
| Sales rep 签名名 | 待补（同 frontmatter.sales_rep_name · 单西方 first name） |
| 产品总表 | `products.md` |
| 官网 | 待补 |
| 官网原始材料 | 待补 |
| 目标市场 | 待补（同 frontmatter.target_market） |
| 排除国家 | 待补（同 frontmatter.excluded_countries · MVP 默认 CN/HK/MO/TW/IN/PK/BD） |
| 优先语言池 | 待补（同 frontmatter.primary_language_pool · 默认 `["en"]`） |
| Sequence 档 | 待补（同 frontmatter.sequence_cadence_tier · 默认 MVP） |
| Sequence 时区 | 待补（同 frontmatter.sequence_timezone） |
| 项目负责人 | 待补 |
| 开始日期 | 待补 |

## 拓客目标

- 目标客户类型：
- 目标国家或地区：
- 目标岗位：
- 希望获得的结果：
- 不希望触达的人群：

## 客户卖点

| 卖点 | 证据 | 可用于话术 |
|---|---|---|
| 待补 | 待补 | 是 / 否 |

## 客户材料提炼

| 维度 | 提炼结果 | 证据/来源 | 用途 |
|---|---|---|---|
| 公司可信度 | 待补 | 官网/PPT/目录/raw | 信任角度 |
| 产品线和型号 | 待补 | 官网/PPT/目录/raw | `products.md` |
| 核心规格/参数 | 待补 | 产品目录/raw | 搜索词和筛选 |
| 应用场景 | 待补 | 官网/PPT/目录/raw | ICP 和模板角度 |
| 买家角色 | 待补 | 官网/PPT/目录/raw | segment |
| 目标市场 | 待补 | 客户确认/raw | campaign plan |
| 差异化卖点 | 待补 | 证书/案例/参数/raw | 邮件角度 |
| 证据资产 | 待补 | 目录/证书/案例/raw | CTA |
| 搜索关键词 | 待补 | AI 提炼/客户确认 | work-log |
| 排除词/不适合客群 | 待补 | AI 提炼/客户确认 | list-rules |
| 禁用说法/合规风险 | 待补 | 客户确认/raw | copy 红线 |

网站、PPT、产品目录提炼后必须能回答：卖给谁、为什么买、怎么搜、怎么筛、怎么写第一轮和后续 8-12 轮、哪些说法不能写。没有来源的提炼标为待验证，不得直接写进邮件事实。

## 产品入口

| 产品 ID | 全局产品键 | 产品索引 | 是否已开始开发 |
|---|---|---|---|
| 待补 | `<client-slug>/<product-id>` | `products/<product-id>/index.md` | 是 / 否 |

## 约束

- 禁止触达的地区：
- 禁止使用的说法：
- 合规要求：
- 品牌语气：
- 交付截止时间：

## 资料来源

| 日期 | 材料 | 路径 |
|---|---|---|

## 官网摄入

| 页面 | URL | raw 路径 | 提炼用途 |
|---|---|---|---|
| About | 待补 | 待补 | 公司背景 |
| Products / Services | 待补 | 待补 | 产品和卖点 |
| Contact | 待补 | 待补 | 地区和联系方式 |
| Case Studies | 待补 | 待补 | 证据和案例 |

## 资料到动作映射

| 材料线索 | 转成什么动作 | 记录位置 |
|---|---|---|
| 产品目录规格/型号 | 产品 ID、关键词、筛选条件、模板技术角度 | `products.md` / `work-log.md` / `copy.md` |
| 认证/检测报告 | 信任角度、合规角度、目标市场门槛 | `copy.md` / `review.md` |
| 应用案例 | 目标行业、买家角色、reason 个性化素材 | `icp/icp.md` / `segments.md` |
| 客户希望市场 | campaign 计划粒度和发送节奏 | `campaigns/<campaign>/plan.md` |
| 不适合客户 | 排除词、排除视图、黑名单标签 | `prospect_lists/list-rules.md` |
