# -*- coding: utf-8 -*-
"""Stop AstrBot from pseudo-streaming to QQ (OneBot).

Why: with streaming_response=true and unsupported_streaming_strategy=
realtime_segmenting, AstrBot pushes partial text to QQ as it is generated,
which bypasses segmented_reply cleanup and every pre-send hook. Switching to
"turn_off" makes the reply a normal whole message, so post-processing applies.
"""
import io
import json
import os
import shutil
import time

CFG = (r"C:\Users\li091\Documents\deepseek-harness\default-workspace\qqbot\AstrBot"
       r"\data\cmd_config.json")
BACKUP = CFG + ".bak-%s" % time.strftime("%Y%m%d-%H%M%S")

shutil.copy2(CFG, BACKUP)
print("已备份:", BACKUP)

cfg = json.load(io.open(CFG, encoding="utf-8"))
ps = cfg.setdefault("provider_settings", {})
print("当前:", ps.get("unsupported_streaming_strategy"))
ps["unsupported_streaming_strategy"] = "turn_off"
io.open(CFG, "w", encoding="utf-8", newline="\n").write(
    json.dumps(cfg, ensure_ascii=False, indent=2))
print("已改为: turn_off")

check = json.load(io.open(CFG, encoding="utf-8"))
print("读回确认:", check["provider_settings"]["unsupported_streaming_strategy"])
