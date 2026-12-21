# 开始使用（读者：两者）

先让 AI 整理你的资料并核对一件真实工作，再逐步启用其他能力。

安装默认零写入：主人原有的 Soul、记忆、动态指令，以及本地已有的 AGENTS.md、CLAUDE.md、GEMINI.md 等设置，一个字都不写。三段设置只生成候选全文，附「新增项／与原有冲突项（建议保留原有）」清单，由主人决定是否采用。只有主人明说「帮我贴」，才先全文备份原设置，用带起止标记和版本号的「外贸版补充」托管块添加，块外原文一字不动；红线块目前包含整份 MUSE-CORE.md，单独成块、不压缩，装不下就不装，不删原文。核验分别检查块外原文不变、块内版本正确；标记丢失或重复、块内手改、无法完整回读（含截图未覆盖全文）时停止更新，退回独立知识文件＋每次显式加载。托管块工具仅支持本地文件；Muse 云端的标记保留、字数和完整回读待验证，不能把本地通过说成云端可用。

不贴设置也能读知识库、整理资料、分析客户、出方案和内部草稿；外贸版新增偏好不保证跨会话生效，主人原有记忆照常生效。每次开工显式加载规矩文件，复用 boot-checklist 的段落锚点和 challenges.json 抽查题，当场提供读证明；新增「开工规矩检查」只替代设置回显这一项，其他交付检查一项不减，老用户已通过的设置回显路径保留。不贴且读证明未通过时，客户稿与报价仍受限，不冒充 READY。一次通过不代表下一会话已加载，也不授予发送权限。

电脑安装只用新目录；旧资料复制一份归类，原件只读不动。

1. 用 Python 3.9+ 运行 `python3 install/setup.py --target ~/my-trade-os`。默认配置 Claude、Codex、Gemini、Muse、Grok 五家（主人可取消不用的；Cursor 可选；Grok 分命令行与 App/bot 两种形态：命令行读 `AGENTS.md` 与 `.claude/skills`，App/bot 读 `GROKBOT.md` 与云端镜像）。回答产品、市场、渠道、付款、样品和团队情况，定时默认不启用。
2. 打开实例，让 AI 读根目录前门与 `trade/流程卡.md`、`os/memory/profile.md`。缺项先按安全默认处理并提醒补；未确认的数字与付款条件不对客承诺。
3. 用 intake 的 `python3 os/bin/organize.py scan "<旧文件夹>"` 扫描旧文件夹。先看 CSV 建议，确认后标 `confirmed=yes`，再运行 `python3 os/bin/organize.py apply "<确认后的CSV>"`。默认复制一份归类，原件不动；只有主人明说要移动才用 `--move`。日志支持 `python3 os/bin/organize.py undo "<日志>"`。运行 `python3 os/bin/profile_extract.py` 产候选草稿，主人确认后才写正式公司档案。
4. 档案最低补产品、型号、起订量、交期区间。报价另核已批准有效价目；银行与主体不能从示例补。
5. 从一条询盘试用，ft-sales-router 分流。客户资料在 `trade/clients/`，开发项目从 `trade/campaigns/_template/` 复制。
6. 每天运行 `python3 os/bin/morning_brief.py` 与 `python3 os/bin/dashboard.py`。纠正用 `python3 os/bin/correction.py add --help` 查看必填参数后记录；用 `python3 os/bin/kb_lookup.py "<场景词>"` 回查，`python3 os/bin/exam.py list` 查看可回放题目。
7. 手机或网页 AI 结论先进 `os/inbox/pending/`，确认后 accept 并检查回执。没有回执不说入库。

需要定时且正在 macOS 本机：`python3 os/bin/schedule.py enable`；查看 `status`，停止用 `disable`。日志在 os/state/；电脑关机、休眠等情形不保证当刻执行。夜间任务只提醒备份。

扫描和资料抽取支持 PDF、XLSX、CSV、DOCX。PDF 优先用 pdftotext，未安装时用可选 pypdf；XLSX 需要可选 openpyxl。缺依赖会逐项提示未读类型及安装命令（`python3 -m pip install pypdf`、`python3 -m pip install openpyxl`），不会中断其余文件。DOCX 用标准库读取，无额外依赖；扫描版 PDF 需先做文字识别。

以上 os/bin 命令均在安装后的实例根目录运行；尖括号参数须替换成真实值。

## Muse 与自维护

Muse 安装见 [MUSE-INSTALL.md](MUSE-INSTALL.md)。本地唯一正本；没有电脑可云端试用，每周备份，有电脑后 adopt。每天看 `python3 os/bin/health.py` 与 `python3 os/bin/dashboard.py`；每周 `python3 os/bin/grow.py weekly` 只出成长建议；规则技能由主人确认后改。


融合规则、资料对照与价格用途边界见 [融合式接入](MERGE-FIRST.md)。

默认保留原有流程、开发信与跟进节奏；外贸版只给「你原来的＋建议补的一步＋理由」，点头才加。表达习惯按原有，业务规则让你选，安全限制只停相关越线动作、不改你的设置；冲突一次最多 5 条，其余按原有。

资料对照分文件别名、表格字段对应、筛选条件，语义不明确先确认；未映射列原样保留。归类副本有来源、读取时间、内容指纹，原件仍是你的正本，冲突不自动覆盖；变化提醒同步下一版提供。价目默认只在本地，询盘范围永不放价目，报价另用限定范围；这是规则层不读不放，不是权限层看不见。旧价目开关不自动沿用询盘包，也不自动修改；用途未选前询盘包拦截文件名或路径标为价目的文件；普通文件正文的价格不扫描。

## 新增业务部（0.4.0 已提供，可选）

日常照旧使用；确实有两条独立业务时再新增业务部，AI 写入前必须先弄清当前在做哪一部。

单部用户不用增加设置。新增、停用与修复让 AI 按[业务部技术附录](UNITS.md)执行；停用部的业务工具全部拒绝运行，只能通过 `unit lookup` 查看客户最小信息。
