# 开始使用（读者：两者）

1. 在 Mac 的「终端」或 Windows 的 PowerShell 粘贴作者发来的一行安装命令（两边命令不同；Windows 首版尚未实测）；只需回答称呼、主营产品、主要市场、常用 AI。需要 Python 3.9+，未安装时按提示到 python.org 安装。
2. 装好后，把 Muse 给的文件拖进新文件夹里的 `Muse交件/`，双击 `收件.command` 或 `收件.bat`。逐份选 1 收、2 不收、3 稍后；选类别直接回车按报告，目标路径直接回车采用建议。
3. 把这句话发给你常用的 AI：「请读这个文件夹里的 README.md，带我开始上手，并用一条真实询盘试一遍。」

Mac 被拦时，到「系统设置→隐私与安全性」点「仍要打开」；或在终端输入 `sh `（末尾一个空格），把入口文件拖进去后回车。

安装中断后，再粘贴一次同一行命令即可续装，主人已有文件保留；已装好会显示目录和打开方法。之后再让 AI 整理资料并核对一件真实工作。

安装默认零写入：主人原有的 Soul、记忆、动态指令，以及本地已有的 AGENTS.md、CLAUDE.md、GEMINI.md 等设置，一个字都不写。三段设置只生成候选全文，附「新增项／与原有冲突项（建议保留原有）」清单，由主人决定是否采用。只有主人明说「帮我贴」，才先全文备份原设置，用带起止标记和版本号的「外贸版补充」托管块添加，块外原文一字不动；红线块目前包含整份 MUSE-CORE.md，单独成块、不压缩，装不下就不装，不删原文。核验分别检查块外原文不变、块内版本正确；标记丢失或重复、块内手改、无法完整回读（含截图未覆盖全文）时停止更新，退回独立知识文件＋每次显式加载。托管块工具仅支持本地文件；Muse 云端的标记保留、字数和完整回读待验证，不能把本地通过说成云端可用。

不贴设置也能读知识库、整理资料、分析客户、出方案和内部草稿；外贸版新增偏好不保证跨会话生效，主人原有记忆照常生效。每次开工显式加载规矩文件，复用 boot-checklist 的段落锚点和 challenges.json 抽查题，当场提供读证明；新增「开工规矩检查」只替代设置回显这一项，其他交付检查一项不减，老用户已通过的设置回显路径保留。不贴且读证明未通过时，客户稿与报价仍受限，不冒充 READY。一次通过不代表下一会话已加载，也不授予发送权限。

电脑安装只用新目录；旧资料复制一份归类，原件只读不动。

以下是交给 AI 的详细操作参考。

1. 电脑有 Python 3.9+，用作者发来的一行命令安装到 `~/my-trade-os`。默认配置 Claude、Codex、Gemini、Muse、Grok 五家（主人可取消不用的；Cursor 可选；Grok 分命令行与 App/bot 两种形态：命令行读 `AGENTS.md` 与 `.claude/skills`，App/bot 读 `GROKBOT.md` 与云端镜像）。回答产品、市场、渠道、付款、样品和团队情况，定时默认不启用。
2. 打开实例，让 AI 读根目录前门与 `trade/流程卡.md`、`os/memory/profile.md`。缺项先按安全默认处理并提醒补；未确认的数字与付款条件不对客承诺。
3. 用 intake 的 `python3 os/bin/organize.py scan "<旧文件夹>"` 扫描旧文件夹。先看 CSV 建议，确认后标 `confirmed=yes`，再运行 `python3 os/bin/organize.py apply "<确认后的CSV>"`。默认复制一份归类，原件不动；只有主人明说要移动才用 `--move`。日志支持 `python3 os/bin/organize.py undo "<日志>"`。运行 `python3 os/bin/profile_extract.py` 产候选草稿，主人确认后才写正式公司档案。
4. 档案最低补产品、型号、起订量、交期区间。报价另核已批准有效价目；银行与主体不能从示例补。
5. 从一条询盘试用，ft-sales-router 分流。客户资料在 `trade/clients/`，开发项目从 `trade/campaigns/_template/` 复制。
6. 每天运行 `python3 os/bin/morning_brief.py` 与 `python3 os/bin/dashboard.py`。纠正用 `python3 os/bin/correction.py add --help` 查看必填参数后记录；用 `python3 os/bin/kb_lookup.py "<场景词>"` 回查，`python3 os/bin/exam.py list` 查看可回放题目。
7. 手机或网页 AI 结论先进 `os/inbox/pending/`，确认后 accept 并检查回执。没有回执不说入库。

需要定时且正在 macOS 本机：`python3 os/bin/schedule.py enable`；查看 `status`，停止用 `disable`。默认启用四项：每日 08:30 早报、每日 23:30 备份提醒、每周一 09:00 纠正复盘、每小时整点收集交件（只进待确认区）。reconcile、growth、prune 须各自单独启用。日志在 os/state/；电脑关机、休眠等情形不保证当刻执行。夜间任务只提醒备份。

扫描和资料抽取支持 PDF、XLSX、CSV、DOCX。PDF 优先用 pdftotext，未安装时用可选 pypdf；XLSX 需要可选 openpyxl。缺依赖会逐项提示未读类型及安装命令（`python3 -m pip install pypdf`、`python3 -m pip install openpyxl`），不会中断其余文件。DOCX 用标准库读取，无额外依赖；扫描版 PDF 需先做文字识别。

以上 os/bin 命令均在安装后的实例根目录运行；尖括号参数须替换成真实值。

## Muse 与自维护

Muse 安装见 [MUSE-INSTALL.md](MUSE-INSTALL.md)。新安装以本人电脑为唯一正本；旧云端实例可用 adopt 收回本地，升级保留原身份。每天看 `python3 os/bin/health.py` 与 `python3 os/bin/dashboard.py`；每周 `python3 os/bin/grow.py weekly` 只出成长建议；规则技能由主人确认后改。


融合规则、资料对照与价格用途边界见 [融合式接入](MERGE-FIRST.md)。

默认保留原有流程、开发信与跟进节奏；外贸版只给「你原来的＋建议补的一步＋理由」，点头才加。表达习惯按原有，业务规则让你选，安全限制只停相关越线动作、不改你的设置；冲突一次最多 5 条，其余按原有。

资料对照分文件别名、表格字段对应、筛选条件，语义不明确先确认；未映射列原样保留。归类副本有来源、读取时间、内容指纹，原件仍是你的正本，冲突不自动覆盖；变化提醒同步下一版提供。价目默认只在本地，询盘范围永不放价目，报价另用限定范围；这是规则层不读不放，不是权限层看不见。旧价目开关不自动沿用询盘包，也不自动修改；用途未选前询盘包拦截文件名或路径标为价目的文件；普通文件正文的价格不扫描。

## 新增业务部（0.4.0 已提供，可选）

日常照旧使用；确实有两条独立业务时再新增业务部，AI 写入前必须先弄清当前在做哪一部。

单部用户不用增加设置。新增、停用与修复让 AI 按[业务部技术附录](UNITS.md)执行；停用部的业务工具全部拒绝运行，只能通过 `unit lookup` 查看客户最小信息。

## 本地收件（0.4.1）

新安装统一在本人电脑，从链接安装与双击收件说明见 [Muse 安装](MUSE-INSTALL.md)。`receive.py collect` 只投递；本人双击收件逐份确认后复用 inbox accept。多业务部文件须写 unit，未注明则由本人选，不能默认主部；本部自有卡用 knowledge/own，不改共享种子。学习原件进本部 outputs/学习候选，候选索引进 os/memory/signal-candidates.md；规则建议只存建议。Mac 每小时收集可选，Windows 不支持定时且全流程未实测。

设备直写若开着 checkpoint 会话，收件先等 muse_review 复查后再运行；文件仍留在 Muse交件，不在会话中移动原件或生成入库记录。体检会提示这项待办。
