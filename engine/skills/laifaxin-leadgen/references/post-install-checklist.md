<!-- 包内文件版本标识：laifaxin-leadgen v1.6.16 -->
# 装后必读清单

本清单是规则认知阅读基线核销表：只做纯阅读与留痕，不夹带当轮运行态检查，不替代开工卡，不取代任何业务动作的真源触发条件。

统一留痕字段：① 已读锚点清单；② 实装版本；③ 启用功能阅读记录；并在工作流程文件版本记录区写入第 4 字段 `已读基线版本`（定义见 `references/installation-update.md#IU-RECORD-ROLLBACK`）。核销记录统一写入工作流程文件「已读基线记录」区；尚无工作流程文件时暂落台账设置页「验收记录」区，落成工作流程文件后同步。

## 核心层（9 件）

| 序 | 文件＋主题 ID（全路径） | 为什么必读（一句） | 读完自检留痕动作（统一写入「已读基线记录」对应字段） |
|---:|---|---|---|
| 1 | `SKILL.md#MAP-ENTRY`、`SKILL.md#MAP-FLOW` | 明确两包分工（获客包不含 `laifaxin.py`）、开工必先读 `start-card.md` 及全包分线总导航入口 | `[ ]` 在「已读基线记录·核心锚点」登记本项两锚点及实装版本，并记明「获客包不含 `laifaxin.py`、不以此误报故障，开工第一步先读 `start-card.md`」 |
| 2 | `SKILL.md#HR-ZONE`（涵盖 `SKILL.md#HR-01` 至 `SKILL.md#HR-14`） | 掌握全部 14 条不可变通的全局硬规矩与全局冲突最高准据 | `[ ]` 在「已读基线记录·核心锚点」登记 `SKILL.md#HR-ZONE`，并在「硬规矩要点摘记」字段写明 `SKILL.md#HR-01` 必报两项原文（任务定性 9 类＋已读文件与主题 ID）与 `SKILL.md#HR-03` 选项自检三项原文（唯一 👍、一行理由、无预选） |
| 3 | `start-card.md#SC-AUTH-3STATE`、`start-card.md#SC-QUOTA-3CHECK` | 明确开工卡只读查报与动手执行的硬分界，知晓「无凭据属正常路径、扣点开关未开不等同缺授权」 | `[ ]` 在「已读基线记录·核心锚点」登记本项两锚点，并在「只读边界备忘」字段写明「授权三态与开工三查归 `start-card.md` 当轮只读查报，不构成动手放行」 |
| 4 | `references/onboarding-wizard.md#OB-STEPS-1-3`、`references/onboarding-wizard.md#OB-GUIDE-BASE` | 掌握装后确认真源触发条件、第一天不发营销信及装机 6 步「已完成只回读不重做」复用口径 | `[ ]` 在「已读基线记录·核心锚点」登记本项两锚点，并在「装机触发备忘」字段写明「工作流程文件落盘由装后确认真源触发，不在此处预执行」 |
| 5 | `references/onboarding-auth-channel.md#OB-AUTH` | 掌握官方通道授权三情形、获准准备前置、发起前冻结与单次终审、能力分流、AI 经手只用云端浏览器及凭据/验证码红线 | `[ ]` 在「已读基线记录·核心锚点」登记 `references/onboarding-auth-channel.md#OB-AUTH`，并在「授权红线复述」字段记明三句红线原文（「AI 经手只用云端浏览器、不本地打开」「安全验证码不经聊天代填」「收尾读回须绑本轮请求」）；授权点选展示回归 `references/onboarding-auth-channel.md#OB-AUTH` 真源触发 |
| 6 | `references/account.md#ACC-QUOTA-LOOP`、`references/account.md#ACC-BUDGET-CARD` | 掌握额度四分类、两条禁令、免费/SVIP 五分支闭环与点数预算卡算账规则 | `[ ]` 在「已读基线记录·核心锚点」登记本项两锚点，并在「额度口径备忘」字段写明四分类名及「免费身份无扣点续看、不以免费查看量推算全天上限」；预算卡建立回归 `references/account.md#ACC-BUDGET-CARD` 真源触发 |
| 7 | `references/sending.md#SD-CHANNEL-GUARD` | 掌握「网页只办授权、执行走官方接口」、通道整体缺失与未授权三分判定及降级严禁批量红线 | `[ ]` 在「已读基线记录·核心锚点」登记 `references/sending.md#SD-CHANNEL-GUARD`，并在「通道门控备忘」字段写明三分流处置（整体缺失/能力未开放小量降级、凭据失效回授权、正式拒绝或未明停止）与批量操作禁降级红线（不在本清单填报当轮连接状态） |
| 8 | `references/data-ledger.md#DL-SINGLE-BOOK`、`references/data-ledger.md#DL-SHEETS` | 掌握单一权威台账形态与十二页签真源分工（尤其 ⑥精发日志、⑩设置、⑪禁发名单） | `[ ]` 在「已读基线记录·核心锚点」登记本项两锚点，并在「台账真源备忘」字段写明三种受支持形态及 ⑪ 禁发名单首查规则；建账与核验回归 `references/onboarding-auth-channel.md#OB-CHANNEL-SETUP` 真源触发 |
| 9 | `references/governance.md#GOV-CONFLICT-M6` | 掌握规范正文＞摘要/导航图、全局硬规矩以 `SKILL.md#HR-ZONE` 为准的裁决法与局部暂停不连坐原则 | `[ ]` 在「已读基线记录·核心锚点」登记 `references/governance.md#GOV-CONFLICT-M6`，并在「冲突与异常处理备忘」字段写明一条模拟冲突/依赖异常的处置路径（「局部暂停受影响动作＋显名解除条件＋未受影响动作继续，不以日报替代当下暂停」） |

## 功能层（9 组，按实际启用功能或触发场景选读）

| 启用功能／触发条件 | 文件＋主题 ID（全路径） | 为什么必读（一句） | 读完自检留痕动作（追加写入「已读基线记录·启用功能阅读记录」） |
|---|---|---|---|
| **启用找客与保存**（进入 4B 获客前） | `references/leadgen.md#LG-PIPELINE`、`references/leadgen.md#LG-AUDIT-SEARCH`、`references/leadgen.md#LG-SAVE-VERIFY`、`references/leadgen.md#LG-RESEARCH`、`references/leadgen.md#LG-TRANSIENT-FAULT` | 锁定「推演→种子→`/refine/company-list` 关键词扩池」主路、双线保存口径、P-024 先查找法与 200 非 JSON 退避 | `[ ]` 在「启用功能阅读记录」登记「找客与保存」组全部 5 锚点及实装版本，并记明「扩池主路走 `/refine/company-list`、按 P-024 原口径防打转」 |
| **启用一对一精发·默认系统通道（路线丙②）** | `references/content.md#CT-DUAL-TRACK`、`references/content.md#CT-BASELINE`、`references/sending.md#SD-PRECISION-ROUTE`、`references/sending.md#SD-BATCH-SINGLE`、`references/leadgen.md#LG-VERIFY-GATE`、`references/agent-channel.md` | 明确系统通道单发免技能侧验证、首日千封地板、每司日 ≤5 邮箱、8 项请求体自检与首封闸 | `[ ]` 在「启用功能阅读记录」登记「精发·系统通道」组全部 5 锚点＋`references/agent-channel.md`，并记明「不调 `/contacts/contacts/verify`、单发开工过 8 项自检与首封闸」 |
| **启用批量群发／智能跟进序列** | `references/sending.md#SD-BULK-SEQ`、`references/agent-channel.md` | 锁定接口建群发（禁网页向导）、12 步×30 天节奏、小批量 `<10` 改单发、R24 核人数与群发平台侧验证 | `[ ]` 在「启用功能阅读记录」登记「批量群发」组 `references/sending.md#SD-BULK-SEQ`＋`references/agent-channel.md`，并记明「禁网页向导、`<10` 人改单发、平台侧验免技能侧验」 |
| **启用自有邮箱路线（甲/乙/丙①/丁，含首成立询盘后切箱或拟走自有邮箱之导入名单）** | `references/onboarding-auth-channel.md#OB-CHANNEL-SETUP`、`references/mailbox-binding-guide.md`、`references/leadgen.md#LG-VERIFY-GATE`、`references/sending.md#SD-SCHEDULING`、`references/sending.md#SD-INQUIRY-SWITCH`、`references/governance.md#GOV-AUTH-LIST` | 落实 R28 白话风险提醒、凭据红线、自有邮箱验证闸（30 天时效＋5 分钟按 `unknown` 放行）、R27 硬顶与 120 天仿真 | `[ ]` 在「启用功能阅读记录」登记「自有邮箱路线」组全部 5 锚点＋`references/mailbox-binding-guide.md`，并记明「仅本路线执行技能侧验证闸、R27 与 120 天仿真」 |
| **启用 AI 评分（默认关，用户显式开启时）** | `references/leadgen.md#LG-SCORING` | 明确评分仅用于精发、需核产品档案存在、排除占比 ≥50% 停手二选一与 `<60` 建议放弃闸门 | `[ ]` 在「启用功能阅读记录」登记「AI 评分」组 `references/leadgen.md#LG-SCORING`，并记明「仅精发、核产品档案真源、排除 ≥50% 停手」 |
| **启用每日定时任务、日报与收信询盘运转** | `references/onboarding-wizard.md#OB-CHAIN-4A`、`references/onboarding-wizard.md#OB-CHAIN-4B`、`references/operations.md#OP-DAILY`、`references/operations.md#OP-REPORTING`、`references/operations.md#OP-INQUIRY`、`references/operations.md#OP-REVIEW-F1`、`references/operations.md#OP-DELIVERY-BLOCK`、`references/operations.md#OP-MEMORY`、`references/tag-dictionary.md` | 守单一创建门（`AC-05` 独立同意＋先置未启用→`AC-06` 激活）、F1 先算账、日报六段、收信退订优先序与系统标签字典 | `[ ]` 在「启用功能阅读记录」登记「每日任务与收信运转」组全部 8 锚点＋`references/tag-dictionary.md`，并记明「单一创建门禁重复建、收信退订优先于自动回复」 |
| **启用备份与换账号接续** | `references/data-ledger.md#DL-MIGRATION-BACKUP`、`references/backup-continuity-spec.md`、`references/tag-dictionary.md` | 守四状态模型、双权限检查 fail-closed、第三方数据披露原文、七项关键数据清单与换号先读标签字典 | `[ ]` 在「启用功能阅读记录」登记「备份与换号接续」组 `references/data-ledger.md#DL-MIGRATION-BACKUP`＋两附属文件，并记明「双权限 fail-closed、凭据永不进备份」 |
| **触发续跑旧流程／历史交接／跨技能引用** | `references/section-resolution/current.md#SR-PRECHECK`、`references/section-resolution/current.md#SR-PENDING`、`references/section-resolution/current.md#SR-SECTIONS`、`references/section-resolution/current.md#SR-RULES`、`references/section-resolution/current.md#SR-TITLES-FILES` | 强制将旧章节号/旧文件名/旧标题转址到现行锚点，无法唯一解析时走点选组局部暂停 | `[ ]` 在「启用功能阅读记录」登记「旧引用续跑」组全部 5 锚点，并记明「只读当版分片、无唯一映射按 `references/section-resolution/current.md#SR-PENDING` 局部暂停」 |
| **触发技能更新／修复／回滚／被安全拦截** | `references/installation-update.md#IU-TRIGGER-TRIAGE`、`references/installation-update.md#IU-VERSION-3READ`、`references/installation-update.md#IU-UPDATE-4STEP`、`references/installation-update.md#IU-VERIFY-LAYERS`、`references/installation-update.md#IU-BLOCK-3WAY`、`references/installation-update.md#IU-RECORD-ROLLBACK`（清单含 `renames` 时另读 `references/rename-cleanup-contract.md`） | 严守官方命令路单一路径、版本三读、更新前三查、更新后重新通读新版文件及被拦三路零容忍（P-017） | `[ ]` 在「启用功能阅读记录」登记「安装更新与被拦处置」组全部 6 锚点（命中 `renames` 附契约），并记明「更新收尾重读新版文件、安全拦截严禁绕过」 |

## 与开工卡的衔接边界

| 对比维度 | 装后必读清单（`references/post-install-checklist.md`） | 开工卡（`start-card.md`） |
|---|---|---|
| **核心职责** | **规则认知基线核销与留痕**（核心层 9 件＋按启用功能选读功能层，只落阅读基线记录，不夹带当轮运行态检查、不替代业务触发动作） | **每次开工第一步必跑的只读运行态查报**（旧引用前置 → 工作流程文件核对 → 版本三方对账 → 授权三态与到期天数 → 开工三查 → 汇报指路） |
| **执行顺序与频次** | **低频触发**：① 初装开工经 `start-card.md#SC-VERSION` 发现无已读基线记录时补齐；② 跨版本更新或回滚收尾按 `references/installation-update.md#IU-UPDATE-4STEP` **重新通读新版文件**后同步核销并更新基线（或开工卡发现本地实装版 ≠ 已读基线版本时补齐）；③ 用户首次新增启用某功能层能力时只补读对应功能项 | **高频每次必跑（且永远排在开工第一步，对齐 `SKILL.md#MAP-ENTRY`）**：每次新会话开启、每日定时任务启动、初装开工均先读 `start-card.md` |
| **留痕落点与四字段衔接** | 写入工作流程文件版本记录区**第 4 字段 `已读基线版本：vX.Y.Z`**（与 `references/installation-update.md#IU-RECORD-ROLLBACK` 现行三字段——`实装版本`／`最高已装版本`／`回滚标记`——衔接成四字段），并在同区「已读基线记录」落「已读锚点、实装版本、启用功能阅读记录」（尚无工作流程文件时暂落台账设置页「验收记录」区） | 当次会话首轮状态报告输出（纯只读校验，不改规则认知基线、不作动作放行凭据） |
| **零重复衔接机制** | 仅当 `start-card.md#SC-VERSION` 检出「基线缺失」或「已确认实装版 ≠ 已读基线版本（含回滚）」时补齐版本阅读记录；新增功能能力只补对应功能层项；更新四步收尾仍严格保持「重新通读新版文件后再继续业务」原范围，本清单不缩窄该范围 | 当「本地实装版 ＝ 已读基线版本」且未新增功能能力时，**直接跳过装后必读清单**，跑完 `start-card.md` 只读自检后，按 `SKILL.md#HR-01` 既有触发进入第四章依赖定位与执行 |

