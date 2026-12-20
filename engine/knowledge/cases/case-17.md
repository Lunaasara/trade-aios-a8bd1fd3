# 案例：证书未覆盖目标型号时的如实回应与推进

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：认证
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
- **买方背景**：凯尔达共和国（虚构）的连锁五金买手 Meridian Tool Imports Ltd.（虚构），采购负责人 M. Vance（虚构），属成品直采与区域零售渠道客户。
- **询盘内容**：拟采购 500 台（虚构）AG-115 角磨机及 200 套（虚构）TK-86 工具套装，来信索要目标市场“K-Safe 强制电气准入认证（虚构）”证书编号及覆盖型号清单。
- **我方现状**：销售经 公司事实主表及原件 `trade/company-profile/` 与内部合规团队核实后确认，现有证书 `KS-2099-01（虚构）` 仅覆盖 CD-20 无刷电钻，并不覆盖 AG-115 角磨机。
- **现场卡点**：买方同时在即时通讯工具催促“先发一张现有证书截图，型号清单后面再补”，要求当天给出准信。

## 常见错法
1. **拿已持证型号直接顶包**：把 CD-20 无刷电钻的 `KS-2099-01（虚构）` 证书发给买方，含糊回复“主力电动工具均已获证”，或暗示“同系列可通用”。
2. **在聊天工具口头拍板**：未经合规与后端确认，直接在即时通讯承诺“1 周（虚构）内免费补齐认证”或“出货时按非带电配件申报”。
3. **只说“没有”导致冷场**：机械回复“AG-115 暂无该认证”，既不说明差异边界，也不提供已获证替代款或扩证条件，将商机推给竞争对手。
4. **未做背调直接泄底**：尚未在 `os/bin/customer.py` 完成买方主体与渠道交叉核验前，就把未脱敏证书原件、内部测试成本或实验室完整报告打包外发。

## 后果
- **目的港扣货与索赔**：货物抵达凯尔达共和国（虚构）港口后，因实物铭牌型号与证书附页不符被查扣或退运，触发货款争议、违约赔偿及渠道信誉损失。
- **交期与利润双失控**：销售私下承诺的“免费加急补证”远超实际测试周期与费用，后端 PMC 无法按期排产，单笔订单利润被测试支出吞噬。
- **整单信任崩塌**：买方产品或合规角色核对证书明细一旦发现型号缺失，会直接否定我方诚信，连带失去 CD-20 无刷电钻与 TK-86 工具套装的成交机会。
- **交接无据可查**：口头绕过合规与跟单记录留痕，后续一旦引发售后或清关纠纷，无法追溯当时谁核准了该项风险交付。

## 正确做法（分步）
1. **先查客户卡与知识库，锁定主体与产品边界**
   - 通过 `os/bin/customer.py` 检索 Meridian Tool Imports Ltd.（虚构）的官网渠道、工商主体与历史记录，确认其属于成品直采还是定制买手。
   - 通过 公司事实主表及原件 `trade/company-profile/` 核实 CD-20 无刷电钻、AG-115 角磨机、TK-86 工具套装各自现行认证覆盖范围与交付边界。
2. **跨职能核清缺口、费用与最新法规**
   - 向合规与 QC 团队确认 AG-115 未入证的具体原因（如整机安全测试尚未覆盖），杜绝用历史经验代答目的港法规细节。
   - 核实按凯尔达共和国（虚构）最新有效规定办理扩证或新证的实际周期（如 6–8 周，虚构）与费用估算（如 USD 4,800，虚构）。
3. **严守渠道边界与脱敏纪律**
   - 在即时通讯中仅当天礼貌确认收悉并告知正式邮件回复时间点；所有合规说明、周期与商务条件全部回归邮件书面留痕。
   - 在买方身份尚未交叉确认前，仅释放脱敏后的证书覆盖摘要页，不外发完整证书原件、内部毛利结构或未核实承诺。
4. **如实拆解差距，并给出两条可落地推进路径**
   - **路径 A（保住近期上市窗口）**：如实告知 AG-115 暂不在 `KS-2099-01（虚构）` 覆盖内，主推已持证且可立即打样排产的 CD-20 无刷电钻，搭配不涉该主机认证的 TK-86 工具套装先接首单。
   - **路径 B（以量定证与有条件分摊）**：若买方坚持采购 AG-115，给出明确前置条件——单品起订量达到 1,500 台（虚构），或双方按比例分摊 USD 4,800（虚构）测试费并在后续达标订单抵扣。
5. **更新客户分层并设定小步确认节点**
   - 将买方渠道匹配度、认证卡点与阶段判断回写 `os/bin/customer.py`，刷新客户等级（价值 A/B/C/D 与温度 T1–T5 两轴）评估。
   - 在邮件末尾约定 3 个工作日（虚构）内的明确确认节点，推动客户在“先测路径 A”与“评估路径 B”之间二选一。

## 对客话术骨架（英文，变量用 [ ]）
> Subject: Compliance Coverage Update for [Target Model] & Ready-to-Ship Options - [Seller Company]
>
> Dear [Buyer Contact Name],
>
> Thank you for your inquiry regarding [Target Model] and [Companion Model] for [Target Market]. Before issuing a formal quotation, our compliance team verified the exact model list under our current [Certification Name] documentation.
>
> 1. Ready-to-Ship Coverage: Our valid certificate ([Certificate ID]) currently covers [Certified Model], which is available for immediate sampling and standard order scheduling.
> 2. Accurate Status of [Target Model]: At present, [Target Model] is not listed under [Certificate ID]. To protect your customs clearance and retail compliance in [Target Market], we never recommend shipping an unlisted model under another model's certificate.
> 3. Two Practical Paths Forward:
>    - Option A (Immediate Launch): Proceed first with [Certified Model] (covered by [Certificate ID]) alongside [Non-Regulated Model] to meet your [Target Launch Window].
>    - Option B (Dedicated Certification): If [Target Model] is essential to your assortment, adding it requires an estimated [Estimated Lead Time] and [Estimated Testing Cost]. At a confirmed volume of [MOQ Threshold], we can evaluate [Cost-Sharing or Rebate Terms] subject to final compliance verification.
>
> Could you let us know by [Follow-up Date] whether your team would like to review the [Certified Model] specification package first, or discuss the commercial terms under Option B?
>
> Best regards,
> [Sender Name]
> [Seller Company]

## 判据与停手条件
- **阶段推进判据**：内部已核清“哪款型号在证、哪款不在证、补证周期与费用门槛”，客户卡已完成主体与渠道交叉核验，且对客邮件给出了可二选一的明确下一步约定。
- **必须停手的条件**：
  - 尚未通过 公司事实主表及原件 `trade/company-profile/` 核清型号合规边界，或遇到凯尔达共和国（虚构）目的港认证规则变动而未核对最新有效规定时，立即停止发出任何合规确认或正式报价。
  - 未完成买方主体与真实渠道交叉核验前，停止释放完整证书原件、底价体系或全套定制方案。
  - 买方要求“借用他款证书出货”“低报或改品名规避查验”，或内部拟承诺未经审批的免费取证与包干清关时，立即停手并转交管理层与合规复核。

## 适用与不适用
- **适用场景**：买方已明确目标市场与具体型号并要求核验准入认证，但我方现有证书仅覆盖部分主力型号、拟采型号尚未入证的 B2B 询盘推进与报价前书面澄清。
- **不适用场景**：
  - 买方仅发来模糊全线询价而未说明目标市场与渠道（应先提澄清问题收窄范围，不直接展开认证与底价谈判）。
  - 目标型号因核心结构与目标市场强制法规冲突、短期内根本无法通过测试（应直接判定不适配并终止该项目投入）。

## 可迁移教训（3 条）
1. **如实划清“已覆盖”与“未覆盖”边界，不拿旧证赌清关**：在目的港认证等高变动与强监管领域，模糊承诺等于把不可控索赔埋进首单；坦诚说明缺口反而能建立专业背书。
2. **用“替代方案 + 有条件路径”代替单调拒绝**：面对证书缺口时，先用已持证型号接住当前采购窗口，再把扩证成本转化为阶梯起订量或合作门槛的商务谈判筹码。
3. **高风险承诺一律收归邮件与多方核验门控**：即时通讯只做轻量协调，凡涉及认证范围、测试周期、费用分摊与交付条件，必须经内部核实后以邮件书面留痕，并将关键事实回写客户卡。
