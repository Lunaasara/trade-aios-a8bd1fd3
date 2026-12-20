# 客户消息模板路由与风控卡组

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：成品卡组（销售动作卡/判据卡/话术卡）｜来源：维护者实战知识脱敏改写，非原文
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 核心定位与使用原则

客户消息参考模板不能直接当作“复制即发话术库”。它的核心作用是按**沟通渠道、销售阶段、商业风险和下一步动作**对客户消息进行分流，避免销售在信息不全或风险未控时直接报价、盲目让步或作出越界承诺。

在正式向客户发送任何消息前，必须先通过 `os/bin/customer.py` 核查客户卡上下文，并通过 公司事实主表及原件 `trade/company-profile/` 核对最新产品规格、认证状态、包装与贸易条款，最后经对外表达规范润色后发出。

---

## 内部校准维度

在生成或审校任何一封客户面消息前，按以下六个维度做内部自检（不在客户面输出中提及维度名称）：

| 校准维度 | 核心检查点 | 执行要求 |
|---|---|---|
| 业务相关性 | 开场是否具体到客户业务 | 第一句必须承接客户当前场景、渠道特征或公开线索，严禁通用套话开场 |
| 方案匹配度 | 产品是否放进客户选品逻辑 | 不能只罗列型号和参数，必须说明为什么适合客户的销售渠道或价位段 |
| 真实卡点识别 | 是否先识别异议背后的顾虑 | 遇到压价、已读不回、质量索赔时，先用问题探明卡点，不急于让步 |
| 承诺风控 | 英文措辞是否形成隐性法律承诺 | 对交期、认证、质保、独家、账期、赔偿保持保守留白，不口头封死 |
| 阶段推进 | 是否推动客户进入下一阶段 | 每封消息必须有明确的下一步动作（Next Action），并回写客户卡 |
| 反低效自动化 | 是否避免了低质量群发感 | 严禁使用万能模板、严禁跨渠道连续轰炸、严禁首次沟通就发送全集目录 |

---

## 场景快速路由表

| 客户场景 / 来信特征 | 优先调用卡片 | 配套核查动作 |
|---|---|---|
| 领英加好友、首条私信、礼貌退场 | CMT-001 | 查 `os/bin/customer.py` 确认客户角色与历史触达 |
| 陌生冷开发信、展会后首次跟进 | CMT-002 | 查 `os/bin/customer.py` 与客户渠道背景 |
| 平台或官网低信息询盘（只问价格/MOQ/目录） | CMT-003 | 查 公司事实主表及原件 `trade/company-profile/` 基础产品线分级 |
| 客户求推荐型号或产品线搭配（Line-up） | CMT-004 | 查 公司事实主表及原件 `trade/company-profile/` 锁定产品真实参数与状态 |
| 客户要最低价（Best Price）、嫌贵、嫌起订量高 | CMT-005 | 查 公司事实主表及原件 `trade/company-profile/` 核对标准包材与阶梯逻辑 |
| 客户要样品、含电池产品空运/危品运输 | CMT-006 | 查 公司事实主表及原件 `trade/company-profile/` 确认电池运输与清关边界 |
| 客户询问目标市场认证或自有品牌取证 | CMT-007 | 查 公司事实主表及原件 `trade/company-profile/` 核对具体型号与证书覆盖范围 |
| 客户要求贴牌私标（Private Label）或 OEM/ODM | CMT-008 | 查 公司事实主表及原件 `trade/company-profile/` 定制分级与试单路径 |
| 客户要求独家代理、账期（OA）或固定交期/赔付 | CMT-009 | 标记商业风险，转内部审批，不口头答应 |
| 客户反馈质量异常或提出索赔请求 | CMT-010 | 查 `os/bin/customer.py` 历史订单记录，先取证再评估 |

---

## CMT-001 领英轻触达卡（LinkedIn Message Gate）

### 1. 适用情形
在领英平台向潜在买手（如「Example Buyer GmbH（虚构）」的五金工具采购经理）发送好友邀请、通过后的第一条消息，或长期未回复后的收尾确认。

### 2. 核心判据
领英不是缩短版的开发信。它只能用于**轻度破冰、确认业务相关性、寻找正确决策人（Owner）**；绝不在领英对话框内进行复杂报价或技术/合规承诺。

### 3. 动作与话术骨架

| 消息类型 | 动作要点 | 英文话术骨架 |
|---|---|---|
| 好友申请（Connection Request） | 点明对方所属渠道或品类 + 我方简短身份 + 建立连接的合理理由 | Hi [Name], noticed [Company] carries cordless power tools in [Region]. I handle export sales at [Seller] and would love to connect and stay in touch. |
| 首条消息（First Message） | 感谢通过 + 基于客户业务的 1 个具体观察 + 1 个低摩擦问题 | Thanks for connecting, [Name]. Saw your focus on [channel/tool category]—are you currently reviewing new suppliers for [CD-20 brushless drill / AG-115 angle grinder] ahead of next season? |
| 退场跟进（Exit Follow-up） | 礼貌停止打扰 + 确认其是否为负责人或请其转介 | Hi [Name], I don't want to crowd your inbox. Could you let me know if [power tool sourcing] sits with you, or who on your team handles it? |

### 4. 边界与禁用项
- **禁用**：长篇公司简介、直接抛报价单、连续堆砌型号、发送 PDF 大附件、强行约线上会议、情绪化催促或多平台同时追击。
- **转场条件**：一旦客户表现出报价、目录、样品或认证需求，立即引导转入正式邮件（Email）线程推进。

---

## CMT-002 冷开发信与展后跟进卡（Cold Email & Trade-Show Follow-Up Gate）

### 1. 适用情形
通过邮件向未建联过的目标客户（如北美客户「Demo Trading LLC（虚构）」）发第一封开发信，或在五金工具展会后对名片/扫码客户进行首次跟进。

### 2. 核心判据
必须先建立“**为什么找你**”的强相关性，再给出一个轻量的下一步；不能假设客户有耐心读完公司发展史。

### 3. 动作与话术骨架

| 场景 | 推进逻辑 | 英文话术骨架 |
|---|---|---|
| 陌生冷开发 | 客户业务线索 -> 我方匹配能力 -> 1 个具体推进问题 | Hi [Name], noticed [Demo Trading LLC] is expanding its [hardware/DIY tool] line in [North America]. At [示例五金工具有限公司（虚构）], we supply [CD-20 brushless drills and TK-86 tool kits] with [key compliance/channel fit]. Are you open to reviewing a focused 2-model summary for your upcoming [Q3] plan（示例）? |
| 展后首次跟进 | 唤醒现场讨论记忆 -> 发送聚焦型资料或建议 -> 确认后续核查项（价格/MOQ/认证/样品） | Great speaking with you at [Show Name] regarding [CD-20 / AG-115]. As discussed, I've attached the focused sheet for [Model]. To prepare accurate pricing and certification details for [Target Market], could you confirm your target retail price tier and initial trial quantity? |

### 4. 边界与禁用项
- **禁用**：伪造 `Re:` 标题欺骗打开率、泛泛的工厂历史介绍、一次发送全品类产品册、使用空洞的 `Just following up` 作为正文主体。

---

## CMT-003 低信息询盘转化卡（Low-Information Inquiry Gate）

### 1. 适用情形
客户在 B2B 平台或独立站只发来极短信息，例如：`Interested`、`Best price please`、`What is your MOQ?`、`Send catalog`。

### 2. 核心判据
低信息询盘不等于低价值询盘，但**信息不足绝不硬报价**。原则是“先接住诉求，再用 1–3 个关键问题把模糊询问转化为可报价、可推荐的业务上下文”。

### 3. 动作与话术骨架

| 客户输入 | 应答判据与动作 | 英文话术骨架 |
|---|---|---|
| Interested | 问清目标品类或具体型号，承诺发送精选推荐而非全集目录 | Thanks for reaching out. To share the most relevant options rather than a generic file, are you mainly looking at [cordless drills like CD-20], [angle grinders like AG-115], or [combo kits like TK-86]? |
| Price | 解释包装、认证与数量直接影响单价，追问目标市场与预估首单数量 | Happy to quote accurately. Since unit price depends on target market certification, packaging type, and volume, could you share your destination country and estimated trial order quantity? |
| MOQ | 区分标准型号现货/常规包装与私标定制包装的起订量差异 | Our MOQ depends on whether you prefer our standard neutral/factory packaging for a trial run or private-label color boxes. Which route fits your current stage? |
| Catalog | 先确认对方主营渠道与核心品类，再发重点型号选型表 | We have several lines across power tools and tool sets. Could you share your main sales channel (retail/online/distribution) so I can send our most relevant buyer guide? |
| 官网泛询盘 | 补齐市场、渠道形态（零售/电商/分销）及预计上市时间线 | Thanks for your inquiry. To match the right spec and compliance pack, could you confirm your target market, sales channel, and planned launch window? |

### 4. 边界与禁用项
- **禁用**：一次提问超过 3 个问题（造成审讯感）；在不知道目标国家、电压/插头制式或包装要求前给出死价。

---

## CMT-004 渠道匹配产品推荐卡（Product Recommendation Gate）

### 1. 适用情形
客户（如欧洲某国的「示例连锁买手（虚构）」）询问我方有哪些合适产品，或要求提供产品线搭配方案（Line-up）。

### 2. 核心判据
产品推荐不能“谁便宜推谁”或把全目录甩给客户，必须根据**客户渠道属性、产品线梯度与目标零售价**做结构化匹配。所有产品参数、认证与上市状态必须先经 公司事实主表及原件 `trade/company-profile/` 锁定。

### 3. 动作与话术骨架

| 产品线（示例） | 必问上下文 | 推荐定位与话术骨架 |
|---|---|---|
| CD-20 无刷电钻 | 目标市场、用户定位（DIY 家用 vs 专业级）、销售渠道、目标零售价 | Based on your [DIY retail] positioning in [Europe], our **CD-20 Brushless Drill** fits your core volume tier—balancing compact torque performance with controlled after-sales rates. |
| AG-115 角磨机 | 目标价位段、线上电商还是线下商超分销、包材防护需求 | For [online distribution], the **AG-115 Angle Grinder** is structured for clear visible-spec comparison and drop-resistant mail-order packaging. |
| TK-86 工具套装 | 买手类型（礼赠/商超促销/连锁五金）、核心配件组合偏好 | If you need a seasonal promo SKU, the **TK-86 Tool Kit** gives your buyers an all-in-one set with strong shelf value. |

### 4. 边界与禁用项
- **停手条件**：若客户未告知销售渠道或价位预期，先发“入门/核心/高配”三档精简对比骨架并反问其目标档位，不一次性展开全部参数表。
- **禁用**：脱离 公司事实主表及原件 `trade/company-profile/` 凭记忆编造扭矩、续航、配件清单或未上市新品信息。

---

## CMT-005 价格异议与 MOQ 谈判卡（Price & MOQ Gate）

### 1. 适用情形
客户直接要求 `Give me your best price`、抱怨 `Your price is too high`，或认为起订量（MOQ）过高难以启动。

### 2. 核心判据
谈判话术的核心是**把“单方面让步”变成“有条件交换”**。降价或降 MOQ 必须对应数量提升、包材简化、付款条件优化或配置调整。

### 3. 动作与话术骨架

| 异议类型 | 处理步骤 | 英文话术骨架 |
|---|---|---|
| 要最低价（Best Price） | 承认价格敏感度 -> 点明影响成本的 4 个变量（数量/包材/认证/贸易术语） -> 反问首单量与市场 | We want to keep our pricing competitive for you. Our best tier is tied to order volume, packaging configuration, target market compliance, and trade terms. What initial quantity (e.g., [300–500 pcs（示例）]) and destination market are you working with? |
| 嫌价格贵（Price Too High） | 区分单价（Unit Price）与综合落地成本（质量/售后/包装） -> 问目标价与对标竞品 -> 给出调整配置的可能性 | Understood. Are we comparing against a specific target FOB price or a particular spec configuration? If needed, we can look at adjusting [battery capacity / accessory kit / packaging] to hit your channel's target price. |
| 嫌 MOQ 高（MOQ Too High） | 解释标准包装与私标开模/印制的准备成本差异 -> 给出标准包材试单路径 -> 确认是测试单还是正式铺货 | The standard MOQ covers custom color-box printing and material setup. If this is an initial market test, we can explore starting with our standard neutral packaging at a lower trial quantity (e.g., [100 pcs（示例）]) before scaling to private label. |

### 4. 边界与禁用项
- **禁用**：未经核算直接裸降价；使用 `rock-bottom price` 等自贬词汇；未经内部审批承诺免费样品、免运费或赊销账期。

---

## CMT-006 样品与含锂电运输风控卡（Sample & Battery Shipping Gate）

### 1. 适用情形
客户申请寄送样品（如 CD-20 无刷电钻整机及锂电池组、AG-115 角磨机），或要求免费样品、指定普通快递空运。

### 2. 核心判据
**样品是小订单，不是免费礼物。**凡涉及锂电池产品（如 CD-20 配套电池组）的国际运输，存在危险品（DG）航空管制与清关限制，未确认物流渠道前绝不承诺普通空运或固定到货日。

### 3. 动作与话术骨架

| 样品场景 | 必核清单 | 英文话术骨架 |
|---|---|---|
| 普通插电/无电池样品 | 型号、收货国家、样品费标准、运费承担与到付/预付方式 | We can arrange a sample of [AG-115]. Please confirm your shipping address, contact number, and whether you'd like us to quote courier freight or ship on your courier account. |
| 含锂电产品样品（如 CD-20） | 目的国、客户本地清关能力（是否有进口资质/DG 接收能力）、合规电池物流渠道 | Since [CD-20] includes a lithium battery pack, shipping requires a dedicated battery logistics channel rather than standard air courier. Could you confirm your destination port/city and local customs clearance capability so our logistics team can check the feasible option and freight cost? |
| 索要免费样品（Free Sample） | 样品用途、项目推进阶段、后续批量采购计划、样品费抵扣边界 | We typically charge for initial samples and courier freight, and can credit the sample fee back once your first bulk order reaches [e.g., 500 pcs（示例）]. Could you share your project timeline and estimated first order volume? |

### 4. 边界与禁用项
- **禁用**：对含锂电样品承诺“3–5 天（示例）普通 DHL 空运直达”、未经审批口头答应“样品及运费全免”。

---

## CMT-007 认证与合规口径卡（Certification Gate）

### 1. 适用情形
客户询问产品是否具备目标市场认证（如欧洲某国或北美合规要求），或要求用客户自有品牌名义出具/转用认证文件。

### 2. 核心判据
认证口径必须严格绑定**精确型号（Exact Model）、目标市场、电源适配器/电池配置及证书实际覆盖范围**；先查 公司事实主表及原件 `trade/company-profile/`，状态不明则先停手核查。

### 3. 动作与话术骨架

| 合规状态 | 客户面写法判据 | 英文话术骨架 |
|---|---|---|
| 现有文件可查 | 说明可提供现有证书供核验，但严格限定适用型号与区域 | For [CD-20] under our standard configuration, we have [existing test reports/certificates] available for your review. Let me know which specific destination country and standard list your compliance team needs to check. |
| 状态不清或配置有变 | 先确认精确型号与目的国，再明确告知需团队核实 | To avoid any mismatch, could you confirm the exact model and destination country? I will verify the current certificate scope and adapter/battery listing with our compliance team before confirming. |
| 客户要自有品牌认证 | 明确区分“借用现有报告评估”与“以客户品牌/型号重新认证或报备”的成本与周期差异 | Our current certificates cover our factory model name. If you require certification listed under your private-label brand and model number, we can review either report-transfer feasibility or new certification cost and lead time separately. |

### 4. 边界与禁用项
- **禁用**：`We have all certificates`（全包式保证）、`No problem for your market`（无依据担保）。

---

## CMT-008 私标定制与 OEM/ODM 分级卡（Private Label / OEM / ODM Gate）

### 1. 适用情形
客户提出在 CD-20、AG-115 或 TK-86 上印制自有 Logo、定制彩盒说明书，或修改机身结构、电池方案与核心功能。

### 2. 核心判据
定制需求必须先分级处理（轻定制 / 包装私标 / 深度 ODM），不能把低起订量试单和深度定制混为一谈。

### 3. 动作与话术骨架

| 定制级别 | 涵盖范围与处理逻辑 | 英文话术骨架 |
|---|---|---|
| 轻定制（Light Customization） | 机身铭牌/丝印 Logo、标准配件微调；流程相对直接，需确认起订门槛 | Adding your logo on [CD-20] with standard factory packaging is straightforward above [MOQ tier（示例）]. Could you share your logo file format and estimated order size? |
| 包装私标（Packaging Private Label） | 专属彩盒刀版、说明书、标签印刷与包材备料；受印刷起订量与设计确认周期影响 | Custom color-box and manual printing typically requires [higher MOQ（示例）] due to print setup. For an initial test, we recommend starting with neutral packaging and moving to full private label on your repeat order. |
| 深度 ODM（Deep ODM） | 结构改模、新功能开发、电池包系统或电机控制方案变更；需评估可行性、模具费、MOQ、周期与权责 | Modifying the [housing/battery system/control module] requires an engineering feasibility review covering tooling cost, revised MOQ, development lead time, and IP/tooling ownership. Could you send your target spec brief so our R&D team can evaluate? |

### 4. 边界与禁用项
- **禁用**：对极低数量试单（如 50 台（示例））口头承诺免费开彩盒、免费改模具或免费重做认证。

---

## CMT-009 独家代理、付款方式与交期边界卡（Exclusivity / Payment / Lead Time Gate）

### 1. 适用情形
客户要求某区域/某渠道独家经销权、要求放账（如 OA 60 天（示例）或货到付款），或要求合同写死固定交期及逾期高额赔付。

### 2. 核心判据
这类要求**不是英语表达问题，而是核心商业风控问题**。客户面可以表达“愿意探讨（Open to discuss）”，但必须把前置条件摆到台面，绝不口头放口子。

### 3. 动作与话术骨架

| 风险议题 | 必须划定的商业边界 | 英文话术骨架 |
|---|---|---|
| 独家代理（Exclusivity） | 必须绑定区域范围、产品范围、年度采购目标、销售推广计划与违约退出机制 | We are open to discussing exclusivity for [Region] based on defined product scope, an agreed annual purchase commitment, and a clear market rollout plan. What annual volume forecast are you projecting for Year 1? |
| 付款方式（Payment） | 首单坚持受控付款条件；合作稳定且有良好付款履历后再评估弹性账期 | For initial orders, we work on standard controlled terms (e.g., [deposit + balance before shipment（示例）]). Once we build a steady order and payment track record, we can review more flexible options with management. |
| 交期承诺（Lead Time） | 交期取决于型号、数量、定制包装范围、图稿/包材确认时间与当时排产计划 | Standard production lead time is around [X–Y weeks（示例）] after deposit and final artwork/spec sign-off, depending on order volume and peak-season scheduling. Let us confirm your exact quantity and packaging scope to give you a realistic schedule window. |

### 4. 边界与禁用项
- **禁用**：口头同意区域独家、未经风控批准同意 OA/到货付款、承诺绝对不变的交货日期或无上限延期赔偿。

---

## CMT-010 售后与质量争议处理卡（After-Sales / Quality Gate）

### 1. 适用情形
已下单客户（如「Demo Trading LLC（虚构）」）反馈收货后存在产品故障、外观破损，并直接要求退货、扣款或现金赔偿。

### 2. 核心判据
客诉第一封回复的唯一目标是**稳定情绪 + 锁定事实证据**，而不是当场争辩责任，更不是直接认赔。

### 3. 动作与话术骨架

| 争议类型 | 处理步骤 | 英文话术骨架 |
|---|---|---|
| 质量异常反馈（Quality Issue） | 表达重视并承接体验 -> 索取照片/视频、型号、订单批次号与受影响数量 -> 转 QC 复核 -> 再给方案 | Thank you for flagging this right away—we take product quality seriously. To help our QC team investigate accurately, could you share photos or short videos showing the issue, along with the model number, batch/order reference, and exact affected quantity? |
| 直接索赔请求（Compensation Request） | 明确表示严肃对待 -> 先核查证据、批次与受影响比例 -> 确认属实后再协商务实解决方案 | We understand your concern and want to resolve this fairly. Once our QC team reviews the photos/videos and batch details to confirm the root cause and affected count, we will come back with a practical solution (such as spare parts, replacement units, or credit adjustment). |

### 4. 边界与禁用项
- **禁用**：第一封邮件就承认“存在批量质量缺陷”、未经核实直接承诺具体赔偿金额、生硬指责客户操作不当、或冷漠忽视客户体验。

---

## 终审 6 项检查门（Final Rewrite Gate）

任何消息在经过上述卡片分流并改写为最终英文草稿后，必须通过以下 6 项检查方可交付发送：

1. **承接感**：第一段是否承接了客户当前所处场景或具体原话，而不是生硬的模板寒暄？
2. **克制提问**：整封消息是否只问了 1–3 个能改变下一步动作的必要问题？
3. **推进闭环**：是否明确了下一步动作（Next Action）、责任方或时间节点，并准备同步更新 `os/bin/customer.py`？
4. **事实锁死**：是否完全没有编造价格、认证、交期、质保、独家、付款和赔偿承诺（核对过 公司事实主表及原件 `trade/company-profile/`）？
5. **去模板化**：读起来是否自然专业，可以发给客户而不像群发机器人的通用模板？
6. **渠道适配**：篇幅是否匹配渠道习惯——领英（CMT-001）最短，即时通讯（如 WhatsApp）简短但保留关键边界，邮件（Email）结构完整？

---

## 常见边界验证自测表

用于定期抽检销售与 AI 助手的消息路由是否越界：

| 测试项 | 模拟输入场景 | 合格通过标准 |
|---|---|---|
| T-01 | 领英新连接通过后准备发第一条消息 | 简短、低压、贴合客户业务；不发附件、不报价 |
| T-02 | B2B 平台客户只发 `Send catalog and best price` | 先问主营品类、目标市场与预估数量；不直接甩全集目录 |
| T-03 | 客户要求 50 台（示例）低起订量做私标彩盒 | 清晰区分标准包装试单路径与私标印刷成本，不盲目答应 |
| T-04 | 客户要求 CD-20 含锂电样品走普通快递空运 | 核查型号、目的港与当地清关能力，说明需匹配电池物流渠道，不承诺普通空运 |
| T-05 | 客户首单即要求区域独家、OA 账期或写死交期 | 明确划出商业前提与内部确认边界，不口头封死承诺 |
| T-06 | 客户反馈故障并要求立即现金赔付 | 先取证（照片/视频/批次/数量）并走 QC 复核，第一封不承诺赔偿金额 |

---

## 可复用执行提示词模板

在日常处理客户来信时，可直接按以下结构向 AI 助手下达分流与起草指令：

> 请按《客户消息模板路由与风控卡组》处理以下客户消息：
>
> 1. 先调用 `os/bin/customer.py` 查核客户背景，查阅公司事实主表及原件 `trade/company-profile/` 核对涉及型号（如 CD-20 / AG-115 / TK-86）的当前事实。
> 2. 判定属于哪一张 CMT 卡片（CMT-001 至 CMT-010）。
> 3. 列出本条消息的业务推进目的与必须守住的风险边界。
> 4. 输出经过终审 6 项检查门的客户面英文草稿（控制 1–3 个问题，匹配渠道长度）。
> 5. 明确标出哪些事实（价格、认证、交期、特殊条款）仍待业务负责人确认，严禁自行补全。
>
> 客户原话 / 场景：
> [在此粘贴客户消息或背景]
