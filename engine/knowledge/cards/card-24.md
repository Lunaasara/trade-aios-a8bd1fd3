# 邮箱与企业域名背调准入卡组

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：成品卡组（销售动作卡/判据卡/话术卡）｜来源：维护者实战知识脱敏改写，非原文
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

## 核心结论

客户邮箱和官网不是“查得越多越好”，而是用来回答一个销售决策问题：这条线索是否真实、买方是谁、产品是否匹配，以及下一步该直接报价、先做资格确认、寻找决策人、轻触达培育还是风险挂起（Risk Hold）。

实操分为两条入口：

1. **个人邮箱或低信息线索入口**：把邮箱前缀、地区/时区线索、询盘正文、行业关键词和公开人岗信息，转化为带置信度标签的低置信度身份假设。
2. **企业域名或官网入口**：把官网首页/关于页、产品线页、历史网页快照、公开公司主页、流量与市场信号以及同类站点，转化为客户简报（Account Brief）、产品匹配度、首回切入角与下一步动作。

若线索仅有邮箱、电话、姓名或平台有限字段，尚不足以形成公司简报，应先通过知识查询 `os/bin/kb_lookup.py` 调取低信息身份恢复与资料释放准入卡，完成基础身份收敛后再回到本卡组执行邮箱与域名判断；既有客户历史记录统一先查客户卡 `os/bin/customer.py`。

## 操作结构图

以下两张结构图用于规范背调顺序与信号边界。公开社媒、流量估算、历史网页快照及贸易数据等外部信息仅作人工研判的辅助信号；涉及社媒平台时，不做自动登录、批量浏览、批量采集或自动化账号操作。

| 图表编号 | 流程主题 | 核心用途 |
|---|---|---|
| EDG-RV-001 | 低信息线索身份假设漏斗 | 个人邮箱或薄信息询盘的身份推断与首回前分流 |
| EDG-RV-002 | 官网与市场信号映射图 | 企业域名商业模式判断、首回切入角提炼与同类拓展 |

### EDG-RV-001 低信息线索身份假设漏斗

```text
低信息询盘
  -> 邮箱类型核验
  -> 询盘正文与产品需求信号
  -> 邮箱前缀 / 姓名线索
  -> IP / 地区 / 时区线索
  -> 行业与产品关键词筛选
  -> 公开公司 / 人岗交叉匹配
  -> 标注置信度（high / medium / low / guess）
  -> 先确认资格（qualify first）或风险挂起（risk hold）
```

| 步骤 | 能说明什么 | 不能说明什么 | 输出字段 |
|---|---|---|---|
| 邮箱类型核验 | 区分企业域名、免费邮箱、平台匿名邮箱或主体不一致 | 不能单独判定客户质量高低 | `email_type` |
| 询盘正文分析 | 产品意向、应用场景、数量区间、目标市场、专业度与紧急度 | 不能单独证明真实采购权 | `demand_signal` |
| 邮箱前缀/姓名线索 | 可能的姓名、品牌词、公司缩写或年份 | 不能仅靠同名匹配锁定身份 | `search_keywords` |
| IP/地区/时区线索 | 可能的所在地区、时区与沟通语言方向 | IP 可能受代理、出差或平台转发影响 | `region_hypothesis` |
| 行业/产品筛选 | 缩小公开人岗或目标公司候选范围 | 不等同于当前在职状态或实际采购角色 | `candidate_filter` |
| 公开交叉匹配 | 通过官网、公司主页、公开职位与产品线互相印证 | 不能把单一平台同名账号当作事实 | `identity_hypothesis` |
| 置信度标注 | 标明 `high / medium / low / guess` 四个等级 | 不可作为对客展示的背调依据 | `confidence` |
| 下一步动作 | 分流至跟进、先确认资格、培育或风险挂起 | 身份未明前不发底价、全套证书或敏感资料 | `customer_question` |

### EDG-RV-002 企业域名与市场信号映射图

```text
企业域名 / 官网
  -> 经营主体与联系方式核验
  -> 产品与方案匹配度（Product Fit）
  -> 商业模式信号（Buyer Model）
  -> 流量与来源结构信号
  -> 地域分布与渠道假设（GEO）
  -> 同类站点种子清单（Similar Sites）
  -> 首回切入角（Opening Angle）
  -> 沉淀至客户卡与知识库
```

| 信号维度 | 可能说明 | 销售用法 | 边界条件 |
|---|---|---|---|
| 主体与联系方式 | 是否持续经营、服务区域与实体联络方式 | 决定是否进入深度背调 | 官网文案可能包装，地址可能是虚拟办公室 |
| 产品/方案页面 | 客户在卖什么、服务哪类终端、缺什么品类 | 寻找产品互补点与切入角 | 单页展示不代表当下有明确采购计划 |
| 商业模式 | 品牌方、进口分销商、连锁零售、工程项目或服务商 | 决定资料包颗粒度与首问方向 | 仅作商业模式假设，需在沟通中验证 |
| 流量与来源 | 直接访问、自然搜索、社媒、引荐或邮件流量占比 | 判断获客重心与渠道打法 | 流量大小不等同于真实销量或采购额 |
| 地域分布（GEO） | 网站主要访客所在国家或区域 | 预判认证、包装、语言与市场优先级 | 访问来源不等同于实际下单市场 |
| 同类站点 | 同类型经营主体的潜在池 | 扩展同类开发名单与检索关键词 | 每个新账号必须独立重新验证 |
| 首回切入角 | 把零散背调转成一封有针对性的回复 | 避免泛泛发目录和盲目报全价 | 严禁对客暴露反查工具与数据来源 |
| 记录沉淀 | 形成身份、匹配度、市场、风险与下一步字段 | 供后续跟进与团队交接复用 | 不保存个人隐私、IP 或未脱敏原始记录 |

## 场景路由表（Router）

| 业务场景 / 销售问题 | 优先调用卡片 | 预期输出 |
|---|---|---|
| “这个免费邮箱/低信息询盘可信吗？” | EDG-001 + EDG-002 | 身份假设、置信度、资格确认问题 |
| “只有邮箱/电话/姓名/公司名，信息太少” | 通过 `os/bin/kb_lookup.py` 查低信息身份恢复卡 | 四层验证、身份恢复与资料释放边界 |
| “客户用了企业邮箱或给了官网，怎么背调？” | EDG-003 + EDG-004 | 客户简报、买家模式、产品匹配点 |
| “客户网站看起来不错，值不值得重点跟进？” | EDG-004 + EDG-005 | 匹配度、采购意图、承载力与市场信号 |
| “首回怎么切入，不想泛泛发产品目录” | EDG-006 | 定制切入角、匹配证据与单步推进问题 |
| “想顺着这个优质客户找一批类似客户” | EDG-007 + 通过 `os/bin/kb_lookup.py` 查客户开发检索卡 | 同类客户画像 DNA、检索词组与排除项 |
| “背调结果和客户记录写到哪里？” | EDG-008 + 写入客户卡 `os/bin/customer.py` | 标准化台账字段、置信度与下一步动作 |

---

## EDG-001 首回前最小背调卡

**适用情形**：收到新询盘、平台商机或初次来信，准备发出首封回复前。

**核心判据**：背调是为了避免报错价、发错资料包或错判客户等级，而不是拖慢响应速度。若 `10 分钟（示例）` 内无法显著提升判断把握，立即转入“先确认资格（`qualify first`）”。

| 输入要素 | 重点核查内容 | 形成判断 |
|---|---|---|
| 邮件正文 | 产品名称、目标数量、销售市场、使用场景、认证要求、交期与专业语气 | `demand signal` |
| 邮箱类型 | 企业域名 / 免费个人邮箱 / 平台匿名转发邮箱 / 主体不一致 | `identity confidence` |
| 公司线索 | 公司名、官网域名、国家地区、签名档职位、电话与办公地址 | `company hypothesis` |
| 产品匹配 | 对方现有品类、销售渠道、价格定位与我方供货能力的重合度 | `product fit` |
| 风险信号 | 首封即索要底价、全套认证、图纸、账期、独家代理或异常大单 | `risk flag` |

**执行动作**：
1. 先查询客户卡 `os/bin/customer.py` 确认是否为老客户、既有跟进中线索或历史黑名单。
2. 按上表在 `10 分钟（示例）` 内完成五项快速扫描，输出最小决策卡：

```text
Decision: pursue / qualify first / nurture / risk hold / reject
Because: （简要依据，如需求具体但为个人邮箱）
Confidence: high / medium / low
Missing: （缺失的关键信息，如目标市场与预计首批数量）
Risk: （潜在风险，如主体不明却索要全套价目表）
Next action: （首回中需要验证的 1-3 个（示例）核心问题）
```

**话术骨架（适用需先确认资格的快速首回）**：
- **英文骨架**：
  `Thank you for reaching out regarding [Product Category / Model]. To make sure we recommend the right configuration and quotation for your market, could you share a bit more about your target sales channel and estimated order volume?`
- **示例应用**（卖方「示例五金工具有限公司（虚构）」回复某欧洲某国未附公司官网的新买家）：
  `Thank you for your inquiry on our CD-20 cordless brushless drill. To prepare an accurate spec sheet and quotation for your market, could you briefly share your company website, target sales channel in Europe, and estimated quantity for your initial order?`

**边界与停手条件**：
- 并非百分之百确定客户资质前，不跳过资格确认直接发全线底价表。
- 最小背调超时 `10 分钟（示例）` 仍无结论，立刻停手发轻确认邮件，不卡死在搜索环节。

---

## EDG-002 个人邮箱低信息线索卡

**适用情形**：来信使用免费个人邮箱（如 Gmail、Yahoo、Hotmail 等），且签名档不完整或未提供官网。

**核心判据**：免费邮箱不等于垃圾线索，但只能形成“低置信度身份假设”，不能直接按已核实的企业大客户处理；单一线索（如仅凭邮箱前缀或 IP）永远不足以定性身份。

| 线索来源 | 可合理推断 | 默认置信度 | 下一步动作 |
|---|---|---|---|
| 邮箱前缀 | 可能的姓名、品牌词、公司缩写或年份 | Low | 仅作为检索关键词，不作定论 |
| IP / 来源地区 | 可能的所在大区或时区 | Low | 仅用于判断回复时段与语言参考 |
| 邮件正文 | 产品兴趣点、项目所处阶段、行业术语专业度 | Medium | 决定提问方向与基础资料颗粒度 |
| 行业关键词 | 潜在的业务范围与采购场景 | Low / Medium | 与公开公司页、产品页交叉核对 |
| 公开人岗信息 | 可能的联系人与所属企业 | Medium | 必须核验公司官网、职位与产品匹配度 |
| 展会名片/平台记录 | 线索来源本身的真实触点 | Medium / High | 与名片或平台留资公司信息交叉核对 |

**执行动作**：
1. 标记置信度等级：`Guess`（纯猜测）级别不得进入正式开发发送队列。
2. 需求表述清楚但使用个人邮箱时，采用轻量回复，在沟通中自然确认公司实体、目标市场与具体用途。
3. 内部留痕采用结构化记录（不暴露给客户）：

```text
email_type: personal / company / platform / unknown
identity_hypothesis: （例如：疑似 Demo Trading LLC（虚构）的采购人员）
evidence_used: （邮件产品词 + 公开公司页交叉线索）
confidence: high / medium / low / guess
do_not_disclose_sources: （IP、公开社交反查路径、第三方贸易线索）
customer_question: （对客自然确认的问题）
```

**话术骨架（轻确认公司与用途）**：
- **英文骨架**：
  `Thanks for your message about [Model / Product]. We would be glad to help with [Model]. Could you let us know your company name or website and which market these units are intended for, so our team can align the right specs and compliance details?`
- **示例应用**（卖方「示例五金工具有限公司（虚构）」回复使用个人邮箱询问 `AG-115 角磨机` 的北美客户）：
  `Thanks for your interest in our AG-115 angle grinder. We can certainly support bulk supply for the North American market. Could you share your company name or website and whether you are looking for retail packaging or OEM branding, so we can send the most relevant spec details?`

**边界与停手条件**：
- 对方若首封即索要完整出厂价目表、全套认证证书、工程图纸、账期或独家授权，必须立即触发 `risk hold`，先核实主体再释放敏感资料。
- 严禁在任何对客话术中提及“通过 IP、社媒检索或海关记录查到对方”。

---

## EDG-003 企业域名实体核查卡

**适用情形**：客户使用企业后缀邮箱来信，或主动提供了公司官网域名。

**核心判据**：先核验“公司实体是谁、靠什么商业模式赚钱、是否持续经营”，再决定资料深度和跟进优先级；官网设计美观不等于实力强，历史页面变化不等于当前采购事实。

| 核查来源 | 重点查什么 | 怎么转化为销售判断 | 边界条件 |
|---|---|---|---|
| 官网首页 / 关于页 | 业务定位、目标市场、服务客户群、成立背景 | 判断买家类型（Buyer Model）与身份可信度 | 官网文案常有美化与拔高 |
| 产品 / 方案页 | 主营品类、价格带、应用场景与技术深度 | 识别我方产品匹配点与品类缺口 | 不可只看单一页面便下结论 |
| 联系 / 网点页 | 实体地址、电话区号、分支机构与服务覆盖 | 交叉核实主体真实性与本地化程度 | 注册地址可能是虚拟共享办公室 |
| 公开公司主页/社媒 | 团队规模、关键岗位、近期动态 | 定位采购/品类/产品决策链角色 | 员工数与在职信息可能更新滞后 |
| 历史网页快照（如 Wayback） | 域名沿革、产品线增减、经营连续性 | 发现老牌转型或新增品类的合作切口 | 历史状态仅作背景参考，非当前事实 |
| 内部客户卡 `os/bin/customer.py` | 历史沟通记录、报价阶段、过往负责人 | 防止内部撞单，承接真实历史上下文 | 以内部有效台账为准，不自动覆盖 |

**执行动作**：
按固定模板输出一份简明客户简报（Account Brief），控制在 `10–20 分钟（示例）` 内完成：

```text
Company: Example Buyer GmbH（虚构）
Domain: example-buyer-domain（虚构占位）
Country / market: 欧洲某国
Buyer model: 区域五金工具进口分销商
Current product line: 电动工具及配件（中端定位）
Business history signal: 经营多年，近年逐步增加锂电工具 SKU
Decision roles visible: Purchasing Manager / Category Manager（可见部分岗位）
Confidence: Medium-High
Next source to check: 确认其无刷工具线是否已有固定主供或存在缺口
```

**话术骨架（内部判断转对客切入，不显露调查痕迹）**：
- 本卡以形成内部实体简报为主，对客转译遵循“顺着对方公开官网业务提问”的原则，具体成句转至 **EDG-006** 执行。

**边界与停手条件**：
- 若官网无法打开、联系方式高度矛盾或存在明显皮包特征，降级为 `low confidence` 并暂停高成本打样/报价投入。
- 禁止把历史网页快照里的旧产品线直接当成客户目前仍在采购的品项。

---

## EDG-004 官网产品匹配与缺口卡

**适用情形**：已确认客户企业官网，需要判断我方产品与客户现有盘子之间是否存在真实商业连接点。

**核心判据**：不能把“客户有网站、都在卖五金工具”当成匹配（Fit）。合格的匹配判断必须能明确写出“对方卖给谁 + 我方补什么缺口 + 对方可能出于什么商业动机合作”。

| 核心排查问题 | 判断说明 | 对应销售动作 |
|---|---|---|
| 客户主营卖什么 | 主力品类、相邻品类及服务的终端人群 | 判定基础相关性与切入优先级 |
| 处于什么价格带 | 高端专业级、中端主流、高性价比、工程项目或服务型 | 匹配相应型号配置与报价颗粒度 |
| 有无我方可补的缺口 | 现有产品线空白、相邻 SKU、套装组合或备件售后需求 | 提炼 `product-line gap` 切入角 |
| 商业角色是什么 | 自有品牌（OEM/ODM）、多品牌代理分销、零售商或项目集成 | 决定是否强调定制能力、包装或渠道支持 |
| 供应链可见度如何 | 是否露出进口来源、合作品牌或备选供应需求 | 评估作为备选/补充供应商的机会 |
| 客户潜在痛点在哪 | 合规认证、交付稳定性、售后备件、多 SKU 组套或利润空间 | 首回只围绕最相关的 `1 个（示例）` 痛点展开 |

**执行动作**：
强制用三句式校验匹配度，写不出来就不算完成匹配分析：

```text
They sell/serve: Example Buyer GmbH（虚构）主要服务欧洲某国中小型工程商及五金分销渠道，现有产品集中在有线工具与手动工具。
Our relevant angle is: 示例五金工具有限公司（虚构）的 CD-20 无刷电钻与 TK-86 工具套装，可补齐其便携锂电与成套礼盒/工程组套空缺。
The likely business reason is: 扩充高周转锂电新品类，同时降低单一供应链依赖。
Confidence: Medium
```

**话术骨架（基于产品线缺口切入）**：
- **英文骨架**：
  `Looking at your current [Existing Category] lineup, we noticed a strong fit for [Our Specific Model/Kit] to complement your range for [Target Channel/User]. Are you currently expanding your [Adjacent Category] selection for the upcoming season?`
- **示例应用**（卖方「示例五金工具有限公司（虚构）」对接「示例连锁买手（虚构）」）：
  `Seeing your strong focus on workshop hand tools, our TK-86 tool kit and CD-20 brushless drill could complement your core range well for DIY and light-pro buyers. Is your category team reviewing new cordless or combo-kit additions this quarter?`

**边界与停手条件**：
- 避免在一封邮件里把全目录几十款产品全部塞给客户；首轮最多锚定 `1–2 款（示例）` 最契合的型号。
- 发现价格带或市场定位完全错位（如对方纯做超低端一次性促销品而我方主打中高端工业耐用工具），果断降级或放弃，不强行硬推。

---

## EDG-005 流量与市场信号判据卡

**适用情形**：客户官网信息有限，或需要评估网站看起来不错的潜在客户究竟侧重哪个市场、哪种获客渠道，是否值得优先投入精力。

**核心判据**：第三方流量工具与公开市场数据只能辅助判断渠道侧重和区域优先级，**绝不能**单独用来证明客户的真实采购体量、资金实力或下单意愿。

| 市场信号 | 可能说明 | 实操用法 | 严格边界 |
|---|---|---|---|
| 直接访问（Direct） | 品牌认知度或老客户复购黏性较强 | 评估其品牌沉淀与终端拉新独立性 | 不等同于实际销售额 |
| 自然搜索（Search） | 具备一定 SEO 积累与被动获客能力 | 观察核心流量词与重点推广品类 | 工具样本量不足时误差较大 |
| 付费投放（Paid） | 正在主动投放广告抢占市场 | 反映当前主推品或市场扩张动作 | 当前是否仍在投需现查验证 |
| 社媒流量（Social） | 依靠社媒内容种草或品牌展示 | 寻找内容互动切入点与受众偏好 | 粉丝或社媒热度不等于 B2B 采购力 |
| 访客地域（GEO） | 网站主要访问流量来自哪些国家/区域 | 预判认证标准、插头/电压、包装与语言重点 | 访问地不等于实际收货/订单市场 |
| 同类站点（Similar） | 与之定位相近的同类型公司池 | 用于扩展相似客户开发清单 | 名单中的每家公司均需重新背调核验 |

**执行动作**：
所有流量与市场信号分析必须按以下防偏格式输出，禁止写绝对化购买力结论：

```text
Market signal: weak / medium / strong
What it suggests: （例如：主要访客集中在欧洲某国，且自然搜索侧重专业五金配件）
What it does not prove: （不能证明其当前锂电工具年采购额或实际库存周转）
How it changes outreach: （例如：首回重点突出对应区域合规准备度与小批量试单灵活性，而非盲目推整柜方案）
```

**话术骨架（结合区域市场特征轻探需求，不提流量工具）**：
- **英文骨架**：
  `Since requirements in [Target Region] often emphasize [Compliance / Packaging / Voltage], we can align [Model] accordingly. Which regional markets are your priority for this product line right now?`
- **示例应用**（卖方「示例五金工具有限公司（虚构）」对接「Example Buyer GmbH（虚构）」）：
  `For buyers serving European markets, compliance readiness and consistent spare-parts support are usually key. Which specific countries are your priority for cordless tools such as our CD-20 brushless drill this year?`

**边界与停手条件**：
- 禁止以“流量工具显示访问量低”直接否决线下渠道很强的传统进口商/工程商（许多 B2B 实体大买家官网流量极低）。
- 禁止以“流量很高”直接跳过资质审查给高风险付款条件。

---

## EDG-006 首回切入角与话术骨架卡

**适用情形**：已完成基础邮箱/域名背调，需要把零散发现转化成一封具体、自然、高回复率的首封开发信或询盘回复。

**核心判据**：背调的价值在于让客户感觉“你懂我的业务”，而不是“你在调查我”。一封合格的首回只打 `1 个（示例）` 最相关的商业切入点，并只问 `1 个（示例）` 推动下一步的关键问题。

| 背调核心发现 | 首回切入角 | 轻量化下一步动作 |
|---|---|---|
| 官网有相邻未覆盖品类 | 产品线补充（`product-line gap`） | 询问负责该品类的买手或近期上新计划 |
| 侧重工程项目或售后服务 | 应用适配与售后备件支持 | 提供 1 个（示例）场景方案，询问具体工况与市场 |
| 典型区域进口分销商 | 供货稳定性与渠道利润空间 | 询问目标渠道、大致起订区间或是否需要测试样品 |
| 自有品牌方（OEM/ODM） | 规格定制、包装认证与开发路径 | 确认目标配置要求、包装标准与项目时间表 |
| 信息极少但需求表述明确 | 先确认资格（`qualify first`） | 自然核实公司主体、销售市场与预期数量 |
| 联系人职能或决策权不明 | 内部转接寻路（`route-finding`） | 礼貌请对方协助转达至采购/品类负责人 |
| 供应链存在可替代/备份机会 | 备选供应与风险分散（`backup supplier`） | 不提反查痕迹，只问是否正在评估补充供应方案 |

**执行动作**：
落笔前先在内部填齐五要素（可从公司事实主表及原件 `trade/company-profile/` 调用匹配的产品证据），再生成对客正文：

```text
Customer evidence: （如 Demo Trading LLC（虚构）官网主打家居与轻型维修工具，缺乏无刷套装）
Business hypothesis: （对方有扩充套装客单价与升级无刷系列的需求）
Relevant company proof: （示例五金工具有限公司（虚构）具备 CD-20 / AG-115 / TK-86 稳定量产与组合供货能力）
One useful question: （询问目前是否在评估新季度的组合套装或无刷单机样品）
Next action if they answer: （若对方确认方向，立即匹配对应配置单与梯度参考报价）
```

**话术骨架（两种高频场景可直接套用）**：
- **骨架 A｜产品线补充 + 单步推进（面向已明确官网定位的买家）**：
  ```text
  Hi [Name],

  Seeing how [Buyer Company] serves [Target Market/Channel] with [Existing Category], our [Specific Model] may be a practical addition for your [Specific Application/Gap] range.

  At [Seller Company], we focus on stable manufacturing and [1 Key Proof, e.g., consistent QC / flexible combo kits] for [Region] partners.

  Are you currently reviewing new suppliers or upcoming SKU additions for [Category] this season? If someone else on your team handles this line, I would appreciate a quick pointer.

  Best regards,
  [Sender]
  ```
- **骨架 B｜示例填充版**（卖方「示例五金工具有限公司（虚构）」致「Example Buyer GmbH（虚构）」）：
  ```text
  Hi [Name],

  Seeing how Example Buyer GmbH serves industrial and trade buyers with corded power tools, our CD-20 cordless brushless drill and AG-115 angle grinder may be a practical addition for your portable tool lineup.

  At 示例五金工具有限公司（虚构）, we support B2B distributors with consistent batch quality, spare-parts availability, and flexible starter assortments for European markets.

  Is your team currently reviewing any cordless additions for the upcoming season, or would it be helpful if I shared a brief overview of CD-20 and AG-115?

  Best regards,
  [Sender]
  ```

**边界与停手条件**：
- 严禁“审讯式连环发问”（一次问 4–5 个（示例）问题只会拉低回复率）。
- 严禁暴露“我看到你们从某某国家/某工厂进货”或任何反查渠道。

---

## EDG-007 同类客户扩展卡

**适用情形**：手头已有 1 家（示例）匹配度很高的目标客户或成交线索，需要批量复制出一批特征相近的潜在客户名单。

**核心判据**：同类开发不是盲目复制对方邮箱或碰运气，而是提取可复制的“客户基因（Replicable DNA）”，并配合严格的排除规则过滤噪音；所有扩出来的线索均须逐家复核。

| 种子客户信号 | 可复制的筛选维度 | 必须排除的噪音项 |
|---|---|---|
| 产品线特征 | 相邻品类词、应用场景词、配件与耗材词 | 纯消费端评测站、论坛、招聘信息页 |
| 销售渠道属性 | `importer` / `distributor` / `hardware chain` / `project` | 物流货代、B2B 黄页目录站、纯软件服务商 |
| 目标市场特征 | 国家/区域词、本地语言关键词、本地标准要求 | 过期行业名录、无独立官网的空壳页面 |
| 营销动作特征 | 投放同类关键词、活跃做本地电商或社媒推广 | 只看表面流量大但核心产品完全不沾边的站点 |
| 供应链特征 | 进口同类品类的贸易模式与稳定采购周期 | 对客沟通严禁引用任何原始海关/提单记录 |

**执行动作**：
提炼客户 DNA 后，按标准结构沉淀至检索任务并交由知识查询 `os/bin/kb_lookup.py` 对应的客户开发流程执行：

```text
seed_account: Example Buyer GmbH（虚构）
replicable_DNA: 欧洲某国 + 工具进口分销商 + 现有有线/手动工具线 + 正在扩充无刷电动工具
query_set: （结合产品词与渠道词组合多组本地语种与英语检索式）
exclusion_rules: 排除黄页目录、货代物流、纯个人博客、无官网主体
qualified_accounts: （经逐家官网核验后进入候选池的账号清单）
opening_angle_pattern: 补齐便携锂电/工具套装缺口（如 CD-20 / TK-86）
```

**话术骨架（批量触达同类客户时的母版微调原则）**：
- 共用 **EDG-006** 骨架，但每家客户首段必须替换为其真实的 `Existing Category` 或 `Target Channel` 事实锚点，禁止千篇一律群发完全无差别的模板。

**边界与停手条件**：
- 同类网站工具推荐出的名单命中率通常有限，未经官网逐家人工核验 `product fit` 的站点，不得直接导入群发或正式开发队列。

---

## EDG-008 客户卡与知识库沉淀卡

**适用情形**：每次完成邮件或域名背调、准备发起首回或结束阶段性研判时。

**核心判据**：没有结构化沉淀的背调只是一次性消耗；但沉淀时必须做到“判断与事实分离、隐私与脱敏隔离”。

**执行动作**：
1. 客户层面的最新研判与下一步任务，更新至客户卡 `os/bin/customer.py`。
2. 可跨客户复用的行业规律、渠道特征与判据规则，通过知识查询 `os/bin/kb_lookup.py` 归入通用知识库（仅保留去敏后的规律，不混入具体客户隐私）。
3. 客户卡背调记录的标准字段结构如下：

```text
source: inquiry / website / platform / trade show / manual list
email_type: personal / company / platform / unknown
company_domain: example-buyer-domain（虚构占位）
company_identity_confidence: high / medium / low / guess
buyer_model: brand / importer / distributor / retail / project / service
product_fit: （匹配的产品线，如 CD-20 / AG-115 / TK-86）
market_signal: weak / medium / strong
decision_role_visible: （已确认或推测的岗位角色）
contact_confidence: high / medium / low
risk_flags: （如要求底价/全套证书/主体待核）
opening_angle: （选定的首回切入角度）
next_action: （具体跟进动作）
next_action_date: YYYY-MM-DD（示例）
source_status: verified / hypothesis / unverified
```

**话术骨架（内部交接摘要口吻）**：
- 示例：`[Example Buyer GmbH（虚构）]｜身份置信度 Medium-High｜模式：欧洲某国工具分销商｜匹配度：适合切入 CD-20 与 TK-86 补全锂电套装线｜风险：暂未确认采购负责人｜下一步：发骨架 B 轻探首封，待回复后决定是否释放梯度参考资料。`

**边界与停手条件**：
- 客户卡或公共知识库中**不得**保存原始个人隐私数据、完整私人邮件正文、原始 IP 记录、原始海关单据明细、个人邮箱猜测推演全过程或未获授权的敏感商业文件。
- 严格区分 `verified`（已核实事实）与 `hypothesis`（待验证假设），禁止把推测字段写成已确认事实传给下一位跟进人。

---

## 反模式与禁区清单（Do Not Do）

- **不走极端**：既不把免费个人邮箱一棍子打死为无效线索，也不在未核实前把个人邮箱当成已确认的大客户采购。
- **不唯单一信号论**：不用单一工具结果、同名社媒账号、IP 地址、流量估算、历史网页快照或贸易记录作为确定性证据。
- **不暴露反查路径**：IP 归属、海关/供应链痕迹、历史网页演变、第三方流量数据等后台线索，绝对不能在对客沟通中直接说破。
- **不盲信过时工具路径**：不把过时的第三方工具安装步骤、旧插件路径或未经当前实测的数据页面能力当作标准动作依赖。
- **不陷入无限背调**：若 `10–20 分钟（示例）` 内无法继续提高判断置信度，立即停止深挖，直接进入 `qualify first` 用轻量问题向客户求证。
- **不提前裸奔发重资料**：在身份（Identity）、真实意图（Intent）与角色权限（Role）未核清前，不发送全套价格表、完整认证包、工程图纸、客户背书清单或底价。

## 关联流程

- 客户背调与准入核验流程（通过 `os/bin/kb_lookup.py` 检索）
- 低信息身份恢复与资料释放准入流程（通过 `os/bin/kb_lookup.py` 检索）
- 客户开发与同类账号检索流程（通过 `os/bin/kb_lookup.py` 检索）
- 询盘响应与报价分级流程（通过 方法检索 `os/bin/kb_lookup.py` 检索）
- 客户档案查询与跟进记录更新（通过 `os/bin/customer.py` 操作）
