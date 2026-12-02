@echo off
if exist "%~dp0keys.pid" (
  for /f "usebackq delims=" %%p in ("%~dp0keys.pid") do taskkill /PID %%p /F >nul 2>&1
  del "%~dp0keys.pid" >nul 2>&1
)
timeout /t 1 >nul
set "PYW=C:\Users\li091\AppData\Local\Programs\Python\Python311\pythonw.exe"
start "" "%PYW%" "%~dp0keys-daemon.py"
echo Pet key-helper restarted.
timeout /t 2 >nul
exit /b