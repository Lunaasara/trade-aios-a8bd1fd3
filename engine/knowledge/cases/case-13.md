# 案例：产线排产延误两周时的提前预警与保单处置

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：教学案例（虚构）｜类别：交付
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 情形
- 卖方主体：示例五金工具有限公司（虚构），对接人为销售代表林工（虚构）与 PMC 主管陈工（虚构）。
- 买方主体：Example Crest Hardware Ltd.（虚构），位于 Aurelia 国（虚构），对接人为采购经理 Sam Sample（虚构）。
- 订单详情：CD-20 无刷电钻 1,200 台（虚构）、AG-115 角磨机 800 台（虚构）、TK-86 工具套装 500 套（虚构）。
- 交付节点：原定出厂交期为 2026-09-15（虚构），买方拟衔接当地秋季门店促销陈列。
- 异常状况：距原交期尚余 18 天（虚构）时，PMC 核实核心电机与壳体排产冲突，整体完工将延误 14 天（两周）至 2026-09-29（虚构）。
- 核心风险：若整单断档且应对失当，买方极可能取消整张订单并转向备选供应商。

## 常见错法
- **口头压产或拖延捂盖子**：未拿到 PMC 书面新排期便口头催车间赶工，或拖到原交期前 2 天（虚构）才临时通知延误。
- **仅靠即时通讯私下安抚**：在聊天软件发送“大概晚几天”“老板特批优先”等模糊口径，不发正式邮件留痕，也不更新客户档案。
- **未审先让步**：未经财务与管理层审批，擅自口头承诺全额空运补差、高额违约赔付或无依据降价。
- **情绪化求情或泄底**：用装可怜、道德绑架的方式博取谅解，或在沟通过程中暴露内部采购成本与毛利结构。

## 后果
- **失信丢单与索赔失控**：买方错失调整备货与促销窗口的机会，直接撤单或发起正式索赔，复购与老客户转介绍基础归零。
- **跨岗失序与追责无门**：销售口头干预排产并绕过交接闸门，造成跟单反复改舱、QC 抢工漏检，事后发生客诉或货损无法追溯责任。
- **利润侵蚀且无退路**：未经审批的私下让步成为既成事实，后续既要承担额外成本，又失去与买方对等协商的筹码。

## 正确做法（分步）
1. **核实档案与产品边界**：
   - 通过 `os/bin/customer.py` 核查 Example Crest Hardware Ltd.（虚构）历史订单、门店销售节点及过往交期记录。
   - 通过 公司事实主表及原件 `trade/company-profile/` 核对三款产品标准交付边界及原 PI 约定的贸易术语权责。
2. **跨岗收集书面交付物（严守闸门）**：
   - 由 PMC 出具带明确完工日与责任人的分批及顺延排产表，跟单核验最新可衔接船期，QC 确认不可压缩的检验周期。
   - 严禁销售口头绕过排产或跳过 QC 放行条件直接对客承诺新日期。
3. **设计备选保单方案并完成内部审批**：
   - **方案 A（分批抢窗口）**：原期先发已齐套的 TK-86 工具套装 500 套（虚构）与 CD-20 无刷电钻 600 台（虚构），其余货品 14 天后补发。
   - **方案 B（整单优先发）**：整单顺延 14 天至 2026-09-29（虚构）出厂，锁定下一班优先装柜舱位。
   - 若涉及分批本地杂费分摊或微调付款节点，须先取得管理层与财务书面审批边界，严禁私自加码赔付。
4. **邮件正式书面通知 + IM 轻量提醒**：
   - 向 Sam Sample（虚构）发送正式英文预警邮件，开篇直给新交期，再呈现经审批的双方案与确认截止日。
   - 在即时通讯工具发一条轻量提醒请对方查收邮件；若安排电话或视频对齐，会后当天（虚构示例）必须补发书面纪要。
5. **落账更新与出货全链留痕**：
   - 买方书面确认方案后，立即在 `os/bin/customer.py` 更新商务变更、新交期、责任人与下一步动作。
   - 后续按标准闸门完成出货，归档装柜现场照片、柜号与封条信息后再推进单证与尾款流程。

## 对客话术骨架（英文，变量用 [ ]）
- **邮件主题（随阶段更新，禁用伪造回复前缀）**
  - Subject: [Order No.] Production Schedule Update & Delivery Options for [Buyer Company]
- **开场直给目的与背景**
  - Dear [Contact Name], we are writing to share an advance production update on [Order No.] ([Models & Quantities]) ahead of the original ex-factory date ([Original Date]).
- **客观说明偏差并提出双方案（聚焦买方终端窗口）**
  - During our scheduled [PMC/Production] checkpoint, a component bottleneck was confirmed, shifting full completion by [Delay Days] days to [New Completion Date].
  - To protect your [Season/Channel Launch] window, our production, QC, and logistics teams have prepared two confirmed options:
  - Option A (Split Shipment): Dispatch [Ready Models & Quantities] on [Early Ship Date] to support initial shelf stocking, with the remaining [Remaining Models & Quantities] ready by [New Completion Date].
  - Option B (Consolidated Priority Dispatch): Hold the full order for a confirmed priority loading slot on [New Ship Date], supported by [Approved Goodwill Term, e.g., shared local handling fee / priority QC sign-off].
- **轻量推进提问与书面确认节点**
  - Could you review which option best aligns with your inventory schedule and confirm in writing by [Decision Deadline]?
  - Once confirmed, we will lock the [Production/Vessel] slot immediately and issue the updated timeline today.
- **中文要点备注（仅供内部核对，不随邮件外发）**
  - 主动给出明确新日期与两套已获批的落地选项，让买方采购团队掌握节奏，而非被动等待解释。

## 判据与停手条件
- **核心判据**：交付异常处置的成败不在安抚频次，而在是否基于可核查的跨岗证据提前给出确定性替代方案，并将正式变更落回邮件与系统档案。
- **停手条件**：
  - 尚未拿到 PMC 书面排期、跟单核实的最新船期与 QC 检验周期前，停止对外发出任何新交期承诺。
  - 涉及分批杂费分摊、免费空运、违约赔付、账期调整或无依据降价但未经内部审批时，立即停止对外口头或书面让步。
  - 若合同含明确目的港罚则或目的港认证规则变动且未核清当前有效规定，暂停自行回复条款，先转内部合规与合同评审。

## 适用与不适用
- **适用场景**：在备料、排产或检测环节提前 1–3 周（虚构参考窗口）识别到工期延误，且仍可通过分批交付、切换船期或锁舱保住买方销售档期的 B2B 订单。
- **不适用场景**：订单已严重逾期仍无确定完工日、产品存在未闭环重大品质缺陷、或买方已正式发出解约与法律索赔函的场景（须转入专项质量闭环或合同争议流程）。

## 可迁移教训
1. **坏消息带方案提前走书面**：提前预警并附带后端核实的备选排期，能把“被动违约”转化为“共同管控风险”；交期变更须在邮件与 `os/bin/customer.py` 双重留痕。
2. **跨岗闸门守住对外信用底线**：销售不得绕过 PMC、QC 与财务口头许诺赶工或赔付，没有上一环节的完整交付物，就没有下一环节的对外承诺。
3. **用保护客户窗口替代低姿态求情**：把对话聚焦在买方的上市窗口与库存确定性上，严禁暴露内部成本、装可怜或无条件让价。
