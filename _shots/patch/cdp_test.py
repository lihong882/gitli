# -*- coding: utf-8 -*-
"""用调试协议注入动作层，逐个动作截图，验证是不是真的生效。"""
import base64
import importlib.util
import io
import json
import os
import sys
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
print("连接并注入:", cdp.connect(timeout=60))
print("状态:", cdp.eval("JSON.stringify(window.__whaleStatus())"))

config = mod.load_config()
actions = mod.build_actions(config)


def shot(name):
    res = cdp.call("Page.captureScreenshot", format="png")
    raw = base64.b64decode(res["data"])
    img = Image.open(io.BytesIO(raw)).convert("RGBA")
    bg = Image.new("RGB", img.size, (24, 24, 28))
    bg.paste(img, (0, 0), img)
    bg.save(os.path.join(OUT, name + ".png"))
    return bg


print("清空动作")
cdp.eval("window.__whaleReset && window.__whaleReset()")
time.sleep(0.6)
base = shot("00_base")

tests = ["墨镜", "头顶鲸", "爱心眼", "深色桌布", "蛋包饭模式", "悲伤", "星星眼", "圆眼镜"]
results = {}
for name in tests:
    sp = actions[name]
    expr = "__whaleAction(%s, %s, %s, %s, %s)" % (
        json.dumps(name, ensure_ascii=False), json.dumps(sp["params"], ensure_ascii=False),
        "true" if sp["toggle"] else "false", json.dumps(sp["motion"], ensure_ascii=False),
        sp["duration"])
    got = cdp.eval(expr)
    time.sleep(0.5)
    img = shot(name)
    diff = sum(1 for a, b in zip(base.getdata(), img.getdata()) if a != b)
    results[name] = (got, diff)
    # 再按一次收回
    cdp.eval(expr)
    time.sleep(0.3)

print("=== 结果（动作是否返回 on、以及画面变化像素数）===")
for k, (got, diff) in results.items():
    print("%-8s -> %-5s  变化像素 %d" % (k, got, diff))

print("=== 动作组（model3.json 里声明的）===")
print(cdp.eval("JSON.stringify(window.__whaleStatus().groups)"))
cdp.close()
