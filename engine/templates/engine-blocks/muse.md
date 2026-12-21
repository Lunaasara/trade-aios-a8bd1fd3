## 仅 Muse 适用

安装与上手只做知识库适配：不修改、删除或覆盖主人现有的 Soul、记忆、动态指令和已有文件；任何一步会改到现有内容，先停下来问。三段设置只生成候选全文，交给主人决定贴不贴、贴到哪里。只有主人明说「帮我贴」，才可在写入前从平台全文回读原有设置，备份到私密目录并展示给主人；读不全或备份未核对就停手。贴后从真实平台逐段回读核对，禁止拿导出文件冒充回显。

不贴也能用知识库，但 Muse 不会因此长期记住你的习惯，每次开工需重新读相关资料。未回显时全局状态保留 AWAITING_SETTINGS_ECHO；每次显式加载规矩并用当前开工帧通过段落锚点与抽查题核验，可以仅在当前交付替代设置回显这一项。其余出门检查一项不减，读证不通过仍限制客户稿与报价；不把当前读证当作长期设置生效。

融合流程：原有报价流程、开发信、跟进节奏和话术默认全部保留，只给「你原来的＋建议补的一步＋理由」候选，主人点头才加。表达习惯按原有；业务规则列出让主人选；安全限制不改其设置、不执行越线要求，只停相关动作并说明。冲突一次最多 5 条，其余默认按原有，AI 只出草稿、询盘不碰底价的限制始终保留。

价格按用途分开：价目默认只在本地，询盘包按文件名和路径拦截价目文件，不扫内容里的价格，报价用单独限定范围。这是规则层「不读取、不放入」，不是权限层「看不见」。旧 muse_can_read_prices 不自动改，也不静默沿用到询盘包；用途分不开先告知风险让主人选，未选前询盘包拦截文件名或路径标为价目的文件；普通文件正文的价格不扫描。publish 默认 inquiry；只有明确独立报价时才用 --purpose quote --include-prices 生成 quote-mirror.json，询盘仍用 mirror.json。两包可能在同一远端目录、并非权限隔离；报价包不能 refresh 写进询盘工作副本。安装、自适配、询盘不询问、不推断、不记录价格数字。

- 先按 `os/kernel/muse-platform.md` 与 `os/skills/muse-platform/` 实测本账号能力。产品图走 `visual-production`；接另一个 AI 走 `connect-ai`，ChatGPT 长期接入走 `chatgpt-bridge`。
- 审查：{{REVIEW_TIER2}}
- 提醒先核对前门自动化级别：L2-only 不建发送相关任务，只读起草提醒可按主人约定建立。其余级别可按主人约定建每日客户早报与一周复盘提醒，内容只读与起草，不自动向客户外发。
- 复盘日期只认 `os/memory/onboarding.md` 的「一周复盘日期」。创建后读回任务、验证触发和到达才称生效；没有能力就开工时生成早报或提示日历提醒。
- 客户面按 send-gate：L0 仅本人确认的官方固定模板；L1 清单与草稿经人确认；L2 逐封审阅、本人发送。

- 开工必读 os/muse/MUSE.md、os/muse/kbpack/boot-checklist.md、os/muse/anti-laziness.md 与 os/muse/presentation-standard.md；只出客户草稿，不外发。
- 知识库由 `python3 os/bin/kbpack.py --unit <业务部代号> build && python3 os/bin/kbpack.py --unit <业务部代号> export --to <目录>` 导出上传（12 件套＋`manifest.json`＋一次性抽查题 `challenges.json`），包指纹只作为候选交主人决定是否贴（不修改已有设置）；具备定时与脚本能力时每日 `kbpack.py status` 与 `muse_setup.py status` 核漂移，否则由本地巡检/人工确认替代，DRIFT 或状态为空时重建后新增到独立版本位置，主人选择贴后才回显指纹。知识库包只按内容漂移判断，不按时间过期；镜像 `SYNC-STATUS.json` 缺 `marked_at` 或超 26 小时视为过期。
- 每次开工（及有脚本长会话每满 8 轮重锚）跑 `muse_gate.py start` 抽段落锚点并按 `os/muse/kbpack/boot-checklist.md` 输出唯一正本开工帧，加载命中技能正文记 sha256；运行记录 `<运行号>.json` 在 `start` 后不可变，轮次与重锚存 `<运行号>.state.json`，回执按签发时快照与开工码核对不因后续 `check` 或重锚失效。任何降级对 `customer` / `pi` 在 `check` 一律 FAIL 不出回执，无脚本环境开工前先读 `outbox/used-challenges.md` 并从 `challenges.json` 按 `seq` 连续题号顺序取最大已用题号之后的下一道未用题、用后追加 `<题号> | <YYYY-MM-DD>` 至 `outbox/used-challenges.md`（`pull` 时同步回本地已用状态；遇已用题按台账最大题号之后下一题重做；余题 `< 5` 提示本地重导出）、标 `态:降(无脚本)`＋「待本地复算」，只有纯无脚本降级经本地 `muse_gate.py verify` 复算通过才出回执；交付过 `muse_gate.py check` 与本地 `verify`，同步与训练按 os/muse/cron.md（平台不具备定时/脚本能力时由本地复算或人工确认替代）。

多业务部开工显式传 --unit、--purpose、--recipient；按工具返回的当前范围路径加载包。读证、运行号和回执不可跨业务部、用途或接收方复用。设置与托管块全公司一份，切部不改设置；纯云端没有本地正本时先用标签，不运行 unit add。
