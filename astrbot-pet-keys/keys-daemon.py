# -*- coding: utf-8 -*-
"""
桌宠按键助手（AstrBot 桌宠 · 鲸鱼娘按键表）
============================================
不改桌宠程序文件：通过 Chrome DevTools 协议（127.0.0.1:9222）把动作层注入桌宠页面，
再全局监听键盘，按下按键表里的组合键就让模型做对应表情 / 动作。

- 动作表、键位：同目录 actions.json
- 注入脚本：同目录 hook.js
- 桌宠要以 --remote-debugging-port=9222 启动（用同目录的「启动桌宠（按键版）.bat」）

两条通道收键：WH_KEYBOARD_LL 钩子 + GetAsyncKeyState 轮询，任一条能用就行。
"""

import ctypes
import json
import os
import queue
import sys
import threading
import time
import urllib.request
from ctypes import wintypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    import websocket        # websocket-client
except Exception:
    websocket = None

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "actions.json")
HOOKJS = os.path.join(HERE, "hook.js")
LOG = os.path.join(HERE, "keys.log")
PIDFILE = os.path.join(HERE, "keys.pid")
CDP_PORT = 9222
API_PORT = 9900            # 给 AstrBot 插件（小涵）用的本机接口

VK_ALT_L, VK_MENU = 0xA4, 0x12
VK_CTRL_R = 0xA3
VK_DELETE, VK_DECIMAL = 0x2E, 0x6E
VK_MULTIPLY = 0x6A
VK_PAGEUP, VK_PAGEDOWN = 0x21, 0x22

HOLDS = {
    "alt": ({VK_ALT_L}, {VK_MENU}),
    "rctrl": ({VK_CTRL_R},),
    "del": ({VK_DELETE}, {VK_DECIMAL}),
    "mul": ({VK_MULTIPLY},),
    "pgup": ({VK_PAGEUP},),
    "pgdn": ({VK_PAGEDOWN},),
}


def log(text):
    line = "%s  %s\n" % (time.strftime("%m-%d %H:%M:%S"), text)
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 300 * 1024:
            os.remove(LOG)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass
    try:
        sys.stderr.write(line)
    except Exception:
        pass


def vk_of(name):
    if name.startswith("num") and name[3:].isdigit():
        return 0x60 + int(name[3:])
    if len(name) == 1 and name.isdigit():
        return 0x30 + int(name)
    if len(name) == 1 and name.isalpha():
        return ord(name.upper())
    return {"pageup": VK_PAGEUP, "pagedown": VK_PAGEDOWN, "del": VK_DELETE}.get(name)


# ---------------------------------------------------------------- 配置 / 表情参数
def load_config():
    with open(CONFIG, "r", encoding="utf-8") as f:
        return json.load(f)


def build_bindings(config):
    table = {}
    for item in config.get("keys", []):
        key, action = item.get("key") or "", item.get("action") or ""
        vk = vk_of(key)
        if vk is None:
            log("跳过不认识的键: %r" % key)
            continue
        for mod in item.get("mods") or []:
            for hold in HOLDS.get(mod, ()):
                table[(frozenset(hold), vk)] = action
    table[(frozenset({VK_PAGEDOWN}), VK_PAGEUP)] = "__reset__"
    return table


def match_action(table, vk, down):
    for (hold, key), action in table.items():
        if key == vk and hold <= down:
            return action
    return None


def expr_params(model_dir, filename):
    path = os.path.join(model_dir, filename)
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    out = []
    for p in data.get("Parameters", []):
        out.append([p.get("Id"), float(p.get("Value", 0)), p.get("Blend", "Add")])
    return out


def build_actions(config):
    model_dir = config.get("modelDir") or ""
    actions = {}
    for name, spec in (config.get("actions") or {}).items():
        params = []
        if spec.get("expr"):
            try:
                params += expr_params(model_dir, spec["expr"])
            except Exception as exc:
                log("表情文件读取失败 %s: %s" % (spec["expr"], exc))
        for p in spec.get("params") or []:
            params.append([p[0], float(p[1]), p[2] if len(p) > 2 else "Add"])
        actions[name] = {
            "params": params,
            "motion": spec.get("motion") or "",
            "toggle": spec.get("toggle", True) is not False,
            "duration": float(spec.get("duration") or 0),
        }
    return actions


# ---------------------------------------------------------------- CDP 客户端
class Cdp:
    def __init__(self):
        self.ws = None
        self.msg_id = 0
        self.lock = threading.Lock()

    def _targets(self):
        with urllib.request.urlopen("http://127.0.0.1:%d/json/list" % CDP_PORT,
                                    timeout=4) as resp:
            return json.load(resp)

    def connect(self, timeout=90):
        """等桌宠起来 → 连上它页面 → 注入动作层"""
        deadline = time.time() + timeout
        target = None
        while time.time() < deadline:
            try:
                for t in self._targets():
                    url = t.get("url") or ""
                    if t.get("type") == "page" and "pet.html" in url:
                        target = t
                        break
            except Exception:
                pass
            if target:
                break
            time.sleep(1.5)
        if not target:
            log("没找到桌宠页面（9222）。桌宠是不是没用带调试口的启动方式？")
            return False
        if websocket is None:
            log("缺少 websocket-client 库：pip install websocket-client")
            return False
        try:
            self.ws = websocket.create_connection(target["webSocketDebuggerUrl"],
                                                  timeout=12, suppress_origin=True)
        except Exception as exc:
            log("连调试口失败: %s" % exc)
            return False
        self.call("Page.enable")
        self.call("Runtime.enable")
        # 页面上已经有动作层了（比如助手重启过）就不用再注入、也别刷新页面
        try:
            if self.eval("!!(window.__whaleHookInstalled)"):
                if self.eval("!!(window.__whaleModel)"):
                    st = self.eval("JSON.stringify(window.__whaleStatus())")
                    log("动作层已在（无需重注入）: %s" % st)
                    return True
        except Exception:
            pass
        try:
            with open(HOOKJS, "r", encoding="utf-8") as f:
                hook = f.read()
            self.call("Page.addScriptToEvaluateOnNewDocument", source=hook)
            self.call("Page.reload")
        except Exception as exc:
            log("注入脚本失败: %s" % exc)
            return False
        # 等模型加载并挂上钩子
        deadline = time.time() + 25
        while time.time() < deadline:
            if self.eval("!!(window.__whaleModel)"):
                st = self.eval("JSON.stringify(window.__whaleStatus())")
                log("动作层就绪: %s" % st)
                return True
            time.sleep(1.0)
        log("注入完成但没等到模型（可能模型还在加载）")
        return True

    def call(self, method, **params):
        if self.ws is None:
            raise RuntimeError("未连接")
        with self.lock:
            self.msg_id += 1
            mid = self.msg_id
            self.ws.send(json.dumps({"id": mid, "method": method, "params": params}))
            while True:
                msg = json.loads(self.ws.recv())
                if msg.get("id") == mid:
                    if "error" in msg:
                        raise RuntimeError(msg["error"])
                    return msg.get("result", {})

    def eval(self, expression):
        res = self.call("Runtime.evaluate", expression=expression,
                        returnByValue=True, awaitPromise=False)
        return res.get("result", {}).get("value")

    def close(self):
        try:
            if self.ws:
                self.ws.close()
        except Exception:
            pass
        self.ws = None


# ---------------------------------------------------------------- 全局键盘
class KeyHook:
    WH_KEYBOARD_LL = 13
    LLKHF_INJECTED = 0x10

    def __init__(self, sink):
        self.sink = sink
        self.ok = False
        self.accept_injected = False
        self._cb = None

    def start(self):
        threading.Thread(target=self._run, name="keyhook", daemon=True).start()

    def _run(self):
        try:
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        except Exception:
            return

        class KBDLLHOOKSTRUCT(ctypes.Structure):
            _fields_ = [("vkCode", wintypes.DWORD), ("scanCode", wintypes.DWORD),
                        ("flags", wintypes.DWORD), ("time", wintypes.DWORD),
                        ("dwExtraInfo", ctypes.c_void_p)]

        HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_int,
                                      ctypes.c_size_t, ctypes.c_ssize_t)

        def proc(n_code, w_param, l_param):
            if n_code >= 0:
                try:
                    kb = ctypes.cast(l_param, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                    if self.accept_injected or not (kb.flags & self.LLKHF_INJECTED):
                        if w_param in (0x100, 0x104):
                            self.sink(int(kb.vkCode), True)
                        elif w_param in (0x101, 0x105):
                            self.sink(int(kb.vkCode), False)
                except Exception:
                    pass
            return user32.CallNextHookEx(None, n_code, w_param, l_param)

        try:
            self._cb = HOOKPROC(proc)
            user32.SetWindowsHookExW.restype = ctypes.c_void_p
            user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC,
                                                 ctypes.c_void_p, wintypes.DWORD]
            user32.CallNextHookEx.restype = ctypes.c_ssize_t
            user32.CallNextHookEx.argtypes = [ctypes.c_void_p, ctypes.c_int,
                                             ctypes.c_size_t, ctypes.c_ssize_t]
            user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG),
                                           ctypes.c_void_p, wintypes.UINT, wintypes.UINT]
            kernel32.GetModuleHandleW.restype = ctypes.c_void_p
            kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
            hook = user32.SetWindowsHookExW(self.WH_KEYBOARD_LL, self._cb,
                                            ctypes.c_void_p(kernel32.GetModuleHandleW(None)), 0)
            if not hook:
                log("键盘钩子没装上（%d），走轮询" % ctypes.get_last_error())
                return
            self.ok = True
            msg = wintypes.MSG()
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                pass
        except Exception as exc:
            log("钩子异常: %s" % exc)
            self.ok = False


class Daemon:
    def __init__(self):
        self.config = load_config()
        self.table = build_bindings(self.config)
        self.actions = build_actions(self.config)
        self.pressed = set()
        self.poll_down = set()
        self.poll_ready = False
        self.queue = queue.Queue()
        self.hook_queue = queue.Queue()
        self.user32 = ctypes.windll.user32
        self.cdp = Cdp()
        self.cdp_lock = threading.Lock()
        self.action_lock = threading.Lock()
        self.poll_vks = tuple(sorted({vk for hold, key in self.table for vk in hold}
                                     | {key for _hold, key in self.table}))

    # ---- 发给桌宠 ----
    def ensure_cdp(self, timeout=15):
        with self.cdp_lock:
            if self.cdp.ws is not None:
                return True
            try:
                self.cdp.connect(timeout=timeout)
            except Exception as exc:
                log("连接桌宠失败: %s" % exc)
            return self.cdp.ws is not None

    def do_action(self, name):
        """执行一个动作，返回 (是否成功, 说明)。键盘和本机接口都用它。"""
        name = (name or "").strip()
        with self.action_lock:
            if name in ("__reset__", "归位", "reset"):
                if not self.ensure_cdp():
                    return False, "桌宠没联上"
                try:
                    self.cdp.eval("window.__whaleReset && window.__whaleReset()")
                except Exception as exc:
                    self.cdp.close()
                    return False, "调用失败：%s" % exc
                log("归位")
                return True, "已经全部归位"
            spec = self.actions.get(name)
            if not spec:
                return False, "桌宠不会这个动作（动作表里没有「%s」）" % name
            if not self.ensure_cdp():
                return False, "桌宠没联上（她可能没开着，或者不是用「启动桌宠（按键版）」启动的）"
            expr = "__whaleAction(%s, %s, %s, %s, %s)" % (
                json.dumps(name, ensure_ascii=False),
                json.dumps(spec["params"], ensure_ascii=False),
                "true" if spec["toggle"] else "false",
                json.dumps(spec["motion"], ensure_ascii=False),
                spec["duration"])
            try:
                got = self.cdp.eval(expr)
            except Exception as exc:
                self.cdp.close()
                return False, "调用失败：%s" % exc
            log("动作 %s -> %s" % (name, got))
            return True, ("收回来了" if got == "off" else "做起来了")

    def worker(self):
        while True:
            name = self.queue.get()
            ok, msg = self.do_action(name)
            if not ok:
                log("触发 %s 失败：%s" % (name, msg))

    # ---- 给 AstrBot 插件（小涵）用的本机接口 ----
    def start_api(self):
        daemon = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _send(self, obj, code=200):
                body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                try:
                    url = urllib.parse.urlparse(self.path)
                    query = urllib.parse.parse_qs(url.query)
                    if url.path == "/list":
                        self._send({"ok": True, "actions": sorted(daemon.actions.keys())})
                    elif url.path == "/status":
                        ok = daemon.ensure_cdp()
                        self._send({"ok": ok, "detail": "桌宠已连接" if ok else "桌宠没联上"})
                    elif url.path == "/reset":
                        ok, msg = daemon.do_action("__reset__")
                        self._send({"ok": ok, "message": msg}, 200 if ok else 503)
                    elif url.path == "/action":
                        name = (query.get("name") or [""])[0]
                        ok, msg = daemon.do_action(name)
                        code = 200 if ok else (404 if "不会这个动作" in msg else 503)
                        self._send({"ok": ok, "action": name, "message": msg}, code)
                    else:
                        self._send({"ok": False, "error": "not found"}, 404)
                except Exception as exc:
                    try:
                        self._send({"ok": False, "error": str(exc)}, 500)
                    except Exception:
                        pass

        try:
            server = ThreadingHTTPServer(("127.0.0.1", API_PORT), Handler)
        except OSError as exc:
            log("本机接口 %d 端口开不了（可能已经有一个助手在跑）: %s" % (API_PORT, exc))
            return
        threading.Thread(target=server.serve_forever, daemon=True).start()
        log("本机接口已开：http://127.0.0.1:%d  （/list、/action?name=、/reset、/status）" % API_PORT)

    # ---- 键盘 ----
    def on_key(self, vk, down):
        if down:
            if vk in self.pressed:
                return
            self.pressed.add(vk)
            action = match_action(self.table, vk, self.pressed - {vk})
            if action:
                self.queue.put(action)
        else:
            self.pressed.discard(vk)

    def poll(self):
        u = self.user32
        now_down = {vk for vk in self.poll_vks if u.GetAsyncKeyState(vk) & 0x8000}
        if not self.poll_ready:
            self.poll_down = now_down
            self.poll_ready = True
            return
        fresh = [vk for vk in (now_down - self.poll_down) if vk not in self.pressed]
        for vk in self.poll_down - now_down:
            self.on_key(vk, False)
        self.poll_down = now_down
        if not fresh:
            return
        for vk in fresh:
            self.pressed.add(vk)
        for vk in fresh:
            action = match_action(self.table, vk, self.pressed - {vk})
            if action:
                self.queue.put(action)

    def run(self):
        log("按键助手启动：%d 条键位、%d 个动作" % (len(self.table), len(self.actions)))
        self.start_api()
        threading.Thread(target=self.worker, name="sender", daemon=True).start()
        threading.Thread(target=self.cdp.connect, name="cdp", daemon=True).start()
        hook = KeyHook(lambda vk, down: self.hook_queue.put((vk, down)))
        hook.start()
        while True:
            try:
                while True:
                    vk, down = self.hook_queue.get_nowait()
                    self.on_key(vk, down)
            except queue.Empty:
                pass
            self.poll()
            time.sleep(0.03)


def already_running():
    try:
        if not os.path.exists(PIDFILE):
            return False
        with open(PIDFILE, "r", encoding="utf-8") as f:
            pid = int((f.read() or "0").strip())
        if pid <= 0:
            return False
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(0x1000, False, pid)
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k32.GetExitCodeProcess(h, ctypes.byref(code))
        k32.CloseHandle(h)
        return bool(ok) and code.value == 259
    except Exception:
        return False


def main():
    if websocket is None:
        log("缺少 websocket-client，先执行：pip install websocket-client")
        return
    # 命令行工具：查状态 / 手动触发（不用按键也能试）
    args = sys.argv[1:]
    if args and args[0] in ("--list", "--action", "--reset", "--status"):
        cdp = Cdp()
        if not cdp.connect(timeout=40):
            print("连不上桌宠，请先用「启动桌宠（按键版）」启动她")
            return
        if args[0] == "--list":
            print(json.dumps(list(build_actions(load_config()).keys()),
                             ensure_ascii=False, indent=2))
        elif args[0] == "--status":
            print(cdp.eval("JSON.stringify(window.__whaleStatus())"))
        elif args[0] == "--reset":
            print(cdp.eval("window.__whaleReset && window.__whaleReset()"))
        else:
            spec = build_actions(load_config()).get(args[1])
            if not spec:
                print("没有这个动作:", args[1])
            else:
                expr = "__whaleAction(%s, %s, %s, %s, %s)" % (
                    json.dumps(args[1], ensure_ascii=False),
                    json.dumps(spec["params"], ensure_ascii=False),
                    "true" if spec["toggle"] else "false",
                    json.dumps(spec["motion"], ensure_ascii=False), spec["duration"])
                print(args[1], "->", cdp.eval(expr))
        cdp.close()
        return
    if already_running():
        log("已经有一个按键助手在跑，跳过")
        return
    try:
        with open(PIDFILE, "w", encoding="utf-8") as f:
            f.write(str(os.getpid()))
    except Exception:
        pass
    try:
        Daemon().run()
    except Exception as exc:
        log("异常退出: %s" % exc)
    finally:
        try:
            os.remove(PIDFILE)
        except Exception:
            pass


if __name__ == "__main__":
    main()
