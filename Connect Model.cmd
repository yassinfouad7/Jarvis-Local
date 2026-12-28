@echo off
setlocal
cd /d "%~dp0"
if not exist "work\runtime\Scripts\python.exe" (
  echo Run Setup.cmd first.
  goto failed
)
work\runtime\Scripts\python.exe app\connection.py %*
if errorlevel 1 goto failed
if "%~1"=="" pause
exit /b 0
:failed
if "%~1"=="" pause
exit /b 1

