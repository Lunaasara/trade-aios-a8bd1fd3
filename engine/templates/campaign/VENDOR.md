# 第三方来源与本系统边界（读者：两者）

来源：贸知事 maozhishi-skills v1.6.18（Tony）。拷贝日期：2026-12-06。
开发项目模板来源：laifaxin-outreach-cookbook/clients/_template；按外贸舱部署到 trade/campaigns/_template/。

这两个技能目录 laifaxin-leadgen、b2b-platforms 属于“挂件区”：原供应方自动更新只许改这两个目录，壳升级不覆盖它们的本地改动。共享规范存 os/skills/_vendor-shared/，os/skills/shared 为兼容链接。不得让更新器改控制塔内核、其他技能、公司资料或状态主表。

本系统以 send-gate 为准：第三方原文中的自动发送、自动反馈、否决制、授权继承等条款不扩大本系统发送权限；先读 os/kernel/send-gate.md。未连接平台、未确认名单和稿件，不称可自动发送。

适配边界：原文的其他技能、ops/check.sh、schema、收发平台、更新入口等是原工程依赖，本壳没有安装它们；仅可按当前 ft-sales-router 分流与本地可用工具执行，不运行不存在的入口。开发项目放 trade/campaigns/，公司事实读 trade/company-profile/；来源文本的旧路径是外部项目上下文，不是本实例写入指令。

本次优先遵守“不得写入真实身份”：正文中的原作者个人名、签名示例人名及一处平台运营企业名改为通用称谓；除此之外逐文件保留来源内容。公共平台名称、技术服务地址属于所请求平台说明。不是逐字节原样副本，差异文件与双指纹见 vendor-manifest.json。源目录未修改。

身份替换涉及文件：
- README.md
- account-analysis.md
- archive/README.md
- archive/_index.md
- brief.md
- campaigns/_template/ai-rating-execution-packet.md
- campaigns/_template/copy.md
- campaigns/_template/plan.md
- campaigns/_template/review.md
- campaigns/_template/segments.md
- campaigns/_template/send-log.md
- daily-log.md
- deliverables/README.md
- effect-diagnosis.md
- feedback.md
- icp/icp.md
- log.md
- memory.md
- products/_template/index.md
- products.md
- prospect_lists/list-rules.md
- raw/_index.md
- research/market.md
- run-state.md
- work-log.md
