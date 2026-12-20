# 案例：经销商首单索要独家代理时的有条件回应

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：谈判
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
- 卖方为示例五金工具有限公司（虚构），主营 CD-20 无刷电钻、AG-115 角磨机与 TK-86 工具套装。
- 买方为维兰德联邦（虚构）五金渠道商 Meridian Hardware Distribution Ltd.（虚构），由采购经理 K（虚构）对接。
- 双方尚处首次询盘推进阶段，买方提出：若首单采购 300 台（虚构）CD-20 无刷电钻、200 台（虚构）AG-115 角磨机及 150 套（虚构）TK-86 工具套装，卖方必须签署为期 24 个月（虚构）的全品类全国独家代理协议，否则暂不下单。

## 常见错法
1. **为抢首单越权答应**：未查核客户资质与内部审批红线，就在电话、展台或邮件中口头承诺独家保护或草率发出排他条款。
2. **生硬回绝不给路径**：直接回复“我司不对首单客户开放独家”，或空泛保证“不会乱卖给当地同行”，既未回应顾虑也未提供替代方案。
3. **单点拉锯不做条件交换**：只围绕“给不给独家”僵持，未将其拆解为地域、品类、期限、起订量、预付比例与考核退出机制。
4. **未查合规即谈渠道锁死**：未核实目标市场认证边界及买方真实覆盖能力，便按对方口径起草形式发票或代理条款。

## 后果
- **市场机会被低量锁死**：650 台套（虚构）首单无法覆盖全国渠道，一旦授予长期全品类独家，卖方将丧失该国其他买手的开发权。
- **资金与履约双重被动**：未经背景核查与管理层批准放权，极易引发后续串货纠纷、违约争议或买方以“保护不足”为由拖延尾款。
- **高意向客户提前流失**：机械拒绝会让渠道商误以为卖方缺乏长期合作诚意，直接放弃测试样品与试单验证。

## 正确做法
1. **先查档核边界，守住审批门控**：
   - 通过 `os/bin/customer.py` 核实并完善买方档案，确认其渠道类型、当地分销网络及背景核查（KYC）状态。
   - 通过 公司事实主表及原件 `trade/company-profile/` 核对 CD-20 无刷电钻、AG-115 角磨机与 TK-86 工具套装在目标市场的认证合规边界、产能排期及独家代理审批底线。
2. **识别潜台词，拆解排他诉求**：
   - 买方首单要独家的核心顾虑，往往是担心前期投入样品测试与渠道推广后，卖方转头以更低价向同区域同行供货。
   - 将“全国长期独家”拆解为五个可控变量：保护产品范围、地域范围、保护期限、生效门槛（首单量与预付款）、复审考核与退场条款。
3. **经内部审批后，给出两阶梯条件交换方案**：
   - **方案 A（试单期有限锁价与渠道窗口，优先推进）**：首单按现汇预付 40%（虚构）定金锁定排期，卖方提供 90 天（虚构）试销窗口保护——期间不对该国新开同级买手报价 CD-20 无刷电钻与 TK-86 工具套装，换取首单落地与终端反馈数据。
   - **方案 B（附考核指标的阶段性独家）**：若买方坚持正式独家，须将首单量提升至 1,500 台套（虚构），明确年度最低采购额 300,000 示例币（虚构），范围限定于单一主力型号（如 CD-20 无刷电钻），并绑定季度销量未达标自动转为非独家的退出条款。
4. **书面同口径发盘与明确下一步**：
   - 随邮件附上便于内部转发的条款对比摘要，写明方案有效期（如 7 天（虚构））、明确除外责任及下一步确认节点，不泄露其他客户名称或内部利润空间。

## 对客话术骨架
Dear [Buyer Contact Name],

Thank you for sharing your initial order plan for [Model List / Product Range] and your market development target in [Target Territory].

We understand your concern about protecting your upfront channel and testing investment before introducing [Product Name] locally. At the same time, under our company policy, a formal [Proposed Term] countrywide exclusive agreement cannot be approved directly on a first trial order without verified sell-through volume and mutual commitment.

To support your launch without delaying your initial stock plan, our management can offer two conditional paths for your review:

- **Option A (Trial Protection Window — Recommended):** Proceed with your trial order of [Trial Quantity] units under [Payment Terms]. In exchange, we will grant a [Trial Window] market-testing window during which we will not quote [Specified Models] to new distributors in [Target Territory], allowing both sides to verify certification fit and sell-through speed.
- **Option B (Conditional Phased Exclusivity):** If your team requires a formal exclusivity addendum from day one, the scope would start with [Designated Model / Channel] only, subject to an initial MOQ of [Higher MOQ] units, an annual minimum commitment of [Annual Target Amount], and a [Review Period] review clause under which the status automatically reverts to non-exclusive if milestones are missed.

This proposal remains valid until [Validity Date]. Please let us know by [Decision Deadline] which option aligns better with your internal plan, and share a brief overview of your current distribution coverage in [Target Territory] so we can prepare the corresponding draft terms for final internal approval.

Best regards,
[Sender Name / Title]
[Seller Company Name]

## 判据与停手条件
- **推进判据**：
  - 买方愿意披露其在目标市场的现有分销覆盖情况与合理采购预测，不回避量化考核指标。
  - 买方接受以“首单数量、预付比例或有限试单窗口”替代无条件长期独家，并同意设定复审节点。
- **停手条件**：
  - 未完成 `os/bin/customer.py` 客户建档核验与 公司事实主表及原件 `trade/company-profile/` 合规底线查询前，立即停止口头或书面给出任何排他或渠道保护承诺。
  - 买方拒绝提供基础资质信息、拒设最低销量考核或退出机制，仍坚持首单即签多年全品类绝对独家时，停止在排他条款上让步，改报标准非独家试单条件或礼貌终止该议题。
  - 正式独家协议、渠道保护备忘录及任何超出标准付款条款的约定，未获管理层与风控/财务书面审批前，严禁发送可签署合同或形式发票。

## 适用与不适用
- **适用**：新开发经销商、区域分销商或连锁买手在首单、试单或市场导入期提出独家代理、区域封锁或渠道排他诉求的谈判场景。
- **不适用**：
  - 已有稳定复购记录的老客户续签年度代理协议（应结合年度复盘八项要素与历史履约数据重新核定指标）。
  - 纯买断型 OEM/ODM 定制开模项目（应走模具归属、知识产权与专属型号界定条款，而非通用经销独家）。
  - 买方仅做一次性现货比价且无长期分销意愿的常规询盘。

## 可迁移教训
1. **把“给不给独家”变成“拿什么换保护”**：独家权是卖方最稀缺的渠道筹码，必须拆解为产品范围、地域、期限、门槛与退出机制五要素，与起订量、预付比例和年度目标形成对等交换。
2. **用有限试单窗口替代一步到位签约**：首单阶段用短周期报价保护窗口回应买方防串货顾虑，既能促成试单启动验证，又避免低门槛锁死整个目标市场。
3. **跨权条款先走门控，话术保持克制透明**：独家代理属于管理层审批事项，一线销售严禁口头拍板；用结构化两选一方案与明确有效期推进，比空泛承诺或生硬拒绝更能筛选出真正有实力的经销商。
