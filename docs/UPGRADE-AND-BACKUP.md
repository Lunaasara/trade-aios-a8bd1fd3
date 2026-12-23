# 升级与备份（读者：两者）

先私密备份整个实例，包括隐藏文件、`os/memory/`、`os/state/`、`os/inbox/`、`os/local/`、`os/answers.json`、升级与种子账本、所有 `trade/` 与 `units/` 内容、`os/config/units.json`。`unit_price_files` 各部外部价目（主部兼容 price_file）单独备份。不要把 Git 忽略规则当作完整备份机制。

```bash
s=$(curl -fsSL <作者发的链接>/raw/main/install.sh) && sh -c "$s" trade <链接里的 账号/仓库名> --upgrade --target ~/my-trade-os
```

安装器保留实例已有回答，新字段补默认。显式 `--reconfigure --answers <文件>` 才重配。流程卡允许直接修改，升级不覆盖它。

0.1→0.2 自动迁移：根 company-profile → trade/company-profile，旧 os/clients → trade/clients，旧 os/knowledge → trade/knowledge，旧 outputs → trade/outputs，旧原始资料 → trade/原始资料，旧 departments → trade/campaigns/旧部门。旧位置保留、同名冲突另存，不删除数据；旧三张状态表汇入 os/state/主表.md，旧表仅作历史备份。迁移清单在 os/state/migration-0.2.md，重复升级不再导入旧备份。

普通规则、工具和技能：本地改过的保留正文，新版另存 .new 并登记待合并；自建技能、纠正卡与公司档案不覆盖。两个挂件目录的已有内容由主人维护，壳升级只补缺；挂件自动更新不得越出两个目录。第三方依赖与来源见 VENDOR.md。

已有前门根文件和 AI 设置默认一字不动；sync_engines generate 只在独立的 os/local/settings-candidates/ 生成补充候选，check 分别核对保留原文与候选，不能把检查通过说成候选已加载。只有主人明确要求帮我贴，才使用 managed_settings 托管块工具；更新失败退回独立知识文件并每次显式加载。技能复制/链接模式沿用指纹清单，遇到未归并的副本改动会停手。

升级后运行 `python3 os/bin/sync_engines.py check` 与 `python3 os/tests/selfcheck.py`；检查迁移清单和 .new，实际打开业务原件再确认。回退可使用升级前完整备份；不要把旧路径与新路径同时当活跃主表。


`trade/流程卡.md` 与 `trade/我的系统配置.md` 归主人所有；普通升级只补缺，不覆盖、不新增 `.new`；显式重新问答仅刷新与旧回答生成正文逐字节相同的流程卡，手改过的保留并提示，配置永不覆盖。请随外贸舱一起私密备份；已存在的旧待合并稿不自动删除。

每次修改 `trade/流程卡.md` 或 `trade/我的系统配置.md` 后，请将这两份文件一起放入私密备份；升级前再次核对备份可读。

## 多业务部升级

0.3.2 升级 0.4.0 不创建业务部登记表，主业务部仍为 trade；个人配置、手改流程、档案、自建技能及已有设置保留。已有多部时 units/ 与登记表也保留，系统模板只更新未手改部分。升级中断会保留 os/state/upgrade-in-progress.json；先备份后重跑 --upgrade 恢复，成功才解除标记，不手工删标记冒充完成。有未合并 .new 或自定义受管技能冲突不得新增部；默认零写入产生的 settings-candidate 是可选设置候选，本身不构成文件升级冲突。

新增业务部途中失败时，让 AI 运行 `python3 os/bin/unit.py repair`；先核对本次目录和登记，只清本次新建的空目录或纯模板，用户资料保留。完整规则见[业务部恢复附录](UNITS.md#附录-b新增中断后的恢复)。

## 0.4.1 本地收件

升级补 `收件.command`、`收件.bat` 与 `Muse交件/`，主人改过的入口不覆盖，官方稿另存 .new。已有 authority 不因 auto 新默认而翻转；旧云端实例可用 adopt 收回本地。完整备份包括 Muse交件（含已收）、os/inbox（含待确认与回执）、os/state/receive（账本及收件状态）、os/memory/signal-candidates.md；Git 镜像、知识包和报价包均不代替完整备份。
