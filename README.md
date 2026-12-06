# Sharon AI Sales OS · 外贸版

读者：两者。维护者：Sharon。版本：`0.2.0-trade`。

一套离线安装的外贸 AI 工作模板。一个控制塔管理规则、记忆和工具，一个外贸舱保存业务资料；Claude、Codex 与可选 Gemini 共用同一份规则正本。安装不表示已登录平台、已接通邮箱或具备发送权限。

```text
实例/
├── AGENTS.md · CLAUDE.md · GEMINI.md
├── os/                 控制塔
│   ├── kernel/         frontdoor.md 是唯一前门正本
│   ├── skills/         技能正本，三引擎链接或复制读取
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

默认引擎为 claude＋codex，可选 gemini。问答后生成流程卡：产品、市场、渠道、贸易术语、付款、样品、团队人数和成交阶段。未确认的商业字段不能当成承诺。定时任务默认关闭，只有 macOS 支持；启用会安装每日早报、备份提醒与每周纠正复盘三个 launchd 任务，日志在 `os/state/`。备份提醒不会代做备份。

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

本仓暂不附许可证，使用条款由维护方另定。
