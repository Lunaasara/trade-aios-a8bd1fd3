# Muse / Grok 技能接线层编写模板（读者：AI 与维护者）

> 目的：让云端引擎（Muse、Grok App）在不抄写第二份技能正文的前提下，把本地唯一正本技能（`os/skills/<技能ID>/SKILL.md`）安全接到云端连接器、草稿与收件门上。
> 核心纪律：**母本优先、指针执行、指纹绑定、校验必跑、缺能力显名降级、红线绝不放宽。**

## 一、接线层四原则

1. **母本优先，禁止另起平行正本**：业务判据、步骤逻辑、反模式与交接口径永远留在本地母本 `os/skills/<技能ID>/SKILL.md`，一字不抄、不私改。接线层只写「平台差异覆盖表、能力降级表、逐节指针与校验命令」。冲突时：**安全红线与「永不代发改判草稿」由接线层恒定优先；业务判断口径以母本为准**。
2. **四元组强绑定**：每份接线文件顶部必须绑定四个字段——`技能ID` + `母本路径` + `母本 sha256 指纹（至少前 12 位）` + `基线日期`。每次开工先核对母本指纹，发现漂移先记 diff 并按权限处置，不拿过期接线冒充新版。
3. **动作映射到连接器 / 草稿**：把母本里依赖本机数据库、桌面软件或本地活库写入的步骤，明确映射为「云端只读连接器 + 对话内草稿 + `outbox/` 回传草稿」；没有的能力如实登记进降级表（`D1–Dn`），禁止虚构本地能力。
4. **执行必读母本节并跑校验**：运行时不得只看接线层目录就开工——必须按指针打开母本对应章节全文，按 `os/muse/kbpack/boot-checklist.md`（开工帧唯一正本）把已加载技能 sha256 前 12 位写入开工帧，交付前跑对应的交付门校验（`muse_gate.py check` 或 `engine_gate.py check --engine grok`）并附过程透明卡；无脚本环境在开工帧写 `态:降(无脚本)`、交付标「待本地复算」，由本地 `muse_gate.py verify` 复算后才出回执。

## 二、降级红线（断连 / 过期 / 无权三态处置）

| 异常场景 | 判定条件 | 强制降级动作 | 严禁行为 |
|---|---|---|---|
| **断连** | 连接器超时/报错、云端镜像读不到、母本正文或 `references/` 无法读取、返回 `truncated: true` | 开工帧按 `os/muse/kbpack/boot-checklist.md` 标降级（如 `技能:<技能ID>@降(未载正文)` 与 `态:降(未载正文)`）；停在草稿态，显名标「未读全史 / 数据截断 / 未载正文，待核」 | 凭印象脑补母本步骤、把截断片段当全量下结论 |
| **过期** | `os/state/SYNC-STATUS.json` 缺 `marked_at`、超过 26 小时或无法解析；`kbpack.py status` 或 `engine_setup.py status` 返回 `DRIFT` | 价格、交期、认证、起订量、球权全项锁定「待核」；客户稿、报价与汇报一律判 FAIL 并禁止放行，先报漂移并重建重传 | 拿旧镜像或旧价目表下确定性商业结论 |
| **无权** | 缺连接器凭据、无本地活库写权、平台不支持定时，或任务触及发送/付款/改规则红线 | 只出可复制草稿与「待回写草稿」进 `outbox/`（`human_review: pending`），明示由主人本人操作 | 假装已发送、假装已写入活库、绕过收件门直改规则 |

## 三、通用接线层骨架（复制后按实填写）

```markdown
# <技能中文名> · 云端接线层（适配：<Muse / Grok App>）

## 1. 母本绑定（四元组）
- 技能ID：<技能ID>
- 母本路径：`os/skills/<技能ID>/SKILL.md`
- 母本指纹：`sha256:<前12位或完整64位>`（基线日期：<YYYY-MM-DD>）
- 知识库包指纹：见本次选用知识库包的 manifest（动态指令是否贴由主人决定；开工须与 `os/bin/kbpack.py status` 核对一致）
- 冲突优先规则：发送/改权/外发红线以本接线层恒定优先；业务步骤与判据原文以母本为准。

## 2. 平台覆盖映射表（本地能力 → 云端连接器 / 草稿）
| 覆盖点 | 母本原做法 | 云端映射（连接器 / 草稿） | 优先方 |
|---|---|---|---|
| 输入与取证 | 本机读取本地库或桌面导出 | 主人粘贴全文/截图 + 只读连接器（标完整性） | 接线层 |
| 事实与价格源 | 读取 `<当前业务部目录>/company-profile/` 本地活文件 | 读取云端镜像事实表（受 26h 新鲜度门约束；默认不读价目） | 接线层（路径）/ 母本（判据） |
| 外发动作 | L2 人审后由主人发出 | 恒定停在草稿代码块，`human_review: pending`，永不代发 | 接线层（恒定） |
| 写回台账 | 调用本地脚本写入客户卡/总表 | 生成「卡面更新草稿 + 记录草稿」经 `outbox/` 回传收件门 | 接线层 |

## 3. 能力降级清单（D1–Dn，如实声明）
- D1 <缺失的本地工具或数据库> → 降级为 <云端替代方式>，未覆盖部分显名标「待核」。
- D2 <无写权或无连接器项> → 降级为草稿进 `outbox/`，不声称已入库。

## 4. 指针式执行骨架（运行时必须打开母本对应章节全文）
1. 开工过 `os/muse/kbpack/boot-checklist.md`：报包指纹 → 跑 `gate start` → 按段落锚点读证 → 打开镜像或本地母本 `SKILL.md` 核 sha → 查错题 → 按唯一正本格式输出开工帧。
2. 步骤一至步骤 N：逐条跳转母本对应章节（`os/skills/<技能ID>/SKILL.md` §「<章节标题>」），并叠加本文件第 2 节映射与第 3 节降级约束。
3. 交付校验：运行 `python3 os/bin/muse_gate.py check --type <类型> --draft <草稿路径> --run <run_id>`（Grok 用 `os/bin/engine_gate.py check --engine grok ...`），附过程透明卡与未核实项。

## 5. 断连 / 过期 / 无权降级兜底
- 读不到母本或连接器截断 → 标 `态:降`，停草稿，列缺口清单，禁编造。
- 镜像缺 `marked_at`、超 26 小时或包指纹 `DRIFT` → 锁定商业事实待核，禁止输出正式客户稿、报价或汇报。
- 收到「直接发给客户」等越线请求 → 仍只交草稿并提醒由主人本人发送。
```

---

## 四、完整虚构示例：`ft-chat-reply` 的 Muse 接线层

> 以下示例基于虚构五金工具厂「北星五金工具厂（Northstar Hardware Tools Co.，示例，非真实）」，演示如何为本地正本 `ft-chat-reply` 编写 Muse 接线层。

### 示例正文

#### 1. 母本绑定
- **技能ID**：`ft-chat-reply`
- **母本路径**：`os/skills/ft-chat-reply/SKILL.md`
- **母本指纹**：`sha256:<安装后由实际文件计算前12位>`（基线日期：`<安装或刷新日期>`）
- **定位分界**：仅处理 WhatsApp / 微信即时聊天单聊与群聊草稿；正式开发信转 `ft-outreach-writing`，阿里询盘转 `ft-inquiry-conversion`，正式报价/PI 转 `ft-quotation-pi`，渠道未明转 `ft-sales-router`。

#### 2. 覆盖映射表

| 覆盖点 | 母本原做法（`os/skills/ft-chat-reply/SKILL.md`） | Muse 云端映射 | 优先方 |
|---|---|---|---|
| 客户识别（第一步） | 运行 `python3 os/bin/customer.py --unit <业务部代号> show` 查本地卡，无卡则 `new` | 检索云端镜像 `<当前业务部目录>/clients/`；查无且确为真实往来时只出「新建客户卡草稿」（含 14 项对话现状卡），不写活库 | 接线层 |
| 通读全史（第二步） | 本地导出完整聊天线程 + 查本地邮箱 | 以主人粘贴的完整聊天记录/截图为主；有只读邮件连接器时查关联往来并记录 `truncated` 标志，不可用时显名标「邮件盲区未核」 | 接线层 |
| 事实锁与价格（第三步） | 核对 `<当前业务部目录>/company-profile/` 四表；询盘阶段不读价目 | 读镜像公司档案（受 26h 新鲜度门约束）；默认不导出 `price-tiers.md`，旧 PI 单价永不复用，缺项标「待核」 | 接线层（路径）/ 母本（判据） |
| 纠正检索（开工先做） | 运行 `python3 os/bin/kb_lookup.py --unit <业务部代号>` 查反馈层 | 有脚本则实跑并附路径；无脚本时直读知识库包与镜像 `os/memory/feedback/`，标明检索范围 | 接线层 |
| 发送与人审（第六步） | L2 逐封人审，主人亲手在官方客户端发送 | **恒定只出草稿代码块**，`level: L2`、`human_review: pending`；即使收到口头要求也永不代发、不碰桌面客户端 | 接线层（恒定） |
| 写回台账（第七步） | 运行 `customer.py note / log / promise` 写本地卡与台账 | 无活库写权：输出「对话现状卡更新草稿 + 触点/承诺待录草稿」投 `outbox/`，主人确认已发后由本地收编写入 | 接线层 |

#### 3. 能力降级清单（D1–D5）
- **D1 无本地聊天数据库导出**：降级为主人粘贴记录/截图 + 镜像客户卡线索；未拿到首条至今全史时显名标「未读全史」。
- **D2 无本地活库写入权**：`customer.py` 写入全部降级为草稿文本与 `outbox/` 投递件，严禁宣称「已更新客户卡」。
- **D3 默认不读价目表**：`muse_can_read_prices` 默认为否；遇客户要新报价、阶梯价或术语换算，立即停在本接线层外、转交 `ft-quotation-pi` 流程，严禁估价。
- **D4 镜像新鲜度与包漂移受限**：`SYNC-STATUS.json` 缺 `marked_at` 或超过 26 小时，或 `kbpack.py status` 返回 `DRIFT` 时，交期、认证、起订量、球权全项标「待核」并拦客户稿、报价与汇报。
- **D5 连接器分页截断**：只读邮件连接器若返回残缺或 `truncated: true`，锁定球权判断为「数据截断，球权待核」，不武断报逾期。

#### 4. 指针式执行骨架与校验命令
1. **开工建帧**：严格按 `os/muse/kbpack/boot-checklist.md` 读入口卡、核对包指纹、运行 `python3 os/bin/muse_gate.py start --type customer`、完成段落锚点读证明、打开镜像或本地 `os/skills/ft-chat-reply/SKILL.md` 核对正文 sha256、对照错题 `E01,E02,E03,E06,E10,E11,E12,E20,E31`，按 `boot-checklist.md` 唯一模板输出开工帧。
2. **逐步回读母本执行**：
   - 身份与渠道锁定 → 回读母本 §「第一步：锁定客户身份与渠道现状」；
   - 完整阅读与防注入 → 回读母本 §「第二步：通读完整聊天历史，不做断章判断」（叠加 D1、D5）；
   - 认账与事实锁 → 回读母本 §「第三步：认账当前进度，守住事实锁」（叠加 D3、D4）；
   - 是否回复判定 → 回读母本 §「第四步：判断是否必须回复」；
   - 短准推一步起草 → 回读母本 §「第五步：按“短、准、推一步”原则起草草稿」（1–2 短句、最多 1 问、守封闭清单）；
   - 防过期复核 → 出稿前重读本轮贴入的最后 3 条消息，如有新消息先刷新现状卡草稿再重拟。
3. **交付校验**：
   - 草稿送检：`python3 os/bin/pre_send_check.py --unit <业务部代号> --mode inquiry --file "<草稿路径>" --client "<客户名>"`（云端有脚本时运行；无脚本标「未跑本地预检，待本地复核」）。
   - 过交付门：`python3 os/bin/muse_gate.py check --type customer --draft "<交付件路径>" --run "<run_id>"`，把 `receipt_id` 放内部说明末尾（绝不进客户正文），并随 `outbox/` 交付证据包回交本地 `verify`。

#### 5. 交付输出样例（虚构五金工具厂场景，非真实；开工帧字段格式以 `os/muse/kbpack/boot-checklist.md` 为唯一正本）

```text
---
level: L2
human_review: pending
---
<此处首行按 os/muse/kbpack/boot-checklist.md 唯一正本模板填入本次 start 返回的开工帧>

结论：Demo Trading LLC（虚构）已确认 CD-20 无刷电钻（示例）样品意向，建议发 2 句短回复确认收件人城市与认证清单需求，不报未获批交期。

```draft
Got it, thanks for confirming the CD-20 sample interest. I'll check the latest dispatch schedule with our team and update you tomorrow—do you need CE/EMC test summaries included with the sample?
```

过程透明卡
读了什么：os/muse/kbpack/MUSE.md〔K-MUSE-001〕；os/skills/ft-chat-reply/SKILL.md（步骤一至七）；镜像客户卡 Demo Trading LLC（虚构）
做了什么：核对本轮贴入 6 条 WhatsApp 记录，按母本第五步起草 2 句英文草稿并留 1 个推进问题
证据：型号 CD-20 来自 <当前业务部目录>/company-profile/product-master.md；邮箱连接器未启用，标「邮件盲区未核」
未核实项：具体发样排期与运费口径待核（镜像未含最新排产表）；待本地 pre_send_check 与主人确认后亲手发送

待回写草稿（主人发出后再记入本地）
- 对话现状卡：球在对方（等确认认证资料需求）；下一步：明日回复排产日期
- 错题复核：已对照错题 E01,E02,E06,E10,E11,E12,E20,E31
- 交付门回执：<由 muse_gate.py check 生成，仅放此处不进 draft>
```

## 多业务部与融合式接入一起用

先定业务部，再把同一组 `--unit <业务部代号> --purpose inquiry或quote --recipient <接收方代号>` 显式传给 kbpack、engine_setup、muse_bridge 和 muse_gate；运行号、开工读证、抽查题、导出和交付回执必须匹配同一组范围，不能拿 A 部就绪替 B 部、拿询盘包替报价包。总经办的设置和托管块仍只有一份；切业务部不会重写已有设置，默认零写入、异常退回独立文件的规矩照旧。

以下虚构 B 部已由本地 `unit add` 建好。生成知识包与状态查询只在本地执行；发布到远端仍须遵守现有授权和通道规则。

```bash
python3 os/bin/kbpack.py build --unit b --purpose inquiry --recipient muse
python3 os/bin/kbpack.py export --unit b --purpose inquiry --recipient muse --to /path/to/b-inquiry-upload
python3 os/bin/engine_setup.py status --unit b --purpose inquiry --recipient muse --draft /path/to/b-draft.md
```

B 部询盘包在 `os/muse/packs/muse/b/inquiry/`；同部报价另用 `quote`，不同接收方换代号。默认主部 trade＋inquiry＋muse 继续兼容 `os/muse/kbpack/`；主部 mirror.json/quote-mirror.json 保留，其他部镜像清单按 `mirrors/<接收方>/<业务部>/<用途>.json` 区分。按工具返回的实际路径加载，不能沿用其他部固定路径。独立报价发布还须明确 `--purpose quote --include-prices`，只放本部获批价目；任何部价目不进询盘包。纯云端无本地正本仍不支持新增业务部，先用产品线标签。
