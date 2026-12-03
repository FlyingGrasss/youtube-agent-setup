@echo off
setlocal
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
set "SCRIPT=%~dp0.harness\one_click.py"

if not "%~1"=="" goto args
set /p "INPUT=Drag the source MP4 here and press Enter: "
if "%INPUT%"=="" goto empty
python "%SCRIPT%" "%INPUT%"
goto done

:args
rem Forward the file plus any extra options (--name, --mask, --limit, ...).
python "%SCRIPT%" %*
goto done

:empty
echo No input file.
pause
exit /b 1

:done
echo.
echo Done. Output is in:
echo   elraenn\results after editing\final versions
pause
