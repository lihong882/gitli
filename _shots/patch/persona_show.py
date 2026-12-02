# -*- coding: utf-8 -*-
"""Show the persona prompt structure (read-only)."""
import sqlite3

DB = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\qqbot\AstrBot\data\data_v4.db"
con = sqlite3.connect("file:%s?mode=ro" % DB.replace("\\", "/"), uri=True, timeout=10)
text = con.execute("SELECT system_prompt FROM personas WHERE persona_id=?",
                   ("李沁涵",)).fetchone()[0]
con.close()

lines = text.splitlines()
print("总字数:", len(text), " 行数:", len(lines))
print("=== 带「】」或分节的标题行 ===")
for i, line in enumerate(lines):
    s = line.strip()
    if s.startswith("【") or s.endswith("：") or s.startswith("#"):
        print(i + 1, s[:80])
print("=== 末尾 25 行 ===")
for line in lines[-25:]:
    print(line)
