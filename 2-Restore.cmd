@echo off
setlocal
cd /d "%~dp0" || exit /b 1
chcp 65001 >nul
call start-near.cmd restore
if errorlevel 1 echo Please check the error above.
pause
