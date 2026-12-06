@echo off
setlocal
cd /d "%~dp0"

if not exist "Runtime\Python\python.exe" (
  echo [ERROR] Runtime\Python\python.exe not found.
  pause
  exit /b 1
)
if not exist "launcher\server\bridge.py" (
  echo [ERROR] launcher\server\bridge.py not found.
  pause
  exit /b 1
)

echo [EliteEpoch] Using Runtime\Python\python.exe
"Runtime\Python\python.exe" -B "launcher\server\bridge.py" --port 18820 %*
set CODE=%ERRORLEVEL%
if not "%CODE%"=="0" (
  echo [ERROR] Panel exited with code %CODE%.
  pause
)
exit /b %CODE%
