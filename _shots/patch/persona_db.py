# -*- coding: utf-8 -*-
"""Inspect AstrBot persona rows (read-only)."""
import json
import sqlite3

DB = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\qqbot\AstrBot\data\data_v4.db"
con = sqlite3.connect("file:%s?mode=ro" % DB.replace("\\", "/"), uri=True, timeout=10)
con.row_factory = sqlite3.Row
cur = con.cursor()
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")]
print("tables:", [t for t in tables if "person" in t.lower() or "persona" in t.lower()])
for table in tables:
    if "person" not in table.lower():
        continue
    cols = [r[1] for r in cur.execute("PRAGMA table_info(%s)" % table)]
    print("==", table, "列:", cols)
    for row in cur.execute("SELECT * FROM %s LIMIT 5" % table):
        d = dict(row)
        for k, v in list(d.items()):
            if isinstance(v, str) and len(v) > 120:
                d[k] = v[:120] + "...(len=%d)" % len(v)
        print(json.dumps(d, ensure_ascii=False)[:600])
con.close()
