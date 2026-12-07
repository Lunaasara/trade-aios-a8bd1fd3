#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。离线重建可安装的 CRM 空表与独立虚构示例。"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'engine/bin'))
import crm_store as crm

def build():
    folder=ROOT/'engine/templates/crm';folder.mkdir(parents=True,exist_ok=True)
    crm.write_csv(folder/'客户总表.csv',[])
    crm.write_csv(folder/'客户登记台.csv',[],crm.REGISTRY)
    crm.write_csv(folder/'监控清单.csv',[],[(x,x) for x in ['客户','官网','新品页','领英','关键词']])
    crm.write_csv(folder/'字段映射.csv',[{'表头':h,'英文键':k} for h,k in crm.FIELDS+crm.REGISTRY], [('表头','表头'),('英文键','英文键')])
    done=crm.write_workbook(folder/'客户总表.xlsx',[])
    print('CRM 模板：XLSX + CSV' if done else 'CRM 模板：CSV；无 openpyxl，安装时再检测')

if __name__=='__main__': build()
