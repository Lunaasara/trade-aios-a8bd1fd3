@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
py -3 -c "import sys; sys.exit(sys.version_info < (3,9))" >nul 2>&1
if not errorlevel 1 goto use_py
python -c "import sys; sys.exit(sys.version_info < (3,9))" >nul 2>&1
if not errorlevel 1 goto use_python
echo Python 3.9 or newer is required. Please install it from https://www.python.org and run this file again.
echo Nothing will be downloaded automatically.
set "result=1"
goto finish
:use_py
py -3 -B -X utf8 "install\setup.py" --simple
set "result=%errorlevel%"
goto finish
:use_python
python -B -X utf8 "install\setup.py" --simple
set "result=%errorlevel%"
:finish
pause
exit /b %result%
