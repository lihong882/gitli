# -*- coding: utf-8 -*-
"""Disable selected Windows auto-start entries (HKCU\\...\\Run).

Writes a .reg backup next to the script so everything can be restored with a
double click. Only the named values are removed; nothing else is touched.
"""
import io
import os
import winreg

TARGETS = [
    "qqlive",              # 腾讯视频
    "QQMusic",             # QQ 音乐
    "KuGou8",              # 酷狗音乐
    "Steam",               # Steam
    "BaiduYunGuanjia",     # 百度网盘
    "OneDrive",            # OneDrive
]
PREFIX_TARGETS = ["MicrosoftEdgeAutoLaunch"]   # Edge 自动启动（名字带随机串）

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
OUT_DIR = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\astrbot-pet-keys"
BACKUP = os.path.join(OUT_DIR, "恢复开机自启.reg")

key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0,
                     winreg.KEY_READ | winreg.KEY_SET_VALUE)

# --- read everything first, so the backup is complete ---
items = []
i = 0
while True:
    try:
        name, value, _type = winreg.EnumValue(key, i)
    except OSError:
        break
    items.append((name, value))
    i += 1

print("当前自启项:", [n for n, _ in items])

to_remove = []
for name, value in items:
    if name in TARGETS or any(name.startswith(p) for p in PREFIX_TARGETS):
        to_remove.append((name, value))

if not to_remove:
    print("没有需要关的（可能已经关过）")
    winreg.CloseKey(key)
    raise SystemExit(0)

# --- backup as a .reg file ---
lines = ["Windows Registry Editor Version 5.00", "",
         r"[HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run]"]
for name, value in to_remove:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    lines.append('"%s"="%s"' % (name, escaped))
io.open(BACKUP, "w", encoding="utf-16").write("\r\n".join(lines) + "\r\n")
print("已备份到:", BACKUP)

# --- remove ---
for name, _value in to_remove:
    winreg.DeleteValue(key, name)
    print("已关闭自启:", name)
winreg.CloseKey(key)

# --- verify ---
key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ)
left = []
i = 0
while True:
    try:
        left.append(winreg.EnumValue(key, i)[0])
    except OSError:
        break
    i += 1
winreg.CloseKey(key)
print("剩下的自启项:", left)
