# -*- coding: utf-8 -*-
"""Stub: read AstrBot route handlers."""
import io
import os

ROOT = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\qqbot\AstrBot"
TARGETS = {
    "auth.py": ['@router.post("/auth/login")'],
    "personas.py": ['@router.get("/personas/by-id")', '@router.put("/personas/by-id")',
                    '@router.get("/personas/{persona_id:path}")'],
}

for name, anchors in TARGETS.items():
    path = None
    for root, _dirs, names in os.walk(os.path.join(ROOT, "astrbot", "dashboard")):
        if name in names:
            path = os.path.join(root, name)
            break
    if not path:
        print("missing", name)
        continue
    print("=====", path)
    src = io.open(path, encoding="utf-8").read().splitlines()
    for anchor in anchors:
        for i, line in enumerate(src):
            if anchor in line:
                print(">>>", anchor, "at", i + 1)
                for j in range(i, min(i + 30, len(src))):
                    print(src[j])
                print("---")
                break
