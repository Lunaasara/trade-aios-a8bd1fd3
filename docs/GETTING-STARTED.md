# 开始使用（读者：两者）

1. 用 Python 3.9+ 运行 `python3 install/setup.py --target ~/my-trade-os`。默认 Claude＋Codex，可加 Gemini。回答产品、市场、渠道、付款、样品和团队情况，定时默认不启用。
2. 打开实例，让 AI 读根目录前门与 `trade/流程卡.md`、`os/memory/profile.md`。缺项先按安全默认处理并提醒补；未确认的数字与付款条件不对客承诺。
3. 用 intake 扫描旧文件夹。先看 CSV 建议，确认后标 `confirmed=yes` 才 apply。默认复制；日志支持 undo。运行 profile_extract 产候选草稿，主人确认后才写正式公司档案。
4. 档案最低补产品、型号、起订量、交期区间。报价另核已批准有效价目；银行与主体不能从示例补。
5. 从一条询盘试用，ft-sales-router 分流。客户资料在 `trade/clients/`，开发项目从 `trade/campaigns/_template/` 复制。
6. 每天运行 morning_brief 与 dashboard。纠正用 correction add 记录；kb_lookup 回查，exam 回放题检验。
7. 手机或网页 AI 结论先进 `os/inbox/pending/`，确认后 accept 并检查回执。没有回执不说入库。

需要定时且正在 macOS 本机：`python3 os/bin/schedule.py enable`；查看 `status`，停止用 `disable`。日志在 os/state/；电脑关机、休眠等情形不保证当刻执行。夜间任务只提醒备份。
