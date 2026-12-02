# -*- coding: utf-8 -*-
"""去掉临时调试用的 boot-trace，然后把补丁版 app 目录打包成 app.asar。"""
import io
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asar_tool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
APP_SRC = os.path.join(ROOT, "astrbot-pet", "resources", "app")
OUT = os.path.join(ROOT, "astrbot-pet", "patched-app.asar")


def strip_boot_trace():
    main = os.path.join(APP_SRC, "src", "main.js")
    src = io.open(main, encoding="utf-8").read()
    if "_bootLog" not in src:
        return
    # 删掉顶部的 boot-trace 块
    src = re.sub(r"\n// ---- boot-trace.*?process\.on\('exit'[^\n]*\n", "\n", src,
                 flags=re.S)
    src = re.sub(r"^\s*_bootLog\([^\n]*\);\n", "", src, flags=re.M)
    io.open(main, "w", encoding="utf-8", newline="\n").write(src)
    print("boot-trace 已清理")


if __name__ == "__main__":
    strip_boot_trace()
    log = os.path.join(APP_SRC, "src", "boot-trace.log")
    if os.path.exists(log):
        os.remove(log)
    for junk in ("src/__pycache__",):
        shutil.rmtree(os.path.join(APP_SRC, junk), ignore_errors=True)
    asar_tool.pack(APP_SRC, OUT)
    print("打包完成:", OUT, os.path.getsize(OUT), "字节")
