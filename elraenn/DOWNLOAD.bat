@echo off
setlocal
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
set "SCRIPT=%~dp0.harness\download.py"
python "%SCRIPT%" %*
echo.
pause
