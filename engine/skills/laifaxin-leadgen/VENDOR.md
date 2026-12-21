# 第三方来源与本系统边界（读者：两者）

来源：贸知事 maozhishi-skills v1.6.18（Tony）。拷贝日期：2026-12-06。

这两个技能目录 laifaxin-leadgen、b2b-platforms 属于“挂件区”：原供应方自动更新只许改这两个目录，壳升级不覆盖它们的本地改动。共享规范存 os/skills/_vendor-shared/，os/skills/shared 为兼容链接。不得让更新器改控制塔内核、其他技能、公司资料或状态主表。

本系统以 send-gate 为准：第三方原文中的自动发送、自动反馈、否决制、授权继承等条款不扩大本系统发送权限；先读 os/kernel/send-gate.md。未连接平台、未确认名单和稿件，不称可自动发送。

适配边界：原文的其他技能、ops/check.sh、schema、收发平台、更新入口等是原工程依赖，本壳没有安装它们；仅可按当前 ft-sales-router 分流与本地可用工具执行，不运行不存在的入口。开发项目放 <当前业务部目录>/campaigns/，公司事实读 <当前业务部目录>/company-profile/；来源文本的旧路径是外部项目上下文，不是本实例写入指令。

本次优先遵守“不得写入真实身份”：正文中的原作者个人名、签名示例人名及一处平台运营企业名改为通用称谓；其余未适配内容保留来源文本。公共平台名称、技术服务地址属于所请求平台说明。不是逐字节原样副本，差异文件与双指纹见 vendor-manifest.json。源目录未修改。

身份替换涉及文件：
- SKILL.md
- references/account.md
- references/agent-channel.md
- references/content.md
- references/data-ledger.md
- references/governance.md
- references/known-issues.md
- references/leadgen.md
- references/onboarding-auth-channel.md
- references/onboarding-wizard.md
- references/operations.md
- references/section-resolution/archive-v1.6.10.md
- references/sending.md

## 本轮审查修复（2026-12-06）

- 入口新增「本系统优先规则」：先读发送闸；作者反馈、旧授权沿用、恢复补发均改为生成草稿＋主人逐次确认，L2 仍由主人亲手发送。
- 执行正文同步修改，不能只靠本页覆盖：治理 D1/D2/C-1 至 C-4、流程图、反馈状态机、平台异常报备与平台信息反馈均按草稿审批；连接或恢复不产生本次发送许可。
- 保留证据、去敏、去重、日上限与结果不明不重试约束；按回执区分已发与待核，不以反馈发送等同问题修复。
- 知识检索只取方法；公司产品、认证、价格回事实主表及原件。接口摘录中客群数量上限常量改用中文称谓，数值不变，以符合全仓禁词约束。
- vendor-manifest.json 保留 source_sha256 来源指纹，只刷新 installed_sha256 本地适配指纹。未更新或联网核验上游版本。

本轮正文适配文件：
- `SKILL.md`
- `references/agent-channel.md`
- `references/api-params-excerpt.md`
- `references/governance.md`
- `references/leadgen.md`
- `references/operations.md`
- `references/section-resolution/current.md`
- `references/sending.md`
- `references/topic-registry.md`
- `start-card.md`

## 入口与依赖适配（2026-12-06）

- 来源署名和 `source_sha256` 保留不动；仅刷新 `installed_sha256`。未联网、未更新上游包。
- 两个技能入口补齐第四反射：流程卡、主人画像、全层知识检索与上专家触发检查；客户分级统一价值 A/B/C/D ＋ 温度 T1–T5，实验 A/B、字段权限分类及来源历史日期不改。
- 开发模板旧 clients/wiki/privacy/知识治理指针改为本仓部署后的 <当前业务部目录>/campaigns、os/knowledge、数据边界和反馈入口；未随包的 ops 评分检查器、check.sh 与 schema 执行要求删除，改为逐项证据核验与回读记录，不冒称自动验收。
- 外部官方 Agent 契约源码与工具仅作来源定位，执行前必须核验该外包实际安装与能力；不把来源路径当本壳可执行文件。示例客户、产品、计划 ID 与请求邮箱改为明确占位，空缺产品数值用 null，避免示例成为事实。

本目录本轮正文改动：
- `SKILL.md`
- `references/api-params-excerpt.md`
