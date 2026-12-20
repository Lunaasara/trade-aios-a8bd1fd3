# 案例：应对竞品低价截胡与同口径比价破局

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：谈判
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
- 卖方「示例五金工具有限公司（虚构）」向虚构海外市场 S 国的买方「蓝杉工具贸易有限公司（虚构）」报价 CD-20 无刷电钻（示例 600 台）与 AG-115 角磨机（示例 400 台），并建议搭配 TK-86 工具套装试销。
- 报价发出第 4 天（示例），买方采购经理 Alex Sample（虚构）反馈已收到另一家供方报价，总价比我方低示例 18%，要求我方在示例 48 小时内降价匹配，否则将整单转交低价竞品。
- 买方此时仅抛出单一折扣锚点，未提供竞品报价对应的产品配置、付款条件、包装公差、目的港合规认证及质保备品边界。

## 常见错法
- 未先在 os/bin/customer.py 与 公司事实主表及原件 `trade/company-profile/` 核查客户类型、历史条款、最新成本与审批底线，便直接口头或发邮件降价试探。
- 未对齐交易标的一味空喊“我方质量更好”，甚至攻击贬低竞品，或用油滑段子、空洞共情套话回应价格异议。
- 为促单虚构“管理层特别特批”“最后一次优惠”等无权限戏码或虚假紧迫感，或未经审批擅自减配、承诺免费样品与首单账期。
- 在邮件摘要中做出正式报价单未列明的额外承诺，破坏报价单可内部转发的一致性。

## 后果
- 被单一低价锚点牵着走，在未换回起订量、预付比例或复购计划等任何对等条件前单点让利，直接击穿利润底线。
- 后续打样或履约才暴露竞品低价省去了必要认证、配件或公差标准，引发交付扯皮与客户信任受损。
- 若贸然减配或越权放开首单账期，一旦出现售后索赔或回款逾期，卖方将独自承担全部资金与履约风险。

## 正确做法（分步）
1. **先查档定界**：通过 os/bin/customer.py 核对蓝杉工具贸易有限公司（虚构）属于成品直采还是 OEM/ODM 定制、当前所处阶段与真实拍板人；同时通过 公司事实主表及原件 `trade/company-profile/` 核实 CD-20 无刷电钻、AG-115 角磨机与 TK-86 工具套装的最新成本、认证范围及审批底线。
2. **拆解异议潜台词**：判断本次压价属于“竞品同口径比价”“需求范围差异”“价值未证实”还是“例行砍价”，识别买方是否误拿简配、无认证或不同付款条件的产品对比我方标准报价。
3. **发起同口径核查**：向 Alex Sample（虚构）结构化核对竞品报价对应的核心条款——付款方式与资金成本、电机/电池等技术配置与公差、配件及包装规格、现行贸易术语、交期节奏、质保期与第三方验货费用归属、以及目标市场认证范围。
4. **提供可转发对比与条件交换方案**：
   - 整理便于采购向内部决策层转发的同口径对比表与总拥有成本（TCO）说明，以实测数据与履约保障支撑溢价（例如说明高出同行示例 25% 时的下游售后降本依据），不默认减配。
   - 若买方预算确实受限，设计对等条件交换方案：方案 A 维持现汇预付基准价，允许将 TK-86 工具套装试销起订量下调至示例 300 套以降低库存压力；方案 B 若申请阶梯降价，须绑定更高起订量、提高预付比例或约定后续复购计划，并在报价单列明有效期（示例 7 天）与除外责任。
5. **更新台账与复盘沉淀**：每次有效互动后在 os/bin/customer.py 按四维度（客户匹配度、真实采购意向、项目潜在体量、已取得的下一步推进证据）更新阶段与下一步动作；若最终输单或卡单，按复盘字段补充门控与止损规则。

## 对客话术骨架（英文，变量用 [ ]）
### 骨架一：同口径核查与价值依据（第一轮澄清）
Subject: [Product_Models] Quote Comparison & Scope Alignment - [Seller_Company]

Hi [Buyer_Contact],

Thank you for sharing the pricing feedback on [Product_Models]. Before we adjust any commercial terms, could you help confirm whether the alternative offer is based on the exact same scope as our quotation [Quote_No.]?

Specifically, please check if it includes:
- [Payment_Term] and [Current_Incoterm] delivery scope
- [Key_Spec_And_Tolerance] with [Included_Accessories]
- [Market_Compliance_Certs] and [Warranty_Period] after-sales coverage

Attached is a concise comparison sheet and [Test_Report_Or_TCO_Summary] showing how [Product_Models] reduces downstream warranty risk for your team's internal review. If you can share the exact target configuration and [Target_Order_Qty], we can check whether an adjusted package is feasible by [Response_Date].

Best regards,
[Sender_Name]

### 骨架二：条件交换方案（预算确实受限且已获内部审批）
Subject: Revised Options for [Product_Models] - Valid Until [Expiry_Date]

Hi [Buyer_Contact],

Based on the aligned specifications and your target budget, we cannot lower the unit price under the original terms without compromising [Compliance_Or_Quality_Standard]. However, we can offer two structured options for your internal sign-off:

1. Option A (Standard Price + Lower Trial Risk): Keep [Base_Unit_Price] under [Prepayment_Term], while lowering the trial MOQ for [Secondary_Model] from [Original_MOQ] to [Trial_MOQ] sets.
2. Option B (Volume/Payment Exchange): Apply [Adjusted_Unit_Price] if the order quantity reaches [Higher_MOQ] units with [Higher_Deposit_Pct]% deposit and a confirmed [Delivery_Window].

Both options follow the attached formal quotation [Revised_Quote_No.] (excluding [Explicit_Exclusions]) and remain valid until [Expiry_Date]. Let us know which option fits your launch schedule so we can reserve production capacity.

Best regards,
[Sender_Name]

## 判据与停手条件
- **核心判据**：每次让步必须换回可见的对等条件（起订量、预付比例、交期窗口、复购计划或可验证的竞品同口径依据）；发给客户的邮件摘要与附件报价单口径必须完全一致。
- **停手条件（信息与权限门控）**：尚未通过 公司事实主表及原件 `trade/company-profile/` 核实最新成本与审批底线，或未在 os/bin/customer.py 明确客户类型与阶段时，立即停止任何口头或书面降价承诺。
- **停手条件（账期与合规红线）**：买方借比价顺带要求首单赊销账期、到货付款、卖方全包目的港清关滞港风险、或要求低报单证/灰色佣金时，立即停止推进，须走 KYC、信用保险评估及财务/管理层书面审批（其中目的港税率与清关口径须由买方报关行按最新法规核实）。
- **停手条件（无底线比价止损）**：若买方拒绝提供同口径边界且要求无条件低于成本底线成交，或仅在早期索要形式发票而无付款安排，按止损判据礼貌结束让步并归档。

## 适用与不适用
- **适用**：B2B 客户在报价后抛出低价竞品数字施压、存在配置/付款/认证/包装口径偏差、或仍有起订量与交期交换空间的谈判推进。
- **不适用**：买方明确只要一次性无认证低端通货且拒绝核对规格；或已签单进入生产后因上游物料暴涨、水单付款主体不符、质量索赔引发的谈判（须分别切换成本突变、资金到账门控与客诉核查流程）。

## 可迁移教训
1. 竞品低价数字只是谈判锚点而非全貌，未完成付款、配置、公差、认证与质保的“同口径核查”前，绝不针对单一数字盲目降价。
2. 谈判的本质是条件交换而非单点割肉，任何价格或起订量让步都必须绑定可核查的预付比例、采购量、交期窗口或复购承诺。
3. 相比空喊“质量更好”或攻击对手，提供一份可直转买方管理层的同口径对比表与实测 TCO 依据，才是守住专业溢价的高效路径。
