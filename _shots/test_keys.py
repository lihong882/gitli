# -*- coding: utf-8 -*-
"""按键自测：1) 匹配表 2) 按键表完整性 3) 应用内部管线 4) 轮询通道 5) 真钩子是否装上

（这台机器上 keybd_event 被系统拦着，没法用模拟按键验钩子，
  所以第 4 项用假的 GetAsyncKeyState 喂按键状态，验证轮询逻辑。）
窗口全程 withdraw()，桌面上不会出现窗口。
"""
import importlib.util
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PET = os.path.join(os.path.dirname(HERE), "phoebe-pet", "phoebe_pet2.py")

spec = importlib.util.spec_from_file_location("phoebe_pet2", PET)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

ok = True


def check(name, got, want):
    global ok
    good = got == want
    if not good:
        ok = False
    print(("  OK  " if good else " FAIL ") + name + " -> " + repr(got) +
          ("" if good else "  (want %r)" % (want,)))


ALT_L, ALT_G = 0xA4, 0x12
RCTRL, DEL, DEC, MUL = 0xA3, 0x2E, 0x6E, 0x6A
PAGEUP, PAGEDOWN = 0x21, 0x22

print("[1] 按键匹配")
cases = [
    (0x31, {ALT_L}, "whale_head"),
    (0x31, {ALT_G}, "whale_head"),
    (0x32, {ALT_L}, "ponytail"),
    (0x33, {ALT_L}, "headband"),
    (0x34, {ALT_L}, "darkcloth"),
    (0x31, set(), None),
    (0x51, {ALT_L}, "ex_sad"),
    (0x4D, {RCTRL}, "ex_tongue"),
    (0x4D, {ALT_L}, "ex_soul"),
    (0x61, {DEL}, "whale_desk"),
    (0x61, {DEC}, "whale_desk"),
    (0x62, {DEL}, "omurice"),
    (0x63, {MUL}, "parfait"),
    (0x64, {MUL}, "claw"),
    (0x65, {MUL}, "claw_white"),
    (0x63, {DEL}, "ketchup"),
    (0x22, {PAGEUP}, "reset"),
    (0x21, {PAGEDOWN}, "reset"),
    (PAGEUP, {RCTRL}, "gum"),
    (DEL, {RCTRL}, "hammer"),
    (0x31, {RCTRL}, None),
]
for vk, down, want in cases:
    check("%#04x + %s" % (vk, sorted(down)), mod.match_action(vk, down), want)

print("[2] 按键表完整性（45 条都要能匹配到自己）")
for hold, key, act, name, group in mod.KEYS:
    got = mod.match_action(mod.vk_of(key), set(mod.HOLDS[hold][0]))
    check("%s + %s %s" % (mod.HOLD_CN[hold], mod.key_cn(key), name), got, act)

print("[3] 应用内部管线（模拟钩子投递按键）")
app = mod.PhoebePet()
app.root.withdraw()
app.say = lambda *a, **k: None
app.hook.enabled = False
app.x, app.y = 60, 60


def pump(seconds=0.3):
    end = time.time() + seconds
    while time.time() < end:
        app.root.update()
        time.sleep(0.02)


def tap(*vks):
    *mods, last = vks
    for m in mods:
        app._key_event(m, True)
        pump(0.03)
    app._key_event(last, True)
    pump(0.15)
    app._key_event(last, False)
    for m in reversed(mods):
        app._key_event(m, False)
    pump(0.15)


app._act("reset")
tap(ALT_L, 0x31)
check("Alt+1 头顶鲸", "whale_head" in app.props, True)
tap(ALT_L, 0x33)
check("Alt+3 摘发箍", "headband" in app.props, False)
tap(ALT_L, 0x33)
check("Alt+3 戴回去", "headband" in app.props, True)
tap(ALT_L, 0x51)
check("Alt+Q 悲伤", app.expr, "sad")
tap(ALT_L, 0x51)
check("Alt+Q 再按取消", app.expr, None)
tap(DEL, 0x62)
check("Del+Num2 蛋包饭", "omurice" in app.props, True)
tap(DEC, 0x63)
check("Del+Num3 挤番茄酱（有蛋包饭了）",
      len(app.canvas.find_withtag(app._tag("ketchup"))) > 0, True)
tap(RCTRL, 0x4D)
check("右Ctrl+M 吐舌动画", len(app.anims) >= 1, True)
tap(PAGEUP, PAGEDOWN)
check("PageUp+PageDown 归位", (len(app.props), app.expr), (1, None))

print("[4] 轮询通道（假的 GetAsyncKeyState）")


class FakeUser32:
    def __init__(self):
        self.down = set()

    def GetAsyncKeyState(self, vk):
        return 0x8000 if vk in self.down else 0


fake = FakeUser32()
app.user32 = fake
app.poll_down = set()
app.poll_ready = False
app.pressed = set()
app._act("reset")

fake.down = set()
app._poll_keys()                       # 第一轮只记状态
check("初始状态不误触发", len(app.props), 1)

fake.down = {ALT_L}
app._poll_keys()
fake.down = {ALT_L, 0x31}
app._poll_keys()
check("轮询 Alt+1 → 头顶鲸", "whale_head" in app.props, True)

fake.down = set()
app._poll_keys()
check("松手后 pressed 清空", app.pressed, set())

# 同一帧里两个键一起按下（顺序反过来也要能触发）
fake.down = {ALT_L, 0x32}
app._poll_keys()
check("轮询同一帧按 Alt+2 → 单边马尾", "ponytail" in app.props, True)
fake.down = set()
app._poll_keys()

# 两条通道重复上报同一个键，不该触发两次（切换类动作最怕这个）
app._act("reset")
app._key_event(ALT_L, True)            # 假设钩子先报 Alt
fake.down = {ALT_L, 0x34}
app._poll_keys()                       # 轮询再报一次 Alt + 0x34
check("钩子+轮询重复上报 → 深色桌布只开一次", "darkcloth" in app.props, True)
fake.down = {ALT_L, 0x34}
app._poll_keys()                       # 持续按住，不该再切回来
check("持续按住不重复触发", "darkcloth" in app.props, True)
fake.down = set()
app._poll_keys()
app._key_event(ALT_L, False)
app._act("reset")

# 右Ctrl+Del 这种「Del 又是别的组合的修饰键」也要能分辨
fake.down = {RCTRL}
app._poll_keys()
fake.down = {RCTRL, DEL}
app._poll_keys()
check("轮询右Ctrl+Del → 重锤", len(app.anims) >= 1, True)
fake.down = set()
app._poll_keys()

print("[5] 真钩子")
app.hook.accept_injected = True
app.hook.enabled = True
pump(0.5)
check("键盘钩子安装成功", app.hook.ok, True)
print("      钩子错误码（0 = 正常）:", app.hook.err)

app.root.destroy()
print("\n结果:", "全部通过" if ok else "有失败项")
sys.exit(0 if ok else 1)
