# -*- coding: utf-8 -*-
"""给 Daemon 加锁并启动本机接口。"""
import io

P = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\astrbot-pet-keys\keys-daemon.py"
s = io.open(P, encoding="utf-8").read()

if "self.cdp_lock" not in s:
    old = "        self.cdp = Cdp()\n"
    assert old in s, "找不到 cdp 初始化"
    s = s.replace(old, old + "        self.cdp_lock = threading.Lock()\n"
                              "        self.action_lock = threading.Lock()\n", 1)

if "self.start_api()" not in s:
    old2 = ('        log("按键助手启动：%d 条键位、%d 个动作"'
            ' % (len(self.table), len(self.actions)))\n')
    assert old2 in s, "找不到启动日志行"
    s = s.replace(old2, old2 + "        self.start_api()\n", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
