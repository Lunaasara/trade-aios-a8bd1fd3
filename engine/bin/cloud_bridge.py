#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。Muse/Grok 云端桥兼容别名。"""
import sys
sys.dont_write_bytecode=True
from muse_bridge import main
from trade_common import main_guard
if __name__=='__main__':sys.exit(main_guard(main))
