# -*- coding: utf-8 -*-
"""把按键动作补丁打进桌宠副本的 main.js / pet.js。

用固定锚点插入，锚点找不到就报错（避免patch错位）。
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(os.path.dirname(os.path.dirname(HERE)), "astrbot-pet",
                   "resources", "app", "src")
BRIDGE = os.path.join(HERE, "main_bridge.js")
ACTIONS = os.path.join(HERE, "pet_actions.js")


def read(path):
    with io.open(path, "r", encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def patch_main():
    path = os.path.join(APP, "main.js")
    src = read(path)
    if "[actions] 按键接口已开" in src:
        print("main.js 已经打过补丁，跳过")
        return
    anchor = ("function broadcast(message) {\n"
              "  for (const win of [control, pet, quickChat]) if (win && !win.isDestroyed())"
              " win.webContents.send('pet:update', message);\n"
              "}\n")
    assert anchor in src, "找不到 broadcast 锚点"
    src = src.replace(anchor, anchor + "\n" + read(BRIDGE) + "\n", 1)

    a2 = "    connection.start(); startMotion();\n"
    assert a2 in src, "找不到 connection.start 锚点"
    src = src.replace(a2, a2 + "    startActionBridge();\n", 1)

    a3 = "    globalShortcut.unregisterAll(); fullscreenMonitor?.stop(); connection?.stop();\n"
    assert a3 in src, "找不到 before-quit 锚点"
    src = src.replace(a3, a3 + "    stopKeyDaemon();\n", 1)
    write(path, src)
    print("main.js 补丁完成")


def patch_pet():
    path = os.path.join(APP, "pet.js")
    src = read(path)
    if "attachActionLayer" in src:
        print("pet.js 已经打过补丁，跳过")
        return
    b1 = ("  if (!group) return false;\n"
          "  Promise.resolve(model.motion(group)).catch(() => {});\n"
          "  return true;\n"
          "}\n")
    assert b1 in src, "找不到 playMotion 锚点"
    src = src.replace(b1, b1 + "\n" + read(ACTIONS) + "\n", 1)

    b2 = "  if (model) { application.stage.removeChild(model); model.destroy(); model = null; }\n"
    assert b2 in src, "找不到 loadModel 释放锚点"
    src = src.replace(b2, b2 + "  activeActions.clear();\n", 1)

    b3 = "    application.stage.addChild(model); fitModel();\n"
    assert b3 in src, "找不到 addChild 锚点"
    src = src.replace(b3, b3 + "    attachActionLayer();\n", 1)

    b4 = "  else if (message.type === 'motion') playMotion(message.state);\n"
    assert b4 in src, "找不到 motion 分支锚点"
    src = src.replace(
        b4,
        b4 + "  else if (message.type === 'playAction') playAction(message.data);\n"
             "  else if (message.type === 'resetActions') resetActions();\n", 1)
    write(path, src)
    print("pet.js 补丁完成")


if __name__ == "__main__":
    patch_main()
    patch_pet()
    print("app 目录:", APP)
