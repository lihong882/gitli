# -*- coding: utf-8 -*-
"""
============================================================
 菲比 · 桌面电子宠物（透明置顶窗口 + DeepSeek 聊天）
============================================================

功能
----
1. 无边框、置顶、透明背景的桌面宠物，默认蹲在屏幕右下角，可以用鼠标拖动。
2. 四种状态：开心 / 饿了 / 犯困 / 生气，根据「饱食度 / 精力 / 心情」自动切换表情。
3. 点她一下弹出输入框，接入 DeepSeek API 聊天；人设是软萌、古灵精怪的小修女。
4. 三个数值随时间缓慢下降：饱食度、精力、心情。
5. 三个按钮：投喂、哄睡觉、摸头。
6. 形象用图片贴图（phoebe_*.png），界面（按钮、数值条、气泡、特效）全部用 Canvas 画。

运行
----
* PyCharm：直接右键本文件 → Run 'phoebe_pet'
* 命令行：python phoebe_pet.py
* 只用标准库（tkinter + urllib + threading），不需要 pip 装任何东西。
* 聊天需要 API Key：把 Key 写进同目录 deepseek_key.txt（或设环境变量 DEEPSEEK_API_KEY）。
  没填也能玩，聊天会退回本地台词。

实现要点
--------
* 透明：Windows 的「颜色键」方案，纯黑 #000000 视为透明。
  所以画布背景是黑的，贴图也已经预先合成到黑底上。
* 无边框置顶：overrideredirect(True) + attributes("-topmost", True)。
* 拖动：按下记坐标，移动时改窗口 geometry。
* 状态：数值低于 45 就进入对应状态；再根据状态换贴图 + 飘特效。
"""

import ctypes
import json
import math
import os
import queue
import random
import sys
import threading
import time
import urllib.error
import urllib.request

import tkinter as tk
from tkinter import font as tkfont

# ============================================================
# 0. 基础配置（想改外观改这里）
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "pet_data.json")      # 数值存档
KEY_FILE = os.path.join(BASE_DIR, "deepseek_key.txt")    # API Key

TRANSPARENT = "#000000"       # 颜色键：纯黑 = 透明
UI_FONT = "Microsoft YaHei UI"

CW, CH = 300, 420             # 窗口（画布）大小
SPRITE_CX = 150               # 贴图中心 x
SPRITE_CY = 146               # 贴图中心 y

# 界面配色
C = {
    "text": "#4A3E5C",
    "text2": "#8A7C9C",
    "card": "#FFFDFE",
    "card_line": "#9CC3E4",
    "pink": "#FFC2D4",
    "sky": "#BFDDF7",
    "sand": "#FFE3B0",
    "bar_bg": "#E9E4F2",
    "red": "#F2768B",
    "blue": "#7FB6E0",
}

# 四个状态
HAPPY, HUNGRY, SLEEPY, ANGRY = "happy", "hungry", "sleepy", "angry"

# 每个状态用哪张贴图
SPRITE_FILES = {
    HAPPY: "phoebe_normal.png",
    HUNGRY: "phoebe_hungry.png",
    SLEEPY: "phoebe_sleepy.png",
    ANGRY: "phoebe_angry.png",
    "eat": "phoebe_happy.png",
    "pat": "phoebe_happy.png",
}


# ============================================================
# 1. 人设与台词
# ============================================================
# 交给 DeepSeek 的系统提示词：决定她说话的性格
PERSONA = (
    "你叫菲比，是住在用户电脑桌面上的小小修女。外表是戴白色宽檐帽、"
    "金色长发、紫色大眼睛、穿黑白修女服、系浅蓝领结的小女孩。"
    "你的性格软萌、古灵精怪：爱撒娇、有点小骄傲、偶尔毒舌，但很关心主人。"
    "说话规则：口语化、简短，1~2 句、不超过 40 个字；可以偶尔用「唔…」「诶嘿」「哼唧」；"
    "偶尔带一个颜文字；不要自称 AI 或语言模型，不要长篇大论，不要用列表。"
    "如果主人很久没动，可以催他喝水、伸懒腰、早点睡。"
)

LINES = {
    "happy": [
        "嘿咻～今天也精神满满！",
        "唔…你在忙什么呀？",
        "我刚刚在想你哦。",
        "桌面这么干净，是特意为我收拾的吗？",
        "要不要摸摸我？就一下下。",
    ],
    "hungry": [
        "肚子…在叫了，你听见没有？",
        "有小饼干吗？没有的话，面包也行…",
        "唔…饿得连帽檐都抬不起来了。",
    ],
    "sleepy": [
        "哈啊…好困，我眯一下下…",
        "眼睛睁不开了啦…",
        "陪我睡一会儿嘛…",
    ],
    "angry": [
        "哼！不理你了。",
        "你是不是把我忘了…",
        "再这样我可要生气了！",
    ],
    "pat": ["唔…好舒服，再来一下。", "诶嘿，被你摸到啦～", "讨厌…头发会乱的。", "再来再来！"],
    "pat_angry": ["别碰我！正在生气呢。", "摸头也没用！…唔，再来一下。"],
    "feed": ["哇！是给我的吗？谢谢～", "唔唔…好好吃！", "吃饱了才有力气陪你。"],
    "sleep": ["那我睡啦…晚安。", "呼…你别太晚哦。"],
    "no_key": "唔…你还没给我装「嘴」呢。\n把 DeepSeek 的 Key 填到 deepseek_key.txt，我就能和你聊天啦～",
    "net_err": "唔…我的脑袋卡住了，等会儿再聊好吗？",
}

# 没联网时的本地兜底台词
CHAT_RULES = [
    (("你好", "嗨", "hi", "hello", "在吗"), ["在的在的～", "你好呀，今天过得怎么样？"]),
    (("名字", "你叫什么", "谁"), ["我是菲比，你桌面上的小修女！"]),
    (("喜欢你", "爱你", "贴贴", "抱抱"), ["唔…我也喜欢你，只、只喜欢一点点哦。"]),
    (("吃", "饿", "饭"), ["那你去吃饭！我…我也有点饿。"]),
    (("晚安", "睡觉"), ["晚安，做个好梦～"]),
    (("累", "烦", "难过", "压力"), ["辛苦啦…靠一下也没关系的。"]),
    (("漂亮", "可爱", "好看"), ["诶嘿，被你发现了。"]),
    (("谢谢", "感谢"), ["不用谢，记得对我好一点就行。"]),
]


# ============================================================
# 2. 系统小工具
# ============================================================
def enable_dpi_awareness():
    """高分屏下不让系统把窗口拉伸模糊"""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def work_area():
    """任务栏之外的工作区 (left, top, right, bottom)，单位是物理像素"""
    class RECT(ctypes.Structure):
        _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                    ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

    r = RECT()
    try:
        ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(r), 0)
        if r.right > r.left and r.bottom > r.top:
            return r.left, r.top, r.right, r.bottom
    except Exception:
        pass
    return 0, 0, 1280, 720


def load_api_key():
    """依次从 环境变量 → deepseek_key.txt 读 Key"""
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if key:
        return key
    try:
        with open(KEY_FILE, "r", encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    return line
    except Exception:
        pass
    return ""


def clamp(v, lo=0.0, hi=100.0):
    """限制在 0~100"""
    return max(lo, min(hi, v))


# ============================================================
# 3. 菲比本体
# ============================================================
class PhoebePet:
    """窗口 + 贴图 + 数值 + 交互 + 动画"""

    # --------------------------------------------------------
    # 3.1 初始化
    # --------------------------------------------------------
    def __init__(self):
        enable_dpi_awareness()
        self.work = work_area()

        # ---- 数值（会从存档恢复，并按离线时间衰减）----
        data = self._load_data()
        self.fullness = float(data.get("fullness", 78))   # 饱食度
        self.energy = float(data.get("energy", 82))       # 精力
        self.mood = float(data.get("mood", 76))           # 心情
        self.pats = int(data.get("pats", 0))
        self.feeds = int(data.get("feeds", 0))
        self.born = float(data.get("born", time.time()))
        self.history = list(data.get("history", []))

        # ---- 状态机 ----
        self.state = HAPPY
        self.action = ""              # 临时动作：eat / pat / sleep
        self.action_until = 0.0
        self.pat_streak = 0
        self.pat_streak_t = 0.0

        # ---- 窗口 ----
        self.root = tk.Tk()
        self.root.title("菲比")
        self.root.overrideredirect(True)                    # 无边框
        self.root.attributes("-topmost", True)              # 置顶
        self.root.attributes("-transparentcolor", TRANSPARENT)
        self.root.configure(bg=TRANSPARENT)
        self.root.report_callback_exception = self._on_error

        self.win_w, self.win_h = CW, CH
        self.x, self.y = self._corner_pos()
        self.canvas = tk.Canvas(self.root, width=CW, height=CH, bg=TRANSPARENT,
                                highlightthickness=0, bd=0)
        self.canvas.pack()

        # ---- 贴图 ----
        self.sprites = {}
        self._load_sprites()

        # ---- 动画状态 ----
        self.t0 = time.perf_counter()
        self.t = 0.0
        self.last_tick = self.t0
        self.bob = 0
        self.hearts = []
        self.zzz = []
        self.bubble_win = None
        self.bubble_canvas = None
        self.bubble_hide_at = 0.0
        self.chat_win = None
        self.entry = None
        self.reply_queue = queue.Queue()
        self.waiting_reply = False
        self.drag = False
        self.sprite_item = None
        self.hint_item = None

        # ---- 画界面 ----
        self._build_scene()
        self._apply_state(force=True)
        self._refresh_bars()
        self._place_window()

        # ---- 事件与主循环 ----
        self._bind_events()
        self.root.after(50, self._tick)
        self.root.after(700, lambda: self.say("嗨，我是菲比～点我可以聊天哦！", 5))

    # --------------------------------------------------------
    # 3.2 贴图
    # --------------------------------------------------------
    def _load_sprites(self):
        """把 5 张状态贴图读进来（tk.PhotoImage 直接支持 PNG，不需要 PIL）"""
        for key, fname in SPRITE_FILES.items():
            path = os.path.join(BASE_DIR, fname)
            try:
                self.sprites[key] = tk.PhotoImage(file=path)
            except Exception:
                self.sprites[key] = None
                self._on_error(*sys.exc_info())

    # --------------------------------------------------------
    # 3.3 存档
    # --------------------------------------------------------
    def _load_data(self):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            return {}
        last = float(data.get("saved_at", time.time()))
        minutes = max(0.0, (time.time() - last) / 60.0)
        if minutes > 1:
            data["fullness"] = clamp(float(data.get("fullness", 78)) - 1.2 * minutes)
            data["energy"] = clamp(float(data.get("energy", 82)) - 0.8 * minutes)
            data["mood"] = clamp(float(data.get("mood", 76)) - 0.5 * minutes)
        return data

    def _save_data(self):
        data = {
            "fullness": round(self.fullness, 2),
            "energy": round(self.energy, 2),
            "mood": round(self.mood, 2),
            "pats": self.pats,
            "feeds": self.feeds,
            "born": self.born,
            "history": self.history[-6:],
            "saved_at": time.time(),
        }
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _on_error(self, *exc):
        """把回调里的异常记进日志，免得程序无声无息地挂掉"""
        import traceback
        try:
            with open(os.path.join(BASE_DIR, "error.log"), "a", encoding="utf-8") as f:
                f.write(time.strftime("\n== %Y-%m-%d %H:%M:%S ==\n"))
                traceback.print_exception(*exc, file=f)
        except Exception:
            pass

    # --------------------------------------------------------
    # 3.4 窗口位置
    # --------------------------------------------------------
    def _corner_pos(self):
        """默认蹲在右下角（任务栏上方）"""
        l, t, r, b = self.work
        return r - self.win_w - 30, b - self.win_h

    def _place_window(self):
        self.root.geometry("%dx%d+%d+%d" % (self.win_w, self.win_h, self.x, self.y))

    # ========================================================
    # 4. 画界面（Canvas）
    # ========================================================
    def _build_scene(self):
        self.canvas.delete("all")
        # ---- 主角贴图 ----
        img = self.sprites.get(self.state) or self.sprites.get(HAPPY)
        self.sprite_item = self.canvas.create_image(SPRITE_CX, SPRITE_CY, image=img,
                                                    tags=("sprite",))
        # ---- 头顶的小气泡提示（点我聊天）----
        self.hint_item = self.canvas.create_text(
            SPRITE_CX, 20, text="点我聊天 ✦", fill=C["text2"],
            font=(UI_FONT, 9), tags=("hint",))
        self.root.after(4000, lambda: self.canvas.itemconfigure(self.hint_item, state="hidden"))
        # ---- 三个按钮 ----
        self._build_buttons()
        # ---- 三条数值条 ----
        self._build_bars()

    def _pill(self, x0, y0, x1, y1, fill, tags=()):
        """圆角胶囊（用平滑多边形画）"""
        r = (y1 - y0) / 2
        pts = [x0 + r, y0, x1 - r, y0, x1 - r + r * 0.5, y0 + r * 0.2,
               x1, y0 + r, x1 - r + r * 0.5, y1 - r * 0.2, x1 - r, y1,
               x0 + r, y1, x0 + r - r * 0.5, y1 - r * 0.2, x0, y0 + r,
               x0 + r - r * 0.5, y0 + r * 0.2]
        return self.canvas.create_polygon(pts, fill=fill, outline="", smooth=True,
                                          splinesteps=24, tags=tags)

    def _build_buttons(self):
        """三个按钮：投喂 / 哄睡觉 / 摸头"""
        self.buttons = {}
        specs = [("feed", "投喂", C["pink"], 8),
                 ("sleep", "哄睡觉", C["sky"], 104),
                 ("pat", "摸头", C["sand"], 200)]
        for key, label, color, x0 in specs:
            tag = "btn_" + key
            self._pill(x0, 306, x0 + 92, 344, color, (tag,))
            # 高光
            self._pill(x0 + 7, 310, x0 + 85, 322, self._lighten(color), (tag,))
            self.canvas.create_text(x0 + 46, 328, text=label, fill="#3A2E48",
                                    font=(UI_FONT, 11), tags=(tag,))
            self.buttons[key] = (x0, 306, x0 + 92, 344)

    def _build_bars(self):
        """三条数值条"""
        self.bars = {}
        specs = [("fullness", "饱食", C["pink"], 8),
                 ("energy", "精力", C["sky"], 104),
                 ("mood", "心情", C["sand"], 200)]
        for key, label, color, x0 in specs:
            self.canvas.create_text(x0, 362, text=label, anchor="w", fill=C["text2"],
                                    font=(UI_FONT, 8))
            self.canvas.create_rectangle(x0 + 30, 357, x0 + 92, 366,
                                         fill=C["bar_bg"], outline="")
            bar = self.canvas.create_rectangle(x0 + 30, 357, x0 + 92, 366,
                                               fill=color, outline="")
            self.bars[key] = (bar, x0 + 30, x0 + 92)

    @staticmethod
    def _lighten(hex_color, amount=0.55):
        """把颜色调亮做高光"""
        hex_color = hex_color.lstrip("#")
        r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
        r = int(r + (255 - r) * amount)
        g = int(g + (255 - g) * amount)
        b = int(b + (255 - b) * amount)
        return "#%02X%02X%02X" % (r, g, b)

    def _refresh_bars(self):
        for key, (item, x0, x1) in self.bars.items():
            v = clamp(getattr(self, key))
            right = x0 + (x1 - x0) * v / 100.0
            self.canvas.coords(item, x0, 357, max(x0 + 1, right), 366)

    # ========================================================
    # 5. 状态切换
    # ========================================================
    def _decide_state(self):
        """谁最低就表现谁；都还好就是开心"""
        if self.action == "sleep":
            return SLEEPY
        if self.action in ("eat", "pat"):
            return HAPPY
        scores = sorted([(self.fullness, HUNGRY), (self.energy, SLEEPY), (self.mood, ANGRY)])
        low, st = scores[0]
        return st if low < 45 else HAPPY

    def _apply_state(self, force=False):
        """换贴图 + 换头顶特效"""
        st = self._decide_state()
        if st == self.state and not force:
            return
        self.state = st
        key = self.action if self.action in ("eat", "pat") else st
        img = self.sprites.get(key) or self.sprites.get(st) or self.sprites.get(HAPPY)
        if img is not None and self.sprite_item is not None:
            self.canvas.itemconfigure(self.sprite_item, image=img)

    # ========================================================
    # 6. 鼠标事件
    # ========================================================
    def _bind_events(self):
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.root.bind("<Escape>", lambda e: self._quit())

    def _hit_button(self, x, y):
        """判断点是否落在按钮上，返回按钮名"""
        for key, (x0, y0, x1, y1) in self.buttons.items():
            if x0 <= x <= x1 and y0 <= y <= y1:
                return key
        return None

    def _on_press(self, e):
        key = self._hit_button(e.x, e.y)
        if key:
            self.drag = False
            self._on_button(key)
            return
        self.drag = True
        self._press_pt = (e.x_root, e.y_root)
        self._win_pt = (self.x, self.y)
        self._moved = False

    def _on_drag(self, e):
        if not self.drag:
            return
        dx = e.x_root - self._press_pt[0]
        dy = e.y_root - self._press_pt[1]
        if abs(dx) + abs(dy) > 4:
            self._moved = True
        if self._moved:
            self.x = self._win_pt[0] + dx
            self.y = self._win_pt[1] + dy
            self._place_window()
            if self._moved and self.action != "pat":
                self._show_hearts(1)

    def _on_release(self, e):
        if not self.drag:
            return
        self.drag = False
        if self._moved:
            # 别让她被拖出屏幕
            l, t, r, b = self.work
            self.x = max(l - self.win_w // 3, min(self.x, r - self.win_w // 2))
            self.y = max(t - 20, min(self.y, b - self.win_h // 3))
            self._place_window()
            self._save_data()
        else:
            self.open_chat()

    def _on_right_click(self, e):
        m = tk.Menu(self.root, tearoff=0, font=(UI_FONT, 9), bg=C["card"], fg=C["text"],
                    activebackground="#FFE3EE", activeforeground=C["text"], bd=0)
        m.add_command(label="和她聊天…", command=self.open_chat)
        m.add_command(label="她现在怎么样？", command=lambda: self.say(self._status_text(), 4))
        m.add_separator()
        m.add_command(label="回到右下角", command=self._go_corner)
        m.add_command(label="退出", command=self._quit)
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()

    def _go_corner(self):
        self.x, self.y = self._corner_pos()
        self._place_window()
        self._save_data()

    def _quit(self):
        self._save_data()
        for w in (self.chat_win, self.bubble_win):
            try:
                if w:
                    w.destroy()
            except Exception:
                pass
        self.root.destroy()

    # ========================================================
    # 7. 三个按钮的行为
    # ========================================================
    def _on_button(self, key):
        if key == "feed":
            self.feed()
        elif key == "sleep":
            self.sleep()
        elif key == "pat":
            self.pat()

    def feed(self):
        """投喂：饱食度 +28，心情 +6"""
        if self.fullness > 92:
            self.say("吃不下了啦…肚子要炸了。", 3)
            return
        self.fullness = clamp(self.fullness + 28)
        self.mood = clamp(self.mood + 6)
        self.energy = clamp(self.energy + 4)
        self.feeds += 1
        self._set_action("eat", 2.6)
        self.say(random.choice(LINES["feed"]), 2.6)
        self._show_cookie()
        self._show_hearts(2)
        self._save_data()

    def sleep(self):
        """哄睡觉：精力 +45"""
        if self.energy > 90:
            self.say("我现在超精神，睡不着啦！", 3)
            return
        self.energy = clamp(self.energy + 45)
        self.mood = clamp(self.mood + 4)
        self._set_action("sleep", 5.0)
        self.say(random.choice(LINES["sleep"]), 3)
        self._save_data()

    def pat(self):
        """摸头：心情 +7；一直摸她会烦"""
        now = time.time()
        if now - self.pat_streak_t > 3.0:
            self.pat_streak = 0
        self.pat_streak += 1
        self.pat_streak_t = now
        self.pats += 1

        if self.pat_streak > 8 and self.mood < 70:
            self.mood = clamp(self.mood - 6)
            self.say(random.choice(LINES["pat_angry"]), 2.4)
            self._show_angry_mark()
            self._save_data()
            return

        self.mood = clamp(self.mood + 7)
        self._set_action("pat", 1.4)
        self.say(random.choice(LINES["pat"]), 2.2)
        self._show_hearts(3)
        self._save_data()

    def _set_action(self, name, dur):
        self.action = name
        self.action_until = self.t + dur
        self._apply_state(force=True)

    def _status_text(self):
        return "饱食 %d · 精力 %d · 心情 %d\n现在我%s" % (
            self.fullness, self.energy, self.mood, self._state_cn())

    def _state_cn(self):
        return {HAPPY: "很开心", HUNGRY: "有点饿了…", SLEEPY: "困得不行",
                ANGRY: "在生气！"}[self.state]

    # ========================================================
    # 8. 小特效（都是 Canvas 图元）
    # ========================================================
    def _show_hearts(self, n=2):
        for _ in range(n):
            item = self.canvas.create_text(
                SPRITE_CX + random.uniform(-70, 70), random.uniform(110, 170),
                text=random.choice(["♥", "♡", "✧"]),
                fill=random.choice([C["red"], "#FF9FBB", "#FFD98A"]),
                font=(UI_FONT, random.randint(11, 17)), tags=("fx",))
            self.hearts.append([item, time.time(), random.uniform(18, 34)])

    def _show_cookie(self):
        x, y = SPRITE_CX + 26, 210
        body = self.canvas.create_oval(x - 11, y - 11, x + 11, y + 11,
                                       fill="#EBC28E", outline="#8A5A38", width=2,
                                       tags=("fx",))
        items = [body]
        for dx, dy in ((-4, -3), (3, -4), (2, 4), (-3, 3)):
            items.append(self.canvas.create_oval(x + dx - 2, y + dy - 2,
                                                 x + dx + 2, y + dy + 2,
                                                 fill="#8A5A38", outline="", tags=("fx",)))
        self.root.after(2400, lambda: [self.canvas.delete(i) for i in items])

    def _show_angry_mark(self):
        item = self.canvas.create_text(SPRITE_CX + 86, 108, text="💢",
                                       font=(UI_FONT, 18), fill=C["red"], tags=("fx",))
        self.root.after(1200, lambda: self.canvas.delete(item))

    # ========================================================
    # 9. 气泡（Canvas 画的圆角气泡）
    # ========================================================
    def say(self, text, duration=3.0):
        f = tkfont.Font(family=UI_FONT, size=10)
        max_w = 250
        lines, cur = [], ""
        for ch in text.replace("\r", ""):
            if ch == "\n":
                lines.append(cur)
                cur = ""
                continue
            if f.measure(cur + ch) > max_w and cur:
                lines.append(cur)
                cur = ch
            else:
                cur += ch
        if cur:
            lines.append(cur)

        tw = max(f.measure(l) for l in lines)
        line_h = 20
        pad = 12
        bw, bh = tw + pad * 2, len(lines) * line_h + pad * 2 + 8

        if self.bubble_win is None:
            self.bubble_win = tk.Toplevel(self.root)
            self.bubble_win.overrideredirect(True)
            self.bubble_win.attributes("-topmost", True)
            self.bubble_win.attributes("-transparentcolor", TRANSPARENT)
            self.bubble_win.configure(bg=TRANSPARENT)
            self.bubble_canvas = tk.Canvas(self.bubble_win, bg=TRANSPARENT,
                                           highlightthickness=0, bd=0)
            self.bubble_canvas.pack()

        cv = self.bubble_canvas
        cv.delete("all")
        cv.configure(width=bw, height=bh)
        # 圆角底
        r = 11
        cv.create_polygon([r, 1, bw - r, 1, bw - 1, r, bw - 1, bh - 9,
                           bw - r, bh - 9, r, bh - 9, 1, bh - 9, 1, r],
                          fill=C["card"], outline=C["card_line"], width=2, smooth=True)
        # 小尾巴
        cx = bw // 2
        cv.create_polygon(cx - 7, bh - 10, cx + 7, bh - 10, cx, bh - 1,
                          fill=C["card"], outline=C["card_line"], width=2)
        cv.create_line(cx - 6, bh - 11, cx + 6, bh - 11, fill=C["card"], width=3)
        # 文字
        ty = pad - 2
        for line in lines:
            cv.create_text(pad, ty, text=line, anchor="nw", fill=C["text"],
                           font=(UI_FONT, 10))
            ty += line_h

        l, t, r2, b = self.work
        bx = self.x + self.win_w // 2 - bw // 2
        by = self.y + 26 - bh
        bx = max(l + 4, min(bx, r2 - bw - 4))
        if by < t + 4:
            by = self.y + 250
        self.bubble_win.geometry("%dx%d+%d+%d" % (bw, bh, bx, by))
        self.bubble_win.deiconify()
        self.bubble_win.lift()
        self.bubble_hide_at = time.time() + duration
        self.root.after(int(duration * 1000) + 30, self._hide_bubble)

    def _hide_bubble(self):
        if self.bubble_win is not None and time.time() >= self.bubble_hide_at - 0.05:
            try:
                self.bubble_win.withdraw()
            except Exception:
                pass

    # ========================================================
    # 10. 聊天（DeepSeek API）
    # ========================================================
    def open_chat(self):
        """点她一下弹出输入框"""
        if self.bubble_win is not None:
            try:
                self.bubble_win.withdraw()
            except Exception:
                pass
        if self.chat_win is not None:
            try:
                self.chat_win.lift()
                self.entry.focus_force()
                return
            except Exception:
                self.chat_win = None

        w, h = 280, 40
        x = self.x + self.win_w // 2 - w // 2
        y = self.y - h - 6
        if y < 10:
            y = self.y + self.win_h + 6
        x = max(6, min(x, self.work[2] - w - 6))

        self.chat_win = tk.Toplevel(self.root)
        self.chat_win.overrideredirect(True)
        self.chat_win.attributes("-topmost", True)
        self.chat_win.configure(bg=C["card_line"])
        frame = tk.Frame(self.chat_win, bg=C["card_line"], padx=3, pady=3)
        frame.pack(fill="both", expand=True)
        self.entry = tk.Entry(frame, font=(UI_FONT, 11), bd=0, bg=C["card"], fg=C["text"],
                              relief="flat", insertbackground=C["text"])
        self.entry.pack(fill="both", expand=True, ipady=5, padx=6)
        self.entry.bind("<Return>", self._send_chat)
        self.chat_win.bind("<Escape>", lambda e: self._close_chat())
        self.chat_win.geometry("%dx%d+%d+%d" % (w, h, x, y))
        self.chat_win.lift()
        self.entry.focus_force()
        self.say("想和我说什么呀？", 2.5)

    def _close_chat(self):
        try:
            self.chat_win.destroy()
        except Exception:
            pass
        self.chat_win = None

    def _send_chat(self, event=None):
        if self.entry is None:
            return
        text = self.entry.get().strip()
        self._close_chat()
        if not text:
            return
        key = load_api_key()
        if not key:
            self.say(LINES["no_key"], 6)
            self._local_reply(text)
            return
        if self.waiting_reply:
            return
        self.waiting_reply = True
        self.say("唔…我想想。", 6)
        threading.Thread(target=self._ask_deepseek, args=(text, key), daemon=True).start()

    def _ask_deepseek(self, text, key):
        """后台线程请求 DeepSeek，结果放进队列"""
        try:
            messages = [{"role": "system",
                         "content": PERSONA + "\n当前状态：饱食度%d，精力%d，心情%d。"
                                    % (self.fullness, self.energy, self.mood)}]
            messages += self.history[-4:]
            messages.append({"role": "user", "content": text})
            payload = json.dumps({
                "model": "deepseek-chat",
                "messages": messages,
                "temperature": 1.15,
                "max_tokens": 160,
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.deepseek.com/chat/completions",
                data=payload,
                headers={"Content-Type": "application/json",
                         "Authorization": "Bearer " + key},
                method="POST")
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            reply = data["choices"][0]["message"]["content"].strip()
            reply = " ".join(reply.split())[:80]
            self.history.append({"role": "user", "content": text})
            self.history.append({"role": "assistant", "content": reply})
            self.reply_queue.put(("ok", reply))
        except urllib.error.HTTPError as e:
            msg = "Key 好像不对哦" if e.code == 401 else "HTTP %d" % e.code
            self.reply_queue.put(("err", msg))
        except Exception as e:
            self.reply_queue.put(("err", str(e)[:40]))

    def _local_reply(self, text):
        """没 Key / 没网时的本地兜底"""
        for keys, answers in CHAT_RULES:
            if any(k in text for k in keys):
                self.say(random.choice(answers), 4)
                return
        self.say(random.choice(["唔…这个我还不太懂。", "嗯嗯，我在听。", "诶嘿，被你问住了。"]), 3.5)

    def _poll_reply(self):
        try:
            kind, msg = self.reply_queue.get_nowait()
        except queue.Empty:
            return
        self.waiting_reply = False
        if kind == "ok":
            self.say(msg, 5.5)
            self.mood = clamp(self.mood + 3)
        else:
            self.say(LINES["net_err"] + "\n(" + msg + ")", 5)
            self.mood = clamp(self.mood - 1)

    # ========================================================
    # 11. 主循环
    # ========================================================
    def _tick(self):
        try:
            now = time.perf_counter()
            dt = min(0.2, now - self.last_tick)
            self.last_tick = now
            self.t = now - self.t0

            # 数值随时间下降：饱食 -1.2/分，精力 -0.8/分，心情 -0.5/分
            self.fullness = clamp(self.fullness - dt * (1.2 / 60.0))
            self.energy = clamp(self.energy - dt * (0.8 / 60.0))
            self.mood = clamp(self.mood - dt * (0.5 / 60.0))

            # 临时动作结束
            if self.action and self.t >= self.action_until:
                self.action = ""
                self._apply_state(force=True)

            self._apply_state()
            self._refresh_bars()

            # 呼吸：贴图上下浮动
            bob = int(round(1.6 * (0.5 + 0.5 * math.sin(self.t * 1.7))))
            if self.sprite_item is not None and bob != self.bob:
                self.canvas.move(self.sprite_item, 0, bob - self.bob)
                self.bob = bob

            self._animate_fx()
            self._poll_reply()
        except Exception:
            self._on_error(*sys.exc_info())
        self.root.after(40, self._tick)

    def _animate_fx(self):
        # 爱心往上飘
        alive = []
        for item, born, speed in self.hearts:
            if time.time() - born > 1.5:
                self.canvas.delete(item)
                continue
            self.canvas.move(item, 0, -speed / 25.0)
            alive.append([item, born, speed])
        self.hearts = alive

        # 困了冒 z
        if self._decide_state() == SLEEPY and random.random() < 0.04:
            z = self.canvas.create_text(SPRITE_CX + 70, 130, text="z", fill="#8FA9D8",
                                        font=(UI_FONT, random.randint(10, 16)), tags=("fx",))
            self.zzz.append([z, time.time()])
        alive = []
        for z, born in self.zzz:
            if time.time() - born > 2.0:
                self.canvas.delete(z)
                continue
            self.canvas.move(z, 0.15, -0.9)
            alive.append([z, born])
        self.zzz = alive

    def run(self):
        self.root.mainloop()


# ============================================================
# 12. 入口
# ============================================================
def main():
    app = PhoebePet()
    app.run()


if __name__ == "__main__":
    main()
