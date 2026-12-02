@echo off
rem Close optional background apps to free RAM. They stay installed and usable,
rem they simply will not start automatically with Windows any more.
for %%p in (QQMusic.exe QQLive.exe KuGou.exe steam.exe steamwebhelper.exe OneDrive.exe BaiduNetdisk.exe) do (
  taskkill /IM %%p /F >nul 2>&1
)
echo Optional background apps closed.
echo (Autostart for them is already disabled; double-click "恢复开机自启.reg" to undo.)
timeout /t 3 >nul
exit /b
