---
name: intake
description: 盘点旧档、主人确认 CSV 后复制或移动归位、撤销与候选资料抽取。先归位后提炼；知识沉淀走 knowledge-distillation。
---
# 资料融入（读者：AI）

## 开工先做
先读 trade/流程卡.md 与 os/memory/profile.md。只扫描主人指定的旧文件夹；未经确认不执行 apply。

## 操作
1. `python3 os/bin/organize.py scan "<旧文件夹>"` 扫目录和每个文本前 30 行，输出 `trade/原始资料/_归位建议-<时间>.csv`。六格为客户、产品、报价、单证、认证、课程资料；拿不准为待定。建议不是已核事实。
2. 展示 CSV 的 source、category、destination、reason 给主人确认；确认的行将 confirmed 改为 yes，主人可以改分类和外贸舱内去向。
3. `python3 os/bin/organize.py apply "<确认后的CSV>"` 默认复制。只有主人明确要移动时加 `--move`。源哈希改变则停手重新扫描；同名加序号，不覆盖。
4. 核对 `trade/原始资料/_归位日志-<时间>.json`。需要撤销时 `python3 os/bin/organize.py undo "<日志>"`：移动的恢复源，复制的副本移入 _撤销；保全副本继续保留，不删除任何文件。
5. `python3 os/bin/profile_extract.py` 从原始资料及已归位产品、报价文本提取型号、品名、MOQ、交期到 `trade/company-profile/_抽取草稿.md`；源只读，不改正式档案。扫描与抽取均支持 PDF（优先 pdftotext，否则用可选 pypdf）、XLSX（可选 openpyxl）、CSV 和 DOCX（标准库 zipfile 读取 word/document.xml）。缺依赖时不中断，逐项说明未读类型并给出 `python3 -m pip install pypdf` 或 `python3 -m pip install openpyxl`；扫描版 PDF 无文字时提示先做 OCR（图像文字识别）。
6. 向主人列归位结果、待定、冲突和候选事实。确认后才可转入正式档案；待定资料不能对外引用。
