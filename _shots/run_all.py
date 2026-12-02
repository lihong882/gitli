# -*- coding: utf-8 -*-
"""把按键表里的每个动作跑一遍，离屏渲染成 PNG + 总览图（桌面不会出现窗口）。"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PET = os.path.join(os.path.dirname(HERE), "phoebe-pet", "phoebe_pet2.py")
OUT = os.path.join(HERE, "acts")
os.makedirs(OUT, exist_ok=True)

from PIL import Image, ImageDraw
import replay

spec = importlib.util.spec_from_file_location("phoebe_pet2", PET)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

app = mod.PhoebePet()
app.base_dir = mod.BASE_DIR
app.sprite_files = mod.SPRITE_FILES
app.root.withdraw()                       # 窗口不显示
app.x, app.y = 60, 60
app.say = lambda *a, **k: None            # 不弹气泡窗

ACTS = [k[2] for k in mod.KEYS]
shots = {}

replay.pump(app.root, 0.3)
app._act("reset")
replay.pump(app.root, 0.2)
shots["_base"] = replay.render(app, os.path.join(OUT, "_base.png"))

PRE = {"ketchup": ["omurice"], "selfie": ["phone"], "selfie_fast": ["phone"]}

for act in ACTS:
    app._act("reset")
    replay.pump(app.root, 0.1)
    for pre in PRE.get(act, []):
        app._act(pre)
    app._act(act)
    replay.pump(app.root, 0.45)
    shots[act] = replay.render(app, os.path.join(OUT, act + ".png"))

app._act("reset")
replay.pump(app.root, 0.2)

names = ["_base"] + ACTS
cols = 7
cw, ch = 150, 210
rows = (len(names) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cw, rows * (ch + 14)), (26, 26, 30))
d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    im = shots[n].resize((cw, ch), Image.LANCZOS)
    x, y = (i % cols) * cw, (i // cols) * (ch + 14)
    sheet.paste(im, (x, y + 14))
    d.text((x + 3, y + 1), n, fill=(255, 220, 120))
sheet.save(os.path.join(HERE, "sheet_all.png"))
print("actions:", len(ACTS), "sheet:", sheet.size)
app.root.destroy()
