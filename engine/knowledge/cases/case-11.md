# 案例：信用证单证不符点拒付风险的事前审证与事后补救

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：付款
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
- 买卖主体与银行：卖方为示例五金工具有限公司（虚构），买方为示例港湾建材进出口公司（虚构，位于示例半岛国），开证银行为示例第一商业银行（虚构）。
- 交易标的与条款：买方在首单后转入第二单合作，采购 CD-20 无刷电钻 600 台、AG-115 角磨机 400 台与 TK-86 工具套装 200 套，合同总额 48,000 示例币，由示例东港发往示例西港。
- 来证隐患：买方将付款方式改为 60 天远期信用证，正本出现三处风险点——开证申请人名称与签约买方不一致、规定“装运后 5 日内交单且禁止分批装运”、要求提供未列入合同的特殊清关证书。
- 事态恶化：业务员未审证即安排发运，制单时又出现型号规格与发票抬头不符；开证行发出 2 项单证不符点拒付通知，买方借机拖延承兑并要求整体折价 15% 才肯接受不符点。

## 常见错法
- 收到信用证只核对总金额与最迟装运期，未通过客户卡 os/bin/customer.py 核对主体一致性，也未通过公司事实主表及原件 `trade/company-profile/` 核验远期资金成本与单证合规边界。
- 轻信买方在即时通讯工具上的“先出货、后改证”口头承诺，未在邮件书面留痕并取得银行修改书即启动备料、排产与订舱。
- 遭遇不符点通知与买方压价 15% 时，未经财务与管理层审批直接承诺无条件降价息事宁人。
- 试图通过倒签单据、低报货值或私下更改发票抬头来掩盖不符点，或在承兑及款项未落实前提前寄出清关核心文件。

## 后果
- 开证行保留正式拒付权，60 天远期回款周期失控，卖方需额外承担银行不符点扣费、目的港滞港堆存费及资金占用损失。
- 无依据让利 15% 严重击穿价格锚点，破坏后续多批次补货与年度复购谈判基准。
- 若采取倒签或虚假制单操作，将直接触碰外贸合规红线，引发银行信用受损甚至货款全损风险。

## 正确做法（分步）
### 一、事前审证与门控（收到草本/正本后、备料订舱前）
1. 核验主体与审批边界：通过客户卡 os/bin/customer.py 核对签约买方、收货人、进口商、发票抬头与开证申请人完全一致；通过公司事实主表及原件 `trade/company-profile/` 核算 60 天远期信用证资金成本并核对产品合规单证范围，远期条款须先获财务与管理层书面审批。
2. 拆解同口径要素与软条款：逐项排查装运后交单期（预留 15–21 日制单与寄单缓冲，拒绝 5 日极短窗口）、分批与转运约定、产品型号描述、包装公差、验货费用归属及卖方无法掌控的清关软条款。
3. 邮件书面改证并停手等待：将需修订条款整理为对照清单通过邮件发给买方；电话沟通后须在当天发出书面纪要，在银行正式修改书送达前严禁启动备料、排产与订舱。
### 二、事后不符点补救（已出运并遭遇拒付通知时）
4. 冻结放单与核查控货权：第一时间核对货物航程、到港状态与提单流向，暂停寄送任何补充清关单据或保函，坚守“未确认有效承兑或实际付款安排绝不放单”底线。
5. 分类核实不符点并客观举证：逐条对比信用证条款与实际单据，区分可由我方重制单据并电提补正的文书偏差，与必须由买方出具接受函的实质不符点，向买方及银行坦诚说明偏差但不隐瞒、不造假。
6. 用条件交换化解借机压价：明确拒绝 15% 无条件折价，按“买方业务影响 + 客观事实 + 单一明确动作”发出书面方案——由我方承担银行不符点扣费及重制单据邮费，或将部分货款转为现汇预付以换取小额运费/包装补贴，并绑定明确答复期限。
7. 复盘沉淀为客户卡门控：回款闭环后，在客户卡 os/bin/customer.py 记录本次审证漏项、改证耗时、不符点类型与处理结果，把新约束固化为该客户后续订单的强制审证检查项。

## 对客话术骨架（英文，变量用 [ ]）
### 骨架 A：事前审证请求改证（用于排产前）
Subject: L/C No. [L/C Number] Amendment Request for Order [PI Number] – Schedule & Document Alignment

Dear [Buyer Contact Name],
Thank you for issuing L/C No. [L/C Number] covering [Product Models & Quantities]. To protect your [Target Arrival Window] at [Destination Port] and prevent bank discrepancies upon shipment, our compliance review identified three items requiring amendment before we lock production:
1. Applicant name must match the contracted buyer [Contracted Buyer Name] on PI [PI Number].
2. Extend the document presentation period from [5 days] to [15–21 days] after shipment date, and allow partial shipment if needed.
3. Remove [Unverified Certificate Name], which falls outside standard export compliance scope for [Product Models].
Please arrange the official bank amendment by [Target Date]. Once received, we will confirm our production and booking schedule on the same business day.

### 骨架 B：事后不符点澄清与条件交换（用于买方借机压价时）
Subject: Resolution Plan for L/C No. [L/C Number] Discrepancies – Order [PI Number]

Dear [Buyer Contact Name],
Regarding the [2] discrepancies raised under L/C No. [L/C Number], we attach the line-by-line comparison with PI [PI Number] and [Inspection Report Reference] confirming that all shipped goods ([Product Models]) fully meet agreed specifications and tolerances.
Because product quality and shipment scope are unaffected, we cannot accept a [15%] across-the-board price reduction. However, to help your team avoid demurrage at [Destination Port], we propose two clear options:
- Option A: We absorb the bank discrepancy fee of [Fee Amount] and courier corrected invoices upon your formal discrepancy waiver to [Issuing Bank].
- Option B: Switch [Deposit Percentage]% of the invoice value to wire transfer prior to document release, with the remaining balance settled against revised terms, plus a one-time [Freight/Packaging Allowance] credit on your next confirmed order.
Please confirm Option A or B in writing by [Deadline Date] so we can instruct our bank immediately.

## 判据与停手条件
- 主体一致性门控：签约买方、开证申请人、收货人、进口商、发票抬头及银行付款方任一不匹配且缺乏书面合规说明时，立即停手并提交财务与合规审批。
- 软条款与单证边界：出现极短交单期、禁止合理分批、卖方无法获取的清关证明，或买方单方验货签字才能生效的条款时，未收到银行正式改证函前禁止备料、排产与订舱。
- 账期与放单红线：远期信用证未完成现金流评估及管理层书面审批前不予接单；银行有效承兑未落地或财务未确认实际到账前（银行水单仅作参考），严禁放行正本单据或货权。
- 合规底线：任何情况下禁止以倒签、低报货值或伪造单证来规避不符点。

## 适用与不适用
- 适用场景一：首次使用或转用即期/远期信用证结算的 B2B 出口订单，在接证阶段拦截主体偏差与软条款风险。
- 适用场景二：货物已出运但因单证不符点引发银行拒付预警，或买方借不符点拖延承兑与大幅压价时的补救谈判。
- 不适用场景一：全额现汇预付且无需经过银行审单交单的常规订单。
- 不适用场景二：买方已进入破产清算、涉嫌蓄意商业欺诈需直接走法律追偿与信用保险理赔，或因产品实质性质量缺陷引发的售后索赔谈判。

## 可迁移教训（3 条）
1. 事前审证与审批前置决定回款安全：把主体核验、交单缓冲期、清关单证边界与远期资金成本全数卡在备料排产之前，不以口头承诺替代银行正式改证函。
2. 不符点谈判必须坚持条件交换而非单向让利：先用客观凭证把“单证文字偏差”与“货物实际履约”剥离，再以费用分摊或付款加速换取买方接受不符点，绝不接受无依据的大幅折价。
3. 书面留痕与控货底线不可动摇：所有改证、费用减免与放单条件均须回归邮件留痕，严守“未确认银行有效承兑或款项实际到账绝不放单”的停手线，并将每次卡点沉淀入客户卡规则。
