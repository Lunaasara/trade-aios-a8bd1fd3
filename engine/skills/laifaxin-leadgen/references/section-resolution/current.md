<!-- 包内文件版本标识：laifaxin-leadgen v1.6.16 -->
# 旧引用兼容登记 · 当版累积分片（section-resolution/current）

> 机制说明：采用累积分片制、多入口前置解析与登记驱动转址机制，三包同守统一格式。
> 本文件为**当版累积分片**（进开工必读），收录全部现行有效的旧章节号、旧规则号、旧中文标题、旧文件名、旧步骤号与跨技能引用映射。解析永远只读本分片，不跨历史分片路由；已退出映射归档于同目录历史归档分片（见第五节），仅作追溯、不参与解析。来源版本未知时一律按本分片解析，无果进「待解析」出口。

---

## <a id="SR-PRECHECK"></a>一、旧引用解析前置（规范正文 · 规范 ID：`COMPAT-PRECHECK`）

> 图是导航、条文是准据；节点顺序与本节正文一致，细则以正文为准。

```mermaid
flowchart TD
    A["识别旧引用<br/>references/section-resolution/current.md#SR-PRECHECK"] --> B["查当版分片<br/>references/section-resolution/current.md#SR-SECTIONS"]
    B --> C{"解析结果"}
    C -->|唯一命中| D["打开现行锚点执行"]
    C -->|一对多| E["按路由判据定去向<br/>references/section-resolution/current.md#SR-RULES"]
    C -->|无映射或外部未定| F["局部暂停＋点选定夺<br/>references/section-resolution/current.md#SR-PENDING"]
```

> 以下整块为 `COMPAT-PRECHECK` 规范正文（唯一真源）；`start-card.md` 与十份分线文件入口段内联的执行摘录必须与下文逐字一致。

> **执行摘录｜规范 ID：`COMPAT-PRECHECK`（真源：`references/section-resolution/current.md#SR-PRECHECK`，逐字一致）**
> 凡续跑已落盘工作流程、历史交接记录或外部/跨技能引用（无论从开工卡、本线入口、中间节点还是跨技能进入），动手前必须先过当版兼容分片 `references/section-resolution/current.md` 解析其中全部旧章节号（`§x.x`）、旧规则号、旧中文标题、旧文件名（如 `开工卡.md`、`references/section-resolution.md`）与旧步骤号，按登记转址打开对应现行文件与稳定主题 ID 后再执行；解析永远只读当版分片（不跨历史分片路由），来源版本未知时照样按当版分片解析；命中一对多映射按表内路由判据定去向；无法唯一解析或查无映射的，立即进入「待解析」出口——暂停受影响动作，按 `SKILL.md#HR-03` 用点选组请用户定夺（仅在有充分依据且符合用户已表达目标时才给唯一 👍 推荐＋对应目标与关键后果的一行理由，依据不足或不符合用户已表达目标时不设推荐、允许零推荐；点选不替代各业务线既有独立同意或授权门），不猜、不无限卡死，未受影响的动作继续。

---

## <a id="SR-PENDING"></a>二、「待解析」出口（规范正文，写死）

遇到以下任一情形——① 旧引用在本分片查无映射；② 命中一对多映射但现有上下文不足以按路由判据唯一确定去向；③ 指向的目标文件或主题 ID 缺失（含外部跨技能未稳定目标）——立即执行「待解析」出口：
1. **局部暂停**：立即暂停受该旧引用影响的动作；**未受影响的其余动作照常继续**，不整条流程无限卡死。
2. **点选组请用户定夺**：严格按 `SKILL.md#HR-03` 选项呈现通则，给出最多 3 个候选去向选项（必有且仅有一个 👍 推荐项＋一行理由，用户不点不动），请用户拍板确认后再恢复受影响动作；严禁 AI 自行猜测去向直接执行。
3. **留痕**：在当轮执行记录与日报中显名该「待解析」条目及用户最终裁定去向。

---

## <a id="SR-SECTIONS"></a>三、旧章节号映射表（含一对多路由判据）

| 旧章节号 | 旧标题 | 映射形态 | 现行文件＋稳定主题 ID | 一对多路由判据（按意图／语境区分） |
|---|---|---|---|---|
| `§0` | 0. 总览 | 一对多 | `SKILL.md#MAP-ENTRY`、`SKILL.md#HR-ZONE`、`SKILL.md#MAP-SUMMARY` | 查入口与开工主链→`SKILL.md#MAP-ENTRY`；查通道／溯源／灵活边界硬规矩→`SKILL.md#HR-05`／`SKILL.md#HR-07`／`SKILL.md#HR-12`；查概览速读→`SKILL.md#MAP-SUMMARY` |
| `§1` | 1. 基础层 | 一对多 | `references/onboarding-wizard.md`、`references/onboarding-auth-channel.md`、`references/installation-update.md`、`references/account.md`、`references/sending.md#SD-MARKET-TIME` | 装后向导/两包关系/开工链/极简装机/采纳/H1–H4/C1–C4→`references/onboarding-wizard.md`；账号授权/发送通道/通知/台账/登录入口/能力降级→`references/onboarding-auth-channel.md`；装包更新/版本/被拦→`references/installation-update.md`；会员/月权益/额度/凭据到期→`references/account.md`；市场时间→`references/sending.md#SD-MARKET-TIME` |
| `§1.1` | 1.1 安装向导 | 一对多 | `references/onboarding-wizard.md#OB-STEPS-1-3`、`references/onboarding-wizard.md#OB-GUIDE-BASE`、`references/onboarding-auth-channel.md#OB-AUTH`、`references/onboarding-auth-channel.md#OB-CHANNEL-SETUP`、`references/installation-update.md#IU-VERSION-3READ`、`references/installation-update.md#IU-UPDATE-4STEP`、`references/installation-update.md#IU-BLOCK-3WAY`、`references/account.md#ACC-BUDGET-CARD` | 两包关系说明与通用骨架第 1–3 步→`references/onboarding-wizard.md#OB-STEPS-1-3`；极简装机/采纳/工作流程文件/第一天顺序/建档 H1–H4/昵称 C1–C4→`references/onboarding-wizard.md#OB-GUIDE-BASE`；账号注册/官方通道授权/接通分诊→`references/onboarding-auth-channel.md#OB-AUTH`；发送通道/通知/台账→`references/onboarding-auth-channel.md#OB-CHANNEL-SETUP`；版本比对/更新三查/更新批准/救援→`references/installation-update.md#IU-VERSION-3READ`／`references/installation-update.md#IU-UPDATE-4STEP`／`references/installation-update.md#IU-BLOCK-3WAY`；点数预算卡与四规矩→`references/account.md#ACC-BUDGET-CARD` |
| `§1.2` | 1.2 登录与入口 | 一对多 | `references/onboarding-auth-channel.md#OB-LOGIN-ENTRY`、`references/account.md#ACC-CRED-EXPIRY` | app/web 与官方通道登录入口操作→`references/onboarding-auth-channel.md#OB-LOGIN-ENTRY`；凭据 30 天有效期与到期提示规则→`references/account.md#ACC-CRED-EXPIRY` |
| `§1.3` | 1.3 市场与时间 | 一对一 | `references/sending.md#SD-MARKET-TIME` | — |
| `§1.4` | 1.4 能力验证与兼容矩阵 | 一对一 | `references/onboarding-auth-channel.md#OB-CAPABILITY` | — |
| `§1.5` | 1.5 会员状态核验与升级引导 | 一对一 | `references/account.md#ACC-MEMBERSHIP` | — |
| `§1.6` | 1.6 每月权益自动领取 | 一对一 | `references/account.md#ACC-MONTHLY-GIVE` | — |
| `§1.7` | 1.7 装包与版本 | 一对多 | `SKILL.md#MAP-IU-ENTRY`、`references/installation-update.md#IU-TRIGGER-TRIAGE`、`references/installation-update.md#IU-VERSION-3READ`、`references/installation-update.md#IU-UPDATE-4STEP`、`references/installation-update.md#IU-VERIFY-LAYERS`、`references/installation-update.md#IU-BLOCK-3WAY`、`references/installation-update.md#IU-RECORD-ROLLBACK` | 查精炼概览→`SKILL.md#MAP-IU-ENTRY`；执行触发与目的分诊→`references/installation-update.md#IU-TRIGGER-TRIAGE`；版本三读与异常分类→`references/installation-update.md#IU-VERSION-3READ`；更新前三查与四步→`references/installation-update.md#IU-UPDATE-4STEP`；校验分层→`references/installation-update.md#IU-VERIFY-LAYERS`；被拦三路与救援→`references/installation-update.md#IU-BLOCK-3WAY`；回滚与版本记录→`references/installation-update.md#IU-RECORD-ROLLBACK` |
| `§2` | 2. 数据层 | 一对多 | `references/data-ledger.md#DL-SINGLE-BOOK`、`references/data-ledger.md#DL-SHEETS`、`references/data-ledger.md#DL-TRACE-RECOVERY`、`references/data-ledger.md#DL-MIGRATION-BACKUP` | 查单文件形态→`references/data-ledger.md#DL-SINGLE-BOOK`；查十二页签与字段字典→`references/data-ledger.md#DL-SHEETS`；查单写者与崩溃恢复→`references/data-ledger.md#DL-TRACE-RECOVERY`；查迁移与备份声明→`references/data-ledger.md#DL-MIGRATION-BACKUP` |
| `§2.1` | 2.1 为什么一个文件 | 一对一 | `references/data-ledger.md#DL-SINGLE-BOOK` | — |
| `§2.2` | 2.2 十二页签 | 一对一 | `references/data-ledger.md#DL-SHEETS` | — |
| `§2.3` | 2.3 编号与溯源链 | 一对一 | `references/data-ledger.md#DL-TRACE-RECOVERY` | — |
| `§2.4` | 2.4 本地台账与迁移 | 一对一 | `references/data-ledger.md#DL-MIGRATION-BACKUP` | — |
| `§3` | 3. 内容层 | 一对多 | `references/leadgen.md#LG-RESEARCH`、`references/leadgen.md#LG-SCORING`、`references/content.md#CT-DUAL-TRACK`、`references/content.md#CT-BASELINE` | 背调与客户档案卡→`references/leadgen.md#LG-RESEARCH`；AI 评分→`references/leadgen.md#LG-SCORING`；写信双轨与全自动跟进→`references/content.md#CT-DUAL-TRACK`；共同底线与发前自检清单→`references/content.md#CT-BASELINE` |
| `§3.1` | 3.1 背调与客户档案卡 | 一对一 | `references/leadgen.md#LG-RESEARCH` | — |
| `§3.2` | 3.2 写信双轨 | 一对多 | `references/content.md#CT-DUAL-TRACK`、`references/content.md#CT-BASELINE` | 群发模板/精发信写法与全自动跟进护栏→`references/content.md#CT-DUAL-TRACK`；标题公式/共同底线/R1/R30/发前自检清单/转介/本地语言→`references/content.md#CT-BASELINE` |
| `§3.3` | 3.3 评分 | 一对一 | `references/leadgen.md#LG-SCORING` | — |
| `§4` | 4. 执行层 | 一对多 | `references/sending.md#SD-CHANNEL-GUARD`、`references/leadgen.md`、`references/sending.md` | 通道优先级与通道自检降级纪律→`references/sending.md#SD-CHANNEL-GUARD`；找客与保存→`references/leadgen.md`；发信节奏/并发/调度/WhatsApp 停用→`references/sending.md` |
| `§4.1` | 4.1 找客与保存 | 一对多 | `references/leadgen.md#LG-PIPELINE`、`references/leadgen.md#LG-QUOTA-EXEC`、`references/leadgen.md#LG-AUDIT-SEARCH`、`references/leadgen.md#LG-SAVE-VERIFY`、`references/account.md#ACC-QUOTA-LOOP` | 流水线 S1–S7/两条线/逻辑链→`references/leadgen.md#LG-PIPELINE`；查看额度规范与状态闭环表→`references/account.md#ACC-QUOTA-LOOP`（找客执行承接→`references/leadgen.md#LG-QUOTA-EXEC`）；临界点/先查找法/封口判据→`references/leadgen.md#LG-AUDIT-SEARCH`；保存实测/R19/R18/A1–A5/B1–B8/发送前验证闸→`references/leadgen.md#LG-SAVE-VERIFY` |
| `§4.2` | 4.2 序列节奏与发送通道 | 一对多 | `references/sending.md#SD-BULK-SEQ`、`references/sending.md#SD-PRECISION-ROUTE`、`references/sending.md#SD-BATCH-SINGLE`、`references/sending.md#SD-INQUIRY-SWITCH` | 群发 12 步/小批量 <10/免费邮箱/风险→`references/sending.md#SD-BULK-SEQ`；精发三路/系统通道量级纪律/地板阶梯/自查五项/地区禁发/路线丙→`references/sending.md#SD-PRECISION-ROUTE`；并发上限/首封验证闸/批量单发七纪律→`references/sending.md#SD-BATCH-SINGLE`；询盘切换/预约闭环/4 步节奏/链尾循环→`references/sending.md#SD-INQUIRY-SWITCH` |
| `§4.3` | 4.3 邮箱调度 | 一对一 | `references/sending.md#SD-SCHEDULING` | — |
| `§4.4` | 4.4 WhatsApp 会话（已停用） | 一对一 | `references/sending.md#SD-WHATSAPP-RETIRED` | — |
| `§5` | 5. 运转层 | 一对多 | `references/operations.md`、`references/governance.md#GOV-FEEDBACK-CHAIN` | 每日任务/日报/P-012/R31/询盘/周复盘/F1/P-022/记忆→`references/operations.md`；D1/D2/C-1~C-4 异常分类与反馈账本→`references/governance.md#GOV-FEEDBACK-CHAIN` |
| `§5.1` | 5.1 每日任务 | 一对多 | `references/operations.md#OP-DAILY`、`references/operations.md#OP-REPORTING` | 每日流程/版本地板/收尾备份/目标纪律/执行检查层→`references/operations.md#OP-DAILY`；精发日报六段结构/P-012 提醒分级/账单对账/P-023 对照结论→`references/operations.md#OP-REPORTING` |
| `§5.2` | 5.2 询盘监测与通知 | 一对一 | `references/operations.md#OP-INQUIRY` | — |
| `§5.3` | 5.3 周复盘 | 一对多 | `references/operations.md#OP-REVIEW-F1`、`references/operations.md#OP-DELIVERY-BLOCK`、`references/governance.md#GOV-FEEDBACK-CHAIN` | 周复盘/月度对账/F1/定每日目标/分会话/巡检/G1G2→`references/operations.md#OP-REVIEW-F1`；P-022 结果汇报或派发被拦→`references/operations.md#OP-DELIVERY-BLOCK`；D1/D2/C-1~C-4 反馈链→`references/governance.md#GOV-FEEDBACK-CHAIN` |
| `§5.4` | 5.4 主动记忆回写 | 一对一 | `references/operations.md#OP-MEMORY` | — |
| `§6` | 6. 治理层 | 一对多 | `references/governance.md#GOV-AUTH-LIST`、`references/governance.md#GOV-COMPLIANCE`、`references/governance.md#GOV-RECOVERY-PRIVACY` | 授权清单与激活前置硬闸→`references/governance.md#GOV-AUTH-LIST`；合规风控与 R10/R32/R33→`references/governance.md#GOV-COMPLIANCE`；异常自愈与隐私→`references/governance.md#GOV-RECOVERY-PRIVACY` |
| `§6.1` | 6.1 授权清单 | 一对一 | `references/governance.md#GOV-AUTH-LIST` | — |
| `§6.2` | 6.2 合规与风控 | 一对一 | `references/governance.md#GOV-COMPLIANCE` | — |
| `§6.3` | 6.3 异常自愈与隐私 | 一对一 | `references/governance.md#GOV-RECOVERY-PRIVACY` | — |
| `§7` | 7. 规则索引 | 一对多 | `SKILL.md#MAP-RULES`、`SKILL.md#HR-ZONE` | 按规则号查索引→`SKILL.md#MAP-RULES`；查全局硬规矩规范正文→`SKILL.md#HR-ZONE` 或下表各规则对应分线真源 |

---

## <a id="SR-RULES"></a>四、旧规则号全量映射（R1–R33、A–H、P-* 专项规则，含一对多路由判据）

| 规则号 | 索引位置 | 规范正文真源（新文件＋稳定主题 ID） | 一对多路由判据（或现象入口说明） |
|---|---|---|---|
| `R1` | `SKILL.md#MAP-RULES` | `references/content.md#CT-BASELINE`、`references/governance.md#GOV-COMPLIANCE` | 查落款签名规则、不统一附加 footer 与 R30 冷发冲突裁定→`references/content.md#CT-BASELINE`；查激活前合规五项与退订不依赖信内说明段的风控衔接→`references/governance.md#GOV-COMPLIANCE` |
| `R2` | `SKILL.md#MAP-RULES` | `SKILL.md#HR-12`、`references/leadgen.md#LG-RESEARCH` | 查全局事实溯源与禁编造硬规矩→`SKILL.md#HR-12`；查背调来源三级认定与档案卡落卡细则→`references/leadgen.md#LG-RESEARCH` |
| `R3`–`R6` | `SKILL.md#MAP-RULES` | `references/content.md#CT-DUAL-TRACK` | —（一对一） |
| `R7`、`R20`、`R30` | `SKILL.md#MAP-RULES` | `references/content.md#CT-BASELINE` | —（一对一） |
| `R8` | `SKILL.md#MAP-RULES` | `SKILL.md#HR-07`、`references/leadgen.md#LG-PIPELINE` | 查发送安全硬闸（不可灵活变通）定性→`SKILL.md#HR-07`；查 70% 抽样审计执行口径与临界点质量闸→`references/leadgen.md#LG-PIPELINE` |
| `R9` | `SKILL.md#MAP-RULES` | `references/governance.md#GOV-AUTH-LIST`、`references/governance.md#GOV-COMPLIANCE` | 查精发激活前置三项硬闸、激活呈报格式与必须点头清单→`references/governance.md#GOV-AUTH-LIST`；查激活前合规五项自查内容→`references/governance.md#GOV-COMPLIANCE` |
| `R10` | `SKILL.md#MAP-RULES` | `references/governance.md#GOV-COMPLIANCE`、`references/sending.md#SD-PRECISION-ROUTE` | 查分阶段熔断阈值（群发 3%/5%、精发单箱 2 封/3%、投诉限流即停）规范正文→`references/governance.md#GOV-COMPLIANCE`；查一对一线每 100 封结批与量级守门减半/四分之三恢复曲线→`references/sending.md#SD-PRECISION-ROUTE` |
| `R11` | `SKILL.md#MAP-RULES` | `references/operations.md#OP-INQUIRY`、`references/sending.md#SD-INQUIRY-SWITCH` | 查退订先于自动回复的收信判定序、群发移出计划＋回读＋打标硬停链→`references/operations.md#OP-INQUIRY`；查精发事件触发取消未发预约（`/mails/cancel-timer`）与公司级冻结兜底→`references/sending.md#SD-INQUIRY-SWITCH` |
| `R12` | `SKILL.md#MAP-RULES` | `SKILL.md#HR-12`、`references/data-ledger.md#DL-TRACE-RECOVERY` | 查全局事实溯源硬规矩→`SKILL.md#HR-12`；查编号体系、发送快照冻结、追加更正与结论依据类别细则→`references/data-ledger.md#DL-TRACE-RECOVERY` |
| `R13` | `SKILL.md#MAP-RULES` | `references/sending.md#SD-SCHEDULING`、`references/leadgen.md#LG-VERIFY-GATE` | 查发送前四查（禁发名单→状态位→OP 幂等键→剩余额度）与禁按更新时间筛选→`references/sending.md#SD-SCHEDULING`；查配套发送前验证闸（五状态放行映射与 30 天时效）（仅自有邮箱路线；系统通道单发豁免）→`references/leadgen.md#LG-VERIFY-GATE` |
| `R14`、`R27` | `SKILL.md#MAP-RULES` | `references/sending.md#SD-SCHEDULING` | —（一对一） |
| `R15` | `SKILL.md#MAP-RULES` | `references/content.md#CT-DUAL-TRACK`、`references/operations.md#OP-INQUIRY` | 查群发首封关键词钩子写法与回复后真兑现记台账→`references/content.md#CT-DUAL-TRACK`；查询盘第一封回复可兑现建联理由与真兑现口径→`references/operations.md#OP-INQUIRY` |
| `R16` | `SKILL.md#MAP-RULES` | `references/leadgen.md#LG-SCORING` | —（一对一） |
| `R17` | `SKILL.md#MAP-RULES` | `references/leadgen.md#LG-RESEARCH` | —（一对一） |
| `R18` | `SKILL.md#MAP-RULES` | `references/leadgen.md#LG-VERIFY-GATE` | —（一对一） |
| `R19` | `SKILL.md#MAP-RULES` | `references/leadgen.md#LG-SAVE-VERIFY` | —（一对一） |
| `R21` | `SKILL.md#MAP-RULES` | `references/data-ledger.md#DL-SHEETS`、`references/sending.md#SD-SCHEDULING` | 查 ⑪ 退订拒收与禁发名单页签定义、字段字典与 `notSentTags` 同步口径→`references/data-ledger.md#DL-SHEETS`；查发送前四查首查 ⑪ 的执行闸门→`references/sending.md#SD-SCHEDULING` |
| `R22` | `SKILL.md#MAP-RULES` | `references/installation-update.md#IU-UPDATE-4STEP`、`references/operations.md#OP-DAILY` | 查版本三读、更新前三查与官方命令路更新四步→`references/installation-update.md#IU-UPDATE-4STEP`；查 24 小时每日更新检查节律、7 天未确认与安全更新暂停策略→`references/operations.md#OP-DAILY` |
| `R23` | `SKILL.md#MAP-RULES` | `SKILL.md#HR-06`、`references/onboarding-auth-channel.md#OB-AUTH`、`references/onboarding-auth-channel.md#OB-CHANNEL-SETUP`、`references/agent-channel.md` | 查凭据红线与四场景验证码禁混硬规矩→`SKILL.md#HR-06`；查官方 Agent 通道新版授权流程与授权红线→`references/onboarding-auth-channel.md#OB-AUTH`；查自有邮箱三条绑箱路线（路线甲/乙/丁）与凭据合法去处→`references/onboarding-auth-channel.md#OB-CHANNEL-SETUP`；查接口层绑箱不走接口边界与 C3 读码代办附注→`references/agent-channel.md` |
| `R24` | `SKILL.md#MAP-RULES` | `references/leadgen.md#LG-SAVE-VERIFY`、`references/sending.md#SD-BULK-SEQ` | 查保存先定标签与域名一致性逐家全查→`references/leadgen.md#LG-SAVE-VERIFY`；查智能跟进计划加人前核对已选中人数、专签专用与排除询盘/精发占用→`references/sending.md#SD-BULK-SEQ` |
| `R25` | `SKILL.md#MAP-RULES` | `references/operations.md#OP-MEMORY` | —（一对一） |
| `R26` | `SKILL.md#MAP-RULES` | `SKILL.md#HR-12`、`references/onboarding-auth-channel.md#OB-CAPABILITY` | 区分「证据等级」与「运行三态」两套概念：查证据等级分级（已实测／契约级／未验证）与禁止把未验证能力写成承诺→`SKILL.md#HR-12`（接口证据等级表见 `references/agent-channel.md`）；查运行三态（`supported`／`blocked`／`degraded`）与逐项降级卡处置→`references/onboarding-auth-channel.md#OB-CAPABILITY` |
| `R28` | `SKILL.md#MAP-RULES` | `references/onboarding-auth-channel.md#OB-CHANNEL-SETUP`、`references/sending.md#SD-BULK-SEQ` | 查装机定发送通道时的自有邮箱风险警告话术与提醒非门槛口径→`references/onboarding-auth-channel.md#OB-CHANNEL-SETUP`；查群发线自有邮箱群发风险说明→`references/sending.md#SD-BULK-SEQ` |
| `R29` | `SKILL.md#MAP-RULES` | `SKILL.md#HR-08`、`references/agent-channel.md`、`references/sending.md#SD-BATCH-SINGLE` | 查写操作幂等与防重发铁律硬规矩→`SKILL.md#HR-08`；查接口调用纪律、缺参 500 兜底与 `ai_hint` 处置→`references/agent-channel.md`；查批量单发 `发送中:待确认` 状态机与对账回填→`references/sending.md#SD-BATCH-SINGLE` |
| `R31` | `SKILL.md#MAP-RULES` | `references/operations.md#OP-REPORTING` | —（一对一） |
| `R32`、`R33` | `SKILL.md#MAP-RULES` | `references/governance.md#GOV-COMPLIANCE`、`references/sending.md#SD-SCHEDULING` | 查 R32 灰名单域名停发与 R33 发件域名被拦截延后 24h 重试的规范全文→`references/governance.md#GOV-COMPLIANCE`；查邮箱调度及系统通道回执/退信观测衔接→`references/sending.md#SD-SCHEDULING` |
| `A1`–`A3`、`A5` | `SKILL.md#MAP-RULES` | `references/leadgen.md#LG-SAVE-VERIFY` | —（一对一） |
| `A4`、`B3` | `SKILL.md#MAP-RULES` | `references/leadgen.md#LG-RESEARCH` | —（一对一） |
| `B1`–`B2`、`B4`–`B8` | `SKILL.md#MAP-RULES` | `references/leadgen.md#LG-SAVE-VERIFY` | —（一对一） |
| `C1`–`C4`、`H1`–`H4` | `SKILL.md#MAP-RULES` | `references/onboarding-wizard.md#OB-GUIDE-BASE` | —（一对一） |
| `D1`、`D2`、`C-1`–`C-4` | `SKILL.md#MAP-RULES` | `references/governance.md#GOV-FEEDBACK-CHAIN` | —（一对一） |
| `F1`、`G1`、`G2` | `SKILL.md#MAP-RULES` | `references/operations.md#OP-REVIEW-F1` | —（一对一） |
| `F2` | `SKILL.md#MAP-RULES` | **【待解析·跨技能外部目标】**（原跨技能引用建站技能 `laicms-site-builder` `§八`） | 建站技能尚未在本批重构中发布对应稳定主题 ID；命中跨技能调用时先核查 `laicms-site-builder` 当版兼容分片，若仍无可核验稳定目标，按 `references/section-resolution/current.md#SR-PENDING` 进「待解析」出口请用户定夺，不猜、不硬跳 |
| `P-012` | — | `references/operations.md#OP-REPORTING` | —（一对一） |
| `P-014` | — | `references/data-ledger.md#DL-TRACE-RECOVERY` | —（一对一） |
| `P-017` | — | `SKILL.md#HR-14`、`references/installation-update.md#IU-BLOCK-3WAY` | 查全局安全拦截零容忍硬底线→`SKILL.md#HR-14`；查安装安全唯一真源、安全边界三句、被拦三路处置与更新救援规范正文→`references/installation-update.md#IU-BLOCK-3WAY` |
| `P-019` | — | `references/onboarding-auth-channel.md#OB-AUTH` | 规范正文唯一真源在 `references/onboarding-auth-channel.md#OB-AUTH`（授权链接硬规矩、云端打开与本地丢尾码红线）；现象索引入口见 `references/known-issues.md`（`KI-02`，仅现象入口，非规范真源） |
| `P-022` | — | `SKILL.md#HR-14`、`references/operations.md#OP-DELIVERY-BLOCK` | 查全局安全拦截零容忍硬底线→`SKILL.md#HR-14`；查结果汇报被拦、大批量交付与派发即拦平台通知处置规范正文→`references/operations.md#OP-DELIVERY-BLOCK` |
| `P-023` | — | `references/account.md#ACC-BUDGET-CARD`、`references/operations.md#OP-REPORTING`、`references/governance.md#GOV-AUTH-LIST` | 查点数预算卡与点数口径四规矩（读回/估算分轨、单价未知处置）→`references/account.md#ACC-BUDGET-CARD`；查差异未查清禁改述平台规则与四类确认前对照结论（R31 细则）→`references/operations.md#OP-REPORTING`；查精发激活三项硬闸的激活呈报格式→`references/governance.md#GOV-AUTH-LIST` |
| `P-024` | — | `references/leadgen.md#LG-AUDIT-SEARCH` | —（一对一） |
| `P-026` | — | `SKILL.md#HR-05`、`references/sending.md#SD-CHANNEL-GUARD` | 查全局通道分工与降级禁令硬规矩→`SKILL.md#HR-05`；查通道自检、降级显名、降级不跑批量与禁虚构产能上限细则→`references/sending.md#SD-CHANNEL-GUARD` |

---

## <a id="SR-TITLES-FILES"></a>五、旧文件名（登记驱动 AI 转址）、旧中文标题、旧步骤号与跨技能引用

> 历史归档分片：同目录 `archive-v1.6.10.md`（仅作追溯、不参与现行解析）。

### 1. 旧文件路径转址（不保留同名实体文件，AI 读到旧路径按本表打开新文件）

| 旧文件路径／旧文件名 | 现行文件路径 | 路由说明（含一对多路由判据） |
|---|---|---|
| `开工卡.md` | `start-card.md` | 原中文名已改英文名（三包同版同步）；AI 读到「开工卡.md」或「《开工卡》」一律转址打开 `start-card.md` |
| `references/section-resolution.md` | `references/section-resolution/current.md` | 原单文件引用解析表已改为累积分片目录；AI 读到旧路径一律转址打开 `references/section-resolution/current.md` |
| `references/onboarding-flow.md` | `references/onboarding-wizard.md`、`references/onboarding-auth-channel.md` | 原装机与引导线已拆为两份（一对多判据）：查装后向导原则、两包关系、第 1–3 步、4A/4B 开工链、流程图、极简装机/采纳/工作流程文件/第一天顺序/H1–H4/C1–C4→`references/onboarding-wizard.md`；查账号注册与官方 Agent 通道授权、定发送通道/设通知/建台账、登录入口、能力验证与兼容矩阵、被拦三路摘录→`references/onboarding-auth-channel.md` |
| `RULES.md`（历史占位提及） | `SKILL.md#HR-ZONE`、`SKILL.md#MAP-RULES` | 历史规划占位名（一对多判据）：查全局硬规矩规范正文→`SKILL.md#HR-ZONE`；查全量规则号索引→`SKILL.md#MAP-RULES` |
| `specs/ledger.md`（历史占位提及） | `references/data-ledger.md#DL-SHEETS` | 现行对应台账线字段字典 |
| `specs/writing.md`（历史占位提及） | `references/content.md#CT-DUAL-TRACK` | 现行对应写信线 |
| `specs/bulk.md`（历史占位提及） | `references/sending.md#SD-BULK-SEQ` | 现行对应发送线群发序列步表口径 |
| `specs/precision.md`（用户工作区仿真表） | 用户工作区 `specs/precision.md`（规则见 `references/governance.md#GOV-AUTH-LIST`） | 属用户工作区文件而非技能包内文件，不改路径 |

### 2. 高频旧中文标题映射（逐标题单目标映射）

| 旧中文标题 | 现行文件＋稳定主题 ID |
|---|---|
| 两包关系说明 | `references/onboarding-wizard.md#OB-STEPS-1-3` |
| 采纳与工作流程文件／开工三件事／极简装机／第一天执行顺序 | `references/onboarding-wizard.md#OB-GUIDE-BASE` |
| 授权新默认／云端路径动作序／共同规则／能力分流／自开路径／接通分诊 | `references/onboarding-auth-channel.md#OB-AUTH` |
| 定发送通道／设通知／建台账 | `references/onboarding-auth-channel.md#OB-CHANNEL-SETUP` |
| 登录与入口 | `references/onboarding-auth-channel.md#OB-LOGIN-ENTRY` |
| 能力验证与兼容矩阵 | `references/onboarding-auth-channel.md#OB-CAPABILITY` |
| 点数预算卡／点数口径四规矩 | `references/account.md#ACC-BUDGET-CARD` |
| 查看额度口径／授权衔接决策顺序／额度五分支闭环表 | `references/account.md#ACC-QUOTA-LOOP` |
| 更新前三查／更新四步／更新批准的呈现 | `references/installation-update.md#IU-UPDATE-4STEP` |
| 校验分层 | `references/installation-update.md#IU-VERIFY-LAYERS` |
| 落盘被安全检查拦下时的处置／初装被安全检查拦下／更新取不到时的救援 | `references/installation-update.md#IU-BLOCK-3WAY` |
| 找客流水线／两条线总纲／找客逻辑链 | `references/leadgen.md#LG-PIPELINE` |
| 临界点操作细则／「搜不到」先查找法／「找不到更多客户」封口判据 | `references/leadgen.md#LG-AUDIT-SEARCH` |
| 发送前验证闸 | `references/leadgen.md#LG-VERIFY-GATE` |
| 邮箱验证／渠道冲突核查 | `references/leadgen.md#LG-SAVE-VERIFY` |
| 通道自检与降级纪律 | `references/sending.md#SD-CHANNEL-GUARD` |
| 系统通道量级纪律／一对一线量级地板与加量阶梯／发送量起不来自查五项／平台禁发口径 | `references/sending.md#SD-PRECISION-ROUTE` |
| 开工请求体自检清单与每批首封验证闸／批量单发执行纪律 | `references/sending.md#SD-BATCH-SINGLE` |
| 询盘后切换跟进通道／预约发送管控闭环／4 步紧凑节奏／链尾处置与轮次循环 | `references/sending.md#SD-INQUIRY-SWITCH` |
| 每日发送量硬顶／重复触达熔断／发送速率突增报警 | `references/sending.md#SD-SCHEDULING` |
| 目标执行纪律／执行检查层 | `references/operations.md#OP-DAILY` |
| 精发日报六段结构／汇报与提醒纪律／账单对账与决策禁令／确认前对照结论 | `references/operations.md#OP-REPORTING` |
| 收信打标总口径／收信处置链／询盘种子扩池 | `references/operations.md#OP-INQUIRY` |
| 每日主动开发定时任务（F1）／定每日目标／每日量口径／分会话引导／每日收尾巡检 | `references/operations.md#OP-REVIEW-F1` |
| 结果汇报被拦与大批量结果交付／派发即拦与平台通知处置 | `references/operations.md#OP-DELIVERY-BLOCK` |
| 异常留证与自动反馈链／反馈账本与状态机／脱敏清单 | `references/governance.md#GOV-FEEDBACK-CHAIN` |
| 精发激活前置（硬闸）／授权清单／激活呈报格式 | `references/governance.md#GOV-AUTH-LIST` |
| 标签停发机制／退订处理细则／合规与风控 | `references/governance.md#GOV-COMPLIANCE` |
| 选项呈现通则 | `SKILL.md#HR-03` |
| 入口闸（硬约束） | `SKILL.md#HR-01` |

### 3. 流程步骤标识登记（开工链 AC-* 与找客流水线 S1–S7）

| 标识 | 步骤名称 | 所在文件＋稳定主题 ID |
|---|---|---|
| `AC-01` | 选线 | `references/onboarding-wizard.md#OB-CHAIN-4A` |
| `AC-02` | 交资料 | `references/onboarding-wizard.md#OB-CHAIN-4A` |
| `AC-03` | 提炼确认（含发件昵称一次确认） | `references/onboarding-wizard.md#OB-CHAIN-4A` |
| `AC-04` | 定量 | `references/onboarding-wizard.md#OB-CHAIN-4A` |
| `AC-05` | 定时间 | `references/onboarding-wizard.md#OB-CHAIN-4A` |
| `AC-55` | 最低备份 | `references/onboarding-wizard.md#OB-CHAIN-4A` |
| `AC-06` | 启动告知 | `references/onboarding-wizard.md#OB-CHAIN-4A` |
| `AC-07` | 运行（启动后运行衔接 4B） | `references/onboarding-wizard.md#OB-CHAIN-4B` |
| `AC-08` | 停步显名卡点 | `references/onboarding-wizard.md#OB-CHAIN-4A` |
| `AC-C1`–`AC-C8` | 开工链图条件标识 | `references/onboarding-wizard.md#OB-CHAIN-4A` |
| `S1`–`S7` | 找客流水线七步（搜客→审计→评分→定名单→保存→域名全查→验证；第七步验证仅自有邮箱路线，系统通道免验——发送时平台自动验证） | `references/leadgen.md#LG-PIPELINE` |

### 4. 跨技能引用映射

| 跨技能引用 | 目标技能与位置 | 说明 |
|---|---|---|
| `F2`（建站每日更新定时任务） | **【待解析·跨技能外部目标】**（原跨技能旧引用：`laicms-site-builder` `§八`） | 仅在来发信规则索引登记、不在此处执行；建站技能尚待同版重构并发布稳定主题 ID，实际跨包调用时先核 `laicms-site-builder` 当版兼容分片，若无可核验稳定目标即按 `references/section-resolution/current.md#SR-PENDING` 进「待解析」出口 |
| 建站线开工／B 线 | `laicms-site-builder` 技能主文件及 `start-card.md` | 双装「两个都要」时按 `references/onboarding-wizard.md#OB-STEPS-1-3` 衔接 |
| B2B 平台背书阶段推荐 | `b2b-platforms` 技能主文件及 `start-card.md` | 仅在第一条线跑顺后按 `references/onboarding-wizard.md#OB-CHAIN-4B` 提一句 |
| 整仓共用备份模块 | `references/backup-continuity-spec.md` | 三包共用同一规格（`module_version: v1.0`），多副本并存取模块版本号最高者 |
| 整仓共用改名清理契约 | `references/rename-cleanup-contract.md`（整仓布局为 `shared/rename-cleanup-contract.md`） | 仅 `release-manifest.json` 登记 `renames` 时读取 |
