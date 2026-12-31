@echo off
setlocal
set "PYTHONUTF8=1"
set "exe=.venv\Scripts\python.exe"
if exist "%exe%" goto deps
echo Creating local Python environment...
py -3.10 -m venv .venv 2>nul || python -m venv .venv || py -3 -m venv .venv || exit /b 1
:deps
"%exe%" -c "import lz4.block, texture2ddecoder" 2>nul && goto run
echo Installing dependencies...
"%exe%" -m pip install --only-binary=:all: -r requirements.txt || exit /b 1
:run
"%exe%" launcher.py %*
exit /b %errorlevel%
