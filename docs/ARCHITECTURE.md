# v0.2 架构（读者：两者）

```mermaid
flowchart LR
 E[引擎 Claude / Codex / Gemini] --> F[生成入口 AGENTS / CLAUDE / GEMINI]
 O[控制塔 os/] --> F
 O --> T[外贸舱 trade/]
 T --> O
```

- 控制塔：`os/kernel/`、`os/skills/`、`os/bin/`、`os/memory/`、`os/state/`、`os/inbox/`、`os/tests/`、`os/local/`。主线、待办与决定只维护 `os/state/主表.md`。
- 外贸舱：`trade/company-profile/`、`trade/clients/`、`trade/campaigns/`、`trade/knowledge/`、`trade/outputs/`、`trade/原始资料/`、`trade/流程卡.md`。业务不再分散到多部门目录。
- 安装包引擎：`engine/kernel/`、`engine/skills/`、`engine/bin/`、`engine/knowledge/`、`engine/templates/`。这是可分发模板，不是某个实例的实时资料。

`os/kernel/frontdoor.md` 是规则唯一正本。`sync_engines.py generate` 生成 AGENTS 与 GEMINI 的逐字共享块；CLAUDE 通过 `@AGENTS.md` 导入共享块并附 Claude 专属块。专属块在 `os/kernel/engine-blocks.json` 登记。check 对生成内容做完整匹配，并核验技能源和三个读取位置的 SHA-256 指纹；漂移非零退出。

`skills --mode symlink` 为默认，也支持 `--mode copy`。复制模式不覆盖引擎副本中未归并的本地改动；升级沿用已登记模式。前门入口是衍生产物，生成前保全不同的旧入口；长期规则应改正本或覆盖层。

收件门 `add` 只保存来源、时间与候选；`accept` 复制并核验后留下回执，才算入库。`reject` 保留原始投递与理由。归位工具的 CSV 必须确认，默认复制，不删除原文件；操作和撤销均有日志。

价目源由 `os/answers.json` 的 price_file 指定，默认 `trade/company-profile/price-tiers.md`。外部价目可以配置，安装与升级不写入外部价目。PI 与发送检查共享同行价格匹配，PI 另外核验当单数量、配置、术语地点、有效期，金额用十进制定点数独立计算。

挂件区只有 `laifaxin-leadgen` 和 `b2b-platforms`；共同规范存 `_vendor-shared/`，兼容链接 `shared/` 保持原引用可读。挂件的发送规定服从 send-gate；第三方提到的其他工具并未因此自动安装。
