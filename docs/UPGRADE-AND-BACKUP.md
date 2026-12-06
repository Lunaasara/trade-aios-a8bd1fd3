# 升级、备份与恢复

读者：两者。

默认做整个实例目录的私密备份：将 `~/TradeOS/` 完整复制到加密盘或私有网盘。复制前暂停 AI 与工具写文件，确保备份包含隐藏文件。不要把真实业务备份发布到模板仓。

若 `os/answers.json` 的 `price_file` 指向实例外，须另外备份该外部价目，并在恢复时核对内容与路径可读性；整个实例复制不会自动包含外部文件或符号链接的目标内容。

## 必须核对的目录与文件

| 实例内真实路径 | 内容 |
|---|---|
| `company-profile/` | 产品、价格、认证、商业口径与素材登记 |
| `os/clients/` | 客户卡、触点和工作记录 |
| `os/memory/` | 个人记忆、纠正卡、承诺与复盘 |
| `os/local/` | 私密设置及个人覆盖规则 |
| `os/answers.json` | 安装配置、红线、自动化级别 |
| `os/.installed-hashes.json` | 官方文件升级指纹账本 |
| `os/.seeds-installed.json` | 种子卡安装基线 |
| `os/现状.md` | 当前状态 |
| `os/未完结账.md` | 未完成事项 |
| `os/待补清单.md` | 缺资料和待补项 |
| `departments/` | 部门资料与业务工作 |
| `原始资料/` | 导入原件 |
| `outputs/` | 报价、PI 等成果 |
| `os/pending-merges.json`、`os/pending-merges.md`、全部 `.new` | 待合并新版与历史留存稿 |
| `AGENTS.md`、`SOUL.md`、其他引擎入口、`os/profile/`、`meetings/`、`inbox/` | 规则、画像、会议与收件资料 |

Git 默认忽略上述核心私密目录及账本，因此 Git 不是完整备份。`.gitignore` 只是默认忽略规则，不是泄密防护保证。整个实例复制可涵盖未来新增目录；表中路径不存在时记「未使用」，不要用空文件替代已有业务资料。

## 升级

先完成私密备份，再取得维护者提供的新版模板，在新版仓库目录执行：

```bash
python3 install/setup.py --target ~/TradeOS --upgrade
```

升级默认读取目标实例 `os/answers.json`，只为新增字段补默认值。不需要再次填写问答。即使同时给 `--answers`，已有实例值仍优先，仅补缺并打印差异。明确需要改变配置时才使用：

```bash
python3 install/setup.py --target ~/TradeOS --upgrade --answers my-answers.json --reconfigure
```

`my-answers.json` 中仅写确实要改的字段；升级先继承其他实例值。配置保存后，前门或其他生成文件如果有个人改动会另存 `.new`，应逐项合并并验证当前 AI 实际读到的配置，不能只看 answers 文件就说运行中已生效。

官方文件按指纹更新，不整层替换 `os/`。公司档案只补缺，客户卡与自建纠正卡不覆盖。改过的种子卡保留正文，官方新版另存 `<名>.md.new` 并列入待合并清单；已有留存稿不同则加时间戳另存。种子账本丢失也按用户文件保护。

## 恢复

1. 暂停写入，先把现有实例复制留存，再将私密备份完整恢复到一个独立目录，不覆盖唯一原件。
2. 按上表逐项核对：目录存在性、文件数量、关键文件内容，必要时比较 SHA-256；包含隐藏账本与 `.new`。确认最近客户触点、承诺、个人纠正和原始资料都在。
3. 核对 `os/answers.json` 的引擎、红线和自动化级别；打开前门与个人规则确认一致。查 `os/pending-merges.md`，未合并的修复不算生效。
4. 运行下列只读检查，核对实际客户和待办，不发送消息：

```bash
python3 os/tests/selfcheck.py
python3 os/bin/customer.py list
python3 os/bin/customer.py today
python3 os/bin/morning_brief.py
```

5. 符号链接或引擎入口依赖旧路径时，在恢复位置用新版安装器 `--upgrade` 重建并重新打开 AI；连接器登录和凭证库单独恢复，备份文件存在不等于授权仍有效。
6. 完成逐项核对后再恢复日常写入。缺账本时安装器保留现有用户内容并提供待合并稿；不要删除正文来强行通过升级。
