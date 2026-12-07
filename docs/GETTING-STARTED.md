# 开始使用（读者：两者）

1. 用 Python 3.9+ 运行 `python3 install/setup.py --target ~/my-trade-os`。默认配置 Claude、Codex、Gemini、Muse、Grok 五家（主人可取消不用的；Cursor 可选；Grok 分命令行与 App/bot 两种形态：命令行读 `AGENTS.md` 与 `.claude/skills`，App/bot 读 `GROKBOT.md` 与云端镜像）。回答产品、市场、渠道、付款、样品和团队情况，定时默认不启用。
2. 打开实例，让 AI 读根目录前门与 `trade/流程卡.md`、`os/memory/profile.md`。缺项先按安全默认处理并提醒补；未确认的数字与付款条件不对客承诺。
3. 用 intake 的 `python3 os/bin/organize.py scan "<旧文件夹>"` 扫描旧文件夹。先看 CSV 建议，确认后标 `confirmed=yes`，再运行 `python3 os/bin/organize.py apply "<确认后的CSV>"`。默认复制；日志支持 `python3 os/bin/organize.py undo "<日志>"`。运行 `python3 os/bin/profile_extract.py` 产候选草稿，主人确认后才写正式公司档案。
4. 档案最低补产品、型号、起订量、交期区间。报价另核已批准有效价目；银行与主体不能从示例补。
5. 从一条询盘试用，ft-sales-router 分流。客户资料在 `trade/clients/`，开发项目从 `trade/campaigns/_template/` 复制。
6. 每天运行 `python3 os/bin/morning_brief.py` 与 `python3 os/bin/dashboard.py`。纠正用 `python3 os/bin/correction.py add --help` 查看必填参数后记录；用 `python3 os/bin/kb_lookup.py "<场景词>"` 回查，`python3 os/bin/exam.py list` 查看可回放题目。
7. 手机或网页 AI 结论先进 `os/inbox/pending/`，确认后 accept 并检查回执。没有回执不说入库。

需要定时且正在 macOS 本机：`python3 os/bin/schedule.py enable`；查看 `status`，停止用 `disable`。日志在 os/state/；电脑关机、休眠等情形不保证当刻执行。夜间任务只提醒备份。

扫描和资料抽取支持 PDF、XLSX、CSV、DOCX。PDF 优先用 pdftotext，未安装时用可选 pypdf；XLSX 需要可选 openpyxl。缺依赖会逐项提示未读类型及安装命令（`python3 -m pip install pypdf`、`python3 -m pip install openpyxl`），不会中断其余文件。DOCX 用标准库读取，无额外依赖；扫描版 PDF 需先做文字识别。

以上 os/bin 命令均在安装后的实例根目录运行；尖括号参数须替换成真实值。

## Muse 与自维护

Muse 安装见 [MUSE-INSTALL.md](MUSE-INSTALL.md)。本地唯一正本；没有电脑可云端试用，每周备份，有电脑后 adopt。每天看 `python3 os/bin/health.py` 与 `python3 os/bin/dashboard.py`；每周 `python3 os/bin/grow.py weekly` 只出成长建议；规则技能由主人确认后改。
