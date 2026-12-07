---
name: ft-crm-system
description: 用于外贸客户卡建档与台账纪律、互动与承诺记录、next action 与球权判定、漏斗阶段健康度评估、超期未触达扫描、每日「今天该跟谁」及团队交接（CRM / pipeline / follow-up / daily brief / handoff）；不用于单封客户邮件定稿、报价计算、背调或合同合规裁决，这些动作交对应专业技能。
---

读者：AI。

# 客户卡与台账纪律（ft-crm-system）

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。价格只在主人发起的独立报价流程读取获批价目。


## 什么时候用 / 不用
- 什么时候用：对话出现真实客户或新旧线索；需要记录邮件、WhatsApp、微信、阿里国际站 TM、领英或电话/会议互动；抓取主人时间承诺；判断漏斗阶段、球权与客户健康度；生成每日推进清单（今天该跟谁）、红灯预警、周扫数据复盘或团队交接卡。
- 什么时候不用：只做一次性公司背调去 `ft-prospect-diligence`；只做报价与 PI 核算去 `ft-quotation-pi`；只写开发信或客户终稿去 `ft-outreach-writing` / `ft-inquiry-conversion` / `ft-chat-reply`；只处理单证验货跟单去 `ft-order-fulfillment`；处理客诉赔偿去 `ft-claims-aftersales`；系统首次建档整理旧文件去 `intake`。

## 开工先做

先 `python3 os/bin/adapt.py plan --contract delivery --engine <自己>`，按输出变体执行；交付前 `python3 os/bin/adapt.py verify --contract delivery --evidence <证据文件>`。上专家触发加 --expert，取本引擎可用的独立调用方法。


开工须执行 `os/kernel/trade-rules.md` 第一节第 4 条「知识与自适配反射」（第四反射）：必读 `trade/流程卡.md` 与 `os/memory/profile.md`；必跑 `python3 os/bin/kb_lookup.py "<场景词>" --layer all -n 5` 并阅读命中材料；命中 `os/kernel/routing.md`「上专家触发总表」任一条，必须先走 `shang-zhuanjia` 再出结果。无命中如实记录，不得省略检索。

先读 `trade/流程卡.md` 与 `os/memory/profile.md`，按主人渠道、市场、付款习惯调整做法；流程卡缺项时用安全默认并在交付末尾提示补，未确认的付款、价格、交期不作对客承诺。
1. 核对基础档案：先读 `trade/company-profile/company-basics.md`（确认我方公司发件域名以判定球权）与 `trade/company-profile/caliber-table.md`（确认分层标准、跟进周期与超期阈值）。若 `trade/company-profile/` 尚未备齐最低四项（产品、型号、起订量、交期区间），先停手并提示先走 `intake` 建档，严禁凭空补数字。
2. 触发客户反射（`os/kernel/trade-rules.md`）：遇到具名客户立即执行 `python3 os/bin/customer.py show "<客户名>"` 读卡；无卡先运行 `python3 os/bin/customer.py new "<客户名>" --domain "<客户域名>"` 建卡；查看「今天该跟谁」时执行 `python3 os/bin/customer.py today`。
3. 触发纠正反射：执行 `python3 os/bin/kb_lookup.py "CRM" --layer feedback --evidence -n 3` 与 `"跟进"`，同型按已纠正口径执行。
4. 缺口停手触发：找不到最近往来（收件与已发均不可见）、客户主渠道未标明、或主人仅口头提及未给边界的报价/交期承诺，先标「待补」并停手询问，不靠猜推进阶段。

## 步骤
1. **拉取客户卡与多渠道事实**
   - 输入：主人点名客户、聊天截图、邮件线程或日报/周扫指令。
   - 动作：读 `trade/clients/<客户名>.md` 当前 `stage`、`ball`、`next_action`、`due_date`、`risk` 与主渠道标签；读取最近 14–30 天往来（邮箱连接器可用时拉取线程最后一封，不可用时请主人贴出最后一封或最新截图）。
   - 产出：当前客户卡快照与来源状态（`已核邮箱 / off-channel 不可自动回读 / 待补`）。
2. **双边核验与球权、发没发判定**
   - 输入：上一步线程记录与主人说明。
   - 动作：执行「发件箱盲区铁律」——邮箱客户必须同时核查我方 `in:sent`（含退出、婉拒、discontinue 信件），防止把已终止项目当活跃客户；以 WhatsApp、微信、阿里 TM、领英为主渠道的客户注明 off-channel 状态，不以邮箱静默误判逾期。按 `os/kernel/trade-rules.md` 判球权（以最后一封发件域名是否属于 `company-basics.md` 我方域名为准）与「发没发」（所有消息都必须见已发送记录或主人明说「发了」才算发出，草稿只记工作记录）。
   - 产出：经核验的真实触点事件、`ball`（我方 / 客户 / `unconfirmed`）及发件证据口径。
3. **定阶段、算健康度与识别老客户动作类型**
   - 输入：双边往来事实、产品需求与商务进展。
   - 动作：对照阶段退出硬门定当前 `stage`；阶段变化时更新入阶日期，未变则保留原日期以计算停留天数；按五维（Recency 最近触达、Frequency 往来节奏、Monetary/Potential 订单或年量潜力、Intent 购买推进信号、Fit 渠道/市场/合规匹配）分别评估价值 A/B/C/D、温度 T1–T5 与红/黄/绿/灰信号灯（健康提示，不是客户等级）；抓取阻塞点与禁止承诺边界。若为已成交老客户，必须明确本次互动属于 `retain`（常规复购维护）、`repair`（问题修复，闭环前不催新单）、`expand`（相邻型号/新市场/新渠道扩单）还是 `pause`（暂停降级），并补齐当前价值、扩张路径、服务预算、历史风险记忆与下次复盘日。
   - 产出：带证据支撑的阶段、健康度、阻塞点及升级清单。
4. **最小差异写回、承诺抓取与审计留痕（Delta Write-back）**
   - 输入：核验后的状态变化与主人后续动作。
   - 动作：仅写最小真实变更，严格区分字段写入权限：
     - 新来信或外部观察可更新 `current_situation`、`ball`、`next_action`、`last_inbound` 与证据定位，**绝不更新 `last_touch`**。
     - 内部分析或待发草稿可记内部 `next_action`，**绝不更新 `last_touch`**。
     - 真实触达落地后，立即运行 `python3 os/bin/customer.py log "<客户名>" "已确认真实沟通" --ch email` 更新 `last_touch`；若拟写状态与客户卡一致，独立回读返回 `VERIFIED / NO_CHANGE`，不重复追加时间线。
     - **发送证据**：只有主人明确确认已发或看到已发送记录才算发出；所有草稿只用 `python3 os/bin/customer.py note "<客户名>" "草稿待审，未确认发送"` 记工作记录，不更新 last_touch。
     - 主人说出「我明天回他 / 周五前给回复」等承诺时，当场执行 `python3 os/bin/customer.py promise "<客户名>" "确认资料后回复" --due "<YYYY-MM-DD>"`。
     - 收到退订请求（如回复 unsubscribe）时，立即在客户卡标 `do_not_contact`，确保 `python3 os/bin/customer.py today` 自动排除。
   - 产出：更新后的 `trade/clients/<客户名>.md`；独立回读确认 `VERIFIED` 后才向主人汇报「客户状态已核验回落」。
5. **生成今日推进清单、周扫数据闭环与交接**
   - 输入：全量活跃客户卡、`python3 os/bin/customer.py today` 输出与周扫周期需求。
   - 动作：
     - 日常：按 P0 优先推进、红灯逾期/风险、待收款、新增线索/样品/订单输出今日指挥台，不把「无日期/待查来源」塞进催促清单（先补来源与日期）。
     - 周扫：汇总三张闭环表并回写客户主档（不另建第二套真相）：① **询盘来源表**（记录客户名、日期、来源帖/渠道、内容类型标签、解决的痛点、有效对话与 2 个月观察窗成交率；来源不明时可建议问客户 `"How did you find us?"`，评论区已注明则免问）；② **内容/询盘健康度三维表**（核对受众头衔占比、公司是否行业内、流量是否落入目标国，以真实询盘与成交为准，曝光与点赞不入账）；③ **分层超期扫描**（列出缺少 `owner` 或 `due_date` 及超期未触达客户）。
     - 交接：同事接手时输出完整交接卡，确保无需翻几十封邮件即可续跟并守住不可承诺边界。
   - 产出：今日执行简报、周扫校准结论、交接卡或转交下一专业技能的指令包。

## 判据与门槛
1. **客户记录最低字段（缺一不可）**：公司名（不只写联系人）、联系人与角色、国家/市场、渠道类型（retailer / distributor / brand / importer / marketplace / factory / unknown）、意向产品（如示例产品 CD-20 无刷电钻、AG-115 角磨机、TK-86 工具套装）、当前阶段、球权、具体 `next_action`、负责人 `owner`、截止日期 `due_date`、风险与禁止承诺边界、可回溯 `evidence` 定位。
2. **阶段退出硬门（严禁无证据跳级）**
   - `New Lead` → `Researched`：只收邮箱不算已背调，须查明官网、渠道、目标市场与命名决策人路径。
   - `Contacted` → `Replied`：只回 `"Thanks"` / `"Noted"` 不算 `Replied`，须包含需求、问题或业务反馈。
   - `Replied` → `Qualified`：须补齐型号、数量、贸易术语、目的港或核心约束，缺关键字段不得急着报价。
   - `Quoted` / `Sample` → `Negotiation`：寄出或收到样品不能自动进谈判，必须有测试结果、决策人与下一商业动作。
   - `PI Sent`：PI 发出未付款不等于成交或到账；明确推进 PI 可依证据评温度 T1，价值另判。超过约定付款日仍未收款须标 `Payment Pending` 与逾期风险。
   - `Shipped`：出货完成不能只结案，必须新建售后跟进、复购或扩单 `next_action`。
3. **分层跟进与超期门槛**：具体天数与等级划分由**同行在 `trade/company-profile/caliber-table.md` 里自填**。若尚未自填，先按以下行业通用参考阈值起跑并提示主人确认：
   - 价值 A 客户：建议每 7 天必须有明确下一步或等待理由，可配优先支持与定期复盘（须对齐真实交付能力，不空承诺）。
   - 温度 T1–T2 客户：按双方已确认的采购节点推进，不能等待价值层的例行复盘日；具体跟进先查主渠道与最后往来。资料实际发送后，才可起草提醒；提醒时间与授权按当次情形确定。
   - 价值 B 客户：建议每 30 天检查一次，补齐资格问题并限定跟进窗口。
   - T4–T5 低频培育（价值单列）：建议每 60–90 天低频触达，不抢占一线时间；已确认价值 D 的不匹配或无效客户暂停主动投入。
   - **例外铁律**：处于 `Order Execution`、`Aftersales / Repair`、付款、出货或质量争议中的客户，**不按分层周期等，按风险当天处理**。
4. **信号灯判据**
   - 红灯：球权在我方（客户等回复）、存在付款/出货/质量/合同/售后风险、交接缺少 `owner` 或 `due_date`、超过 `caliber-table.md` 自填超期阈值。
   - 黄灯：球权在客户或等我方内部确认、样品/报价后尚未到强催窗口。
   - 绿灯：我方已回复且客户有明确等待节点、无阻塞。
   - 灰灯：旧线索、信息残缺或来源未核验（`source pending` 严禁冒充已确认）。
5. **合规与隐私最小化（`os/kernel/compliance.md` & `send-gate.md`）**
   - 证据只记日期、邮件主题、截图路径、时间范围与 12–20 词内短引；严禁整段粘贴邮件/微信全文、私人住址/家庭信息、银行账号、完整合同文本或内部底价。
   - 平台站内消息不夹带私人邮箱与电话（除非平台允许且客户主动索要）；开发信须带发件人真实身份与退订声明（`"Reply 'unsubscribe' and I won't email you again."`）。
   - 权限级别：客户卡读写、分级、翻译、逾期提醒属 **L0**；固定模板批量问候属 **L1**（默认关闭，见 `os/answers.json`）；任何含报价、交期、付款、合同、索赔或对大客户首封的跟进文案属 **L2**，逐封人审且不代发。

## 停手条件
1. **基础事实缺失**：`company-basics.md` 未登记我方域名（无法判球权），或 `trade/company-profile/` 最低四项未建档。
2. **渠道核验受阻**：邮箱无 `in:sent` 记录且主人未贴最新发出内容，或 off-channel 客户缺少最新截图，此时不得猜测死活或改写阶段。
3. **触发升级红线（必须停手报主人拍板，不得只记 CRM 笔记）**：
   - 客户要求账期、OA、延迟付款、尾款后放单或信用额度；
   - 客户要求独家代理、赔偿、chargeback、罚款或长期锁价；
   - 客户要求更改认证、铭牌、标签、说明书或测试报告；
   - 发生质量投诉、退款、补货、召回或产品责任争议；
   - 客户索要核心源代码、固件协议或上游供应链机密；
   - 订单卡在包材定稿、产前样、认证、订舱、尾款或放单。
4. **写回未回读验证**：未拿到客户卡 `VERIFIED` 回读结果前，停止并如实报告「待核验/待补」，不得宣称已落库。

## 输出格式

内部交付末尾固定附以下两行（填实际采用内容，不放进客户正文）：

参考知识：<文件名或无命中>
专家留痕：<匹配谁/用了哪条判据/改了哪一处，或未触发>
### 1. 每日推进 / 日报格式（给主人）
- **结论**：今日先推进 Top 3 客户（示例，非真实：`Example Buyer GmbH（虚构）` 核对 CD-20 无刷电钻样品反馈）、红灯预警与潜在断点。
- **1. 今日完成**：客户名｜真实进展｜渠道与证据定位（如 `邮件主题 / 截图路径`）。
- **2. 今日判断**：阶段与停留天数｜球权（我方/客户/`unconfirmed`）｜健康度与信号灯｜客户真实意图。
- **3. 风险与升级**：阻塞点｜禁止承诺边界｜需主人或工厂/财务/物流/QC 确认事项。
- **4. 明日与承诺计划**：Top 3 `next_action`｜`owner`｜`due_date`｜已通过 `python3 os/bin/customer.py promise "<客户名>" "主人确认的承诺" --due "<YYYY-MM-DD>"` 抓取的承诺。
- **5. 台账写回状态**：`客户状态已核验回落（VERIFIED / NO_CHANGE）` 或 `待补字段清单`。

### 2. 单客户状态卡 / 团队交接格式（示例，非真实）
- 客户 / 国家 / 渠道：`Demo Trading LLC（虚构）`｜美国｜进口商（importer）
- 卖方与意向产品：`示例五金工具有限公司（虚构）/ Example Hardware Tools Co.（fictional）`｜AG-115 角磨机、TK-86 工具套装
- 当前阶段与球权：`Quoted`（停留 9 天，示例，非真实）｜`ball=客户`｜健康度 `A / 黄灯`
- 客户最新请求与我方已做：客户询 500 套交期与包装方案（示例，非真实）；我方已于 3 天前发不含最终交期的初版规格说明（证据：`邮件主题 + 截图定位`）。
- 未完成事项与阻塞点：工厂排产交期未批复；等待客户确认目标认证要求。
- 不可承诺边界：未获批交期前不得写具体出货日，草稿只写 `"I cannot confirm shipment for that date"` 或 `"I'll confirm and get back to you"`（用于交期未定时的克制表态）。
- 下一步与负责人：`owner=业务员A`｜`due_date=见 caliber-table.md 周期或具体日期`｜动作：内部锁交期后转交报价复核。
- 若附带客户跟进文字：**仅输出草稿，标明「L2 逐封人审草稿（AI 不直接发送；发前须跑 `python3 os/bin/pre_send_check.py --mode inquiry --file "<草稿文件路径>" --client "<客户名>" --to "<收件人邮箱>"`）」**。

## 反模式
1. **流水账式记录**：只写「已跟进」「客户未回」「继续跟进」，没有具体动作、负责人、日期和证据定位，导致团队无法接手、周复盘看不出卡点。
2. **发件箱盲区误判**：只搜索收件箱不查我方 `in:sent`，把已经由我方或客户明示退出、放弃的项目当成活商机反复跟进。
3. **无证据跳级与虚假高意向**：收到样品就标「谈判中」、PI 发出未收款就标「高意向」、客户只回 `Thanks` 就标「已回复」、出货完直接结案而不建售后与复购动作。
4. **未发出内容污染触达记录**：把内部分析、未发出草稿、沟通计划或未核实发送的高风险报价/PI 记入 `last_touch`，甚至不经回读直接宣称「已更新 CRM」。
5. **多表并行撕裂真相**：展会临时表格、个人备忘与外部 CRM 各自记录却不回流 `trade/clients/<客户名>.md`，导致交接时接手人必须重翻几十封历史邮件。
6. **把虚荣指标与原始隐私写进台账**：将浏览量、点赞数当成果却不追踪真实询盘与 2 个月成交率；或将邮件/聊天全文、私人信息、银行账号、完整合同与底价直接粘贴进客户卡。
7. **风险事件降级处理**：客户已经提出账期、独家、索赔、认证变更或交期卡点，仍只在台账写一句「继续沟通」，未触发停手升级与禁止承诺边界。

## 交接
- 首次落地缺少 `trade/company-profile/` 基础资料：交给 `intake` 整理历史文件并抽取最低四项。
- 新线索缺少公司背景、渠道属性或决策人路径：交给 `ft-prospect-diligence` 补齐背调后回写客户卡。
- 确定 `next_action` 需要对外发信或消息回复：按渠道分别交给 `ft-outreach-writing`（开发信）、`ft-inquiry-conversion`（平台询盘）、`ft-chat-reply`（WhatsApp/微信）或 `ft-outreach-writing`（英文润色）；发前须过 `python3 os/bin/pre_send_check.py --mode inquiry --file "<草稿文件路径>" --client "<客户名>" --to "<收件人邮箱>"`。
- 进入正式报价/PI、条款博弈或高风险交付：交给 `ft-quotation-pi`（先跑 `python3 os/bin/quote_calc.py --term "<贸易术语>" --unit-price "<已批单价>" --qty "<数量>"`）、`ft-negotiation`、`ft-legal-contract`、`ft-cert-quality`，重大对外报价与首封另交 `red-team` 审查。
- 订单落地、售后或老客户增长：分别交给 `ft-order-fulfillment`、`ft-claims-aftersales`、`ft-account-expand`；会议前后交给 `ft-meeting`。
- 可复用判断规律与团队短板：沉淀交给 `casebook` / `knowledge-distillation`，新人日报与台账训练交给 `ft-team-training`；多意图复杂请求先交 `ft-sales-router`。

## 交接：写回 CRM 总表
所有已确认进展用 `python3 os/bin/customer.py update "<客户名>" --set current_stage=<阶段> --evidence "<本次阶段证据>" --set next_action="<具体动作>" --set due_date=<YYYY-MM-DD> --set ball=<us或them> --set risk_blocker="<风险>" --set evidence_locator="<证据位置>"`；真实互动用 customer.py log 并记录 last_meaningful_touch。开发登记用 registry.py update。阶段＝线索→询盘→已报价→样品→谈判→成交→复购，另有流失/休眠；无阶段证据拒绝上移。草稿阶段只 customer.py note，不更新阶段或真实互动。技能不得直接改表格文件；脚本负责客户卡、总表与同步冲突。
