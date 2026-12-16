@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
title Shanghai AI Job Agent
set "PYTHONUTF8=1"
python -u agent.py --open %*
if errorlevel 1 (
    echo.
    echo Run stopped. Review the message above before retrying.
)
pause
