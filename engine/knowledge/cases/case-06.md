# 案例：大客户压价 15% 时的价值拆解与数量阶梯应对

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：谈判
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
- **卖方**：示例五金工具有限公司（虚构），主营 CD-20 无刷电钻、AG-115 角磨机与 TK-86 工具套装。
- **买方**：SampleBuild DIY Retail Ltd.（虚构），位于欧洲某国（虚构）的连锁建材零售买手，对接人为采购经理 Pat（虚构）。
- **交易背景**：买方首次洽谈试单采购，意向数量为 CD-20 无刷电钻 1,200 台、AG-115 角磨机 800 台、TK-86 工具套装 500 套（虚构）；卖方按 FOB 术语、现汇预付 30% 定金与出货前付清 70% 尾款，含定制彩盒包装与目标市场常规合规单证，报价合计 128,000 美元（虚构）。
- **核心冲突**：Pat（虚构）反馈已收到低价竞品方案，要求我方整单直接降价 15%，同时坚持保留原有小批量试单数量、定制彩盒包装及全套质保条款，否则将把订单转给低价供方。

## 常见错法
- **被单一数字牵着走**：未查核客户档案与成本底线，直接回复试探性降价 8%–10%，把对方的 15% 锚点当成谈判唯一标尺。
- **未对齐口径就盲目辩解**：不核查竞品配置与贸易条件差异，只空喊“我方品质更好、材料更贵”，拿不出可验证的同口径证据。
- **单向让利或默认减配**：既不要求增加起订量，也不调整包装或付款条件，直接让步或擅自降低配件与电芯规格以凑目标价。
- **违规越权与不当施压**：销售口头松口首单赊销账期或免费样品冲量，或使用油滑玩笑、攻击竞品、虚构“下周原料暴涨”制造假紧迫感。
- **邮件与报价单口径脱节**：为促单在邮件正文额外口头承诺交期违约金或特定认证兜底，未写入正式报价单与除外责任条款。

## 后果
- 单边降价 15% 直接击穿成本与审批底线；即便后续想改口提价或加量，买方也已将低价视作既定起点，谈判彻底被动。
- 若以隐性减配或漏算目的国认证、第三方验货费用来换取低价，首单极易爆发质量退货、清关受阻或索赔纠纷，断送后续复购。
- 销售擅自承诺账期、超额折扣或未写进报价单的条款，导致内部财务、PMC 与跟单无法放行履约，最终因反复改口失信输单。

## 正确做法
1. **先查档核底线（先内后外）**：
   - 在 `os/bin/customer.py` 核实买方属于首单零售连锁客户，尚无历史履约、信用额度与复购记录。
   - 通过 公司事实主表及原件 `trade/company-profile/` 核对 CD-20、AG-115、TK-86 的最新物料成本、产品边界、目的国合规认证范围及内部审批底线，确认直接让利 15% 已越过亏损红线。
2. **拆解异议并做同口径核查**：
   - 将“压价 15%”判定为“竞品比价 + 例行砍价”混合型异议，先发结构化核查清单，确认对方所指低价是否同口径覆盖：现汇与账期资金成本、电机与配件规格、彩盒包装公差、质保与第三方验货费用归属、以及目标市场清关单证。
   - 追问目标价来源与对应采购体量，不打探买方零售利润空间，也不在首轮回复中写死最低底价。
3. **用 TCO 价值拆解支撑基准价**：
   - 不空喊质量口号，也不擅自引用其他在合作客户名称背书，而是整理可转发的同口径对比表呈现总拥有成本（TCO）差异。
   - 结合脱敏后的工况耐久测试数据、配件完整度、已完备的合规单证以及标准化 QC 出货检验留痕流程，说明我方基准价对买方降低售后返修与下架风险的实际价值。
4. **设计“数量阶梯 + 范围付款”条件交换方案**：
   - **方案 A（基准试单档）**：维持 2,500 件试单总量、定制彩盒与 FOB 现汇 30% 定金，执行原基准单价，保住小批量试错灵活性。
   - **方案 B（数量阶梯档，量换价）**：若单批或季度锁定量扩至 4,500 件（如 CD-20 2,200 台、AG-115 1,500 台、TK-86 800 套（虚构）），通过摊薄包材起步损耗与连续排产成本，释放 6% 阶梯降幅。
   - **方案 C（范围与付款交换档）**：若暂不扩量，可将 TK-86 改为中性通用包装（免专属印版损耗）并将预付定金提高至 50%，叠加年度复购备忘后，再提供 3%–4% 综合优化（总让幅封顶在审批底线内，绝不默认减配）。
5. **交付可内部转发的决策包并约定推进节点**：
   - 正式报价单写全买卖双方、联系人、报价编号、产品配置、现行贸易术语（FOB）、各档起订量、付款条款、交期分批计划、验货标准、明确除外责任与报价有效期（如 10 天（虚构））。
   - 邮件摘要与报价单严格同口径，附同口径 TCO 对比表方便 Pat（虚构）直接转发内部审批，并约定具体日期反馈首选档位。
6. **更新台账与节点跟进**：
   - 每次互动后在 `os/bin/customer.py` 更新客户阶段、下一步确认时间与复盘记录；若买方短暂沉默，按既定审批时间点结合排产窗口温和推进，不做无增量催促。

## 对客话术骨架
以下英文骨架用于先对齐同口径交易标的、再用价值对比与三档条件交换回应 15% 压价诉求（方括号内为待替换变量）：

Subject: [Company / Quote Ref] Spec Alignment & Volume Tier Options for [CD-20 / AG-115 / TK-86]

Dear [Buyer Name],

Thank you for sharing your target benchmark for [Product List]. Before adjusting any commercial terms, we want to ensure we are comparing the exact same technical scope and total landed cost.

Our baseline quotation of [Original Total Amount] ([Trade Term], [Payment Term]) covers [Core Spec & Accessory Scope], [Packaging Spec], [Compliance & Clearing Docs], and [Warranty / Inspection Boundary]. Supported by [Test & QC Evidence Summary], this configuration helps protect your retail channel against after-sales returns and compliance delays.

While a flat 15% reduction under the initial trial scope exceeds our cost floor, we have prepared three structured options so your team can align budget with order parameters:
- Option A (Trial Baseline): [Trial Qty] units with [Custom Packaging] and [Original Payment Term] at [Baseline Prices].
- Option B (Volume Tier): Scaling to [Tier Qty] units unlocks a [Tier Discount %] reduction through consolidated production and packaging efficiencies.
- Option C (Scope & Payment Swap): Keeping [Trial Qty] units, switching [Target SKU] to [Standard Neutral Packaging] and adjusting the deposit to [Higher Deposit %] enables a [Swap Discount %] optimization.

Please see the attached side-by-side TCO and specification sheet (Quote Ref: [Quote No.], valid until [Expiry Date]) for your internal review. Could you let us know by [Target Date] which option best fits your launch plan?

Best regards,
[Sender Name]
示例五金工具有限公司（虚构）

## 判据与停手条件
- **核心交换判据**：任何降价都必须换回可核查的对等条件（起订量阶梯、包材简化、预付比例提升或复购承诺）；只谈百分比让利而不动交易条件的诉求不予响应。
- **核查缺失停手**：尚未通过 `os/bin/customer.py` 核清客户阶段与历史条款，或尚未通过 公司事实主表及原件 `trade/company-profile/` 确认最新成本、认证范围及审批底线前，停止发出新报价。
- **越权与合规停手**：遇到首单要求赊销账期、凭提单副本或到仓付款、超越审批授权的折扣、无条件免费样品、灰色佣金或低报单证要求时，立即停手并转内部审批或拒绝。
- **履约红线停手**：即便买方确认阶梯方案并传回形式发票与银行水单，在财务确认资金实际到账（水单不等于到账）且包装印稿获买方书面确认前，严禁启动备料、排产或订舱。

## 适用与不适用
- **适用场景**：中大型零售或渠道买手以竞品比价或例行压价试探底线；订单存在数量合并、包材简化或预付比例调整空间；我方在合规单证、工艺一致性与交期履约上具备可验证优势。
- **不适用场景**：买方明确只要最低端一次性裸机且拒绝任何包装、认证与售后价值核对；采购总量过小无法产生阶梯摊薄效应；或我方前期报价本身出现核算错误（报错价须先按核算偏差流程坦诚核对与止损，不能拿数量阶梯掩盖算错账）。

## 可迁移教训
1. **先对齐同口径，再谈价差**：买方抛出的 15% 只是谈判锚点，不先核对配置、包材、认证、验货与付款条件是否一致，所有降价都是盲目放血。
2. **用 TCO 证据和条件交换取代单边让利**：面对大客户压价，先用可验证的实测与合规价值稳住基准价，再通过数量阶梯与范围/付款交换，把“砍一刀”转化为双方都能落地的商业方案。
3. **用可转发报价单和书面门控守住履约底线**：报价单与邮件摘要必须同口径且标明有效期与除外责任，同时严守财务到账与书面印稿确认红线，防止抢单后陷入亏损或交付失控。
