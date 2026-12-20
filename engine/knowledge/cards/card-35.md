# 外贸 B2B 实战交易判断与风控卡组

> 知识检索取方法；产品、认证、价格查 `trade/company-profile/` 事实主表及原件。示例与教学数字不作公司事实依据；价格仅在主人发起的独立报价流程中读取获批价目。
读者：两者｜类型：成品卡组（销售动作卡/判据卡/话术卡）｜来源：维护者实战知识脱敏改写，非原文
> 出自 Sharon AIOS · 作者 Sharon｜仅限个人自用，禁止转售或用于售卖课程

---

## 卡 01｜报价沉默后问整柜：先答物流数字，再把采购路径变成二选一

- **情形**：买方「Example Buyer GmbH（虚构，东欧某国）」在行业展会后询问 CD-20 无刷电钻与 AG-115 角磨机的报价、规格与 MOQ，卖方「示例五金工具有限公司（虚构）」发出报价并追问首单数量与包装方式。报价沉默约 6 周（示例）后，买方换用新主题回复询问常用装运港与 40GP 装柜量，但未说明单款整柜还是混装。
- **判据**：
  1. 客户从问单价转向问港口和柜量，是从初步兴趣进入 landed-cost 与整柜运输效率测算的进阶信号。
  2. 本地化回复前缀常导致邮件系统拆成新线程，必须先按引用链合并业务上下文，确认承接原报价。
  3. 40GP 与 40HQ 不可混用；不同包装版本会影响实装量；混装柜不能把两款单独满柜量简单相加。
- **动作**：
  1. 通过客户卡（`os/bin/customer.py`）与公司事实主表及原件 `trade/company-profile/`核对原报价口径、装运港与现行装箱数据。
  2. 先简洁给出常用装运港与两款各自 40GP 约略装柜量（标注 `about` 并说明以最终包装确认）。
  3. 紧接给出一个二选一收口问题：分别做整柜，还是一个 40GP 混装。
  4. 若选混装，先收型号比例与包装路径，再交物流按整箱数复算；若转入下单或更新报价，重核现行价格、有效期、MOQ 与付款条款。
- **话术骨架**：`We usually ship from [常用装运港]. For a 40GP, CD-20 loads about [示例数量] units and AG-115 loads about [示例数量] units (final quantity subject to packaging). Are you planning separate full containers, or a mixed 40GP? If mixed, please share your target ratio between the two models so we can calculate the exact loading plan.`
- **边界**：原报价有效期（示例 30 天）若已过，本轮不主动重申旧价，也不把旧价扩展为当前承诺；未锁型号比例与包装版本前不出确定装箱单。

---

## 卡 02｜单台到门价询盘：先分流个人购买还是商业样品

- **情形**：B2B 平台新账号「Demo Trading LLC（虚构，南美某国）」使用公共邮箱发起询盘，近 90 天（示例）无浏览与交易记录，询问 1 台（示例）TK-86 工具套装送到当地的含运价格，未提供收货城市、邮编或具体配置。
- **判据**：
  1. 公共邮箱、低平台活跃度与 1 台（示例）数量，不能单点定性为假询盘或套价同行。
  2. 单台询价存在两种截然不同的成交路径：个人零售购买 vs 商业样品评估，不可直接拒绝，也不可直接按大货 B2B 报价。
  3. 到门总价必须锁定三要素：用途、准确型号配置、收货城市与邮编。
- **动作**：
  1. 先承接可协助核算出运与到门成本，给对方确定感。
  2. 首轮只问一个最影响路径的变量：这一台用于个人使用还是商业样品评估；不在首轮同时盘问公司背景、年采购量与全部定制细节。
  3. 平台回复后立即回读线程与列表状态，确认无编辑器草稿残留或重复发送。
  4. 按回复分流：商业样品则补收城市/邮编并锁配置后内部核价；个人使用则按单台零售规则承接或分流；若持续索价却回避必要变量，再降级为疑似探价线索并在客户卡（`os/bin/customer.py`）标注。
- **话术骨架**：`Thanks for reaching out. We can certainly help check the door-to-door cost for 1 unit (example) of TK-86. Before we quote, could you confirm whether this unit is for personal use or for commercial sample evaluation?`
- **边界**：未锁用途、准确配置与收货地点前，不报未核定的产品价或运费；不承诺库存、交期、当地认证或售后；不提前给非相关产品目录或大货阶梯价。

---

## 卡 03｜冷邮件有回复，不等于进入销售管道

- **情形**：批量外展工具收到看似正向的回复（如「Example Buyer GmbH（虚构）」回复 `Send report`，或自动回复给出替代联系人），或者因不同客户使用相同/复用主题，导致邮件系统把两家公司的对话合并进同一线程，甚至出现针对 A 市场客户误回复 B 市场法规的错发事故。
- **判据**：
  1. 冷启动工具里的“已回复”标签常混入拒绝、致谢、不参会或我方发件，回复数不等于有效商机管道。
  2. 同一线程分组不代表同一客户身份；必须以逐封实际收发地址、签名和引用原文为准。
  3. 公司级 Fit（匹配度）、联系人 Power（决策权）与当前 Engagement（互动意向）必须分轴判断，不能用高管头衔或平台标签覆盖真实意向。
- **动作**：
  1. 任一联系人出现正向回复，整个公司立即退出自动外展序列，并在 4 小时（示例）内分配明确负责人。
  2. 逐封核对实际 From/To、引用原文、域名与签名，并同步回查发件箱历史记录，防止把持续跟进中的客户误判为未跟进。
  3. 对自动回复中出现的替代联系人建档并作为有效销售事件承接。
  4. 任何草稿发出前强制执行五项回读：`姓名—公司—市场—产品—客户原问题`。
  5. 通过公司事实主表及原件 `trade/company-profile/`核实对外承诺的报告、目录、视频或认证是否有可交付正本与来源锁定，再决定是否回复兑现。
- **话术骨架**：`Hi [收件人姓名], thanks for your reply regarding [客户原问题]. Attached is the verified [资料名称] for [目标市场] on [准确产品型号]. Could you share your target channel and timeline so we can align the next step?`
- **边界**：冷邮件工具只作外展入口，不作客户主数据正本；没有可交付正本的资料（lead magnet）严禁在开发信中承诺；禁止跨客户直接复制回复而不做五项回读；不自动发送或删除审计记录。

---

## 卡 04｜商品页允许小批量，销售却拒单：单台试单通道断裂

- **情形**：卖方「示例五金工具有限公司（虚构）」B2B 平台商品页设定 MOQ 为 1 台（示例），欧洲某国买家「Example Buyer GmbH（虚构）」先问发货速度并说明需 1 台（示例）试用，随后直接生成平台小额样品单，但客服回复“只做 B2B，单台请去零售平台”，导致订单长期处于待接单与待支付悬置状态（示例逾 40 天）。
- **判据**：
  1. 1 台（示例）试单不等于 C 端零售买家，很可能是 B2B 客户的样机测试（pilot）。
  2. 商品页 MOQ、客服口径与后台订单政策三者必须一致，否则既损转化又伤信誉。
  3. 已实质下单的买家优先级高于普通薄询盘，必须在规定 SLA 内明确收口。
- **动作**：
  1. 先问清 1 个定性问题：该台设备用于个人使用、项目测试还是当地渠道评估。
  2. 内部核查样品政策、现货库存、目的国运费、交期与配置边界。
  3. 在 SLA 内二选一闭环：接受则锁定总价、运费、交期与售后条款并推进付款；不接则礼貌说明原因、关闭订单，并同步修正前台 MOQ 与话术。
- **话术骨架**：`Thank you for your order on CD-20. To handle this smoothly, could you confirm whether this unit is for personal use, project testing, or local channel evaluation? Once confirmed, we will verify stock and shipping options to [目的国] and finalize the order status within [示例 24 小时].`
- **边界**：不把“已下单”当成“已付款”；未核库存、运费与交期前不承诺发货时间；不能放任平台订单长期悬置不决。

---

## 卡 05｜中间人转介绍小客户：先锁型号，再确认技术配置与报价

- **情形**：曾来访展会的中间人联系我方，称其南美某国终端客户正在询问电动工具，关注是否支持特定无线功能、配套手机端连接及是否可先寄样，用以评估当地无线/安全认证需求，但全程未锁定具体型号。销售此前已口头宽泛回复“支持无线与软件连接”。
- **判据**：
  1. 同品类不同型号（如 CD-20 无刷电钻与 AG-115 角磨机）在电机方案、无线模块或认证范围上存在差异，未锁 exact model 前任何功能或合规答复都有误导风险。
  2. 中间人转介绍线索容易出现信息失真，必须先拿核心商业变量再投入技术与合规资源。
- **动作**：
  1. 立即暂停泛化功能承诺，发一条短消息要求提供准确型号或产品图片、目标价格、预计订单量及样品需求数量。
  2. 收到型号后，通过公司事实主表及原件 `trade/company-profile/`核对该型号的真实无线/电气配置与现有合规文件，再做针对性报价与回复。
- **话术骨架**：`To confirm the exact wireless/technical configuration and local compliance applicability accurately, could you share the exact model (or product photo), target price, estimated order quantity, and sample quantity needed? Different models carry different configurations, so we want to double-check before quoting.`
- **边界**：不把不同软件/硬件配置混为一谈；不替买方或目的国承诺当地认证一定适用或已通过；未锁型号前不承诺样品配置，未锁数量前不报量产正式价。

---

## 卡 06｜多团队双柜客户：闭单、多线交付与扩品类节奏控制（含交期争议处理）

- **情形**：南美某国多团队区域分销商「Demo Trading LLC（虚构）」由展会同事引荐切入，成交双柜（示例）CD-20 无刷电钻主单，后续存在第二品类 TK-86 工具套装的扩品机会。买方决策分散在品类、产品、物流、包材、财务 5 条线（示例），沟通混用即时通讯与邮件。交付中出现新单交期争议：买方以早先提交部分包材包的日期起算生产周期（示例 35 天），但实际上买方此后又多次书面确认适配器标签未定稿并延后才最终批准投产；而 PI 仅写天数和延误处罚，未明确起算点与公式。
- **判据**：
  1. 多团队客户闭单与交付的常见硬坎往往不是价格或 MOQ，而是多 SKU 包材/artwork 对齐混乱与跨线失联。
  2. 客户书面表示“不安排第三方验货”不等于不要质量证明，反而意味着我方必须主动交付标准化质量报告。
  3. 扩品类不是普通 RFQ，需判断是否为第二增长曲线，且必须在主单零摩擦交付后推进。
  4. 交期争议中，买方延迟确认标签/包材属于阻断排产的前置条件未满足，不能按客户单方主张的早先日期起算并自动触发违约赔偿。
- **动作**：
  1. **进场认主责**：进场先拆清 5 条线各自对接人，每周维护一张 `owner / action / risk` 清单并记入客户卡（`os/bin/customer.py`），重要确认一律用短邮件固化，不把即时通讯当唯一凭证。
  2. **包材清单化破局**：针对混乱的包材/artwork 确认，制作逐项可勾选的 `artwork checklist`，逐份文件列清并逐条确认，最后统一交设计部优化。
  3. **主动交付 QA**：客户不验货时，按模板自建 QA 报告，定好负责人与发送日作为正式交付物。
  4. **交期争议反制**：梳理包含客户自身书面延后确认标签的完整时间线证据，明确给出我方当前可承诺的完工日（`production-ready date`），争取提前但绝不承认自动触发赔偿。
  5. **节奏控制**：主单交付问题彻底收口前，暂缓推进第二品类报价与开发。
- **话术骨架**：`Based on the confirmed timeline, final label approval was only received on [批准日期], which is required before mass production can start. Our committed production-ready date is [目标日期], and we are pushing internally to improve toward [争取日期]. Inspection scheduling and the new repeat order will proceed separately once confirmed.`
- **边界**：不承诺未确认的进口认证、插头合规、检验日期或第二品类价格交期；客户水单不等于财务确认到账可排产；交期争议中严禁承认自动赔偿责任，也不得把“客户迟延确认”反写成合同里已写明的法定起算点。

---

## 卡 07｜区域分销样品测试：正向兴趣转技术证据包，再进独家前置门禁

- **情形**：中东某国潜在分销商「Example Buyer GmbH（虚构）」完成 CD-20、AG-115、TK-86 样品测试后，同时提出多款样品的局部性能或停机问题、改进建议，以及为下一销售季争取当地独家合作的意向。
- **判据**：
  1. “提问题 + 表达兴趣 + 谈独家”并行出现时，买方真正测试的是卖方能否把问题转化为可控改进并支撑其明年上市，而不是单纯抱怨故障。
  2. 绝不能在研发原因未明前顺着买方急于谈独家或口头归咎于使用环境。
- **动作**：
  1. 先不解释环境或质量归因，也不接独家话题，要求按型号提交标准工程证据包：测试视频与测试条件、不良现象照片、当前故障症状及技术记录。
  2. 收到证据包后转研发团队评估并形成整改或回复结论。
  3. 在技术结论明确后，再开启下一季首单 SKU 组合、到货窗口与合作结构谈判。
- **话术骨架**：`Thank you for the detailed feedback and for considering next season's cooperation. Before we discuss assortment, timeline, or cooperation structure, could your team share test videos with test conditions and symptom details by model? Our R&D team will review them first so we can give you a solid technical response.`
- **边界**：不承诺独家授权、区域保护、产品改款、首单条件或未经研发验证的技术原因；不把单个客户视频直接等同于最终质量定论。

---

## 卡 08｜大型连锁代理层反馈缺口 + 总部直采重启与季节大单提报

- **情形**：北美代理商「Demo Trading LLC（虚构）」在寄出样品后迟迟无买手反馈，同时「示例连锁买手（虚构）」总部直采部门重启同类产品 RFQ 索要规格与条款包；紧接着代理方又提出另一大型零售 Q4 促销大单机会（示例单款 10,000–20,000 台），要求在极短截止期内回填商品资料表。
- **判据**：
  1. 代理层推进与总部直采是两条重要路径，但直采询盘不等于买手立项，更不能混成代理方的批准。
  2. 代理方报出的“Q4 大单数量与理想上市期（示例 11 月）”属于机会预测，不是 PO、产能或交期承诺。
  3. 表格回填中的旧平台变体不能直接套用老型号编码或建议零售价。
- **动作**：
  1. **双路径沟通**：给代理方发关系型同步邮件，不以“对方总部又来找我了”刺激代理，而是表达“推进太深前先与你对齐”，借此拿到买手真实反馈、下一道门禁、主责人和截止日。
  2. **直采门禁**：按 go/no-go 清单管理直采线，只给受控资料，绝不预承诺全额退货（RTV）、包材垫资或零售渠道责任。
  3. **大单受控首回与表格回填**：先锁 1–2 个内部有把握的平台型号（主推已有成熟市场基础的 CD-20 变体，AG-115 作高阶备选），向代理反向追问买手目标零售价、最晚到仓日、活动形式与利润/条款要求。
  4. **字段卫生**：只引用已验证平台表现，未锁定字段（编码、最低/最高供货量、准确出货日、零售价）一律标 `TBC`，发回前重核旧报价时效。
- **话术骨架**：`Before we move too far on the direct inquiry, we wanted to sync with you first on the sample feedback and align on the most effective path forward. For the Q4 opportunity, we are screening 1–2 feasible models led by our proven CD-20 platform; please confirm the buyer's target retail price, required in-DC date, and program margin terms so we can verify capacity and firm pricing.`
- **边界**：不把机会量级写成销量承诺，不把买手期望到仓期写成已确认船期；不虚构新变体的独立历史销量；未锁定内部成本、毛利与产能前不答应大批量供货。

---

## 卡 09｜南美样品转首单：合规门禁、分单并票、技术资料脱敏与付款/低量定制谈判

- **情形**：南美某国专业渠道客户「Demo Trading LLC（虚构）」样品测试通过后，同时推进首单整机与备件采购（后续开出两张独立 PO 并要求合并执行）、当地强制定型合规认证样、以及大量技术资料索取（含爆炸图、西语说明书、更多电气参数）。期间买方同步提出：用即期信用证（L/C）替代 T/T 定金尾款，并要求在低于 MOQ（示例 500 台/型号）时做定制彩盒，愿额外多付空纸盒钱留存我方。
- **判据**：
  1. 客户问“能否直接拿市场 A 认证交给当地监管”时，必须从泛泛答应升级为型号级合规门禁；国外资料仅作预审输入，不等于当地准入。
  2. 买方“多付空盒钱”只能覆盖纸盒单价，无法覆盖换线、印刷最低量、呆滞库存与改版风险，不足以换取破除 MOQ 门槛。
  3. “首单 L/C + 低量定制”等于同时把融资单据风险和包材库存风险转嫁卖方，必须将付款条件与包装路径拆线谈判，禁止用“加量到 MOQ 就换 L/C”做交换。
  4. 当客户后续书面妥协改回 `100% T/T 生产前预付` 时，应立即以最新书面指令覆盖此前所有的妥协方案与 PO 旧打印条款。
- **动作**：
  1. **认证门禁四问**：锁清四个问题——哪个准确型号、对应哪个当地协议、需证书还是完整测试报告、谁是当地申请人；通过公司事实主表及原件 `trade/company-profile/`排除错放型号或近似型号资料。
  2. **技术资料分级交付与脱敏**：
     - 客户初审包只放规范文件夹下的规格、手册、适用证书与正确型号爆炸图；
     - 完整报告、关键件清单仅对指定当地认证机构（OC）按逐项 checklist 受控释放；完整 BOM、成本、供应商矩阵与 PCB 原理图默认不外放；
     - 外发图纸与说明书前彻底清理源供应商名称、Logo、第三方售后邮箱、二维码与未确认质保承诺，并平面化消除隐藏文字层；无法提供工程爆炸图时严禁用装配照片或近似型号图冒充，须如实标明部件图。
  3. **付款与包装分线反提案**：
     - 拒绝首单 L/C，只做 T/T；若客户确有顾虑，可给出受控台阶：30%（示例）定金 + 70%（示例）见提单副本付清（明确此为首单支持特例，不写成老客户，且收齐前严控正本/电放）；
     - 包装给二选一：A）按当前小批量沿用样品同款中性盒+出货前加贴确认好的西语标签；B）单型号增至示例 500 台且单一版面后再评估全套定制，或按约定每台加收示例 USD 5 定制附加费。
  4. **分线回复与并单执行**：付款、技术资料、配置删减分别在各自原邮件线程回复，绝不混发；两张关联 PO 明确并单出货时，以原主表为唯一母版做受控修订（逐行纳入整机与示例 2% 付费备件），同步复算装柜体积与整箱数，并统一附上同一份修订版 PI，明确生产周期同时绑定“货款到账 + 最终包材批准”。
- **话术骨架**：`For local compliance, please ask your designated local OC for the model-specific protocol and checklist so we can align the exact technical package. Regarding order terms: we require T/T rather than L/C on this order (we can either follow your latest 100% T/T before production instruction, or discuss our controlled first-order support terms). For packaging below [示例 500] units/model, we recommend Option A: current neutral box with a local-language label, or Option B: reach [示例 500] units/model with a single artwork version for full customization.`
- **边界**：严禁承诺市场 A 标志等于市场 B 合规，严禁用近似型号文件改名冒充；`见提单副本` 不得与 `出货前付清` 并写；备件装柜未核体积前不擅自减少整机数量或先改 PI；生产目标天数的口头沟通不得覆盖 PI 正式排期边界。

---

## 卡 10｜采购代理自报大额采购：先拆代采流水，再决定报价深度

- **情形**：轻资产采购代理「Example Buyer GmbH（虚构）」在即时通讯初聊中主动介绍公司规模，称年采购额达示例 2,000 万欧元，主营五金与家电，但未提供具体产品需求、终端客户、数量或交易主体。
- **判据**：
  1. 采购代理口述的“年采购额 X”可能由三部分构成：自营买断采购额、客户直付的代采托管流水（managed GMV）、或多项目累计值。
  2. 大额 GMV 只说明对方具备潜在线索流量，不自动等于信用背书、最终决策权或本单成交确定性。
- **动作**：
  1. 不质疑对方数字，也不因“大买家光环”直接释放底价表或核心商业资料。
  2. 温和承接后，要求先拆解采购模式（自采 vs 代采）、目标市场/渠道/品牌方式，以及具体 RFQ 或参考链接、首单与预估年量。
  3. 仅在项目实质成立后进入型号匹配与分层报价，并锁定实际签约、付款和收货主体。
- **话术骨架**：`Great to learn about your scale in hardware and appliances. To match the right models and pricing tier for you, could you share a specific RFQ or reference item, along with whether this project is direct buying or client-managed sourcing, target market, branding, and estimated first-order quantity?`
- **边界**：未拿到具体项目 brief 前不发全价表、底价、BOM 或其他客户案例；未锁签约与付款主体前不承诺账期、独家、项目特价或认证垫资投入。

---

## 卡 11｜见提单副本付尾款：第三方抬头变更与放货权控制

- **情形**：买方「Demo Trading LLC（虚构）」指定货代操作主订单，提单收货人直接记名为买方（named consignee），付款条件为示例 15% 定金 + 85% 见提单副本付清。出货后货代转达买方要求：在提单 Shipper 栏增加 `on behalf of [未核第三方]` 表述，并口头建议“可先收尾款、再改单并电放”。公开数据虽提示该第三方与买方可能有历史贸易往来，但原 PI 与合同均未出现该第三方。
- **判据**：
  1. `against B/L copy` 不是收款担保，只是触发付款的合同节点。
  2. 在“买方指定货代 + 记名收货人 + 巨额尾款未收”的三重高风险组合下，任何对 Shipper、Consignee、提单类型或放货方式的变更均属 P0 级货权风险。
  3. 仅靠扣留纸质 HBL 正本并不安全，必须核查 MBL、Sea Waybill、电放权限与目的港提货单（DO）释放路径；未验证的第三方关系线索不能替代本票货的书面授权。
- **动作**：
  1. 拒绝直接把未核第三方以 `on behalf of` 写入 Shipper 栏，避免改变发货人与代理法律陈述；要求买方及目的港清关行书面说明该第三方的真实角色、清关依据及准确字段要求，优先确认能否取消或改放货描/备注栏（且不得动摇卖方、收款方与放货控制权）。
  2. 必须将四个环节严格拆开、独立执行，不打包授权：
     - 客户书面确认修订版 `COPY / NON-NEGOTIABLE` 草稿；
     - 财务确认尾款实际到账（cleared funds）；
     - 卖方单独书面授权改单；
     - 逐项核对最终 HBL、MBL、舱单一致性并取得目的港代理书面不放货确认（no-release hold）后，再单独书面授权电放/DO。
  3. 改单产生的额外费用不预承诺全额承担，先锁费用范围与上限再评估是否作一次性善意分摊。
- **话术骨架**：`Adding a third party under the Shipper field affects the legal shipper and agency representation on the B/L, so we cannot proceed without formal clarification. Please have your team or destination customs broker confirm in writing the exact role of [第三方名称] and whether this can be placed under cargo description/remarks instead. Once confirmed, we will follow separate steps: approve the revised NON-NEGOTIABLE draft -> confirm cleared balance funds -> authorize B/L amendment -> verify final HBL/MBL/manifest before releasing.`
- **边界**：严禁承诺“零风险”；若买方指定货代拒绝提供承运人/目的港代理的书面不放货锁单，或坚持 Sea Waybill/Express Release，必须将付款条件改为放单前收齐全款或改用银行控制工具；不把客户转账水单当成已到账资金。

---

## 卡 12｜现场拆机认证清单：从红/黄矩阵到书面确认

- **情形**：战略 ODM 客户「Example Buyer GmbH（虚构）」协同第三方检验机构现场拆解样机后形成红/黄底色认证跟踪表，随后因合规要求推动电池包/电气结构变更（拟取消内部整体灌胶，改用触点连接与受控局部灌胶），导致欧规计划备料受阻、试样时间紧迫（示例约 15 天）。原认证对接人已更换，新对接人尚未进入原邮件链。
- **判据**：
  1. 跟踪表里的红/黄标注只是“待核与待确认事项”，不代表客户工程或检验机构已认可。
  2. 销售、项目或供应商绝不能替检验机构下“肯定通过”或“不影响检查”的结论；实验室是否接受必须由机构基于最终实物与成套资料书面判定。
  3. 不得对外复述未经证实的绝对因果断言（如将安全隐患全部归因于单一组件）。
- **动作**：
  1. 把拆机清单从单纯的问题列表升级为结构化跟踪矩阵：红色=缺确认/缺资料，黄色=待确认是否执行；每行绑定 `准确部件/型号 + 材料或标准 + 黄卡/报告 + 最终实物版本 + 判定机构 + 负责人 + 截止日 + 书面状态`。
  2. 在原认证邮件链附变更方案文件，并立即将新认证对接人加入主收件人。
  3. 拆清两条书面确认线：请客户工程确认变更后的可靠性与工程要求，同时请认证对接人向检验机构书面确认新结构是否可接受，并要求如有额外要求一次性反馈。
  4. 同步发出条件式排期预警：明确当前方案确认延误已影响后续计划订单备料，样本目标日仅在“方案不再变更且机构及时确认”前提下成立。
- **话术骨架**：`Attached is the updated structural proposal for your review, and we have looped in [新认证对接人]. To avoid further impact on material preparation and the [示例日期] sample target, please help confirm two items in writing: (1) engineering/reliability acceptance from your team, and (2) formal acceptance of the modified construction from the certification body—with any additional test requirements raised in one batch.`
- **边界**：不把待确认矩阵、材料等级或局部改进写成已通过认证；不跨型号或实物版本复用旧报告结论；不在客户口径与检验机构不一致时擅自选边站，一律回到最终实物加资料包由机构书面裁定。

---

## 卡 13｜低于 MOQ 的新开模首单交期：把内部目标改造成有条件里程碑

- **情形**：新开模 ODM 项目客户「Example Buyer GmbH（虚构）」规划首单示例 400 台（低于合同约定的示例 1,000 台/批 MOQ）并要求一次性出货。内部估算若一切顺利可在某日期（示例 11 月底）首批交付，但当前仍交叉压着改模、测试样验证、第三方认证资料与长交期物料采购；同时合同留存文本里关于预付款比例存在前后条款冲突（示例一处写 50%、一处写 30%）。
- **判据**：
  1. 新开模首单交期不是“物料天数 + 产线天数”的简单加法，而是多道前后置门禁网络（gate network）。
  2. 直接对外报出内部目标日期，会把条件性估算升级为刚性交期违约风险。
  3. 客户输入逾期可触发顺延，但测试失败、改模或认证补测不能机械“等日顺延”，必须做影响评估后重新定基线（rebaseline）。
- **动作**：
  1. 先清点并锁定五类前置门禁：最终规格与结构冻结、测试样与标准接受、认证资料与补测、包材/标签/说明书定稿、正式 PO/低于 MOQ 商业处理/付款起算点锁定。
  2. 对客户仅输出一页 `milestone table`，目标完工日标为 `target`，每行写明：节点名称、客户需确认事项、最迟确认日、我方动作、目标窗口与逾期影响。
  3. 正式下单前书面澄清合同中低于 MOQ 的核价/附加费处理方式，以及冲突的预付款比例与交期起算点。
- **话术骨架**：`For the initial order, delivery depends on passing key engineering, certification, and commercial gates rather than production lead time alone. Please find the milestone table below: [目标日期] remains our working target conditional on final spec freeze, sample sign-off, packaging approval, and formal PO/deposit clearance by the listed cut-off dates. Any delay or design/test change will require a joint schedule rebaseline.`
- **边界**：严禁使用“确保/保证某日交货”；不把内部群聊估算当客户承诺；未锁正式 PO、签样、MOQ 例外与付款起算点前不承诺 firm date；不擅自向客户强加未协商的低 MOQ 费用，只提出需书面确认商业处理。

---

## 卡 14｜原料与规格变化后的阶梯调价与零星评审单应对

- **情形**：因目标市场法规要求差异，同一产品拆分为两个材料版本（如面向严苛市场的高阻燃抗老化版，以及面向允许市场的常规版），需按原报价母版更新三档阶梯价；同时客户在项目群临时提出新增示例 2 台其他市场规格用于评审，并追问后续能否逐单接几台到几十台的零星规格需求。
- **判据**：
  1. 阶梯报价若写成 `MOQ ≥ 500` 与 `MOQ ≥ 1,000`（示例），条件区间重叠会让客户在低于大货门槛的订单（如示例 400 台或 800 台）上默认套用最低价。
  2. 未税成本增减必须按适用税率（示例 13%）统一换算后再叠加至含税基准，不能把未税成本差直接加到含税报价，也不能把内部完整 BOM 摊开成开放账本引发微小数额争执。
  3. 几台或几十台的零星评审需求若直接放开成常规接单通道，会引发频繁换线、独立备料与质量失控，必须守住单一规格大货批量底线。
- **动作**：
  1. **阶梯互斥化**：将数量区间明确改写为互斥档位（如示例：`1 台样品`、`500–999 台`、`1,000 台及以上`），并在当前订单评审中明确锁定对应唯一档位。
  2. **双版本同表核算**：在原模板主报价区并列展示两版本阶梯价，清晰写明各市场强制与可选适用边界；成本调整区仅列变动项的未税与含税换算逻辑，保留模板原有条款与格式。
  3. **零星需求隔离**：明确拒绝将零星插单常规化，守住单一规格生产批量底线（示例 500 台）；眼前的示例 2 台仅作“能否结合常规批次一次性随线生产”的可行性评估，同时引导客户按季度/阶段合并同类规格预测，统一下单、集中生产。
- **话术骨架**：`We have updated the quotation into two parallel material versions with mutually exclusive quantity tiers (Sample / [示例 500–999] / [示例 1,000+]). Please specify the target market, material version, and tier on your PO. Regarding the [示例 2] evaluation units in another spec, our standard production baseline remains [示例 500] units per single configuration; we can evaluate one-time line-sharing feasibility with the current batch, and recommend consolidating periodic forecast demands for future sporadic needs.`
- **边界**：不把最高阶梯低价套给未达量订单；不把常规非阻燃版本默认用于强制高规市场；不因临时随线评估承诺未来低于 MOQ 均可接单；不承诺我方无条件承担零星备货库存或长期仓储成本；客户未书面确认前不将新报价更新为成交价。

---

## 卡 15｜AQL 在限内但认证构造不一致：从解释冲动转成放行闸门

- **情形**：大型零售客户「示例连锁买手（虚构）」安排第三方检验机构对 CD-20 无刷电钻大货验货。检验报告显示外观与抽样不良在 AQL 允许限内，但发现实际使用的电源/适配器为减配替代件（与认证关键件清单不一致），且电池安全正式报告存在参数错误、缺少买方要求的实验室认可标识。买方随即在多人群聊中升级施压，拒绝接受减配零件并威胁“不降价就无法接受”。
- **判据**：
  1. AQL 抽样合格不等于合规可放行；认证构造（关键安全件清单/CDF）一致性与测试报告准确性是硬性放行闸门（release gate）。
  2. 面对大客户群内价格施压时，最危险的反应是急于“解释合理性”或“直接降价换放行”——降价无法消除目的国合规与下架召回风险。
- **动作**：
  1. **立即冻结放行**：停止任何“带病出货”或口头辩解，承认关键件与报告整改的必要性。
  2. **转成放行闸门清单**：把模糊抱怨拆解为可闭环的放行动作项——换回与认证构造完全一致的合规电源部件、安排电池报告参数纠错并补齐认可标识、完成包装与实物返工、逐项留存照片证据与内部复验。
  3. **定主责与关闭标准**：每项锁定负责人与完成节点，全部关闭并获客户条件放行确认后，再推进订舱与出货。
- **话术骨架**：`We take the inspection findings seriously and have placed shipment release on hold until every compliance item is closed. Rather than rushing shipment, we are executing a corrective gate checklist: (1) replacing the adapter with the exact certified construction, (2) updating the battery report with corrected data and the required lab accreditation mark, and (3) completing rework and internal re-inspection with photo evidence for your release sign-off.`
- **边界**：严禁以“AQL 合格”或“功能正常”为由说服客户接受偏离认证构造的减配关键件；严禁在未确认合规路径前用降价换取带病放行；所有返工与更新报告未闭环并留档前不得放货。
