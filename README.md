这套模板让多家 AI 共用你的工作规矩，按业务部保存资料；日常工作从原有 AI 入口开始。

```text
入口：电脑 AI / Muse / 手机
  ↓ 总经办：规则・技能・工具・记忆・状态・收件门
  ↓ 业务部：公司档案・客户总表・开发项目・知识・成品・原件
  ↓ 五家座位：Claude / Codex / Gemini / Muse / Grok
```
[系统架构介绍版（给人看）](docs/系统架构-介绍版.html) · [完整架构全景（技术版）](docs/ARCHITECTURE.html) · [文字版](docs/ARCHITECTURE.md)

# Sharon AIOS · 外贸通用版

读者：两者。版本：`0.4.0-trade`。

> 作者：Sharon ｜ 版权所有 © 2026 Sharon ｜ 仅限获得作者分享的本人自用，禁止转售、用于售卖课程或二次分发，详见 [LICENSE](LICENSE)。

一套离线安装的外贸 AI 工作模板。一个总经办管理规则、记忆和工具，一个主业务部保存业务资料；默认配置 Claude、Codex、Gemini、Muse、Grok 五家（主人可取消不用的，Cursor 可选），共用同一份规则正本，其中 Grok 支持命令行与 App/bot 两种形态。安装不表示已登录平台、已接通邮箱或具备发送权限。

```text
实例/
├── AGENTS.md · CLAUDE.md · GEMINI.md · MUSE.md · GROKBOT.md
├── os/                 总经办
│   ├── kernel/         frontdoor.md 是唯一前门正本
│   ├── skills/         技能正本，五家引擎按各自入口链接、复制或镜像读取
│   ├── bin/ · tests/   工具与自检
│   ├── memory/         画像、纠正卡、承诺、回放记录
│   ├── state/          主表.md：主线、待办、决定一张表
│   ├── inbox/          pending/ 投递，receipts/ 收编回执
│   └── local/          本机私密覆盖
└── trade/              主业务部
    ├── company-profile/ · clients/
    ├── campaigns/      开发项目，含 _template/
    ├── knowledge/ · outputs/
    ├── 原始资料/
    └── 流程卡.md
```

安装包里的 `engine/` 存模板规则、技能、工具、通用知识；实例里的 `os/` 与 `trade/` 接收安装结果。默认不设个人舱，只有主业务部 trade/。可选多业务部已提供，仅面向有电脑、有本地正本的实例；不开第二部就不生成登记表。

首次安装需要 Python 3.9+，只装到尚不存在的新目录，不动已有文件夹；任何一步会改到现有内容，先停下来问：

```bash
python3 install/setup.py --target ~/my-trade-os
# 或用问答文件（示例均为虚构，使用前替换）：
python3 install/setup.py --answers examples/trade-answers.example.json --target ~/my-trade-os
```

默认配置 Claude、Codex、Gemini、Muse、Grok 五家，主人可取消不用的；Cursor 可选。Grok 分两种形态：命令行形态读 `AGENTS.md` 与 `.claude/skills`，App/bot 形态读 `GROKBOT.md` 与云端镜像。问答后生成流程卡：产品、市场、渠道、贸易术语、付款、样品、团队人数和成交阶段。未确认的商业字段不能当成承诺。定时任务默认关闭，只有 macOS 支持；启用会安装每日早报、备份提醒与每周纠正复盘三个 launchd 任务，日志在 `os/state/`。备份提醒不会代做备份。

升级会更新已有系统内容，只有主人明确要求并核对影响后才使用同一安装包：

```bash
python3 install/setup.py --target ~/my-trade-os --upgrade
```

0.1 实例自动把业务文件复制到新位置，旧位置保留，清单在 `os/state/migration-0.2.md`；旧位置以后仅作备份。自定义事实、技能和纠正卡保留；普通受管文件有本地改动时新版另存 `.new`。已有 AI 设置默认不重写；新规则作为独立文件显式加载。长期规则改法应放正本或覆盖层。

常用操作（在实例目录执行）：

```bash
python3 os/bin/organize.py scan "/path/to/old-folder"
python3 os/bin/organize.py apply "trade/原始资料/已确认建议.csv"
python3 os/bin/profile_extract.py
python3 os/bin/inbox.py add --source "<来源AI>" --text "<待核结论>"
python3 os/bin/inbox.py list
python3 os/bin/kb_lookup.py "询盘" --layer all --evidence -n 5
python3 os/bin/pi_make.py "order.json"
python3 os/bin/dashboard.py
python3 os/bin/exam.py list
python3 os/bin/sync_engines.py check
python3 os/bin/schedule.py status
```

复制归类清单先审阅，把确认行 `confirmed` 改为 `yes`；默认复制一份归类，原件不动；只有主人明说要移动才可用 `--move`。`undo <日志>` 不删除文件。资料抽取只产候选稿，不改正式公司档案。收件投递不等于入库，`accept <id> --to <目标路径>` 才复制到正本并留下回执。

PI 使用已批准且有效的价目行，匹配型号配置、币种、单价、数量档和术语地点，再独立计算金额。默认出 Markdown/CSV，有 openpyxl/reportlab 时附 XLSX/PDF；可选库缺失不阻断基础格式。所有客户材料仍是草稿，事实、主体、银行和发送由主人核验，发送规则见 `send-gate.md`。

挂件 `laifaxin-leadgen` 管批量获客、来发信操作与跟进计划，`b2b-platforms` 管平台背书；单客背调、单封文案与成交履约走 ft-*，总入口是 `ft-sales-router`。挂件更新只可改自己的两个目录，壳升级不覆盖其本地改动；来源、适配与未安装依赖见各目录 `VENDOR.md`。

维护验收：

```bash
python3 -B tests/selftest.py
python3 -B tests/check_refs.py
python3 -B tests/verify_upgrade.py
```

验收只使用 `./.tmp-test/` 的虚构实例，不运行 Git、不联网。操作说明见 [开始使用](docs/GETTING-STARTED.md)、[工具与技能](docs/SKILLS.md)、[架构](docs/ARCHITECTURE.md)、[升级与备份](docs/UPGRADE-AND-BACKUP.md)。

## 在 Muse 上装

默认把外贸版与你原来的资料、流程和话术融合补强，原有设置零写入；补充建议由你点头才加。给同行的三句话说明与完整边界见 [融合式接入](docs/MERGE-FIRST.md)。

不贴设置时，每次开工显式加载规矩并通过读证明，只替代设置回显检查；其他交付检查照常。检查未通过时客户稿与报价仍受限。Muse 云端托管块待验证。

没电脑、又不贴设置时，客户稿和报价出不了，要等本地核对。此时可整理资料、分析和写内部草稿；不能把口头读证说成已通过检查。

只有 AWAITING_SETTINGS_ECHO（候选已生成、等待设置回显）可用本次读证放行。DRIFT（来源已变）须先 render 重生成候选并按原流程核对；MANAGED_SETTINGS_FALLBACK（托管核验异常）不能靠读证放行，须主人先授权剥离托管块或恢复，自己核对语义并写清处理结果，再走独立知识文件＋显式加载和读证。

先选有没有电脑。仓库只在约定窗口开放，克隆失败找邀请者重开；没有 GitHub 账号走 [零安装版](docs/ZERO-INSTALL.md)。

**没有电脑**，复制给 Muse：

> 请打开我给你的外贸版仓库，先读 README 和 docs/MUSE-INSTALL.md，然后帮我做知识库适配。我没有电脑。你要做的是把外贸版和我原有的内容融合、补强，不准替换或删掉我原来的任何内容；冲突的地方列出来让我选。规矩：不准修改、删除或覆盖我 Muse 里现有的任何内容，包括 Soul、记忆、动态指令和已有文件；需要写设置的地方，把文字给我，我自己决定贴不贴、贴到哪里。只问我称呼、主营产品、主要市场三题，然后带我收纳资料、确认我的系统地图。原件只读不动，复制一份归类；任何一步会改到我现有内容，先停下来问我。系统装好和三段文字已生成分开报告，每次产卡或改配置给我可下载的私密资料包。

**有电脑**，复制给 Muse 与本地 AI：

> 我有电脑，请先读 README 和 docs/MUSE-INSTALL.md，由本地 AI 只安装到一个新目录，本地为正本，Muse 当工作副本。只做知识库适配，不改我的已有文件夹、Soul、记忆、动态指令和已有文件；旧资料复制一份归类，原件不动。三段设置只给我全文，由我决定贴不贴、贴到哪里。帮我配对一个新建的私有仓或专用网盘文件夹，先验证一次交件、拉回、确认，再收资料；任何一步会改到现有内容，先停下来问我。分别报告系统是否装好、三段设置「已生成、待你决定是否贴」。

无电脑默认：只用 Muse、云端暂为正本、不开回传、不给 Muse 读价目、不开定时、L0＋L2；角色为「外贸业务」，行业从主营产品概括。分别报告「系统装好」「三段设置已生成、待你决定是否贴」及当前会话是否通过就绪检查。不贴时新增偏好不保证跨会话生效，每次按需加载；原有记忆照常生效。主人明说「帮我贴」才进入全文备份与托管块流程；Muse 云端标记、容量及完整回读待验证，未通过就退回独立知识文件＋每次显式加载。禁止拿导出文件冒充平台回显。[给 Muse 执行的详细版](docs/MUSE-INSTALL.md) 包含配置、核对和迁回本地方法。

个人五段对应、停用技能与叫法写在 `trade/我的系统配置.md`，升级不碰；配置变更须重导出、重传。命令和来源格式见 [个人配置](docs/ADAPT.md)。

自维护命令：`python3 os/bin/health.py`、`python3 os/bin/health.py --fix`、`python3 os/bin/grow.py weekly`、`python3 os/bin/grow.py monthly`。安全修复只改可再生派生物；成长建议仍待主人确认。可选 `schedule.py enable growth` 与 `schedule.py enable prune`，不会随旧三个任务默认启用。

离线真实升级验收可运行 `python3 -B tests/verify_upgrade.py --baseline /path/to/offline-0.2-package`；不提供旧发布包时执行新装、布局迁移及个人文件升级保护检查，不冒充真实旧版升级。

## 新增业务部（0.4.0 已提供，可选）

日常照旧使用；确实有两条独立业务时再新增业务部，AI 写入前必须先弄清当前在做哪一部。

单部用户不用增加设置。新增、停用与修复让 AI 按[业务部技术附录](docs/UNITS.md)执行；停用部的业务工具全部拒绝运行，只能通过 `unit lookup` 查看客户最小信息。
