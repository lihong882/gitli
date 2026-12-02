# DS鲸鱼娘桌宠 · 按键表执行器
#
# 用法：
#   .\pet-keys.ps1 -List                  列出所有可触发的动作
#   .\pet-keys.ps1 爱心                   触发「冒爱心动画」
#   .\pet-keys.ps1 -Keys "左Alt+Q"        直接按按键表原文执行
#
# 原理：激活桌宠窗口 → 用 SendInput 发送组合键。
# 依赖：桌宠程序（AstrBot 桌宠 / DS鲸鱼娘鼠控版）必须正在运行。

param(
    [Parameter(Position = 0)][string]$Action,
    [string]$Keys,
    [switch]$List,
    [string]$WindowTitle = "AstrBot 桌宠"
)

$ErrorActionPreference = 'Stop'

# ---- 按键表：动作名 -> 按键表原文 -------------------------------------------
$MAP = [ordered]@{
    "头顶鲸"       = "左Alt+1"
    "发型切换"     = "左Alt+2"
    "摘掉发箍"     = "左Alt+3"
    "深色桌布"     = "左Alt+4"
    "鲸鱼放桌上"   = "Del+Numpad1"
    "蛋包饭模式"   = "Del+Numpad2"
    "挤番茄酱"     = "Del+Numpad3"
    "自拍手机"     = "Del+Numpad4"
    "自拍动画"     = "Del+Numpad5"
    "快速自拍"     = "Del+Numpad6"
    "喵喵手"       = "Del+Numpad7"
    "爱心"         = "Del+Numpad8"
    "双手比耶"     = "Del+Numpad9"
    "吐舌"         = "RightCtrl+M"
    "收起芭菲"     = "Multiply+3"
    "粉魔爪"       = "Multiply+4"
    "粉魔爪变白"   = "Multiply+5"
    "归位"         = "PageUp+PageDown"
    "吹泡泡糖"     = "RightCtrl+PageUp"
    "重锤出击"     = "RightCtrl+Del"
    "悲伤"         = "左Alt+Q"; "星星眼" = "左Alt+W"; "爱心眼" = "左Alt+E"
    "呆呆眼"       = "左Alt+R"; "闭眼口水" = "左Alt+T"; "大哭" = "左Alt+Y"
    "兴奋"         = "左Alt+U"; "晕晕眼" = "左Alt+I"; "生气" = "左Alt+O"
    "调皮"         = "左Alt+P"; "阴暗" = "左Alt+S"; "脸红" = "左Alt+D"
    "问号"         = "左Alt+F"; "汗" = "左Alt+G"; "感叹号" = "左Alt+H"
    "圆眼镜"       = "左Alt+J"; "方眼镜" = "左Alt+K"; "椭圆眼镜" = "左Alt+L"
    "墨镜"         = "左Alt+Z"; "情绪花花" = "左Alt+X"; "心跳" = "左Alt+C"
    "猫猫贴纸"     = "左Alt+V"; "兔兔贴纸" = "左Alt+B"; "蝴蝶结贴纸" = "左Alt+N"
    "吐魂"         = "左Alt+M"
}

# ---- 按键表原文 -> SendKeys 序列 ---------------------------------------------
function ConvertTo-SendKeys([string]$combo) {
    $parts = $combo -split '\+', 2
    $modRaw = $parts[0].Trim()
    $keyRaw = $parts[1].Trim()

    $mods = @()
    switch -Regex ($modRaw) {
        '^(左)?Alt$'      { $mods += '%' }
        '^(右)?Ctrl$'     { $mods += '^' }
        '^Del$'           { $mods += '{DEL}' }   # Del 作为修饰键（按住 Del 再按数字键盘）
        '^Multiply$'      { $mods += '{MULTIPLY}' }
        '^PageUp$'        { $mods += '{PGUP}' }
        default           { throw "不认识的修饰键: $modRaw" }
    }

    $key = switch -Regex ($keyRaw) {
        '^[0-9]$'              { $keyRaw }
        '^Numpad([0-9])$'      { "{NUMP$($Matches[1])}" }
        '^PageUp$'             { '{PGUP}' }
        '^PageDown$'           { '{PGDN}' }
        '^Del$'                { '{DEL}' }
        '^.$'                  { $keyRaw.ToLower() }
        default                { throw "不认识的按键: $keyRaw" }
    }
    return ($mods -join '') + $key
}

# ---- 激活桌宠窗口 ------------------------------------------------------------
function Focus-PetWindow([string]$title) {
    $proc = Get-Process | Where-Object { $_.MainWindowTitle -like "*$title*" } | Select-Object -First 1
    if (-not $proc) {
        throw "没找到标题包含「$title」的窗口，请先启动桌宠程序"
    }
    Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Win32Focus {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
}
"@
    [void][Win32Focus]::ShowWindow($proc.MainWindowHandle, 9)   # SW_RESTORE
    [void][Win32Focus]::SetForegroundWindow($proc.MainWindowHandle)
    Start-Sleep -Milliseconds 300
    return $proc
}

# ---- 主流程 ------------------------------------------------------------------
if ($List) {
    $MAP.GetEnumerator() | ForEach-Object { "{0,-14} {1}" -f $_.Key, $_.Value }
    return
}

if (-not $Keys) {
    if (-not $Action) { throw "用法：.\pet-keys.ps1 爱心  或  .\pet-keys.ps1 -List" }
    if (-not $MAP.Contains($Action)) {
        throw "没有这个动作：$Action。用 -List 查看全部动作名"
    }
    $Keys = $MAP[$Action]
}

$send = ConvertTo-SendKeys $Keys
[void](Focus-PetWindow $WindowTitle)
Add-Type -AssemblyName System.Windows.Forms
Start-Sleep -Milliseconds 200
[System.Windows.Forms.SendKeys]::SendWait($send)
Write-Host "[pet-keys] $Keys -> $send 已发送" -ForegroundColor Green
