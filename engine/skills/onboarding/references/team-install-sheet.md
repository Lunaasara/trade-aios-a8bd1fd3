# 外贸版安装与验收（读者：AI 与安装者）

安装包是通用外贸方法，实例中的档案由安装者自己填写。发布来源为本项目发布仓，不依赖任何特定公司的账号、共享盘或负责人。

1. 使用 Python 3.9 及以上，运行 `python3 install/setup.py --target <新目录>`。无交互演示可加 `--answers examples/trade-answers.example.json`，示例为虚构数据，实际使用前换成本人信息。
2. Muse 按 `docs/MUSE-INSTALL.md` 的有无电脑两条路执行；无电脑只先问三题并使用文档安全默认。默认 edition 为 trade，默认配置 Claude、Codex、Gemini、Muse、Grok 五家引擎（主人可取消不用的；Grok 分命令行与 App/bot 两种形态）。安装不等于 AI 已读到，要在目标目录打开 AI，要求复述称呼与红线并运行能力探测。
3. 确认前门、公司档案、`trade/clients/README.md`、知识库与技能存在；运行 `python3 os/tests/selfcheck.py`，逐条看输出，不只看退出码。
4. 说「开始上手」，按 `team-playbook.md` 整理文件夹、补档案四项、萃取思路、对到架构、首次对话末尾比较真询盘回复、安排早报和第七天复盘。
5. 升级用原回答文件加 `--upgrade`；已有公司档案、流程卡与我的系统配置永不覆盖，后两者也不产生 `.new`。受管规则和知识若被本人改过，新版存 `.new` 待合并。客户资料和回答文件自行私密备份。

系统故障先留报错原文与版本；通用故障可整理为不含私有资料的 Issue 草稿，由主人提交。
