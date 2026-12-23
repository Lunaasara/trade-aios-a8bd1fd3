---
name: muse-platform
description: "Muse 安装、同步、设置渲染、回显核验、心跳训练和设备写回；连接器与定时任务能力现场验证。"
---

# Muse 平台落地（读者：AI）

安装默认零写入：主人原有的 Soul、记忆、动态指令，以及本地已有的 AGENTS.md、CLAUDE.md、GEMINI.md 等设置，一个字都不写。三段设置只生成候选全文，附「新增项／与原有冲突项（建议保留原有）」清单，由主人决定是否采用。只有主人明说「帮我贴」，才先全文备份原设置，用带起止标记和版本号的「外贸版补充」托管块添加，块外原文一字不动；红线块目前包含整份 MUSE-CORE.md，单独成块、不压缩，装不下就不装，不删原文。核验分别检查块外原文不变、块内版本正确；标记丢失或重复、块内手改、无法完整回读（含截图未覆盖全文）时停止更新，退回独立知识文件＋每次显式加载。托管块工具仅支持本地文件；Muse 云端的标记保留、字数和完整回读待验证，不能把本地通过说成云端可用。

不贴设置也能读知识库、整理资料、分析客户、出方案和内部草稿；外贸版新增偏好不保证跨会话生效，主人原有记忆照常生效。每次开工显式加载规矩文件，复用 boot-checklist 的段落锚点和 challenges.json 抽查题，当场提供读证明；新增「开工规矩检查」只替代设置回显这一项，其他交付检查一项不减，老用户已通过的设置回显路径保留。不贴且读证明未通过时，客户稿与报价仍受限，不冒充 READY。一次通过不代表下一会话已加载，也不授予发送权限。

电脑安装只用新目录；旧资料复制一份归类，原件只读不动。

先读 os/muse/MUSE.md、os/muse/MUSE-CORE.md 和 os/kernel/muse-platform.md。模板安装说明见 docs/MUSE-INSTALL.md；实例无需模板文档也能按以下入口执行。


## 融合规则：原来的全部保留

原有报价流程、开发信、跟进节奏和话术默认全部保留；只交「你原来的＋建议补的一步＋理由」候选，主人点头才加，不先评比优劣再决定是否保留。一次冲突清单最多 5 条，未列出的其余做法默认按原有；安全限制不能因未列入清单而省略。

- 表达习惯：按主人原有习惯。
- 业务规则：列出来让主人选，未选不改。
- 安全限制：AI 只出草稿、询盘不碰底价；不改主人设置、不执行越线要求，只停相关动作并说明，其余可继续。

安装、自适配、询盘不询问、不推断、不记录价格数字。价目默认只在本地；询盘包按文件名和路径拦截价目文件，不扫内容里的价格，报价使用单独限定范围。这是规则层「不读取、不放入」，不是权限层「看不见」。老用户已开 muse_can_read_prices 也不静默沿用到询盘包、不自动改配置；用途分不开时先告知风险让主人选，未选前不往询盘包放价目。

1. 安装问答确认 engines、muse_channel、muse_can_read_prices、muse_role。默认不启桥、不读价目。
2. os/bin/muse_setup.py render 只生成三段候选。分开报告「系统装好」与三段设置「已生成、待你决定是否贴」；主人选择贴且真实平台回读一致才说「已写入并核对一致」。DRIFT 只重渲染候选；获准贴后才运行 status --echo-dir，不以复制导出文件冒充平台回读。
3. 本地 os/bin/muse_bridge.py publish 默认 inquiry、生成 mirror.json；独立报价资料包须明确使用 --purpose quote --include-prices、生成 quote-mirror.json，两包目录不是权限隔离，报价包不得 refresh 入询盘副本；Muse 工作副本 refresh；交件放 outbox，本地 pull 校六类并收进 pending。投递不等于入库。
4. 每次任务 os/bin/muse_gate.py start、check；本地 verify。设备配对先 checkpoint、write 后本地 os/bin/muse_review.py。
5. 建建议任务按 os/muse/cron.md，现场回读任务 ID 与启用状态。L2-only 不建发送任务，全部只读与起草。
6. 每周 train、自测结果随 heartbeat 回交，独立复核后才计入正式成绩。本人电脑为正本并做完整备份；旧云端实例用 adopt 收回本地。

旧参考文件仅作平台呈现与连接器补充，不得扩大新开工卡边界。缺工具、设置权限或远端授权时如实降级，不报告已接通。

只有 AWAITING_SETTINGS_ECHO（候选已生成、等待设置回显）可用本次读证放行。DRIFT（来源已变）须先 render 重生成候选并按原流程核对；MANAGED_SETTINGS_FALLBACK（托管核验异常）不能靠读证放行，须主人先授权剥离托管块或恢复，自己核对语义并写清处理结果，再走独立知识文件＋显式加载和读证。

## 多业务部与融合式接入一起用

先定业务部，再把同一组 `--unit <业务部代号> --purpose inquiry或quote --recipient <接收方代号>` 显式传给 kbpack、engine_setup、muse_bridge 和 muse_gate；运行号、开工读证、抽查题、导出和交付回执必须匹配同一组范围，不能拿 A 部就绪替 B 部、拿询盘包替报价包。总经办的设置和托管块仍只有一份；切业务部不会重写已有设置，默认零写入、异常退回独立文件的规矩照旧。

以下虚构 B 部已由本地 `unit add` 建好。生成知识包与状态查询只在本地执行；发布到远端仍须遵守现有授权和通道规则。

```bash
python3 os/bin/kbpack.py build --unit b --purpose inquiry --recipient muse
python3 os/bin/kbpack.py export --unit b --purpose inquiry --recipient muse --to /path/to/b-inquiry-upload
python3 os/bin/engine_setup.py status --unit b --purpose inquiry --recipient muse --draft /path/to/b-draft.md
```

B 部询盘包在 `os/muse/packs/muse/b/inquiry/`；同部报价另用 `quote`，不同接收方换代号。默认主部 trade＋inquiry＋muse 继续兼容 `os/muse/kbpack/`；主部 mirror.json/quote-mirror.json 保留，其他部镜像清单按 `mirrors/<接收方>/<业务部>/<用途>.json` 区分。按工具返回的实际路径加载，不能沿用其他部固定路径。独立报价发布还须明确 `--purpose quote --include-prices`，只放本部获批价目；任何部价目不进询盘包。纯云端无本地正本仍不支持新增业务部，先用产品线标签。

客户结论、草稿、主人当场纠正必须当场成文件交件：可直写本人电脑时只新增到实例根 `Muse交件/`，否则走通道 outbox；都做不到就提供下载文件让本人拖入。写后回读；聊天记录不会自动回落，写进聊天不等于已回落本地。collect 只进待确认区，本人确认且有 accept 回执才算入库；学习记录缺原话标候选，不冒充主人逐字原话。
