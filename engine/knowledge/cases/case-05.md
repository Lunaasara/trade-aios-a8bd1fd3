# 案例：汇率与原材料波动下的报价有效期与调价通知

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：报价
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
卖方「示例五金工具有限公司（虚构）」此前向「西境市场（虚构）」的买方「蓝海百货采购有限公司（虚构）」提交了 CD-20 无刷电钻（300 台，示例）、AG-115 角磨机与 TK-86 工具套装的初版报价，当时未明确标注报价有效期与锁价前提。
30 天（示例）后，电芯与铜材采购成本上涨 5.5%（示例），结算汇率波动 3.2%（示例）。
此时买方采购主管林某（虚构）来信要求直接按原报价下单，并沿用此前沟通的交期窗口。

## 常见错法
- **未核边界先口头答应**：销售员陈某（虚构）未查 公司事实主表及原件 `trade/company-profile/` 中的内部报价与账期边界，也未向 PMC/采购与财务确认最新成本与结汇口径，便凭旧记录口头回复“可按原价接单”。
- **无依据强硬涨价或认错让利**：直接发送“全线调涨 8%（示例）”通知却不附依据与替代方案；或怕丢单自降利润补差，甚至向买方承认此前“报价偏高”。
- **忽略分层一刀切模板化通知**：未对照 `os/bin/customer.py` 中的价值 A/B/C/D 与温度 T1–T5 两轴分层与买方不同角色关注点，对采购与管理层群发同一份生硬催单邮件。
- **跨岗越权承诺与无证交接**：未经内部审批即口头承诺“优先锁料排产”，且不在 `os/bin/customer.py` 留存报价变动依据与交接凭证。

## 后果
- **订单亏损或履约失信**：若按过期旧价接单，PMC/采购无法按原成本锁料，最终要么财务核算亏损，要么生产前被迫二次加价，直接破坏客户信任。
- **错失阶梯升级与共赢谈判窗口**：生硬调价会促使买方转向其他供应商比价，错过将起订量从 300 台（示例）提升至 1000 台（示例）以摊薄成本、或改用 TK-86 工具套装常规包材来稳住交付节奏的机会。
- **跨岗追责失焦**：缺乏上一环节交付物与审批留痕，后续一旦出现交期延误或客诉，销售、PMC/采购与财务之间无法追溯责任。

## 正确做法（分步）
1. **前置查档与客户定位**：先通过 公司事实主表及原件 `trade/company-profile/` 核实 CD-20 无刷电钻、AG-115 角磨机与 TK-86 工具套装的产品边界及内部报价规则；再检索 `os/bin/customer.py`，确认「蓝海百货采购有限公司（虚构）」属于成品直采还是定制需求、当前所处价值 A/B/C/D 与温度 T1–T5 两轴分层及历史承诺。
2. **跨岗核算与内部审批闸门**：由销售发起核价请求，PMC/采购提供最新物料成本与可排产窗口，财务核定当前结算汇率基准；凡涉及锁价、优先排产、起订量微调或账期变动，必须先完成内部审批并留存书面依据，不作口头承诺。
3. **基于真实依据重构调价方案**：严守“不承认前期报高、不无依据降价”底线，把价格调整严格绑定原材料波动与汇率变化；同时提供可选方案，例如 300 台（示例）按新价配合 7 天（示例）短锁价窗口，或扩单至 1000 台（示例）并采用常规包材以摊薄涨幅、缩短上市时间窗口。
4. **按角色分层触达并回写留痕**：面向采购主管林某（虚构）重点对齐交期稳定性、替代成本与更换供应商的隐性试错风险；面向其管理层强调长期供货连续性与合作风险共担。发信后立即在 `os/bin/customer.py` 更新新报价有效期、锁价前提与下一步小步约定。

## 对客话术骨架（英文，变量用 [ ]）
Subject: Updated Quotation Validity & Production Options for [Product Models]

Dear [Buyer Name],

Thank you for progressing with our [Product Models, e.g., CD-20 / AG-115 / TK-86]. Our previous quotation issued on [Previous Quote Date] was based on the material and exchange-rate baseline at that time and has now passed its standard validity window.

Following a verified [Material Cost Change %] increase in core battery cells and copper components, alongside a [FX Fluctuation %] shift in the settlement rate, our updated unit price for [Baseline Qty] units is [Updated Unit Price], valid until [New Expiry Date].

To protect your launch timeline and avoid qualification delays or switching risks with an untested supplier, we have prepared two internally approved options:
- Option A (Current Volume Lock-In): Confirm [Baseline Qty] units at [Updated Unit Price] with deposit and [Packaging Type] confirmed by [Lock-In Deadline] to lock current material allocation.
- Option B (Volume & Packaging Optimization): Upgrade the batch to [Tier Qty] units or adopt our standard retail packaging for [Product Model] at [Tiered Unit Price], securing priority scheduling in [Production Window].

Could you let us know which option fits your internal approval schedule this week so we can reserve the material and production slot accordingly?

Best regards,
[Sender Name]
[Seller Company Name]

## 判据与停手条件
- **推进判据**：
  - 新报价必须绑定可核查的物料变动、汇率波动或阶梯起订量依据，缺口部分如实留白不臆测。
  - 报价正文与附件须写明适用型号、数量门槛、货币汇率前提、具体失效日期与锁价触发动作（如定金及包材确认节点）。
  - 每次实质沟通后须在 `os/bin/customer.py` 更新客户等级、报价状态与明确下一步推进节点。
- **停手条件**：
  - 未通过 公司事实主表及原件 `trade/company-profile/` 核清产品交付与账期边界，或未获得 PMC/采购与财务书面核算依据前，停止发送正式调价报价。
  - 涉及特殊账期、长期锁价、优先排产或让利让步但未经内部审批时，立即停止任何口头或书面承诺。
  - 严禁把历史年度或上一周期的过期汇率与成本规则直接当成当前可执行事实继续延用。

## 适用与不适用
- **适用**：
  - 原材料价格或结算汇率发生明确波动后，对已过有效期但尚未下单的历史报价发出正式调价通知。
  - 与成品直采或定制客户协商阶梯起订量摊薄、常规包材替代或短周期锁价窗口的报价推进阶段。
- **不适用**：
  - 已签署正式合同、收取定金并由 PMC/采购完成锁料的在手订单（不得随意单方加价，须按合同风险评审流程处理）。
  - 尚未通过 `os/bin/customer.py` 与多源交叉验证核清真实主体与业务渠道的匿名低信息询盘（应先收窄需求确认身份，不直接释放底价与锁价方案）。

## 可迁移教训（3 条）
1. **有效期与锁价前提是报价风控闸门**：每份报价都必须写清失效日期、数量门槛与定金锁料节点，消除无期限口头敞口。
2. **调价靠“真实依据 + 可选方案”，不靠情绪退让**：绝不承认前期“报高”或无依据降价，而是用 300 台升至 1000 台（示例）的阶梯摊薄与上市时间窗口把沟通拉回总成本与交付确定性。
3. **跨岗核算与审批先于对客承诺**：销售不可绕过 PMC/采购的物料排产边界与财务的结汇核算私自锁价，所有报价变更与依据必须回写 `os/bin/customer.py` 留痕。
