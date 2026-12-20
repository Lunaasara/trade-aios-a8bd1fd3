# 付款追催与放单风控卡组

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：成品卡组（销售动作卡/判据卡/话术卡）｜来源：维护者实战知识脱敏改写，非原文
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 核心结论

付款追催不是简单“提醒客户打款”，而是判断订单是否具备进入下一执行节点的条件。当客户未付款、只提供水单（bank slip）、要求变更付款方式、申请账期、要求尾款后置或提前放单时，销售不能靠套用固定模板硬催，也不能靠临场口头让步推进。

本卡组将催定金、催尾款、付款条款变更、OA/L/C/D/P/D/A、水单核验、提单（BL）放单控制及常见错误催款模式整合为一套可执行的节点风控卡。核心规则如下：
1. 每次跟进只锁定一个明确动作。
2. 任何付款例外必须经过内部审批，不得由销售口头承诺。
3. 客户水单不等于财务到账（cleared payment）。
4. 尾款未闭环前，不得释放货权或核心清关控制文件。
5. 客户延迟付款时，严禁通过无条件裸折扣训练客户继续观望。

若付款问题来源于高意向询盘快单链路（例如客户在报价阶段询问付款方式、确认订单后发来水单，或快单需要快速签发 PI/CI/PL），应先通过方法检索 `os/bin/kb_lookup.py` 获取快单方法，再查客户卡与订单原件 调取快单流程卡，还原报价版本、订单摘要（recap）、付款选项和单证上下文，再使用本卡组判断财务清款与放行控制（release hold）。

---

## 场景路由（Router）

| 业务或团队遇到的问题 | 优先调用卡号 | 预期产出 |
|---|---|---|
| PI 已发出但客户未付款，如何跟进？ | PCR-001 + PCR-002 + PCR-008 | 付款卡点判断 + 单一动作跟进骨架 |
| 客户声称已付款并给了水单，能否排产或放单？ | PCR-005 + PCR-009 | 财务清款核验放行门禁 |
| 定金尚未到账，工厂/生产端能否先启动？ | PCR-003 | 生产启动拦截单 |
| 尾款未结清，客户要求提供 BL、正式单证或电放 | PCR-004 + PCR-009 | 尾款与货权控制门禁 |
| 客户要求 OA、D/P、D/A、L/C 或收货后付款 | PCR-006 | 付款条款替代方案与审批记录 |
| 客户迟迟不付款，是否要给折扣或促销价？ | PCR-007 | 错误动作拦截 + 附条件替代方案 |
| 跟进两次（示例）仍无进展，如何更新台账？ | PCR-009 | 红灯记录行与升级动作 |
| 新人如何训练付款追催判断力？ | PCR-010 | 判断题训练工作表 |

---

## PCR-001 付款阶段识别卡（Payment Stage Classifier）

先判定付款卡点处于哪个阶段。阶段识别错误，后续话术和风控动作必然出错。

| 所处阶段 | 表面现象 | 实际风控门禁（Gate） | 严禁动作 |
|---|---|---|---|
| 报价前 / PI 前（Quote / pre-PI） | 客户询问付款方式、信用卡或账期 | 评估客户付款安全感与双方总风险分配 | 直接承诺高风险付款条款 |
| PI 已发送（PI sent） | PI 发出后客户无响应或未动作 | 核查 PI 是否为终版、收款信息是否完整、内部审批是否缺材料 | 连续发送 `Any update?` |
| 定金待付（Deposit pending） | 定金或样品费尚未到账 | 生产排期、备料、打样或开模均不得起算交期 | 未到账先口头承诺交期 |
| 收到付款凭证（Payment proof received） | 客户发来 bank slip 或交易确认截图 | 核实财务是否确认到账、付款主体是否一致、银行扣费情况 | 把水单直接等同于已到账 |
| 生产进行中（Production running） | 客户临时要求修改付款条件或延期 | 评估现金流、物料占用、交期及货权变化风险 | 销售单方面口头答应 |
| 货好待付尾款（Goods ready / balance pending） | 货物已备妥但尾款未结清 | 严控出货、单证、BL copy、正本提单及电放（telex release） | 威胁客户或提前放行单证 |
| 单证 / 货物放行（Document / cargo release） | 客户索要正式单证、海运单（SWB）或电放 | 评估所给文件是否足以让客户完成清关、提货或转卖 | 把放单当成普通行政发文件 |
| 付款条款例外（Payment-term exception） | 客户提出 OA、D/P、D/A、L/C 或收货后付款 | 审查客户信用、单证可控性、银行、法务与财务风险 | 首单未经审批直接给予账期 |
| 争议或抵扣（Dispute / offset） | 客户以质量或索赔理由扣留尾款 | 拆分质量证据、责任归属、无争议金额与放单前提 | 先放货放单再慢慢协商 |

---

## PCR-002 付款卡点诊断卡（Payment Blocker Diagnosis）

客户未及时付款时，不能默认客户缺乏诚意，须先排查付款前是否存在实操卡点。

| 卡点类型（Blocker） | 识别信号 | 合规推进动作 |
|---|---|---|
| PI 或报价信息不清 | 客户反复追问总金额、付款比例、收款银行或卖方主体信息 | 发送一页式付款摘要，锁定 PI 版本号与应付金额 |
| 内部审批缺材料 | 客户表示需要管理层、财务或采购部审批 | 提供内部审批摘要包：订单范围、金额、付款条件与交期影响 |
| 付款路径不明确 | 客户询问 IBAN、SWIFT、信用卡或第三方代付方式 | 提供经财务核准的收款路径；若涉及第三方付款，进入主体一致性核验 |
| 付款安全感不足 | 客户担心打款后产品质量、交期或出货履约 | 提供生产进度、质检照片/视频、第三方验货方案或单证控制选项 |
| 条款尚未谈拢 | 客户未正式确认定金比例、尾款节点、L/C 或 OA | 转入 PCR-006 处理条款谈判，不用催款话术掩盖条款分歧 |
| 价格信任受损 | 客户拖延付款后，销售反复反问“价格是否合适” | 立即停止重复问价，回到确认订单是否有效及真实付款卡点 |
| 资金或预算周期限制 | 客户认可产品与价格，但付款节奏后移 | 询问预计付款日期（expected payment date）、可接受分批结构或是否暂缓订单 |
| 项目优先级下降 | 客户失联或原先设定的内部截止时间失效 | 将商机降级为暂缓/培育（hold/nurture），在客户卡 `os/bin/customer.py` 记下次回访节点 |

边界要求：一封催款沟通只聚焦一个主动作（确认付款日期、提供水单、反馈内部审批状态、补充所需资料、确认是否暂缓项目），不得在单封邮件中堆砌多个问题。

---

## PCR-003 定金与排产放行卡（Deposit / Production Release Gate）

定金、样品费、开版费或模具费未完成财务清款前，禁止启动任何不可逆成本。

| 核验门禁 | 必须确认事项 | 未通过时禁止的动作 |
|---|---|---|
| PI / 样品 PI 终版确认 | SKU（如 CD-20 无刷电钻、AG-115 角磨机）、数量、金额、付款条件、交期与版本号一致 | 下达生产排产指令 |
| 应付金额与费用 | 实收预期金额、币种、银行手续费承担方清晰 | 锁定最终售价或交期 |
| 付款主体一致性 | 付款方（payer）是否与签约买方或书面授权关联方一致 | 接收不明来源入账 |
| 财务清款（Finance clearing） | 财务确认资金实际到账，而非仅凭客户截图 | 正式排产、开版或采购专用物料 |
| 产品与包材输入资料 | 定制参数、标签及包材文件是否满足启动条件 | 对客户承诺具体交付日期 |
| 例外审批（Approval exception） | 如需在到账前提前启动，必须取得业务负责人、财务与供应链联合审批 | 以销售个人判断替代内部审批 |

内部流转记录模板：

```text
Deposit / production release gate:
PI / sample PI version:
Expected payment:
Payment proof received:
Finance clearing status:
Payer / buyer relationship:
Production action allowed before clearing:
Blocked action:
Owner / next check:
```

---

## PCR-004 尾款与单证放单控制卡（Balance / Document Release Gate）

尾款不是常规行政节点，而是货权控制节点。不同货物证明与单证动作的风险等级不同，必须分级放行。

| 单证 / 动作 | 风险等级 | 控制规则 |
|---|---|---|
| 货好照片 / 质检照片（Goods-ready / QC photos） | 低（Low） | 可用于向客户证明备货完成并催收尾款，不构成放单或放货 |
| 装箱 / 装柜照片（Packing / loading photos） | 低至中（Low / Medium） | 可作为履约进度证明发送；客户未结清尾款前仍无法获得货权 |
| 商业发票/装箱单/提单草稿（Draft CI / PL / BL） | 中（Medium） | 必须标注 `draft` 水印/字样，仅用于核对字段，不得作为最终放行凭证 |
| 提单副本（BL copy） | 中至高（Medium / High） | 依据合同付款条款及客户风险等级决定；须登记发送对象与用途 |
| 正式商业发票/装箱单（Final CI / PL） | 中至高（Medium / High） | 评估是否会协助客户提前清关或提货；尾款未闭环时默认仅发草稿件 |
| 正本提单 / 正本单据（Original BL / original docs） | 高（High） | 须在尾款确认到账、单证字段一致且收件人信息核验无误后方可寄出 |
| 电放 / 交单放货（Telex release / surrendered BL） | 高（High） | 等同于直接转移货权；未收齐尾款严禁操作，例外需业务负责人与财务批准 |
| 海运单（Sea Waybill） | 首单/高风险单极高（High） | 货权控制力极弱；首单、尾款未清或主体关系存疑时不建议使用 |

尾款追催内部与沟通结构：

```text
Goods / docs status:
Balance condition:
Release-control document:
What we can share now:
What is blocked until payment / approval:
Customer action needed:
Next check date:
```

---

## PCR-005 水单与付款凭证核验卡（Bank Slip / Transaction Confirmation Gate）

客户提供的水单、付款申请截图、交易确认单（transaction confirmation）或汇款完成回执，均只属于“付款线索”，不等于财务清款。

| 凭证类型 | 性质说明 | 允许动作 | 禁止动作 |
|---|---|---|---|
| 客户口头承诺已付款 | 无任何客观凭证 | 要求提供正式水单及预计到账时间 | 排产、订舱、出货或放单 |
| 银行水单 / 交易确认单 | 表明付款指令已发起或系统已生成 | 转发财务核对金额、币种、付款主体与起息日 | 直接视同到账资金 |
| 系统显示已完成（Completed notice） | 仍可能存在在途清算或中间行扣费 | 可做下一环节前置准备，但状态保持冻结（hold） | 放行生产或释放正式单证 |
| 部分到账（Partial payment） | 实收金额低于应收金额 | 记录差额与银行手续费明细，补齐前保持限制 | 默认客户已全额履约 |
| 第三方代付（Third-party payment） | 付款主体与合同买方不一致 | 进入买方/付款方/收货人/进口商主体一致性核验 | 直接确认最终 PI 或默许异常收款 |

客户面安全回复骨架（附中文说明）：

```text
Thanks for sending the payment proof. I will ask our finance team to confirm the clearing status first. Once it is confirmed, we can proceed with the next release step.
```
（中文要点：感谢提供付款凭证，先交由我方财务确认实际到账状态，确认清款后立即推进下一放行节点。）

---

## PCR-006 付款条款例外与替代方案卡（Payment-Term Option Board）

当客户要求 OA、收货后付款、D/P、D/A、L/C、降低定金比例或尾款后置时，实质是在重新分配现金流、质量、交付与货权风险，而非单纯的“信任问题”。

| 客户诉求 | 优先核查问题 | 可谈判替代方案 | 不可逾越红线 |
|---|---|---|---|
| 首单要求 OA 或收货后付款 | 账期起算点（开船日/到港日/入库日）、预期采购规模、信用资质与历史进口记录 | 拆分为小额试单、提高定金比例、出货前结清尾款或改用即期信用证（L/C at sight） | 一线销售未经审批口头答应 |
| 要求 D/P（付款交单） | 银行路径、单据要求、目的港清关规则及买方资信 | D/P 叠加一定比例预付款，并明确银行与单据控制条款 | 将 D/P 误认为零风险方式 |
| 要求 D/A（承兑交单） | 买方承兑后即可取单提货，远期付款违约风险极高 | 原则上属高风险条款，需信用评估/信用保险及管理层审批 | 首单或未授信客户直接接受 |
| 要求 L/C（信用证） | 开证行资信、是否存在软条款、交单期限及单据清单 | 优先争取 L/C at sight，排产前先审信用证草稿并搭配必要预付款 | 未审证（draft LC）即盲目排产 |
| 要求降低定金比例 | 客户资金顾虑来源及能否提供其他履约保障 | 改为阶段分批付款、引入第三方验货、适当调整单价条件或收取锁价诚意金 | 无任何交换条件直接下调 |
| 要求见提单副本（BL copy）付尾款 | 货代控制权归属、目的港是否凭副本即可提货、客户历史信用 | 受控发送标注限制用途的 BL copy，并将正本提单或电放严格绑定尾款到账 | 放弃我方货权控制权 |
| 远期 L/C 或下游项目账期转嫁 | 客户是否把终端甲方的回款周期转嫁给卖方 | 通过价格补偿、信用保险、分批交付或小试单隔离风险 | 替客户长期垫资或垫付模具费 |
| 要求卖方先垫付认证/模具/开版费 | 知识产权、模具所有权及测试报告归属，订单确定性 | 前期费用预付，并在协议中约定后续达到量级后抵扣（future order deduction） | 被口头大单预期诱惑而承担全部前期风险 |

虚构场景应用示例：若「Example Buyer GmbH（虚构）」（欧洲某国客户）首次向「示例五金工具有限公司（虚构）」采购 `CD-20 无刷电钻` 与 `TK-86 工具套装` 时提出 OA 60 天（示例），业务员不得直接答应，应先核查进口记录与起算日，提出小额试单或“定金 + 出货前尾款 / 即期 L/C”替代方案，并填写以下例外审批卡。

付款条款例外审批记录模板：

```text
Requested term:
Customer reason:
Risk transferred to us:
Order value / margin:
Customer history / credit proof:
Cargo-control condition:
Alternative options:
Approval owner:
Customer-facing position:
```

---

## PCR-007 错误催款反模式拦截卡（Wrong Payment Chase Reject）

以下催款做法不仅降低成交概率，还会直接放大商业与货权风险。

| 错误动作 | 失败原因 | 正确改法 |
|---|---|---|
| 连续追问 `Any update?` | 未向客户提供明确可执行的回复抓手 | 明确询问预计付款日、内部审批卡点或所需补充单据 |
| 客户不付款就反复反问价格是否能接受 | 主动引发客户怀疑原报价存在水分 | 仅在客户主动提出价格异议时，回到同口径与条件交换 |
| 盲目猜测卡在信用卡或单一支付工具 | 容易猜偏卡点，甚至显得不了解客户财务流程 | 询问付款路径（payment route）、财务审批状态或银行信息是否缺失 |
| 客户拖延付款就突然降价或促销 | 变相训练客户“继续等待就能拿到更低价”，破坏价格信用 | 任何折扣调整必须经内部审批，并绑定数量、付款截止日或配置条件 |
| 使用情绪化或威胁式催款话术 | 激化对立情绪，促使客户防御性拖延 | 客观说明业务与排期影响、放行门禁条件及下一步动作 |
| 未收到定金即口头承诺排产和交期 | 把客户拖延付款的时间损耗转化为我方违约责任 | 明确告知交期自“财务确认到账 + 终版资料确认”后起算 |
| 质量或验货证据未补齐就强催尾款 | 让客户认为供应商只关心收钱而忽视交付保障 | 先提供质检照片、视频或验货报告，再推进尾款放行节点 |
| 尾款未清即提前电放或寄出正本单据 | 货权彻底失控，后续追款丧失筹码 | 坚持全额尾款到账或正式审批例外后再执行放单 |

---

## PCR-008 客户面安全话术骨架卡（Customer-Facing Safe Structures）

以下为结构化表达骨架，正式对外发送时仍须匹配已核准的对外业务口吻与客户上下文。

### 1. PI 已发 / 定金待付（PI sent / deposit pending）

```text
To keep the planned schedule, we still need the payment confirmation for PI [number/version].

Once the payment is cleared, we can lock the production / sample schedule and move to [next step].

Could you confirm the expected payment date, or let me know if your finance team needs any document from our side?
```
（中文要点：为维持既定排期，我们仍需 PI [编号/版本] 的付款确认。一旦财务确认到账，即可锁定生产/打样排期并进入 [下一步]。请确认预计付款日期，或告知贵司财务是否需要我方补充任何文件。）

### 2. 内部审批卡点（Internal approval blocker）

```text
If this is waiting for internal approval, I can prepare a short summary for your finance / management team with the order scope, amount, payment term, lead-time impact and pending items.
```
（中文要点：若目前处于内部审批阶段，我方可以整理一份简明摘要，包含订单范围、金额、付款条款、交期影响及待确认事项，方便贵司财务或管理层快速批复。）

### 3. 货好催尾款与分级放单（Balance before release）

```text
The goods / documents are ready for the next step. Before we release [document/action], we need to close the agreed balance condition first.

We can share [photos / draft documents / status update] now, and the release-control documents will follow after the payment gate is completed.
```
（中文要点：货物与单证已准备就绪。在放行 [具体文件/放货动作] 前，需先完成双方约定的尾款节点。我们可先提供 [质检照片/单证草稿/进度更新]，核心放货单证将在付款门禁闭环后立即放出。）

### 4. 付款条款例外边界（Payment term exception）

```text
For a first order, we need to keep the payment structure secured. We can review safer options such as [option], but any payment-term exception needs finance approval and clear release conditions.
```
（中文要点：针对首单合作，双方需要保持稳健的付款结构。我们可以讨论如 [替代方案] 等更安全的选项，但任何账期或条款例外均需经过财务审批并明确放货约束条件。）

---

## PCR-009 客户卡与红灯台账记录卡（Customer Card / Red-Light Fields）

付款推进若在一次跟进后仍未闭环，禁止在客户卡 `os/bin/customer.py` 中笼统记录“跟进中”，必须转入标准红灯台账字段追踪：

```text
Payment stage:
Current blocker:
Customer reason / unknown:
PI / PO / order version:
Amount / payment condition:
Payment proof status:
Finance clearing status:
Payer / buyer / consignee consistency:
Production / shipment / document release impact:
Allowed customer-facing update:
Blocked action:
Owner:
Next check date:
Escalation:
```

状态流转规则：

| 状态级别 | 触发条件 | 规定动作 |
|---|---|---|
| 黄灯（Yellow） | 客户尚未确认付款日期，但沟通仍保持活跃 | 提供一页式付款摘要，或发送仅包含单一动作的跟进信息 |
| 红灯（Red） | 连续跟进两次（示例）后，仍无付款日期、水单或明确卡点反馈 | 升级至业务负责人评审，决定暂缓订单、调整条件或降级商机 |
| 冻结（Frozen） | 款项尚未结清，但客户要求强行排产、出货、提供正式单证或电放 | 立即冻结下一放行节点，由财务与业务负责人联合裁决 |
| 闭环（Closed） | 财务确认全额到账且放行条件全部满足 | 解除拦截，回到订单跟进主流程的下一执行节点 |

---

## PCR-010 团队训练判断练习卡（Training Worksheet）

新人培养不能死记硬背催款话术，而应通过场景题训练门禁判断能力。

| 训练场景题目（虚构示例） | 合格回答必须包含的核心要素 |
|---|---|
| `Demo Trading LLC（虚构）`（北美客户）收到 `CD-20 无刷电钻` 的 PI 后 3 天（示例）未回复，首封催款怎么写？ | 锁定 PI 版本号、询问预计付款日期、排查是否缺内部审批资料、重申生产起算点 |
| `Example Buyer GmbH（虚构）` 发来一张 `AG-115 角磨机` 订单水单并催促立即排产，能否排？ | 必须先走财务清款核验、核对付款主体一致性、明确允许前置动作与禁止排产边界 |
| `示例连锁买手（虚构）` 的 `TK-86 工具套装` 已备好，客户未付尾款却要求先电放提单，怎么处理？ | 守住尾款门禁、区分草稿单证与货权控制单证（放行控制）、明确不合规放行须走管理层/财务审批 |
| 某海外客户首单要求 OA 90 天（示例），并称未来年采购量很大，怎么回应？ | 追问账期起算点与信用证明、核查历史进口记录、给出小试单或安全替代结构、严禁私自承诺 |
| 客户已书面确认订单但迟迟不付定金，能不能直接给折扣促单？ | 默认严禁裸折扣；若确需价格支持，必须经内部审批并绑定数量、有效期或付款日期等交换条件 |
| 客户声称质量尚未确认因此扣留全部尾款，怎么拆解？ | 拆分质检/验货证据核实、界定质量责任归属、分离无争议货款金额与放单前提条件 |

---

## 可复用判断提示词（Reusable Prompt）

```text
请按「付款追催与放单风控卡组」判断当前这笔付款 / 催款 / 放单问题：

1. 当前订单处于哪个付款阶段（Payment Stage）？
2. 客户尚未付款，是执行动作未触发，还是付款前存在实际卡点（Blocker）？
3. 是否已拿到水单（bank slip）/ 交易确认单？财务是否已完成清款（Finance Clearing）？
4. 下一步动作是否会触发排产、出货、正式单证（Final CI/PL）、正本提单、电放或海运单？
5. 是否涉及 OA / D/P / D/A / L/C / 收货后付款 / 第三方代付等高风险例外？
6. 当前哪些前置动作允许推进，哪些核心动作必须冻结（Hold）？
7. 请分别给出客户面安全沟通骨架与客户卡红灯记录字段。
```

---

## 关联指引（Related）

- 订单红灯复盘与异常升级：通过客户卡 `os/bin/customer.py` 与知识查询 `os/bin/kb_lookup.py` 调取「订单红灯板」。
- 报价单、PI、CI、PL 字段规范：通过公司事实主表及原件 `trade/company-profile/` 调取「报价与商业单证卡组」。
- 样品费、验货报告、水单与签样争议：通过知识查询 `os/bin/kb_lookup.py` 调取「样品签样与验货风控卡组」。
- 贸易条款与货权控制细节（BL、电放、海运单）：通过公司事实主表及原件 `trade/company-profile/` 调取「贸易条款与物流货权指引」。
