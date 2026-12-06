# 案例：展后 48 小时内 80 张名片的分级过滤与首轮推进
读者：两者｜类型：教学案例（虚构）｜类别：展会

## 情形
示例五金工具有限公司（虚构）赴北陆联邦（虚构）参加行业展撤展后，业务团队带回 80 张名片，主推产品为 CD-20 无刷电钻、AG-115 角磨机与 TK-86 工具套装。名片来源高度混杂：其中新海岸国（虚构）买家「示例北湾工具连锁（虚构）」采购负责人「莱恩·霍克（虚构）」在展位询问过 CD-20 无刷电钻与 TK-86 工具套装的零售包装及目标市场认证，约定了展后发资料；另有 28 张名片来自仅简单换卡的五金贸易商（如「示例海港商贸行（虚构）」），其余则包含本地零售散户、仅留个人免费邮箱的咨询者（如「玛拉·维恩（虚构）」）及同行服务商。团队必须在展后 48 小时内完成线索清洗、分级建档与精准首轮推进，防止有效商机冷却或因盲目群发触发发信风险。

## 常见错法
- 撤展当晚将 80 张名片直接导入群发名单，用统一模板发送带全套电子目录与常规报价表的“感谢信”，甚至在邮件主题伪造 `RE:` 前缀制造曾深聊过的假象。
- 仅凭名片头衔或展位寒暄印象拍脑袋排优先级，跳过 `os/bin/kb_lookup.py` 核实产品包装与认证边界，也未用 `os/bin/customer.py` 查重防撞单。
- 未先确认客户属于成品直采还是 OEM/ODM 定制，便向「示例北湾工具连锁（虚构）」笼统承诺“均可改标、500 台快速交付”。
- 对展后首轮未回信的潜在买家套用“联系 3 次无果直接降级”的机械规则，或忽视跨时区与多部门审批周期连续高频硬催。

## 后果
- 大量个人免费邮箱、空号与无关方产生退信或投诉，损害企业发信域名信誉，导致真正发给核心买手的邮件被拦截。
- 未核查历史归属直接触达，引发内部撞单；向尚未对齐包装规格与认证范围的买家直接报价，造成参数误解、利润预期错配及后续返工。
- 高匹配的「示例北湾工具连锁（虚构）」在收件箱淹没于冗长目录轰炸，错过下一季选品评审窗口；业务员精力耗在 42 家无效名片上，核心商机缺乏下一步推进证据。

## 正确做法（分步）
1. **第 0–6 小时：私有线索隔离与四维初筛**
   所有 80 张名片先存入私有线索暂存表，不直接写入正式客户库或发送队列。逐家核查企业域名、官网关于页及产品线缺口，并按四维判据（客户匹配度、真实采购意向、项目潜在体量、现场已取得的推进证据）分流为三档：A 级 10 家（需求明确且角色核实，如「示例北湾工具连锁（虚构）」）、B 级 28 家（品类中度相关但现场细节不足）、C 级 42 家（散户、无角色佐证的免费邮箱或同行）。
2. **第 6–14 小时：知识核验与客户卡防重建档**
   针对 A/B 级线索，先通过 `os/bin/kb_lookup.py` 核实 CD-20 无刷电钻、AG-115 角磨机、TK-86 工具套装的卖点、标准包装、认证覆盖与起订量底线；再通过 `os/bin/customer.py` 检索历史记录与团队归属防止撞单。为确认推进的 A 级买家正式建档，写明其属于成品直采还是 OEM/ODM 定制需求（如明确「示例北湾工具连锁（虚构）」评估零售陈列包或自有换标方案）。
3. **第 14–30 小时：A 级一客一策首轮推进**
   优先人工撰写并发送 A 级首轮邮件。内容紧扣展位具体观察与对方产品缺口，仅附对应型号的一页精简对比资料，不附庞杂全目录；若对方现场已索要报价，先核实付款方式、包装公差、交期节奏与目标市场合规范围等一致口径，再用便于买方内部转发的结构化摘要呈现，末尾只提一个低门槛确认问题（Light CTA）。
4. **第 30–48 小时：B 级轻量验证与 C 级沉淀隔离**
   对 B 级线索先做邮箱有效性及角色置信度交叉核验，仅向置信度为「中／高」的联系人分批发送轻量切入信（一次仅询问下一季是否扩充某系列陈列）。C 级线索标注剔除原因并留在私有暂存表，不进发送队列。每次外发或互动后，在 `os/bin/customer.py` 同步更新阶段判断与下次跟进节点。
5. **48 小时后：基于推进证据的动态复盘**
   对首轮后沉默的 A 级客户，不以促销话术或无依据降价试探，而是先排查卡点（内部选品审批、规格比对或竞品报价对照），并在约定窗口叠加新价值增量（如本周试产排期窗口或 CD-20 无刷电钻实测对比说明），推进明确的小步约定。

## 对客话术骨架（英文，变量用 [ ]）
### 场景一：A 级买家（现场有明确产品与包装意向）
Subject: `[Product Model] follow-up from [Exhibition Name] – [Specific Topic]`

Hi `[First Name]`,

It was great meeting you at `[Exhibition Name]` and learning about `[Buyer Company]`'s `[Target Category]` plans in `[Target Market]`.

Following our conversation on `[CD-20 / AG-115 / TK-86]`, I attached a concise 1-page summary covering `[Standard Retail Pack vs. Custom Branding]` and the applicable `[Target Market Compliance Scope]`.

Could you confirm whether your team is leaning toward `[Option A: standard retail packaging]` or `[Option B: custom color and pack]` for `[Target Quarter]`? Once aligned, I can prepare an internal-ready quotation sheet with matching MOQ and production window.

Best regards,
`[Sender Name]`

### 场景二：B 级买家（现场仅换名片、已核实官网产品线缺口）
Subject: `Adding `[Brushless Drill / Angle Grinder]` options to `[Buyer Company]`'s lineup`

Hi `[First Name]`,

Thank you for stopping by our booth at `[Exhibition Name]`. Looking at `[Buyer Company]`'s current `[Existing Tool Category]` range, a compact brushless unit like `[CD-20 / AG-115]` could fit neatly alongside your mid-tier offerings.

Are you reviewing any new `[20V cordless / workshop kit]` additions for `[Upcoming Season]`? If so, I would be glad to share a short spec comparison without sending a bulky catalog.

Best regards,
`[Sender Name]`

## 判据与停手条件
- **知识与归属门禁**：未通过 `os/bin/kb_lookup.py` 核实产品与认证边界，或未在 `os/bin/customer.py` 完成去重查归属及客户类型判定前，停止发送正式报价或承诺非标工艺与交期。
- **角色与邮箱门禁**：仅靠规则猜测且无角色佐证的邮箱、以及角色置信度为「低」的个人免费邮箱（如「玛拉·维恩（虚构）」），立即停止纳入首轮开发信队列。
- **话术与数据红线**：严禁伪造 `RE:`、承诺虚假高回报、外发未经审批的源文件换标授权或口头给予首单账期；对客沟通不得直接点破其具体进口明细，且贸易数据口径缺失或过期时停止引用。
- **沉默与高变动领域停手线**：跟进无新信息增量时停止连环催促；遇到目的港最新认证、清关税率等高变动条款时，立即停止套用展前旧经验，核清最新规定后再作书面回复。

## 适用与不适用
- **适用**：各类 B2B 行业展会结束后集中回收几十至上百张名片、需要快速分流有效客户、避免团队撞单与低质群发的外贸业务员及主管，也适用于新人的展后跟进实操演练。
- **不适用**：已进入形式发票确认与定金催收的履约交付阶段；单一战略客户复杂降价或首单账期深度谈判；以及目标国最新海关法规或强制认证条文的权威合规鉴定。

## 可迁移教训（3 条）
1. **名片只是待核验线索，不能直接等同于可发信客户**：展后先隔离去重并按匹配度、意向、体量与推进证据分级，把核心精力压在前 10%–15% 的高匹配买手身上，才能兼顾赢单率与域名安全。
2. **展后首封邮件靠“唯一锚点 + 唯一轻问题”胜出**：用官网产品线缺口或展位具体话题切入，配合一页可转发摘要与低门槛确认问题，比全量目录轰炸更容易撬动回复。
3. **跨环节动作必须受知识核验与系统门控约束**：每次产品边界确认靠 `os/bin/kb_lookup.py`、每次阶段推进靠 `os/bin/customer.py` 留痕，涉及定制换标、账期或价格让步一律走审批与条件交换，不在展后抢单冲动下口头破戒。
