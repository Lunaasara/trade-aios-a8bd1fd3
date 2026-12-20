# 案例：阿里 RFQ 低信息只问最低价的资格化与保单接法

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：询盘
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
示例五金工具有限公司（虚构）的业务员甲（虚构）在阿里 RFQ 后台收到一条询价，来自南岚共和国（虚构）的「海湾工材贸易有限公司（虚构）」，联系人塔洛·维斯（虚构）。
询价信息极少：对方仅留下免费个人邮箱与一句“Quote best FOB price for CD-20 brushless drill and AG-115 angle grinder, qty 500 pcs（虚构）”。
页面中既无公司官网、主营渠道与合规标准说明，也未注明电池包规格与包装方式，属于典型的低信息比价型 RFQ。

## 常见错法
- 盲目抢答底价：未核验买方实体与规格基准，直接按最低配置报出极致低价，或把整套产品价目表当作附件全盘甩出。
- 单点武断放弃：看到免费个人邮箱与简短问价，直接判定为套价同行或无效线索，敷衍回两句后彻底搁置。
- 连番盘问轰炸：首封回复就抛出十余道涵盖验厂、年采购额、付款资信与技术细节的问卷，吓退仍在初步比选的买方。
- 渠道边界失控：只在平台即时聊天窗口口头报出价格、承诺交期或免样条件，未将核心商业要素转入邮件书面留痕。

## 后果
- 底价与利润空间过早暴露，后续买家一旦补充零售包装、特定插头或认证要求，卖方几乎失去合理调价余地。
- 误伤正在比选新供应商的实体批发商或区域渠道买家，让原本可转化为首单的合作机会白白流失给竞对。
- 缺乏配置与贸易术语基准的裸价，极易在打样或下订阶段引发“货不对板”或隐性成本扯皮，推高履约风险。

## 正确做法
1. 先查系统再建背调假设：通过客户卡 os/bin/customer.py 检索是否已有该主体或邮箱撞单记录，同时查阅公司事实主表及原件 `trade/company-profile/` 确认 CD-20 无刷电钻、AG-115 角磨机在目标区域的标准出口配置与认证边界。
2. 多源交叉核验并标明缺口：拆开核对联系人、邮箱前缀、职业社交主页、注册主体与官网快照，形成「低／中／高」置信度假设；查无信息的维度一律记为「暂无可查」，严禁臆测补全。
3. 当天接住并“先收窄再给价”：在 1 个工作日（虚构）内发出首回，先确认收到需求，不甩完整价格表，而是围绕渠道、合规与包装提出 3 个（虚构）轻量澄清问题。
4. 附带非正式区间价保住对话：为避免高意向买家因无价参考而流失，对 CD-20 无刷电钻给出 【示例金额已省略】（虚构）、对 AG-115 角磨机给出 【示例金额已省略】（虚构）的区间参考，并明确注明“非正式报价单，随配置与包装浮动”。
5. 引流邮件留痕并动态分层：待买家回复渠道与规格后，综合匹配度、采购意图、购买力、时间窗口、决策触达度与履约风险，完成价值 A/B/C/D 与温度 T1–T5 两轴分层并写入 os/bin/customer.py；后续正式报价与条款确认全部转入邮件书面留痕。
6. 沉默期用新增价值破冰：若 4 天（虚构）未获回复，不发空洞的“是否有更新”，而是补发一页纸规格对比或 TK-86 工具套装组合陈列建议，以新证据推动对方反馈。

## 对客话术骨架
### 首轮资格化与区间探路（英文骨架）
Subject: Inquiry for [Model 1: CD-20] & [Model 2: AG-115] – Quick Clarification for Accurate Quote

Hi [Buyer Name],

Thank you for contacting [Seller Company] regarding our [Model 1] and [Model 2] for [Quantity].

To avoid sending an inaccurate quote and to match the right configuration for [Target Market], could you briefly confirm three points?
1. What is your primary sales channel ([retail / wholesale / e-commerce / project supply])?
2. Which voltage, plug type ([e.g., battery pack option]), and compliance standard does your market require?
3. Is [Quantity] intended as a trial order or a regular batch, and what packaging ([color box / blow-molded case]) do you prefer?

For initial budgeting only (non-binding estimate, subject to final spec and packaging), standard configurations of [Model 1] typically fall within [Price Range 1] and [Model 2] within [Price Range 2] FOB [Port].

Once you share these details—along with your company website if available—we will send a tailored spec sheet and formal quotation within [Response Time]. Please also let us know if a bundled entry set like [Model 3: TK-86] fits your lineup.

Best regards,
[Sender Name] | [Seller Company]

### 沉默后价值补强跟进（英文骨架）
Subject: Spec Comparison & Packaging Options for [Model 1] / [Model 2] ([Quantity])

Hi [Buyer Name],

Following up on your [Quantity] inquiry for [Model 1] and [Model 2]. Attached is a one-page spec comparison covering battery configurations and drop-test packaging commonly selected by [Channel Type] buyers in [Region].

Could you share which tier aligns closer to your target positioning so we can finalize an exact quote for you?

## 判据与停手条件
- 资格化通过判据：买方明确回复了销售渠道、市场电压/认证要求或真实首单计划，且通过官网、工商信息或职业社交完成实体交叉核验（置信度达中/高）。
- 升级投入判据：买方主体真实且与 CD-20 无刷电钻、AG-115 角磨机或 TK-86 工具套装高度匹配，可投入正式配置方案、样品规划及选型对比材料。
- 必须停手条件：
  - 买方连续 2 轮（虚构）拒不透露任何渠道、实体或规格基准，仍只索要“无条件最低底价”时，停发阶梯底价与核心认证原件，降级为 C/R 观察并保留标准目录沟通。
  - 检索 os/bin/customer.py 发现同公司已有同事正在跟进时，立即停止独立报价，先做内部归属合并。
  - 未向后端核实实时库存前，停手承诺现货与锁库；涉及免费样品、账期、特殊折扣或赔付承诺且未经内部审批时，一律停手。
  - 严禁在沟通中点破查到的买方历史进口明细或旧供应商名称，严禁将规则猜测且无角色佐证的邮箱放入群发队列。

## 适用与不适用
- 适用：阿里 RFQ 或 B2B 平台收到的低信息询盘——仅有免费邮箱、缺少公司抬头与规格细节、首句直奔最低价的常规主推款或半定制款询价（如 CD-20 无刷电钻、AG-115 角磨机、TK-86 工具套装）。
- 不适用：
  - 信息完整且带有明确图纸、认证清单与贸易术语的详细 RFQ（应直接输出包含前提假设与术语权责边界的完整报价解释包，无需三问试探）。
  - 仅附带一张图片要求直接开立 PI，或询盘数量异常巨大却无背景佐证的线索（须先完成参数匹配或深度资质核验，严禁直接带价跟进）。
  - 已建立合作的老客户复购或年度复盘（应直接依据历史订单结构、补货周期与年度复盘框架对接）。

## 可迁移教训
1. 低信息比价先“定基准”再“给区间”：用 3 个轻量问题锁定渠道、合规与包装前提，配合非正式区间价稳住买方，既保住接单窗口又不暴露底牌。
2. 背调严格区分事实与假设：对个人邮箱和稀疏线索做多源交叉验证，缺口一律写「暂无可查」，以多维价值 A/B/C/D 与温度 T1–T5 两轴分层代替主观贴标签。
3. 每次触达都必须有新增价值：未回复时不机械催单，改用单页规格对比、包装测试摘要或 TK-86 工具套装搭售思路推进，并把正式报价与条款全部沉淀至邮件。
