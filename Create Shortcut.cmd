@echo off
cd /d "%~dp0"
if not exist "work\runtime\Scripts\python.exe" (
  echo Run Setup.cmd first.
  pause
  exit /b 1
)
work\runtime\Scripts\python.exe tools\shortcut.py
pause

