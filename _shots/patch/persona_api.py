# -*- coding: utf-8 -*-
"""Try the dashboard API: login, then read/write the persona named 李沁涵."""
import http.cookiejar
import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:6185"
USER = "astrbot"
PASS = "AstrBot-480367845-Admin#7"
PERSONA_ID = "李沁涵"

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def call(method, path, body=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    try:
        with opener.open(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8")
            try:
                return resp.status, json.loads(raw)
            except Exception:
                return resp.status, raw[:400]
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.loads(exc.read().decode("utf-8"))
        except Exception:
            return exc.code, "<no body>"
    except Exception as exc:
        return 0, str(exc)


code, data = call("POST", "/api/auth/login", {"username": USER, "password": PASS})
print("login:", code, json.dumps(data, ensure_ascii=False)[:300] if isinstance(data, dict) else data)
print("cookies:", [c.name for c in jar])

if code == 200:
    code2, detail = call("GET", "/api/personas/by-id?persona_id=" + urllib.parse.quote(PERSONA_ID)
                         if False else "/api/personas/by-id?persona_id=" + PERSONA_ID)
    print("persona:", code2)
    print(json.dumps(detail, ensure_ascii=False)[:1200] if not isinstance(detail, str) else detail)
