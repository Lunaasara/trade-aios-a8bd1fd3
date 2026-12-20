# 案例：客户合同暗藏无限责任与高额违约金条款的分级与必谈字段

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：合同
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
示例五金工具有限公司（虚构）与示例甲国（虚构）的示例星辉进口有限公司（虚构）洽谈首笔订单，采购产品为 CD-20 无刷电钻、AG-115 角磨机与 TK-86 工具套装，订单总额 85,000 美元（虚构）。
买方采购经理陈某（虚构）发来一份 18 页（示例）的标准采购协议，要求我方业务员林某（虚构）在 48 小时（示例）内盖章回传，否则暂缓开立信用证。
林某通读附件细则后发现，合同将“无限责任”与“高额违约金”埋在免责与交期附则中：
- 无限责任：要求卖方赔偿买方及下游终端的一切直接损失、间接利润损失、市场罚金与全额召回费用，且不设赔偿上限。
- 高额违约金：约定交期每延迟 1 天按合同总额 2%（示例）扣款且无累计封顶，同时大幅缩窄不可抗力免责范围，并允许买方在出现局部瑕疵时单方扣留全部尾款。

## 常见错法
- 只核对首页单价、数量与付款方式，未逐条排查附件中的责任封顶与违约金公式，便顺从买方催促直接签字盖章。
- 在即时通讯软件中口头安抚“交期一定可控、有事好商量”，误以为非正式沟通能替代或缓冲书面合同条款。
- 发现严苛条款后情绪化拒签或全盘删改，未作分级处理，把核心底线与次要行政条款混为一谈，导致谈判僵局。
- 跳过客户历史背调与内部审批，业务员私自答应“延误自愿加倍赔付”或变相放宽索赔条件以换取尽快下单。

## 后果
- 一旦遭遇上游物料波动、船期调整或少量外观缺陷，单日 2%（示例）无封顶违约金将在数周内吞噬全部利润并倒贴本金。
- 无限间接损失与下游召回连带责任被触发后，卖方承受的风险敞口远超 85,000 美元（虚构）订单金额本身，直接威胁公司现金流安全。
- 缺少索赔取证门槛与无争议货款分离机制时，买方极易以局部质量争议为由冻结整批货款，导致资金链卡死。

## 正确做法（分步）
1. 前置查证与限期收口：先通过客户卡 os/bin/customer.py 核查示例星辉进口有限公司（虚构）的历史交易习惯与投诉记录，再通过公司事实主表及原件 `trade/company-profile/` 核对现行贸易术语责任边界与合规口径；当天邮件确认收悉并给出书面审阅窗口（如 2 个工作日（示例）），会中或聊天中不作任何口头让步。
2. 条款三级拆解（分级）：
   - 红灯项（不可让步）：无限责任、间接或预期利润损失赔偿、无上限违约金、单方无证扣款权，必须删除或重写。
   - 黄灯项（重点谈判）：违约金起算宽限期、逾期比例与封顶、索赔取证与通知时限、不可抗力证明机制，须通过条件交换锁定边界。
   - 绿灯项（可配合项）：文件邮寄方式、对账单模板、常规通知邮箱等行政性条款，可顺应客户习惯减少阻力。
3. 逐项对齐六大必谈字段：
   - 责任总上限：明确单批合同累计赔偿上限不超过对应批次实收货款总额的 100%（示例），明文排除间接损失、商誉损失与预期利润损失。
   - 违约金宽限与封顶：争取合理宽限期（如 7 天（示例）），逾期罚则调整为按延迟交货部分货值的每周 0.5%（示例）计算，且累计违约金上限封顶为延迟部分货值的 5%（示例）。
   - 索赔取证与货款分离：明确质量异议须在到港签收后 30 天（示例）内书面提出，并以双方认可的第三方抽样复验及不合格品报告（NCR）为定责依据；无争议货款须按原约定账期先行支付。
   - 不可抗力边界：写明突发灾害或供应链停摆需提供客观时间线、第三方官方证明与实际影响范围，按影响天数顺延交期而不计为违约。
   - 术语与货权一致：确保合同贸易术语、交付节点、税费分担与 PI 及信用证（如 46A/47A 附加条款）完全匹配。
   - 争议解决条款：将单边偏向性管辖改写为双方可接受的中立或常规争议解决路径。
4. 内部审批与书面留痕：将红黄灯清单、修订批注稿与可交换条件（如以标准包装出货或阶梯起订量换取常规罚则上限）提交负责人、财务与法务书面审批；所有沟通结论必须在当天通过正式邮件纪要固化。
5. 联动订单关卡放行：合同终稿签署后，同步在 PI、信用证审核与 CD-20 无刷电钻、AG-115 角磨机、TK-86 工具套装的包材及测试闭环关卡中复核对应条款，做到水单不等于到账、未终审不排产。

## 对客话术骨架（英文，变量用 [ ]）
Subject: Contract Review & Proposed Revisions – [Contract/PO No.] ([Product Model])

Dear [Buyer Contact Name],

Thank you for sharing the draft agreement for [Product Model] under [Contract/PO No.]. We value the opportunity to start this cooperation with [Buyer Company] and have completed an internal commercial and compliance review.

To keep our mutual commitments clear and executable under standard trade practice, we have added minor tracked revisions focusing on risk allocation and delivery remedies:
1. Liability Cap: We propose capping aggregate direct liability at [Cap Percentage, e.g., 100%] of the actual paid value of the affected shipment, and excluding indirect or consequential losses.
2. Delay Remedies: We suggest a [Grace Period, e.g., 7-day] grace period, followed by liquidated damages at [Weekly Rate, e.g., 0.5%] per week on the delayed portion only, capped at [LD Cap, e.g., 5%] of that delayed portion.
3. Claims & Payment Separation: Quality claims should be submitted within [Claim Window, e.g., 30 days] upon receipt with supporting evidence and third-party inspection verification where needed, while undisputed invoice amounts remain payable on schedule.
4. Force Majeure & Incoterms Alignment: Verified force majeure events documented by official certificates shall extend the delivery schedule proportionally, and delivery terms shall match our confirmed PI under [Incoterm].

Please review the attached redline version. If needed, we are available for a brief call on [Proposed Call Window] to align on these points and finalize execution by [Target Sign-off Date].

Best regards,
[Sender Name] | [Seller Company]

## 判据与停手条件
- 放行判据：无限责任与间接损失已被明文排除并设有明确货款上限；违约金设有宽限期与累计封顶；质量索赔绑定客观取证、NCR 流程及无争议货款先付原则；修订稿与 PI 一致且已获负责人书面批准。
- 绝对停手条件：买方坚持保留无限间接赔偿、无上限违约金或单方任意扣款权；要求以聊天口头确认替代书面修订；未查清买方资信与信用证附加条款，或未获负责人及法务书面放行前，严禁盖章签回、开立正式承诺或启动不可逆排产。

## 适用与不适用
- 适用：买方主导的首次大额采购协议、OEM/ODM 框架合同、含严苛附加条款的信用证或长期供货协议谈判。
- 不适用：已完成框架协议定稿且仅变更数量与船期的常规补单、纯售前产品选型澄清，或已发生实质违约索赔并进入诉讼/仲裁阶段的法律纠纷（须立即移交专业法务处理）。

## 可迁移教训（3 条）
1. 先分级再谈判：面对复杂外贸合同，先切分红灯底线、黄灯可谈与绿灯配合项，把筹码集中在责任上限与违约金封顶上，不盲目妥协也不无谓对立。
2. 用必谈字段锁死风险敞口：缺少责任总上限、宽限期、索赔取证门槛与无争议货款分离条款的合同，利润再高也属于不可控风险。
3. 正式承诺必须书面审批并邮件闭环：即时通讯中的口头默契不能抵消纸面违约责任，任何合同与价格边界修改必须先经内部审批再邮件留痕。
