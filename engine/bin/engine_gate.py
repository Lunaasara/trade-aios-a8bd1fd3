#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。五家同一交付规则，来源绑定运行与回执。"""
import sys
sys.dont_write_bytecode=True
from muse_gate import main
from trade_common import main_guard
if __name__=='__main__':sys.exit(main_guard(main))
