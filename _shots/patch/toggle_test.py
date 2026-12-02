# -*- coding: utf-8 -*-
"""验证「再按一次收回」是否生效。"""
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


def shot():
    r = cdp.call("Page.captureScreenshot", format="png")
    img = Image.open(io.BytesIO(base64.b64decode(r["data"]))).convert("RGBA")
    bg = Image.new("RGB", img.size, (20, 20, 24))
    bg.paste(img, (0, 0), img)
    return bg


def diff(a, b):
    return sum(1 for x, y in zip(a.getdata(), b.getdata()) if x != y)


cdp.eval("window.__whaleReset && window.__whaleReset()")
time.sleep(0.6)
base = shot()

for name in ("墨镜", "头顶鲸", "蛋包饭模式"):
    sp = actions[name]
    expr = "__whaleAction(%s, %s, %s, %s, %s)" % (
        json.dumps(name, ensure_ascii=False), json.dumps(sp["params"], ensure_ascii=False),
        "true" if sp["toggle"] else "false", json.dumps(sp["motion"], ensure_ascii=False),
        sp["duration"])
    on_val = cdp.eval(expr)
    time.sleep(0.6)
    on = shot()
    active_on = cdp.eval("JSON.stringify(window.__whaleStatus().active)")
    off_val = cdp.eval(expr)
    time.sleep(0.9)
    off = shot()
    active_off = cdp.eval("JSON.stringify(window.__whaleStatus().active)")
    print("%s: 开=%s 关=%s" % (name, on_val, off_val))
    print("   激活列表(开) %s  (关) %s" % (active_on, active_off))
    print("   开->关 变化像素 %d ；基准->关 变化像素 %d" % (diff(on, off), diff(base, off)))
    on.save(os.path.join(OUT, "tg_%s_on.png" % name))
    off.save(os.path.join(OUT, "tg_%s_off.png" % name))

cdp.close()
