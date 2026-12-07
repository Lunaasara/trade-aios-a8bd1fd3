# 在 Muse 上装（读者：两者）

默认配置五家引擎（Claude、Codex、Gemini、Muse、Grok，主人可取消不用的；Grok 分命令行与 App/bot 两种形态：命令行读 `AGENTS.md` 与 `.claude/skills`，App/bot 读 `GROKBOT.md` 与云端镜像）。本地实例是唯一正本；Muse 与 Grok App 均为云端工作副本。首次没有电脑可选择 Muse-only（`cloud-only`），系统标「试用模式：云端暂为正本」，每周提醒导出完整实例备份；有电脑后执行 adopt 收回本地。

## 直接复制给 Muse

> 请用 GitHub 连接器打开并克隆我提供的这个外贸版模板仓到你的云电脑。先读 README 和 docs/MUSE-INSTALL.md，再按 install/setup.py 的问答替我收集称呼、角色、业务和红线，保存为 answers.json；engines 包含 muse。已有电脑正本时设 `muse_role` 为 `cloud-copy`，且同步通道 `muse_channel` 必须选 `github` 或 `folder`（不能选 `none`）；没有电脑设 `cloud-only`（试用模式 `muse_channel` 可暂选 `none`）。`muse_can_read_prices` 默认否，不自行放开。运行 `python3 install/setup.py --answers answers.json --target ~/trade-os`，然后在 ~/trade-os 运行 `python3 os/bin/muse_setup.py render`。把 os/muse/export/soul.md、memory.md、instructions.md 三段全文分别写进自己的 Soul、Memory、动态指令设置，再从设置逐段回读到一个私密回显目录（同名三文件），执行 `python3 os/bin/muse_setup.py status --echo-dir <回显目录>` 核对 hash。不要拿导出文件复制过去冒充设置回读。按 os/muse/cron.md 建议建立我确认的只读与起草任务，逐个回读任务 ID 和启用状态。缺连接器、设置写权限或定时能力时说明实际缺项，不假装成功。完成后跟我说「开始上手」。

## 直接复制给本地引擎（Claude Code / Codex / Gemini / Grok 命令行）

> 请在这个模板仓离线运行安装问答，把我自己的答案保存为 answers.json；目标 ~/trade-os，engines 含我实际使用的本地引擎和 muse，muse_role 为 local。运行 `python3 install/setup.py --answers answers.json --target ~/trade-os`。默认不开桥、不给 Muse 读价目；需要两地工作时帮我选择自己的私有 GitHub 仓或网盘目录，配置后先发布镜像，再回收 outbox 交件。运行引擎一致性检查与 health.py，把未启用和待核项说清楚；最后带我「开始上手」。

## 两地镜像与交件

`cloud-copy` 工作副本必须选择 `github` 或 `folder` 通道（不能选 `none`；`device` 仅用于本地设备配对补充直写，不替代两地镜像通道）。`cloud-only` 试用模式可暂用 `none`。安装实例后在实例根执行。`--remote owner/private-repo` 使用 GitHub API，凭证仅从 GITHUB_TOKEN 环境变量取，核对私有仓且归当前凭证主人；不执行 git。首次显式选择通道后，后续可省 remote；问答 none 时仍不启用桥。仓内只更新明确的 mirror.json，云端只新增 outbox/*.md（Muse 标 `source: muse`，Grok App 标 `source: grok`）。API 权限失败保留原件并报告。

```bash
python3 os/bin/muse_bridge.py publish --channel github --remote owner/private-repo
python3 os/bin/muse_bridge.py pull --channel github --remote owner/private-repo
python3 os/bin/muse_bridge.py status
# 网盘目录：本地与 Muse 均需能访问这一个目录
python3 os/bin/muse_bridge.py publish --channel folder --remote /path/to/private-sync
python3 os/bin/muse_bridge.py pull --channel folder --remote /path/to/private-sync
# 在 cloud-copy 实例刷新；不会允许本地正本接受此覆盖
python3 os/bin/muse_bridge.py refresh --channel folder --remote /path/to/private-sync
```

mirror.json 包含允许导出的文件、逐文件 hash 与 marked_at；发布成功且回读相同后才推进本地 SYNC-STATUS。默认不导出 os/local、回答文件、凭证、导出设置、价目/成本/报价历史。price-tiers 仅在明确允许时导出；外置价目不跟随。手工把密钥混入业务资料时扫描会拒绝导出；扫描不能保证发现任意编码秘密，主人仍须选择合适资料。

GitHub 模式的绝对目录参数仅为离线 transport 模拟测试，不表示远端已连接。实时 GitHub 与 Muse 设置/定时能力需要安装者现场验证，本包不预填验收结论。

六类 frontmatter：报告、学习记录、规则建议、知识卡、交付物、心跳；source 固定 muse，created_at 使用带时区的 ISO 时间。学习记录另有 owner_quote、scene，缺一拒收并记理由。pull 仅投递 pending，不合并正本。学习记录的原话真实性由本地复核，机器只检查结构。

```text
---
category: 学习记录
source: muse
created_at: <实际带时区时间>
owner_quote: <主人实际原话>
scene: <实际场景>
---
候选总结与证据，等主人确认。
```

## 设备配对与迁回本地

```bash
python3 os/bin/muse_bridge.py checkpoint
python3 os/bin/muse_bridge.py write --target trade/outputs/muse-drafts/draft.md --file /path/to/draft.md
python3 os/bin/muse_review.py
python3 os/bin/muse_bridge.py adopt --source /path/to/cloud-export
```

设备直写只允许 os/config/muse-directwrite-policy.json 明列的新增区域，硬上限为 pending 与 muse-drafts。先 checkpoint 备份，写后回读并登记日志；本地会话结束后运行 review 逐条核验，未登记、越界、覆盖或变造回滚到 os/state/backup 基线并记事故。政策不能放开内核、技能、主人资料。配对进程没有操作系统隔离时，脚本无法防止恶意删除备份与日志；应通过设备权限只开放允许目录，备份保存在本地。未审会话不能重建基线。

adopt 在本地目标运行，读取云端完整私密导出，先查冲突再复制回读；冲突不覆盖。接管后云端必须停止写正本并改为 cloud-copy，两地未完成这个交接前不双边作业。每周镜像导出只算工作备份，完整实例备份还须包含私有资料与升级账本；提醒不等于完成备份。

## 检查与训练

```bash
python3 os/bin/muse_setup.py render
python3 os/bin/muse_setup.py status --echo-dir /path/to/settings-echo
python3 os/bin/muse_setup.py train
python3 os/bin/engine_setup.py render --engine grok
python3 os/bin/engine_setup.py status --engine grok --echo-dir /path/to/grok-echo
python3 os/bin/engine_setup.py train --engine grok
python3 os/bin/muse_gate.py start --type customer
python3 os/bin/muse_gate.py check --type customer --draft /path/to/draft.md --run <运行号>
python3 os/bin/muse_gate.py verify --receipt /path/to/receipt.json --draft /path/to/draft.md
python3 os/bin/muse_gate.py selftest
python3 os/bin/muse_gate.py heartbeat
```

### Muse 自动训练闭环（Grok App 同理）

1. **主人纠正 → 本地新纠正卡**：主人在本地纠正后写入新纠正卡（`os/memory/feedback/`），本地经 `github` 或 `folder` 通道发布最新镜像（`python3 os/bin/cloud_bridge.py publish`）。
2. **生成训练包与新 Memory 条目**：运行 `python3 os/bin/muse_setup.py train`（通用入口 `python3 os/bin/engine_setup.py train --engine muse`），按新增纠正卡与错题本生成训练包和新的 Memory 更新候选条目。
3. **每日定时检测与重渲染回显**：Muse 每日定时刷新镜像并运行 `python3 os/bin/muse_setup.py status`（或 `python3 os/bin/engine_setup.py status --engine muse`）；返回 `DRIFT` 时重新执行 `render`，把新版 Soul、Memory、动态指令三段全文重写进平台设置，再从平台设置回读到回显目录执行 `status --echo-dir <回显目录>` 核对 hash，直至回到 `READY`。
4. **心跳回交本地**：将自测结果与设置回显状态经 `python3 os/bin/muse_gate.py heartbeat` 写入 `outbox/`，随心跳回交本地收件门，由本地复核。
5. **Grok App 同理**：使用 `python3 os/bin/engine_setup.py train/status/render --engine grok` 与 `python3 os/bin/engine_gate.py heartbeat --engine grok`，对应重写 Grok App 的人物设定、共享记忆与工作流/Routine 并回显核对 hash，通过 `github` 或 `folder` 通道回交本地（`source: grok`）。

动态指令默认不超过 4000 字符，可用 render --limit 下调至 1000–4000；按实际账号限制现场确认，完整来源与 hash 保存在 manifest。DRIFT 或未回显禁止客户稿；回显一致不代表平台每次都执行了规则。静态检测不判断语义真伪，独立人工审查不能省。

check 同时生成 outbox 交付证据包（正文、start 记录、回执）。本地 pull 后用 `python3 os/bin/muse_gate.py verify --packet <pending/payload.md>` 重算；无 start 或指纹不符仍 FAIL。云端与本地须来自同一业务配置与镜像；证据包不是平台身份签名，仍需独立核实。

规则／知识／学习建议入库前，主人确认写入主表一行：决定编号、owner-confirmed、scope:accept、交件 sha256；再运行 inbox.py accept 的 --decision 参数。脚本不产生主人确认。
