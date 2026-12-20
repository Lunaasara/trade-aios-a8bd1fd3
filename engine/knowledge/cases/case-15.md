# 案例：客户凭不良照片索赔全额赔偿的证据核验与引导式确认

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：质量
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
- **卖方与产品**：示例五金工具有限公司（虚构），近期向某海外示例国（虚构）买方“示例云杉贸易有限公司（虚构）”交付一批 CD-20 无刷电钻（虚构订单数量 400 台，同批另含少量 AG-115 角磨机与 TK-86 工具套装配件）。
- **客户诉求**：对方邮件发来 3 张（虚构数量）局部照片（机身轻微划痕与指示灯不亮），声称整批产品存在严重质量缺陷，要求 100%（虚构比例）全额退款并由卖方承担退运费用。
- **核心疑点**：照片既未显示机身序列号、批次标签与外箱包装状态，也未说明具体不良台数；且发件人为此前未对接过的“仓储联系人（虚构）”，未抄送原签约采购负责人（虚构）。

## 常见错法
- **未查内档直接让步**：未通过 `os/bin/customer.py`（客户档案系统）核验发件人身份与历史订单，也未调取出货留痕，仅因对方语气强硬便口头承诺全额退款或无条件重发。
- **生硬否认引发对抗**：未做情绪承接便回复“我方出厂检验全部合格，几张照片不能证明是我们的责任”，直接把正常的证据确认变成信任冲突。
- **一次抛出冗长盘问**：向客户发送包含十几项专业测试、拆机拍照与第三方公证要求的问卷式长清单，导致现场人员配合意愿归零、沟通停滞。
- **跨岗代劳绕过审批**：销售未经 QC（品控）定因与内部财务、管理审批，私下向客户许诺“下次订购 AG-115 角磨机时直接全额抵扣”。

## 后果
- **利润与货值无端损失**：将本可能属于局部物流磕碰、个别故障件或终端操作不当的零星问题，误判为整批制造事故而承担全额赔付。
- **责任链条彻底断裂**：出货现场留痕未核对、QC 未介入定因即对外定责，事后无法向产线、包材商或承运商追责。
- **埋下合作隐患**：一旦形成“只凭模糊照片即可全额赔付”的错误先例，后续 TK-86 工具套装等复购谈判将被反复施压；若生硬拒赔，则会直接中断高价值客户的长期合作。

## 正确做法（分步）
1. **第一步：先查档案与产品边界**
   - 通过 `os/bin/customer.py`（客户档案系统）核对买方主体的签约联系人、历史交付记录与售后条款，确认当前发件人是否具备代表公司提出正式索赔的权限，并同步通知原采购负责人。
   - 通过 公司事实主表及原件 `trade/company-profile/`（直接查阅事实表与文件）核实 CD-20 无刷电钻的规格参数、常见误操作排查点及标准质保范围，确保沟通口径准确且不越界。
2. **第二步：调取出货留痕交叉验证**
   - 遵循职能边界切分，由跟单与 QC 调取该批次可追溯现场证据：装柜现场照片、柜号与封条信息、出货检验时间节点及对应责任人签核记录。
   - 将客户发来的 3 张照片作为“单一待核信号”，与出厂留痕档案比对，严禁仅凭孤立画面直接定性为整批不良。
3. **第三步：盘点证据缺口并保持留白**
   - 逐项核对“批次可对应、现象可复现、数量可量化、包装可溯源”四个维度，将缺失项明确标记为“待核”，不凭猜测补全故障原因或不良率。
4. **第四步：共情降噪并引导式补证**
   - 先表达对客户现场困扰的重视，明确“我方已同步调取装柜与出检留痕，正在加急为您推进”，消解对抗情绪。
   - 将索要证据的理由转化为“帮助贵司更快完成内部品质复核与赔付立项”，用 3 个低门槛、一次可完成的具体提问引导客户补齐核心证据。
5. **第五步：QC 定因与内部审批后再给方案**
   - 客户补齐证据后，交由 QC 区分属于出厂制造不良、运输货损还是末端使用异常。
   - 若确需提供补件、维修方案或折让让步，必须先走完内部审批闸门再正式对客回复，并将证据来源与处置结论回写 `os/bin/customer.py`。

## 对客话术骨架（英文，变量用 [ ]）
Subject: Quality Review Update for [Order / Batch Number] – [CD-20 Brushless Drill]

Hi [Contact Name],

Thank you for sharing the photos regarding [Order / Batch Number]. We take your feedback seriously and have already pulled our pre-shipment QC records and container loading evidence ([Container No. / Seal No.]) to review this batch.

Before we submit this case for formal QC root-cause analysis and prepare a fair resolution for your team, could you help confirm three quick details?
1. Exact affected quantity: How many units out of the [Total Quantity] pcs are showing this issue (scratch vs. no-power)?
2. Traceability & packaging: Clear photos of the serial number label on the [Product Model] body and the outer carton condition, so we can check whether transit damage occurred.
3. Functional check: A short [10-second] video showing the startup failure on [1–2] affected units with a fully charged battery.

To keep everyone aligned, we have also copied [Primary Buyer Name] on this thread. Once we receive these three items, our QC team will complete the assessment within [24–48 hours], and we will revert with an approved solution.

Best regards,
[Sender Name]
[Example Hardware Tools Co., Ltd. (Fictional)]

## 判据与停手条件
- **证据充分性判据（须交叉印证）**：
  - 身份与批次归属明确：发件人权限已核验，且不良品机身序列号或外箱唛头可对应我方具体出货批次。
  - 故障现象可复现且比例可量化：能通过连续短视频或清晰细节图确认具体故障模式，并明确受损数量占总交货量的比例。
  - 运输与出厂边界清晰：结合装柜照片、封条记录与客户端开箱外箱状态，能区分货损与制造缺陷。
- **停手条件（触发任一条即暂停对外承诺）**：
  - 未完成 `os/bin/customer.py` 主体与联系人核验、未调齐跟单与 QC 出货留痕前，停止讨论任何赔偿比例或退款方式。
  - 关键证据仍存在缺口（如无不良数量、无批次编码、无故障复现视频）时，停止直接定性为“整批不良”，缺口项须保留空白并标注待核。
  - 涉及全额退款、免费补发、运费承担或下批货款抵扣等实质让步，但未经 QC 定因与内部正式审批时，停止对外作出口头或书面承诺。

## 适用与不适用
- **适用场景**：买方仅发来少数局部或模糊照片即提出全额索赔；非原对接人绕过常规采购链条施压；需要厘清出厂质量、运输磕碰或使用误操作边界的成品及定制订单售后（如 CD-20 无刷电钻、AG-115 角磨机、TK-86 工具套装等）。
- **不适用场景**：买方已提供双方认可的第三方公证抽检报告且明确整批不合格；或我方 QC 复核后已确认存在批量性安全隐患、认证合规失效或召回风险（此时应立即触发紧急止损与风险隔离流程，不得再以“继续补拍日常照片”拖延处置）。

## 可迁移教训（3 条）
1. **单一证据不定性，交叉验证守底线**：客户发来的零散照片和主观描述只算“待核假设”，必须与出货留痕、批次条码、坏品占比多源互证，缺口处严禁猜测补全。
2. **引导式确认要“共情+轻量化”**：把索证转化为“帮客户更快完成内部复核与立项”的协作动作，每次只提 2–3 个现场人员能立即拍到的关键问题，避免生硬质疑或长篇盘问。
3. **严守职能边界与审批闸门**：销售只负责信息查证与对客推进，定因交给 QC，出货证据找跟单，赔偿让步必须过内部审批；不跨岗代劳，才算真正守住交易秩序。
