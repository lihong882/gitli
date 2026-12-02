# -*- coding: utf-8 -*-
"""Refine the colon rule: no "name + colon" prefix, no trailing colon."""
import io
import sqlite3

DB = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\qqbot\AstrBot\data\data_v4.db"
PERSONA = "李沁涵"

OLD = "- 句末不要用冒号（：/ :）收尾，也别用冒号去引出下文；想接着说就直接说。\n"
NEW = ("- 不要用「小涵：」「哥哥：」这种“名字＋冒号”开头，句末也不要停在冒号上；"
       "不要用冒号引出下文，想接着说就直接说。\n")

con = sqlite3.connect(DB, timeout=20)
try:
    cur = con.cursor()
    text = cur.execute("SELECT system_prompt FROM personas WHERE persona_id=?",
                       (PERSONA,)).fetchone()[0]
    if NEW in text:
        print("已经是新规则")
    elif OLD in text:
        cur.execute("UPDATE personas SET system_prompt=? WHERE persona_id=?",
                    (text.replace(OLD, NEW, 1), PERSONA))
        con.commit()
        print("规则已替换")
    else:
        # fall back: insert before 重要规则
        anchor = "\n【重要规则】"
        if anchor in text:
            cur.execute("UPDATE personas SET system_prompt=? WHERE persona_id=?",
                        (text.replace(anchor, NEW + anchor, 1), PERSONA))
            con.commit()
            print("规则已插入")
        else:
            print("找不到锚点，没改")
    final = cur.execute("SELECT system_prompt FROM personas WHERE persona_id=?",
                        (PERSONA,)).fetchone()[0]
    i = final.find("【标点习惯】")
    print(final[i:i + 260])
finally:
    con.close()
