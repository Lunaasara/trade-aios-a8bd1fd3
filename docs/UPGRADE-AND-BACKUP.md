# 升级与备份（读者：两者）

先私密备份整个实例，包括隐藏文件、`os/memory/`、`os/state/`、`os/inbox/`、`os/local/`、`os/answers.json`、升级与种子账本、所有 `trade/` 内容。外部 price_file 单独备份。不要把 Git 忽略规则当作完整备份机制。

```bash
python3 install/setup.py --target ~/my-trade-os --upgrade
```

安装器保留实例已有回答，新字段补默认。显式 `--reconfigure --answers <文件>` 才重配。流程卡允许直接修改，升级不覆盖它。

0.1→0.2 自动迁移：根 company-profile → trade/company-profile，旧 os/clients → trade/clients，旧 os/knowledge → trade/knowledge，旧 outputs → trade/outputs，旧原始资料 → trade/原始资料，旧 departments → trade/campaigns/旧部门。旧位置保留、同名冲突另存，不删除数据；旧三张状态表汇入 os/state/主表.md，旧表仅作历史备份。迁移清单在 os/state/migration-0.2.md，重复升级不再导入旧备份。

普通规则、工具和技能：本地改过的保留正文，新版另存 .new 并登记待合并；自建技能、纠正卡与公司档案不覆盖。两个挂件目录的已有内容由主人维护，壳升级只补缺；挂件自动更新不得越出两个目录。第三方依赖与来源见 VENDOR.md。

前门根文件是衍生入口，重新生成前将旧内容保全到 os/state/engine-backups/。若需长期改规则，改 os/kernel/frontdoor.md 或覆盖层；运行 sync_engines generate 后再 check。技能复制/链接模式沿用指纹清单，遇到未归并的副本改动会停手。

升级后运行 `python3 os/bin/sync_engines.py check` 与 `python3 os/tests/selfcheck.py`；检查迁移清单和 .new，实际打开业务原件再确认。回退可使用升级前完整备份；不要把旧路径与新路径同时当活跃主表。


`trade/流程卡.md` 与 `trade/我的系统配置.md` 归主人所有；普通升级只补缺，不覆盖、不新增 `.new`；显式重新问答仅刷新与旧回答生成正文逐字节相同的流程卡，手改过的保留并提示，配置永不覆盖。请随外贸舱一起私密备份；已存在的旧待合并稿不自动删除。

每次修改 `trade/流程卡.md` 或 `trade/我的系统配置.md` 后，请将这两份文件一起放入私密备份；升级前再次核对备份可读。
