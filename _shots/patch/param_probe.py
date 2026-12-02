# -*- coding: utf-8 -*-
"""诊断：表情参数是每帧复位，还是会一直留着（决定收回怎么实现）。"""
import importlib.util
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DAEMON = os.path.join(ROOT, "astrbot-pet-keys", "keys-daemon.py")

spec = importlib.util.spec_from_file_location("petkeys", DAEMON)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

cdp = mod.Cdp()
assert cdp.connect(timeout=40), "连不上"
core = "window.__whaleModel.internalModel.coreModel"
read = lambda pid: cdp.eval("(() => { try { return %s.getParameterValueById(%r) } catch(e) { return 'ERR:'+e } })()" % (core, pid))

cdp.eval("window.__whaleReset && window.__whaleReset()")
time.sleep(0.8)
print("归位后 jingyu =", read("jingyu"))
print("归位后 ParamCheek71 =", read("ParamCheek71"))

acts = mod.build_actions(mod.load_config())
sp = acts["头顶鲸"]
expr = "__whaleAction('头顶鲸', %s, true, '', 0)" % json.dumps(sp["params"], ensure_ascii=False)
print("开:", cdp.eval(expr))
time.sleep(0.2)
print("  0.2s jingyu =", read("jingyu"))
time.sleep(0.6)
print("  0.8s jingyu =", read("jingyu"))
time.sleep(1.5)
print("  2.3s jingyu =", read("jingyu"))
print("关:", cdp.eval(expr))
time.sleep(0.2)
print("  关后 0.2s jingyu =", read("jingyu"))
time.sleep(1.0)
print("  关后 1.2s jingyu =", read("jingyu"))
print("当前激活:", cdp.eval("JSON.stringify(window.__whaleStatus().active)"))
cdp.close()
