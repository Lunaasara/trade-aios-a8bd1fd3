#!/usr/bin/env python3
"""读者：两者。离线自测：所有业务写入都落在 tempfile 创建的假实例中。"""
import ast
import datetime as dt
import json
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest import mock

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
                          stderr=subprocess.PIPE, timeout=20)


def expect(name, result, code=0, includes=()):
    text = result.stdout + result.stderr
    verify(name, result.returncode == code and all(s in text for s in includes), text.strip())


def snapshot(instance):
    return {str(p.relative_to(instance)): (p.read_bytes(), p.stat().st_mtime_ns)
            for p in instance.rglob('*') if p.is_file()}


def make_instance(path):
    shutil.copytree(ROOT / 'engine' / 'bin', path / 'os' / 'bin')
    profile = path / 'company-profile'
    profile.mkdir()
    for name, text in {
        'product-master.md': '# 产品主表\n- CD-20\n',
        'price-tiers.md': '# 已批价格\n| CD-20 | 128.50 |\n',
        'company-basics.md': '# 公司\n我方域名: example-hardware.test\n',
        'caliber-table.md': '## 禁说表述\n- re: lifetime warranty\n\n## 其他\n- re: not forbidden here\n',
    }.items():
        (profile / name).write_text(text, encoding='utf-8')


def edit_card(instance, name, **changes):
    for path in (instance / 'os' / 'clients').glob('*.md'):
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
    verify('空早报无多余行', run(instance, 'morning_brief').stdout == '今天没有要你处理的事\n')
    expect('找不到卡提示先建卡', run(instance, 'customer', 'show', '不存在'), 1, ('new',))
    expect('新建客户', run(instance, 'customer', 'new', '海蓝采购', '--domain', 'buyer.test', '--country', '英国', '--channel', 'email'))
    expect('重复客户不会覆盖', run(instance, 'customer', 'new', '海蓝采购'), 1)
    expect('按域名模糊查卡', run(instance, 'customer', 'show', 'buyer'), includes=('name: 海蓝采购', 'last_touch: \n'))
    expect('记录触点及跟进信息', run(instance, 'customer', 'log', '海蓝', '客户问 CD-20 的价格', '--ch', 'whatsapp', '--ball', 'us', '--stage', 'inquiry', '--next', '核实报价', '--due', today))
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
        return run(instance, 'pre_send_check', '--text', text, '--client', client, '--to', to, *extra)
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
    expect('从文件检查草稿', run(instance, 'pre_send_check', '--file', draft_path, '--client', '海蓝采购', '--to', 'alex@buyer.test'), includes=('PASS',))
    expect('互斥草稿参数报错', send(clean, 'alex@buyer.test', '海蓝采购', '--file', draft_path), 2)
    expect('缺少草稿文件报错', run(instance, 'pre_send_check', '--file', instance / 'missing.txt', '--client', '海蓝采购', '--to', 'alex@buyer.test'), 2)
    caliber = instance / 'company-profile' / 'caliber-table.md'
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
    verify('事项处理完早报恢复一句话', run(instance, 'morning_brief').stdout == '今天没有要你处理的事\n')
    for script in ['customer.py', 'pre_send_check.py', 'quote_calc.py', 'morning_brief.py', 'correction.py']:
        ast.parse((ROOT / 'engine' / 'bin' / script).read_text(encoding='utf-8'), feature_version=(3, 9))
    verify('脚本语法兼容 Python 3.9', True)
    verify('外贸版已移除内容带货计算器', not (ROOT / 'engine' / 'bin' / 'unit_econ.py').exists())
    verify('保留 Drive 保护工具', (ROOT / 'engine' / 'bin' / 'drive_guard.py').is_file())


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

    clients = instance / 'os' / 'clients'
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
    override = instance / 'os' / 'local' / 'overrides' / 'seeds' / seed.name
    verify('升级留存成员改过的种子', override.is_file() and override.read_bytes() == modified)
    verify('升级恢复官方种子', seed.read_bytes() == official)
    verify('升级保留自建纠正卡', own_card.read_text(encoding='utf-8') == '成员自建纠正卡\n')
    verify('升级保留客户卡和说明', before_clients == {p.name: p.read_bytes() for p in clients.glob('*.md')})
    expect('重复升级成功', install('--upgrade'))
    verify('重复升级不覆盖成员种子留存件', override.read_bytes() == modified)
    verify('重复升级不增加种子卡', len(list(feedback.glob('*.md'))) == len(entries) + 1)


def main():
    try:
        with tempfile.TemporaryDirectory(prefix='trade-tools-selftest-') as tmp:
            instance = Path(tmp)
            make_instance(instance)
            suite(instance)
        with tempfile.TemporaryDirectory(prefix='trade-install-selftest-') as tmp:
            installed_suite(Path(tmp))
    except Exception as exc:
        verify('自测执行完整', False, str(exc))
    print('通过 {} / 失败 {}'.format(PASSED, FAILED))
    return 1 if FAILED else 0


if __name__ == '__main__':
    sys.exit(main())
