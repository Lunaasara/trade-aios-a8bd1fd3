#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读者：两者。Muse 设置兼容入口，通用实现见 engine_setup。"""
import sys
sys.dont_write_bytecode=True
from engine_setup import *
if __name__=='__main__':sys.exit(main_guard(main))
