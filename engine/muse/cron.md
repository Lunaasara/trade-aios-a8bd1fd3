# Muse 建议定时任务（读者：AI 与主人）

按主人时区创建，owner 为 Muse；工作副本（`cloud-copy`）同步通道必须选 `github` 或 `folder`（不能选 `none`）。没有平台权限则记未启用，不能假装已有任务。建完逐个回读名称、时间、动作、启用状态与任务 ID，回执交本地收件门。退役条件：主人停用或连续失败未修复。

| 节奏 | 动作 | 回执 |
|---|---|---|
| 每日早上 | morning_brief.py；muse_gate.py heartbeat；把 outbox 心跳交桥收件 | 早报、心跳路径与 hash |
| 每日定时（同步与训练检查） | 工作副本 `cloud_bridge.py refresh`（`github`/`folder` 通道）并运行 `muse_setup.py status`（或 `engine_setup.py status --engine muse`）；返回 `DRIFT` 时重新 `render`、重写 Soul/Memory/动态指令并回显核对 hash，状态随 `muse_gate.py heartbeat` 回交本地 | marked_at、设置 status、回显 hash、心跳路径 |
| 每周 | `muse_setup.py train`（或 `engine_setup.py train --engine muse`）生成训练包与新 Memory 更新候选条目；纠正题用 exam.py report 以 pending 记录作答，机器错题用 muse_gate.py selftest；结果随心跳交回；本地独立复核登记 exam.py | 训练包路径、自测结果与未核实项，不自报正式通过 |
| 每月 | grow.py monthly；错题本复盘，改进建议投递 | 原卡、候选建议、待主人确认 |
| Muse-only 每周 | 提醒主人导出完整私密实例备份；确认真实导出后登记回执 | 备份位置与回读结果；提醒不算备份 |

全部只读与起草，不外发客户消息。L2-only 不建立任何发送相关任务。出现积压或镜像过期，仅心跳与缺口提醒。关闭方式：在平台停用对应任务并回读状态。

## 自动训练闭环（Muse 与 Grok App 同理）
主人纠正 → 本地写入新纠正卡（`os/memory/feedback/`）并经 `github`/`folder` 通道发布镜像 → 运行 `muse_setup.py`（`engine_setup.py`）`train` 生成训练包与新 Memory 条目 → Muse 每日定时运行 `status`，检测到 `DRIFT` 时重新 `render`、重写 Soul/Memory/动态指令并回显核对 hash → 自测与状态随心跳（`muse_gate.py heartbeat` / `engine_gate.py heartbeat`）回交本地收件门，由本地复核。Grok App 同理（命令均加 `--engine grok`，在平台 Routine/工作流中执行，产物标 `source: grok`；无原生定时能力时标未启用）。

## 每周客户监控
每周按主人时区运行 watch.py plan，浏览器 AI 核官网、新品、社媒；社媒/X 默认交 Grok，缺席说明顶替。核原文后 watch.py record；不得凭信号直接发送或改策略。任务 ID、启用状态、执行回执交本地收件门；未建平台任务则标未启用。

## SDR 每日挖掘
每日按 ICP 搜客→背调→覆盖/触达双门→入册候选→审信队列草稿。仅只读与起草，不发送；listprospects/addprospect/updateprospect/queue 对应本地 registry 操作。云端经 bridge 投收件门，本地为正本；失败暂停该批并留缺口，未启用平台定时不称自动运行。
