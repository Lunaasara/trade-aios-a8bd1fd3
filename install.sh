#!/bin/sh
# 读者：两者。从作者给的链接直接安装到本人电脑；临时文件装完即清，不留安装包。
# 用法：s=$(curl -fsSL <链接>/raw/main/install.sh) && sh -c "$s" trade <账号/仓库名> [安装器参数]
set -u
umask 077

stop() { printf '\n没有装成：%s\n' "$1" >&2; exit 1; }

[ "$(uname -s)" = Darwin ] || stop '这个入口目前只支持 Mac。Windows 请打开 PowerShell，粘贴作者发的 Windows 那一行。'

repo=${1:-}
[ $# -gt 0 ] && shift
case "$repo" in
    *[!A-Za-z0-9._/-]*|*/*/*|/*|*/|*..*|'') stop '安装命令不完整，请把作者发的那一行从头到尾重新复制。' ;;
    */*) ;;
    *) stop '安装命令不完整，请把作者发的那一行从头到尾重新复制。' ;;
esac

# 新 Mac 的 /usr/bin/python3 可能只是弹窗占位，先确认真的能用。
if [ "$(command -v python3)" = /usr/bin/python3 ] && ! xcode-select -p >/dev/null 2>&1; then
    stop '电脑上还没有 Python。请到 https://www.python.org 下载安装，然后关掉这个窗口、重新打开终端再粘贴一次。'
fi
python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1 ||
    stop '需要 Python 3.9 或更新版本。请到 https://www.python.org 下载安装，然后重新打开终端再粘贴一次。'

work=$(mktemp -d "${TMPDIR:-/tmp}/trade-os-install.XXXXXX") || stop '电脑的临时文件夹不能写入。'
cleanup() { case "$work" in */trade-os-install.*) rm -rf "$work" ;; esac; }
trap cleanup EXIT
trap 'exit 130' HUP INT TERM

echo '正在从作者的链接读取，请稍等……'
base=${TRADE_OS_SOURCE:-https://codeload.github.com}
curl -fsSL --connect-timeout 20 --retry 2 -o "$work/source.tgz" "$base/$repo/tar.gz/refs/heads/main" ||
    stop '链接打不开。可能是开放时间已过，也可能是这台电脑连不上 GitHub。先用浏览器打开链接试试，再联系作者。'
mkdir "$work/source" && tar -xzf "$work/source.tgz" -C "$work/source" --strip-components 1 ||
    stop '下载不完整，请重新粘贴一次。'
[ -f "$work/source/install/setup.py" ] || stop '链接里的内容不对，请联系作者。'

[ $# -gt 0 ] || set -- --simple
python3 -B -X utf8 "$work/source/install/setup.py" "$@"
