# 客户总表与外部 CRM（读者：两者）

本地客户卡与客户总表为正本；外部表是视图或副本。技能只能调用 customer.py / registry.py，不得直接改表格。主人可以编辑 Excel/CSV，再导入或同步；未知列保留到客户卡「其他字段」。

阶段门检查是否填写新的证据说明，并拒绝空值和占位词；它不自动证明说明真实，也不认证成交或收款。阶段上移仍须人工打开证据位置核对原始记录，文字填写通过不能标为商业事实已验证。

## 本地 Excel / CSV
安装即有 `trade/clients/客户总表.csv`，有 openpyxl 时另有同名 XLSX，第二表「客户登记台」承接潜客名单，第三表为字段说明。没有依赖时用 CSV，不联网安装。

```sh
python3 os/bin/customer.py export
python3 os/bin/customer.py import "旧客户表.csv"
python3 os/bin/customer.py sync --file "trade/clients/客户总表.xlsx"
```

中文、英文与中英组合表头均支持，主人可改 `trade/clients/字段映射.csv`。按公司名＋规范化域名去重并报告。共同基线以后，只有一边改的字段合入；双方不同修改列出待裁，保留原件。首次外部导入不得悄悄覆盖已有非空事实。删除一行不等于删除客户。

## 飞书多维表格 / 企微智能表格
飞书在配置凭证后可在线同步（见下文「安装与在线同步」）；不配置连接器也能用：导出后由主人在平台选择导入 CSV。公司→公司名称，官网→网址，联系人→联系人，阶段→单选，下一步→文本，截止日→日期，勿扰→复选。保留客户编号与阶段证据列；在外部修改后导出 CSV 再 import。

## Google Sheets
Google Sheets 在配置凭证后可在线同步（见下文「安装与在线同步」）；离线使用时可用文件导入 CSV，日期列设日期格式，客户编号设文本。每次导回保留原始列名；遇冲突由主人比较原值、本地值、外部值后裁定，再用 customer.py update 记录。不得以同步成功冒充发送或成交。

## 自有 CRM / HubSpot
HubSpot 与自有 CRM 不直连；飞书、Google Sheets 在配置凭证后可在线同步。自有 CRM（`own_crm`）按 `generic` 映射（`trade/clients/mappings/generic.csv`）导出导入文件，不直连第三方 CRM。HubSpot 建议映射：公司→Company name，官网→Company domain name，联系人→Contact name，角色→Job title，国家→Country/Region，阶段→自定义 Deal stage，下一步→Next step，截止日→自定义日期，证据位置→自定义文本。先确认自有 CRM 字段类型和阶段字典，再导入；禁止把我方阶段自动映射成已成交而丢失证据。

若 Muse 有相应连接器，可由 Muse 按映射起草写入计划，经主人许可后执行，并将实际记录 ID、读回结果投本地收件门。投递不等于收编。

## 安装与在线同步
安装问答 `crm_target` 可选 `excel`（默认）/`csv`/`feishu`/`gsheets`/`own_crm`，重跑问答可改。选择 `own_crm` 时，`crm_adapter.py export` 按 `generic` 映射（`trade/clients/mappings/generic.csv`）导出客户总表与登记台 CSV。映射在 `trade/clients/mappings/*.csv`（key/column/type/说明），与本地字段映射分开：前者外部格式，后者旧表列名。

`python3 os/bin/crm_adapter.py export --target feishu` 出主表与登记台两个文件；Excel 输出含三工作表。`python3 os/bin/crm_adapter.py import --from 外部导出.csv --target feishu` 导回卡；登记台加 `--kind registry`，冲突只列待裁。

HubSpot 与自有 CRM（`own_crm`，按 `generic` 映射导出）不直连，仅出导入文件；飞书、Google Sheets 在配置凭证后可在线同步。`push`/`pull` 只在明确调用时联网：飞书环境变量 `FEISHU_APP_ID`/`FEISHU_APP_SECRET`/`FEISHU_TABLE_URL`；Google 用 `GOOGLE_SERVICE_ACCOUNT_JSON`（主人已有密钥文件路径）与 `GOOGLE_SHEET_ID`，授权库须已安装。Google 仅使用专用 CRM 工作表。凭证不写入任何输出文件；未配置明说「未配置在线同步，请用 export/import」。在线传输函数可替换，离线测试注入假实现。`push` 前先读远端检测冲突；返回成功仍应 `pull` 核对，不冒充平台身份已验证。
