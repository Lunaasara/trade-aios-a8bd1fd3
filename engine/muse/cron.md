# Muse 建议定时任务（读者：AI 与主人）

按主人时区创建，owner 为 Muse；没有平台权限则记未启用，不能假装已有任务。建完逐个回读名称、时间、动作、启用状态与任务 ID，回执交本地收件门。退役条件：主人停用或连续失败未修复。

| 节奏 | 动作 | 回执 |
|---|---|---|
| 每日早上 | morning_brief.py；muse_gate.py heartbeat；把 outbox 心跳交桥收件 | 早报、心跳路径与 hash |
| 每晚 | 工作副本 muse_bridge.py refresh；核镜像新鲜度；来源变化时 render 并重写设置回显 | marked_at、设置 status |
| 每周 | muse_setup.py train；纠正题用 exam.py report 以 pending 记录作答，机器错题用 muse_gate.py selftest；结果随心跳交回；本地独立复核登记 exam.py | 自测结果与未核实项，不自报正式通过 |
| 每月 | grow.py monthly；错题本复盘，改进建议投递 | 原卡、候选建议、待主人确认 |
| Muse-only 每周 | 提醒主人导出完整私密实例备份；确认真实导出后登记回执 | 备份位置与回读结果；提醒不算备份 |

全部只读与起草，不外发客户消息。L2-only 不建立任何发送相关任务。出现积压或镜像过期，仅心跳与缺口提醒。关闭方式：在平台停用对应任务并回读状态。
