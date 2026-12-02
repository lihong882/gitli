@echo off
set "ROOT=%~dp0..\qqbot"
set "ASTRBOT_ROOT=%ROOT%\AstrBot"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
cd /d "%ASTRBOT_ROOT%"
".venv\Scripts\python.exe" main.py 1>> "%ROOT%\logs\astrbot.out.log" 2>> "%ROOT%\logs\astrbot.err.log"
exit /b