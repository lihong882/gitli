# 停止 QQ 机器人（SnowLuma + AstrBot）
# 用法：在 PowerShell 中执行  powershell -ExecutionPolicy Bypass -File .\scripts\stop-bot.ps1

$ErrorActionPreference = 'Continue'

Get-Process -Name node -ErrorAction SilentlyContinue |
    Where-Object { $_.Path -like '*\SnowLuma\node.exe' } |
    ForEach-Object { Write-Host "[SnowLuma] 停止 PID $($_.Id)"; Stop-Process -Id $_.Id -Force }

Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -like 'python*' -and $_.CommandLine -like '*AstrBot*main.py*' } |
    ForEach-Object { Write-Host "[AstrBot] 停止 PID $($_.ProcessId)"; Stop-Process -Id $_.ProcessId -Force }

Write-Host '已停止。QQ 客户端本身不会被关闭。'
