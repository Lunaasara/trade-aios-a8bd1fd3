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

## 为什么这样设计

| 机制 | 第一性原理 | 对应专家 | 执行件文件 |
|---|---|---|---|
| 单一正本与指纹 | 一个事实只维护一个权威来源 | Google SRE 可观察性 | os/bin/sync_engines.py、os/bin/muse_setup.py |
| 已知错注入 | 反过来证明检测器确实能拦失败 | Munger 反向思考 | os/bin/muse_gate.py、os/muse/errorbook.json |
| 开工与透明卡 | 清单防漏，不能替代判断 | Atul Gawande 清单 | os/muse/MUSE-CORE.md、os/bin/muse_gate.py |
| 收件门与积压限制 | 反馈越慢，错误成本越高 | Gene Kim 三步法 | os/bin/muse_bridge.py、os/bin/inbox.py |
| 健康、自纠与成长 | 用实测反馈验证改进 | Deming PDCA | os/bin/health.py、os/bin/grow.py |
| 知识校验与月度修剪 | 摘要必须可追溯、可修订 | Karpathy 知识维护方法 | os/bin/kb_check.py、os/bin/grow.py |
| 事实锁与条件报价 | 价格来自价值与边界而非随口折扣 | Hermann Simon | os/bin/quote_calc.py、os/bin/pre_send_check.py |
| 客户分层与下一步 | 可重复流程先于规模 | Aaron Ross | os/bin/customer.py |
| 谈判前约束与替代方案 | 区分立场和利益 | Chris Voss、Roger Fisher | os/skills/ft-negotiation/SKILL.md |
| 送达与退订 | 真实接收意愿决定可持续触达 | Laura Atkins | os/bin/pre_send_check.py |
| 质量抽样与验厂 | 批次风险不能靠样品代表 | AQL 与验厂方法 | os/skills/ft-cert-quality/SKILL.md |
| 跨文化校准 | 不把自己的默认方式当普遍规则 | Erin Meyer | os/skills/ft-business-english/SKILL.md |

均为公开方法摘要，不杜撰原话，不表示专家本人参与或背书。
