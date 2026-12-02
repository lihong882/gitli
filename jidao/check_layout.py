"""Automated layout check on the rendered previews.

The explanation columns must stop above y = 5.92 in, so the strip between
5.94 in and 6.04 in has to stay blank: ink there means the column overflowed
into the 易错提醒 line.  Text must also stay inside the page margins.
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck import load_content  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
DPI = 90
OFFSETS = {"r1": 0, "r2": 100, "r3": 200}

content = load_content()
kinds = {1: ("intro", None)}
idx = 1
for page in range(1, 75):
    idx += 1
    kinds[idx] = ("image", page)
    if not content[page].get("light"):
        idx += 1
        kinds[idx] = ("explain", page)
        if len(content[page].get("quiz", [])) >= 2:
            idx += 1
            kinds[idx] = ("quiz", page)
kinds[idx + 1] = ("map", None)


def px(inches):
    return int(inches * DPI)


def load(n):
    for d, off in OFFSETS.items():
        p = os.path.join(ROOT, d, "page-%04d.png" % (n - off))
        if os.path.exists(p):
            return np.asarray(Image.open(p).convert("L")).astype(int)
    return None


problems = []
checked = 0
for n, (kind, page) in sorted(kinds.items()):
    if kind != "explain":
        continue
    a = load(n)
    if a is None:
        problems.append((n, page, kind, "missing preview"))
        continue
    checked += 1
    strip = a[px(5.945):px(6.04), px(0.42):px(9.58)]
    dark = int((strip < 165).sum())
    if dark > 30:
        problems.append((n, page, kind, "column overflow: %d dark px" % dark))
    top_zone = a[px(0.9):, : px(0.38)]
    right_zone = a[px(0.9):, px(9.64):]
    bottom_zone = a[px(7.36):, :]
    if (top_zone < 150).sum() > 40:
        problems.append((n, page, kind, "ink in left margin"))
    if (right_zone < 150).sum() > 40:
        problems.append((n, page, kind, "ink in right margin"))
    if (bottom_zone < 150).sum() > 40:
        problems.append((n, page, kind, "ink below footer"))

print("checked", checked, "explanation slides")
print("problems:", len(problems))
for p in problems:
    print(p)
