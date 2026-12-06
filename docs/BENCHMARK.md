# 对标与取舍

读者：两者。

维护者判断：本仓选择「AI 起草、主人确认发送、本地保留业务资料」的外贸工作台路线。目标：用得越多、纠正越多，越贴近你的做法（无保证）。

以下研究入口主要由维护者提供；另列 Salesforce 官方入口供后续核查，记录日期为 2026-12-06；实际联网核验日期：未核验；本轮离线修订，未联网复核链接内容、产品当前功能、价格或版本。表中结论均为维护者判断，不作已验证能力比较；需采购选型时重新核查。

| 对标对象 | 来源与记录日期（实际核验未完成） | 维护者判断：借鉴与边界 |
|---|---|---|
| OKKI（小满）、富通天下、麦穗获客、网易外贸通、特易（国内外贸 SaaS 与获客工具） | [36氪资料](https://www.36kr.com/p/3844402952391177)、[白鲸出海资料](https://www.baijing.cn/article/48727)；记录日期 2026-12-06；实际核验未完成 | 维护者判断：可借鉴将客户、往来与业务资料组织在一起的方法；具体厂商的接口、外发控制和数据可迁移性须逐家核实，不笼统认定黑箱或锁定。 |
| 阿里国际站 Accio Work | [Digital Commerce 360 报道](https://www.digitalcommerce360.com/2026/03/24/alibaba-international-announces-ai-agent-fleets-via-accio-work/)；记录日期 2026-12-06；实际核验未完成 | 维护者判断：关注平台内采购工作流的组织方式；卖家询盘、企业邮箱和跨渠道覆盖不可由名称推断。 |
| 11x | [11x 与 Artisan 比较资料](https://resources.rework.com/tools/ai-agents/11x-vs-artisan)；记录日期 2026-12-06；实际核验未完成 | 维护者判断：入站接待与外呼开发应分开设计；费用和部署能力本轮未核实。 |
| Artisan | [11x 与 Artisan 比较资料](https://resources.rework.com/tools/ai-agents/11x-vs-artisan)；记录日期 2026-12-06；实际核验未完成 | 维护者判断：可借鉴序列与角色组织；本仓把实际发送留给主人，不能据此断言其他产品缺少审批。 |
| Salesforce Agentforce SDR | [Salesforce Agentforce 官方入口](https://www.salesforce.com/agentforce/)；记录日期 2026-12-06；实际核验未完成 | 维护者判断：可研究既有客户系统内的角色分工；本轮未核实具体 SDR 功能、计费或前置购买要求，不能作采购依据。 |
| iPythoning/b2b-sdr-agent-template | [项目仓库](https://github.com/iPythoning/b2b-sdr-agent-template)；记录日期 2026-12-06；实际核验未完成 | 维护者判断：全流程模板适合作检查清单；具体连接器、批准流程与协议风险须按版本读源码，不沿用未核实的负面判断。 |
| louisblythe/Sales-Skills | [项目仓库](https://github.com/louisblythe/Sales-Skills)；记录日期 2026-12-06；实际核验未完成 | 维护者判断：可参考按岗位拆技能的组织形式；外贸型号、价格、认证和付款事实必须回本公司的证据。 |
| 销售与 GTM 技能工具综述 | [Composio 资料](https://composio.dev/content/best-sales-and-gtm-skils)；记录日期 2026-12-06；实际核验未完成 | 维护者判断：用作发现候选工具的索引；不把第三方测评等同于本仓验收。 |

本仓当前边界：规则隔离（技能规则约束，不是系统权限）；预检是规则匹配，不核实所有商业事实；定时任务不自动安装。完整行为以代码、自测和真实安装回执为准。
