## 仅 Muse 适用
- 先按 `os/kernel/muse-platform.md` 与 `os/skills/muse-platform/` 实测本账号能力。产品图走 `visual-production`；接另一个 AI 走 `connect-ai`，ChatGPT 长期接入走 `chatgpt-bridge`。
- 审查：{{REVIEW_TIER2}}
- 提醒先核对前门自动化级别：L2-only 不建发送相关任务，只读起草提醒可按主人约定建立。其余级别可按主人约定建每日客户早报与一周复盘提醒，内容只读与起草，不自动向客户外发。
- 复盘日期只认 `os/memory/onboarding.md` 的「一周复盘日期」。创建后读回任务、验证触发和到达才称生效；没有能力就开工时生成早报或提示日历提醒。
- 客户面按 send-gate：L0 仅本人确认的官方固定模板；L1 清单与草稿经人确认；L2 逐封审阅、本人发送。

- 开工必读 os/muse/MUSE.md、os/muse/kbpack/boot-checklist.md、os/muse/anti-laziness.md 与 os/muse/presentation-standard.md；只出客户草稿，不外发。
- 知识库由 `python3 os/bin/kbpack.py build && python3 os/bin/kbpack.py export --to <目录>` 导出上传（11 件套＋`manifest.json`＋一次性抽查题 `challenges.json`），动态指令置顶写包指纹；具备定时与脚本能力时每日 `kbpack.py status` 与 `muse_setup.py status` 核漂移，否则由本地巡检/人工确认替代，DRIFT 或状态为空时重建重传并回显指纹。知识库包只按内容漂移判断，不按时间过期；镜像 `SYNC-STATUS.json` 缺 `marked_at` 或超 26 小时视为过期。
- 每次开工（及有脚本长会话每满 8 轮重锚）跑 `muse_gate.py start` 抽段落锚点并按 `os/muse/kbpack/boot-checklist.md` 输出唯一正本开工帧，加载命中技能正文记 sha256；运行记录 `<运行号>.json` 在 `start` 后不可变，轮次与重锚存 `<运行号>.state.json`，回执按签发时快照与开工码核对不因后续 `check` 或重锚失效。任何降级对 `customer` / `pi` 在 `check` 一律 FAIL 不出回执，无脚本环境开工前先读 `outbox/used-challenges.md` 并从 `challenges.json` 按 `seq` 连续题号顺序取最大已用题号之后的下一道未用题、用后追加 `<题号> | <YYYY-MM-DD>` 至 `outbox/used-challenges.md`（`pull` 时同步回本地已用状态；遇已用题按台账最大题号之后下一题重做；余题 `< 5` 提示本地重导出）、标 `态:降(无脚本)`＋「待本地复算」，只有纯无脚本降级经本地 `muse_gate.py verify` 复算通过才出回执；交付过 `muse_gate.py check` 与本地 `verify`，同步与训练按 os/muse/cron.md（平台不具备定时/脚本能力时由本地复算或人工确认替代）。
