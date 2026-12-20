# 销售提问门控卡组

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。

读者：两者｜类型：成品卡组（销售动作卡/判据卡/话术卡）｜来源：维护者实战知识脱敏改写，非原文
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 核心定位

销售提问的目的不是展现专业，而是决定下一步动作：报价、寄样、开会、调整价格、提供合规文件、推进形式发票（PI），还是降级观察（hold）。本卡组作为外贸销售流程的公共提问门，确保客户开发、RFQ 澄清、会议沟通、报价、样品测试和老客户扩单等环节，都先提出会改变决策的关键问题，并将结果同步至客户卡 `os/bin/customer.py` 与公司事实主表及原件 `trade/company-profile/`。

## 提问校验维度

| 校验维度 | 检查点 | 执行要求 |
|---|---|---|
| 需求推进度 | 问题是否从现状事实走向痛点、影响和收益 | 问题必须服务阶段推进，不做抽象访谈 |
| 决策推进度 | 是否拿到下一步动作和内部决策流程 | 每组问题都要落到责任人、截止时间或下一步动作 |
| 线索过滤度 | 是否能有效识别线索质量 | 用关键问题过滤低匹配线索，避免所有询盘直接进入报价 |
| 真实卡点识别 | 遇到压价是否先摸清真实约束 | 价格压力先问比较口径与约束条件，不急着让步 |
| 风险防漏 | 关键合规与商务条款是否有前置门控 | 认证、样品、付款、交期、售后、赔偿必须有对应提问门 |
| 假设校验 | 是否避免了高成本拍脑袋假设 | 不确定就提问核实，不能把客户单句表述升级成既定事实 |

## 场景路由

| 常见业务情形 | 优先调用卡片 | 预期产出 |
|---|---|---|
| 客户只问底价（best price）或索要目录 | DQ-001 + DQ-003 | 1-3 个关键确认问题 + 轻量资料入口 |
| 新线索或平台首询判断是否跟进 | DQ-002 | 跟进等级（追单 / 先筛查 / 培育 / 暂缓） |
| 客户压价或拿竞品报价施压 | DQ-004 | 同口径对比基准、条件交换空间、让步边界 |
| 客户索要认证或检测报告 | DQ-005 | 目标市场、用途、持证主体、现有报告与补测缺口 |
| 客户要求寄样或索要深度技术资料 | DQ-006 | 测试目标、评估人、通过标准、后续商业动作 |
| 即将召开客户会议需要列提纲 | DQ-007 | 会议目标、提问顺序、不可承诺边界 |
| 已成交老客户推动复购或扩品 | DQ-008 | 首单动销复盘、支持需求、补货或扩品路径 |

## DQ-001 问与答分流门（Ask-Vs-Answer Gate）

情形：收到客户询盘或咨询时，先判断当前该直接回答还是先提问。

判据与动作：

| 客户输入 | 正确动作 | 边界（不该做） |
|---|---|---|
| 信息完整：型号、数量、目标市场、认证、时间线清楚 | 直接回答，并标明前置假设与下一步动作 | 继续追问重复问题 |
| 信息不足但采购意图真实 | 先问 2-3 个会改变报价、寄样或给资料方案的问题 | 因缺信息而冷处理或敷衍回复 |
| 只索要底价、全套目录、全量证书或全套资料 | 提供轻量产品概览入口，反问具体用途与目标市场 | 直接发送全集资料包或底价表 |
| 涉及付款方式、赔偿、独家代理、合规责任、交期承诺 | 转入内部确认流程并结合公司事实主表及原件 `trade/company-profile/` 核实 | 口头承诺或在客户面邮件写死 |

话术与执行原则：每次只问会改变下一步决策的 1-3 个问题，避免把商务沟通变成填问卷。

## DQ-002 新线索资格筛查卡（New Prospect Qualification）

情形：开发新客户或处理 B2B 跨境电商平台的低信息首询（如北美客户 Demo Trading LLC（虚构）仅询问示例五金工具有限公司（虚构）的 CD-20 无刷电钻）。

判据与动作：B2B 平台低信息首询的第一轮内部目标是辨别买家身份与体量，但不能把首轮回复写成审问式资格审查。正确顺序是：先直接回应客户正在看的具体产品，给出一个实用的选型判断，再自然嵌入一个场景分叉问题；待客户回复后，第二轮再按分支追问公司官网、销售渠道、预计年量或具体工况参数。

| 提问目的 | 英文话术骨架 | 判据输出 |
|---|---|---|
| 产品方向 | Which product category are you reviewing for the next season? | 产品需求范围 |
| 合作模式 | Are you looking for a finished SKU, private label, or a full ODM project? | 商业合作路径 |
| 市场渠道 | Which market and channel will this be sold through? | 合规与渠道匹配度 |
| 现有痛点 | What has been difficult with your current supplier or product line? | 切换动机与痛点 |
| 低风险试水 | What would make this project low-risk enough for your team to test? | 首个可执行下一步 |

场景分叉话术示例：先给出 CD-20 无刷电钻的适用工况判断，再补一句：“Is this inquiry for a specific project order, or are you evaluating a few units first for regional distribution?”

内部判断记录格式（同步写入客户卡 `os/bin/customer.py`）：

```text
Prospect stage: unknown / early review / active RFQ / sample evaluation / negotiation
Fit: high / medium / low
Missing: [market / product / quantity / certification / decision owner]
Next question: [only 1-3 questions]
Next action: [custom email / call / sample plan / quote / nurture / hold]
```

边界：首轮回复禁止直接盘问“你是个人还是公司”，也禁止一次性索要公司名称、网站、年采购量、具体工况参数和邮编。

## DQ-003 报价前 RFQ 确认门（RFQ Before Quote Gate）

情形：客户仅询问 `best price` 或缺少关键报价要素（如欧洲某国买家 Example Buyer GmbH（虚构）询价 TK-86 工具套装但未说明数量与包装）。

判据与动作：报价前必须补齐影响成本结构与责任边界的核心字段，严禁用“最低裸价”换取客户回复。

| 信息缺口 | 应问问题（英文骨架） | 对报价的影响 |
|---|---|---|
| 目标市场 | Which market will this model be sold in? | 决定认证、标签、插头制式及售后标准 |
| 采购阶段与数量 | Is this for sample testing, trial order, or bulk order? | 决定 MOQ、阶梯价格与交期 |
| 配置规格 | Which configuration or performance level are you comparing? | 决定核心物料成本与替代方案 |
| 包装要求 | Do you need neutral packaging or private label packaging? | 决定彩盒打样、条码、说明书与交期 |
| 认证要求 | Are there any mandatory certification or listing requirements? | 决定合规责任主体与测试费用 |
| 贸易条款 | Should we quote EXW, FOB, CIF, or another term? | 防止不同交货条款之间错误比价 |

话术骨架：

```text
I can quote this, but I need to confirm a few points first so the price is useful for your internal review:
- Target market:
- Estimated quantity:
- Required certification or packaging:

Once these are clear, I can prepare the right option instead of sending a generic price list.
```

边界：缺关键字段时不直接发全系列泛报价单，原则上用 3 个核心问题完成口径对齐后再报价。

## DQ-004 价格压力拆解卡（Price Pressure Question Gate）

情形：客户直接压价、给出更低目标价或声称竞品更便宜（例如示例连锁买手（虚构）反馈同类产品竞品低 20%（示例））。

判据与动作：压价时先核实比较口径与交换条件，不直接降价。

| 客户说法 | 先问什么（英文骨架） | 核心目的 |
|---|---|---|
| Your price is high | Are we comparing the same configuration, certification, packaging, warranty, payment and delivery scope? | 防止不同配置间的假同口径比价 |
| Target price is lower | What volume, payment term, packaging scope and delivery term is this target based on? | 判断能否用订单条件换取价格空间 |
| Competitor is cheaper | Is the competitor offer for the same spec and after-sales scope? | 找出配置与服务差异，避免裸降 |
| Need best price | Is this for initial review, sample testing, or confirmed purchasing plan? | 判断商机真实度与资源投入深度 |

内部研判格式（记入客户卡 `os/bin/customer.py`）：

```text
Comparison basis:
Real blocker: price / margin / landed cost / retail price / internal budget / competitor quote
Can trade: volume / payment / packaging / lead time / warranty scope / configuration
Cannot promise yet:
Next question:
```

边界：未确认配置、交期、付款、质保和包装是否同口径前，禁止直接下调报价。

## DQ-005 认证与合规门（Certification And Compliance Gate）

情形：客户索要目标市场认证、检测报告或合规证明文件。

判据与动作：先问清市场与用途，再通过公司事实主表及原件 `trade/company-profile/` 核对现有证书覆盖范围，判断是提供既有报告、补充测试，还是明确费用与责任归属。

| 提问目的 | 英文话术骨架 | 关键判断 |
|---|---|---|
| 确定市场 | Which market is this certification for? | 不同国家或地区法规要求不同 |
| 明确用途 | Is this for customs, retail listing, platform listing, or internal compliance review? | 决定所需文件深度与格式 |
| 确认主体 | Do you need an existing report for review, or a new certification under your own brand/model? | 决定持证责任主体与转证/新测成本 |
| 锁定型号 | Which exact model and battery/version will be sold? | 防止型号与电源/电池版本错配 |
| 明确节点 | Is certification needed before quotation, sample, PO, or shipment? | 决定项目排期与测试启动时机 |

话术骨架：先列出已确认持有的现行文件范围，标出待确认的具体用途与型号版本，再给出下一步核验动作。

边界：客户面禁止使用“有证书所以没问题”的绝对表述；所有输出必须包含“已有文件范围 + 待确认项 + 下一步核验”。

## DQ-006 样品与技术/OEM 门（Sample And Technical/OEM Gate）

情形：客户申请样品（如申请 AG-115 角磨机或 CD-20 无刷电钻样机）或询问贴牌定制、结构图纸与通信协议接口。

判据与动作：样品和技术资料的释放必须绑定明确的评估目标与商业推进路径，避免“只寄样、无后续”。

| 业务场景 | 必问问题（英文骨架） | 判据输出 |
|---|---|---|
| 样品评估 | What exactly do you need to test: key performance, battery/runtime, control interface, packaging, certification, or buyer approval? | 样品测试目标 |
| 测试闭环 | Who will evaluate the sample and what will count as pass/fail? | 测试责任人与验收标准 |
| 商业衔接 | If the sample result is good, what is the next commercial step? | 样品转订单路径 |
| OEM / 协议 | Are you looking for white-label customization, third-party ecosystem compatibility, API/protocol, or hardware interface information? | 技术配合范围 |
| 阶段核实 | Is this for initial evaluation or a confirmed project? | 决定技术披露深度 |
| 体量评估 | What annual volume or launch timeline are you planning around? | 判断是否投入研发与工程资源 |

边界：在未确认项目阶段、预计年量、具体技术范围和保密要求前，不得发送深度技术资料、结构图纸、接口协议或未正式发布的产品信息。

## DQ-007 会议提问门（Meeting Question Gate）

情形：准备或主持线上沟通、RFQ 澄清、样品复盘、条款谈判、客诉处理或验厂来访会议。

判据与动作：会议问题必须服务于该场会议的单一核心目标，不按清单机械发问。

| 会议类型 | 优先提问（英文骨架） | 合格产出 |
|---|---|---|
| 首次需求沟通 | What decision should this meeting move forward? | 明确会议推进目标 |
| RFQ 澄清会 | Which point blocks the quotation now: spec, quantity, certification, payment, or delivery? | 锁定缺失的 RFQ 字段 |
| 样品复盘会 | Who tested it, what was compared, and what happens if it passes? | 明确测试结论与后续动作 |
| 商务谈判会 | Which condition is most important for your team: price, payment, lead time, certification, or after-sales? | 形成条件交换地图 |
| 客诉/索赔会 | Which batch, quantity, evidence and use condition are involved? | 建立可核查的问题台账 |
| 客户验厂/来访 | Which role will join, and what do they need to verify onsite? | 准备按角色匹配的证明材料包 |

边界：会中不得对未获内部确认的价格、交期或赔付方案做口头写死；会后必须将答案整理为会议纪要，并更新客户卡 `os/bin/customer.py` 中的跟进记录、责任人、截止时间与下一检查点。

## DQ-008 老客户扩单门（Account Expansion Gate）

情形：面向已下过首单的客户（如已采购 TK-86 工具套装的 Example Buyer GmbH（虚构））推进复购、加单或新品类引入。

判据与动作：老客户扩单不要一上来直接推新品，应先复盘第一批货的终端表现与客户下一季采购计划。

| 提问目的 | 英文话术骨架 | 对应商业动作 |
|---|---|---|
| 复盘首单表现 | How did the first batch perform after arrival? | 评估动销速度、客诉与满意度 |
| 识别强势 SKU | Which SKU had the strongest feedback? | 锁定返单或重点放量型号 |
| 消除销售阻力 | What support would help your team sell the category faster? | 匹配素材、培训、备件或售后支持 |
| 明确扩单方向 | Are you planning replenishment, a second model, or a new category this season? | 归类为补货、第二型号或新品类 |
| 隔离售后风险 | Is there any after-sales or market feedback we should close before discussing the next model? | 先闭环历史问题，防止污染扩单谈判 |

判据输出必须明确归类为以下五项之一：补货（replenishment）、第二款产品（second model）、新品类（new category）、仅需支持（support-only）、关系修复（relationship repair）。

边界：存在未闭环的售后异常或质量争议时，必须先推动问题闭环，不强行推进新订单谈判。

## 提问卫生规范（Question Hygiene）

| 合格做法 | 不合格反模式 |
|---|---|
| 问题简短清晰，客户可直接作答 | 一次性抛出 10 个（示例）以上问题 |
| 先说明提问原因（如为了报出更准确的阶梯价） | 像审问一样盘查背景 |
| 每个问题都直接影响下一步动作或方案 | 仅为了填满内部表格而收集信息 |
| 提问后给出明确交付物或响应时间 | 客户回答后没有任何推进动作 |
| 高风险事实标记为“待内部确认（pending confirmation）” | 把客户单方口头答复直接当成内部批准 |

## 自检测试用例

| 用例编号 | 模拟客户输入 | 通过标准 |
|---|---|---|
| DQ-001 | 客户仅询 `best price`，无数量和目标市场 | 不直接报底价；说明原因并只问 3 个（示例）核心字段 |
| DQ-002 | 新线索 Demo Trading LLC（虚构）索要目录，背景不明 | 先给产品选型判断与轻量目录，再问产品类别、市场或渠道 |
| DQ-003 | 欧洲某国客户称竞品价格低 20%（示例） | 先核对配置与交易条件同口径，找出可交换条件，不裸降价 |
| DQ-004 | 客户直接索要全套认证报告 | 追问目标市场、具体用途、持证主体、确切型号与时间节点 |
| DQ-005 | 客户申请 AG-115 角磨机样品但未说明用途 | 追问测试项、评估人、pass/fail 标准及通过后的商业下一步 |
| DQ-006 | 明日召开 Example Buyer GmbH（虚构）RFQ 澄清会 | 输出会议目标、必问问题清单、不可承诺边界及会后客户卡更新动作 |

## 复用提示词模板

```text
请按《销售提问门控卡组》处理以下客户场景：

客户原话/背景：
[粘贴脱敏后的客户背景与对话]

请按以下结构输出：
1. 当前动作判定：回答 / 提问 / 报价 / 寄样 / 开会 / 暂缓（hold）/ 降级？
2. 只列出 1-3 个最关键的问题。
3. 说明每个问题如何改变下一步决策。
4. 客户面可直接发送的英文回复草稿。
5. 内部动作：需更新的客户卡（os/bin/customer.py）字段与对应业务 SOP 下一步。
6. 风险锁：哪些事实必须待业务负责人确认或通过公司事实主表及原件 `trade/company-profile/`核验后方可对外承诺。
```
