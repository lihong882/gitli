# -*- coding: utf-8 -*-
"""Restore the original persona text (drop the colon rule I added by mistake)."""
import io
import sqlite3

DB = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\qqbot\AstrBot\data\data_v4.db"
BACKUP = (r"C:\Users\li091\Documents\deepseek-harness\default-workspace\_shots\patch"
          r"\persona_backup_李沁涵.txt")
PERSONA = "李沁涵"

old = io.open(BACKUP, encoding="utf-8").read()
con = sqlite3.connect(DB, timeout=20)
try:
    cur = con.cursor()
    cur.execute("UPDATE personas SET system_prompt=? WHERE persona_id=?", (old, PERSONA))
    con.commit()
    now = cur.execute("SELECT system_prompt FROM personas WHERE persona_id=?",
                      (PERSONA,)).fetchone()[0]
    print("已恢复原人格，字数:", len(now))
    print("含我加的冒号规则:", "冒号" in now)
    i = now.find("【标点习惯】")
    print(now[i:i + 160])
finally:
    con.close()
