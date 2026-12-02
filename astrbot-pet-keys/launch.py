# -*- coding: utf-8 -*-
"""
一键启动：桌宠（带调试口） + 按键助手
=====================================
双击「启动桌宠（按键版）.bat」或这个文件即可。
它做三件事：
  1. 桌宠没在跑 → 用便携启动器带 --remote-debugging-port=9222 启动它
  2. 桌宠已经在跑但没有调试口 → 提示先关掉她再启动
  3. 按键助手没在跑 → 用 pythonw 后台启动它
不带 --debug 也可以：python launch.py --debug  会在当前窗口里显示日志
"""

import ctypes
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LAUNCHER = os.path.join(ROOT, "qqbot", "downloads", "AstrBotDesktopPet-0.8.1-win-x64.exe")
DAEMON = os.path.join(HERE, "keys-daemon.py")
LOGFILE = os.path.join(HERE, "keys.log")
PORT = 9222


def port_open(port, timeout=0.4):
    s = socket.socket()
    s.settimeout(timeout)
    try:
        s.connect(("127.0.0.1", port))
        return True
    except Exception:
        return False
    finally:
        s.close()


def pet_running():
    try:
        import ctypes.wintypes as wt

        class PE32(ctypes.Structure):
            _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD),
                        ("th32ProcessID", wt.DWORD), ("th32DefaultHeapID", ctypes.c_void_p),
                        ("th32ModuleID", wt.DWORD), ("cntThreads", wt.DWORD),
                        ("th32ParentProcessID", wt.DWORD), ("pcPriClassBase", ctypes.c_long),
                        ("dwFlags", wt.DWORD), ("szExeFile", wt.WCHAR * 260)]

        k32 = ctypes.windll.kernel32
        snap = k32.CreateToolhelp32Snapshot(0x2, 0)
        entry = PE32()
        entry.dwSize = ctypes.sizeof(PE32)
        ok = k32.Process32FirstW(snap, ctypes.byref(entry))
        found = False
        while ok:
            if entry.szExeFile == "AstrBot 桌宠.exe":
                found = True
                break
            ok = k32.Process32NextW(snap, ctypes.byref(entry))
        k32.CloseHandle(snap)
        return found
    except Exception:
        return False


def daemon_running():
    pidfile = os.path.join(HERE, "keys.pid")
    try:
        if not os.path.exists(pidfile):
            return False
        pid = int((open(pidfile, encoding="utf-8").read() or "0").strip() or 0)
        if pid <= 0:
            return False
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(0x1000, False, pid)
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k32.GetExitCodeProcess(h, ctypes.byref(code))
        k32.CloseHandle(h)
        return bool(ok) and code.value == 259
    except Exception:
        return False


def wait_for_debug_port(seconds=180):
    end = time.time() + seconds
    while time.time() < end:
        if port_open(PORT):
            try:
                with urllib.request.urlopen("http://127.0.0.1:%d/json/list" % PORT,
                                            timeout=2) as resp:
                    data = json.load(resp)
                if any("pet.html" in (t.get("url") or "") for t in data):
                    return True
            except Exception:
                pass
        time.sleep(1.0)
    return False


def main():
    debug = "--debug" in sys.argv
    msg = print if debug else (lambda *a, **k: None)

    if pet_running() and not port_open(PORT):
        msg("桌宠正在运行，但不是用调试口启动的。请先退出桌宠（托盘/右键退出），再运行本脚本。")
        if not debug:
            ctypes.windll.user32.MessageBoxW(
                None,
                "桌宠已经在跑了，但不是「按键版」的启动方式。\n\n"
                "请先退出桌宠（托盘图标右键 → 退出），再双击本快捷方式。",
                "桌宠按键助手", 0x40)
        return

    if not port_open(PORT):
        if not os.path.exists(LAUNCHER):
            msg("找不到桌宠启动器：", LAUNCHER)
            return
        msg("启动桌宠…")
        subprocess.Popen([LAUNCHER, "--remote-debugging-port=%d" % PORT],
                         creationflags=0x08000000)
        if not wait_for_debug_port():
            msg("等不到桌宠的调试端口，按键助手先不启动。")
            return
    msg("桌宠已就绪")

    if not daemon_running():
        msg("启动按键助手…")
        pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        exe = pythonw if os.path.exists(pythonw) else sys.executable
        subprocess.Popen([exe, DAEMON], cwd=HERE, creationflags=0x08000000)
        time.sleep(2.5)
        msg("按键助手已启动")
    else:
        msg("按键助手已在运行")
    msg("日志：", LOGFILE)


if __name__ == "__main__":
    main()
