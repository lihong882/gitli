# -*- coding: utf-8 -*-
"""生成一张验证截图：基准 + 几个动作（通过调试口抓桌宠画面）。"""
import base64
import importlib.util
import io
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DAEMON = os.path.join(ROOT, "astrbot-pet-keys", "keys-daemon.py")
OUT = os.path.join(ROOT, "_shots", "proof")

from PIL import Image, ImageDraw

spec = importlib.util.spec_from_file_location("petkeys", DAEMON)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

cdp = mod.Cdp()
assert cdp.connect(timeout=60), "连不上桌宠"
actions = mod.build_actions(mod.load_config())


def shot():
    r = cdp.call("Page.captureScreenshot", format="png")
    img = Image.open(io.BytesIO(base64.b64decode(r["data"]))).convert("RGBA")
    bg = Image.new("RGB", img.size, (18, 18, 22))
    bg.paste(img, (0, 0), img)
    return bg


cdp.eval("window.__whaleReset && window.__whaleReset()")
time.sleep(0.8)
picks = [("原始", None), ("头顶鲸", "头顶鲸"), ("墨镜", "墨镜"),
         ("蛋包饭模式", "蛋包饭模式"), ("爱心眼", "爱心眼"), ("吹泡泡糖", "吹泡泡糖")]
imgs = []
for label, name in picks:
    if name:
        sp = actions[name]
        expr = "__whaleAction(%s, %s, %s, %s, %s)" % (
            json.dumps(name, ensure_ascii=False), json.dumps(sp["params"], ensure_ascii=False),
            "true" if sp["toggle"] else "false", json.dumps(sp["motion"], ensure_ascii=False),
            sp["duration"])
        cdp.eval(expr)
        time.sleep(0.9)
    imgs.append((label, shot()))
    if name:
        cdp.eval(expr)
        time.sleep(0.4)

cdp.eval("window.__whaleReset && window.__whaleReset()")
w, h = imgs[0][1].size
S = 1.35
cw, ch = int(w * S), int(h * S)
cols = 3
rows = (len(imgs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cw, rows * (ch + 20)), (12, 12, 16))
d = ImageDraw.Draw(sheet)
for i, (label, im) in enumerate(imgs):
    x, y = (i % cols) * cw, (i // cols) * (ch + 20)
    sheet.paste(im.resize((cw, ch), Image.LANCZOS), (x, y + 20))
    d.text((x + 6, y + 4), label, fill=(255, 220, 120))
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, "actions_proof.png")
sheet.save(path)
print(path, sheet.size)
cdp.close()
