#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。内部报价分项核算，只算不保存，不代表已批准的对客价格。"""
import sys
sys.dont_write_bytecode = True
import datetime as dt
from decimal import Decimal, DecimalException, localcontext
from customer import ChineseParser, nonnegative_int, parse_unit_args


def amount(value):
    try:
        number = Decimal(value)
        if not number.is_finite() or number < 0:
            raise ValueError
        return number
    except (DecimalException, ValueError):
        import argparse
        raise argparse.ArgumentTypeError('请填写不小于零的有限数字，不能填负数、NaN 或无穷')


def main(argv=None):
    parser = ChineseParser(description='内部报价计算器；所有费用填报价币种总额，汇率只换算工厂单价')
    parser.add_argument('--term', choices=['EXW', 'FOB', 'CFR', 'CIF', 'DAP', 'DDP'], required=True)
    parser.add_argument('--unit-price', required=True, type=amount, help='工厂单价；给 --fx 时视为人民币')
    parser.add_argument('--qty', required=True, type=nonnegative_int, help='数量，必须是正整数')
    parser.add_argument('--currency', default='USD', help='报价币种，默认 USD')
    parser.add_argument('--inland', type=amount, help='内陆运杂费总额，FOB 及以上必填，可显式填 0')
    parser.add_argument('--freight', type=amount, help='运输费总额，CFR、CIF、DAP、DDP 必填')
    parser.add_argument('--insurance-rate', type=amount, default=Decimal('0.003'), help='CIF 保险费率，默认 0.003')
    parser.add_argument('--duty-rate', type=amount, help='DDP 关税率，如 10%% 填 0.1')
    parser.add_argument('--dest-charges', type=amount, help='DAP、DDP 目的地费用总额')
    parser.add_argument('--fx', type=amount, help='1 单位外币对应多少人民币，例如 USD 填 7.2，则人民币单价除以 7.2')
    parser.add_argument('--valid-days', type=nonnegative_int, default=30, help='报价有效天数，默认 30')
    a = parse_unit_args(parser, argv, write=False)
    if a.qty <= 0:
        parser.error('--qty（数量）必须大于零')
    if a.fx is not None and a.fx <= 0:
        parser.error('--fx（汇率）必须大于零')
    if not a.currency.isascii() or not a.currency.isalpha() or len(a.currency) != 3:
        parser.error('--currency 请填写三位币种代码，例如 USD、EUR 或 CNY')
    required = []
    if a.term != 'EXW':
        required.append(('inland', '--inland（内陆运杂费总额）'))
    if a.term in ('CFR', 'CIF', 'DAP', 'DDP'):
        required.append(('freight', '--freight（运输费总额）'))
    if a.term in ('DAP', 'DDP'):
        required.append(('dest_charges', '--dest-charges（目的地费用总额）'))
    if a.term == 'DDP':
        required.append(('duty_rate', '--duty-rate（关税率）'))
    missing = [label for attr, label in required if getattr(a, attr) is None]
    if missing:
        parser.error(a.term + ' 缺少：' + '、'.join(missing) + '；免费也须明确填 0')
    try:
        deadline = dt.date.today() + dt.timedelta(days=a.valid_days)
    except (OverflowError, ValueError):
        parser.error('--valid-days 太大，无法计算有效截止日')
    try:
        with localcontext() as ctx:
            ctx.prec = 40
            unit = a.unit_price / a.fx if a.fx is not None else a.unit_price
            goods = unit * a.qty
            total = goods
            rows = [('工厂货值', goods)]
            if a.term != 'EXW':
                total += a.inland
                rows.append(('内陆运杂费', a.inland))
            if a.term in ('CFR', 'CIF', 'DAP', 'DDP'):
                total += a.freight
                rows.append(('运输费', a.freight))
            if a.term == 'CIF':
                multiplier = Decimal('1.1') * a.insurance_rate
                if multiplier >= 1:
                    parser.error('--insurance-rate 过高：费率乘以 110% 必须小于 1')
                insured_total = total / (1 - multiplier)
                rows.append(('保险费（按最终发票额的 110% 投保）', insured_total - total))
                total = insured_total
            if a.term == 'DDP':
                duty = total * a.duty_rate
                rows.append(('关税（内部估算税基为货值＋内陆费＋运输费）', duty))
                total += duty
            if a.term in ('DAP', 'DDP'):
                rows.append(('目的地费用', a.dest_charges))
                total += a.dest_charges
            per_unit = total / a.qty
            # 防止极大输入产生不可用的金额输出。
            if not total.is_finite() or total.adjusted() > 30:
                parser.error('金额过大，无法给出可用的核算结果')
    except DecimalException:
        parser.error('数字超出可核算范围，请检查金额、数量与费率')
    currency = a.currency.upper()
    print('内部核算｜{}｜{} 件｜{}'.format(a.term, a.qty, currency))
    if a.fx is not None:
        print('换算口径：1 {} = {} 人民币；工厂单价换算为 {:.6f} {}'.format(currency, a.fx, unit, currency))
    for label, value in rows:
        print('{}：{:.2f} {}'.format(label, value, currency))
    print('合计：{:.2f} {}'.format(total, currency))
    print('每件单价：{:.4f} {}'.format(per_unit, currency))
    print('报价有效期截止日：' + deadline.isoformat())
    if a.term in ('DAP', 'DDP'):
        print('目的地费用请填全本方承担的项目；DDP 其他进口税费如适用也需计入，关税税基须按订单核实。')
    unused = []
    if a.term == 'EXW' and a.inland is not None:
        unused.append('--inland')
    if a.term in ('EXW', 'FOB') and a.freight is not None:
        unused.append('--freight')
    if a.term not in ('DAP', 'DDP') and a.dest_charges is not None:
        unused.append('--dest-charges')
    if a.term != 'DDP' and a.duty_rate is not None:
        unused.append('--duty-rate')
    if unused:
        print('当前术语未计入这些费用参数：' + '、'.join(unused))
    print('数字只供内部核算，对客报价以当前业务部登记的已批价目为准，过 L2 人审')
    return 0


if __name__ == '__main__':
    sys.exit(main())
