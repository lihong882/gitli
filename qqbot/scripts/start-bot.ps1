# 启动 QQ 机器人（SnowLuma + AstrBot）
# 用法：在 PowerShell 中执行  powershell -ExecutionPolicy Bypass -File .\scripts\start-bot.ps1

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$logs = Join-Path $root 'logs'
New-Item -ItemType Directory -Force -Path $logs | Out-Null

# --- 0. QQ 客户端（必须先登录，SnowLuma 才能注入） ---
$qqPath = 'C:\Program Files\Tencent\QQNT\QQ.exe'
$qq = Get-Process -Name QQ -ErrorAction SilentlyContinue
if ($qq) {
    Write-Host "[QQ] 已在运行 (PID: $($qq.Id -join ','))"
} elseif (Test-Path $qqPath) {
    Start-Process -FilePath $qqPath
    Write-Host "[QQ] 已拉起，等待登录（最多 60 秒）..."
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 2
        if (Get-Process -Name QQ -ErrorAction SilentlyContinue) { break }
    }
    if (Get-Process -Name QQ -ErrorAction SilentlyContinue) {
        Start-Sleep -Seconds 8
        Write-Host "[QQ] 进程已就绪"
    } else {
        Write-Host "[QQ] 启动超时，请手动打开 QQ 并登录"
    }
} else {
    Write-Host "[QQ] 找不到 QQ.exe，请手动打开 QQ 并登录"
}

# --- 1. SnowLuma（协议端，负责 hook QQ） ---
$snow = Get-Process -Name node -ErrorAction SilentlyContinue |
    Where-Object { $_.Path -like '*\SnowLuma\node.exe' }
if ($snow) {
    Write-Host "[SnowLuma] 已在运行 (PID: $($snow.Id -join ','))"
} else {
    $env:SNOWLUMA_ACCEPT_EULA = '1'
    $env:SNOWLUMA_ACCEPT_PRIVACY = '1'
    $env:SNOWLUMA_LOG_LEVEL = 'info'
    Start-Process -FilePath (Join-Path $root 'SnowLuma\node.exe') `
        -ArgumentList '.\index.mjs' `
        -WorkingDirectory (Join-Path $root 'SnowLuma') `
        -RedirectStandardOutput (Join-Path $logs 'snowluma.out.log') `
        -RedirectStandardError (Join-Path $logs 'snowluma.err.log') `
        -WindowStyle Hidden
    Write-Host "[SnowLuma] 已启动，WebUI: http://127.0.0.1:5099"
}

# --- 2. AstrBot（机器人框架，负责对话与插件） ---
$astr = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -like 'python*' -and $_.CommandLine -like '*AstrBot*main.py*' }
if ($astr) {
    Write-Host "[AstrBot] 已在运行 (PID: $($astr.ProcessId -join ','))"
} else {
    $env:ASTRBOT_ROOT = (Join-Path $root 'AstrBot')
    # 中文 Windows 的控制台是 GBK，emoji 会让日志报 UnicodeEncodeError，强制 UTF-8
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    Start-Process -FilePath (Join-Path $root 'AstrBot\.venv\Scripts\python.exe') `
        -ArgumentList 'main.py' `
        -WorkingDirectory (Join-Path $root 'AstrBot') `
        -RedirectStandardOutput (Join-Path $logs 'astrbot.out.log') `
        -RedirectStandardError (Join-Path $logs 'astrbot.err.log') `
        -WindowStyle Hidden
    Write-Host "[AstrBot] 已启动，管理面板: http://127.0.0.1:6185"
}

Write-Host ''
Write-Host '提示：QQ 客户端需要处于登录状态；SnowLuma 会自动 hook 已登录的 QQ 进程。'
Write-Host '      若无反应，打开 http://127.0.0.1:5099 在“进程”页点 Load 手动注入。'
