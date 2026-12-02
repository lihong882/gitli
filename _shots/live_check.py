# -*- coding: utf-8 -*-
"""真窗口跑一遍：确认画布动作不会抛异常（窗口会显示几秒）。"""
import importlib.util
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PET_DIR = os.path.join(os.path.dirname(HERE), "phoebe-pet")
PET = os.path.join(PET_DIR, "phoebe_pet2.py")
LOG = os.path.join(PET_DIR, "error.log")

before = os.path.getsize(LOG) if os.path.exists(LOG) else 0

spec = importlib.util.spec_from_file_location("phoebe_pet2", PET)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

app = mod.PhoebePet()
app.x, app.y = 120, 120
app._place_window()


def pump(sec):
    end = time.time() + sec
    while time.time() < end:
        app.root.update()
        time.sleep(0.02)


pump(0.6)
for act, extra in [("whale_head", []), ("headband", []), ("ponytail", []),
                   ("whale_desk", []), ("omurice", []), ("ketchup", []),
                   ("phone", []), ("selfie", []), ("neko", []), ("peace", []),
                   ("parfait", []), ("claw", []), ("claw_white", []),
                   ("ex_sad", []), ("ex_star", []), ("ex_gloom", []),
                   ("ex_glasses_round", []), ("ex_sunglasses", []), ("ex_cat", []),
                   ("ex_soul", []), ("gum", []), ("hammer", []), ("ex_tongue", []),
                   ("darkcloth", []), ("reset", [])]:
    app._act(act)
    pump(0.35)

# 按键表窗口也开一下
app.show_keytable()
pump(0.8)
app._act("reset")
pump(0.3)

after = os.path.getsize(LOG) if os.path.exists(LOG) else 0
print("error.log 增长字节:", after - before)
if after > before:
    with open(LOG, "r", encoding="utf-8", errors="replace") as f:
        print(f.read()[-3000:])

app.hook.enabled = False
app.root.destroy()
print("live check done")
