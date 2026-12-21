#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。离线自测：所有业务写入都落在 仓内 .tmp-test/ 创建的测试实例中。"""
import ast
import datetime as dt
import json
import importlib.util
import os
import re
import shlex
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest import mock

from v03_suite import make_valid_customer_delivery

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
PASSED = 0
FAILED = 0


def verify(name, condition, detail=''):
    global PASSED, FAILED
    if condition:
        PASSED += 1
        print('通过｜' + name)
    else:
        FAILED += 1
        print('失败｜' + name + ('｜' + detail if detail else ''))


def run(instance, script, *args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1')
    return subprocess.run([sys.executable, '-B', str(instance / 'os' / 'bin' / (script + '.py')),
                           *map(str, args)], cwd=str(instance), env=env,
                          text=True, encoding='utf-8', stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=60)


def expect(name, result, code=0, includes=()):
    text = result.stdout + result.stderr
    verify(name, result.returncode == code and all(s in text for s in includes), text.strip())


def snapshot(instance):
    return {str(p.relative_to(instance)): (p.read_bytes(), p.stat().st_mtime_ns)
            for p in instance.rglob('*') if p.is_file()}


def approved_prices(currency='USD', amount='128.50', expiry='2099-12-31', approval='已批准'):
    return ('| 型号/配置 | 数量条件 | 币种 | 单价 | 贸易术语及地点 | 批准状态 | 有效期 |\n'
            '|---|---|---|---|---|---|---|\n'
            f'| CD-20 标准配置 | 260 台 | {currency} | {amount} | EXW Factory | {approval} | {expiry} |\n')


def make_instance(path):
    shutil.copytree(ROOT / 'engine' / 'bin', path / 'os' / 'bin')
    profile = path / 'trade' / 'company-profile'
    profile.mkdir(parents=True)
    for name, text in {
        'product-master.md': '# 产品主表\n- CD-20\n',
        'price-tiers.md': approved_prices(),
        'company-basics.md': '# 公司\n我方域名: example-hardware.test\n',
        'caliber-table.md': '## 禁说表述\n- re: lifetime warranty\n\n## 其他\n- re: not forbidden here\n',
    }.items():
        (profile / name).write_text(text, encoding='utf-8')


def edit_card(instance, name, **changes):
    for path in (instance / 'trade' / 'clients').glob('*.md'):
        if path.name.casefold() == 'readme.md' or not path.is_file():
            continue
        text = path.read_text(encoding='utf-8')
        if not text.startswith('---'):
            continue
        if '\nname: ' + name + '\n' not in text:
            continue
        lines = text.splitlines()
        end = lines.index('---', 1)
        for i in range(1, end):
            key = lines[i].split(':', 1)[0]
            if key in changes:
                lines[i] = key + ': ' + changes[key]
        path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        return path
    raise AssertionError('测试客户卡未找到：' + name)


def suite(instance):
    today = dt.date.today().isoformat()
    old = (dt.date.today() - dt.timedelta(days=10)).isoformat()
    future = (dt.date.today() + dt.timedelta(days=5)).isoformat()
    expect('空实例早报只输出一句话', run(instance, 'morning_brief'), includes=('今天没有要你处理的事',))
    verify('空早报无多余行', run(instance, 'morning_brief').stdout == '健康：未体检｜Muse：未启用\n今天没有要你处理的事\n')
    expect('找不到卡提示先建卡', run(instance, 'customer', 'show', '不存在'), 1, ('new',))
    expect('新建客户', run(instance, 'customer', 'new', '海蓝采购', '--domain', 'buyer.test', '--country', '英国', '--channel', 'email'))
    expect('重复客户不会覆盖', run(instance, 'customer', 'new', '海蓝采购'), 1)
    expect('按域名模糊查卡', run(instance, 'customer', 'show', 'buyer'), includes=('name: 海蓝采购', 'last_touch: \n'))
    expect('记录触点及跟进信息', run(instance, 'customer', 'log', '海蓝', '客户问 CD-20 的价格', '--ch', 'whatsapp', '--ball', 'us', '--stage', 'inquiry', '--evidence', '客户原文询价', '--next', '核实报价', '--due', today))
    expect('触点字段与流水已保存', run(instance, 'customer', 'show', '海蓝采购'), includes=('last_touch: ' + today, 'stage: inquiry', 'next_action: 核实报价', '- ' + today + '｜whatsapp｜客户问 CD-20 的价格'))
    before = snapshot(instance)
    expect('非法日期拒绝写入', run(instance, 'customer', 'log', '海蓝', '坏日期', '--ch', 'email', '--due', '2026-02-30'), 2, ('日期',))
    verify('非法日期没有改动文件', snapshot(instance) == before)
    expect('日期必须补齐位数', run(instance, 'customer', 'promise', '海蓝', '报价', '--due', '2026-1-2'), 2)
    expect('非法渠道报错', run(instance, 'customer', 'log', '海蓝', '沟通', '--ch', 'fax'), 2, ('选项不正确',))
    expect('记录承诺', run(instance, 'customer', 'promise', '海蓝', '核实价格|再答复', '--due', today))
    ledger = instance / 'os' / 'memory' / 'commitments.md'
    verify('承诺表头与转义正确', '| 承诺 | 对象 | 日期 | 来源 | 状态 |' in ledger.read_text() and '&#124;' in ledger.read_text())
    expect('承诺更新下一步和球权', run(instance, 'customer', 'show', '海蓝'), includes=('next_action: 核实价格|再答复', 'next_due: ' + today, 'ball: us'))
    expect('今日包含到期承诺及跟进', run(instance, 'customer', 'today'), includes=('到期承诺', '核实价格|再答复', '今天该跟谁', '轮到我方处理'))
    expect('追加未来承诺', run(instance, 'customer', 'promise', '海蓝', '未来动作', '--due', future))
    verify('承诺追加没有覆盖历史', ledger.read_text().count('| 待完成 |') == 2)
    sys.path.insert(0, str(instance / 'os/bin'))
    spec = importlib.util.spec_from_file_location('customer_under_test', instance / 'os' / 'bin' / 'customer.py')
    customer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(customer)
    path, data, body = customer.find_card('海蓝采购')
    previous_card, previous_ledger = path.read_bytes(), ledger.read_bytes()
    try:
        with mock.patch.object(customer.os, 'replace', side_effect=OSError('模拟替换失败')):
            customer.save_card(path, data, '新正文')
    except OSError:
        pass
    verify('客户卡替换失败保留原数据', path.read_bytes() == previous_card and not list(path.parent.glob('.*')))
    try:
        with mock.patch.object(customer, 'save_card', side_effect=OSError('模拟客户卡不可写')):
            customer.save_promise(path, data, body, '不可写时不残留承诺', today)
    except OSError:
        pass
    verify('承诺写入中途失败会回退台账', ledger.read_bytes() == previous_ledger and path.read_bytes() == previous_card)
    text = ledger.read_text().replace('| 待完成 |', '| 已完成 |', 1)
    ledger.write_text(text)
    verify('已完成承诺不再报到期', '核实价格|再答复' not in run(instance, 'customer', 'today').stdout)
    expect('新建同前缀客户', run(instance, 'customer', 'new', '海蓝集团', '--domain', 'group.test'))
    expect('模糊匹配多卡要求全名', run(instance, 'customer', 'show', '海蓝'), 1, ('请写全名', '海蓝集团', '海蓝采购'))
    expect('全名仍可精准匹配', run(instance, 'customer', 'show', '海蓝采购'), includes=('name: 海蓝采购',))
    expect('列出全部客户', run(instance, 'customer', 'list'), includes=('2 张', '海蓝采购', '海蓝集团'))
    edit_card(instance, '海蓝集团', last_touch=old, ball='them')
    expect('超过阈值未触达会提醒', run(instance, 'customer', 'today'), includes=('超过 7 天未触达',))
    verify('较长阈值不提醒', '海蓝集团' not in run(instance, 'customer', 'today', '--stale-days', '20').stdout)
    edit_card(instance, '海蓝集团', stage='dormant')
    verify('休眠客户不因未触达超期', '海蓝集团' not in run(instance, 'customer', 'today').stdout)
    edit_card(instance, '海蓝集团', next_due=today)
    verify('休眠客户明确到期动作仍提醒', '海蓝集团' in run(instance, 'customer', 'today').stdout)
    edit_card(instance, '海蓝集团', stage='lost', ball='us')
    verify('流失客户排除今日名单', '海蓝集团' not in run(instance, 'customer', 'today').stdout)
    expect('负数跟进阈值报错', run(instance, 'customer', 'today', '--stale-days', '-1'), 2)

    def send(text, to='alex@buyer.test', client='海蓝采购', *extra):
        return run(instance, 'pre_send_check', '--text', text, '--client', client, '--to', to, '--mode', 'quote', *extra)
    prior = edit_card(instance, '海蓝采购', last_touch=old).read_text()
    expect('草稿只记工作记录', run(instance, 'customer', 'note', '海蓝采购', '已起草待人审'))
    expect('第二次 note 只追加', run(instance, 'customer', 'note', '海蓝采购', '修改草稿'))
    shown = run(instance, 'customer', 'show', '海蓝采购').stdout
    verify('note 保留 last_touch 与完整头部', shown.split('---')[1] == prior.split('---')[1] and 'last_touch: ' + old in shown)
    verify('note 保留触点且只建一个工作记录节', shown.count('## 工作记录') == 1 and '已起草待人审' in shown and '修改草稿' in shown and '客户问 CD-20 的价格' in shown)
    edit_card(instance, '海蓝采购', last_touch=today)
    expect('公开帖无收件人只给收件检查 INFO', run(instance, 'pre_send_check', '--text', 'See our tools.', '--mode', 'inquiry', '--json'), includes=('INFO', '未提供 --to', 'PASS'))
    expect('询盘价格阻断', run(instance, 'pre_send_check', '--text', 'CD-20 is USD 128.50.'), 1, ('询盘/聊天草稿不应含价格',))
    sys.path.insert(0, str(instance / 'os/bin'))
    pspec = importlib.util.spec_from_file_location('precheck_under_test', instance / 'os/bin/pre_send_check.py')
    precheck = importlib.util.module_from_spec(pspec)
    pspec.loader.exec_module(precheck)
    original_read = precheck.profile_text
    with mock.patch.object(precheck, 'price_text', side_effect=AssertionError('询盘不得访问 price_file')):
        precheck.check('CD-20 is USD 128.50.', mode='inquiry')
    with mock.patch.object(precheck, 'profile_text', side_effect=lambda name, **kwargs: (_ for _ in ()).throw(AssertionError('询盘读了价目')) if name == 'price-tiers.md' else original_read(name, **kwargs)):
        precheck.check('CD-20 is USD 128.50.', mode='inquiry')
    verify('询盘含价也完全不读价目', True)
    price_path = instance / 'trade/company-profile/price-tiers.md'
    price_path.write_text('| AG-115 | USD 999 |\n| CD-20 | USD 18.60 | 示例 |\n| CD-20 | GBP 999 | demo |\n| CD-20 | EUR 999 | 非真实 |\n| CD-20 | USD 128.50 |\n')
    for currency in ['USD', 'US$', '$', 'EUR', '€', 'GBP', '£', 'RMB', 'CNY', '¥']:
        for text in [f'CD-20 is {currency} 999.', f'CD-20 is 999 {currency}.']:
            expect('货币前后置复核 ' + text, send(text), 1, ('需复核',))
    expect('不同型号不能套价', send('CD-20 USD 999'), 1, ('未找到同一行',))
    expect('演示价不能通过', send('CD-20 USD 18.60'), 1, ('未找到同一行',))
    expect('无型号价格要求复核', send('USD 128.50'), 1, ('未找到同一行',))
    for business in ['Delivery in 7 days.', 'Delivery in 2 weeks.', 'Lead time is pending.', 'Ships within 7 days.', 'Ships within 7 working days.', 'Lead-time: 7 days.', 'leadtime 2 weeks', 'Terms: net 30.', 'NET 60', 'net-30', 'Terms apply.', 'CE compliant.', 'FCC-compliant.', 'RoHS conform.', 'Conforms to CE.', 'Conformity with RoHS.', 'Payment is due on receipt.', 'T/T', 'L/C', 'Deposit required.', 'Our CD-20 is CE certified.', 'UL approved.', 'Approved RoHS.', '交期', '付款', '认证']:
        expect('业务字段人审 ' + business, send(business), 1, ('需复核',))
    for placeholder in ['[Name]', '[MOQ]']:
        expect('方括号占位阻断 ' + placeholder, send('Hello ' + placeholder), 1, ('已拦截',))
    price_path.write_text(approved_prices() + '| AG-115 标准配置 | 260 台 | EUR | 99 | EXW Factory | 已批准 | 2099-12-31 |\n')
    expect('币种单价分列仍匹配', send('CD-20 USD 128.50'), includes=('PASS',))
    expect('数量不能被误当单价', send('CD-20 USD 260'), 1, ('需复核',))
    expect('不同币种不可套价', send('CD-20 EUR 128.50'), 1, ('需复核',))
    expect('同一行不同型号逐个验证', send('CD-20 and AG-115 USD 128.50'), 1, ('需复核',))
    for currency in ['USD', 'US$', '$', 'EUR', '€', 'GBP', '£', 'RMB', 'CNY', '¥']:
        price_path.write_text(approved_prices(currency))
        expect('登记货币识别 ' + currency, send('CD-20 ' + currency + '128.50'), includes=('PASS',))
        expect('登记后置货币识别 ' + currency, send('CD-20 128.50 ' + currency), includes=('PASS',))
    price_path.write_text(approved_prices())
    for marker in ['# DEMO ONLY - not approved', '# 演示价目', '> 示例，非真实', '<!-- demo only -->']:
        price_path.write_text(marker + '\n' + approved_prices())
        expect('文件级演示标记继承 ' + marker, send('CD-20 USD 128.50'), 1, ('需复核',))
    price_path.write_text('# DEMO ONLY - not approved\n| CD-20 | USD 128.50 |\n')
    expect('审查原始演示反例', send('CD-20 is USD 128.50.'), 1, ('需复核',))
    for field in ['批准状态', '有效期', '数量条件', '贸易术语及地点']:
        lines = approved_prices().splitlines()
        headers = [c.strip() for c in lines[0].strip('|').split('|')]
        index = headers.index(field)
        for missing_column in [False, True]:
            rows = [[c.strip() for c in line.strip('|').split('|')] for line in lines]
            if missing_column:
                for row in rows: row.pop(index)
            else:
                rows[2][index] = ''
            price_path.write_text('\n'.join('| ' + ' | '.join(row) + ' |' for row in rows))
            expect('价目缺项复核 ' + field + str(missing_column), send('CD-20 USD 128.50'), 1, ('需复核',))
    for expiry, approval in [('2000-01-01', '已批准'), ('bad-date', '已批准'), ('2099-12-31', '待批准'), ('2099-12-31', 'not approved')]:
        price_path.write_text(approved_prices(expiry=expiry, approval=approval))
        expect('无效日期或审批复核 ' + expiry + approval, send('CD-20 USD 128.50'), 1, ('需复核',))
    price_path.write_text((ROOT / 'trade/company-profile/price-tiers.md').read_text() + '| CD-20 标准配置 | 260 台 | USD | 128.50 | EXW Factory | 标准箱 | 2099-12-31 | 审批原件编号 A | 已批准 | 有效 |\n')
    expect('保留原模板说明的真实填表仍可匹配', send('CD-20 USD 128.50'), includes=('PASS',))
    price_path.write_text(approved_prices())
    clean = 'Hi Alex, CD-20 is USD 128.50. Which color do you prefer?'
    before = snapshot(instance)
    expect('干净草稿通过', send(clean), includes=('PASS',))
    for name, draft, to, level in [
        ('保证承诺拦截', 'We guarantee results.', 'alex@buyer.test', '已拦截'),
        ('占位内容拦截', 'Delivery: TBD', 'alex@buyer.test', '已拦截'),
        ('错误域名拦截', clean, 'alex@wrong.test', '已拦截'),
        ('未登记价格复核', 'CD-20 is USD 999.00.', 'alex@buyer.test', '需复核'),
        ('型号后缀数字不可当作价格', 'CD-20 is USD 20.', 'alex@buyer.test', '需复核'),
        ('公司禁语拦截', 'Includes lifetime warranty.', 'alex@buyer.test', '已拦截'),
        ('未知型号复核', 'Try XY-99.', 'alex@buyer.test', '需复核'),
        ('型号后缀不可截断后放行', 'Try CD-20-PRO.', 'alex@buyer.test', '需复核'),
        ('免费邮箱复核', clean, 'alex@gmail.com', '需复核'),
        ('多收件人逐个核对', clean, 'alex@buyer.test, cc@wrong.test', '已拦截'),
        ('防相似域名绕过', clean, 'alex@buyer.test.evil.test', '已拦截'),
        ('无出处比例复核', 'Defect rate <1%, success 99%.', 'alex@buyer.test', '需复核'),
        ('无出处质保复核', '2 years warranty.', 'alex@buyer.test', '需复核'),
        ('英文套话复核', 'Just following up on this.', 'alex@buyer.test', '需复核'),
        ('附件状态拦截', 'The document is attached.', 'alex@buyer.test', '已拦截'),
        ('发货日期承诺拦截', 'We will ship by 2026-12-31.', 'alex@buyer.test', '已拦截'),
        ('中文承诺拦截', '保证独家，包退包赔，已发货，见附件。', 'alex@buyer.test', '已拦截'),
    ]:
        expect(name, send(draft, to), 1, ('NEEDS-REVIEW', level))
    for token in ['【客户】', '{{name}}', '<NAME>', '[DATE]', 'TODO', 'XXX', '待补', '待填', '待确认', '待核', '___', 'placeholder', 'Lorem ipsum']:
        expect('未完成内容拦截：' + token, send('Hello ' + token), 1, ('NEEDS-REVIEW',))
    expect('排除公司内部域名', send(clean, 'alex@buyer.test, me@example-hardware.test'), includes=('PASS', '已排除'))
    expect('常见缩写不误判型号', send('CE FCC FOB CIF EXW DDP MOQ PI PO AQL 40HQ'), includes=('PASS',))
    expect('只读取禁说表述节', send('not forbidden here'), includes=('PASS',))
    expect('草稿为空报用法错误', send(''), 2, ('不能为空',))
    expect('非法邮箱报用法错误', send(clean, 'broken'), 2, ('邮箱格式',))
    result = send(clean, 'alex@buyer.test', '海蓝采购', '--json')
    payload = json.loads(result.stdout)
    verify('机器输出包含五道检查', result.returncode == 0 and payload['status'] == 'PASS' and {r['gate'] for r in payload['checks']} == {1, 2, 3, 4, 5})
    verify('发送检查全程只读', snapshot(instance) == before)
    expect('无客户卡要求复核', send(clean, client='未知公司'), 1, ('NEEDS-REVIEW', 'new'))
    expect('建立无域名客户', run(instance, 'customer', 'new', '无域名客户'))
    expect('卡无域名复核', send('Hello Alex', client='无域名客户'), 1, ('没有登记域名',))
    draft_path = instance / 'draft.txt'
    draft_path.write_text(clean, encoding='utf-8')
    expect('从文件检查草稿', run(instance, 'pre_send_check', '--file', draft_path, '--mode', 'quote', '--client', '海蓝采购', '--to', 'alex@buyer.test'), includes=('PASS',))
    expect('互斥草稿参数报错', send(clean, 'alex@buyer.test', '海蓝采购', '--file', draft_path), 2)
    expect('缺少草稿文件报错', run(instance, 'pre_send_check', '--file', instance / 'missing.txt', '--client', '海蓝采购', '--to', 'alex@buyer.test'), 2)
    caliber = instance / 'trade' / 'company-profile' / 'caliber-table.md'
    caliber.write_text('## 禁说表述\n- re: [\n', encoding='utf-8')
    expect('坏正则不会默默放行', send(clean), 1, ('规则无效',))
    caliber.write_text('## 禁说表述\n- re: lifetime warranty\n', encoding='utf-8')

    expect('CIF 缺运费说明缺项', run(instance, 'quote_calc', '--term', 'CIF', '--unit-price', '100', '--qty', '10', '--inland', '20'), 2, ('--freight',))
    for value in ['-1', 'NaN', 'Infinity', '-Infinity']:
        expect('拒绝非法金额 ' + value, run(instance, 'quote_calc', '--term', 'EXW', '--unit-price=' + value, '--qty', '10'), 2)
    expect('缺单价明确报错', run(instance, 'quote_calc', '--term', 'EXW', '--qty', '10'), 2, ('缺少必填参数', '--unit-price'))
    expect('数量必须为正', run(instance, 'quote_calc', '--term', 'EXW', '--unit-price', '100', '--qty', '0'), 2)
    expect('数量不能为小数', run(instance, 'quote_calc', '--term', 'EXW', '--unit-price', '100', '--qty', '1.5'), 2)
    before = snapshot(instance)
    expect('FOB 正常分项与单价', run(instance, 'quote_calc', '--term', 'FOB', '--unit-price', '100', '--qty', '10', '--inland', '20'), includes=('合计：1020.00 USD', '每件单价：102.0000 USD', '过 L2 人审'))
    expect('费用显式零有效', run(instance, 'quote_calc', '--term', 'FOB', '--unit-price', '100', '--qty', '10', '--inland', '0'), includes=('合计：1000.00 USD',))
    expect('EXW 无额外费用', run(instance, 'quote_calc', '--term', 'EXW', '--unit-price', '100', '--qty', '10'), includes=('合计：1000.00 USD',))
    expect('CFR 含运输费', run(instance, 'quote_calc', '--term', 'CFR', '--unit-price', '100', '--qty', '10', '--inland', '20', '--freight', '80'), includes=('合计：1100.00 USD',))
    expect('CIF 反算保险', run(instance, 'quote_calc', '--term', 'CIF', '--unit-price', '100', '--qty', '10', '--inland', '20', '--freight', '80'), includes=('保险费（按最终发票额的 110% 投保）：3.64 USD', '合计：1103.64 USD'))
    expect('拒绝导致分母非正的保险费率', run(instance, 'quote_calc', '--term', 'CIF', '--unit-price', '100', '--qty', '10', '--inland', '20', '--freight', '80', '--insurance-rate', '1'), 2)
    expect('DAP 需目的地费', run(instance, 'quote_calc', '--term', 'DAP', '--unit-price', '100', '--qty', '10', '--inland', '20', '--freight', '80'), 2, ('--dest-charges',))
    expect('DDP 需关税率', run(instance, 'quote_calc', '--term', 'DDP', '--unit-price', '100', '--qty', '10', '--inland', '20', '--freight', '80', '--dest-charges', '50'), 2, ('--duty-rate',))
    expect('DAP 正常算账', run(instance, 'quote_calc', '--term', 'DAP', '--unit-price', '100', '--qty', '10', '--inland', '20', '--freight', '80', '--dest-charges', '50'), includes=('合计：1150.00 USD',))
    expect('DDP 正常算账', run(instance, 'quote_calc', '--term', 'DDP', '--unit-price', '100', '--qty', '10', '--inland', '20', '--freight', '80', '--dest-charges', '50', '--duty-rate', '0.1'), includes=('合计：1260.00 USD',))
    expect('人民币单价换算外币', run(instance, 'quote_calc', '--term', 'EXW', '--unit-price', '720', '--qty', '10', '--fx', '7.2'), includes=('合计：1000.00 USD', '1 USD = 7.2 人民币'))
    expect('零汇率拒绝', run(instance, 'quote_calc', '--term', 'EXW', '--unit-price', '720', '--qty', '10', '--fx', '0'), 2)
    expect('有效期按天计算', run(instance, 'quote_calc', '--term', 'EXW', '--unit-price', '100', '--qty', '10', '--valid-days', '5'), includes=('报价有效期截止日：' + future,))
    verify('报价只算不存', snapshot(instance) == before)

    feedback = instance / 'os' / 'memory' / 'feedback'
    feedback.mkdir(parents=True)
    content = '---\ntag: 报价邮件\n---\n# 纠正\n报价邮件简短\n'
    (feedback / '2020-01-01-old.md').write_text(content, encoding='utf-8')
    (feedback / (today + '-new.md')).write_text(content, encoding='utf-8')
    result = run(instance, 'correction', 'search', '报价邮件')
    verify('纠正搜索同分新卡在前', result.returncode == 0 and result.stdout.index(today + '-new.md') < result.stdout.index('2020-01-01-old.md'))
    (feedback / '2019-01-01-score.md').write_text(content + '报价邮件\n' * 5, encoding='utf-8')
    result = run(instance, 'correction', 'search', '报价邮件')
    verify('纠正搜索仍优先按分数', result.stdout.index('2019-01-01-score.md') < result.stdout.index(today + '-new.md'))
    pending = instance / 'os' / 'pending-merges.md'
    pending.write_text('# 待合并更新\n\n- 【安全类】os/kernel/a.md → 新版在 os/kernel/a.md.new\n- 【普通】os/bin/a.py → 新版在 os/bin/a.py.new\n', encoding='utf-8')
    expect('早报统计本周新增与未合并', run(instance, 'morning_brief'), includes=('本周新增纠正卡：1 张', '未合并更新：2 份', '海蓝采购'))
    pending.write_text('- [ ] os/a.md.new\n- [x] os/b.md.new\n', encoding='utf-8')
    expect('早报不计已勾选更新', run(instance, 'morning_brief'), includes=('未合并更新：1 份',))
    pending.write_text('现在共有 2 份待合并\n- [x] os/a.md.new\n- [x] os/b.md.new\n', encoding='utf-8')
    expect('全部勾选后不采用旧汇总数', run(instance, 'morning_brief'), includes=('未合并更新：0 份',))
    # 停止联系不冒充触达，也不再出现在承诺或跟进列表。
    expect('停止联系', run(instance, 'customer', 'stop', '海蓝采购'))
    expect('停止标记及内部记录', run(instance, 'customer', 'show', '海蓝采购'), includes=('do_not_contact: yes', '已标记停止联系', 'last_touch: ' + today))
    verify('停止客户排除今日', '海蓝采购' not in run(instance, 'customer', 'today').stdout)
    expect('发送检查拦截停止联系客户', send(clean), 1, ('停止联系',))
    expect('停止另一个客户', run(instance, 'customer', 'stop', '无域名客户'))
    feedback_files = list(feedback.glob('*.md'))
    for path in feedback_files:
        path.unlink()
    pending.write_text('现在没有待合并的更新，全部文件都是最新版。\n', encoding='utf-8')
    verify('事项处理完早报恢复一句话', run(instance, 'morning_brief').stdout == '健康：未体检｜Muse：未启用\n今天没有要你处理的事\n')
    for script in ['customer.py', 'pre_send_check.py', 'quote_calc.py', 'morning_brief.py', 'correction.py']:
        ast.parse((ROOT / 'engine' / 'bin' / script).read_text(encoding='utf-8'), feature_version=(3, 9))
    verify('脚本语法兼容 Python 3.9', True)
    verify('外贸版已移除内容带货计算器', not (ROOT / 'engine' / 'bin' / 'unit_econ.py').exists())
    verify('保留 Drive 保护工具', (ROOT / 'engine' / 'bin' / 'drive_guard.py').is_file())
    # 直接执行技能中的全部独立命令，验证参数形态，不触碰真实客户。
    run(instance, 'customer', 'new', '示例客户', '--domain', 'buyer.test')
    (instance / 'draft.txt').write_text('Thanks for the details.', encoding='utf-8')
    commands = set()
    for path in (ROOT / 'engine/skills').rglob('*.md'):
        content = path.read_text(encoding='utf-8')
        commands.update(re.findall(r'`(python3 os/bin/(?:pre_send_check|customer|quote_calc)\.py[^`\n]*)`', content))
        commands.update(re.findall(r'^(python3 os/bin/(?:pre_send_check|customer|quote_calc)\.py[^\n]*)$', content, re.M))
    for command in sorted(commands):
        parts = shlex.split(command)
        # 文档占位符必须用隔离测试实例的真实值填入，不能把模板日期交给日期解析器。
        placeholders = {'<业务部代号>': 'trade', '<客户名>': '示例客户', '<客户域名>': 'buyer.test',
                        '<YYYY-MM-DD>': future, '<草稿文件路径>': 'draft.txt',
                        '<收件人邮箱>': 'buyer@buyer.test', '<贸易术语>': 'EXW',
                        '<已批单价>': '18.60', '<数量>': '260'}
        parts = [placeholders.get(value, value) for value in parts]
        result = run(instance, Path(parts[1]).stem, *parts[2:])
        verify('技能命令参数有效：' + command, result.returncode in (0, 1), result.stdout + result.stderr)



def installed_suite(instance):
    """从真实安装入口验收，避免手搭假实例漏掉安装器生成的说明文件。"""
    def install(*extra):
        return subprocess.run(
            [sys.executable, '-B', str(ROOT / 'install' / 'setup.py'),
             '--answers', str(ROOT / 'examples' / 'trade-answers.example.json'),
             '--target', str(instance), *extra], cwd=str(ROOT),
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1'),
            text=True, encoding='utf-8', stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, timeout=60)

    expect('外贸版真实全新安装成功', install())
    import build_zero_install
    adapter_spec = importlib.util.spec_from_file_location('knowledge_adapter', ROOT / 'install/setup.py')
    adapter = importlib.util.module_from_spec(adapter_spec)
    adapter_spec.loader.exec_module(adapter)
    for layer in build_zero_install.SELECTION:
        sources = list((ROOT / 'engine/knowledge' / layer).glob('*.md'))
        deployed = instance / 'trade/knowledge' / layer
        verify('知识分层部署并保留正文 ' + layer,
               deployed.is_dir() and all((deployed / p.name).is_file() and
               (deployed / p.name).read_text() == adapter.instance_paths(p.read_text()) for p in sources))
    for query in ('压价', '信用证', '样品'):
        expect('全新安装知识检索 ' + query, run(instance, 'kb_lookup', query, '--layer', 'all', '-n', '5'),
               includes=('路径：trade/knowledge/',))
    for name in ('ft-alibaba-ops', 'ft-product-visual', 'goal-shaping', 'jiejian-buqiang', 'skill-intake', 'goal-runner'):
        verify('新技能真实安装 ' + name, (instance / 'os/skills' / name / 'SKILL.md').is_file())
    expect('全新安装健康自检', subprocess.run(
        [sys.executable, '-B', str(instance / 'os/tests/selfcheck.py')],
        cwd=instance, capture_output=True, text=True, timeout=60))
    verify('默认 price_file 保存正确', json.loads((instance / 'os/answers.json').read_text())['price_file'] == 'trade/company-profile/price-tiers.md')
    # 不调用 Git：核对生成规则对这些目录的覆盖，且无后续否定规则重开目录。
    rules = (instance / '.gitignore').read_text().splitlines()
    for directory in ['trade']:
        rule = directory + '/'
        verify('默认忽略业务目录 ' + rule, rule in rules and not any(
            line.startswith('!') and (directory in line or line in ('!*', '!*/', '!**'))
            for line in rules[rules.index(rule) + 1:]))
    for rel in ['trade/outputs/quotes/Buyer/draft.md', 'trade/outputs/pi/Buyer/pi.md', 'trade/outputs/contracts/draft.md']:
        file = instance / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text('private business result\n')
        verify('业务成品落在默认忽略目录 ' + rel, 'trade/' in rules and file.relative_to(instance).parts[0] == 'trade')

    manifest = json.loads((ROOT / 'install' / 'seeds' / 'manifest.json').read_text(encoding='utf-8'))
    entries = manifest['cards']
    feedback = instance / 'os' / 'memory' / 'feedback'
    verify('全新安装 feedback 卡数等于 manifest 卡数',
           len(list(feedback.glob('*.md'))) == len(entries))
    verify('全新安装种子逐张与源文件一致', all(
        (instance / e['target']).is_file()
        and (instance / e['target']).read_bytes() == (ROOT / 'install' / 'seeds' / e['file']).read_bytes()
        for e in entries))
    state_path = instance / 'os' / '.seeds-installed.json'
    state = json.loads(state_path.read_text(encoding='utf-8'))
    verify('全新安装种子账本记录完整', state == {
        e['id']: {'sha256': e['sha256'], 'target': e['target']} for e in entries})

    clients = instance / 'trade' / 'clients'
    readme = clients / 'README.md'
    verify('安装器生成 clients README', readme.is_file())
    readme_bytes = readme.read_bytes()
    # 覆盖普通说明、空文件和前面有空行的非客户卡。
    for name, text in {'说明.md': '# 说明\n', '空白.md': '',
                       '笔记.md': '\n---\nname: 不是客户卡\n---\n'}.items():
        (clients / name).write_text(text, encoding='utf-8')
    customer = '安装回归客户'
    today = dt.date.today().isoformat()
    expect('安装实例含 README 时正常 new', run(instance, 'customer', 'new', customer,
           '--domain', 'install-regression.test'))
    expect('安装实例含 README 时正常 log', run(instance, 'customer', 'log', customer,
           '已收到需求', '--ch', 'email', '--ball', 'us', '--next', '回复需求', '--due', today))
    expect('安装实例含 README 时正常 show', run(instance, 'customer', 'show', customer),
           includes=('已收到需求', 'last_touch: ' + today))
    expect('安装实例含 README 时正常 today', run(instance, 'customer', 'today'),
           includes=(customer, '回复需求'))
    expect('客户列表跳过所有非卡文件', run(instance, 'customer', 'list'), includes=('客户卡共 1 张',))
    expect('安装实例早报复用过滤后的客户卡', run(instance, 'morning_brief'), includes=(customer, '回复需求'))
    expect('安装实例发送检查正常匹配客户卡', run(instance, 'pre_send_check',
           '--client', customer, '--to', 'buyer@install-regression.test', '--text', 'Thanks for the details.'),
           includes=('PASS',))
    verify('客户工具未修改安装器说明', readme.read_bytes() == readme_bytes)
    readme.write_text('---\n这是说明，不是客户卡\n', encoding='utf-8')
    expect('README 即使以分隔符开头也跳过', run(instance, 'customer', 'list'), includes=('客户卡共 1 张',))
    readme.write_bytes(readme_bytes)
    broken = clients / '损坏客户卡.md'
    broken.write_text('---\nname: 损坏客户卡\n', encoding='utf-8')
    expect('真实客户卡头损坏仍报错', run(instance, 'customer', 'list'), 1, ('头部格式不完整', '损坏客户卡.md'))
    broken.unlink()

    seed = instance / entries[0]['target']
    official = seed.read_bytes()
    modified = official + '\n成员改过的种子内容\n'.encode('utf-8')
    seed.write_bytes(modified)
    own_card = feedback / 'member-own-card.md'
    own_card.write_text('成员自建纠正卡\n', encoding='utf-8')
    before_clients = {p.name: p.read_bytes() for p in clients.glob('*.md')}
    expect('外贸版升级成功', install('--upgrade'))
    side = seed.with_name(seed.name + '.new')
    verify('升级保留用户改稿', seed.read_bytes() == modified)
    verify('官方种子另存待合并稿', side.read_bytes() == official)
    verify('种子待合并已登记', str(side.relative_to(instance)) in (instance / 'os/pending-merges.md').read_text())
    verify('升级保留自建纠正卡', own_card.read_text(encoding='utf-8') == '成员自建纠正卡\n')
    verify('升级保留客户卡和说明', before_clients == {p.name: p.read_bytes() for p in clients.glob('*.md')})
    side.write_text('用户已有留存稿\n')

    managed_cases = ['os/kernel/frontdoor.md', 'os/kernel/trade-rules.md']
    originals = {}
    for rel in managed_cases:
        body = instance / rel
        originals[rel] = body.read_bytes()
        body.write_bytes(originals[rel] + b'\nuser modified\n')
        body.with_name(body.name + '.new').write_text('unique older pending content\n')
    expect('重复升级成功', install('--upgrade'))
    registry = json.loads((instance / 'os/pending-merges.json').read_text())
    for rel in managed_cases + [str(seed.relative_to(instance))]:
        body = instance / rel
        sides = list(body.parent.glob(body.name + '*.new'))
        verify('正文和每份留存稿准确映射 ' + rel, len(sides) >= 2 and all(
            any(e['file'] == rel and e['new_file'] == str(side.relative_to(instance)) for e in registry)
            for side in sides))
        verify('所有映射指向存在的正文 ' + rel, all((instance / e['file']).is_file() for e in registry))
    verify('根目录及内核留存稿均标为安全类', all(e['security'] for e in registry if e['file'] in managed_cases))
    for rel in managed_cases:
        body = instance / rel
        body.write_bytes(originals[rel])
    expect('恢复官方正文再升级', install('--upgrade'))
    for rel in managed_cases:
        body = instance / rel
        verify('官方正文相同不删唯一留存稿 ' + rel,
               body.with_name(body.name + '.new').read_text() == 'unique older pending content\n')

    verify('已有待合并稿不覆盖', side.read_text() == '用户已有留存稿\n')
    verify('新版加时间戳留存', any(p.read_bytes() == official for p in seed.parent.glob(seed.name + '.*.new')))
    for rel in managed_cases:
        expect('确认时间戳稿已合入正文 ' + rel, subprocess.run(
            [sys.executable, '-B', str(ROOT / 'install/setup.py'), '--target', str(instance), '--ack-merge', rel],
            capture_output=True, text=True, timeout=60), includes=('已承认合并',))
        body = instance / rel
        verify('确认合并仍保留唯一旧稿 ' + rel, body.with_name(body.name + '.new').read_text() == 'unique older pending content\n')
        verify('确认合并仅清理正文相同的时间戳稿 ' + rel, not list(body.parent.glob(body.name + '.*.new')))
    seed.write_bytes(modified + b'\nsecond edit\n')
    state_path.unlink()
    expect('种子账本缺失仍可升级', install('--upgrade'))
    verify('缺账本按用户正文保护', seed.read_bytes() == modified + b'\nsecond edit\n')
    expect('账本重建后再次升级', install('--upgrade'))
    verify('重建后仍保留用户正文', seed.read_bytes() == modified + b'\nsecond edit\n')
    answers_path = instance / 'os/answers.json'
    answers = json.loads(answers_path.read_text())
    answers.update(automation_level='L2-only', engines='codex', red_lines='不代发；保留自定义红线', extra_custom='保留未知字段')
    answers.pop('personal_habits', None)
    answers_path.write_text(json.dumps(answers, ensure_ascii=False))
    product = instance / 'trade/company-profile/product-master.md'
    product.write_text('用户真实产品改稿\n')
    expect('带冲突答案升级保留配置并报告差异', install('--upgrade'), includes=('配置差异 automation_level', '保留实例值'))
    saved = json.loads(answers_path.read_text())
    verify('升级配置原值全保留且补新字段', all(saved[k] == v for k, v in answers.items()) and 'personal_habits' in saved)
    verify('升级保留公司档案', product.read_text() == '用户真实产品改稿\n')
    result = subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'), '--target', str(instance), '--upgrade'], capture_output=True, text=True, timeout=60)
    expect('无 answers 升级不再问答', result)
    verify('无 answers 保持 L2-only', json.loads(answers_path.read_text())['automation_level'] == 'L2-only')
    expect('显式重配允许更新配置', install('--upgrade', '--reconfigure'))
    verify('显式重配生效', json.loads(answers_path.read_text())['automation_level'] == 'L0+L2')
    expect('多轮升级后自检正确报告未合并稿', subprocess.run(
        [sys.executable, '-B', str(instance / 'os/tests/selfcheck.py')],
        cwd=instance, capture_output=True, text=True, timeout=60), 1, ('未合并的更新',))



def writer_recovery_suite(instance):
    spec = importlib.util.spec_from_file_location('setup_under_test', ROOT / 'install/setup.py')
    installer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(installer)
    for rel in ['AGENTS.md', 'os/kernel/example.md']:
        body = instance / rel
        body.parent.mkdir(parents=True, exist_ok=True)
        body.write_bytes(b'user original without install hash\n')
        writer = installer.Writer(instance)
        writer.put(body, b'official first version\n')
        writer.close()
        side = body.with_name(body.name + '.new')
        side.write_bytes(b'unique older candidate\n')
        writer = installer.Writer(instance)
        writer.put(body, b'official second version\n')
        writer.close()
        verify('缺指纹用户正文保持原样 ' + rel, body.read_bytes() == b'user original without install hash\n')
        body.write_bytes(b'official second version\n')
        expect('无原指纹时间戳候选也能确认 ' + rel, subprocess.run(
            [sys.executable, '-B', str(ROOT / 'install/setup.py'), '--target', str(instance), '--ack-merge', rel],
            capture_output=True, text=True, timeout=60), includes=('已承认合并',))
        verify('缺指纹确认保留唯一旧稿 ' + rel, side.read_bytes() == b'unique older candidate\n')
        entries = json.loads((instance / 'os/pending-merges.json').read_text())
        verify('缺指纹确认后旧稿继续准确登记 ' + rel,
               any(e['file'] == rel and e['new_file'] == rel + '.new' for e in entries))


def external_price_suite(work):
    """实际安装到独立实例，价目留在实例外；覆盖绝对与相对路径、升级和读取失败。"""
    source_answers = json.loads((ROOT / 'examples/trade-answers.example.json').read_text())
    external = work / 'private-price.md'
    external.write_text(approved_prices())
    original = external.read_bytes(), external.stat().st_mtime_ns
    for relative in (False, True):
        instance = work / ('relative-instance' if relative else 'absolute-instance')
        path_value = '../private-price.md' if relative else str(external)
        answers = work / ('relative-answers.json' if relative else 'absolute-answers.json')
        answers.write_text(json.dumps(dict(source_answers, price_file=path_value), ensure_ascii=False))
        def install(*extra):
            return subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'),
                                   '--target', str(instance), *map(str, extra)],
                                  cwd=ROOT, capture_output=True, text=True, timeout=60)
        expect('外部价目全新安装 ' + str(relative), install('--answers', answers))
        verify('自定义路径保存 ' + str(relative), json.loads((instance / 'os/answers.json').read_text())['price_file'] == path_value)
        verify('自定义价目不复制到实例 ' + str(relative), not (instance / 'trade/company-profile/price-tiers.md').exists())
        (instance / 'trade/company-profile/product-master.md').write_text('- CD-20\n')
        expect('quote 读取外部价目 ' + str(relative), run(instance, 'pre_send_check', '--mode', 'quote', '--text', 'CD-20 USD 128.50'), includes=('PASS',))
        expect('inquiry 仍拒绝价格 ' + str(relative), run(instance, 'pre_send_check', '--text', 'CD-20 USD 128.50'), 1, ('已拦截',))
        expect('外部价目无答案升级 ' + str(relative), install('--upgrade'))
        conflict = work / 'conflict-answers.json'
        conflict.write_text(json.dumps(dict(source_answers, price_file='trade/company-profile/price-tiers.md')))
        expect('外部价目冲突答案升级 ' + str(relative), install('--upgrade', '--answers', conflict), includes=('配置差异 price_file', '保留实例值'))
        verify('升级保留外部路径 ' + str(relative), json.loads((instance / 'os/answers.json').read_text())['price_file'] == path_value)
        expect('升级后 quote 仍读外部价目 ' + str(relative), run(instance, 'pre_send_check', '--mode', 'quote', '--text', 'CD-20 USD 128.50'), includes=('PASS',))
        verify('外部价目内容和修改时间未变 ' + str(relative), original == (external.read_bytes(), external.stat().st_mtime_ns))
        # 留一个错误默认价目，证明显式配置不可读时不会回退。
        default = instance / 'trade/company-profile/price-tiers.md'
        default.write_text(approved_prices(amount='999'))
        external.rename(work / 'temporarily-moved.md')
        expect('外部价目缺失不回退 ' + str(relative), run(instance, 'pre_send_check', '--mode', 'quote', '--text', 'CD-20 USD 999'), 1, ('未回退',))
        expect('外部缺失不影响 inquiry ' + str(relative), run(instance, 'pre_send_check', '--text', 'Thanks for the details.'), includes=('PASS',))
        (work / 'temporarily-moved.md').rename(external)
        expect('外部模式健康自检 ' + str(relative), subprocess.run(
            [sys.executable, '-B', str(instance / 'os/tests/selfcheck.py')],
            cwd=instance, capture_output=True, text=True, timeout=60))
    # 新路径只存配置，不由安装器创建文件。
    missing = work / 'not-created/price.md'
    answers = work / 'missing-answers.json'
    answers.write_text(json.dumps(dict(source_answers, price_file=str(missing))))
    missing_instance = work / 'missing-instance'
    expect('未存在外部路径可配置', subprocess.run(
        [sys.executable, '-B', str(ROOT / 'install/setup.py'), '--target', str(missing_instance), '--answers', str(answers)],
        cwd=ROOT, capture_output=True, text=True, timeout=60))
    verify('安装器不创建外部价目', not missing.exists())
    expect('未建价目保守复核', run(missing_instance, 'pre_send_check', '--mode', 'quote', '--text', 'CD-20 USD 128.50'), 1, ('未回退',))


def main():
    import check_docs_cmds
    commands, command_errors = check_docs_cmds.check()
    verify('文档 os/bin 命令全部存在', commands > 0 and not command_errors, '\n'.join(command_errors))
    for path in sorted((ROOT / 'engine/skills').glob('ft-*/SKILL.md')):
        text = path.read_text(encoding='utf-8')
        output = text.split('## 输出格式\n', 1)[-1].split('\n## ', 1)[0]
        verify('知识反射与固定留痕 ' + path.parent.name,
               'os/kernel/trade-rules.md' in text and '第四反射' in text and
               '参考知识：<文件名或无命中>' in output and
               '专家留痕：<匹配谁/用了哪条判据/改了哪一处，或未触发>' in output and
               '三反射' not in text and '必跑' in text)
    # 用码点构造禁止词，避免回归测试自身把禁词写回发布仓。
    banned = [bytes(values) for values in ((77, 73, 84), (67, 67, 32, 66, 89),
              (67, 114, 101, 97, 116, 105, 118, 101, 32, 67, 111, 109, 109, 111, 110, 115))]
    banned.append(''.join(map(chr, (35768, 21487, 35777, 65306, 20195, 30721))).encode())
    violations = []
    for directory, dirs, files in os.walk(ROOT, followlinks=False):
        dirs[:] = [d for d in dirs if d not in ('.git', '.tmp-test') and not (Path(directory) / d).is_symlink()]
        for name in files:
            path = Path(directory) / name
            if path.is_symlink():
                continue
            data = path.read_bytes()
            # 第一个禁词须是独立单词（排除英文长词里的子串误报）；其余禁词按原样子串匹配。
            if re.search(rb'(?<![A-Za-z])' + banned[0] + rb'(?![A-Za-z])', data) or any(token in data for token in banned[1:]):
                violations.append(str(path.relative_to(ROOT)))
    verify('全仓禁止许可词零命中（含生成源与发布包）', not violations, ', '.join(violations))
    for skill in ('laifaxin-leadgen', 'b2b-platforms'):
        folder = ROOT / 'engine/skills' / skill
        entry = (folder / 'SKILL.md').read_text()
        front = entry.split('## 本系统优先规则', 1)[-1].split('\n# ', 1)[0]
        verify('挂件入口先过发送闸 ' + skill,
               '## 本系统优先规则' in entry and 'os/kernel/send-gate.md' in front and '生成草稿＋主人逐次确认' in front)
        verify('挂件优先规则含第四反射 ' + skill,
               '第四反射' in front and 'os/kernel/trade-rules.md' in front)
        import hashlib
        manifest = json.loads((folder / 'vendor-manifest.json').read_text())
        verify('挂件本地适配指纹有效 ' + skill, all(
            hashlib.sha256((folder / e['path']).read_bytes()).hexdigest() == e['installed_sha256']
            for e in manifest))
    for rel in ('course-methods/cm-62.md', 'cases/case-01.md', 'playbooks/pb-51.md'):
        text = (ROOT / 'engine/knowledge' / rel).read_text()
        verify('事实查询不再交给方法检索 ' + rel,
               'trade/company-profile/' in text and 'kb_lookup.py' not in text)
    test_root = ROOT / '.tmp-test'
    test_root.mkdir(exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(dir=test_root, prefix='trade-tools-selftest-') as tmp:
            instance = Path(tmp)
            make_instance(instance)
            suite(instance)
        with tempfile.TemporaryDirectory(dir=test_root, prefix='trade-install-selftest-') as tmp:
            installed_suite(Path(tmp) / "instance")
        import v03_suite
        with tempfile.TemporaryDirectory(dir=test_root, prefix='trade-v03-') as tmp:
            v03_suite.suite(sys.modules[__name__], Path(tmp))
        import v02_suite
        with tempfile.TemporaryDirectory(dir=test_root, prefix='trade-v02-') as tmp:
            inst = Path(tmp) / 'instance'
            expect('v0.2 工具测试真实安装', subprocess.run([sys.executable, '-B', str(ROOT / 'install/setup.py'), '--answers', str(ROOT / 'examples/trade-answers.example.json'), '--target', str(inst)], capture_output=True, text=True, timeout=120))
            v02_suite.suite(sys.modules[__name__], inst)
            import review_regressions
            review_regressions.inbox_suite(sys.modules[__name__], inst)
            import redteam_regressions
            redteam_regressions.suite(sys.modules[__name__], inst)
        with tempfile.TemporaryDirectory(dir=test_root, prefix='trade-v02-migrate-') as tmp:
            v02_suite.migration_suite(sys.modules[__name__], Path(tmp))
        with tempfile.TemporaryDirectory(dir=test_root, prefix='trade-flow-reconfigure-') as tmp:
            review_regressions.flow_suite(sys.modules[__name__], Path(tmp))
        with tempfile.TemporaryDirectory(dir=test_root, prefix='trade-external-price-') as tmp:
            external_price_suite(Path(tmp))
        with tempfile.TemporaryDirectory(dir=test_root, prefix='trade-writer-recovery-') as tmp:
            writer_recovery_suite(Path(tmp))
    except Exception as exc:
        verify('自测执行完整', False, str(exc))
    import trade_extension_suite
    with tempfile.TemporaryDirectory(dir=test_root,prefix='trade-extension-') as tmp:
        trade_extension_suite.suite(sys.modules[__name__],Path(tmp))
    import adapt_loop_suite
    with tempfile.TemporaryDirectory(dir=test_root,prefix="trade-adapt-loop-") as tmp:
        adapt_loop_suite.suite(sys.modules[__name__],Path(tmp))
    import anti_laziness_suite
    with tempfile.TemporaryDirectory(dir=test_root, prefix='trade-anti-laziness-') as tmp:
        anti_laziness_suite.suite(sys.modules[__name__], Path(tmp))
    import adapt_config_suite
    with tempfile.TemporaryDirectory(dir=test_root,prefix='trade-personal-config-') as tmp:
        adapt_config_suite.suite(sys.modules[__name__],Path(tmp))
    import units_suite
    with tempfile.TemporaryDirectory(dir=test_root, prefix='trade-units-') as tmp:
        units_suite.suite(sys.modules[__name__], Path(tmp))
    units_suite.auxiliary(sys.modules[__name__])
    import units_upgrade_suite
    with tempfile.TemporaryDirectory(dir=test_root, prefix='trade-units-upgrade-') as tmp:
        units_upgrade_suite.suite(sys.modules[__name__], Path(tmp))
    import build_architecture
    verify('架构与实算数字一致',not build_architecture.check(),'；'.join(build_architecture.check()))
    import build_zero_install
    zero_errors = build_zero_install.check()
    verify('零安装精选可从当前源重建', not zero_errors, '\n'.join(zero_errors))
    zero = list((ROOT / 'zero-install/knowledge').rglob('*.md'))
    verify('零安装总份数不超过40', 0 < len(zero) <= 40)
    for layer, stems in build_zero_install.SELECTION.items():
        available = any((ROOT / 'engine/knowledge' / layer / (stem + '.md')).is_file() for stem in stems)
        verify('零安装覆盖已有知识层 ' + layer,
               not available or bool(list((ROOT / 'zero-install/knowledge' / layer).glob('*.md'))))
    verify('零安装不包含价格数据', all(not build_zero_install.price_data(p, p.read_text()) for p in zero))
    sample = '数量 1200 台，USD 28–34，3,600 美元，样品费 50 元，降价 4%，周期 14 天'
    scrubbed = build_zero_install.without_prices(sample)
    verify('去示例金额保留数量期限', '1200 台' in scrubbed and '14 天' in scrubbed and
           all(s not in scrubbed for s in ('28–34', '3,600', '50 元', '4%')))
    # 独立审读发现的真实漏项；直接核对输出，而非再用检测正则自证。
    sample = '订单（示例 20 万美元），报价 34 USD；十万美元级诈骗；折扣（示例 1%）；降价 3% 到 5%；返还 5%；高出基础档位（示例 5%）；预付 25%，故障率 6%'
    scrubbed = build_zero_install.without_prices(sample)
    verify('省略金额单位及括号折扣而保留付款和故障比例',
           all(s not in scrubbed for s in ('20 万美元', '34 USD', '十万美元', '1%', '3%', ' 5%')) and
           '预付 25%' in scrubbed and '故障率 6%' in scrubbed)
    verify('公司安装源没有虚构型号和演示价', all(not any(token in p.read_text() for token in ('CD-20', 'AG-115', 'TK-86', '18.60')) for p in (ROOT / 'trade' / 'company-profile').rglob('*.md')))
    spec = importlib.util.spec_from_file_location('refs_under_test', ROOT / 'tests/check_refs.py')
    refs_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(refs_module)
    verify('引用扫描覆盖正文路径和无效技能', {'ft-imaginary', 'imaginary-helper', 'missing-helper'} <= refs_module.references('交 ft-imaginary，技能 `imaginary-helper`，os/skills/missing-helper/SKILL.md'))
    refs = subprocess.run([sys.executable, '-B', str(ROOT / 'tests/check_refs.py')], capture_output=True, text=True)
    expect('全仓技能引用有效', refs)
    print('通过 {} / 失败 {}'.format(PASSED, FAILED))
    return 1 if FAILED else 0


if __name__ == '__main__':
    sys.exit(main())
