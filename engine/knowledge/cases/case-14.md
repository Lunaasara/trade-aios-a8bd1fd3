# 案例：装柜前客户临时加单与改包装的评估及书面确认

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：交付
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形

- **背景**：示例五金工具有限公司（虚构）已为示例甲国（虚构）客户示例宏峰五金贸易公司（虚构）备妥首批成品直采订单，包含 CD-20 无刷电钻 400 台（虚构）、AG-115 角磨机 300 台（虚构）及 TK-86 工具套装 200 套（虚构），原定 3 天后（虚构）装柜出运。
- **突发变更**：装柜前夕，买方采购代表（虚构）通过即时通讯工具发送消息，临时提出两项要求：
  1. 追加 CD-20 无刷电钻 150 台（虚构），要求随本次货柜一同发运；
  2. 要求将 TK-86 工具套装的彩盒与外箱包装更换为其自有品牌新标识，并索取我方产品高清可编辑源文件以配合其本地排版，同时口头承诺“加单与尾款在装柜后凭水单一次付清”。

## 常见错法

- **即时通讯口头答应**：销售未查证实时库存与排产能力，直接在聊天窗口回复“可安排”，且未在当天整理书面纪要，导致后续条款缺乏书面依据。
- **跨岗代劳与无证交接**：销售绕过跟单、PMC/采购与 QC，直接口头通知车间插单备货、拆箱换标，破坏“上一环节交付物齐全才放行下一环节”的交接闸门。
- **轻率外发源文件与忽略合规边界**：未界定使用范围、有效期与归属声明便直接发送可编辑源文件，也未核查新包装对铭牌、目的港标签及跌落测试的影响。
- **未重核价格与收款风控便放行**：未核算最新原材料、汇率与船期变动就口头沿用旧价，未重签 PI，甚至在仅见水单、未确认实际到账时放行出货单证。

## 后果

- **交期与舱位连锁延误**：临时插单的 150 台（虚构）主机及新包材未齐套，拖累原定整柜无法如期截关，产生改船期与仓储损耗。
- **清关与品质争议无法追溯**：未经 QC 确认的新包装在运输中出现破损，或因铭牌、目的港标签与当地最新规定冲突导致清关受阻，且现场无留痕可分清责任。
- **货款与品牌资产双重风险**：口头承诺的加单款与改包材费用未写入新 PI，买方以此拖延尾款；可编辑源文件无授权边界流出，带来渠道外泄隐患。

## 正确做法（分步）

1. **聊天端收悉降温，把承诺拉回邮件**：在即时通讯工具内仅回复已收到变更需求与明确评估时限（如 1 个工作日内，虚构），不在聊天中确认加单库存、换标可行性、交期或价格。
2. **先查客户卡与知识库基线**：通过 os/bin/customer.py 核对示例宏峰五金贸易公司（虚构）过往交付记录、客户类型（成品直采还是 OEM/ODM 定制）及回款表现；通过 公司事实主表及原件 `trade/company-profile/` 核实 CD-20 无刷电钻与 TK-86 工具套装的包装标准、交付边界及合规口径。
3. **按职能边界启动并行评估**：
   - **PMC/采购**：核查 150 台（虚构）CD-20 无刷电钻实时可用库存、包材采购与印刷周期及最新船期窗口；
   - **QC**：评估改包装与贴标后的箱体跌落、产品铭牌与标签一致性核验要求；
   - **财务与跟单**：现核原材料行情、汇率波动、加单起订量门槛及新包材成本分摊，并核对最新报价有效期。
4. **设计分流方案并完成内部审批**：不无条件满足，而是拟定可执行选项（如原单按期走货 + 加单与改包材另起一批，或同柜合并但顺延船期并加收包材/改舱费）；凡涉及包材源文件外发、特殊账期或费用减免，须先取得内部审批与授权边界界定。
5. **邮件发出书面方案与重签单证**：通过正式邮件列明各选项的前提假设、费用明细、交期节点与责任边界，同步附更新版 PI、包材确认图稿及源文件使用声明（如获批），要求客户邮件回签确认；提醒客户转账前二次核验收款账户信息。
6. **执行装柜留痕与到账放单门控**：收到客户书面确认后，在 os/bin/customer.py 更新商务变更记录与下一步动作；待财务确认加单及约定款项实际到账（水单不等于到账），且跟单与 QC 完成装柜现场照片、柜号、封条号及节点责任人归档后，方可放行提单与出货单证。

## 对客话术骨架（英文，变量用 [ ]）

Subject: Formal Evaluation & Confirmed Options for Pre-Shipment Change Request - [ORDER_NO]

Dear [BUYER_CONTACT],

Thank you for your message regarding the additional [ADD_QTY] units of [PRODUCT_MODEL_1] and the packaging and branding update for [PRODUCT_MODEL_2] prior to container loading.

Because any formal adjustment to order quantity, packaging specifications, delivery schedule, or payment terms requires internal verification and written documentation, we have completed an assessment across our production, QC, and shipping teams. Please review the two confirmed options below:

- Option A (Keep Original Loading Window): We proceed with shipping the original [ORIGINAL_QTY] units in standard confirmed packaging on [ORIGINAL_ETD]. The extra [ADD_QTY] units with your updated packaging will be scheduled as a separate order with an estimated lead time of [NEW_BATCH_DAYS] days.
- Option B (Consolidate & Reschedule): We combine the extra [ADD_QTY] units and the packaging change into one container. Under this option, vessel loading shifts to [NEW_ETD], final artwork confirmation is due by [ARTWORK_DEADLINE], and the total order value will increase by [COST_DELTA] per revised PI [REVISED_PI_NO].

Regarding your request for editable packaging source files, any file sharing is subject to our internal approval and a written scope confirmation covering usage channels and validity period.

Please note that updated production and final document release require written confirmation of your selected option, signed artwork proof, and verified receipt of the agreed funds into our designated account (please re-verify our bank account details against the official PI before remittance).

Could you confirm by [CONFIRM_DEADLINE] whether [BUYER_COMPANY] prefers Option A or Option B so we can lock the corresponding slots?

Best regards,
[SELLER_CONTACT]
[SELLER_COMPANY]

## 判据与停手条件

- **放行变更的必要判据**：
  1. PMC/采购书面确认实时库存、物料与船期窗口可执行；
  2. QC 确认改包装及标签方案不突破运输防护与合规底线；
  3. 财务确认最新报价、汇率与收款条件，且涉及让步或源文件授权已获内部审批；
  4. 客户通过正式邮件确认选定方案、包材图稿及更新版 PI。
- **停手条件（触发任一项即暂停承诺或放行）**：
  - 未通过 公司事实主表及原件 `trade/company-profile/` 核清产品与包材边界，或未向后端核实实时可用库存与包材交期前，停止在任何渠道承诺现货、锁仓或原船期直发。
  - 涉及目的港清关规则、产品认证铭牌与高变动法规时，立即停止套用历史经验细节，须核对最新有效规定。
  - 客户要求借用高清图或可编辑源文件换标，但未经使用范围、渠道边界、有效期界定及内部审批时，停止发送附件。
  - 涉及未经审批的额外折扣、免收改包费、特殊账期或赔付承诺时，停止发出确认邮件。
  - 仅收到客户转账水单、财务尚未核实款项实际到账，或装柜现场照片、柜号与封条信息未归档前，严禁放行单证。

## 适用与不适用

- **适用**：临近装柜或排产末段时，海外 B2B 客户临时提出追加数量、更换彩盒/外箱包装、贴牌换标、合柜调整或变更付款方式等交付期变更评估。
- **不适用**：尚未下单的早期模糊询盘与选品对比（应先做需求澄清与报价分流）；或货柜已离港放行后的在途货损、质量争议与索赔谈判（应转入售后与风险核查流程）。

## 可迁移教训（3 条）

1. **即时通讯只管收悉与对齐节奏，正式承诺一律邮件留痕**：装柜前的数量、包材、船期与付款变更必须以邮件和更新版 PI 落盘，彻底杜绝口头承诺。
2. **先过五岗评估闸门，再用分流选项管理客户预期**：不靠销售单人硬扛或跨岗催产，而是用“按期拆分发运 vs. 合柜顺延重核”两个清晰选项让客户做选择。
3. **合规、源文件与资金到账三条红线永不让步**：高变动清关标签必须重核，源文件外发必须先定边界再审批，装柜照片封条留痕与实际到账核验齐全前绝不放单。
