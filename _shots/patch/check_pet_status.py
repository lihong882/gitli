# -*- coding: utf-8 -*-
"""看桌宠页面现在的连接状态。"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DAEMON = os.path.join(ROOT, "astrbot-pet-keys", "keys-daemon.py")

spec = importlib.util.spec_from_file_location("petkeys", DAEMON)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

cdp = mod.Cdp()
if not cdp.connect(timeout=30):
    print("连不上桌宠页面")
    raise SystemExit(1)

js = ("(() => { const el = document.getElementById('pet-status');"
      " return el ? (el.className + ' | ' + el.title) : '(没有状态元素)'; })()")
print("状态元素:", cdp.eval(js))
print("模型就绪:", cdp.eval("!!window.__whaleModel"))
print("动作层:", cdp.eval("JSON.stringify(window.__whaleStatus())"))
print("气泡文字:", cdp.eval(
    "(() => { const s = document.getElementById('speech-text');"
    " return s ? s.textContent : ''; })()"))

# 顺手让页面重连一次（断线重连是它自己做的，这里只是催一下）
print("重新连接:", cdp.eval(
    "(() => { try { window.dispatchEvent(new Event('online')); return 'ping'; }"
    " catch (e) { return String(e); } })()"))
cdp.close()
