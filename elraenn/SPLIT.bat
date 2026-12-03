@echo off
setlocal
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
set "SCRIPT=%~dp0.harness\split_scenes.py"

if "%~1"=="" (
  set /p "INPUT=Drag the long compilation MP4 here and press Enter: "
) else (
  set "INPUT=%~1"
)

if "%INPUT%"=="" (
  echo No input file.
  pause
  exit /b 1
)

python "%SCRIPT%" "%INPUT%"
echo.
echo Output folder: original clips\RRaenee\split\^<video name^>\
pause
