# 外贸版陪装清单（读者：安装协助者）

1. 准备 Python 3.9 及以上与本人可用的 AI，默认 Claude；使用本项目发布的安装包。
2. 在包目录运行 `python3 install/setup.py --target <新目录>`，由安装者回答自己的身份、产品、市场、渠道与自动化级别。虚构示例只供演示。
3. 在目标目录打开所选 AI，要求它读前门并复述称呼与红线；跑 `python3 os/tests/selfcheck.py` 并看完整输出。
4. 说「开始上手」：整理旧文件夹（intake）→ 补产品、型号、起订量、交期区间 → 用真询盘试 ft-inquiry-conversion，并排比较回复。
5. 约定每天早报与第 7 天复盘首响时间、纠正卡；无定时能力就每天开工生成，不称自动。
6. 确认私密备份涵盖 trade/company-profile、trade/clients、os/memory、os/answers.json 与升级账本；升级不会覆盖已有公司档案。
