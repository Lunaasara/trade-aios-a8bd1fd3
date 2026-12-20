# 案例：客户要求将 T/T 30% 定金改为 O/A 60 天账期的风控评估与回应

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：付款
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
- 卖方：示例五金工具有限公司（虚构），主营 CD-20 无刷电钻、AG-115 角磨机与 TK-86 工具套装。
- 买方：星屿五金分销公司（虚构），位于维兰德联邦（虚构），采购负责人为莫林（虚构）。
- 交易背景：双方就首笔混合试单完成前期技术对接，拟采购 CD-20 无刷电钻 500 台（虚构）、AG-115 角磨机 400 台（虚构）及 TK-86 工具套装 300 套（虚构），总货值 USD 42,500（虚构），含买方定制彩盒与机身铭牌，原报价基准为 FOB 港口（虚构）现汇价、T/T 30% 定金加 70% 出货前付清。
- 客户诉求：进入确认形式发票（PI）阶段后，莫林（虚构）在即时通讯工具提出因当地渠道回款变慢，要求把付款条款直接改为 O/A 60 天（货到目的地后 60 天付清全款），同时维持原现汇单价且不提供额外担保。
- 风险初判特征：本次交易兼具“新客户首单”“含定制彩盒与铭牌物料”及“即时通讯端临时改账期”三重高敏信号，属于典型高风险付款变更请求。

## 常见错法
- 未查先允或口头松口：未核对客户台账与成本底线，就在即时通讯工具里随口回复“可尝试向管理层申请”或先答应免收定金以求快签。
- 现汇价与账期价混算：直接按 T/T 30% 定金的现汇基准单价承接 O/A 60 天，未分开核算资金占用成本、汇率波动及信用保险费用。
- 忽视首单与定制风险：未做客户背景核查（KYC）、未核验付款主体一致性，也未识别定制彩盒与铭牌物料一旦弃单后的专有沉没成本。
- 误判索要 PI 信号或轻信水单：把买方“先开 PI 走流程”误判为即将打款而提前备料，或仅凭汇款水单即安排生产。
- 陷入单点拉锯：只围绕“同意或拒绝 O/A”二选一争执，既不拆解买方真实卡点（备货资金压力），也不设计条件交换与可内部转发的书面方案。

## 后果
- 货款与垫资双重失控：一旦在无信用保障下发货，买方若逾期或拒付，卖方不仅面临 USD 42,500（虚构）坏账风险，还将自行吞下前期物料采购、生产与定制包材沉没成本。
- 谈判锚点全面失守：销售的模糊松口会让买方把“现汇低价 + 60 天纯赊销”当成默认起点，后续极难拉回定金条款，甚至诱发“先出货、后压价”的二次砍价。
- 合规与交付链卡死：未经财务与管理层审批的账期条件无法通过内部风控排产，若再出现第三方代付或清关滞港责任不清，将直接导致单证受阻与交期违约。
- 复盘与机制缺失恶化：若不把本次应对沉淀为固定门控，同类压账期话术会在其他新客户跟进中重复发生，持续拉高团队应收账款与坏账率。

## 正确做法（分步）
1. 先查证再回应：先通过客户卡 os/bin/customer.py 核查星屿五金分销公司（虚构）的来源渠道、跟进阶段与关联实体记录，再通过公司事实主表及原件 `trade/company-profile/` 确认产品最新成本、认证范围及账期审批边界。
2. 开展同口径与风险体检：核实双方讨论的贸易术语、配置、包装公差、质保与目标市场认证完全一致；评估首单金额、定制物料占比、贸易推荐方成立年限、买方历史进口记录及信用保险可批额度，并将“首单全额 O/A 60 天 + 定制包材”判为高风险。
3. 核验付款主体并完成内部审批：在未获得书面批准前不作任何口头让步；明确要求买方、付款方、收货人、进口商与发票抬头一致，并将可行的分批减压方案与含资金成本的账期报价提交财务与管理层书面审批。
4. 收归正式邮件并给出条件交换方案：停用即时通讯工具谈核心付款条款，改发结构化、便于买方采购向内部决策层转发的正式邮件，拒绝无担保 O/A 60 天，同时提供两条对等路径：
   - 方案 A（保现汇价、分批降压）：维持原现汇单价与 T/T 30% 定金加 70% 出货前付清，允许将 TK-86 工具套装 300 套（虚构）拆为两批交付（首批 150 套，虚构），降低买方首单现金占用与库存风险。
   - 方案 B（先审信、有条件过渡）：若买方确需账期，须先补齐 KYC 资料并通过信用保险额度审批；批复后仍须预付 30% T/T 定金锁定产能与定制包材，尾款在核定额度内采用加计资金与信保成本（示例 3.2%，虚构）的过渡账期价，而非原价 O/A 60 天。
5. 明确起算节点与到账门控：邮件与 PI 中写明报价有效期、分批交期及各自启动条件；即便后续收到银行水单，仍须待财务确认款项实际到账且书面确认包装印稿后，方可执行备料与排产。
6. 跟踪决策卡点并复盘沉淀：若买方内部评估后沉默，按“是否送达、内部审批卡顿、现金流压力或合规疑虑”顺序排查，不机械催单；若最终卡单或输单，按首次来源、条款推进度与失分点写入复盘并固化新门控。

## 对客话术骨架（英文，变量用 [ ]）
适用说明：用于承接即时通讯工具中的 O/A 请求并收归正式邮件，便于买方采购直接向上级或财务转发。
Subject: Structured Payment & Shipment Options for [Quote Reference] – [Buyer Company]

Dear [Buyer Contact Name],

Thank you for reviewing [Quote Reference] for [Product Models, e.g., CD-20 / AG-115 / TK-86] and sharing your team's cash-flow priorities for this launch.

Our quoted unit prices under [Quote Reference] are based strictly on [Base Payment Terms, e.g., T/T 30% deposit + 70% before shipment] and [Incoterm & Port]. Because this is an initial order involving [Custom Packaging / Artwork], our internal risk policy does not allow shifting directly to [Requested Terms, e.g., O/A 60 days] at cash-basis pricing without formal credit-insurance approval.

To help ease your upfront cash outlay while keeping terms clear for your internal approval, we have prepared two actionable options:

- Option A (Keep Cash-Basis Pricing, Split Delivery): Retain the current unit prices and [Base Payment Terms], while splitting [Split Item, e.g., TK-86] into [Batch Count] shipments ([First Batch Qty] sets in Batch 1) so your team only funds immediate sell-through volume.
- Option B (Credit-Approved Transition Terms): Upon completing our standard KYC check and receiving credit-insurance coverage for [Buyer Company], we can maintain a [Minimum Deposit]% T/T deposit to lock production and custom materials, and apply [Approved Balance Terms] to the approved balance at a [Financing Uplift]% pricing adjustment to cover financing and coverage costs.

Please note that both options are valid until [Quote Validity Date]. Production lead time ([Lead Time Days] days) begins only after we receive the signed PI, written confirmation of packaging artwork, and actual bank receipt of the deposit. All invoices, shipping documents, and remitting accounts must stay under [Buyer Company].

Could you let us know by [Target Reply Date] which option aligns better with your internal plan, or send over your KYC registration details if you would like us to initiate the credit check for Option B?

Best regards,
[Seller Contact Name]
[Seller Contact Title]
[Seller Company Name]

## 判据与停手条件
- 审批门控停手：未完成客户背景核查（KYC）、信用保险额度评估以及财务与管理层书面审批前，严禁口头或书面承诺 O/A 账期、降定金或免担保放货。
- 高风险拒单判据：凡首单要求全额 O/A 60 天、订单含定制化产品或专有包材、贸易推荐方成立时间过短，或条款要求卖方承担目的地清关及滞港全部风险，默认判为高风险并直接拒绝。
- 主体一致停手：买方、付款方、收货人、进口商、发票抬头与银行入账主体任一不一致（如提出第三方或离岸账户代付），未获财务与合规书面批准前立即暂停推进。
- 实收到账停手：财务确认定金实际入账前，绝不启动备料、排产、订舱或放单；买方传回的银行水单仅作汇款参考，不等于资金到账。
- 早期 PI 信号判据：买方仅在初期索要形式发票但无明确付款时间表与到账安排时，仅视为条款确认节点，不视作可启动备料的成交信号。
- 规格与表述停手：定制包装印稿与关键规格未获书面确认前不计入交期起算点；严禁在邮件中泄露内部采购成本或毛利结构，严禁虚构管理层特批或虚假紧迫感催促下单。

## 适用与不适用
- 适用情形：首单或合作初期试单客户要求改为赊销/到货付款；大额、含定制包材或高资金占用订单的账期评估；即时通讯工具中出现的非正式压款试探。
- 延伸适用情形：买方在执行期要求改为远期信用证、凭提单副本放单或绑定下游项目回款再付款时，同样适用本卡的尽调、现金流承压评估与书面审批流程。
- 适用前提：卖方已通过 公司事实主表及原件 `trade/company-profile/` 与 os/bin/customer.py 核清产品底价、认证边界及客户历史状态，且内部具备明确的财务授信与信保评估流程。
- 不适用情形：已签署正式年度授信协议、过往履约零逾期且在有效信用保险额度内的成熟复购大客户（此类情形按既定年度账户复盘与已批授信额度执行）。
- 不适用情形：因我方前序交付出现质量瑕疵、交期延误或单证错误引发的索赔谈判，或买方已明确取消采购意向（此类情形应分别转入售后补救闭环或礼貌归档，而非用账期让步掩盖问题）。
- 边界说明：本卡仅覆盖付款条件风控评估与条款重构，不替代产品技术选型、合规认证归责或独立法律合同审阅。

## 可迁移教训（3 条）
1. 账期本质是授信而非普通降价：现汇价与账期价必须分开核算，任何账期让步都属于资金与坏账风险敞口，必须经 KYC、信保评估与书面审批三道门控，绝不由销售当场拍板。
2. 用条件交换替代无底线让步：面对“改 O/A”压力时，不直接争论“行不行”，而是把对方诉求拆成现金流与风控两个维度，以“分批出货降首付”或“先审信 + 留定金 + 调价格”提供体面台阶。
3. 正式条款全部邮件留痕且严守实收底线：核心付款条件、主体一致性与交期起算点须通过可内部转发的邮件与 PI 锁定，并始终贯彻“水单不等于到账、未实收不排产”的不可逆动作红线。
