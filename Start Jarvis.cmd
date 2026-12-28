@echo off
setlocal
cd /d "%~dp0"
if not exist "work\runtime\Scripts\python.exe" (
  echo Run Setup.cmd first.
  goto failed
)
start "" "work\runtime\Scripts\pythonw.exe" "app\Jarvis.pyw"
exit /b 0
:failed
if "%~1"=="" pause
exit /b 1

