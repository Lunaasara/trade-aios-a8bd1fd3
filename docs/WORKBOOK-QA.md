# 工作簿质检（读者：两者）
修改前冻结基线；意料清单先行，逐格声明计划修改的值与链接；规则文件随簿走。全新工作簿无基线须注明，只检查内在一致性。格式轮发现内容错误只报不修，内容修订须主人决定；修订后同步总览、图表、计数与状态。

命令：`python3 os/bin/workbook_qa.py check 成品.xlsx --baseline 基线.xlsx --rules 规则.json --allow 意料.json`。全 PASS 才交付；缺 openpyxl 时明确跳过，不能冒充通过。客户总表生成器在保存成品前自动调用质量门。

规则键：banding（sheet/band_col/fill）、status_styles（sheet/col/map/companion）、assertions（equals/contains 或 count_where+target）、row_heights（sheet/chars）、plaintext_urls（sheet/col）。allow 的 value_changes/link_changes 为「表名!单元格」清单；target_hygiene_allow/plaintext_url_allow 必须逐格列，不接受全簿放行。

检查内链 location 是否正确、外链目标卫生、基线值与链接双向差分、斑马空洞与溢出、状态样式与伴随列双向一致、派生计数、长文本固定行高、纯文本网址。纯文本网址检查按列启用；URL 规范化由数据录入负责，质检不猜地址。视觉仍需人工核宽度、冻结、筛选和打印；机器全过不冒充内容事实正确。
