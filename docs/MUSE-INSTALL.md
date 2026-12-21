# 在 Muse 上装（读者：两者）

先选有没有电脑。没有电脑时，云端暂为正本；有电脑时，本地为唯一正本，Muse 只交件。安装文件不等于平台设置已写入；三段设置默认只生成。

安装默认零写入：主人原有的 Soul、记忆、动态指令，以及本地已有的 AGENTS.md、CLAUDE.md、GEMINI.md 等设置，一个字都不写。三段设置只生成候选全文，附「新增项／与原有冲突项（建议保留原有）」清单，由主人决定是否采用。只有主人明说「帮我贴」，才先全文备份原设置，用带起止标记和版本号的「外贸版补充」托管块添加，块外原文一字不动；红线块目前包含整份 MUSE-CORE.md，单独成块、不压缩，装不下就不装，不删原文。核验分别检查块外原文不变、块内版本正确；标记丢失或重复、块内手改、无法完整回读（含截图未覆盖全文）时停止更新，退回独立知识文件＋每次显式加载。托管块工具仅支持本地文件；Muse 云端的标记保留、字数和完整回读待验证，不能把本地通过说成云端可用。

不贴设置也能读知识库、整理资料、分析客户、出方案和内部草稿；外贸版新增偏好不保证跨会话生效，主人原有记忆照常生效。每次开工显式加载规矩文件，复用 boot-checklist 的段落锚点和 challenges.json 抽查题，当场提供读证明；新增「开工规矩检查」只替代设置回显这一项，其他交付检查一项不减，老用户已通过的设置回显路径保留。不贴且读证明未通过时，客户稿与报价仍受限，不冒充 READY。一次通过不代表下一会话已加载，也不授予发送权限。

仓库只在约定的开放窗口可克隆；打不开就找邀请你的人重开，不改仓库权限。没有 GitHub 账号走 [零安装版](ZERO-INSTALL.md)，同样保留原有设置。

没电脑、又不贴设置时，客户稿和报价出不了，要等本地核对。此时可整理资料、分析和写内部草稿；不能把口头读证说成已通过检查。

只有 AWAITING_SETTINGS_ECHO（候选已生成、等待设置回显）可用本次读证放行。DRIFT（来源已变）须先 render 重生成候选并按原流程核对。MANAGED_SETTINGS_OUTSIDE_CHANGED 是块外普通编辑的黄色提醒，原文已保留；主人授权 update 后采用当前内容为新基线，确认前客户稿仍受限。MANAGED_SETTINGS_FALLBACK 是标记或块内等核验异常；不能靠读证直接放行，按下方步骤解除登记后再走独立知识文件＋显式加载和读证。

### 托管异常时怎样解开

在安装后的实例根执行，以下以 MUSE.md 为例，换成实际登记的设置文件。

1. 先完整回读设置文件，核对报错原因和剩余内容。块完整时可经主人授权正常剥离；标记被删或块内手改导致 strip 也失败时，改走“仅解除登记”。无法完整回读仍停止，不能用截图代替。
2. 文件内已无外贸版标记时，主人明确同意后运行：

   ```bash
   python3 os/bin/managed_settings.py strip MUSE.md --authorize --abandon-record
   ```

   若还有标记或块内被手改，先让主人核对剩余文字、明确确认保留当前文件且仅解除登记，再加确认参数：

   ```bash
   python3 os/bin/managed_settings.py strip MUSE.md --authorize --abandon-record --confirm-remaining-markers
   ```

   两种方式都只把登记标为 abandoned，不删除标记、不改文件内容。确认参数不能代替主人的实际确认。剩余内容是否合适由主人核对；工具不自动修补或重接管。
3. 运行 `python3 os/bin/engine_setup.py status`。来源和候选仍一致时应回到 AWAITING_SETTINGS_ECHO，原来的设置回显不再算通过；若提示 DRIFT，先重建当前知识包、render 重生成候选并按原流程核对，不能跳过来源变化。
4. 每次开工显式读独立规矩文件、按 boot-checklist 提供本次有效读证，再运行 `python3 os/bin/engine_setup.py status --draft <本次草稿>`。只有本次读证通过才临时就绪；仍须跑客户稿完整出门检查。NO_RUN 无脚本草稿即使读证通过也显示“待本地复算”，须用 muse_gate.py verify 本地复算取得回执。

仅块外正常编辑不需要解除登记：完整回读后，由主人授权运行 `python3 os/bin/managed_settings.py update MUSE.md --authorize`，保留块外当前内容并设为新基线。黄色状态期间 status 与客户稿检查仍返回受限，不会按异常 FALLBACK 处理。


## 没有电脑：复制这段给 Muse

> 请打开我给你的外贸版仓库，先读 README 和 docs/MUSE-INSTALL.md，然后帮我做知识库适配。我没有电脑。你要做的是把外贸版和我原有的内容融合、补强，不准替换或删掉我原来的任何内容；冲突的地方列出来让我选。规矩：不准修改、删除或覆盖我 Muse 里现有的任何内容，包括 Soul、记忆、动态指令和已有文件；需要写设置的地方，把文字给我，我自己决定贴不贴、贴到哪里。只问我称呼、主营产品、主要市场三题，然后带我收纳资料、确认我的系统地图。原件只读不动，复制一份归类；任何一步会改到我现有内容，先停下来问我。系统装好和三段文字已生成分开报告，每次产卡或改配置给我可下载的私密资料包。

## 有电脑：复制这段给 Muse 与本地 AI

> 我有电脑，请先读 README 和 docs/MUSE-INSTALL.md，由本地 AI 只安装到一个新目录，本地为正本，Muse 当工作副本。只做知识库适配，不改我的已有文件夹、Soul、记忆、动态指令和已有文件；旧资料复制一份归类，原件不动。三段设置只给我全文，由我决定贴不贴、贴到哪里。帮我配对一个新建的私有仓或专用网盘文件夹，先验证一次交件、拉回、确认，再收资料；任何一步会改到现有内容，先停下来问我。分别报告系统是否装好、三段设置「已生成、待你决定是否贴」。

## 给 Muse 与本地 AI 执行的详细版

1. 先确认有没有电脑，已经说过不再问。无电脑仅必问称呼、主营产品、主要市场；`role` 默认「外贸业务」，`industry` 从本人主营产品概括，不能补猜市场或公司事实。生成私密 `answers.json`，明确填入以下键：

   ```json
   {
     "owner": "<本人称呼>",
     "main_products": "<本人主营产品>",
     "market": "<本人主要市场>",
     "target_markets": "<本人主要市场>",
     "role": "外贸业务",
     "industry": "<由本人主营产品概括>",
     "engines": "muse",
     "muse_role": "cloud-only",
     "muse_channel": "none",
     "muse_can_read_prices": "否",
     "schedules": "否",
     "automation_level": "L0+L2"
   }
   ```

   其余字段使用安装器安全默认，在后续上手对话再补。不得追问或写入价格数字、银行和客户联系方式。主营产品示例仅可用「蓝牙耳机（TWS 真无线耳机、头戴式耳机；虚构）」，不能当本人业务。
2. 用主人授权的 GitHub 连接器克隆模板到云电脑；在模板仓运行 `python3 install/setup.py --answers answers.json --target ~/trade-os`。只装到尚不存在的新目录，不往已有文件夹里补装。已有实例如要升级，先说明会更新哪些内容并取得明确同意，再用 `--upgrade`；不改仓库可见性。缺连接器、执行能力或仓库窗口时如实报告缺项，不假装安装。
3. **有电脑分支**：由本地引擎安装，`engines` 含实际本地引擎与 `muse`，`muse_role=local`；Muse 实例用 `cloud-copy`。两侧选择同一个新建的私有仓或专用网盘文件夹，`muse_channel=github` 或 `folder`，不可为 `none`。先发布镜像，Muse 交一份虚构的无敏感知识卡，本地 pull 入 pending，主人确认写决定，再 inbox accept 留回执；逐一回读交件、拉回、确认。走通前不收正式资料。此项只验证通道，不授予外发权限。
4. 在新实例根运行 `python3 os/bin/muse_setup.py render`，把 `os/muse/export/soul.md`、`memory.md`、`instructions.md` 三段候选全文及「新增项／与原有冲突项（建议保留原有）」清单交给主人。脚本没有自动写平台设置的路径。主人明说「帮我贴」后才先全文备份，按上文托管块约束操作；Muse 云端能力待验证，未能完整回读就停止写入，退回独立知识文件＋每次显式加载。老用户已贴设置可从**真实平台**逐段回读到私密回显目录，运行 `python3 os/bin/muse_setup.py status --echo-dir <回显目录>` 核对；禁止拿导出文件伪造回显，也不为凑 hash 覆盖旧内容。
5. 分别报告「系统装好」「三段设置已生成、待你决定是否贴」「当前会话的就绪检查结果」。不贴不是安装失败，也不是待办。只有主人选择贴且真实平台全文回读核对通过，才报「已写入并核对一致」；只能人工核对就保留脚本核对待完成。没有设置回显时，按下文开工帧提供本次加载的段落锚点或一次性抽查读证明；只有检查通过才替代本次设置回显项，其他检查不减。不通过就保持客户稿与报价受限。
6. 默认 `schedules=否`，不开定时。按 onboarding 技能开始收纳→四项档案→萃取思路→对到架构上；首次对话末尾保留真询盘并排对比。没有定时就由主人说「看周报」触发；以后开启须实测和任务回执。
7. 每步向 `os/memory/onboarding.md` 记录已完成步、下一步、产物路径；配置、卡片每次生成后交可下载私密资料包，至少含流程卡、配置、卡片、断点与来源索引。下载包不是完整实例备份；云端文件持久性待现场实测。断点丢失就用主人上次下载的包重建，读不到不冒充已恢复。
8. **配置变更→重导出→重传**：`trade/我的系统配置.md` 修改并 check 通过后，重新 build/export 知识库、上传到新建的知识库或独立版本位置，把新指纹作为候选交给主人；配了镜像还要重新发布并刷新。断点中记清尚待上传的步骤。未重传不能说 Muse 已采用新配置。
9. 无电脑同行以后有电脑，由邀请者另给安装包或远程协助，按下文 adopt 接管并核对双方原件。收回完成后云端只交件、不再作正本；体检报告正本位置和接管记录，仍须核对云端停写证据。

## 两地镜像与交件

`cloud-copy` 工作副本必须选择 `github` 或 `folder` 通道（不能选 `none`；`device` 仅用于本地设备配对补充直写，不替代两地镜像通道）。`cloud-only` 试用模式可暂用 `none`。安装实例后在实例根执行。`--remote owner/private-repo` 使用 GitHub API，凭证仅从 GITHUB_TOKEN 环境变量取，核对私有仓且归当前凭证主人；不执行 git。首次显式选择通道后，后续可省 remote；问答 none 时仍不启用桥。仓内只更新明确的 mirror.json，云端只新增 outbox/*.md（Muse 标 `source: muse`，Grok App 标 `source: grok`）。API 权限失败保留原件并报告。

```bash
python3 os/bin/muse_bridge.py publish --channel github --remote owner/private-repo
python3 os/bin/muse_bridge.py pull --channel github --remote owner/private-repo
python3 os/bin/muse_bridge.py status
# 网盘目录：本地与 Muse 均需能访问这一个目录
python3 os/bin/muse_bridge.py publish --channel folder --remote /path/to/private-sync
python3 os/bin/muse_bridge.py pull --channel folder --remote /path/to/private-sync
# 在 cloud-copy 实例干跑，列出将覆盖、新建、撤回的文件；不写工作副本
python3 os/bin/muse_bridge.py refresh --channel folder --remote /path/to/private-sync
# 主人核对清单并明确同意后执行；先备份到 os/state/backup/
python3 os/bin/muse_bridge.py refresh --channel folder --remote /path/to/private-sync --confirm-overwrite
```

mirror.json 包含允许导出的文件、逐文件 hash 与 marked_at；发布成功且回读相同后才推进本地 SYNC-STATUS。默认不导出 os/local、回答文件、凭证、导出设置、价目/成本/报价历史。价目默认只在本地；询盘包按文件名和路径拦截价目文件，不扫内容里的价格，报价按单独限定范围导出已批准价目，外置价目不跟随。老用户开过 muse_can_read_prices 不等于同意放进询盘包，不自动改其配置；用途分不开先告知风险让主人选，未选前不往询盘包放价目。这是规则层「不读取、不放入」，不是权限层「看不见」。手工把密钥混入业务资料时扫描会拒绝导出；扫描不能保证发现任意编码秘密，主人仍须选择合适资料。

询盘导出默认使用 inquiry 用途；主人明确需要独立报价资料包时，才加 `--purpose quote --include-prices`。例如在已配置的私密文件夹通道发布：

```bash
python3 os/bin/muse_bridge.py publish --channel folder --remote /path/to/private-sync --purpose quote --include-prices
```

询盘包为 mirror.json，报价包为 quote-mirror.json；两包即使放在同一 remote 目录，文件访问能力也没有隔离。报价包不能通过 refresh 写入询盘工作副本，独立报价会话只读取其明确限定的资料范围。

非默认业务部或接收方的镜像按 `mirrors/<接收方>/<业务部>/<用途>.json` 存放；主部 trade＋muse 仍沿用 mirror.json/quote-mirror.json。存在业务部登记表或指定非默认范围时，`refresh` 确认后仅新增独立资料快照并回读，不覆盖共享画像、错题本和业务原件；返回 `runtime_ready: false`，不推进开工门就绪状态。快照不是可运行实例，多部工具仍须在本地正本运行，不能把下载成功当成 Muse 已接通。

GitHub 模式的绝对目录参数仅为离线 transport 模拟测试，不表示远端已连接。实时 GitHub 与 Muse 设置/定时能力需要安装者现场验证，本包不预填验收结论。

六类 frontmatter：报告、学习记录、规则建议、知识卡、交付物、心跳；source 固定 muse，created_at 使用带时区的 ISO 时间。学习记录另有 owner_quote、scene，缺一拒收并记理由。pull 仅投递 pending，不合并正本。学习记录的原话真实性由本地复核，机器只检查结构。

```text
---
category: 学习记录
source: muse
created_at: <实际带时区时间>
owner_quote: <主人实际原话>
scene: <实际场景>
---
候选总结与证据，等主人确认。
```

## 设备配对与迁回本地

```bash
python3 os/bin/muse_bridge.py checkpoint
python3 os/bin/muse_bridge.py write --target trade/outputs/muse-drafts/draft.md --file /path/to/draft.md
python3 os/bin/muse_review.py
python3 os/bin/muse_bridge.py adopt --source /path/to/cloud-export
```

设备直写只允许 os/config/muse-directwrite-policy.json 明列的新增区域，硬上限为 pending 与 muse-drafts。先 checkpoint 备份，写后回读并登记日志；本地会话结束后运行 review 逐条核验，未登记、越界、覆盖或变造回滚到 os/state/backup 基线并记事故。政策不能放开内核、技能、主人资料。配对进程没有操作系统隔离时，脚本无法防止恶意删除备份与日志；应通过设备权限只开放允许目录，备份保存在本地。未审会话不能重建基线。

adopt 在本地目标运行，读取云端完整私密导出，先查冲突再复制回读；冲突不覆盖。接管后云端必须停止写正本并改为 cloud-copy，两地未完成这个交接前不双边作业。每周镜像导出只算工作备份，完整实例备份还须包含私有资料与升级账本；提醒不等于完成备份。

## 知识库配置

云端防偷懒采用「知识库单包 + 动态置顶指纹 + 段落锚点读证明 + 机检门 + 外签复算」闭环（完整规则见 `os/muse/anti-laziness.md`、`os/muse/kbpack/boot-checklist.md`、`os/muse/presentation-standard.md`；云端技能接线写法见模板仓 `engine/templates/muse-wiring-template.md`）：

1. **构建并导出知识库包**：在实例根目录运行：
   ```bash
   python3 os/bin/kbpack.py build && python3 os/bin/kbpack.py export --to <目录>
   ```
   导出单包 12 件套（`MUSE.md`、`MUSE-CORE.md`、`trade-rules.md`、`send-gate.md`、`compliance.md`、`self-improvement.md`、`anti-laziness.md`、`skills-index.md`、`errorbook.json`、`presentation-standard.md`、`boot-checklist.md`、`我的系统配置.md`）与 `manifest.json`（含段落锚点 sha 与包总 sha256 指纹），同时生成一次性抽查题 `challenges.json`（每题用后作废，供无脚本平台使用）。把导出目录里的文件完整上传到 Muse 或 Grok 知识库（只新增到独立版本位置，明确本次使用的版本；不覆盖或删除已有文件，平台不支持隔离版本就停下来问）。
2. **包指纹只作候选**：把「包版本 + 包指纹」及来源说明放入三段候选文字，交给主人决定是否添加到平台设置；默认在本次会话显式读取所选包与指纹，不自动改动态指令、Soul 或 Memory。发现旧记忆与本次资料冲突，列出差异请主人判断，不清理旧词条。
3. **每日或开工前 `kbpack status` 与漂移重建**：前提是当前设备或平台经实测具备定时任务与脚本执行能力，才可在定时任务里每日运行 `python3 os/bin/kbpack.py status`（配合 `muse_setup.py status` / `engine_setup.py status --engine grok`）。知识库包只按内容漂移（`DRIFT`）判断，不按生成时间 26 小时过期；镜像 `SYNC-STATUS.json` 缺 `marked_at` 或超过 26 小时视为过期。一旦返回 `DRIFT` 或状态为空，立即重新执行 `kbpack.py build && kbpack.py export --to <目录>` 在新版本位置上传知识库包、交付指纹候选，主人选择贴后才回显核对指纹；`customer` / `pi` / `report` 在缺包、状态为空、缺 `marked_at` 或指纹不符时一律判 FAIL。**平台不具备定时或脚本执行能力时，禁止宣称平台自动执行脚本回执，改由本地定时巡检 / 本地复算与人工确认替代。**

### 开工帧与读证明

不贴设置时先运行 `python3 os/bin/muse_gate.py start --type customer`，按返回的 BOOT 段落锚点实际读取文件并填写开工帧；缺设置回显时，抽样中至少包含一项 MUSE-CORE 红线。无脚本平台用同包 challenges.json 的一次性题目，不能自造证明。

把开工帧与草稿放在同一文件，可用 `python3 os/bin/engine_setup.py status --engine muse --draft <草稿路径>` 查看当次读证是否通过。返回 READY 仅对当前草稿的设置检查项有效，不会持久化为以后会话就绪，也不表示整份客户交付通过。仍需 muse_gate check；无脚本降级须经本地 verify 复算。完整回显通过的老用户继续原路径。

开工帧格式、段落锚点读证（有脚本时由 `gate start` 抽 3 个锚点；无脚本平台从 `challenges.json` 取 1 道未用抽查题，每题一次性、用后作废，跳过含 `|`/`｜`/`"`/`` ` ``、表格、代码块及少于 8 字的段）、技能正文 sha（以镜像或本地 `os/skills/<技能名>/SKILL.md` 为准）、降级处理（任何降级含 `态:降(无脚本)`、全角 `降（…）` 与技能降级对 `customer` / `pi` 在 `check` 一律 FAIL 不出回执，交付标「待本地复算」；只有纯无脚本降级经本地 `muse_gate.py verify --draft <草稿> --type <类型>` 复算通过才出回执）以及 ≥ 8 轮重锚（在有脚本并累计轮次的环境中生效；无脚本会话由本地复算或人工分拆新会话替代），一律以 `os/muse/kbpack/boot-checklist.md` 为唯一正本，本指南不另写第二套格式。

## 检查与训练

```bash
python3 os/bin/kbpack.py build
python3 os/bin/kbpack.py export --to /path/to/kb-upload
python3 os/bin/kbpack.py status
python3 os/bin/muse_setup.py render
python3 os/bin/muse_setup.py status --echo-dir /path/to/settings-echo
python3 os/bin/muse_setup.py train
python3 os/bin/engine_setup.py render --engine grok
python3 os/bin/engine_setup.py status --engine grok --echo-dir /path/to/grok-echo
python3 os/bin/engine_setup.py train --engine grok
python3 os/bin/muse_gate.py start --type customer
python3 os/bin/muse_gate.py check --type customer --draft /path/to/draft.md --run <运行号>
python3 os/bin/muse_gate.py verify --receipt /path/to/receipt.json --draft /path/to/draft.md
python3 os/bin/muse_gate.py selftest
python3 os/bin/muse_gate.py heartbeat
```

### Muse 训练与同步闭环（Grok App 同理；以实测平台能力为前提）

1. **主人纠正 → 本地新纠正卡**：主人在本地纠正后写入新纠正卡（`os/memory/feedback/`），本地经 `github` 或 `folder` 通道发布最新镜像（`python3 os/bin/cloud_bridge.py publish`）。
2. **生成训练包与新 Memory 条目**：在本地（或经实测具备脚本能力的云端环境）运行 `python3 os/bin/muse_setup.py train`（通用入口 `python3 os/bin/engine_setup.py train --engine muse`），按新增纠正卡与错题本生成训练包和新的 Memory 更新候选条目。
3. **漂移检测、重渲染与设置回显**：仅当平台经实测具备定时、脚本执行与设置回显能力时，才可由平台侧按计划执行检查；若平台不支持定时、脚本执行或自动读写设置（常见云端 App 均如此），**不得宣称平台会自动执行脚本回执或自动清理旧 Memory**——改由**本地定时或人工运行** `python3 os/bin/muse_setup.py status`（或 `python3 os/bin/engine_setup.py status --engine muse`），返回 `DRIFT` 时在本地 `render`、把新版 Soul、Memory、动态指令三段候选交给主人，默认不清理旧记忆、不重写设置；主人选择贴后，再导出至回显目录执行 `status --echo-dir <回显目录>` 核对 hash（由本地复算 / 人工确认替代）。
4. **心跳与草稿回交本地**：有脚本与定时回交能力时可将 `python3 os/bin/muse_gate.py heartbeat` 输出写入 `outbox/`；无脚本或无定时能力时，不伪造平台自动心跳回执，由主人导出/投递结果并**由本地复算与人工确认替代**。
5. **Grok App 同理**：使用 `python3 os/bin/engine_setup.py train/status/render --engine grok` 与 `python3 os/bin/engine_gate.py heartbeat --engine grok`，在平台不支持自动执行时同样由本地运行、只生成 Grok App 的人物设定、共享记忆与工作流/Routine 候选，主人选择贴后回显核对 hash，通过 `github` 或 `folder` 通道回交本地（`source: grok`）。

动态指令默认不超过 4000 字符，可用 render --limit 下调至 1000–4000；按实际账号限制现场确认，完整来源与 hash 保存在 manifest。DRIFT 仍须处理；未回显时须走当次开工规矩检查，未通过仍禁止客户稿。回显一致或读证通过均不代表平台以后每次都执行了规则。静态检测不判断语义真伪，独立人工审查不能省。

check 同时生成 outbox 交付证据包（正文、start 记录、回执）。本地 pull 后用 `python3 os/bin/muse_gate.py verify --packet <pending/payload.md>` 重算；无 start 或指纹不符仍 FAIL。云端与本地须来自同一业务配置与镜像；证据包不是平台身份签名，仍需独立核实。

规则／知识／学习建议入库前，主人确认写入主表一行：决定编号、owner-confirmed、scope:accept、交件 sha256；再运行 inbox.py accept 的 --decision 参数。脚本不产生主人确认。

## 收件门的客户联系方式边界

`inbox.py accept` 对所有交件目标执行同一道扫描门：禁止携带客户邮箱、电话、WhatsApp、微信等联系方式的线索表或客户研究卡经 inbox 收编。云端交件须先移除这些内容，只保留无联系方式的研究结论与来源定位，再扫描、确认；客户联系方式由主人在本地既有客户管理流程中维护，不为某个目标目录豁免扫描，也不改变发送闸与询盘不读价目规则。


融合规则、资料对照与价格用途边界见 [融合式接入](MERGE-FIRST.md)。

本地托管工具只维护实例根文件，管不到 ~/.claude 等其他位置；容量检查须由主人提供平台上限并传 --max-chars 或 --max-bytes，未传不检查上限。块外正常编辑可在完整备份后更新或剥离，当前块外内容保留并成为新基线。写后核验失败自动还原本次备份与旧登记，并明确报错；云端能力仍待验证。

## 多业务部与融合式接入一起用

先定业务部，再把同一组 `--unit <业务部代号> --purpose inquiry或quote --recipient <接收方代号>` 显式传给 kbpack、engine_setup、muse_bridge 和 muse_gate；运行号、开工读证、抽查题、导出和交付回执必须匹配同一组范围，不能拿 A 部就绪替 B 部、拿询盘包替报价包。总经办的设置和托管块仍只有一份；切业务部不会重写已有设置，默认零写入、异常退回独立文件的规矩照旧。

以下虚构 B 部已由本地 `unit add` 建好。生成知识包与状态查询只在本地执行；发布到远端仍须遵守现有授权和通道规则。

```bash
python3 os/bin/kbpack.py build --unit b --purpose inquiry --recipient muse
python3 os/bin/kbpack.py export --unit b --purpose inquiry --recipient muse --to /path/to/b-inquiry-upload
python3 os/bin/engine_setup.py status --unit b --purpose inquiry --recipient muse --draft /path/to/b-draft.md
```

B 部询盘包在 `os/muse/packs/muse/b/inquiry/`；同部报价另用 `quote`，不同接收方换代号。默认主部 trade＋inquiry＋muse 继续兼容 `os/muse/kbpack/`；主部 mirror.json/quote-mirror.json 保留，其他部镜像清单按 `mirrors/<接收方>/<业务部>/<用途>.json` 区分。按工具返回的实际路径加载，不能沿用其他部固定路径。独立报价发布还须明确 `--purpose quote --include-prices`，只放本部获批价目；任何部价目不进询盘包。纯云端无本地正本仍不支持新增业务部，先用产品线标签。

默认范围补题后可再次导出到原目录，前提是目录只含同范围本包已知文件；不同业务部、用途、接收方使用独立空目录。停用部所有业务工具拒绝运行，仅 `unit lookup` 提供客户最小查询。详见[业务部附录](UNITS.md)。
