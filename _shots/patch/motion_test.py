# -*- coding: utf-8 -*-
"""验证 motion 类动作（吹泡泡糖 / 自拍 / 番茄酱）真的在播。"""
import base64
import importlib.util
import io
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DAEMON = os.path.join(ROOT, "astrbot-pet-keys", "keys-daemon.py")
OUT = os.path.join(HERE, "cdp_shots")
os.makedirs(OUT, exist_ok=True)

from PIL import Image

spec = importlib.util.spec_from_file_location("petkeys", DAEMON)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

cdp = mod.Cdp()
cdp.connect(timeout=40)
actions = mod.build_actions(mod.load_config())


def shot(name):
    r = cdp.call("Page.captureScreenshot", format="png")
    img = Image.open(io.BytesIO(base64.b64decode(r["data"]))).convert("RGBA")
    bg = Image.new("RGB", img.size, (22, 22, 26))
    bg.paste(img, (0, 0), img)
    bg.save(os.path.join(OUT, name + ".png"))
    return bg


def diff(a, b):
    return sum(1 for x, y in zip(a.getdata(), b.getdata()) if x != y)


for name in ("吹泡泡糖", "自拍动画", "挤番茄酱", "重锤出击"):
    cdp.eval("window.__whaleReset && window.__whaleReset()")
    time.sleep(0.5)
    base = shot("m_%s_0" % name)
    sp = actions[name]
    expr = "__whaleAction(%s, %s, %s, %s, %s)" % (
        json.dumps(name, ensure_ascii=False), json.dumps(sp["params"], ensure_ascii=False),
        "true" if sp["toggle"] else "false", json.dumps(sp["motion"], ensure_ascii=False),
        sp["duration"])
    print(name, "->", cdp.eval(expr), " motion=", sp["motion"])
    time.sleep(0.8)
    mid = shot("m_%s_mid" % name)
    time.sleep(1.2)
    late = shot("m_%s_late" % name)
    print("   %s 变化像素: 0.8s=%d  2.0s=%d" % (name, diff(base, mid), diff(base, late)))

cdp.close()
