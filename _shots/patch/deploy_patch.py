# -*- coding: utf-8 -*-
"""把补丁版 app.asar 装进桌宠的解压目录，并按需要启动它。

用法：
    python deploy_patch.py            只部署（会先关掉正在跑的桌宠）
    python deploy_patch.py --start    部署完再启动
"""
import ctypes
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PATched = os.path.join(ROOT, "astrbot-pet", "patched-app.asar")
LAUNCHER = os.path.join(ROOT, "qqbot", "downloads", "AstrBotDesktopPet-0.8.1-win-x64.exe")
EXE_NAME = "AstrBot 桌宠.exe"


def pet_processes():
    """返回正在运行的桌宠进程 (pid, exe路径)"""
    out = []
    try:
        import ctypes.wintypes as wt
        TH32CS_SNAPPROCESS = 0x2

        class PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD),
                        ("th32ProcessID", wt.DWORD), ("th32DefaultHeapID", ctypes.c_void_p),
                        ("th32ModuleID", wt.DWORD), ("cntThreads", wt.DWORD),
                        ("th32ParentProcessID", wt.DWORD), ("pcPriClassBase", ctypes.c_long),
                        ("dwFlags", wt.DWORD), ("szExeFile", wt.WCHAR * 260)]

        k32 = ctypes.windll.kernel32
        snap = k32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
        entry = PROCESSENTRY32W()
        entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
        ok = k32.Process32FirstW(snap, ctypes.byref(entry))
        while ok:
            if entry.szExeFile == EXE_NAME:
                out.append((entry.th32ProcessID, None))
            ok = k32.Process32NextW(snap, ctypes.byref(entry))
        k32.CloseHandle(snap)
    except Exception:
        pass
    return out


def kill_pets():
    killed = 0
    for pid, _ in pet_processes():
        try:
            subprocess.run(["taskkill", "/PID", str(pid), "/F"],
                           capture_output=True, creationflags=0x08000000)
            killed += 1
        except Exception:
            pass
    if killed:
        print("已关闭 %d 个桌宠进程" % killed)
        time.sleep(2.5)
    return killed


def find_extract_dir():
    """找桌宠的解压目录（含 AstrBot 桌宠.exe 的临时目录里最新那个）"""
    temp = os.environ.get("TEMP", r"C:\Users\li091\AppData\Local\Temp")
    best, best_t = None, 0
    try:
        for name in os.listdir(temp):
            d = os.path.join(temp, name)
            exe = os.path.join(d, EXE_NAME)
            if os.path.isdir(d) and os.path.exists(exe):
                t = os.path.getmtime(exe)
                if t > best_t:
                    best, best_t = d, t
    except Exception:
        pass
    return best


def deploy():
    if not os.path.exists(PATched):
        raise SystemExit("找不到补丁包：" + PATched)
    kill_pets()
    d = find_extract_dir()
    if not d:
        raise SystemExit("没找到桌宠的解压目录，请先启动一次桌宠")
    res = os.path.join(d, "resources")
    os.makedirs(res, exist_ok=True)
    target = os.path.join(res, "app.asar")
    # 原版备份（只备份一次）
    backup = os.path.join(ROOT, "astrbot-pet", "original-app.asar")
    if os.path.exists(target) and not os.path.exists(backup):
        import shutil
        shutil.copy2(target, backup)
        print("原版 asar 已备份到", backup)
    import shutil
    shutil.copyfile(PATched, target)
    print("补丁已安装:", target)
    return d


def start(launcher=LAUNCHER):
    if not os.path.exists(launcher):
        print("没找到便携启动器：", launcher)
        return None
    return subprocess.Popen([launcher], creationflags=0x08000000)


if __name__ == "__main__":
    deploy()
    if "--start" in sys.argv:
        start()
        print("已启动桌宠（等它自己起来）")
