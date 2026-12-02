@echo off
if exist "%~dp0keys.pid" (
  for /f "usebackq delims=" %%p in ("%~dp0keys.pid") do taskkill /PID %%p /F >nul 2>&1
  del "%~dp0keys.pid" >nul 2>&1
)
echo Pet key-helper stopped (the pet keeps running).
timeout /t 2 >nul
exit /b