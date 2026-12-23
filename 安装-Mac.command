#!/bin/sh
# 读者：两者。在自己的电脑上运行，窗口保留结果。
cd -- "$(dirname -- "$0")" || exit 1
if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))'; then
    python3 -B -X utf8 "install/setup.py" --simple
    result=$?
else
    echo '需要 Python 3.9 或更新版本。请打开 https://www.python.org 安装，然后重新双击。不会自动下载。'
    result=1
fi
printf '\n按回车关闭窗口：'
read -r answer
exit "$result"
