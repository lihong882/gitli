# -*- coding: utf-8 -*-
"""End-to-end check: send a WebChat message and see whether the reply keeps 句号.

WebChat and QQ share the same agent + on_decorating_result pipeline, so this is
a faithful proxy for what the user sees in QQ.
"""
import http.cookiejar
import io
import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:6185"
CFG = (r"C:\Users\li091\Documents\deepseek-harness\default-workspace\qqbot\AstrBot"
       r"\data\cmd_config.json")

cfg = json.load(io.open(CFG, encoding="utf-8"))
dash = cfg.get("dashboard") or {}
USER = dash.get("username") or "astrbot"
PASS = dash.get("password") or ""

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def call(method, path, body=None, timeout=30):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    with opener.open(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
    try:
        return json.loads(raw)
    except Exception:
        return raw


r = call("POST", "/api/auth/login", {"username": USER, "password": PASS})
print("login:", str(r)[:120])

r = call("GET", "/api/chat/sessions/new")
print("new session:", str(r)[:200])
session_id = None
if isinstance(r, dict):
    data = r.get("data") or {}
    session_id = data.get("session_id") or data.get("sessionId") or data.get("id")
print("session_id:", session_id)
