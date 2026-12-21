#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。离线重建零安装精选包；只读 engine/knowledge，发布前可 --check。"""
import argparse
import importlib.util
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
# 人工按跨行业、常用业务环节选取；固定顺序，文件暂缺时报告，不拿窄场景凑数。
# 35 份知识 + 4 份空白公司档案 + 1 份 README = 最多 40 份。
SELECTION = {
    'playbooks': ['pb-19', 'pb-15', 'pb-16', 'pb-09', 'pb-37', 'pb-13',
                  'pb-25', 'pb-31', 'pb-02', 'pb-28', 'pb-38', 'pb-45',
                  'pb-23', 'pb-34'],
    'cards': ['card-02', 'card-09', 'card-10', 'card-12', 'card-14', 'card-15',
              'card-27', 'card-30', 'card-37', 'card-39', 'card-40', 'card-46'],
    'course-methods': ['cm-46', 'cm-47', 'cm-53', 'cm-54', 'cm-56', 'cm-58', 'cm-60'],
    'cases': ['case-01'],
    'scenes': ['scenes-01'],
}
PROFILE_FILES = ('company-basics.md', 'product-master.md', 'caliber-table.md',
                 'cert-master-table.md')
NUMBER = r'\d[\d,]*(?:\.\d+)?(?:\s*[–—~至-]\s*\d[\d,]*(?:\.\d+)?)?'
CURRENCY = r'(?:USD|EUR|GBP|CNY|RMB|US\$|[\$￥¥€£]|美元|欧元|英镑|人民币|元)'
MONEY_NUMBER = '(?:' + NUMBER + r'|[零一二三四五六七八九十百千万亿两]+)'
AMOUNT = re.compile(CURRENCY + r'\s*' + MONEY_NUMBER + r'\s*(?:万|亿|million|billion)?' +
                    '|' + MONEY_NUMBER + r'\s*(?:万|亿|million|billion)?\s*' + CURRENCY, re.I)
DISCOUNT = re.compile(
    r'((?:降价|折扣|返利|返还|佣金|毛利率|利润率|降幅|涨价|涨幅|让利|加价|高出基础档位)'
    r'[^\d%。，；;\n]{0,16})' + NUMBER + r'\s*%'
    r'(?:\s*(?:到|至|[-~–—])\s*' + NUMBER + r'\s*%)?')


def without_prices(text):
    """只在零安装副本抹去示例金额/折扣数字，保留源知识原件。"""
    text = AMOUNT.sub('【示例金额已省略】', text)
    return DISCOUNT.sub(r'\1【示例比例已省略】', text)


def price_data(path, text):
    """允许谈判/报价方法，拒绝价目文件或具体货币报价；不把方法中的“价格”二字当底价。"""
    return (bool(re.search(r'price|pricing|价目|底价|成本表', path.name, re.I)) or
            bool(AMOUNT.search(text)) or bool(DISCOUNT.search(text)))


def expected_files(root=ROOT):
    spec = importlib.util.spec_from_file_location('zero_install_adapter', root / 'install/setup.py')
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    expected, skipped = {}, []
    for layer, stems in SELECTION.items():
        for stem in stems:
            rel = Path(layer) / (stem + '.md')
            source = root / 'engine/knowledge' / rel
            if not source.is_file() or source.is_symlink():
                skipped.append(f'{rel}：尚未提供普通文件')
                continue
            text = without_prices(source.read_text(encoding='utf-8'))
            if price_data(source, text):
                skipped.append(f'{rel}：含具体价格，未纳入')
                continue
            expected[rel] = adapter.instance_paths(text)
    for name in PROFILE_FILES:
        source = root / 'trade/company-profile' / name
        text = source.read_text(encoding='utf-8')
        if source.is_symlink() or price_data(source, text):
            raise ValueError(f'基础档案不是可分享的无价普通文件：{source}')
        expected[Path('company-profile') / name] = adapter.instance_paths(text)
    lines = [
        '# 零安装知识包', '', '读者：两者。', '',
        '由 `python3 -B tests/build_zero_install.py` 从发布模板生成；发布前重跑，'
        '`--check` 只检查是否与当前源文件一致。只读源知识，不修改源正文。', '',
        '按跨行业常用环节精选；蓝牙耳机公司只是虚构示范，须结合主人的产品、市场、渠道逐条判断适用性。'
        '固定精选项暂缺时跳过并报告，不以别的文件凑数。', '',
        '你要做的是把外贸版和我原有的内容融合、补强，不准替换或删掉我原来的任何内容；冲突的地方列出来让我选。', '',
        '原有流程话术全部保留，补充建议经主人点头才加；表达习惯按原有，业务规则让主人选，安全限制只停相关越线动作。'
        '冲突最多列 5 条，其余默认按原有。零安装版不执行本地 gate 或托管块工具，不生成机器验收回执；'
        '本地托管块属于电脑版能力，云端标记保留、容量和全文回读待验证，失败退回独立知识文件＋每次显式加载。', '',
        '多业务部首版仅面向有电脑、有本地正本的实例；纯云端不支持 unit add，先用产品线标签。所有部价目均不入询盘包。', '',
        '教学原件中的示例金额与折扣数字仅在本副本中省略；数量、期限与非价格判据保留。', '',
        f'本包共 {len(expected) + 1} 份 Markdown（含本说明与 4 份空白基础档案，上限 40）。', '',
        '在新建的私密项目或独立知识库新增 `zero-install/INSTRUCTIONS.md` 与以下方法副本，原有文件不动；'
        '是否贴入系统说明由主人决定，不自动改已有设置。不贴时每次显式读取，不保证跨会话记住习惯；'
        '基础档案只填允许交给所选 AI 的产品与对外口径，并将项目设为私有。', '',
        '不要上传价目表、成本、折扣、报价历史、客户卡、客户名单、真实往来明细、合同原件或密钥。'
        '本包不含价格数据；方法可以讨论议价，但不能当成获批数字。', '',
        '网页版不执行本地查询命令；直接读取已上传的匹配知识，交付末尾列实际参考文件。'
        '无命中照常做并说明。命中上专家触发条件先使用专家方法。'
        '只生成不含价格的客户草稿，主人亲自发送，不宣称本地工具已经运行。', '',
        '## 精选清单', '',
    ]
    for rel in expected:
        lines.append(f'- [{rel}]({rel.as_posix()})')
    if skipped:
        lines += ['', '## 本次未纳入', ''] + ['- ' + item for item in skipped]
    expected[Path('README.md')] = '\n'.join(lines) + '\n'
    assert len(expected) <= 40
    return expected, skipped


def check(root=ROOT):
    expected, _ = expected_files(root)
    target = root / 'zero-install/knowledge'
    actual = {p.relative_to(target) for p in target.rglob('*') if p.is_file() or p.is_symlink()}
    errors = [f'多余文件：{p}' for p in sorted(actual - expected.keys())]
    for rel, text in expected.items():
        path = target / rel
        if path.is_symlink() or not path.is_file() or path.read_text(encoding='utf-8') != text:
            errors.append(f'缺失或内容过期：{rel}')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        errors = check()
        print('\n'.join(errors) if errors else '零安装精选包检查通过（≤40 份，无价格数据）')
        return bool(errors)
    expected, skipped = expected_files()
    target = ROOT / 'zero-install/knowledge'
    if target.is_symlink() or any(p.is_symlink() for p in target.rglob('*')):
        raise ValueError('零安装输出目录含软链接，拒绝跟随或改写')
    # 此目录为可重建发布产物；先算完整结果，再移除旧精选项。
    for path in target.rglob('*'):
        if path.is_file() and path.relative_to(target) not in expected:
            path.unlink()
    for rel, text in expected.items():
        path = target / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
    print(f'已生成零安装精选包：{len(expected)} 份（含说明与基础档案）')
    for item in skipped:
        print('跳过：' + item)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
