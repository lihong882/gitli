# -*- coding: utf-8 -*-
"""临时测试脚本：把每个按键动作跑一遍并截图，用来检查画面效果。"""
import importlib.util
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PET = os.path.join(os.path.dirname(HERE), "phoebe-pet", "phoebe_pet2.py")
OUT = os.path.join(HERE, "acts")
os.makedirs(OUT, exist_ok=True)

spec = importlib.util.spec_from_file_location("phoebe_pet2", PET)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

from PIL import Image, ImageDraw, ImageGrab

app = mod.PhoebePet()
root = app.root
app.x, app.y = 60, 60
app._place_window()
app.canvas.itemconfigure(app.hint_item, state="hidden")


def pump(seconds):
    end = time.time() + seconds
    while time.time() < end:
        root.update()
        time.sleep(0.02)


def grab(name):
    pump(0.35)
    img = ImageGrab.grab(bbox=(app.x, app.y, app.x + app.win_w, app.y + app.win_h))
    img.save(os.path.join(OUT, name + ".png"))
    return img


ACTS = [k[2] for k in mod.KEYS] + ["ex_tongue", "hammer", "gum"]

pump(0.5)
shots = {}
for act in ACTS:
    app._act("reset")
    pump(0.1)
    app._act(act)
    shots[act] = grab(act)

app._act("reset")
pump(0.2)
shots["_base"] = grab("_base")

# 拼一张总览图（每格 300x420 -> 150x210）
names = ["_base"] + ACTS
cols = 6
cell_w, cell_h = 150, 210
rows = (len(names) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cell_w, rows * (cell_h + 14)), (30, 30, 34))
d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    im = shots[n].resize((cell_w, cell_h), Image.LANCZOS)
    cx = (i % cols) * cell_w
    cy = (i // cols) * (cell_h + 14)
    sheet.paste(im, (cx, cy + 14))
    d.text((cx + 3, cy + 1), n, fill=(255, 220, 120))
sheet.save(os.path.join(HERE, "sheet_all.png"))
print("done", len(names), sheet.size)
root.destroy()
