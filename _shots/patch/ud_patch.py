# -*- coding: utf-8 -*-
"""让按键版用独立的设置目录（和原版互不干扰）。"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(os.path.dirname(os.path.dirname(HERE)), "astrbot-pet",
                    "resources", "app", "src", "main.js")

OLD = "if (process.env.PET_DATA_DIR) app.setPath('userData', path.resolve(process.env.PET_DATA_DIR));"
NEW = (OLD + "\n"
       "// 按键版用自己独立的设置目录，和原版互不干扰\n"
       "else app.setPath('userData', path.join(app.getPath('appData'), 'AstrBot \u684c\u5ba0-\u6309\u952e\u7248'));")

src = io.open(MAIN, encoding="utf-8").read()
if "AstrBot \u684c\u5ba0-\u6309\u952e\u7248" in src:
    print("已经打过 userData 补丁")
elif OLD in src:
    io.open(MAIN, "w", encoding="utf-8", newline="\n").write(src.replace(OLD, NEW, 1))
    print("userData 补丁完成")
else:
    raise SystemExit("找不到锚点")
