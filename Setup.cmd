@echo off
setlocal
cd /d "%~dp0"
where uv.exe >nul 2>&1
if errorlevel 1 (
  echo Install uv first. In PowerShell run: winget install --id astral-sh.uv -e
  echo Then reopen this folder and run Setup.cmd again.
  pause
  exit /b 1
)
echo Jarvis Local 0.9.0-beta.2    /    Windows x64
echo Default install downloads about 380 MB of voice models. See README.md for choices.
uv run --no-project --no-config --python 3.11 tools\setup.py %*
if errorlevel 1 (
  echo Setup did not finish. Check the message above and retry.
  if "%~1"=="" pause
  exit /b 1
)
echo Ready. Run Connect Model.cmd and then Start Jarvis.cmd.
if "%~1"=="" pause

