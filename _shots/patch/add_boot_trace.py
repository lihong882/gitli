# -*- coding: utf-8 -*-
"""给 main.js 加启动日志，查为什么一启动就退出。"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(os.path.dirname(os.path.dirname(HERE)), "astrbot-pet",
                    "resources", "app", "src", "main.js")

src = io.open(MAIN, encoding="utf-8").read()
if "boot-trace" in src:
    print("已经加过了")
    raise SystemExit(0)

head = "'use strict';\n"
trace = head + """
// ---- boot-trace（临时调试用）----
const _bootLog = (m) => { try { require('node:fs').appendFileSync(require('node:path').join(__dirname, 'boot-trace.log'), new Date().toISOString() + '  ' + m + '\\n'); } catch (e) {} };
_bootLog('main.js 开始 require');
process.on('uncaughtException', e => { _bootLog('uncaughtException: ' + (e && e.stack || e)); process.exit(1); });
process.on('exit', code => { _bootLog('process exit, code=' + code); });
"""
assert head in src
src = src.replace(head, trace, 1)

anchor = "    connection.start(); startMotion();\n"
assert anchor in src
src = src.replace(anchor, "    _bootLog('whenReady 完成，窗口已建');\n" + anchor, 1)

anchor2 = "if (!app.requestSingleInstanceLock()) app.quit();\n"
assert anchor2 in src
src = src.replace(anchor2,
                  "_bootLog('requestSingleInstanceLock = ' + app.requestSingleInstanceLock() + '，userData=' + app.getPath('userData'));\n"
                  + anchor2, 1)
io.open(MAIN, "w", encoding="utf-8", newline="\n").write(src)
print("调试日志已加")
