# -*- coding: utf-8 -*-
import base64, importlib.util, io, os, sys
from PIL import Image
HERE = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\_shots\patch"
ROOT = os.path.dirname(os.path.dirname(HERE))
DAEMON = os.path.join(r"C:\Users\li091\Documents\deepseek-harness\default-workspace", "astrbot-pet-keys", "keys-daemon.py")
spec = importlib.util.spec_from_file_location("petkeys", DAEMON)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
cdp = mod.Cdp()
print("connect", cdp.connect(timeout=30))
res = cdp.call("Page.captureScreenshot", format="png")
img = Image.open(io.BytesIO(base64.b64decode(res["data"]))).convert("RGBA")
bg = Image.new("RGB", img.size, (24,24,28))
bg.paste(img, (0,0), img)
out = os.path.join(r"C:\Users\li091\Documents\deepseek-harness\default-workspace\_shots", "pet-cdp.png")
bg.save(out)
print("saved", out, img.size)
cdp.close()
