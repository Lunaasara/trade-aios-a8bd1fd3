---
name: muse-platform
description: "Muse 安装、同步、设置渲染、回显核验、心跳训练和设备写回；连接器与定时任务能力现场验证。"
---

# Muse 平台落地（读者：AI）

先读 os/muse/MUSE.md、os/muse/MUSE-CORE.md 和 os/kernel/muse-platform.md。模板安装说明见 docs/MUSE-INSTALL.md；实例无需模板文档也能按以下入口执行。

1. 安装问答确认 engines、muse_channel、muse_can_read_prices、muse_role。默认不启桥、不读价目。
2. os/bin/muse_setup.py render；写三段设置，再回显运行 status --echo-dir。DRIFT 重渲染重写，不以复制导出文件冒充平台回读。
3. 本地 os/bin/muse_bridge.py publish；Muse 工作副本 refresh；交件放 outbox，本地 pull 校六类并收进 pending。投递不等于入库。
4. 每次任务 os/bin/muse_gate.py start、check；本地 verify。设备配对先 checkpoint、write 后本地 os/bin/muse_review.py。
5. 建建议任务按 os/muse/cron.md，现场回读任务 ID 与启用状态。L2-only 不建发送任务，全部只读与起草。
6. 每周 train、自测结果随 heartbeat 回交，独立复核后才计入正式成绩。没有电脑时每周提醒完整备份，有电脑后 adopt。

旧参考文件仅作平台呈现与连接器补充，不得扩大新开工卡边界。缺工具、设置权限或远端授权时如实降级，不报告已接通。
