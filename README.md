```text
入口：电脑 AI / Muse / 手机
  ↓ 控制塔：规则・技能・工具・记忆・状态・收件门
  ↓ 外贸舱：公司档案・客户总表・开发项目・知识・成品・原件
  ↓ 五家座位：Claude / Codex / Gemini / Muse / Grok
```
[系统架构介绍版（给人看）](docs/系统架构-介绍版.html) · [完整架构全景（技术版）](docs/ARCHITECTURE.html) · [文字版](docs/ARCHITECTURE.md)

# Sharon AIOS · 外贸通用版

读者：两者。版本：`0.3.0-trade`。

一套离线安装的外贸 AI 工作模板。一个控制塔管理规则、记忆和工具，一个外贸舱保存业务资料；默认配置 Claude、Codex、Gemini、Muse、Grok 五家（主人可取消不用的，Cursor 可选），共用同一份规则正本，其中 Grok 支持命令行与 App/bot 两种形态。安装不表示已登录平台、已接通邮箱或具备发送权限。

```text
实例/
├── AGENTS.md · CLAUDE.md · GEMINI.md · MUSE.md · GROKBOT.md
├── os/                 控制塔
│   ├── kernel/         frontdoor.md 是唯一前门正本
│   ├── skills/         技能正本，五家引擎按各自入口链接、复制或镜像读取
│   ├── bin/ · tests/   工具与自检
│   ├── memory/         画像、纠正卡、承诺、回放记录
│   ├── state/          主表.md：主线、待办、决定一张表
│   ├── inbox/          pending/ 投递，receipts/ 收编回执
│   └── local/          本机私密覆盖
└── trade/              外贸舱
    ├── company-profile/ · clients/
    ├── campaigns/      开发项目，含 _template/
    ├── knowledge/ · outputs/
    ├── 原始资料/
    └── 流程卡.md
```

安装包里的 `engine/` 存模板规则、技能、工具、通用知识；实例里的 `os/` 与 `trade/` 接收安装结果。不设个人舱、不再生成多部门。

首次安装需要 Python 3.9+：

```bash
python3 install/setup.py --target ~/my-trade-os
# 或用问答文件（示例均为虚构，使用前替换）：
python3 install/setup.py --answers examples/trade-answers.example.json --target ~/my-trade-os
```

默认配置 Claude、Codex、Gemini、Muse、Grok 五家，主人可取消不用的；Cursor 可选。Grok 分两种形态：命令行形态读 `AGENTS.md` 与 `.claude/skills`，App/bot 形态读 `GROKBOT.md` 与云端镜像。问答后生成流程卡：产品、市场、渠道、贸易术语、付款、样品、团队人数和成交阶段。未确认的商业字段不能当成承诺。定时任务默认关闭，只有 macOS 支持；启用会安装每日早报、备份提醒与每周纠正复盘三个 launchd 任务，日志在 `os/state/`。备份提醒不会代做备份。

升级使用同一安装包：

```bash
python3 install/setup.py --target ~/my-trade-os --upgrade
```

0.1 实例自动把业务文件复制到新位置，旧位置保留，清单在 `os/state/migration-0.2.md`；旧位置以后仅作备份。自定义事实、技能和纠正卡保留；普通受管文件有本地改动时新版另存 `.new`。前门衍生入口重生成前保全旧版；长期规则改法应放正本或覆盖层。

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

归位清单先审阅，把确认行 `confirmed` 改为 `yes`；默认复制，显式 `--move` 才移动。`undo <日志>` 不删除文件。资料抽取只产候选稿，不改正式公司档案。收件投递不等于入库，`accept <id> --to <目标路径>` 才复制到正本并留下回执。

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

本地为唯一正本，Muse 为工作副本；没有电脑可使用「试用模式：云端暂为正本」。复制下面这段给 Muse：

> 用 GitHub 连接器克隆我提供的本仓到云电脑，按安装问答生成 answers.json，engines 含 muse；运行 `python3 install/setup.py --answers answers.json --target ~/trade-os`。已有电脑选 `muse_role: cloud-copy`（同步通道 `muse_channel` 必须选 `github` 或 `folder`），否则 `cloud-only`（试用模式可先选 `none`）；`muse_can_read_prices` 默认否。在实例运行 `python3 os/bin/muse_setup.py render`，把生成的 Soul、Memory、动态指令三段全文写进设置，再从设置回显到同名三文件，运行 `python3 os/bin/muse_setup.py status --echo-dir <回显目录>` 核对 hash。按 os/muse/cron.md 建我确认的建议任务并回读任务 ID；缺能力如实报告。完成后跟我说「开始上手」。

给本地引擎（Claude Code / Codex / Gemini / Grok 命令行）：

> 在本仓运行 `python3 install/setup.py --answers answers.json --target ~/trade-os`，问答填写我的真实情况，engines 含本地引擎与 muse，muse_role 为 local。按 docs/MUSE-INSTALL.md 建私有镜像与收件通道，先验证再带我「开始上手」。

完整步骤、三种桥通道、设备回滚、Muse-only 接管与离线模拟边界见 [Muse 安装指南](docs/MUSE-INSTALL.md)。

自维护命令：`python3 os/bin/health.py`、`python3 os/bin/health.py --fix`、`python3 os/bin/grow.py weekly`、`python3 os/bin/grow.py monthly`。安全修复只改可再生派生物；成长建议仍待主人确认。可选 `schedule.py enable growth` 与 `schedule.py enable prune`，不会随旧三个任务默认启用。

离线真实升级验收可运行 `python3 -B tests/verify_upgrade.py --baseline /path/to/offline-0.2-package`；不提供旧发布包时只执行新装与布局迁移检查，不冒充真实旧版升级。
