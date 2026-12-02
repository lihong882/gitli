# -*- coding: utf-8 -*-
"""Append the "no trailing colon" rule to persona 李沁涵 and back up the old prompt.

Run this with AstrBot stopped so the in-memory copy cannot overwrite the change.
"""
import io
import os
import shutil
import sqlite3
import time

DB = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\qqbot\AstrBot\data\data_v4.db"
BACKUP = (r"C:\Users\li091\Documents\deepseek-harness\default-workspace\_shots\patch"
          r"\persona_backup_李沁涵.txt")
PERSONA = "李沁涵"

RULE = ("- 句末不要用冒号（：/ :）收尾，也别用冒号去引出下文；想接着说就直接说。\n")
ANCHOR = "\n【重要规则】"

con = sqlite3.connect(DB, timeout=20)
try:
    cur = con.cursor()
    row = cur.execute("SELECT system_prompt FROM personas WHERE persona_id=?",
                      (PERSONA,)).fetchone()
    if not row:
        raise SystemExit("找不到人格: " + PERSONA)
    old = row[0]
    io.open(BACKUP, "w", encoding="utf-8").write(old)
    print("已备份原人格 ->", BACKUP, len(old), "字")

    if "句末不要用冒号" in old:
        print("已经加过这条规则，不动")
    else:
        if ANCHOR not in old:
            raise SystemExit("找不到插入锚点（【重要规则】）")
        new = old.replace(ANCHOR, RULE + ANCHOR, 1)
        cur.execute(
            "UPDATE personas SET system_prompt=?, updated_at=? WHERE persona_id=?",
            (new, time.strftime("%Y-%m-%d %H:%M:%S.000000"), PERSONA))
        con.commit()
        print("已更新，新长度", len(new))

    check = cur.execute("SELECT system_prompt FROM personas WHERE persona_id=?",
                        (PERSONA,)).fetchone()[0]
    idx = check.find("【标点习惯】")
    print("=== 标点习惯这一段 ===")
    print(check[idx:idx + 320])
finally:
    con.close()
