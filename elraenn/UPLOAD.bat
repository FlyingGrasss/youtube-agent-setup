@echo off
setlocal
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
set "SCRIPT=%~dp0.harness\youtube_upload.py"
python "%SCRIPT%" %*
if "%~1"=="" (
  echo.
  pause
)
