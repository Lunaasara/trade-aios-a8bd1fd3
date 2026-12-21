---
name: ft-social-acquisition
description: 规划与起草 LinkedIn、Facebook、Instagram 及短视频的 B2B 外贸社媒获客、个人 IP 内容、短视频脚本与有上下文私信破冰（AI 起草、本人执行，严禁自动操作账号）。触发词：社媒获客、LinkedIn、领英、Newsletter、个人 IP、Instagram、Facebook、短视频脚本、Reels、Shorts、社媒私信、social selling。不用于：纯粹开发信序列走 ft-outreach-writing；公司与买手深度背调走 ft-prospect-diligence；WhatsApp/微信即时聊天走 ft-chat-reply；产品成图与视频物料生成走 ft-product-visual，通用空场景走 visual-production；官网页面与 SEO 落地走 ft-website-growth；正式报价与 PI 走 ft-quotation-pi。
---

读者：AI。

# 社媒获客与内容运营（ft-social-acquisition）

## 当前业务部（开工先定）

先按 `os/kernel/routing.md` 定业务部，再用 `python3 os/bin/unit.py path <业务部代号>` 解析目录。本文 `<当前业务部目录>/` 均替换为解析结果；单部恒等 `trade/`。业务工具每次显式传 `--unit <业务部代号>`，交接保留业务部与用途，不改全局当前部。公司知识库固定 `trade/knowledge/`；只读本部专属卡及全公司适用纠正，不读其他部客户或价目。纯云端无本地正本不执行 `unit add`。


> 知识检索取方法；产品、认证、价格查 `<当前业务部目录>/company-profile/` 事实主表及原件。价格只在主人发起的独立报价流程读取获批价目。


## 什么时候用 / 不用
- 适用：围绕 B2B 外贸获客开展 LinkedIn 个人主页与公司页规划、Newsletter 冷启动与战绩长文起草、Facebook/Instagram/YouTube Shorts/TikTok 短视频脚本与跨平台适配、评论区客户原话沉淀、有上下文的低压私信（DM）草拟、客户访谈内容复用与月度运营复盘。
- 不适用：
  1. 无社媒上下文的冷开发信序列与多轮邮件触达，转 `ft-outreach-writing`。
  2. 单家公司背景、决策链、邮箱格式核验，转 `ft-prospect-diligence`；全品类行业地图，转 `ft-market-research`。
  3. WhatsApp 或微信已建立沟通后的日常推进，转 `ft-chat-reply`；阿里国际站站内询盘，转 `ft-inquiry-conversion`。
  4. 产品主图、产品社媒配图、海报及分镜渲染出图，转 `ft-product-visual`；不含产品主体的通用空场景与信息图，转 `visual-production`；独立站落地页与 SEO 结构优化，转 `ft-website-growth`。
  5. 任何涉及具体单价、折扣、阶梯报价或 PI 出单，转 `ft-quotation-pi`；涉及老客二期复购商业方案，转 `ft-account-expand`。

## 开工先做

先 `python3 os/bin/adapt.py plan --contract research-watch --engine <自己>`，按输出变体执行；交付前 `python3 os/bin/adapt.py verify --contract research-watch --evidence <证据文件>`。上专家触发加 --expert，取本引擎可用的独立调用方法。


开工须执行 `os/kernel/trade-rules.md` 第一节第 4 条「知识与自适配反射」（第四反射）：必读 `<当前业务部目录>/流程卡.md` 与 `os/memory/profile.md`；必跑 `python3 os/bin/kb_lookup.py --unit <业务部代号> "<场景词>" --layer all -n 5` 并阅读命中材料；命中 `os/kernel/routing.md`「上专家触发总表」任一条，必须先走 `shang-zhuanjia` 再出结果。无命中如实记录，不得省略检索。

先读 `<当前业务部目录>/流程卡.md` 与 `os/memory/profile.md`，按主人渠道、市场、付款习惯调整做法；流程卡缺项时用安全默认并在交付末尾提示补，未确认的付款、价格、交期不作对客承诺。
1. 读合规与发送底线：遵循 `os/kernel/trade-rules.md`、`os/kernel/send-gate.md`、`os/kernel/compliance.md` 与 `os/kernel/review-gates.md`。本技能无发送权与账号操作权，禁止读取 `<当前业务部目录>/company-profile/price-tiers.md`，禁止在社媒或私信中给出底价与未批折扣。
2. 读公司事实档案：依次检查 `<当前业务部目录>/company-profile/company-basics.md`（公司定位、域名、团队能力）、`<当前业务部目录>/company-profile/product-master.md`（在售型号与核心参数）、`<当前业务部目录>/company-profile/caliber-table.md`（交期、MOQ、质保、样品与产能对外口径）、`<当前业务部目录>/company-profile/cert-master-table.md`（认证清单与有效原件状态）。
3. 查纠正卡：开工前执行 `python3 os/bin/kb_lookup.py --unit <业务部代号> "社媒" --layer feedback --evidence -n 3` 与 `python3 os/bin/kb_lookup.py --unit <业务部代号> "开发" --layer feedback --evidence -n 3`，命中历史语气、排版、禁用语或口径纠正时直接沿用已定版要求。
4. 查客户反射：若私信或访谈涉及具体买方或已建档联系人，先跑 `python3 os/bin/customer.py --unit <业务部代号> show "<客户名>"` 读卡并核对主渠道；未建档且属实名潜在目标客户，先用 `python3 os/bin/customer.py --unit <业务部代号> new "<客户名>" --domain "<客户域名>"` 建卡并仅记录公开公司与职务字段。
5. 缺料停手校验：同行首次启用若尚未整理 `<当前业务部目录>/company-profile/`（至少需具备主营产品、型号、MOQ 区间、交期区间四项基础事实），立即停在框架层，提示先运行 `intake` 补齐资料；缺认证原件或未核实交付数据时标 `待核` 或 `UNVERIFIED`，不得编造填充。

## 步骤

### 1. 赛道、人脉与渠道边界校准
- 输入：`<当前业务部目录>/company-profile/company-basics.md`、`product-master.md`、目标市场与买家角色描述。
- 动作：
  1. 明确目标赛道趋势、竞争集中度与切入点，提炼三类关键词库：产品/规格词、采购痛点词、替代方案词。
  2. 按四栏划分渠道职责，避免指标混用：个人号承接观点、个人商业名片与信任建立（走个人 IP 路线者以个人号为主阵地）；公司页承接品牌背书、产品清单与交付证据；私信 DM 承接有上下文的对话推进；短视频渠道承接直观演示与搜索入口。
  3. 若主人尚未提供现有主页链接、目标买手职位、地区与过往高/低表现帖文，列出待补项清单再推进。
- 产出：《社媒定位与渠道分工表》（L0 内部规划）。

### 2. 八大支柱选题矩阵与月度排期
- 输入：公司真实战绩（去敏成交、索赔逆转、拒单标准）、`caliber-table.md`、销售一线高频异议。
- 动作：
  1. 从八大内容支柱配比选题：赛道趋势判断、买手痛点与误区、关键词产品与场景、采购/质检方法论清单、去敏战绩复盘、工厂与交付幕后、产品与认证证据（须在 `cert-master-table.md` 有当次原件）、运营迭代复盘。
  2. 示例（虚构）：卖方「示例五金工具有限公司（虚构）/ Example Hardware Tools Co.（fictional）」围绕 CD-20 无刷电钻、AG-115 角磨机与 TK-86 工具套装，可策划《欧洲渠道采购无刷工具的电池与包装合规自查清单（示例，非真实）》或《为什么我们拒绝纯比价不核规格的急单（示例，非真实）》。
  3. 按节奏排期：只定日/周/月动作节奏（每日轻互动与原话记录、每周整理主题与淘汰僵尸线索、每月更新主页与长内容复盘），不设机械日更或每日加人硬指标；将长文与战绩复盘安排在整块深度创作时段，碎片时间仅处理评论回复草稿与短贴排期。
- 产出：《双周/月度选题与支柱配比表》（L0）。

### 3. 个人 IP 长文与 Newsletter 起草（含 30 天冷启动）
- 输入：选定单篇主题、去敏战绩事实或产品/合规依据。
- 动作：
  1. 冷启动分三阶段推进：D1–7 定名定位并备齐 5 个带钩子首轮选题，完成首篇骨架；D8–14 主人亲自发布首篇，置顶订阅入口并配发不超过每日平台安全阈值的有上下文引流私信草稿；D15–30 推出第二篇（附可下载选型清单 PDF 骨架），把前两篇拆成 3–5 条短帖复用并完成首月复盘（稳定期保持双周 1 期节奏）。
  2. 长文按四段骨架组织：具体采购痛点或冲突开场 → 去敏真实案例与带温度的场景细节（不写绝对未脱敏客户名）→ 可落地的采购判断或降风险洞察 → 条件式二选一 CTA。单帖采用六段结构：Hook（场景冲突）→ Context → Insight → Proof/Example → Takeaway → Soft/Conditional CTA。
  3. 标题五招择一：开放式提问、经核实的真实公司数据（不编造不混拆）、买手情绪共鸣、买家利益前置、可复用作开发信主题行。
  4. 英文对外终稿严禁翻译腔，须按买方类型拨动语气（大型流程型零售商如 Example Buyer GmbH（虚构）侧重冷静数据与风控逻辑，贸易与关系型客户如 Demo Trading LLC（虚构）可保留人情温度），交 `ft-outreach-writing` 按口径打磨。
  5. 示例英文条件式 CTA（文末二选一引流，禁用软性 "Let me know"）：
     `Comment "CHECKLIST" if you want our CD-20 / AG-115 pre-shipment QC sheet, or DM your target market and I'll share the compliance notes.`
- 产出：中文骨架 + 英文终稿草稿 + 拆条短帖包（L2，标明禁止自动发布）。

### 4. 短视频脚本与跨平台适配（LinkedIn / Reels / Shorts / TikTok）
- 输入：具体产品演示点、产线/质检过程或客户高频 FAQ。
- 动作：
  1. 选定主投平台并差异化适配：LinkedIn 侧重采购避坑与专业判断；YouTube Shorts 侧重搜索关键词与清晰 FAQ 字幕；TikTok 与 Instagram Reels 侧重前 3 秒强画面动作与对比；独立站产品页嵌入时补足文字证据与表单引导。
  2. 编写 15–60 秒脚本，严格套用六段模板：Hook（第一屏抛冲突）→ Scene（产线/工况画面）→ Demonstration（实物动作证明）→ Insight（为何影响采购成本或售后）→ Proof（实测/认证原件/对比画面）→ CTA。
  3. 检查无声可读性（完整字幕、清晰主体、干净背景，不露敏感工单与未授权买方商标），如需含产品的分镜视觉稿交 `ft-product-visual` 生成参考物料，通用空场景交 `visual-production`。
- 产出：《短视频分镜脚本与跨平台字幕/CTA 适配表》（L2 草稿）。

### 5. 评论互动沉淀与低压私信（DM）衔接
- 输入：平台最新评论、主页访客记录、互动名单（由主人提供或截图粘贴）。
- 动作：
  1. 起草评论区回复，将客户在评论里暴露的真实痛点、术语与异议原话摘录进选题库。
  2. 仅针对“有上下文”且匹配目标买手画像的对象（点赞评论、访问主页、共同行业话题、或现有客户）起草私信；禁止无上下文硬推产品目录或报价。
  3. 每条私信明确单一目的（确认痛点、送达一份清单、邀约简短交流），且严禁对已拒收或要求停止联系的对象重复起草。
  4. 示例英文有上下文破冰私信（用于承接对方浏览或互动后的首轮破冰）：
     `Hi [Name], noticed you checked out my post on [Topic] — curious if [pain point] is something your team at [Company] is weighing for Q[X]?`
  5. 若对话进入明确采购需求、WhatsApp 沟通或询价阶段，立即提醒主人手动记触点 `python3 os/bin/customer.py --unit <业务部代号> log "<客户名>" "已确认真实沟通" --ch linkedin`，并切换对应专业技能。
- 产出：评论回复草稿 + 分层私信候选列表（L2，须本人核对对象后发送）。

### 6. 满意客户访谈与发货后证据复用
- 输入：合作稳定且满意度高的在册客户名单、近期发货交付反馈。
- 动作：
  1. 筛选活跃且无未决客诉的满意客户，先拟定征得同意的邀约文案，经主人发出并获明确书面同意后，再整理 15–20 分钟访谈提纲（合作背景、旧痛点、选型体验、量化改善）。
  2. 示例英文访谈邀约（用于征询满意客户同意做去敏案例或视频连线）：
     `We're putting together a short sourcing story on how teams cut [Problem] in [Market] — open to a 15-minute chat to share your side? Everything stays anonymized unless you'd like a tag.`
  3. 访谈后“一稿多拆”：提炼多角度长文与若干 15–20 秒短视频切片；仅在客户明确授权后才可在文末 `@` 对方公司或账号。
  4. 将发货后满意度跟进报告设计为两用：对内与账户深做协同（转 `ft-account-expand`），对外去敏抽离对比数据与细节作为证据类帖文。
- 产出：访谈邀约草稿、访谈提纲、去敏切片清单（L2）。

### 7. 发送前检查与数据闭环迭代
- 输入：待发布草稿、平台后台周期数据（曝光、主页访问、连接请求职位匹配度、评论/私信回复、有效线索数）与销售成交反馈。
- 动作：
  1. 所有拟发布长文、短视频文案与私信草稿在交付前跑 `python3 os/bin/pre_send_check.py --unit <业务部代号> --mode inquiry --file "<草稿文件路径>"`，核查是否有占位符残留、未授权承诺或编造数字；首封大客户私信与重要战绩长文另过 `red-team`。
  2. 每周/每月汇总数据闭环：不以单纯曝光或泛赞数判好坏，重点跟踪目标买手职位互动比、私信推进率与实际转入 `ft-inquiry-conversion` 的有效线索数；砍掉只引来无关同行的主题，将高转化主题升级为专题系列或独立站内容。
- 产出：《内容数据复盘与下周期迭代清单》（L0）。

## 判据与门槛
- 账号安全与合规红线（一票否决）：
  1. 严禁 AI 直接或通过脚本、非官方协议自动登录、发帖、点赞、评论、加好友、私信、批量采集主页或换 IP 多开绕过关联检测；所有发布与私信必须由主人本人确认并在官方客户端执行。
  2. 严禁虚构案例、刷赞刷评论、购买名单或伪装已有合作；个人数据仅收集公开公司与职务，收到退订或拒扰立即标 `do_not_contact`。
- 事实与口径门槛：
  1. 产能、交付周期、MOQ、样品政策、质保条款等数字门槛一律以同行在 `<当前业务部目录>/company-profile/caliber-table.md` 里自填的口径为准；未填写字段禁止推算或写成确定承诺。
  2. 帖子或脚本提及任何认证、测试报告、专利或研发人数，必须能在 `<当前业务部目录>/company-profile/cert-master-table.md` 或 `company-basics.md` 查到当前有效原件或核实记录，否则标 `UNVERIFIED` 并删除该表述。
  3. 引用外部行业或课程演示的涨粉率、打开率、转化率时，必须标注 `行业/外部参考基线，非本司承诺`，不得充当自身战绩。
- 内容质量与转化判据：
  1. 优质内容判据 = 命中明确赛道 + 含目标买手搜索关键词 + 带真实场景或去敏证据 + 有清晰条件式 CTA；无目标职位互动的高曝光判定为低效泛流量。
  2. 私信质量判据 = 有明确触发上下文 + 聚焦对方单一问题 + 不附带未经索取的报价单或硬推销链接。

## 停手条件
1. 缺少基础业务档案：同行首次使用且 `<当前业务部目录>/company-profile/` 缺主营产品、型号、MOQ 区间、交期区间四项底料时，停止产出含具体卖点的终稿，只给通用结构框架并明确提示先补全档案。
2. 涉价格或合同承诺：对方在评论或私信追问单价、折扣、账期、独家代理或赔偿条款时，立即停在内容承接层，转交 `ft-quotation-pi`、`ft-negotiation` 或 `ft-legal-contract`。
3. 认证或交付事实存疑：草稿涉及具体合规标准（如 CE/UL/UN38.3 类电池与电器合规）或交期保证但无当次原件/排产批复时，停止写入正文，转 `ft-cert-quality` 或 `ft-product-facts` 核实。
4. 需要主人授权动作：涉及账号建号/置顶、公开 `@` 客户、发出客户访谈邀约、使用真实客户画面或任何 L2 私信发布时，必须停在草稿态交主人本人确认并手动操作。

## 输出格式

内部交付末尾固定附以下两行（填实际采用内容，不放进客户正文）：

参考知识：<文件名或无命中>
专家留痕：<匹配谁/用了哪条判据/改了哪一处，或未触发>
向主人汇报时按以下固定结构输出，对客或公开文案只给草稿并显式标注安全等级：

```markdown
### 本轮状态与依赖检查
- 档案核验：[已读档案名 / 缺项标「待补」]
- 纠正卡检索：[命中规则摘要或「无新增限制」]
- 自动化等级：**L0（规划/选题/复盘）** 或 **L2（对外帖文/脚本/私信草稿，须主人逐条审定并亲自操作平台发送）**

### 核心方案 / 选题或数据结论
- [一句话结论 + 关键执行动作]

### 对外发布 / 私信草稿（L2 · 待主人审核后手动发布）
- 目标平台与对象：[例如 LinkedIn 个人号 / 某目标买手]
- 触发上下文：[仅私信填写：对方互动/访主页依据]
- 英文终稿 / 脚本：
  [正文内容]
- 中文对照要点：[说明逻辑与 CTA 目的]
- 发前核验：`python3 os/bin/pre_send_check.py --unit <业务部代号> --mode inquiry --file "<草稿文件路径>"` [通过/待补项]

### 下一步动作清单（须主人亲自执行）
1. [例如：在官方客户端手动发布 / 复制私信发送 / 确认后用 customer.py log 记触点]
```

## 反模式
1. **自动化代发与多开绕检**：用脚本或浏览器自动登录、批量加人、定时群发私信或换 IP 规避风控，导致社媒账号永久受限。
2. **盲目追求虚荣指标与硬数量**：只看曝光和泛点赞，或机械执行“每天必发几条、必加多少好友”，忽略目标买手职位匹配度与真实对话率。
3. **无上下文硬推销私信**：一加上好友就发公司介绍、产品全册或报价表，或对未同意联系及已退订对象反复私信轰炸。
4. **编造战绩与越权许诺认证**：把未核实的认证原件、虚构客户案例、外部演示涨粉率或未批准的交期写进公开帖文，甚至直接泄露未脱敏客户名与内部底价。
5. **死守教条不做语调分档**：误信“产品号不能做个人 IP”而放弃个人品牌资产，或不管大零售买手与关系型买手的差异，全文统一用模板式机械口吻或软弱的 "Let me know" 结尾。
6. **短视频缺无声可读性与跨平台一稿通发**：前 3 秒无冲突、无字幕、画面看不清实物工艺与检测动作，且把横屏长内容原封不动硬塞进短视频平台。
7. **翻译腔英文直接发帖**：未经本地化改写直接机翻中式长句（如套用 "I hope this post finds you well"），既影响专业信任感又未经过 `pre_send_check.py` 检查。

## 交接
- 英文长文、Newsletter 终稿与首封高质量破冰私信需要去翻译腔并打磨语气时，交 `ft-outreach-writing`（即时简短社媒对话转多轮聊天时交 `ft-chat-reply`）。
- 需要将帖文或脚本中的技术参数、认证合规描述做事实核查时，交 `ft-product-facts` 与 `ft-cert-quality`。
- 需要高清产品图或含产品的对比图、分镜视觉稿时交 `ft-product-visual`；通用空场景与信息图交 `visual-production`；PDF 清单排版交 `ft-order-fulfillment`。
- 当社媒互动成功引出具体买手询盘或建档需求时，用 `python3 os/bin/customer.py --unit <业务部代号> log "<客户名>" "已确认真实沟通" --ch email` 记录渠道来源后，转交 `ft-prospect-diligence` 做背景补全、`ft-inquiry-conversion` 承接需求，进入报价阶段时交 `ft-quotation-pi`；老客户访谈与复购报告后续深挖交 `ft-account-expand`；高表现长文沉淀为独立站页面时交 `ft-website-growth`；重要首篇与首封大客户私信发前交 `red-team` 独立审查。

公开帖不传 --to，不虚构收件邮箱；收件项仅 INFO，正文检查照常。定向邮件须用实际 --client 与 --to，聊天账号另由人核对。

## 交接：写回 CRM 总表
所有已确认进展用 `python3 os/bin/customer.py --unit <业务部代号> update "<客户名>" --set current_stage=<阶段> --evidence "<本次阶段证据>" --set next_action="<具体动作>" --set due_date=<YYYY-MM-DD> --set ball=<us或them> --set risk_blocker="<风险>" --set evidence_locator="<证据位置>"`；真实互动用 customer.py log 并记录 last_meaningful_touch。开发登记用 registry.py update。阶段＝线索→询盘→已报价→样品→谈判→成交→复购，另有流失/休眠；无阶段证据拒绝上移。草稿阶段只 customer.py note，不更新阶段或真实互动。技能不得直接改表格文件；脚本负责客户卡、总表与同步冲突。
