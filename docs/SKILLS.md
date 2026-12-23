# 技能与工具总览

**结论：这套系统一共有 47 个技能和 45 个后台小工具，覆盖外贸从找客户到复购的全流程。**

你不需要背技能名字。平时在对话里用大白话吩咐，系统总入口会自动派最合适的技能干活。

- **不画饼**：装进去的是 维护者的工作方法和纠错机制，不是她的行业经验。目标：用得越多、纠正越多，越贴近你的做法（无保证）。
- **平台说明**：完整版目前只实测支持 macOS，Windows 标「未实测」；安装只需粘贴一行命令；网页**零安装版**仅供先试试（直接把规则和基础产品资料放进网页 AI 对话框即可接询盘，但不能放底价表，也做不了整理本地文件夹和定时提醒）。
- **安装与升级**：在 Mac 终端粘贴作者发来的一行命令安装；升级时在同一行 `||` 的前面加 `--upgrade --target ~/my-trade-os`。不下载文件夹或压缩包，见 [Muse 安装](MUSE-INSTALL.md)。

---

## 先懂这 4 个词（后文会用到）

- **技能（Skill）**：给 AI 配的专项岗位说明书，遇到对应场景或喊对口令就会启动。
- **纠正卡**：你改过 AI 一次话术或规矩，它就记成一张卡片，下次同类事直接照做。
- **发送闸**：AI 写草稿，你来点发送；报价、交期、付款、合同和大客户首封必须逐封人看，询盘技能按规则不读价目、不调用发送工具（不是操作系统级权限）。
- **球权**：现在轮到谁回消息——看最后一封是谁发的，就不用凭感觉猜谁拖延了。

---

## 一、核心底盘（管规矩、分流和日常维护）

这一层随核心包必装，负责把你的话分派给对的技能、记住你的习惯，并在换 AI 或升级时保护你的资料。

| 中文名 | 技能名 | 干什么 | 怎么喊它 |
|---|---|---|---|
| 外贸业务总入口 | `ft-sales-router` | 自动识别你发来的聊天截图、邮件或混合问题，先查客户记录和产品事实再任务分配 | 「帮我看看这句怎么回」「查一下这家客户」「订单卡哪了」 |
| 新人上手引导 | `onboarding` | 带你把系统真正用到第一件真活上，边干边抽你的公司和个人习惯 | 「开始上手」「继续上手」「上手复盘」 |
| 日常维护 | `self-maintenance` | 改称呼、改底线规则、查纠正卡、看备份、准备升级，全程动嘴不动手 | 「改称呼」「改红线」「看看我的纠正卡」「想升级」 |
| 接入新 AI | `connect-ai` | 帮你把同一套规则接到新换的 AI 工具上，并核验它有没有真读懂 | 「帮我接上某个 AI」「换个 AI 怎么用」 |
| 合并更新 | `merge-updates` | 升级后如果有新旧规则冲突，带你逐条对比、点头后才改正文 | 「合并更新」「看看升级留下了什么没合」 |
| 对话信号捕捉 | `signal-capture` | 常驻后台，从你平时说话里自动抓出纠正、偏好和决定并记下来 | 不用喊，每轮对话自动运行 |
| 聊天内呈现 | `presentation-card` | 把长分析、待决事项和变化对比整理成手机上好读的卡片 | 「给我看看结论」「汇报一下」「这事我怎么定」 |

---

## 二、通用方法（整理资料、请专家把关和做产品图）

这一层不分具体外贸环节，负责帮你把乱文件夹理顺、给重要决定把关、把旧课程变成自己的打法。

| 中文名 | 技能名 | 干什么 | 怎么喊它 |
|---|---|---|---|
| 资料融入 | `intake` | 盘点电脑里散落的文件夹，按外贸六格复制一份归类、原件不动并建索引，并顺手抽出公司档案草稿 | 「整理这些文件」「复制旧资料来分类」「盘点这个文件夹」 |
| 上专家 | `shang-zhuanjia` | 遇到拿不准的大事，先做三方对标再拉不同视角给建议，不拍脑袋决定 | 「上专家」「帮我出个方案」「哪个更好」 |
| 红队审查 | `red-team` | 专门找一个没参与起草的检查角色来挑刺，报价、大客户首封和合同前必过 | 「红队一下」「审查一下这份交付」「这个能不能发」 |
| 案例库 | `casebook` | 把做过的重大决定或陌生领域的高手做法，记成带出处的判断规则 | 「案例库」「复盘这个决定」「这个决定改不回来」 |
| 知识蒸馏 | `knowledge-distillation` | 把你买过的课程、报告和复盘笔记，提炼成能直接调用的话术和清单 | 「蒸馏这批资料」「把这门课沉淀下来」「建知识库」 |
| 陪读与深读 | `deep-reading` | 陪你细读整本书、长报告或课程讲稿，拆清推导过程并随时答疑 | 「陪我读这本」「这段什么意思」「继续读」 |
| 通用生图方法 | `visual-production` | 提供空场景生成、图像合成与保真检查方法，产品视觉由 ft-product-visual 调用 | 「通用生图」「空场景生成」 |
| 想法定型 | `goal-shaping` | 把模糊点子补成有边界、可执行、可验收的方案 | 「想法怎么做」「这个点子」 |
| 借鉴补强 | `jiejian-buqiang` | 拆外来做法、对照已有能力，判断直接借鉴、改造或不用 | 「借鉴」「对标拆解」「举一反三」 |
| 第三方技能引入 | `skill-intake` | 核对来源、权限与许可证，审查通过且获授权才安装 | 「装第三方技能」 |
| 目标执行 | `goal-runner` | 多步目标分解、推进、实测和验收 | 「目标模式」「跑到能用」 |

---

## 三、外贸五段（按客户从开发到复购）

系统按外贸实际流程分成五段，除「询盘接待」和核心转化外，其余模块可按需要逐步开启。

### 1. 获客（找客户、摸底、写第一封开发信）

| 中文名 | 技能名 | 干什么 | 怎么喊它 |
|---|---|---|---|
| 客户开发总策略 | `ft-customer-development` | 定拓客打法、线索分级和跟进节奏，只出策略，不替你自建数据库 | 「客户开发」「拓客策略」「多轮跟进怎么排」 |
| 市场调研与对标 | `ft-market-research` | 查品类格局、国别准入、找谁给大牌代工以及做竞品参数对比表 | 「品类研究」「市场调研」「竞品分析」「做个对标表」 |
| 买家背调 | `ft-prospect-diligence` | 查公司真假、找决策人路径、反查残缺询盘身份，3 个以上邮箱一致才推断格式 | 「背调这家公司」「核验客户真假」「找决策人」 |
| 开发信与跟进 | `ft-outreach-writing` | 写短口语开发信、多轮跟进与展后唤醒信，自动带发件人真实身份和退订句 | 「写开发信」「写跟进信」「唤醒沉默客户」 |
| 泛开发配置 | `ft-customer-development` | 给外部群发找客工具出筛客条件、发信模板和配置方案，筛出意向后再精跟 | 「泛开发」「来发信怎么配」「批量开发新客户」 |
| 阿里店铺运营 | `ft-alibaba-ops` | 诊断商品链接、数据参谋与投放，输出待提交改动单 | 「阿里店铺」「链接体检」「数据参谋」「P4P」 |
| 产品视觉资产 | `ft-product-visual` | 锁真实产品与业务事实，规划主图、场景图、详情页并调用通用生图方法生产 | 「产品图」「主图」「场景图」「详情页」 |
| 海外社媒获客 | `ft-social-acquisition` | 规划领英等海外社媒内容和私信破冰文案，由 AI 起草、你本人手动发送 | 「社媒获客」「领英怎么发」「写个私信破冰」 |
| 展会与来访 | `ft-trade-show` | 管展前邀约、展位 5 分钟分级接待、客户拜访和展后 48 小时分层跟进 | 「准备展会」「展后怎么跟」「客户来访怎么接待」 |

### 2. 询盘接待（接住来信、辨真假、出不含底价的回复草稿）

| 中文名 | 技能名 | 干什么 | 怎么喊它 |
|---|---|---|---|
| 询盘接待与转化 | `ft-inquiry-conversion` | 分流平台、官网表单和展会名片询盘，识别套价话术，出分级卡和首封草稿 | 「来了个询盘」「RFQ 看看报不报」「这个新客户怎么回」 |
| 即时聊天回复 | `ft-chat-reply` | 通读 WhatsApp 或微信历史与客户卡，承认当前进度，只推进一步且最多问一句 | 「WhatsApp 这句怎么回」「微信看一下消息」「回复一下」 |

### 3. 转化（核参数、查认证、报价谈单、开会推进）

| 中文名 | 技能名 | 干什么 | 怎么喊它 |
|---|---|---|---|
| 报价单与形式发票 | `ft-quotation-pi` | 在独立会话里只从价格卡取价，做报价单、PI（形式发票）、CI 和 PL 并核对算数 | 「做个报价单」「出一份 PI」「改一下这份 PI」 |
| 客户判断与谈判 | `ft-negotiation` | 拆解买家真实意图和采购决策人，应对压价与常见异议，排好让步顺序 | 「这个客户怎么看」「他一直在压价怎么办」「值不值得降价」 |
| 产品规格核查 | `ft-product-facts` | 维护产品主表、按图认型号、核对装箱数据和定制边界，不确定标待核、不报价 | 「查一下型号参数」「这个能做定制吗」「装柜数据是多少」 |
| 认证合规与验货 | `ft-cert-quality` | 查目标市场认证、电池运输报告、铭牌标签一致性，以及预判验厂和 AQL 抽样验货 | 「这个市场要什么证」「客户要来验厂」「AQL 怎么抽样」 |
| 商务英语话术 | `ft-business-english` | 准备电话、视频、展台 30 秒自我介绍和绕过前台的口语话术，不写正式邮件 | 「等下打电话怎么说」「30 秒自介怎么讲」「这句英文怎么开口」 |
| 客户会议与来访 | `ft-meeting` | 准备视频会和工厂来访的议程、提问清单与异议预案，会后整理纪要和跟进项 | 「明天跟客户开会」「刚开完会总结一下」「准备来访议程」 |

### 4. 落地交付（审合同、盯出货、改文档、兜售后）

| 中文名 | 技能名 | 干什么 | 怎么喊它 |
|---|---|---|---|
| 合同与风险初审 | `ft-legal-contract` | 审查保密协议、独家代理、信用证软条款、质保赔偿和模具归属，高风险提示找律师 | 「看看这份合同条款」「信用证这个条款有坑吗」「客户要独家」 |
| 订单全流程跟进 | `ft-order-fulfillment` | 从样品单、定金、包材铭牌确认、排产验货到订舱装柜、电放单证全程盯进度 | 「跟一下这单」「订单卡在哪了」「提醒确认包材」 |
| 文档与资料改制 | `ft-order-fulfillment` | 删改或翻译说明书、重做目录页脚、核对目录册与包材版面、改 PDF 和表格 | 「改说明书」「把这份目录册调一下」「删掉保修那页」 |
| 售后与客诉索赔 | `ft-claims-aftersales` | 引导客户两步自查、评估批量故障率、算补件赔付方案并隔离责任边界 | 「客户说产品坏了」「收到索赔怎么回」「分析这批客诉」 |

### 5. 复购与管理（管客户台账、做大老客、带新人、做官网）

| 中文名 | 技能名 | 干什么 | 怎么喊它 |
|---|---|---|---|
| 客户卡与台账 | `ft-crm-system` | 建客户卡、记触点和承诺、判球权在谁那、扫超期未回客户并出每日跟进清单 | 「今天该跟谁」「更新一下客户状态」「谁超期没回了」 |
| 老客户复购做大 | `ft-account-expand` | 推动样品单转正式返单、设计老客交叉销售、应对老客压价和做季度客户盘点 | 「老客户怎么促复购」「试单后怎么推第二单」「季度盘点客户」 |
| 团队培训与带教 | `ft-team-training` | 出外贸招聘考题、安排新人 30/90 天带教任务、做团队复盘和沉淀话术库 | 「给新人出套考题」「安排新人带教」「做一次团队复盘」 |
| 独立站与增长 | `ft-website-growth` | 规划外贸官网架构和产品页，做 SEO（谷歌搜索优化）与 GEO（AI 搜索优化） | 「官网怎么改版」「产品页怎么写好转化」「查一下网站 SEO」 |

---

## 四、`os/bin` 后台小工具（Python 脚本）

后台工具的实算数量见页首，完整用途见架构与 CRM 文档。平时 AI 会在合适的时候自动跑它们，你也可以自己在命令行里直接跑。

| 工具名 | 干什么与怎么用 |
|---|---|
| `customer.py` | 客户账本管理：查卡 `python3 os/bin/customer.py show "示例客户"`，建卡 `new`，记联系 `log "<客户>" "<一句话>" --ch email`，记承诺 `promise "<客户>" "<承诺>" --due 2026-12-07` |
| `pre_send_check.py` | 发送前安全检查：普通草稿运行 `python3 os/bin/pre_send_check.py --mode inquiry --file "draft.txt" --client "示例客户" --to "buyer@buyer.test"`，检查规则命中；PASS 仅表示已检查项未命中，商业事实仍须人审；含价草稿交报价技能用 --mode quote |
| `quote_calc.py` | 报价单算数复核：出报价单或 PI 草稿后跑 `python3 os/bin/quote_calc.py --term EXW --unit-price 18.60 --qty 260`，独立核算单价、数量、金额和币种，防止 AI 算错数 |
| `morning_brief.py` | 每日早报与超时扫描：每天跑 `python3 os/bin/morning_brief.py`，列出今天该跟谁、到期跟进提醒的询盘和即将到期的承诺 |
| `drive_guard.py` | 按已配置登记表辅助保护资料母版；未配置或未验证权限时不保证云端保护效果 |
| `correction.py` | 纠正卡检索：写客户消息或改稿前先跑 `python3 os/bin/kb_lookup.py "<场景词>" --layer feedback --evidence -n 3`，找出你以前定下的同类型规矩并照着做 |
| `managed_settings.py` | 本地设置补充块生成、授权更新、核验与剥离；完整备份、块外原文不变、红线单独保留；异常停止，Muse 云端待验证 |
| `kbpack.py` | 云端知识库打包与漂移校验：运行 `python3 os/bin/kbpack.py build`、`status`、`export --to <目录>` 生成 12 件套单包（含个人配置与段落锚点，另附 `manifest.json`）及整包指纹 |

---

## 五、真实一天怎么串起来用（以「示例蓝牙耳机公司（虚构）」为例）

1. **第一天冷启动**：对 AI 说「把这几个报价表和目录册整理进来」，触发 `intake` 抽出产品、型号、起订量和交期区间四项基础档案。
2. **早上接询盘**：收到陌生买家问价，直接贴给 AI；`ft-sales-router` 先调 `customer.py` 查建档，再派 `ft-inquiry-conversion` 分级并出一封不含底价的试探草稿，你看过再发。
3. **确认意向后报价**：新开一次对话说「给这家出个报价单」，`ft-quotation-pi` 只从价格卡取价，用 `quote_calc.py` 算准总价，再过一遍 `red-team` 和 `pre_send_check.py`，确认无误后你亲自发出。

数量依据 `engine/packs.json` 的 trade 版本包并集与 `engine/bin/*.py` 实算；selftest 校验数量一致。

## v0.2 工具（在实例目录执行）

| 工具 | 用途 |
|---|---|
| organize.py scan/apply/undo | 六格与待定分类；默认复制；主人确认 CSV；移动和撤销不删除原件 |
| profile_extract.py | 从文本抽型号、品名、起订量、交期候选，正式档案不改 |
| sync_engines.py generate/check/skills | 单一前门生成、逐字核验、默认五家引擎（Claude、Codex、Gemini、Muse、Grok；Grok 分命令行与 App/bot 两种形态）入口与技能链接/复制指纹 |
| inbox.py add/list/accept/reject | 有来源与时间的投递、确认入库、拒绝理由及回执 |
| kb_lookup.py | 全 Markdown 知识与纠正卡词频＋标题加权检索，支持证据哈希 |
| kb_check.py | 断链、元数据结构、可选严格 frontmatter、占位和自定义泄漏词检查 |
| pi_make.py | JSON 或简易 YAML，核同行价目与适用条件，复算金额，出草稿 |
| dashboard.py | 生成当前业务部 outputs/看板.html，业务数据只读；公司汇总下一版 |
| exam.py list/run/report | 纠正卡变回放题，记录答案与复核结果 |
| schedule.py enable/disable/status | macOS 可选早报、备份提醒、周复盘；默认关闭 |

PI JSON 示例（纯虚构，必须另有对应已批价目行；配置须与价目型号栏后缀一致）：

```json
{"customer":"示例客户","currency":"USD","terms":"EXW Factory","payment":"30% deposit, 70% balance","valid_until":"2099-01-01","deposit_percent":30,"items":[{"model":"TEST-1","configuration":"标准配置","quantity":100,"unit_price":"10.00"}]}
```

简易 YAML 接受根键值和 items 平面列表；不接受标签、锚点、多行块或嵌套复杂结构，复杂订单请使用 JSON。非文本原始资料须先转文本；抽取候选不是规格核实。

挂件分工：laifaxin-leadgen 管批量获客、平台操作、群发与跟进计划；b2b-platforms 管平台背书。各自 VENDOR.md 登记来源、身份替换和未安装外部依赖。单客背调与单封文案归 ft-prospect-diligence / ft-outreach-writing，其余成交履约归 ft-*，ft-sales-router 总分流。

## 安装包完整清单

以 `engine/packs.json` 为准（表内含维护骨架与平台挂件，不按业务展示行数重复计数）。

| 包 | 数量 | 技能 |
|---|---:|---|
| core | 8 | `_skeleton`、`onboarding`、`self-maintenance`、`merge-updates`、`connect-ai`、`muse-platform`、`intake`、`chatgpt-bridge` |
| methods | 12 | `shang-zhuanjia`、`signal-capture`、`red-team`、`casebook`、`deep-reading`、`knowledge-distillation`、`visual-production`、`presentation-card`、`goal-runner`、`goal-shaping`、`jiejian-buqiang`、`skill-intake` |
| trade | 25 | `ft-sales-router`、`ft-customer-development`、`ft-prospect-diligence`、`ft-market-research`、`ft-social-acquisition`、`ft-trade-show`、`ft-outreach-writing`、`ft-inquiry-conversion`、`ft-chat-reply`、`ft-quotation-pi`、`ft-negotiation`、`ft-business-english`、`ft-product-facts`、`ft-cert-quality`、`ft-legal-contract`、`ft-order-fulfillment`、`ft-claims-aftersales`、`ft-crm-system`、`ft-account-expand`、`ft-meeting`、`ft-team-training`、`ft-website-growth`、`ft-alibaba-ops`、`ft-product-visual`、`ft-prospect-pipeline` |
| vendor | 2 | `laifaxin-leadgen`、`b2b-platforms` |

0.3.0-trade：muse-platform 承接安装、同步、开工门与训练；self-maintenance 承接 health.py 和 grow.py。专家层见 os/profile/expert-map.md，客户稿仍需独立审查。

- `ft-prospect-pipeline`（已计入上表 trade 25）：AI 客户开发八步流水线，ICP 定位→搜索策略→多渠道搜客→批量评分→A 级研究→销售切入点→个性化方案→持续跟进监控。

## 本轮补强工具
客户总表：customer export/import/sync；SDR：registry list/add/update/gate/queue/stats；节奏：cadence_check；监控：watch plan/record；落地适配：crm_adapter；工作簿：workbook_qa；五引擎：engine_setup/engine_gate/cloud_bridge/engine_status；跨引擎契约：adapt plan/verify/record/score。

`trade/我的系统配置.md`：你的阶段对应、停用技能和叫法；由 `adapt_config.py` 校验、生成文字地图、追加候选及扫描敏感资料。升级不碰个人配置。

## 新增业务部（0.4.0 已提供，可选）

总经办 `os/` 统一管章程红线、发送闸、技能、工具和错题本；默认只有主业务部 `trade/`，不需要配置登记表。公司知识库固定 `trade/knowledge/`、所有部共用。只有业务确实分开时，主人确认后再建 `units/<代号>/`；新部的 `knowledge/` 只放本部专属卡。例如主部蓝牙耳机、B 部智能手表、C 部跨境电商渠道，均为虚构示例。

新增业务部在电脑本地正本中执行；旧云端实例先用 adopt 收回本地，不在云端自行复制目录冒充接通：

```bash
python3 os/bin/unit.py list
python3 os/bin/unit.py add b --name "智能手表业务部" --products "智能手表" --markets "欧洲"
python3 os/bin/unit.py path b
python3 os/bin/unit.py which "智能手表客户跟进"
python3 os/bin/unit.py lookup "Example Buyer"
python3 os/bin/unit.py rename b --name "B 业务部"
python3 os/bin/unit.py check
```

第一次新增才生成 `os/config/units.json`；新增只建空白柜子，不复制主部客户、档案或价目，不覆盖已有目录。有未合并 `.new`、自定义技能冲突或升级中断先处理，再开第二部。停用用 `python3 os/bin/unit.py archive b`，只改状态、目录保留且不再导出。

每件任务开工先定业务部：主人点名优先；否则客户、产品、任务线索必须一致且唯一，冲突或不明就问一句，不能悄悄退回主部。工具每次显式传 `--unit b`，两个会话做不同部互不影响。同一客户可在两部各建记录，以关联标识连接；各部负责人、阶段、承诺、价格独立，不互补字段，关联不决定本次交易归属。`lookup` 管理视图只显示有没有、最后接触时间、在哪个部。

每部各有客户总表、字段映射、档案、项目、成品、流程卡和「我的系统配置」。总经办的称呼、红线、发送闸、AI 分工只留一份；纠正标全公司／某部／个人偏好，旧条目缺省全公司。目录分类是规则层约束，不是权限隔离；团队互相保密须分开装。全公司汇总看板、早报、周报下一版。

价目路径集中登记在 `os/answers.json` 的 `unit_price_files`，主部仍优先以原 `price_file` 为价目正本入口，缺少该字段才取新映射；新增部默认 `units/<代号>/company-profile/price-tiers.md`。安装、自适配和询盘不问不记价格数字，询盘不读取任何部价目；独立报价会话只读本部已批价目。Muse 导出按接收方＋业务部＋询盘或报价用途选文件，归属不明、停用部不导出。老用户价目开关不自动修改，也不继承到询盘包。这是规则层不读不放，不能说成系统权限上看不见。

0.3.2 的融合式接入继续生效：原有设置默认零写入，托管块只由明确授权更新；开工读证和交付回执须属于本次业务部与用途，A 部的就绪证据不能代替 B 部。全公司托管设置保持一份，不随切部改写；`pending-merges` 中未解决项不得被新增业务部绕过。升级保留个人资料、手改流程、自定义技能和原有设置。

`unit.py`：list / add / path / which / rename / archive / check / lookup；各业务工具显式传 --unit，未传时兼容主业务部 trade。

## 本地收件（0.4.1）

新安装统一在本人电脑，从链接安装与双击收件说明见 [Muse 安装](MUSE-INSTALL.md)。`receive.py collect` 只投递；本人双击收件逐份确认后复用 inbox accept。多业务部文件须写 unit，未注明则由本人选，不能默认主部；本部自有卡用 knowledge/own，不改共享种子。学习原件进本部 outputs/学习候选，候选索引进 os/memory/signal-candidates.md；规则建议只存建议。Mac 每小时收集可选，Windows 不支持定时且全流程未实测。
