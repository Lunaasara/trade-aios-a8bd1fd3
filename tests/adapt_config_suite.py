#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：AI。个人配置、扫描、镜像漂移与主人文件升级保护；数据均虚构。"""
import copy
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PHASES = ('获客', '询盘接待', '转化', '落地交付', '复购与管理')
STAGES = ('找线索', '接需求', '核方案', '执行', '老客')

def configuration():
    def entry(**kwargs):
        return dict(原话='我按这一步处理蓝牙耳机业务', 来源='你原话（虚构）', 确认时间='2026-12-19T12:00:00+08:00', **kwargs)
    return {'版本': 1, '生效': {
        '阶段映射': [entry(阶段=[stage], 五段=phase) for stage, phase in zip(STAGES, PHASES)],
        '停用技能': [entry(技能='ft-trade-show')],
        '同义词': [entry(叫法='接待买家', 技能='ft-chat-reply')],
    }, '候选': []}

def write_config(path, data, ascii_only=False):
    path.write_text('# 我的系统配置（读者：两者；虚构蓝牙耳机样本）\n\n```json\n' + json.dumps(data, ensure_ascii=ascii_only, indent=2) + '\n```\n', encoding='utf-8')

def install(work):
    instance = work / 'instance'
    answers = json.loads((ROOT / 'examples/trade-answers.example.json').read_text())
    answers.update(owner='虚构耳机商', main_products='蓝牙耳机：TWS 真无线耳机、头戴式耳机（虚构）', industry='蓝牙耳机出口（虚构）', tasks='', schedules='否', engines='codex,muse', deal_stages='→'.join(STAGES))
    answer_path = work / 'answers.json'
    answer_path.write_text(json.dumps(answers, ensure_ascii=False))
    cmd = [sys.executable, '-B', str(ROOT / 'install/setup.py'), '--target', str(instance), '--answers', str(answer_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    return instance, cmd, result

def upgrade_suite(t, work):
    instance, cmd, result = install(work)
    t.expect('个人配置升级演练安装', result)
    flow = instance / 'trade/流程卡.md'
    config = instance / 'trade/我的系统配置.md'
    t.verify('安装只播种空配置且不伪造确认', '"阶段映射": []' in config.read_text())
    flow.write_text(flow.read_text() + '\n主人补充：只接已核规格的耳机需求（虚构）。\n')
    write_config(config, configuration())
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in (flow, config)}
    ledger = instance / 'os/.installed-hashes.json'
    hashes = json.loads(ledger.read_text())
    # 模拟旧版曾把主人文件登记为受管：升级须迁出，不写正文也不生成 .new。
    hashes['trade/流程卡.md'] = 'legacy'
    hashes['trade/我的系统配置.md'] = 'legacy'
    ledger.write_text(json.dumps(hashes))
    for flags in (['--upgrade'], ['--upgrade', '--reconfigure']):
        result = subprocess.run(cmd + flags, capture_output=True, text=True, timeout=180)
        t.expect('个人文件升级运行 ' + ' '.join(flags), result)
        t.verify('手改流程卡和配置逐字节与时间不变 ' + ' '.join(flags), all((p.read_bytes(), p.stat().st_mtime_ns) == value for p, value in before.items()))
        t.verify('个人文件不生成 .new ' + ' '.join(flags), not list(flow.parent.glob('流程卡.md*.new')) and not list(config.parent.glob('我的系统配置.md*.new')))
        t.verify('个人文件迁出受管账本 ' + ' '.join(flags), not {'trade/流程卡.md', 'trade/我的系统配置.md'} & set(json.loads(ledger.read_text())))
    t.expect('升级后配置与流程仍一致', t.run(instance, 'adapt_config', 'check'))
    t.expect('升级后多引擎一致', t.run(instance, 'sync_engines', 'check'))
    return instance

def suite(t, work):
    no_touch_suite(t, work)
    instance = upgrade_suite(t, work)
    config = instance / 'trade/我的系统配置.md'
    good = configuration()
    write_config(config, good)
    t.expect('合法配置通过', t.run(instance, 'adapt_config', 'check'), includes=('配置有效',))
    t.expect('文字地图含五段停用同义词和来源', t.run(instance, 'adapt_config', 'show'), includes=(*PHASES, 'ft-trade-show', '接待买家', '来源', '确认时间'))
    flow=instance/'trade/流程卡.md';flow_before=flow.read_text()
    quoted=copy.deepcopy(good);quoted['生效']['阶段映射'][2]['阶段']=['报价']
    flow.write_text(flow_before.replace('核方案','报价'));write_config(config,quoted)
    t.expect('纯业务阶段报价可忠实映射',t.run(instance,'adapt_config','check'))
    t.expect('地图可展示无金额报价阶段',t.run(instance,'adapt_config','show'),includes=('报价',))
    flow.write_text(flow_before);write_config(config,good)
    for sample in ('报价120','报价：120','报价为120','quote 120','USD报价120','报价1,200','报价一百','报价为：120','报价约为120','报价：人民币120','报价约为：人民币一百元'):
        bad=copy.deepcopy(good);bad['生效']['停用技能'][0]['原话']=sample
        write_config(config,bad)
        t.expect('无币种数字报价仍拒绝 '+sample,t.run(instance,'adapt_config','check'),1)
    wording=copy.deepcopy(good);wording['生效']['同义词'][0]['原话']='报价一律先核规格'
    write_config(config,wording)
    t.expect('不把一律误判中文金额',t.run(instance,'adapt_config','check'))
    for label, mutation in (
        ('不存在技能', lambda d: d['生效']['停用技能'][0].update(技能='ft-not-existing')),
        ('阶段不一致', lambda d: d['生效']['阶段映射'][0].update(阶段=['陌生阶段'])),
        ('缺一个阶段', lambda d: d['生效']['阶段映射'].pop()),
        ('重复五段', lambda d: d['生效']['阶段映射'][0].update(五段='转化')),
        ('缺原话', lambda d: d['生效']['停用技能'][0].pop('原话')),
        ('缺确认时间', lambda d: d['生效']['停用技能'][0].pop('确认时间')),
        ('无时区', lambda d: d['生效']['停用技能'][0].update(确认时间='2026-12-19')),
        ('敏感字样', lambda d: d['生效']['停用技能'][0].update(原话='价格120元')),
        ('邮箱', lambda d: d['生效']['停用技能'][0].update(原话='buyer@example.invalid')),
        ('电话', lambda d: d['生效']['停用技能'][0].update(原话='联系13800138000即可')),
        ('金额中文边界', lambda d: d['生效']['停用技能'][0].update(原话='可接受120美元含运费')),
        ('银行', lambda d: d['生效']['停用技能'][0].update(原话='IBAN 待核')),
    ):
        bad = copy.deepcopy(good); mutation(bad); write_config(config, bad)
        t.expect('拒绝配置 ' + label, t.run(instance, 'adapt_config', 'check'), 1)
        t.expect('无效配置不得输出地图 ' + label, t.run(instance, 'adapt_config', 'show'), 1)
    bad = copy.deepcopy(good); bad['生效']['停用技能'][0]['原话'] = '价格120元'
    write_config(config, bad, ascii_only=True)
    t.expect('JSON 转义不得绕过敏感扫描', t.run(instance, 'adapt_config', 'check'), 1)
    config.write_text('```json\n{"版本":1,"版本":1}\n```\n')
    t.expect('重复 JSON 字段拒绝', t.run(instance, 'adapt_config', 'check'), 1)
    write_config(config, good)
    active_before = json.dumps(good['生效'], ensure_ascii=False)
    t.expect('propose 追加候选', t.run(instance, 'adapt_config', 'propose', '--kind', '同义词', '--alias', '耳机小样', '--skill', 'ft-product-facts', '--quote', '我习惯叫耳机小样'), includes=('未改变生效段',))
    saved = json.loads(config.read_text().split('```json\n')[1].split('```')[0])
    t.verify('候选带原话提出时间而确认时间为空', saved['候选'][0]['原话']=='我习惯叫耳机小样' and saved['候选'][0]['提出时间'] and saved['候选'][0]['确认时间'] is None)
    t.verify('候选不改生效段', json.dumps(saved['生效'], ensure_ascii=False)==active_before)
    t.verify('地图不包含候选叫法', '耳机小样' not in t.run(instance, 'adapt_config', 'show').stdout)
    before = config.read_bytes()
    t.expect('敏感候选拒绝且不落盘', t.run(instance, 'adapt_config', 'propose', '--kind', '同义词', '--alias', '微信号: demo_user', '--skill', 'ft-product-facts', '--quote', '虚构'), 1)
    t.verify('拒绝候选不改文件', config.read_bytes()==before)
    folder=work/'incoming';folder.mkdir()
    safe=folder/'耳机.txt';safe.write_text('蓝牙耳机（虚构），TWS 真无线耳机、头戴式耳机；交期14天，型号TWS-10，确认于2026-12-19，记录于2026-12-19T12:00:00+08:00。')
    t.expect('干净资料扫描通过', t.run(instance, 'adapt_config', 'scan', safe))
    invalid_date=work/'无效日期.txt';invalid_date.write_text('虚构：2026-99-99')
    t.expect('无效日期不能当日期豁免号码扫描',t.run(instance,'adapt_config','scan',invalid_date),1)
    secret=folder/'往来.txt';secret.write_text('buyer@example.invalid\n联系13800138000即可\n可接受120美元含运费')
    scan=t.run(instance,'adapt_config','scan',folder)
    t.expect('目录扫描完整报命中',scan,1,('往来.txt','邮箱写法','电话写法','金额写法'))
    t.verify('扫描日志不回显敏感值',all(x not in scan.stdout for x in ('buyer@example.invalid','13800138000','120美元')))
    t.verify('扫描不修改或移动原件',secret.read_text().startswith('buyer@example.invalid'))
    image=work/'截图.png';image.write_bytes(b'\x89PNG\x00')
    t.expect('图片未读取不能判安全',t.run(instance,'adapt_config','scan',image),1,('未完整读取',))
    link=work/'link';link.symlink_to(folder,target_is_directory=True)
    t.expect('符号链接拒绝扫描',t.run(instance,'adapt_config','scan',link),1)
    write_config(config,good)
    t.expect('配置进入知识库包',t.run(instance,'kbpack','build'))
    manifest=json.loads((instance/'os/muse/kbpack/manifest.json').read_text())
    t.verify('知识库恰好十二份且记录配置来源',len(manifest['files'])==12 and '我的系统配置.md' in manifest['files'])
    packed=(instance/'os/muse/kbpack/我的系统配置.md').read_text()
    t.verify('知识库含真实个人叫法', '接待买家' in packed)
    good['生效']['同义词'][0]['叫法']='接耳机需求';write_config(config,good)
    t.expect('个人配置改动导致知识库漂移',t.run(instance,'kbpack','status'),1,('DRIFT',))
    t.expect('漂移后重建',t.run(instance,'kbpack','build'))
    remote=work/'mirror'
    t.expect('镜像导出包含个人配置',t.run(instance,'muse_bridge','publish','--channel','folder','--remote',remote))
    mirror=json.loads((remote/'mirror.json').read_text())
    t.verify('个人配置在镜像白名单', 'trade/我的系统配置.md' in mirror['files'])
    bad=copy.deepcopy(good);bad['生效']['同义词'][0]['原话']='电话13800138000';write_config(config,bad)
    t.expect('敏感配置不能打包',t.run(instance,'kbpack','build'),1)
    t.expect('敏感配置不能发镜像',t.run(instance,'muse_bridge','publish','--channel','folder','--remote',remote),1)
    write_config(config,good)
    # health 可能因云端设置未回显扣分，直接验最终明细与百分制。
    t.run(instance,'health')
    report=json.loads((instance/'os/state/health-latest.json').read_text())
    t.verify('体检配置有效项得分和百分制',len(report['items'])==12 and any(x['name']=='本地收件' for x in report['items']) and 0<=report['score']<=100 and next(x for x in report['items'] if x['name']=='我的系统配置')['score']==5)
    config.unlink()
    t.run(instance,'health')
    report=json.loads((instance/'os/state/health-latest.json').read_text())
    row=next(x for x in report['items'] if x['name']=='我的系统配置')
    t.verify('缺配置提示未配置但不扣失败',row['score']==5 and '未配置' in row['detail'])

    extended_suite(t, work, instance)
    fix3_suite(t, work, instance)
    fix4_suite(t, work, instance)


def extended_suite(t, work, instance):
    """两份审查列出的正例/反例与入口行为；全部虚构。"""
    import base64
    import csv
    import hashlib
    import importlib.util
    import re
    import zipfile
    config=instance/'trade/我的系统配置.md'
    good=configuration()
    flow=instance/'trade/流程卡.md'
    write_config(config, good)
    sample=work/'scan-case.txt'
    blocked = [
        '底线 8.5 刀','FOB 12.5','EXW8.5','12.5/pc','8.5 dollars','US 8.5',
        'unit cost 3.2','最低 8 块','每个十二块五','一台80','打8折','利润率 15%',
        '120 HKD','1000 JPY','100港元','1000日元','50澳元','120块','100刀',
        'USD: 120','RMB：120','报价一百多','报价一百以内','报价一百起',
        '报价两千','两百美元','CIF 15','报120','开价120','出厂价120','批发价120',
        '零售价120','目标价120','最低价120','含税价120','未税价120','FOB价120',
        '总价120','价表120','cost 3.2','profit 15%','margin 15%',
        '户名：示例 123456789','开户行：示例 123456789','联行号123456789',
        'beneficiary: Demo 123456789','routing 123456789','account 123456789',
        'DE89370400440532013000','SWIFT: DEMOBANK','IBAN 待核',
        '138.0013.8000','86–138–0013–8000','86/138/0013/8000',
        '+44 20 7946 1234','1234567890','13800138000','Tel-13800138000','Phone-13800138000',
        '微信号demo_user','Skype demo_user','WhatsApp账号demo_user','微信号: demo_user','WhatsApp +8613800138000','skype: demo_user','line: demo_user',
        '两百SGD','50 CAD','二十加元','十英镑','五毛','三台币','八镑',
        'HKD=120','JPY：120','AUD 50','SGD: 50','US$ 50','降价 3%','让 5%',
    ]
    allowed = ['收款','价格待确认','银行信息','成本','折扣','降价','金额','电话','account','报价',
        '客户要折扣时我先问年量','电话会议后再定','account manager 跟进','Skype meeting','通过 Skype call 跟进','wechat message','WhatsApp follow-up',
        '1000-2000','500 - 1000','1000-2000台','2025-2026','HS 8518300000',
        'HS code: 85183000','订单号 123456789012','order no: 123456789012','型号123456789012',
        'TWS-10','TWS-1234567890','报价一律先核规格','报价两句话','2026-12-19T12:00:00.5z','2026-12-19T12:00:00+0800']
    for body in blocked+allowed:
        sample.write_text(body)
        t.expect(('拦截 ' if body in blocked else '放行 ')+body, t.run(instance,'adapt_config','scan',sample), int(body in blocked))
    old_flow=flow.read_text()
    flow.write_text(old_flow.replace('执行','收款'))
    pay=configuration();pay['生效']['阶段映射'][3]['阶段']=['收款']
    write_config(config,pay)
    t.expect('成交阶段收款配置可用',t.run(instance,'adapt_config','check'))
    flow.write_text(old_flow)
    for label, mutate in (
        ('布尔版本',lambda d:d.update(版本=True)),
        ('同义词首尾空白重复',lambda d:d['生效']['同义词'].append(dict(d['生效']['同义词'][0],叫法='接待买家 '))),
        ('关口技能不可停用',lambda d:d['生效']['停用技能'][0].update(技能='intake')),
    ):
        d=configuration();mutate(d);write_config(config,d)
        t.expect(label,t.run(instance,'adapt_config','check'),1)
    for when in ('2026-12-19T12:00:00.5z','2026-12-19T12:00:00.12345+0800'):
        d=configuration();d['生效']['同义词'][0]['确认时间']=when;write_config(config,d)
        t.expect('兼容 ISO 时间 '+when,t.run(instance,'adapt_config','check'))
    for suffix, xml in (
        ('.docx','<root xmlns:w="urn:w"><w:p><w:r><w:t>{a}</w:t></w:r><w:r><w:t>{b}</w:t></w:r></w:p></root>'),
        ('.xlsx','<sst><si><r><t>{a}</t></r><r><t>{b}</t></r></si></sst>'),
        ('.pptx','<root xmlns:a="urn:a"><a:p><a:r><a:t>{a}</a:t></a:r><a:r><a:t>{b}</a:t></a:r></a:p></root>'),
    ):
        doc=work/('document'+suffix)
        for label,a,b,code in [('正常','蓝牙','耳机（虚构）',0),('拆邮箱','buyer@exa','mple.invalid',1),('拆金额','US','D: 120',1)]:
            with zipfile.ZipFile(doc,'w') as z:z.writestr('content.xml',xml.format(a=a,b=b))
            t.expect(suffix+label,t.run(instance,'adapt_config','scan',doc),code)
        with zipfile.ZipFile(doc,'a') as z:z.writestr('media/image.png',b'image')
        t.expect(suffix+'含图拒读',t.run(instance,'adapt_config','scan',doc),1)
    empty_doc=work/'empty.docx'
    with zipfile.ZipFile(empty_doc,'w'): pass
    t.expect('空 OOXML 不冒充读取',t.run(instance,'adapt_config','scan',empty_doc),1)
    for suffix in ('.pdf','.zip'):
        doc=work/('unread'+suffix);doc.write_bytes(b'unknown')
        t.expect(suffix+'不得冒充读完',t.run(instance,'adapt_config','scan',doc),1)
    gb=work/'GB18030';gb.mkdir()
    (gb/'.DS_Store').write_bytes(b'\x00finder')
    for suffix in ('.txt','.csv','.tsv'):
        f=gb/('safe'+suffix);f.write_bytes('蓝牙耳机（虚构），起订量1000-2000'.encode('gb18030'))
    t.expect('GB18030 与 DS_Store 正常目录',t.run(instance,'adapt_config','scan',gb))
    (gb/'bad.csv').write_bytes('报价两千'.encode('gb18030'))
    t.expect('GB18030 金额仍拦截',t.run(instance,'adapt_config','scan',gb),1)
    spec=importlib.util.spec_from_file_location('adapt_alias_test',ROOT/'engine/bin/adapt_config.py')
    scanner=importlib.util.module_from_spec(spec);spec.loader.exec_module(scanner)
    import tempfile
    with tempfile.TemporaryDirectory(dir='/private/tmp',prefix='trade-alias-') as tmp:
        fake=Path(tmp);(fake/'trade').mkdir();(fake/'outside').mkdir()
        (fake/'outside/safe.txt').write_text('蓝牙耳机（虚构）')
        (fake/'trade/link').symlink_to(fake/'outside',target_is_directory=True)
        scanner.ROOT=fake
        for base in (fake,Path('/tmp')/fake.name):
            try:
                scanner.scan_path(base/'trade/link/safe.txt')
                refused=False
            except ValueError:
                refused=True
            t.verify('系统别名不能绕实例内部链接 '+str(base.parent),refused)
    # macOS 系统链接祖先与实例内损坏链接口径。
    import tempfile
    with tempfile.TemporaryDirectory(dir='/tmp',prefix='trade-adapt-') as tmp:
        f=Path(tmp)/'safe.txt';f.write_text('蓝牙耳机（虚构）')
        t.expect('tmp 系统链接不误拦',t.run(instance,'adapt_config','scan',f))
    with tempfile.TemporaryDirectory(prefix='trade-adapt-') as tmp:
        f=Path(tmp)/'safe.txt';f.write_text('蓝牙耳机（虚构）')
        t.expect('var 系统临时祖先不误拦',t.run(instance,'adapt_config','scan',f))
    linked=instance/'trade/linked';linked.symlink_to(gb,target_is_directory=True)
    t.expect('实例内部链接目录不能读取子文件',t.run(instance,'adapt_config','scan',linked/'safe.txt'),1)
    config.unlink();config.symlink_to(instance/'missing-config')
    for tool in ('adapt_config','kbpack'):
        t.expect('损坏配置链接拒绝 '+tool,t.run(instance,tool,'check' if tool=='adapt_config' else 'build'),1)
    config.unlink();write_config(config,good)
    # 所有 propose 类型、错误参数及确认的原子性。
    for args in (
        ('--kind','阶段映射','--phase','获客','--stages','找线索','--quote','保留找线索'),
        ('--kind','停用技能','--skill','ft-trade-show','--quote','暂不参加展会'),
    ):
        t.expect('propose '+args[1],t.run(instance,'adapt_config','propose',*args))
    for kind in ('阶段映射','同义词','停用技能'):
        before=config.read_bytes()
        t.expect('propose 缺参数 '+kind,t.run(instance,'adapt_config','propose','--kind',kind,'--quote','虚构'),1)
        t.verify('缺参数未写入 '+kind,config.read_bytes()==before)
    t.expect('confirm 生效并回读',t.run(instance,'adapt_config','confirm','--index','1','--quote','确认保留找线索','--time','2026-12-19T12:00:00+08:00'))
    before=config.read_bytes()
    t.expect('confirm 敏感确认拒绝',t.run(instance,'adapt_config','confirm','--index','1','--quote','USD 120','--time','2026-12-19T12:00:00+08:00'),1)
    t.verify('confirm 拒绝不改文件',before==config.read_bytes())
    # 结构失效不阻断其他规则，敏感结构仍硬拦；所有导出使用同一源根。
    broken=configuration();broken['生效']['阶段映射'][0]['阶段']=['不存在']
    write_config(config,broken)
    remote=work/'mirror-broken'
    t.expect('结构失效仍可构建包',t.run(instance,'kbpack','build'))
    t.verify('失效包仅含占位', '配置失效，待修' in (instance/'os/muse/kbpack/我的系统配置.md').read_text())
    t.expect('结构失效仍可导出镜像',t.run(instance,'muse_bridge','publish','--channel','folder','--remote',remote))
    mirror=json.loads((remote/'mirror.json').read_text())
    t.verify('镜像配置失效占位', '配置失效，待修' in base64.b64decode(mirror['files']['trade/我的系统配置.md']).decode())
    t.run(instance,'health');health=json.loads((instance/'os/state/health-latest.json').read_text())
    t.verify('失效配置体检红色零分',next(x for x in health['items'] if x['name']=='我的系统配置')['score']==0)
    broken['生效']['阶段映射'][0]['原话']='USD 120';write_config(config,broken,ascii_only=True)
    t.expect('结构失效不能掩盖转义敏感',t.run(instance,'kbpack','build'),1)
    write_config(config,good)
    t.run(instance,'health');health=json.loads((instance/'os/state/health-latest.json').read_text())
    row=next(x for x in health['items'] if x['name']=='我的系统配置')
    t.verify('路由未核验标部分黄色',row['score']==5 and row['color']=='yellow' and '部分' in row['detail'])
    health_md=(instance/'trade/outputs/health.md').read_text()
    t.verify('体检显示本地正本无需接管','正本位置：local' in health_md and '初始本地正本，无需接管' in health_md)
    empty={'版本':1,'生效':{k:[] for k in ('阶段映射','停用技能','同义词')},'候选':[]}
    write_config(config,empty);t.run(instance,'health');health=json.loads((instance/'os/state/health-latest.json').read_text())
    t.verify('空模板黄色未配置五分',any(x['name']=='我的系统配置' and x['score']==5 and '未配置' in x['detail'] for x in health['items']))
    for phase,stage in zip(PHASES,STAGES):
        t.expect('初次五段提候选 '+phase,t.run(instance,'adapt_config','propose','--kind','阶段映射','--phase',phase,'--stages',stage,'--quote','确认耳机业务流程（虚构）'))
    before=config.read_bytes()
    t.expect('初次单段确认拒绝半套配置',t.run(instance,'adapt_config','confirm','--index','1','--quote','确认第一段','--time','2026-12-19T12:00:00+08:00'),1)
    t.verify('半套确认拒绝保留候选',config.read_bytes()==before)
    t.expect('初次五段可一次确认',t.run(instance,'adapt_config','confirm','--index','1','2','3','4','5','--quote','确认以上五段（虚构）','--time','2026-12-19T12:00:00+08:00'))
    t.expect('初次确认后配置有效',t.run(instance,'adapt_config','check'))
    # 文档中的本地正本 12 键原样走真实安装器。
    text=(ROOT/'docs/MUSE-INSTALL.md').read_text()
    answers=json.loads(re.search(r'```json\s*(.*?)```',text,re.S)[1])
    answers.update(owner='虚构耳机商',main_products='蓝牙耳机（虚构）',industry='蓝牙耳机（虚构）',market='虚构市场',target_markets='虚构市场')
    ap=work/'minimal.json';ap.write_text(json.dumps(answers,ensure_ascii=False))
    cloud=work/'minimal'
    command=[sys.executable,'-B',str(ROOT/'install/setup.py'),'--target',str(cloud),'--answers',str(ap)]
    t.expect('Muse 本地正本十二键真实安装',subprocess.run(command,capture_output=True,text=True,timeout=180))
    saved=json.loads((cloud/'os/answers.json').read_text())
    t.verify('Muse 本地正本默认闸门保持关闭',saved['muse_can_read_prices']=='否' and saved['schedules']=='否' and saved['muse_role']=='local')
    (cloud/'trade/我的系统配置.md').unlink()
    t.expect('旧实例升级自动补配置',subprocess.run(command+['--upgrade'],capture_output=True,text=True,timeout=180))
    t.verify('补缺配置存在', (cloud/'trade/我的系统配置.md').is_file())
    # 接收镜像全量预检，敏感或恶意配置不得部分写入。
    state=cloud/'os/state/SYNC-STATUS.json'; st=json.loads(state.read_text());st['authority']='cloud-copy';state.write_text(json.dumps(st))
    mirror['files']['trade/我的系统配置.md']=base64.b64encode(b'```json\n{"x":"buyer@example.invalid"}\n```\n').decode()
    mirror['hashes']['trade/我的系统配置.md']=hashlib.sha256(base64.b64decode(mirror['files']['trade/我的系统配置.md'])).hexdigest()
    (remote/'mirror.json').write_text(json.dumps(mirror))
    before=(cloud/'trade/我的系统配置.md').read_bytes()
    t.expect('refresh 拒敏感配置',t.run(cloud,'muse_bridge','refresh','--channel','folder','--remote',remote),1)
    t.verify('refresh 拒绝不覆盖',before==(cloud/'trade/我的系统配置.md').read_bytes())
    write_config(config,good)
    intake_regressions(t,work,instance)


def intake_regressions(t,work,instance):
    import csv
    import hashlib
    encoded=work/'encoded-sensitive.json'
    encoded.write_text(json.dumps({'note':'报价120元'}))
    t.expect('JSON 转义文件扫描拒绝',t.run(instance,'adapt_config','scan',encoded),1)
    encoded.write_text('{"note":"\\u62a5\\u4ef7' + '120\\u5143","note":"safe"}')
    t.expect('JSON 重复键前值敏感也拒绝',t.run(instance,'adapt_config','scan',encoded),1)
    result=t.run(instance,'inbox','add','--source','demo','--file',encoded)
    t.expect('转义文件可留待审',result)
    encoded_id=result.stdout.strip().split('：')[-1]
    t.expect('转义文件不得入库',t.run(instance,'inbox','accept',encoded_id,'--to','trade/knowledge/encoded.json'),1)
    # 入库扫描不能改变待处理状态、目标、回执。
    result=t.run(instance,'inbox','add','--source','demo','--text','USD 120')
    t.expect('敏感交件可留待审',result)
    ident=result.stdout.strip().split('：')[-1]
    target=instance/'trade/knowledge/blocked.md'
    t.expect('敏感交件不能 accept',t.run(instance,'inbox','accept',ident,'--to',target),1)
    meta=json.loads((instance/'os/inbox/pending'/ident/'meta.json').read_text())
    t.verify('拒收保留 pending 无目标回执',meta['status']=='pending' and not target.exists() and not (instance/'os/inbox/receipts'/(ident+'.json')).exists())
    for field in ('scene','tag','quote','change','why','scope','exception','next'):
        args=dict(scene='虚构耳机',tag='节奏',quote='先问年量',change='先核需求',why='信息不足',scope='耳机',exception='无',next='先核需求')
        args[field]='USD 120'
        before=set((instance/'os/memory/feedback').glob('*.md'))
        argv=[x for k,v in args.items() for x in ('--'+k,v)]
        t.expect('纠正卡逐字段拦 '+field,t.run(instance,'correction','add',*argv),3)
        t.verify('拒绝不落纠正卡 '+field,before==set((instance/'os/memory/feedback').glob('*.md')))
    t.expect('安全让步习惯可落卡',t.run(instance,'correction','add','--scene','耳机让步','--tag','习惯','--quote','客户要折扣时我先问年量','--change','先核年量','--next','核对需求'))
    source=work/'plain.txt';source.write_text('蓝牙耳机（虚构）')
    isolated=instance/'trade/原始资料/_待确认隔离/blocked.txt';isolated.parent.mkdir(parents=True,exist_ok=True);isolated.write_text('蓝牙耳机（虚构）')
    batch=work/'batch.csv'
    def row(src,category,destination):
        return dict(source=str(src),category=category,destination=destination,reason='虚构主人确认',sha256=hashlib.sha256(src.read_bytes()).hexdigest(),confirmed='yes')
    def write_batch(rows):
        with batch.open('w',newline='',encoding='utf-8-sig') as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
    dest='trade/company-profile/产品资料/safe.txt'
    write_batch([row(source,'产品',dest),row(isolated,'产品','trade/company-profile/产品资料/isolated.txt')])
    t.expect('混合隔离批次整批拒绝',t.run(instance,'organize','apply',batch),1)
    t.verify('混合拒绝零复制',not (instance/dest).exists())
    write_batch([row(encoded,'产品','trade/company-profile/产品资料/encoded.json')])
    t.expect('转义JSON不能归位普通产品',t.run(instance,'organize','apply',batch),1)
    t.verify('转义JSON拒绝不写目标',not (instance/'trade/company-profile/产品资料/encoded.json').exists())
    source.write_text('品名：USD 120')
    write_batch([row(source,'产品',dest)])
    t.expect('普通产品含金额拒归位',t.run(instance,'organize','apply',batch),1)
    write_batch([row(source,'报价',dest)])
    t.expect('本地豁免不能绕到可镜像目录',t.run(instance,'organize','apply',batch,'--local-only'),1)
    local='trade/outputs/quotes/历史资料/原件.txt'
    write_batch([row(source,'报价',local)])
    t.expect('确认报价可本地归位',t.run(instance,'organize','apply',batch,'--local-only'))
    t.expect('本地单证须显式确认',t.run(instance,'organize','apply',batch),1)
    product=instance/'trade/company-profile/产品资料';product.mkdir(parents=True,exist_ok=True)
    (product/'good.txt').write_text('型号：TWS-10\n起订量：1000-2000\n品名：蓝牙耳机（虚构）')
    (product/'bad.txt').write_text('品名：USD 120\nMOQ：buyer@example.invalid')
    t.expect('抽取安全资料',t.run(instance,'profile_extract'))
    draft=(instance/'trade/company-profile/_抽取草稿.md').read_text()
    t.verify('抽取不读本地报价隔离和敏感资料','USD 120' not in draft and 'buyer@' not in draft and '1000-2000' in draft and 'TWS-10' in draft)
    remote=work/'mirror-final'
    t.expect('本地原件不妨碍安全镜像',t.run(instance,'muse_bridge','publish','--channel','folder','--remote',remote))
    mirror=json.loads((remote/'mirror.json').read_text())
    t.verify('本地报价单证路径不进镜像',not any(x.startswith(('trade/outputs/quotes/','trade/outputs/单证/')) for x in mirror['files']))


def fix3_suite(t, work, instance):
    """读者：AI。第三轮题库与真实 OOXML 结构回归；只使用虚构测试资料。"""
    import importlib.util
    import zipfile
    from xml.sax.saxutils import escape, quoteattr

    spec = importlib.util.spec_from_file_location('installed_adapt_fix3', instance / 'os/bin/adapt_config.py')
    scanner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scanner)
    corpus = json.loads((ROOT / 'tests/fixtures/scan_corpus.json').read_text(encoding='utf-8'))
    t.verify('扫描题库分组完整', set(corpus) == {'block', 'allow'})
    for group, expected in (('block', True), ('allow', False)):
        cases = corpus[group]
        t.verify('扫描题库每组至少一百五十条 ' + group, len(cases) >= 150, str(len(cases)))
        t.verify('扫描题库每条类别与文本齐全 ' + group,
                 all(isinstance(case, dict) and isinstance(case.get('category'), str)
                     and case['category'].strip() and isinstance(case.get('text'), str)
                     and case['text'].strip() for case in cases))
        t.verify('扫描题库每组至少六类 ' + group, len({case['category'] for case in cases}) >= 6)
        t.verify('扫描题库每组不重复充数 ' + group, len({case['text'] for case in cases}) == len(cases))
        passed = 0
        for number, case in enumerate(cases, 1):
            if case.get('format') == 'json':
                sample_path = work / 'corpus-case.json'
                sample_path.write_text(case['text'], encoding='utf-8')
                issues = scanner.scan_path(sample_path)
            else:
                issues = scanner.scan_text(case['text'])
            matched = bool(issues) == expected
            passed += int(matched)
            t.verify('扫描题库 %s %d [%s] %r' % (group, number, case['category'], case['text']),
                     matched, '预期=%s；实际=%r；来源=%s' % (group, issues, case.get('source', '扩展题库')))
        print('题库统计｜%s｜%d/%d｜%.2f%%' % (group, passed, len(cases), 100 * passed / max(1, len(cases))))

    office = work / 'real-office'
    office.mkdir()
    w = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    s = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
    a = 'http://schemas.openxmlformats.org/drawingml/2006/main'
    p = 'http://schemas.openxmlformats.org/presentationml/2006/main'
    r = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    relns = 'http://schemas.openxmlformats.org/package/2006/relationships'
    contentns = 'http://schemas.openxmlformats.org/package/2006/content-types'
    xr = 'http://schemas.microsoft.com/office/spreadsheetml/2014/revision'
    guid = '{00000000-0001-0000-0000-000000000000}'

    def rels(rows):
        return '<Relationships xmlns="%s">%s</Relationships>' % (relns, ''.join(
            '<Relationship Id=%s Type=%s Target=%s%s/>' %
            (quoteattr(ident), quoteattr(r + '/' + kind), quoteattr(target),
             ' TargetMode="External"' if external else '') for ident, kind, target, external in rows))

    def package(label, suffix, body, extras=None):
        """常见真实部件路径、关系和命名空间；没有图片或嵌入二进制对象。"""
        entries = dict(extras or {})
        if suffix == '.docx':
            main = 'word/document.xml'
            mime = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml'
            entries[main] = '<w:document xmlns:w="%s" xmlns:r="%s"><w:body>%s</w:body></w:document>' % (w, r, body)
        elif suffix == '.xlsx':
            main = 'xl/workbook.xml'
            mime = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml'
            entries[main] = '<workbook xmlns="%s" xmlns:r="%s"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>' % (s, r)
            entries['xl/worksheets/sheet1.xml'] = '<worksheet xmlns="%s" xmlns:xr="%s" xr:uid="%s"><sheetData>%s</sheetData></worksheet>' % (s, xr, guid, body)
            links = [('rId1', 'worksheet', 'worksheets/sheet1.xml', False)]
            if 'xl/sharedStrings.xml' in entries:
                links.append(('rId2', 'sharedStrings', 'sharedStrings.xml', False))
            entries['xl/_rels/workbook.xml.rels'] = rels(links)
        else:
            main = 'ppt/presentation.xml'
            mime = 'application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml'
            entries[main] = '<p:presentation xmlns:p="%s" xmlns:r="%s"><p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst></p:presentation>' % (p, r)
            entries['ppt/_rels/presentation.xml.rels'] = rels([('rId1', 'slide', 'slides/slide1.xml', False)])
            entries['ppt/slides/slide1.xml'] = ('<p:sld xmlns:p="%s" xmlns:a="%s"><p:cSld><p:spTree>'
                '<p:nvGrpSpPr><p:cNvPr id="1" name="Group"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
                '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Text"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr/>'
                '<p:txBody><a:bodyPr/><a:lstStyle/>%s</p:txBody></p:sp></p:spTree></p:cSld></p:sld>') % (p, a, body)
        types = {main: mime,
                 'xl/worksheets/sheet1.xml': 'application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml',
                 'xl/sharedStrings.xml': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml',
                 'xl/comments1.xml': 'application/vnd.openxmlformats-officedocument.spreadsheetml.comments+xml',
                 'word/comments.xml': 'application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml',
                 'ppt/slides/slide1.xml': 'application/vnd.openxmlformats-officedocument.presentationml.slide+xml'}
        entries['[Content_Types].xml'] = ('<Types xmlns="%s"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>%s</Types>') % (contentns, ''.join(
                '<Override PartName=%s ContentType=%s/>' % (quoteattr('/' + name), quoteattr(value))
                for name, value in types.items() if name in entries))
        entries['_rels/.rels'] = rels([('rId1', 'officeDocument', main, False)])
        doc = office / (label + suffix)
        with zipfile.ZipFile(doc, 'w', zipfile.ZIP_DEFLATED) as archive:
            for name, value in entries.items():
                archive.writestr(name, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + value)
        return doc

    def scan_document(label, suffix, body, expected, extras=None):
        doc = package(label, suffix, body, extras)
        issues = scanner.scan_path(doc)
        t.verify('真实 Office ' + label, bool(issues) == bool(expected), repr(issues))
        return doc

    def paragraph(text, tag='t'):
        return '<w:p><w:r><w:%s>%s</w:%s></w:r></w:p>' % (tag, escape(text), tag)

    def inline_cell(ref, text):
        return '<c r="%s" t="inlineStr"><is><t>%s</t></is></c>' % (ref, escape(text))

    scan_document('Word正常结构属性', '.docx',
                  '<w:p w:rsidR="12345678"><w:pPr><w:spacing w:before="1234567890"/></w:pPr>'
                  '<w:r><w:t>蓝牙耳机，三元锂电池</w:t></w:r></w:p>', 0)
    scan_document('Excel真实GUID正常放行', '.xlsx', '<row r="1">' + inline_cell('A1', '扫地机器人，5200mAh') + '</row>', 0)
    scan_document('PowerPoint正常结构属性', '.pptx', '<a:p><a:r><a:t>清洁电器，IPX7</a:t></a:r></a:p>', 0)
    scan_document('Word修订删除报价', '.docx', '<w:p><w:del w:id="1" w:author="Demo" w:date="2026-12-19T12:00:00Z"><w:r><w:delText>USD 120</w:delText></w:r></w:del></w:p>', 1)
    scan_document('Word域代码邮箱', '.docx', paragraph(' HYPERLINK "mailto:buyer@example.invalid" ', 'instrText'), 1)
    scan_document('PowerPoint拆邮箱', '.pptx', '<a:p><a:r><a:t>buyer@exa</a:t></a:r><a:r><a:t>mple.invalid</a:t></a:r></a:p>', 1)
    for label in ('Account No.', 'Tel'):
        scan_document('Word跨格' + label, '.docx', '<w:tbl><w:tr><w:tc>' + paragraph(label) + '</w:tc><w:tc>' + paragraph('12345678') + '</w:tc></w:tr></w:tbl>', 1)
        scan_document('Excel跨格' + label, '.xlsx', '<row r="1">' + inline_cell('A1', label) + '<c r="B1"><v>12345678</v></c></row>', 1)
        sst = '<sst xmlns="%s" count="1" uniqueCount="1"><si><t>%s</t></si></sst>' % (s, escape(label))
        scan_document('Excel共享字串跨格' + label, '.xlsx', '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1"><v>12345678</v></c></row>', 1, {'xl/sharedStrings.xml': sst})
    for label, values in (('纯阶梯数量', ('500', '1000', '2000')), ('带MOQ阶梯数量', ('MOQ', '500', '1000', '2000'))):
        scan_document('Excel' + label, '.xlsx', '<row r="1">' + ''.join(inline_cell(chr(65 + i) + '1', value) for i, value in enumerate(values)) + '</row>', 0)
        scan_document('Word' + label, '.docx', '<w:tbl><w:tr>' + ''.join('<w:tc>' + paragraph(value) + '</w:tc>' for value in values) + '</w:tr></w:tbl>', 0)
    scan_document('Excel跨格金额仍拒绝', '.xlsx', '<row r="1">' + inline_cell('A1', 'USD') + '<c r="B1"><v>120</v></c></row>', 1)
    sst = '<sst xmlns="%s" count="1" uniqueCount="1"><si><r><t>buyer@exa</t></r><r><t>mple.invalid</t></r></si></sst>' % s
    scan_document('Excel共享字串拆邮箱', '.xlsx', '<row r="1"><c r="A1" t="s"><v>0</v></c></row>', 1, {'xl/sharedStrings.xml': sst})
    comments = '<comments xmlns="%s"><authors><author>Demo</author></authors><commentList><comment ref="A1" authorId="0"><text><r><t>buyer@exa</t></r><r><t>mple.invalid</t></r></text></comment></commentList></comments>' % s
    scan_document('Excel批注拆邮箱', '.xlsx', '<row r="1">' + inline_cell('A1', '蓝牙耳机') + '</row>', 1,
                  {'xl/comments1.xml': comments, 'xl/worksheets/_rels/sheet1.xml.rels': rels([('rId1', 'comments', '../comments1.xml', False)])})
    word_comments = '<w:comments xmlns:w="%s"><w:comment w:id="1" w:author="Demo"><w:p><w:r><w:t>buyer@exa</w:t></w:r><w:r><w:t>mple.invalid</w:t></w:r></w:p></w:comment></w:comments>' % w
    scan_document('Word批注拆邮箱', '.docx', paragraph('清洁电器'), 1,
                  {'word/comments.xml': word_comments, 'word/_rels/document.xml.rels': rels([('rId1', 'comments', 'comments.xml', False)])})
    textbox = '<w:p><w:r><w:pict xmlns:v="urn:schemas-microsoft-com:vml"><v:shape id="TextBox" type="#_x0000_t202"><v:textbox><w:txbxContent>%s</w:txbxContent></v:textbox></v:shape></w:pict></w:r></w:p>'
    doc = scan_document('Word嵌套文本框段落分隔', '.docx', textbox % (paragraph('1000') + paragraph('2000')), 0)
    lines = scanner.document_text(doc).splitlines()
    t.verify('文本框保留两个独立段落', '1000' in lines and '2000' in lines and not any('10002000' in line for line in lines), repr(lines))
    scan_document('Word文本框拆邮箱仍拒绝', '.docx', textbox % '<w:p><w:r><w:t>buyer@exa</w:t></w:r><w:r><w:t>mple.invalid</w:t></w:r></w:p>', 1)
    doc = scan_document('Excel公式与缓存值不粘连', '.xlsx', '<row r="1"><c r="A1"><f>10+2</f><v>12</v></c></row>', 0)
    extracted = scanner.document_text(doc)
    t.verify('公式和缓存值用空格分开', '10+2 12' in extracted and '10+212' not in extracted, repr(extracted))
    for label, target, expected in (
        ('邮件', 'mailto:buyer@example.invalid', 1),
        ('电话', 'tel:+12345678', 1),
        ('网页正常', 'https://example.invalid/catalogue', 0),
        ('网页包含邮箱', 'https://example.invalid/contact?email=buyer@example.invalid', 1),
    ):
        scan_document('Word链接Target' + label, '.docx', paragraph('产品资料'), expected,
                      {'word/_rels/document.xml.rels': rels([('rId5', 'hyperlink', target, True)])})

    # ROOT 之外的父目录链接也不能借子文件绕过；普通目录和系统别名仍可用。
    outside = work / 'outside-instance'
    outside.mkdir()
    (outside / 'ordinary').mkdir()
    (outside / 'ordinary/safe.txt').write_text('蓝牙耳机（虚构）', encoding='utf-8')
    (outside / 'shortcut').symlink_to(outside / 'ordinary', target_is_directory=True)
    try:
        result = scanner.scan_path(outside / 'shortcut/safe.txt')
        refused = bool(result)
    except ValueError:
        refused = True
    t.verify('实例根外祖先软链拒绝', refused)
    t.verify('实例根外普通祖先放行', not scanner.scan_path(outside / 'ordinary/safe.txt'))
    sensitive_tree = work / 'named-directories'
    sensitive = sensitive_tree / 'buyer@example.invalid'
    sensitive.mkdir(parents=True)
    t.verify('空敏感子目录名也扫描', bool(scanner.scan_path(sensitive_tree)))
    (sensitive / 'safe.txt').write_text('蓝牙耳机（虚构）', encoding='utf-8')
    t.verify('非空敏感子目录名也扫描', bool(scanner.scan_path(sensitive_tree)))

    html = work / 'encoded.html'
    for text in ('<p>&#36;120</p>', '<p>buyer&#64;example&#46;invalid</p>', '<p>10&#47;pc</p>'):
        html.write_text(text, encoding='utf-8')
        t.verify('HTML实体拒绝 ' + text, bool(scanner.scan_path(html)))
    html.write_text('<p>蓝牙耳机 &amp; 扫地机器人</p>', encoding='utf-8')
    t.verify('HTML正常实体不误伤', not scanner.scan_path(html))
    t.verify('文本还原JSON斜杠', bool(scanner.scan_text(r'10\/pc')))
    config = instance / 'trade/我的系统配置.md'
    config.write_text('```json\n{"broken": "10\\/pc",\n```\n', encoding='utf-8')
    try:
        scanner.export_config(instance)
        refused = False
    except ValueError:
        refused = True
    t.verify('非法JSON斜杠敏感不降级占位', refused)
    write_config(config, configuration())

    for when in ('2026-12-19t10:00:00Z', '2026-12-19t10:00:00.25z', '2026-12-19t10:00:00+0800'):
        data = configuration()
        data['生效']['同义词'][0]['确认时间'] = when
        write_config(config, data)
        t.expect('小写t时间可确认 ' + when, t.run(instance, 'adapt_config', 'check'))
        t.verify('小写t时间扫描不误伤 ' + when, not scanner.scan_text(when))
    for stage in (' 找线索', '找线索 ', '\t找线索'):
        data = configuration()
        data['生效']['阶段映射'][0]['阶段'] = [stage]
        write_config(config, data)
        t.expect('阶段首尾空白明确拒绝 ' + repr(stage), t.run(instance, 'adapt_config', 'check'), 1, includes=('空白',))

    # 每种主键均测整批拒绝：不能覆盖较早候选、删候选或修改文件时间。
    for kind, aliases in (('阶段映射', None), ('停用技能', None), ('同义词', ('新叫法', '新叫法')), ('同义词', ('新叫法', ' 新叫法 '))):
        data = configuration()
        for index in range(2):
            row = dict(类型=kind, 原话='候选说法甲' if index == 0 else '候选说法乙', 来源='虚构测试',
                       确认时间=None, 提出时间='2026-12-19T12:00:00+08:00')
            if kind == '阶段映射':
                row.update(五段='获客', 阶段=['找线索'])
            elif kind == '停用技能':
                row.update(技能='ft-trade-show')
            else:
                row.update(叫法=aliases[index], 技能='ft-chat-reply' if index == 0 else 'ft-email-drafter')
            data['候选'].append(row)
        write_config(config, data)
        before = (config.read_bytes(), config.stat().st_mtime_ns)
        label = kind + (' trim' if aliases and aliases[0] != aliases[1] else '')
        t.expect('同批同键确认拒绝 ' + label, t.run(instance, 'adapt_config', 'confirm', '--index', '1', '2',
                 '--quote', '确认所选候选（虚构）', '--time', '2026-12-19T12:00:00+08:00'), 1)
        t.verify('同批冲突零写入且候选保留 ' + label, before == (config.read_bytes(), config.stat().st_mtime_ns))
    write_config(config, configuration())


def fix4_suite(t, work, instance):
    """读者：AI。第四轮审查实际入口回归，所有资料均为虚构。"""
    import importlib.util
    spec = importlib.util.spec_from_file_location('fix4_scanner', instance / 'os/bin/adapt_config.py')
    scanner = importlib.util.module_from_spec(spec); spec.loader.exec_module(scanner)
    samples = [r'{"note":"报价\n120"}', r'{"note":"USD\t120","note":"safe"}',
               r'{"note":"报价\r120"}', r'{"note":"\u62a5\u4ef7\n120"}',
               r'{"price":120}', r'{"报价":120}', r'{"price":120,"price":"safe"}',
               r'{"pr\u0069ce":120,"price":"safe"}', r'{"price":[120,130]}',
               r'{"报价":[[120],[130]]}', r'{"price":[[120,130]],"price":"safe"}']
    for i, body in enumerate(samples):
        file = work / ('fix4-encoded-%s.json' % i); file.write_text(body)
        t.verify('fix4 JSON 转义全文扫描 %s' % i, bool(scanner.scan_path(file)))
        t.expect('fix4 JSON 命令行拒收 %s' % i, t.run(instance, 'adapt_config', 'scan', file), 1)
        result = t.run(instance, 'inbox', 'add', '--source', 'demo', '--file', file)
        t.expect('fix4 JSON 留在待审 %s' % i, result)
        ident = result.stdout.strip().split('：')[-1]
        target = instance / ('trade/knowledge/fix4-%s.json' % i)
        t.expect('fix4 JSON 不得 accept %s' % i, t.run(instance, 'inbox', 'accept', ident, '--to', target), 1)
        t.verify('fix4 JSON 拒收无写入回执 %s' % i, not target.exists() and not (instance/'os/inbox/receipts'/(ident+'.json')).exists())
        config = instance / 'trade/我的系统配置.md'
        config.write_text('```json\n'+body+'\n```\n')
        try:
            scanner.export_config(instance)
            rejected = False
        except ValueError:
            rejected = True
        t.verify('fix4 export 转义及重复键必须硬拦 %s' % i, rejected)
    write_config(config, configuration())
    t.expect('fix4 提候选保留来源', t.run(instance, 'adapt_config', 'propose', '--kind', '同义词',
             '--alias', '耳机买家接待', '--skill', 'ft-chat-reply', '--quote', '耳机买家接待就是聊天回复',
             '--source', '虚构访谈甲', '--time', '2026-12-19T12:00:00+08:00'))
    t.expect('fix4 确认候选', t.run(instance, 'adapt_config', 'confirm', '--index', '1', '--quote', '同意',
             '--time', '2026-12-20T00:00:00+08:00'))
    data = scanner.load(instance)[2]
    row = next(r for r in data['生效']['同义词'] if r['叫法'] == '耳机买家接待')
    t.verify('fix4 业务原话来源与确认原话分别保留', row['原话'] == '耳机买家接待就是聊天回复'
             and row['来源'] == '虚构访谈甲' and row['确认原话'] == '同意'
             and row['确认时间'] == '2026-12-20T00:00:00+08:00')
    # 同键冲突三种类型及前后空白归一，已由 fix3_suite 的四组零写入断言覆盖。
    write_config(config, configuration())
    target_work = work / 'fix4-upgrade'; target_work.mkdir()
    target, cmd, result = install(target_work); t.expect('fix4 重配演练安装', result)
    flow = target / 'trade/流程卡.md'; config = target / 'trade/我的系统配置.md'
    flow.write_text(flow.read_text()+'\n主人手改备注（虚构）\n')
    original = (flow.read_bytes(), flow.stat().st_mtime_ns, config.read_bytes(), config.stat().st_mtime_ns)
    answers_file = target_work / 'answers.json'; answers = json.loads(answers_file.read_text())
    answers['deal_stages'] = '找线索→新接需求→核方案→执行→老客'; answers_file.write_text(json.dumps(answers, ensure_ascii=False))
    result = subprocess.run(cmd+['--upgrade','--reconfigure'], capture_output=True, text=True, timeout=180)
    t.expect('fix4 手改流程卡重配成功', result)
    t.verify('fix4 保留个人文件且无 new', original == (flow.read_bytes(), flow.stat().st_mtime_ns, config.read_bytes(), config.stat().st_mtime_ns)
             and not list(flow.parent.glob('流程卡.md*.new')) and not list(flow.parent.glob('我的系统配置.md*.new')))
    t.verify('fix4 新回答已保存', json.loads((target/'os/answers.json').read_text())['deal_stages'] == answers['deal_stages'])
    pending = target/'os/pending-merges.md'
    t.verify('fix4 重配分叉已登记', '- [ ] 【重配核对】' in pending.read_text())
    t.run(target, 'health'); health = json.loads((target/'os/state/health-latest.json').read_text())
    t.verify('fix4 重配分叉体检黄灯', next(r for r in health['items'] if r['name']=='待合并更新')['color']=='yellow')
    result = subprocess.run(cmd+['--upgrade'], capture_output=True, text=True, timeout=180)
    t.expect('fix4 普通升级仍保留未解冲突', result)
    t.verify('fix4 重配提醒不会随升级消失', '- [ ] 【重配核对】' in pending.read_text())
    old_answers = target/'os/answers.json'; old = json.loads(old_answers.read_text()); old.pop('trade_terms'); old_answers.write_text(json.dumps(old))
    result = subprocess.run(cmd+['--upgrade','--reconfigure'], capture_output=True, text=True, timeout=180)
    t.expect('fix4 缺旧字段重配不崩溃', result)
    t.verify('fix4 缺旧字段不覆写手改流程卡', original[0] == flow.read_bytes())
    flow.write_text(flow.read_text().replace('接需求','新接需求'))
    resolved = flow.read_text()
    for prefix in ('- 成交阶段：', '- 成交阶段:', '  - 成交阶段：'):
        flow.write_text(resolved + '\n' + prefix + '找线索→接需求→核方案→执行→老客\n')
        result = subprocess.run(cmd+['--upgrade'], capture_output=True, text=True, timeout=180)
        t.expect('fix4 矛盾重复字段刷新清单 ' + prefix, result)
        t.verify('fix4 新旧阶段并列不得假装对齐 ' + prefix, '- [ ] 【重配核对】' in pending.read_text())
    flow.write_text(resolved)
    result = subprocess.run(cmd+['--upgrade'], capture_output=True, text=True, timeout=180)
    t.expect('fix4 对齐后刷新清单', result)
    t.verify('fix4 对齐后解除重配提醒', '- [ ] 【重配核对】' not in pending.read_text())


def no_touch_suite(t, work):
    """真实 CLI 拒绝旧目录，逐文件核对内容和时间，拒绝时不新增文件。"""
    old = work / 'existing-owner-folder'
    old.mkdir()
    (old / 'AGENTS.md').write_text('主人既有规则（虚构）\n')
    (old / '.gitignore').write_text('owner-only\n')
    (old / '蓝牙耳机资料.txt').write_text('蓝牙耳机（虚构），原件不动。\n')
    before = t.snapshot(old)
    command = [sys.executable, '-B', str(ROOT / 'install/setup.py'),
               '--answers', str(ROOT / 'examples/trade-answers.example.json'), '--target', str(old)]
    for flags in ([], ['--reconfigure'], ['--upgrade'], ['--force']):
        result = subprocess.run(command + flags, capture_output=True, text=True, timeout=60)
        t.expect('已有普通文件夹拒绝安装 ' + str(flags), result, 1, includes=('停手',))
        t.verify('拒绝后原文件及修改时间不变 ' + str(flags), t.snapshot(old) == before)
        t.verify('拒绝后没有补建子目录 ' + str(flags), not any(p.is_dir() for p in old.iterdir()))
    empty = work / 'existing-empty-folder'; empty.mkdir()
    result = subprocess.run(command[:-1] + [str(empty)], capture_output=True, text=True, timeout=60)
    t.expect('已存在空目录也不得安装', result, 1, includes=('新目录',))
    t.verify('拒绝后空目录仍为空', not list(empty.iterdir()))
    link = work / 'old-folder-link'; link.symlink_to(old, target_is_directory=True)
    result = subprocess.run(command[:-1] + [str(link)], capture_output=True, text=True, timeout=60)
    t.expect('指向旧目录的符号链接拒绝首次安装', result, 1)
    t.verify('链接目标原件不动', link.is_symlink() and t.snapshot(old) == before)
    dangling = work / 'dangling-link'; destination = work / 'not-created'
    dangling.symlink_to(destination, target_is_directory=True)
    result = subprocess.run(command[:-1] + [str(dangling)], capture_output=True, text=True, timeout=60)
    t.expect('悬空链接不当作新目录', result, 1)
    t.verify('悬空链接目标未创建', not destination.exists())


    # 模拟真正开始写入后的中断：可识别半安装，但普通旧目录仍不得借升级补装。
    import importlib.util
    from unittest import mock
    spec = importlib.util.spec_from_file_location('task16_installer', ROOT / 'install/setup.py')
    installer = importlib.util.module_from_spec(spec); spec.loader.exec_module(installer)
    partial = work / 'interrupted-install'
    with mock.patch.object(installer, '_install', side_effect=RuntimeError('模拟中断')):
        try:
            installer.install({}, partial)
        except RuntimeError:
            pass
    t.verify('中断实例留下版本和账本', (partial/'VERSION').is_file() and (partial/installer.HASHES).is_file())
    result = subprocess.run(command[:-1] + [str(partial), '--upgrade'], capture_output=True, text=True, timeout=180)
    t.expect('显式升级可恢复中断的首次安装', result)
    t.verify('恢复后核心文件齐全', all((partial/rel).is_file() for rel in ('AGENTS.md', 'os/answers.json', 'trade/流程卡.md')))


def main():
    import tempfile
    import selftest as t
    root = ROOT / '.tmp-test'; root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root, prefix='adapt-config-standalone-') as tmp:
        suite(t, Path(tmp))
    print('通过 {} / 失败 {}'.format(t.PASSED, t.FAILED))
    return bool(t.FAILED)


if __name__ == '__main__':
    raise SystemExit(main())
