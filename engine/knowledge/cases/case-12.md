# 案例：客户邮件突然更换收款账户的诈骗识别与拦截流程

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：付款
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
核心结论：凡在交易邮件中突然收到“更换收款账户”通知或指向陌生第三方账户的水单，一律按高风险邮件诈骗处理，立即冻结一切履约动作，完成独立渠道二次核验与财务实际入账确认前绝不推进。

`示例五金工具有限公司（虚构）`向`艾兰迪亚（虚构）`买方`北麓五金贸易有限公司（虚构）`（采购联系人`林恩·霍尔特（虚构）`）确认了正式形式发票（PI），订单包含 `CD-20 无刷电钻` 600 台（示例）、`AG-115 角磨机` 400 台（示例）与 `TK-86 工具套装` 250 套（示例），总额 84,000 虚构币（示例），约定预付 30% 定金（25,200 虚构币，示例）。PI 发出后第 3 天（示例），销售收到一封沿用原对话主题的邮件：发件域名为 `northr1dge-tools.invalid`（仅将原域名 `northridge-tools.invalid` 中的字母替换了一个数字），以“财务审计与银行接口升级”为由，要求将原定结余款项或前期多付样品抵扣款改汇至一家名为`新港离岸结算有限公司（虚构）`的第三方账户，并随信附上一张与签约买方名称不符的汇款水单，催促当天内书面确认新账户并立即启动备料排产。

## 常见错法
- 只看邮件标题沿用旧线程、落款签名相同就直接回复确认，未逐字符核对发件人完整域名及历史通讯记录。
- 收到水单即默认款项已安全入账，未等财务核实实际到账便提前安排备料、排产或放单。
- 客户邮件提出更换第三方或离岸账户收付款时，销售未经财务与合规书面审批便私下答应通融。
- 仅在即时通讯工具里口头核对或回复“收到”，未另行通过可靠渠道二次核验，也未回归正式邮件书面留痕。

## 后果
- 资金一旦误转入或错认诈骗方控制的第三方离岸账户，货款极难追回，同时造成已投入的物料采购、产线排期及船期延误损失。
- 买方、付款方、发票抬头与银行入账记录不一致，引发出口单证核销受阻与财务合规风险，甚至牵连后续正常回款。
- 买卖双方因真伪争议陷入归责僵局，信任严重受损，直接导致该客户后续复购流产。

## 正确做法（分步）
1. 立即冻结不可逆动作：发现“更换收款账户”指令或陌生账户水单后，第一时间暂停备料、排产、订舱、退汇与放单，不在原可疑邮件上直接点击回复。
2. 调取底座记录比对：先通过客户卡 `os/bin/customer.py` 检索`北麓五金贸易有限公司（虚构）`的历史往来邮箱、既定电话/视频联系方式、签约主体与历史付款路径；再通过公司事实主表及原件 `trade/company-profile/` 确认公司账户风控红线与出口单证一致性要求。
3. 核查发件异常与独立二次核验：逐字比对发件域名与客户卡留存域名是否完全一致；绕开可疑邮件线程，改用客户卡留存的原始电话或视频会议渠道直接联系`林恩·霍尔特（虚构）`，对收款账户变更或付款路径异常执行防诈骗二次核验。
4. 执行七项主体一致性核查：对照核验买方、付款方、收货人、进口商、发票抬头、银行入账记录与出口单证是否完全一致；涉及任何第三方或离岸账户代收代付，必须先报财务与合规书面审批，审批未过一律拒绝。
5. 另起正式邮件书面留痕：向客户卡核验无误的原始邮箱另起新邮件，正式声明我方收款与结算账户仅以原确认 PI 为准、不接受未审批的账户变更，并明确财务确认资金全额实际到账后方起算交期。
6. 复盘与规则更新：核实本次异常为仿冒域名诈骗后，将伪造域名、话术特征及拦截结果登记至客户卡，提醒买方同步排查其邮箱安全。

## 对客话术骨架（英文，变量用 [ ]）
### 场景一：发现可疑更换账户邮件后，另起邮件发往客户已核验的原始邮箱进行二次核验
Subject: Urgent Verification Required: Settlement Account Security Notice for [PI Number]

Dear [Buyer Contact Name],

We received an email claiming to change the settlement account under [PI Number] for [CD-20 / AG-115 / TK-86] from a slightly different sender domain ([Suspicious Domain]). To protect both [Buyer Company] and [Seller Company], we have placed all account updates and payment actions on hold.

Please note that [Seller Company] never changes designated bank or settlement details via an unverified email thread, and all parties (buyer, payer, invoice title, and bank record) must remain consistent under our compliance rules.

Could you please confirm with us via our previously verified phone number ([Verified Phone Number]) or a brief call today whether your finance team initiated any change? Meanwhile, please rely strictly on the account details stated on our signed [PI Number].

Best regards,
[Sales Representative]
[Seller Company]

### 场景二：对方附来非匹配主体水单并催促排产时的停手回复
Subject: Payment Verification & Production Hold Notice for [PI Number]

Dear [Buyer Contact Name],

Thank you for sending the remittance slip for [PI Number]. Before we can release materials or schedule production, our finance and compliance check requires two confirmations:

1. The payer name on the slip ([Third-Party Payer Name]) differs from [Buyer Company] on our formal [PI Number], which requires written compliance approval and relationship clarification.
2. Under our standard export control policy, a bank slip serves as a remittance reference only; production lead time starts only after our finance team confirms the actual receipt of cleared funds into our verified account ([Verified Bank Account Ref]).

Please provide the payer relationship explanation by email so we can submit it for internal review, and we will confirm the exact production schedule once funds arrive.

Best regards,
[Sales Representative]
[Seller Company]

## 判据与停手条件
- 风险识别判据（命中任一条即判高风险）：
  - 发件人完整域名与客户卡 `os/bin/customer.py` 历史记录存在字母替换、增减或拼写伪装。
  - 邮件突然提出更改既定收款/退款账户，且新账户指向与买方主体无关的第三方或离岸实体。
  - 对方以“审计加急、系统升级”等理由催促当天处理，同时回避电话、视频等独立渠道二次核验。
  - 随附水单上的付款方、收款方与原 PI 买方名称、发票抬头不一致。
- 不可越过的停手条件：
  - 未通过客户卡既定独立渠道完成防诈骗二次核验前，停止一切账户变更确认与资金划转。
  - 财务确认资金实际到账前，绝不凭银行水单启动备料、排产、订舱或放单等不可逆动作。
  - 第三方或离岸账户未获财务与合规书面审批前，一律拒绝并暂停履约推进。
  - 未通过 `os/bin/customer.py` 与 公司事实主表及原件 `trade/company-profile/` 核实背景与底线前，禁止在即时通讯工具或邮件中作出任何口头变通承诺。

## 适用与不适用
- 适用场景：B2B 外贸交易中，PI 发出后、定金或尾款结算及退汇抵扣环节，邮件突然出现更换收款账户请求、第三方离岸账户指令或非匹配主体水单催产的场景。
- 不适用场景：尚未进入报价与 PI 确认的初期开发阶段；或已提前完成客户背景核查及财务合规书面审批、且买方与代付主体关联文件已完整备案的既定集团统付账户常规对账（仍须严守确认到账后方可执行交付的底线）。

## 可迁移教训（3 条）
1. 账户变更必走独立渠道二次核验：凡邮件涉及收款账户、付款路径或退汇对象变更，绝不单凭回复原邮件确认，必须用客户卡留存的独立电话或视频渠道复核并回归正式邮件留痕。
2. 水单只作参考，实际到账才是红线：任何紧急催单理由都不能替代财务实际入账确认，未确认资金实收前不启动任何备料、排产或放单动作。
3. 主体一致与审批门控不可绕过：买方、付款方、收货人、发票抬头、银行入账记录与出口单证必须全链条一致，任何偏离原主体的临时变更未获财务与合规书面审批一律停手。
