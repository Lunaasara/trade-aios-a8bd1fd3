# 读者：两者。Windows 从作者给的链接直接安装到本人电脑；临时文件装完即清，不留安装包。
# 用法（PowerShell）：& ([scriptblock]::Create((irm <链接>/raw/main/install.ps1))) <账号/仓库名> [安装器参数]
$work = $null
try {
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue'
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

    $repo = [string]$args[0]
    $rest = @($args | Select-Object -Skip 1)
    if ($rest.Count -eq 0) { $rest = @('--simple') }
    if ($repo -notmatch '^[A-Za-z0-9_-][A-Za-z0-9._-]*/[A-Za-z0-9_-][A-Za-z0-9._-]*$') {
        throw '安装命令不完整，请把作者发的那一行从头到尾重新复制。'
    }

    # Windows 自带的 python 可能只是商店占位，逐个试到真的能用为止。
    $python = $null; $pre = @()
    foreach ($candidate in @(@('py', '-3'), @('python'), @('python3'))) {
        if (-not (Get-Command $candidate[0] -CommandType Application -ErrorAction SilentlyContinue)) { continue }
        $extra = @($candidate | Select-Object -Skip 1)
        $answer = ''
        try { $answer = & $candidate[0] @extra -c 'import sys; print(int(sys.version_info >= (3, 9)))' } catch { }
        if ("$answer".Trim() -eq '1') { $python = $candidate[0]; $pre = $extra; break }
    }
    if (-not $python) {
        throw '需要 Python 3.9 或更新版本。请到 https://www.python.org 下载安装（安装时勾选 Add python.exe to PATH），然后重新打开 PowerShell 再粘贴一次。'
    }

    $work = Join-Path ([IO.Path]::GetTempPath()) ('tos-' + [Guid]::NewGuid().ToString('N').Substring(0, 8))
    New-Item -ItemType Directory -Path $work | Out-Null
    Write-Host '正在从作者的链接读取，请稍等……'
    try {
        Invoke-WebRequest -UseBasicParsing -Uri "https://codeload.github.com/$repo/tar.gz/refs/heads/main" -OutFile (Join-Path $work 's.tgz')
    } catch {
        throw '链接打不开。可能是开放时间已过，也可能是这台电脑连不上 GitHub。先用浏览器打开链接试试，再联系作者。'
    }

    # 用 Python 解包，中文文件名不受系统编码影响。
    $unpack = @'
import sys, tarfile
with tarfile.open(sys.argv[1]) as tar:
    keep = []
    for item in tar.getmembers():
        parts = item.name.split('/', 1)
        if len(parts) == 2 and parts[1] and '..' not in parts[1].split('/') and (item.isfile() or item.isdir()):
            item.name = parts[1]
            keep.append(item)
    tar.extractall(sys.argv[2], members=keep)
'@
    $helper = Join-Path $work 'unpack.py'
    [IO.File]::WriteAllText($helper, $unpack)
    $source = Join-Path $work 's'
    & $python @pre -B $helper (Join-Path $work 's.tgz') $source
    $setup = Join-Path $source 'install\setup.py'
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $setup)) { throw '下载不完整，请重新粘贴一次。' }

    & $python @pre -B -X utf8 $setup @rest
    if ($LASTEXITCODE -ne 0) { Write-Host '没有装成，原因见上面的中文说明。' -ForegroundColor Yellow }
} catch {
    Write-Host ('没有装成：' + $_.Exception.Message) -ForegroundColor Yellow
} finally {
    if ($work -and (Test-Path -LiteralPath $work)) { Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue }
}
