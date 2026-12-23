这套模板让多家 AI 共用你的工作规矩，按业务部保存资料；日常工作从原有 AI 入口开始。

```text
入口：电脑 AI / Muse / 手机
  ↓ 总经办：规则・技能・工具・记忆・状态・收件门
  ↓ 业务部：公司档案・客户总表・开发项目・知识・成品・原件
  ↓ 五家座位：Claude / Codex / Gemini / Muse / Grok
```
[系统架构介绍版（给人看）](docs/系统架构-介绍版.html) · [完整架构全景（技术版）](docs/ARCHITECTURE.html) · [文字版](docs/ARCHITECTURE.md)

# Sharon AIOS · 外贸通用版

读者：两者。版本：`0.4.1-trade`。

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

安装包里的 `engine/` 存模板规则、技能、工具、通用知识；实例里的 `os/` 与 `trade/` 接收安装结果。默认不设个人舱，只有主业务部 trade/。可选多业务部已提供，在本地正本中使用；不开第二部就不生成登记表。

首次安装需要 Python 3.9+，只装到尚不存在的新目录，不动已有文件夹；任何一步会改到现有内容，先停下来问：

直接用作者发来的一行命令安装，不下载文件夹或压缩包，写法见下文「在 Muse 上装」。

默认配置 Claude、Codex、Gemini、Muse、Grok 五家，主人可取消不用的；Cursor 可选。Grok 分两种形态：命令行形态读 `AGENTS.md` 与 `.claude/skills`，App/bot 形态读 `GROKBOT.md` 与云端镜像。问答后生成流程卡：产品、市场、渠道、贸易术语、付款、样品、团队人数和成交阶段。未确认的商业字段不能当成承诺。定时任务默认关闭，只有 macOS 支持；启用会安装四个任务：每日 08:30 早报、每日 23:30 备份提醒、每周一 09:00 纠正复盘，以及每小时整点收集交件（只进待确认区），日志在 `os/state/`。备份提醒不会代做备份。

升级会更新已有系统内容，只有主人明确要求并核对影响后，才用下面这条升级命令（参数要放在 `||` 前面，别加在整行最后）：

```bash
s=$(curl -fsSL <作者发的链接>/raw/main/install.sh) && sh -c "$s" trade <链接里的 账号/仓库名> --upgrade --target ~/my-trade-os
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

不贴设置时，客户稿和报价仍需在本人电脑进行本地复算。可先整理资料、分析和写内部草稿；不能把口头读证说成已通过检查。

只有 AWAITING_SETTINGS_ECHO（候选已生成、等待设置回显）可用本次读证放行。DRIFT（来源已变）须先 render 重生成候选并按原流程核对；MANAGED_SETTINGS_FALLBACK（托管核验异常）不能靠读证放行，须主人先授权剥离托管块或恢复，自己核对语义并写清处理结果，再走独立知识文件＋显式加载和读证。

复制这一段给 Muse：

> 请帮我安装这套外贸系统：邀请者发给你的链接。先读 README 和 docs/MUSE-INSTALL.md，装到我电脑上的一个新文件夹，以后以这个文件夹为唯一正本。只做知识库适配：和我原有的内容融合、补强，不准修改、替换或删除我现有的设置、记忆和文件；资料只复制，不动原件；有冲突就列出来让我选。需要写进设置的文字先给我看，我来决定贴不贴。先只问三件事：怎么称呼、主营产品、主要市场。装好后，带我用一条真实询盘试一遍。打不开链接或哪一步做不了，就直接告诉我，不要假装装好了。

新安装一律放在你自己的电脑上，以本地文件夹为唯一正本。Muse 云电脑里的文件夹不是你的电脑。只有 Muse 也能装：打开 Mac 的「终端」，粘贴作者发来的那一行安装命令并回车，不需要下载文件夹或压缩包。只问称呼、主营产品、主要市场、平时用哪些 AI；默认装到 `~/my-trade-os`，已存在就停下，不覆盖。Muse 陪装时已知你用 Muse，不重复问引擎。完整步骤见 [Muse 安装说明](docs/MUSE-INSTALL.md)。

之后把交件放入实例根 `Muse交件/`，双击 `收件.command` 或 `收件.bat`，逐份选收、不收或稍后。可选 Mac 每小时自动收件只进待确认区，不自动入库。Codex 用户可说「收一下 Muse 的交件」「更新 Muse 的副本」。聊天记录不会自动回落。

命令格式：

```bash
s=$(curl -fsSL <作者发的链接>/raw/main/install.sh) && sh -c "$s" trade <链接里的 账号/仓库名> || echo "没有装成。上面没有中文说明时，就是链接打不开，请联系作者。"
```

Windows：打开 PowerShell，粘贴这一行（首版，尚未在真 Windows 上实测）。参数直接加在整行最后：

```powershell
& ([scriptblock]::Create((irm <作者发的链接>/raw/main/install.ps1))) <链接里的 账号/仓库名>
```

本地 AI 安装时把参数加在同一行命令里 `||` 的前面：`--answers <回答文件> --target ~/my-trade-os`；装完不留下载的源文件，不把它另存、打包或转发。安装需要 Python 3.9+，没有时请到 python.org 安装，工具不自动下载。链接只在约定时间开放。Windows 安装、同行 Muse 账号直接写电脑能力均未实测。零安装版仅供[先试试](docs/ZERO-INSTALL.md)，正式使用仍安装到本人电脑。

个人五段对应、停用技能与叫法写在 `trade/我的系统配置.md`，升级不碰；配置变更须重导出、重传。命令和来源格式见 [个人配置](docs/ADAPT.md)。

自维护命令：`python3 os/bin/health.py`、`python3 os/bin/health.py --fix`、`python3 os/bin/grow.py weekly`、`python3 os/bin/grow.py monthly`。安全修复只改可再生派生物；成长建议仍待主人确认。可选 `schedule.py enable growth` 与 `schedule.py enable prune`，不会随上述四个任务一起启用。

离线真实升级验收可运行 `python3 -B tests/verify_upgrade.py --baseline /path/to/offline-0.2-package`；不提供旧发布包时执行新装、布局迁移及个人文件升级保护检查，不冒充真实旧版升级。

## 新增业务部（0.4.0 已提供，可选）

日常照旧使用；确实有两条独立业务时再新增业务部，AI 写入前必须先弄清当前在做哪一部。

单部用户不用增加设置。新增、停用与修复让 AI 按[业务部技术附录](docs/UNITS.md)执行；停用部的业务工具全部拒绝运行，只能通过 `unit lookup` 查看客户最小信息。
