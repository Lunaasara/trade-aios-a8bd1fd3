# 技能路由（读者：AI）

## 当前业务部（开工先定）

先按 `os/kernel/routing.md` 定业务部，再用 `python3 os/bin/unit.py path <业务部代号>` 解析目录。本文 `<当前业务部目录>/` 均替换为解析结果；单部恒等 `trade/`。业务工具每次显式传 `--unit <业务部代号>`，交接保留业务部与用途，不改全局当前部。公司知识库固定 `trade/knowledge/`；只读本部专属卡及全公司适用纠正，不读其他部客户或价目。纯云端无本地正本不执行 `unit add`。

仅当 `os/config/units.json` 存在且 active 部不少于两个时启用自动判部。主人点名优先；否则客户、产品与当前任务线索全部一致且唯一才选定，`unit.py which "<一句话>"` 不明或冲突返回「需问主人」，不得静默退回主业务部。例如主部蓝牙耳机老客户首次问 B 部智能手表，问本次交易归哪个部。一个部时默认 trade，非法、未知、停用代号仍报错。
同客跨部只用关联标识连接，负责人、阶段、承诺、价格各自独立，不互补字段；关联不决定本次交易归属。开工帧写业务部代号与用途（询盘／报价），下游沿用显式参数。报价单独会话只读本部已批价目，询盘不读 answers 登记的所有部价目。

1. 优先序：主人逐字说出触发句 > 技能 description 的场景语义 > 安装时按回答生成的 task-* 个人技能草稿（需按实际任务补齐并验证）。同题冲突时先用岗位技能，task-* 只补主人专属做法；两个岗位技能同题时，用描述里写了负边界排除对方的那个。
2. 双命中先问一句：两个技能都像、且选错代价不同（出图 vs 出方案、改写 vs 新写）时，先问主人一句「你要的是 X 还是 Y」，不猜。代价相同（如先标题还是先脚本）时按技能正文里写的先后办。
3. 近失召回（对关了自动调用的技能）：主人没说出原句、但意图明显是某个禁用自动调用技能时，不自动开始，也不沉默——回一句「你是想用『<技能名>』吗？」，主人点头（或说出原句）就开始，不必一字不差。每个会话对同一技能最多提醒一次。
4. 同词归属表（外贸版；命中销售场景先过 ft-sales-router 的事实预检）：

   - 「阿里店铺/链接/数据参谋/P4P」只归 ft-alibaba-ops（平台运营语境；普通网址不据“链接”一词误路由）。
   - 「产品图/主图/场景图/详情页」只归 ft-product-visual，由它按需调用 visual-production 通用生图方法。
   - 「想法怎么做/这个点子」只归 goal-shaping。
   - 「借鉴/对标拆解/举一反三」只归 jiejian-buqiang；单说“对标”且要专家判断时归 shang-zhuanjia。
   - 「装第三方技能」只归 skill-intake（评估不等于授权安装）。
   - 「目标模式/跑到能用」只归 goal-runner。
   - 「询盘/RFQ/TM」只归 ft-inquiry-conversion。
   - 「WhatsApp/微信怎么回」只归 ft-chat-reply。
   - 「报价/PI」只归 ft-quotation-pi。
   - 「背调/查公司」只归 ft-prospect-diligence。
   - 「开发信」只归 ft-outreach-writing。
   - 「找客户/开发节奏」只归 ft-customer-development。
   - 「市场/竞品」只归 ft-market-research。
   - 「领英/社媒」只归 ft-social-acquisition。
   - 「展会」只归 ft-trade-show。
   - 「谈判/压价/客户怎么看」只归 ft-negotiation。
   - 「电话/开口/口语英文/跨文化」只归 ft-business-english。
   - 「规格/型号」只归 ft-product-facts。
   - 「认证/验厂/验货」只归 ft-cert-quality。
   - 「合同」只归 ft-legal-contract。
   - 「订单/出货/单证/付款」只归 ft-order-fulfillment。
   - 「索赔/售后」只归 ft-claims-aftersales。
   - 「今天跟谁/客户卡/台账」只归 ft-crm-system。
   - 「复购/第二单」只归 ft-account-expand。
   - 「开会/会后」只归 ft-meeting。
   - 「带新人」只归 ft-team-training。
   - 「独立站/SEO」只归 ft-website-growth。
   - 「不确定属于哪段的销售请求」只归 ft-sales-router。
   - 「上专家/对标/找专家/把关/出方案」只归 shang-zhuanjia。
   - 「红队/对抗审查」只归 red-team。
   - 「整理文件夹/整理旧文件/资料放哪」只归 intake。
   - 「蒸馏课程/资料」只归 knowledge-distillation。
   - 「通用生图/空场景生成/图像合成方法」归 visual-production；产品视觉任务先归 ft-product-visual。
   - 「开始上手/继续上手/上手复盘」只归 onboarding。
   - 「陪我读/深读」只归 deep-reading。
   - 「案例库/挖案例」只归 casebook。
   - 「信号捕捉」只归 signal-capture。
   - 「接另一个 AI」只归 connect-ai。
   - 「ChatGPT 接入」只归 chatgpt-bridge（可选只读桥接，不自动安装远程服务，仅在主人明确要求时启用）。

## 上专家触发总表（H10，写死；命中任一先上专家再出结果）
1. 两份资料口径冲突。
2. 关键字段缺数据、又不属于停手条件。
3. 要落判断性结论（客户定性／型号推荐／价格带判断）。
4. 客户提出包外新情况（独家／低于起订量／新口径／索赔）。
5. 同一问题第二次出现。
6. 认证、交期、金额要对客户落字，但依据不齐。
调用框架：按域走 os/profile/expert-map.md 对应席（背调／报价／认证／物流／谈判／视觉六席）＋专家第一性原理清单；无对应域时走 expert-method.md 的通用专家法。各相关技能开工/停手节已写同一清单（短表），以本总表为准。交付说明必须附**留痕三行**：匹配了谁／用了哪条判据／因此改了哪一处；写不出第三行＝没真上专家，自标待核。

## 个人配置与近失召回
每次路由读取 `<当前业务部目录>/我的系统配置.md` 的生效段（有脚本先运行 `python3 os/bin/adapt_config.py --unit <业务部代号> check`）。同义词只补近失召回，按现有优先序确认一次；不替换客户正文用词。确定命中技能后先查停用清单，命中则回复「你没开这个，要开吗」，未经主人确认不进入技能、不借别名绕过。候选条目不参与路由；配置无效先修复，缺失或空模板标未配置。此限制同样适用于非销售技能；不删除或重命名技能。

## 开工对位与加载记录（指令级）
每件任务在任务记录中留一行，写明实际读取的文件，不把未读内容记成已加载：
`【开工帧】业务部：<业务部代号>｜用途：<询盘或报价>｜任务：<一句话>｜命中技能：<技能名>｜加载：<实际读取的规则、客户卡、公司档案与纠正卡路径>｜专家：<席位或未触发>｜时间：<当轮时间>`
开工须执行 `os/kernel/trade-rules.md` 第一节第 4 条「知识与自适配反射」（第四反射）：必读 `<当前业务部目录>/流程卡.md`、`os/memory/profile.md` 与 `<当前业务部目录>/我的系统配置.md` 生效段，并在开工帧「加载」栏列出实际读取路径；必跑 `python3 os/bin/kb_lookup.py --unit <业务部代号> "<场景词>" --layer all -n 5` 并阅读命中材料；命中 `os/kernel/routing.md`「上专家触发总表」任一条，必须先走 `shang-zhuanjia` 再出结果。无命中如实记录，不得省略检索。
销售任务必读 `os/kernel/trade-rules.md`、`os/kernel/send-gate.md`、`os/kernel/compliance.md`；公司数字按事实锁查来源。
画像读 `os/memory/profile.md`；协作风格档案 只在实例确有对应文件时读，不因缺少旧版专属文件阻塞任务。

## 外贸工具与挂件分工（v0.2）
ft-sales-router 仍是总入口。批量获客、来发信平台操作、群发与跟进计划 → laifaxin-leadgen；铺 B2B 平台背书 → b2b-platforms；单客深挖背调 → ft-prospect-diligence；单封开发信与回复 → ft-outreach-writing。询盘、报价、谈判、合同、跟单、售后、CRM 使用对应 ft-* 技能。
先读挂件 VENDOR.md；挂件的任何自动发送规定均服从 os/kernel/send-gate.md，本系统以 send-gate 为准。
开发项目从 <当前业务部目录>/campaigns/_template/ 复制独立工作副本；原模板中的外部工具路径仅作来源说明，未安装能力不可声称可用。批量平台发送须另接平台并按 send-gate 审核；本地安装不代表已登录或能发送。

## 自维护与 Muse

- 体检／健康 → `python3 os/bin/health.py --unit <业务部代号>`，技能 `self-maintenance`。
- 成长周报 → `python3 os/bin/grow.py weekly`；月度修剪 → `python3 os/bin/grow.py monthly`。
- Muse 安装／同步 → 技能 `muse-platform`，`os/bin/muse_setup.py`、`os/bin/muse_bridge.py`。

## 客户开发流水线
SDR／挖客户／登记台／审信队列 → `ft-prospect-pipeline`；登记、双门、队列由 `os/bin/registry.py` 执行。

## 五家引擎座位（主人可改）
Claude 主会话：结论、核验、客户面落笔；Codex：施工、表格脚本、审查稿；Gemini：批量生成改写、补充审查；Muse：云端定时早报、每日 SDR、心跳、连接器；Grok：X/社媒实时检索、客户动态与竞品舆情。
任何一家缺席，adapt plan 选下一具备实测能力的引擎；第一行明说「降级/顶替：原因、接手方、未核项」。没有合格接手方停在草稿与待核，不虚构可用能力。

底座关口技能不得停用：`ft-sales-router`、`intake`、`red-team`、`onboarding`、`merge-updates`、`self-maintenance`、`skill-intake`、`shang-zhuanjia`、`correction`。配置检查会拒绝这些条目，主人个性化不能取消审核与收件门。

## 收件门的客户联系方式边界

`inbox.py accept` 对所有交件目标执行同一道扫描门：禁止携带客户邮箱、电话、WhatsApp、微信等联系方式的线索表或客户研究卡经 inbox 收编。云端交件须先移除这些内容，只保留无联系方式的研究结论与来源定位，再扫描、确认；客户联系方式由主人在本地既有客户管理流程中维护，不为某个目标目录豁免扫描，也不改变发送闸与询盘不读价目规则。
