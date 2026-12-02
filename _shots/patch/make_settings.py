# -*- coding: utf-8 -*-
"""给按键版准备独立的设置文件（模型指向打了 Motions 的那个副本）。"""
import io
import json
import os

SRC = os.path.join(os.environ["APPDATA"], "AstrBot 桌宠", "settings.json")
DST_DIR = os.path.join(os.environ["APPDATA"], "AstrBot 桌宠-按键版")
DST = os.path.join(DST_DIR, "settings.json")
MODEL = r"C:\Users\li091\Desktop\鲸鱼娘\DS鼠控版-按键版\c_0120.model3.json"

data = json.load(io.open(SRC, encoding="utf-8"))
data["settings"]["modelPath"] = MODEL
data["settings"]["petX"] = 1180
data["settings"]["petY"] = 560
os.makedirs(DST_DIR, exist_ok=True)
with io.open(DST, "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print(DST)
print(io.open(DST, encoding="utf-8").read())
print("模型存在:", os.path.exists(MODEL))
