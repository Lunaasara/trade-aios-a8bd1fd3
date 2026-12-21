---
name: ft-product-visual
description: 基于真实产品图与产品事实生产 B2B 外贸产品视觉资产（主图、场景图、官网 hero、详情页、目录图、展会海报、3D/动效关键帧），输出视觉路线、manifest、英文空场景提示词、分层合成方案与保真 QA 结论。触发词：产品图、主图、场景图、详情页、目录册、catalog、展会海报、hero banner、visual manifest、product shot、lifestyle image。缺产品基础事实先交 ft-product-facts；杂乱旧资料建档先交 intake；验货/装柜/产线等证据图只用实拍，沟通交 ft-order-fulfillment 或 ft-cert-quality；客户英文终稿交 ft-outreach-writing 或 ft-inquiry-conversion；整站改版交 ft-website-growth；阿里店铺运营交 ft-alibaba-ops。
---

读者：AI。

# 产品视觉资产生产（ft-product-visual）

## 当前业务部（开工先定）

先按 `os/kernel/routing.md` 定业务部，再用 `python3 os/bin/unit.py path <业务部代号>` 解析目录。本文 `<当前业务部目录>/` 均替换为解析结果；单部恒等 `trade/`。业务工具每次显式传 `--unit <业务部代号>`，交接保留业务部与用途，不改全局当前部。公司知识库固定 `trade/knowledge/`；只读本部专属卡及全公司适用纠正，不读其他部客户或价目。纯云端无本地正本不执行 `unit add`。


> 知识检索取方法；产品、认证、价格查 `<当前业务部目录>/company-profile/` 事实主表及原件。价格只在主人发起的独立报价流程读取获批价目。


## 什么时候用 / 不用

- **什么时候用**：需要为外贸 B2B 产品规划或批量生产主图、场景图、官网 hero、电商详情页、细节图、目录册配图、演讲 deck 配图、展会印刷海报、可编辑图文源文件、产品 3D 爆炸图与动效关键帧，或对已有产品图进行保真 QA、竞品视觉机制拆解与文案排版规划时使用。
- **什么时候不用**：
  1. 验货、装柜、质检、产线、车间、实验室与证书原件等**证据类图片只用实拍**，严禁 AI 生成或 AI 补景；相关事务交 `ft-order-fulfillment` 或 `ft-cert-quality`。
  2. 产品基础型号、规格或口径尚未建档时，先交 `ft-product-facts` 或 `intake` 建档，不直接生图。
  3. 只需要给客户发一封带图的报价或开发信终稿时，本技能只交合规视觉资产与文字叠加草稿，客户沟通口径交 `ft-outreach-writing`、`ft-inquiry-conversion` 或 `ft-chat-reply`。
  4. 官网整站架构与转化改版交 `ft-website-growth`；平台店铺诊断与链接优化交 `ft-alibaba-ops`；底层通用生图脚本调用参考 `visual-production`。

## 开工先做

先 `python3 os/bin/adapt.py plan --contract delivery --engine <自己>`，按输出变体执行；交付前 `python3 os/bin/adapt.py verify --contract delivery --evidence <证据文件>`。上专家触发加 --expert，取本引擎可用的独立调用方法。


开工须执行 `os/kernel/trade-rules.md` 第一节第 4 条「知识与自适配反射」（第四反射）：必读 `<当前业务部目录>/流程卡.md` 与 `os/memory/profile.md`；必跑 `python3 os/bin/kb_lookup.py --unit <业务部代号> "<场景词>" --layer all -n 5` 并阅读命中材料；命中 `os/kernel/routing.md`「上专家触发总表」任一条，必须先走 `shang-zhuanjia` 再出结果。无命中如实记录，不得省略检索。

先读 `<当前业务部目录>/流程卡.md` 与 `os/memory/profile.md`，按主人渠道、市场、付款习惯调整做法；流程卡缺项时用安全默认并在交付末尾提示补，未确认的付款、价格、交期不作对客承诺。

1. **四反射与规则读取**：
   - 若任务绑定具体买家（如定制贴牌效果图、专场海报、客户专属目录），先执行客户反射：`python3 os/bin/customer.py --unit <业务部代号> show "<客户名>"` 读客户卡与近期往来，无卡先建卡。
   - 执行纠正反射：`python3 os/bin/kb_lookup.py --unit <业务部代号> "视觉" --layer feedback --evidence -n 3` 与 `python3 os/bin/kb_lookup.py --unit <业务部代号> "产品图" --layer feedback --evidence -n 3`，同型任务必须继承已纠正的规则。
   - 遵守 `os/kernel/trade-rules.md` 事实锁与 `os/kernel/compliance.md` 合规门。
2. **锁定档案事实（不读底价）**：读取 `<当前业务部目录>/company-profile/company-basics.md`、`<当前业务部目录>/company-profile/product-master.md`、`<当前业务部目录>/company-profile/caliber-table.md`、`<当前业务部目录>/company-profile/cert-master-table.md`。按 `os/kernel/send-gate.md` 规则隔离要求，日常视觉任务不读取 `os/answers.json` 指向的 `unit_price_files` 当前部项（主部兼容 `price_file`） 底价；若目录/海报需展示公开参考价，必须由主人在独立上下文明确提供已批数字。
3. **检查最低门槛（新同行首次使用必检）**：确认同时具备「真实产品多角度参考图」与 `<当前业务部目录>/company-profile/` 最低四项（产品、型号、起订量、交期区间）。任一缺失立即停手，提示先用 `intake` 整理历史画册、邮件与图片建档，再补齐缺口视角白底图；严禁无真图直接生成「看起来像真机」的成品。
4. **任务与模式分诊**：先定任务类型（方案规划 / 竞品拆解 / 文案排版 / 分层合成 / 可编辑与印刷交付 / 3D 与动效关键帧 / 批量生产 / QA 质检），再选最轻且足够安全的生产模式：`fast_draft`（单张低风险试错）、`quality_production`（正式套图与官网 hero 默认）、`revision_repair`（局部返修）、`industrial_audit`（高风险对外交付或体系审计）。小任务不得强跑重型全流程。

## 步骤

1. **输入：真实产品多角度图与产品档案 → 动作：建立源产品理解与双锁 → 产出：Source Understanding + Product Lock + Physical Truth Lock**
   - 逐张核验源图视角、分辨率与文件校验信息，人工读取外观轮廓、比例、材质纹理、接口按键与可见铭牌文字（文字模糊或涉及型号、警示、认证时用 OCR 复核）。
   - 写入 **Product Lock**：明确「必须保持的不可变结构」「允许变化的环境光影」「禁止出现的变形与误导」「已证实卖点」「口径红线」。
   - 写入 **Physical Truth Lock**：针对产品功能、安装姿态、物理尺度、运动部件与工作效果，严格划分「已确认 / 未知 / 禁止生造」，禁止让图像模型替产品发明不存在的工作机制。多源素材冲突未解决时停在 `blocked_source_conflict`。
2. **输入：目标渠道清单与多角度源图 → 动作：执行目标视角门与混合路线判定 → 产出：资产路由表**
   - 核对每张待产图的 `target_view`（目标机位）是否被已有真实源图、冻结 CAD/3D 或实拍覆盖；无覆盖即标 `NEEDS_INPUT` 停下，优先建议真机棚拍 8–12 个基础角度白底图，仅在连续运动视频、爆炸图、内部结构或物理无法拍摄的机位启用 CAD/3D。
   - 严格执行**产品像素分离政策**：产品主体永久禁止生成模型重绘、重光、重画或生成式放大；产品参考图不得传给场景生成器，产品主体不得进入生成 mask。AI 仅生成无产品空场景或独立氛围效果层，真实产品仅允许不产生新表面的裁切、缩放、轻微二维旋转后做像素合成。
3. **输入：产品定位与陌生品类缺口 → 动作：市场对照与竞品机制拆解 → 产出：场景策略依据**
   - 品类陌生、方向依据不足或连续返修不满意时，拆解同品类同渠道案例的 7 个维度（输入、转化机制、一致控制、质检、输出格式、文案层级、复用沉淀）。
   - 只借鉴场景逻辑、镜头语言、买家疑虑消除方式与信息层级；严禁抄袭竞品构图模板、logo、视觉标识或未证实宣称，也不得把外部生图工具的宣传能力当作我方承诺。
4. **输入：买家任务与渠道要求 → 动作：规划路线选项与文字层策略 → 产出：3–5 条视觉路线 + Copy/Overlay 规格**
   - 选定 3–5 个交叉思考视角（产品买手痛点、设计构图、技术物理真实性、合规风控），输出差异化视觉路线（明确目标买家、图组角色、核心卖点、风格锁、风险与适用渠道）。
   - 为每张图设定 `text_mode`（纯图无字 / 可编辑图层叠字 / 概念排版参考）；需文字的图先依据 `product-master.md` 与 `caliber-table.md` 输出 `copy-options`（标题、痛点标注、CTA、安全区与最大字数），客户可见英文先过事实锁与术语规范，**禁止让图像模型直接生成终版英文或认证/客户/平台 logo**。
5. **输入：选定路线与风格锁 → 动作：锁定约束并生成单一真源 Manifest → 产出：Constraint Lock + Visual Manifest**
   - 将主人给出的比例、母版锁定、「只改 X 其余不动」写成跨轮继承的 **Constraint Lock** 清单。
   - 生成唯一 `run_id` 的独立 output pack 与逐图 `manifest`（含资产 ID、型号、渠道、用途、`target_view`、源图路径与 hash、`text_mode`、英文空场景 prompt、合成 brief、风险等级、状态流 `idea → prompt_ready → approved → generated → picked → done`）。未经主人批准 `approved` 行不得批量生图。
6. **输入：Approved Manifest → 动作：美学导演自检与双轨 Prompt 编写 → 产出：空场景 Prompt + 合成 Brief**
   - 写空场景 prompt 前过五项美学审查：参考锚定、三层构图（前景/主体与接触面/背景）、自然压线遮挡、光的故事、去 AI 塑料感；按真实物理尺寸标定环境尺度，禁止玩具化或巨物化，不悬浮不贴纸。
   - **双轨分开写**：empty scene prompt 严禁出现任何产品名词，且必须包含英文光影匹配约束 `"light direction and color temperature must match the product source photo"`（光影方向与色温必须匹配产品源图，用于保证场景迁就产品）；产品与场景的遮挡、投影、透视关系只写进 composite brief。
7. **输入：Prompt 与锚点清单 → 动作：锚点先行与隔离批次执行 → 产出：Anchor Batch 与分层产物**
   - 4 张及以上套图先跑 **Anchor Batch（2–3 张锚点：身份主图、高风险尺度/功能场景图、细节图）**，锚点未全部通过前不得调度剩余资产。
   - 严格 **Run Isolation（任务隔离）**：脚本或执行器只读当前 `run_id` 目录与当前 manifest，严禁扫描共享历史目录猜资产；复杂图按分层计划分别生成空场景、背景效果、产品层、可编辑文字层后再合成，默认保留源产品真实色彩。
8. **输入：合成样图 → 动作：双层 QA 与最小返修路由 → 产出：结构 Pass/Fail 表 + 终版挑选池**
   - 由非生成者视角独立执行结构门与融合硬检（并排对比源图与合成图），全绿后交主人从候选池挑选（`picked`）。
   - 单张失败只回退最早责任节点（缺角度回补拍、场景假回空场景、光影违和回合成、文字越界回 overlay、导出规格错回 export），严禁单张失败整套重做；同一失败签名最多重试 2 次即熔断。
9. **输入：Picked 资产 → 动作：可编辑/印刷/动效封装与血缘登记 → 产出：交付包与复盘沉淀**
   - 目录册、PPT 交付保留可编辑文本与矢量形状，不以扁平 JPG 冒充；展会海报与印刷品按实际尺寸、DPI、出血、安全区、颜色模式导出 print-ready PDF 规格；3D/动效输出关键帧与运动说明，不以视频模型替代几何正本。
   - 为每张终图记录 **Asset Lineage（资产血缘）**（源图 hash、转换方式、Product Lock 版本、输出 hash、复核记录），并将有效路线、常见失败签名与主人偏好沉淀入复盘记录（仅主人确认「以后都这样」的规则才转纠正卡）。

## 判据与门槛

- **结构门（二元 Pass/Fail，禁止打分作文）**：源图与成品并排核验以下任一项 Fail 即整张判废：① 产品轮廓、比例、结构件变形或增减零件；② 产品表面文字、铭牌、按键模糊或错乱；③ 尺度玩具化/巨物化或无接触投影悬浮；④ 场景出现未经证实的功能效果或竞品痕迹；⑤ 违反 Constraint Lock 硬约束。
- **事实与合规门槛**：MOQ、交期、质保、材质参数与可宣传指标**按同行在 `caliber-table.md` 与 `product-master.md` 里自填的标准核验**；认证图章与检测结论只认 `cert-master-table.md` 且有当次原件，无原件一律禁止入图。
- **渠道与印刷门槛**：
  1. 平台主图/谷歌商品图等渠道规范（白底比例、分辨率、禁促销遮挡物）在每次上架导出前**现查目标平台最新规则**，不凭旧记忆放行。
  2. 印刷品尺寸、DPI、出血、安全区与色彩模式按印厂或 `caliber-table.md` 登记的规格核验，缺项标「待核」。
- **探索与返修门槛**：未经主人选图（`picked` 非空）不得标为终版；整图直出的概念探索图必须硬标 `generated-concept-only`，严禁进入任何正式对外交付；同失败签名连续 2 次未解决即触发熔断。
- **审查分档**：按 `os/kernel/review-gates.md` 执行；面向大客户的首封配套视觉包、展会主视觉或带明确商业承诺的宣传物料走 `red-team` 审查，多视角取舍走 `shang-zhuanjia`。

## 停手条件

- **缺真实素材或未建档**：无同视角真实产品图、`product-master.md` 关键规格空白、或新同行 `<当前业务部目录>/company-profile/` 未满最低四项 → 停手，列清单请主人补图/补档或先走 `intake`。
- **命中证据类图片需求**：主人或业务场景需要验货、装柜、质检、产线、车间、检测现场等证明图 → 立即停手拒绝 AI 生图，只收实拍或转 `ft-order-fulfillment` / `ft-cert-quality`。
- **多源事实冲突或物理未知**：产品多张旧图外观不一致、参数打架、或场景要求演示未确认的工作动作 → 停在 `blocked_source_conflict` 或标 `NEEDS_INPUT` 问主人，禁止猜图。
- **锚点失败或重试熔断**：Anchor Batch 未通过，或同一失败签名重试达 2 次仍未收敛 → 停线报告责任节点与最小修复动作，等待主人拍板。
- **越权动作**：未批准的批量生图、未挑图的终版输出、要求在图内写入未批价格/承诺、或要求直接对外发送 → 立即停手，只交草稿与待审清单（含 L2 提醒）。

## 输出格式

内部交付末尾固定附以下两行（填实际采用内容，不放进客户正文）：

参考知识：<文件名或无命中>
专家留痕：<匹配谁/用了哪条判据/改了哪一处，或未触发>

给主人汇报使用高密度中文结构（客户可见英文文案与 prompt 单独分块，不混入中文判断）；涉及对外发送的图文草稿须标注发送等级（**L0 内部方案/manifest/空场景探索；L2 含产品承诺、规格对比、认证或公开交付物——须主人逐件核对原件与运行 `python3 os/bin/pre_send_check.py --unit <业务部代号> --mode inquiry --file "<草稿文件路径>"`（替换为实际草稿；报价用 `--mode quote`，有收件人则补 `--to`，查看帮助不算预检） 后亲手发送**）：

```text
结论：<本轮处于哪个模式与阶段、能否出图、核心卡点>
动作：<已完成的源产品锁/视角检查/路线或生产动作>
依据与血缘：<引用 product-master.md / caliber-table.md / 源图视角清单 / 纠正卡>
路线或 Manifest 摘要（虚构示例）：
- 示例卖家：示例五金工具有限公司（虚构）/ Example Hardware Tools Co.（fictional）
- 示例买家：Example Buyer GmbH（虚构）
- [IMG-01 | CD-20 无刷电钻（示例，非真实）| 亚马逊/官网主图 | 正45度白底源图 | text_mode: 无字纯图 | 状态: approved]
- [IMG-02 | AG-115 角磨机（示例，非真实）| 工业场景图 | 侧面源图+空场景合成 | text_mode: 可编辑叠字 | 状态: prompt_ready]
- [IMG-03 | TK-86 工具套装（示例，非真实）| 展会海报 80×200cm（示例，非真实）| 俯拍开箱源图+印前PDF | 状态: NEEDS_INPUT（缺高清俯拍源图）]
风险与待核：<缺角、未核实认证、待查平台规范>
下一步：<需要主人选路线 / 补拍哪几个角度 / 批准 manifest>
```

## 反模式

1. **拿生成模型直接重绘产品主体**：把产品白底图喂给图生图/视频模型重光或局部重绘，必然篡改结构件、纹理与铭牌，必须严格执行空场景生成与真实像素分轨合成。
2. **用 AI 生图伪造实拍证据**：把 AI 产线、AI 装柜、AI 验货图发给外贸买家属于严重欺诈风险，一旦被识破直接毁掉客户信任，证据类物料只能用实拍。
3. **无目标视角硬猜背面与细节**：只有正面图却硬出背面或底部场景图，靠模型臆测散热孔与接口位置，必须先触发视角门补拍或建 3D 母版。
4. **单张图追求一步到位**：让模型同时生成复杂产品、飞溅碎屑效果与大段英文卖点，导致文字乱码且产品变形，必须拆为场景层、效果层、产品层与可编辑文字层。
5. **用不可编辑扁平图应付目录与 PPT**：只交单张 JPG 导致业务团队无法改型号参数与翻译语种，目录、海报与 deck 必须交可编辑源文件与印刷规范。
6. **把概念试稿当正式终版交付**：未经过双层结构门与主人挑选的概念图直接上线官网或发给客户，必须强制标注 `generated-concept-only` 并隔离在挑选池外。
7. **单张出错就整套推翻重跑**：某个场景光影穿帮便重跑全部 10 张图导致已通过资产被破坏，必须锁住已通过资产并按失败签名做单点最小返修。
8. **生造未证实卖点与假认证徽章**：顺手在详情图加上 `cert-master-table.md` 无原件支撑的认证图标或竞品话术，上线与发客前必须一票否决。

## 交接

- **缺产品档案或杂乱历史素材** → 交 `intake` 整理文件夹，再交 `ft-product-facts` 补齐 `product-master.md` 与 `caliber-table.md`。
- **需要验货、装柜、产线实拍沟通或认证原件核验** → 交 `ft-order-fulfillment` 与 `ft-cert-quality`。
- **图内及配套客户可见英文文案定稿** → 交 `ft-outreach-writing`（开发）、`ft-inquiry-conversion`（询盘）、`ft-chat-reply`（聊天）或 `ft-quotation-pi`（报价附带），并运行 `pre_send_check.py`。
- **整站视觉改版或平台链接投放** → 交 `ft-website-growth` 或 `ft-alibaba-ops`；底层工程脚本调用细节参照 `visual-production`。
- **重大视觉路线决策或高风险对外交付** → 交 `shang-zhuanjia` 做多视角权衡，交 `red-team` 执行独立终审；有效规则与典型失败案例交 `casebook` 与 `knowledge-distillation` 沉淀。

## 交接：写回 CRM 总表
所有已确认进展用 `python3 os/bin/customer.py --unit <业务部代号> update "<客户名>" --set current_stage=<阶段> --evidence "<本次阶段证据>" --set next_action="<具体动作>" --set due_date=<YYYY-MM-DD> --set ball=<us或them> --set risk_blocker="<风险>" --set evidence_locator="<证据位置>"`；真实互动用 customer.py log 并记录 last_meaningful_touch。开发登记用 registry.py update。阶段＝线索→询盘→已报价→样品→谈判→成交→复购，另有流失/休眠；无阶段证据拒绝上移。草稿阶段只 customer.py note，不更新阶段或真实互动。技能不得直接改表格文件；脚本负责客户卡、总表与同步冲突。
