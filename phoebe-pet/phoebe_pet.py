# -*- coding: utf-8 -*-
"""
============================================================
 菲比 · 桌面电子宠物（Canvas 绘制 + DeepSeek 聊天版）
============================================================

功能一览
--------
1. 无边框、置顶、透明背景的桌面宠物窗口，默认蹲在屏幕右下角，可用鼠标拖动。
2. 四种状态（开心 / 饿了 / 犯困 / 生气），根据「饱食度 / 精力 / 心情」自动切换表情。
3. 点击她可以打开聊天框，接入 DeepSeek API，保持软萌又古灵精怪的人设。
4. 三个数值随时间缓慢下降：饱食度、精力、心情。
5. 三个按钮：投喂、哄睡觉、摸头。
6. 整个形象完全用 tkinter.Canvas 的图元（多边形、圆、线、文字）画出来，不用任何图片素材。

运行方法
--------
* PyCharm：直接右键本文件 → Run 'phoebe_pet'
* 命令行：python phoebe_pet.py
* 聊天需要 API Key：把 Key 写进同目录的 deepseek_key.txt（或设置环境变量 DEEPSEEK_API_KEY）。
  没有 Key 也能玩，聊天会退回本地台词。

小提示
------
窗口透明用的是 Windows 的「颜色键」方案：把纯黑 #000000 当透明色。
所以画布背景是纯黑，而角色身上不能出现纯黑（描边用的是深紫黑 #2B2333）。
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
# 0. 基础配置
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "pet_data.json")      # 数值存档
KEY_FILE = os.path.join(BASE_DIR, "deepseek_key.txt")    # API Key 文件

S = 0.85                 # 整体缩放（1.0 = 原始尺寸；想更小就调小）
CW, CH = 360, 460        # 逻辑画布尺寸（下面所有坐标都基于这个尺寸）

TRANSPARENT = "#000000"  # 颜色键：纯黑 = 透明
UI_FONT = "Microsoft YaHei UI"

# 调色板（注意：不要用纯黑，否则会被当透明抠掉）
C = {
    "ink": "#2B2333",        # 描边
    "ink2": "#5B4E68",       # 次要线条
    "skin": "#FFF1E3",       # 皮肤
    "skin_sh": "#F6D9C6",    # 皮肤阴影
    "hair": "#F6E7BC",       # 头发（奶油金）
    "hair_sh": "#E6D098",    # 头发阴影
    "hair_hi": "#FFF6D8",    # 头发高光
    "white": "#FFFFFF",
    "white_sh": "#E8E4F0",
    "hat": "#FEFEFF",
    "hat_sh": "#E3E0EC",
    "black": "#33313D",      # 衣服的黑色
    "black2": "#454250",
    "blue": "#8FD0EF",       # 领结蓝
    "blue_d": "#5FB0D8",
    "purple": "#8E6BB5",     # 眼睛紫
    "purple_l": "#C6ABE2",
    "purple_d": "#4B3468",
    "blush": "#FFB3C4",
    "gold": "#F2CE7E",
    "red": "#F2768B",
    "pink": "#FFC2D4",
    "sky": "#BFDDF7",
    "sand": "#FFE3B0",
    "bar_bg": "#E9E4F2",
}

# 四个状态常量
STATE_HAPPY = "happy"
STATE_HUNGRY = "hungry"
STATE_SLEEPY = "sleepy"
STATE_ANGRY = "angry"


# ============================================================
# 1. 文案：人设与台词
# ============================================================
# 交给 DeepSeek 的系统提示词，决定她说话的性格
PERSONA = (
    "你叫菲比，是住在用户电脑桌面上的小小修女，外表是戴白色宽檐帽、"
    "奶油色长发、紫色大眼睛、穿黑白修女服的小女孩。"
    "你的性格软萌、古灵精怪：会撒娇、有点小骄傲、偶尔毒舌但很关心主人。"
    "说话要求：口语化、简短，1~2 句，不超过 40 个字；可以偶尔用「唔…」「诶嘿」「哼唧」这类语气词，"
    "偶尔加一个颜文字；不要自称 AI 或语言模型，不要长篇大论，不要使用列表。"
    "如果主人很久没动，可以提醒他喝水、伸懒腰、早点睡。"
)

# 本地台词（没联网 / 没 Key 时使用）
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
        "你不睡，我也要睡了哦。",
    ],
    "angry": [
        "哼！不理你了。",
        "你是不是把我忘了…",
        "再这样我可要生气了！",
    ],
    "pat": [
        "唔…好舒服，再来一下。",
        "诶嘿，被你摸到啦～",
        "讨厌…头发会乱的。",
        "再来再来！",
    ],
    "pat_angry": [
        "别碰我！正在生气呢。",
        "摸头也没用！…唔，再来一下。",
    ],
    "feed": [
        "哇！是给我的吗？谢谢～",
        "唔唔…好好吃！",
        "吃饱了才有力气陪你。",
    ],
    "sleep": [
        "那我睡啦…晚安。",
        "呼…你别太晚哦。",
    ],
    "no_key": "唔…你还没给我装「嘴」呢。\n把 DeepSeek 的 Key 填到 deepseek_key.txt，我就能聊天啦～",
    "net_err": "唔…我的脑袋卡住了，等会儿再聊好吗？",
}

# 本地闲聊兜底：命中关键词就用本地回复
CHAT_RULES = [
    (("你好", "嗨", "hi", "hello", "在吗"), ["在的在的～", "你好呀，今天过得怎么样？"]),
    (("名字", "你叫什么", "谁"), ["我是菲比，你桌面上的小修女！"]),
    (("喜欢你", "爱你", "贴贴", "抱抱"), ["唔…我也喜欢你，只、只喜欢一点点哦。"]),
    (("吃", "饿", "饭"), ["那你去吃饭！我…我也有点饿。"]),
    (("晚安", "睡觉"), ["晚安，做个好梦～"]),
    (("累", "好烦", "难过", "压力"), ["辛苦啦…靠一下也没关系的。"]),
    (("漂亮", "可爱", "好看"), ["诶嘿，被你发现了。"]),
    (("谢谢", "感谢"), ["不用谢，记得对我好一点就行。"]),
]


# ============================================================
# 2. 系统小工具
# ============================================================
def enable_dpi_awareness():
    """让窗口在高分屏上不被系统拉伸，避免发虚"""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def work_area():
    """返回任务栏之外的工作区 (left, top, right, bottom)，单位是物理像素"""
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
    """依次从 环境变量 → deepseek_key.txt 读取 API Key"""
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
    """把数值夹在 0~100 之间"""
    return max(lo, min(hi, v))


# ============================================================
# 3. 主体：菲比
# ============================================================
class PhoebePet:
    """桌面宠物本体：窗口 + 画布 + 数值 + 交互 + 动画"""

    # --------------------------------------------------------
    # 3.1 初始化
    # --------------------------------------------------------
    def __init__(self):
        enable_dpi_awareness()
        self.work = work_area()

        # ---- 数值（可从存档恢复） ----
        data = self._load_data()
        self.fullness = float(data.get("fullness", 78))   # 饱食度
        self.energy = float(data.get("energy", 82))       # 精力
        self.mood = float(data.get("mood", 76))           # 心情
        self.pats = int(data.get("pats", 0))
        self.feeds = int(data.get("feeds", 0))
        self.born = float(data.get("born", time.time()))
        self.history = list(data.get("history", []))      # 聊天上下文（最多 6 条）

        # ---- 状态机 ----
        self.state = STATE_HAPPY
        self.action = ""              # 临时动作："" / "eat" / "pat" / "sleep"
        self.action_until = 0.0       # 动作结束时刻（相对 self.t）
        self.pat_streak = 0           # 连续摸头次数
        self.pat_streak_t = 0.0

        # ---- 窗口 ----
        self.root = tk.Tk()
        self.root.title("菲比")
        self.root.overrideredirect(True)                   # 无边框
        self.root.attributes("-topmost", True)             # 永远置顶
        self.root.attributes("-transparentcolor", TRANSPARENT)
        self.root.configure(bg=TRANSPARENT)
        self.root.report_callback_exception = self._on_error

        self.win_w, self.win_h = int(CW * S), int(CH * S)
        self.x, self.y = self._corner_pos()

        self.canvas = tk.Canvas(self.root, width=self.win_w, height=self.win_h,
                                bg=TRANSPARENT, highlightthickness=0, bd=0)
        self.canvas.pack()

        # ---- 动画状态 ----
        self.t0 = time.perf_counter()
        self.t = 0.0
        self.last_tick = self.t0
        self.bob = 0
        self.next_blink = 2.0
        self.look = (0, 0)
        self.hearts = []              # 飘心
        self.zzz = []                 # 睡觉的 z
        self.bubble_win = None
        self.bubble_canvas = None
        self.bubble_hide_at = 0.0
        self.chat_win = None
        self.entry = None
        self.reply_queue = queue.Queue()
        self.waiting_reply = False
        self.drag = False

        # ---- 画出整个画面 ----
        self._build_scene()
        self._apply_expression(force=True)
        self._refresh_bars()
        self._place_window()

        # ---- 事件 ----
        self._bind_events()

        # ---- 主循环 ----
        self.root.after(50, self._tick)
        self.root.after(800, lambda: self.say("嗨，我是菲比～点我聊天，或者按下面的按钮！", 5))

    # --------------------------------------------------------
    # 3.2 存档
    # --------------------------------------------------------
    def _load_data(self):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            return {}
        # 关闭程序期间也在慢慢消耗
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
        """把回调里的异常写进日志，免得程序无声无息地挂掉"""
        import traceback
        try:
            with open(os.path.join(BASE_DIR, "error.log"), "a", encoding="utf-8") as f:
                f.write(time.strftime("\n== %Y-%m-%d %H:%M:%S ==\n"))
                traceback.print_exception(*exc, file=f)
        except Exception:
            pass

    # --------------------------------------------------------
    # 3.3 窗口位置
    # --------------------------------------------------------
    def _corner_pos(self):
        """默认蹲在屏幕右下角"""
        l, t, r, b = self.work
        return r - self.win_w - int(40 * S), b - self.win_h

    def _place_window(self):
        self.root.geometry("%dx%d+%d+%d" % (self.win_w, self.win_h, self.x, self.y))

    # ========================================================
    # 4. 用 Canvas 画菲比
    # ========================================================
    # ---- 4.1 绘图小工具（坐标自动乘 S） ----
    def _poly(self, pts, fill, outline=None, width=3, smooth=True, tags=(), state="normal"):
        """画多边形；pts 是逻辑坐标 [(x,y), ...]"""
        flat = []
        for px, py in pts:
            flat.extend((px * S, py * S))
        return self.canvas.create_polygon(
            flat, fill=fill, outline=outline or "", width=width * S,
            smooth=smooth, splinesteps=24, tags=("char",) + tuple(tags), state=state)

    def _oval(self, x0, y0, x1, y1, fill, outline=None, width=2, tags=(), state="normal"):
        """画椭圆 / 圆"""
        return self.canvas.create_oval(
            x0 * S, y0 * S, x1 * S, y1 * S, fill=fill, outline=outline or "",
            width=width * S, tags=("char",) + tuple(tags), state=state)

    def _line(self, pts, fill, width=3, smooth=True, tags=(), state="normal"):
        """画折线 / 平滑曲线"""
        flat = []
        for px, py in pts:
            flat.extend((px * S, py * S))
        return self.canvas.create_line(
            flat, fill=fill, width=width * S, smooth=smooth, splinesteps=24,
            capstyle="round", joinstyle="round",
            tags=("char",) + tuple(tags), state=state)

    def _text(self, x, y, s, size, fill, anchor="center", tags=(), state="normal"):
        """写字"""
        return self.canvas.create_text(
            x * S, y * S, text=s, fill=fill, anchor=anchor,
            font=(UI_FONT, max(6, int(size * S))),
            tags=("char",) + tuple(tags), state=state)

    def _ui_poly(self, pts, fill, tags=()):
        """画 UI 用的多边形（不参与呼吸动画，所以画完就把 char 标签去掉）"""
        item = self._poly(pts, fill, None, 0, True, tags)
        self.canvas.dtag(item, "char")
        return item

    def _ui_text(self, x, y, s, size, fill, anchor="center", tags=()):
        item = self._text(x, y, s, size, fill, anchor, tags)
        self.canvas.dtag(item, "char")
        return item

    # ---- 4.2 组装整个画面 ----
    def _build_scene(self):
        self._draw_hair_back()      # 1. 后面的长发
        self._draw_legs()           # 2. 腿和鞋
        self._draw_dress()          # 3. 裙子
        self._draw_bodice()         # 4. 上身、领结、袖子
        self._draw_head()           # 5. 脸
        self._draw_eyes_all()       # 6. 五套眼睛（默认只显示睁眼）
        self._draw_mouth_all()      # 7. 几套嘴型
        self._draw_blush()          # 8. 腮红
        self._draw_bangs()          # 9. 刘海
        self._draw_hat()            # 10. 帽子
        self._draw_fx()             # 11. 特效
        self._draw_ui()             # 12. 三个按钮 + 三条数值条

    # ---- 4.3 后面的长发 ----
    def _draw_hair_back(self):
        """一头软软的奶油色长卷发，铺在身体后面"""
        pts = [(130, 148), (108, 172), (100, 216), (96, 258), (94, 292), (104, 308),
               (118, 302), (121, 268), (127, 232), (131, 200),
               (180, 214),
               (229, 200), (233, 232), (239, 268), (242, 302), (256, 308),
               (266, 292), (264, 258), (260, 216), (252, 172), (230, 148)]
        self._poly(pts, C["hair_sh"], C["ink"], 2.5, True, tags=("hair",))
        # 左右两缕更亮的长发（卷卷的）
        self._poly([(134, 156), (116, 190), (108, 232), (104, 266), (108, 294),
                    (120, 298), (125, 264), (129, 226), (135, 192)],
                   C["hair"], C["ink"], 2.5, True, tags=("hair",))
        self._poly([(226, 156), (244, 190), (252, 232), (256, 266), (252, 294),
                    (240, 298), (235, 264), (231, 226), (225, 192)],
                   C["hair"], C["ink"], 2.5, True, tags=("hair",))
        # 发丝高光
        self._line([(122, 200), (114, 240), (112, 276)], C["hair_hi"], 3, True, ("hair",))
        self._line([(238, 200), (246, 240), (248, 276)], C["hair_hi"], 3, True, ("hair",))

    # ---- 4.4 腿和鞋 ----
    def _draw_legs(self):
        # 白色长袜（两条，中间留缝）
        self._poly([(158, 316), (176, 316), (176, 356), (158, 356)],
                   C["white"], C["ink"], 2.4, False, tags=("legs",))
        self._poly([(184, 316), (202, 316), (202, 356), (184, 356)],
                   C["white"], C["ink"], 2.4, False, tags=("legs",))
        # 黑色圆头小皮鞋（中间留缝）
        self._poly([(144, 350), (174, 350), (176, 362), (172, 371), (148, 371), (142, 362)],
                   C["black"], C["ink"], 2.4, True, tags=("legs",))
        self._poly([(186, 350), (216, 350), (218, 362), (214, 371), (190, 371), (184, 362)],
                   C["black"], C["ink"], 2.4, True, tags=("legs",))
        # 鞋上的金色小搭扣
        self._line([(150, 358), (170, 358)], C["gold"], 2.2, False, ("legs",))
        self._line([(190, 358), (210, 358)], C["gold"], 2.2, False, ("legs",))

    # ---- 4.5 裙子 ----
    def _draw_dress(self):
        """白色围裙式长裙，下摆是波浪边"""
        pts = [(148, 278), (212, 278), (220, 298), (228, 316), (238, 330),
               (226, 335), (212, 330), (198, 336), (184, 330), (170, 336),
               (156, 330), (142, 336), (130, 330), (140, 316), (150, 298)]
        self._poly(pts, C["white"], C["ink"], 2.6, True, tags=("dress",))
        # 裙褶
        for x0, x1 in ((156, 148), (172, 168), (192, 196), (206, 210)):
            self._line([(x0, 296), (x1, 330)], C["white_sh"], 2.2, True, ("dress",))
        # 腰间的浅蓝缎带
        self._poly([(148, 274), (212, 274), (212, 286), (148, 286)],
                   C["blue"], C["ink"], 2, False, tags=("dress",))
        # 缎带结
        self._poly([(164, 272), (176, 266), (178, 280), (166, 284)],
                   C["blue_d"], C["ink"], 1.8, True, tags=("dress",))

    # ---- 4.6 上身 ----
    def _draw_bodice(self):
        # 脖子
        self._poly([(170, 214), (190, 214), (190, 238), (170, 238)],
                   C["skin"], C["ink"], 2.2, False, tags=("body",))
        # 黑色上衣（收腰一点更好看）
        self._poly([(146, 232), (214, 232), (210, 260), (206, 284), (154, 284), (150, 260)],
                   C["black"], C["ink"], 2.6, True, tags=("body",))
        # 胸前的大白十字
        self._poly([(176, 246), (184, 246), (184, 278), (176, 278)],
                   C["white"], None, 0, False, tags=("body",))
        self._poly([(164, 256), (196, 256), (196, 266), (164, 266)],
                   C["white"], None, 0, False, tags=("body",))
        # 白色圆领
        self._poly([(164, 226), (196, 226), (194, 238), (180, 246), (166, 238)],
                   C["white"], C["ink"], 2.2, True, tags=("body",))
        # 浅蓝领带
        self._poly([(174, 234), (186, 234), (188, 262), (180, 270), (172, 262)],
                   C["blue"], C["ink"], 2, True, tags=("body",))
        self._line([(178, 240), (182, 240), (181, 258)], C["white"], 2, False, ("body",))
        # 黑色长袖（左右各一条，稍微外移，和身体分开）
        self._poly([(144, 236), (132, 258), (128, 292), (126, 306), (144, 308),
                    (148, 292), (152, 262)],
                   C["black2"], C["ink"], 2.5, True, tags=("body",))
        self._poly([(216, 236), (228, 258), (232, 292), (234, 306), (216, 308),
                    (212, 292), (208, 262)],
                   C["black2"], C["ink"], 2.5, True, tags=("body",))
        # 白色袖口
        self._poly([(125, 303), (145, 305), (145, 316), (125, 314)],
                   C["white"], C["ink"], 2.2, True, tags=("body",))
        self._poly([(215, 305), (235, 303), (235, 314), (215, 316)],
                   C["white"], C["ink"], 2.2, True, tags=("body",))
        # 小手
        self._oval(126, 312, 144, 328, C["skin"], C["ink"], 2.2, ("body",))
        self._oval(216, 312, 234, 328, C["skin"], C["ink"], 2.2, ("body",))

    # ---- 4.7 脸 ----
    def _draw_head(self):
        # 耳朵
        self._oval(118, 172, 132, 194, C["skin"], C["ink"], 2.2, ("head",))
        self._oval(228, 172, 242, 194, C["skin"], C["ink"], 2.2, ("head",))
        # 圆嘟嘟的脸
        self._poly([(180, 114), (216, 122), (234, 148), (237, 180), (230, 208),
                    (210, 232), (192, 241), (168, 241), (150, 232), (130, 208),
                    (123, 180), (126, 148), (144, 122)],
                   C["skin"], C["ink"], 2.8, True, tags=("head",))
        # 下巴阴影（很淡）
        self._oval(160, 214, 200, 240, C["skin_sh"], None, 0, ("head",))

    # ---- 4.8 眼睛（五套，切换显示） ----
    def _eye_open(self, cx, cy, tag):
        """一只睁开的大眼睛（紫色），虹膜那几块单独打 iris 标签，方便眼珠跟着鼠标转"""
        w, h = 44, 49
        # 眼白（不描边，靠上眼线定轮廓，才不会像戴眼镜）
        self._oval(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, C["white"], None, 0,
                   (tag,))
        # 虹膜：外深 → 中紫 → 下浅
        self._oval(cx - 16, cy - 18.5, cx + 16, cy + 19.5, C["purple_d"], None, 0,
                   (tag, "iris"))
        self._oval(cx - 15, cy - 14, cx + 15, cy + 18, C["purple"], None, 0,
                   (tag, "iris"))
        self._oval(cx - 12, cy + 3, cx + 12, cy + 17, C["purple_l"], None, 0,
                   (tag, "iris"))
        # 瞳孔
        self._oval(cx - 6, cy - 8, cx + 6, cy + 5.5, "#2A1F3D", None, 0, (tag, "iris"))
        # 高光
        self._oval(cx - 11.5, cy - 14, cx - 3, cy - 5.5, "#FFFFFF", None, 0, (tag, "iris"))
        self._oval(cx + 4.5, cy + 5, cx + 10, cy + 10.5, "#FFFFFF", None, 0, (tag, "iris"))
        # 上眼线：只画上面一条粗线，制造睫毛感
        self._line([(cx - w / 2 - 1, cy - 2), (cx - w / 2 + 3, cy - h / 2 + 1),
                    (cx + 2, cy - h / 2 - 1.5), (cx + w / 2 + 1, cy - 6)],
                   C["ink"], 5, True, (tag,))
        # 外眼角上翘
        self._line([(cx + w / 2 - 2, cy - 9), (cx + w / 2 + 7, cy - 17)],
                   C["ink"], 3.2, True, (tag,))
        # 下睫毛（细细一条）
        self._line([(cx - w / 2 + 4, cy + h / 2 - 4), (cx, cy + h / 2 + 1),
                    (cx + w / 2 - 4, cy + h / 2 - 5)],
                   C["ink2"], 1.6, True, (tag,))

    def _draw_eyes_all(self):
        # --- 睁眼（默认显示）---
        self._eye_open(156, 188, "eyes_open")
        self._eye_open(204, 188, "eyes_open")
        # --- 眨眼 ---
        self._line([(136, 190), (156, 196), (176, 190)], C["ink"], 4, True,
                   ("eyes_blink",), state="hidden")
        self._line([(184, 190), (204, 196), (224, 190)], C["ink"], 4, True,
                   ("eyes_blink",), state="hidden")
        # --- 开心 ^ ^ ---
        self._line([(136, 196), (156, 176), (176, 196)], C["ink"], 5, True,
                   ("eyes_happy",), state="hidden")
        self._line([(184, 196), (204, 176), (224, 196)], C["ink"], 5, True,
                   ("eyes_happy",), state="hidden")
        # --- 犯困（半闭）---
        for cx in (156, 204):
            self._line([(cx - 20, 188), (cx, 196), (cx + 20, 188)], C["ink"], 4, True,
                       ("eyes_sleep",), state="hidden")
            self._line([(cx - 18, 178), (cx, 186), (cx + 18, 178)], C["ink2"], 2.2, True,
                       ("eyes_sleep",), state="hidden")
        # --- 饿（软软的、可怜巴巴的大眼睛 + 波浪嘴 + 汗滴）---
        for cx in (156, 204):
            self._oval(cx - 16, 168, cx + 16, 206, C["white"], None, 0,
                       ("eyes_hungry",), state="hidden")
            self._oval(cx - 13, 174, cx + 13, 202, C["purple"], None, 0,
                       ("eyes_hungry",), state="hidden")
            self._oval(cx - 13, 185, cx + 13, 202, C["purple_l"], None, 0,
                       ("eyes_hungry",), state="hidden")
            self._oval(cx - 5, 182, cx + 5, 198, "#2A1F3D", None, 0,
                       ("eyes_hungry",), state="hidden")
            self._oval(cx - 11, 176, cx - 3, 184, "#FFFFFF", None, 0,
                       ("eyes_hungry",), state="hidden")
            self._oval(cx + 3, 190, cx + 8, 195, "#FFFFFF", None, 0,
                       ("eyes_hungry",), state="hidden")
            # 只压住最上面一点眼皮（不描边，才不会看成眉毛）
            self._poly([(cx - 18, 163), (cx + 18, 163), (cx + 18, 175),
                        (cx, 179), (cx - 18, 175)],
                       C["skin"], None, 0, True, ("eyes_hungry",), state="hidden")
            self._line([(cx - 15, 174), (cx, 178), (cx + 15, 174)], C["ink2"], 1.8,
                       True, ("eyes_hungry",), state="hidden")
            self._line([(cx - 13, 204), (cx, 207), (cx + 13, 204)], C["ink2"], 1.4,
                       True, ("eyes_hungry",), state="hidden")
        # --- 生气（半睁 + 竖眉）---
        for cx in (156, 204):
            self._oval(cx - 18, 180, cx + 18, 206, C["white"], C["ink"], 2.2,
                       ("eyes_angry",), state="hidden")
            self._oval(cx - 10, 186, cx + 10, 204, C["purple"], None, 0,
                       ("eyes_angry",), state="hidden")
            self._oval(cx - 4, 190, cx + 4, 200, "#2A1F3D", None, 0,
                       ("eyes_angry",), state="hidden")
            self._poly([(cx - 20, 172), (cx + 20, 180), (cx + 20, 186), (cx - 20, 178)],
                       C["skin"], C["ink"], 2.2, False, ("eyes_angry",), state="hidden")
            # 生气的斜眉
            if cx < 180:
                self._line([(cx - 20, 172), (cx + 14, 162)], C["ink"], 4, False,
                           ("brow_angry",), state="hidden")
            else:
                self._line([(cx - 14, 162), (cx + 20, 172)], C["ink"], 4, False,
                           ("brow_angry",), state="hidden")

    # ---- 4.9 嘴（五套） ----
    def _draw_mouth_all(self):
        # 微笑（默认）
        self._line([(171, 212), (180, 219), (189, 212)], C["ink"], 3, True,
                   ("mouth_smile",))
        # 张嘴笑
        self._poly([(167, 208), (193, 208), (187, 224), (180, 228), (173, 224)],
                   "#B8536B", C["ink"], 2.2, True, ("mouth_open",), state="hidden")
        self._poly([(173, 217), (187, 217), (183, 223), (177, 223)],
                   "#FF9DAE", None, 0, True, ("mouth_open",), state="hidden")
        # 波浪嘴（饿）
        self._line([(167, 214), (174, 208), (180, 214), (186, 208), (193, 214)],
                   C["ink"], 2.8, True, ("mouth_wave",), state="hidden")
        # 一字嘴（生气）
        self._line([(169, 214), (191, 214)], C["ink"], 3, False,
                   ("mouth_flat",), state="hidden")
        # 小圆嘴（睡觉）
        self._oval(176, 210, 184, 219, "#C86B80", C["ink"], 2, ("mouth_small",),
                   state="hidden")
        # 吃东西的嘴
        self._oval(171, 208, 189, 223, "#B8536B", C["ink"], 2.2, ("mouth_eat",),
                   state="hidden")

    # ---- 4.10 腮红 ----
    def _draw_blush(self):
        self._oval(132, 200, 152, 214, C["blush"], None, 0, ("blush",))
        self._oval(208, 200, 228, 214, C["blush"], None, 0, ("blush",))

    # ---- 4.11 刘海 ----
    def _draw_bangs(self):
        """柔和的齐刘海，波浪边不遮眼睛"""
        pts = [(126, 122), (130, 152), (143, 157), (153, 148), (163, 159),
               (173, 149), (180, 161), (189, 149), (199, 159), (209, 148),
               (219, 157), (231, 152), (234, 122), (210, 114), (180, 112),
               (150, 114)]
        self._poly(pts, C["hair"], C["ink"], 2.6, True, tags=("hair",))
        # 刘海高光
        self._line([(146, 132), (166, 124), (188, 128)], C["hair_hi"], 4, True, ("hair",))

    # ---- 4.12 帽子 ----
    def _draw_hat(self):
        # 宽帽檐（小小的荷叶边，更可爱）
        brim = [(78, 116), (96, 104), (122, 96), (150, 92), (180, 91), (210, 92),
                (238, 96), (264, 104), (282, 116),
                (268, 130), (242, 138), (212, 144), (180, 146),
                (148, 144), (118, 138), (92, 130)]
        self._poly(brim, C["hat"], C["ink"], 3, True, tags=("hat",))
        # 帽檐下的阴影
        self._poly([(84, 128), (140, 146), (180, 152), (220, 146), (276, 128),
                    (286, 130), (220, 152), (180, 158), (140, 152), (74, 130)],
                   C["hat_sh"], None, 0, True, tags=("hat",))
        # 帽冠
        self._poly([(112, 96), (116, 62), (134, 44), (180, 36), (226, 44),
                    (244, 62), (248, 96)], C["hat"], C["ink"], 3, True, tags=("hat",))
        # 帽冠上的折痕
        self._line([(148, 50), (144, 94)], C["hat_sh"], 2.5, True, ("hat",))
        self._line([(212, 50), (216, 94)], C["hat_sh"], 2.5, True, ("hat",))
        # 帽带
        self._poly([(114, 88), (246, 88), (248, 102), (112, 102)],
                   C["black"], C["ink"], 2.2, False, tags=("hat",))
        # 帽带上的蝴蝶结
        self._poly([(116, 88), (94, 78), (96, 100), (118, 96)],
                   C["black"], C["ink"], 2.2, True, tags=("hat",))
        self._poly([(118, 90), (138, 80), (140, 100), (120, 96)],
                   C["black2"], C["ink"], 2.2, True, tags=("hat",))
        self._oval(116, 89, 126, 99, C["black2"], C["ink"], 2, ("hat",))
        # 右侧的小花
        for i in range(5):
            ang = math.radians(i * 72)
            dx, dy = math.cos(ang) * 7, math.sin(ang) * 7
            self._oval(252 + dx - 5, 80 + dy - 5, 252 + dx + 5, 80 + dy + 5,
                       C["sky"], C["ink"], 1.6, ("hat",))
        self._oval(249, 77, 255, 83, C["gold"], C["ink"], 1.6, ("hat",))

    # ---- 4.13 状态特效（默认隐藏） ----
    def _draw_fx(self):
        # 生气的井字
        x, y = 276, 122
        self._line([(x - 14, y - 6), (x - 2, y - 6)], C["red"], 3, False,
                   ("fx_angry",), state="hidden")
        self._line([(x - 14, y + 2), (x - 2, y + 2)], C["red"], 3, False,
                   ("fx_angry",), state="hidden")
        self._line([(x - 10, y - 10), (x - 10, y + 6)], C["red"], 3, False,
                   ("fx_angry",), state="hidden")
        self._line([(x - 6, y - 10), (x - 6, y + 6)], C["red"], 3, False,
                   ("fx_angry",), state="hidden")
        # 饿出来的汗滴
        self._poly([(250, 158), (258, 174), (250, 182), (242, 174)], C["sky"],
                   C["ink"], 2, True, ("fx_hungry",), state="hidden")

    # ---- 4.14 按钮和数值条 ----
    def _draw_ui(self):
        """三个按钮 + 三条数值条，画在角色脚下"""
        self.buttons = {}
        specs = [("feed", "投喂", C["pink"], 12),
                 ("sleep", "哄睡觉", C["sky"], 128),
                 ("pat", "摸头", C["sand"], 244)]
        for key, label, color, x0 in specs:
            tag = "btn_" + key
            self._pill(x0, 384, x0 + 104, 422, color, tag)
            self._pill(x0 + 7, 388, x0 + 97, 401, self._lighten(color), tag)
            self._ui_text(x0 + 52, 406, label, 12.5, "#40334F", "center", (tag,))
            self.canvas.tag_bind(tag, "<Button-1>", lambda e, k=key: self._on_button(k))
            self.buttons[key] = tag

        # 三条数值条
        self.bars = {}
        bar_specs = [("fullness", "饱食", C["pink"], 12),
                     ("energy", "精力", C["sky"], 128),
                     ("mood", "心情", C["sand"], 244)]
        for key, label, color, x0 in bar_specs:
            self._ui_text(x0 + 2, 434, label, 9.5, "#6B5C7C", "w")
            self.canvas.create_rectangle(x0 * S + 30 * S, 430 * S,
                                         (x0 + 104) * S, 438 * S,
                                         fill=C["bar_bg"], outline="", tags=("ui",))
            bar = self.canvas.create_rectangle(x0 * S + 30 * S, 430 * S,
                                               (x0 + 104) * S, 438 * S,
                                               fill=color, outline="", tags=("ui",))
            self.bars[key] = (bar, x0 + 30, x0 + 104)

    def _pill(self, x0, y0, x1, y1, fill, tag):
        """用平滑多边形画一个圆角胶囊形状"""
        r = (y1 - y0) / 2
        pts = [(x0 + r, y0), (x1 - r, y0), (x1 - r + r * 0.5, y0 + r * 0.2),
               (x1, y0 + r), (x1 - r + r * 0.5, y1 - r * 0.2), (x1 - r, y1),
               (x0 + r, y1), (x0 + r - r * 0.5, y1 - r * 0.2), (x0, y0 + r),
               (x0 + r - r * 0.5, y0 + r * 0.2)]
        return self._ui_poly(pts, fill, (tag,))

    @staticmethod
    def _lighten(hex_color, amount=0.5):
        """把颜色调亮，做按钮高光"""
        hex_color = hex_color.lstrip("#")
        r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
        r = int(r + (255 - r) * amount)
        g = int(g + (255 - g) * amount)
        b = int(b + (255 - b) * amount)
        return "#%02X%02X%02X" % (r, g, b)

    # ========================================================
    # 5. 状态与表情
    # ========================================================
    def _decide_state(self):
        """根据三条数值决定表情：谁最低就表现谁"""
        if self.action == "sleep":
            return STATE_SLEEPY
        if self.action in ("eat", "pat"):
            return STATE_HAPPY
        scores = [(self.fullness, STATE_HUNGRY),
                  (self.energy, STATE_SLEEPY),
                  (self.mood, STATE_ANGRY)]
        scores.sort(key=lambda x: x[0])
        low, st = scores[0]
        return st if low < 45 else STATE_HAPPY

    def _apply_expression(self, force=False):
        """把当前状态对应的图形显示出来，其它隐藏"""
        state = self._decide_state()
        if state == self.state and not force:
            return
        self.state = state

        all_parts = ("eyes_open", "eyes_blink", "eyes_happy", "eyes_sleep",
                     "eyes_hungry", "eyes_angry", "brow_angry", "brow_sad",
                     "mouth_smile", "mouth_open", "mouth_wave", "mouth_flat",
                     "mouth_small", "mouth_eat", "fx_angry", "fx_hungry")
        for tag in all_parts:
            self.canvas.itemconfigure(tag, state="hidden")

        if self.action == "sleep":
            self.canvas.itemconfigure("eyes_sleep", state="normal")
            self.canvas.itemconfigure("mouth_small", state="normal")
        elif self.action == "eat":
            self.canvas.itemconfigure("eyes_happy", state="normal")
            self.canvas.itemconfigure("mouth_eat", state="normal")
        elif self.action == "pat":
            self.canvas.itemconfigure("eyes_happy", state="normal")
            self.canvas.itemconfigure("mouth_open", state="normal")
        elif state == STATE_HAPPY:
            self.canvas.itemconfigure("eyes_open", state="normal")
            self.canvas.itemconfigure("mouth_smile", state="normal")
        elif state == STATE_HUNGRY:
            self.canvas.itemconfigure("eyes_hungry", state="normal")
            self.canvas.itemconfigure("brow_sad", state="normal")
            self.canvas.itemconfigure("mouth_wave", state="normal")
            self.canvas.itemconfigure("fx_hungry", state="normal")
        elif state == STATE_SLEEPY:
            self.canvas.itemconfigure("eyes_sleep", state="normal")
            self.canvas.itemconfigure("mouth_small", state="normal")
        elif state == STATE_ANGRY:
            self.canvas.itemconfigure("eyes_angry", state="normal")
            self.canvas.itemconfigure("brow_angry", state="normal")
            self.canvas.itemconfigure("mouth_flat", state="normal")
            self.canvas.itemconfigure("fx_angry", state="normal")

    def _refresh_bars(self):
        """刷新三条数值条"""
        for key, (item, x0, x1) in self.bars.items():
            v = clamp(getattr(self, key))
            right = x0 + (x1 - x0) * v / 100.0
            self.canvas.coords(item, (x0 + 30) * S, 430 * S,
                               max((x0 + 30) * S + 0.6, right * S), 438 * S)

    # ========================================================
    # 6. 鼠标事件
    # ========================================================
    def _bind_events(self):
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.canvas.bind("<MouseWheel>", self._on_wheel)
        self.canvas.bind("<Motion>", self._on_motion)
        self.root.bind("<Escape>", lambda e: self._quit())

    def _on_motion(self, e):
        if os.environ.get("PHOEBE_DEBUG"):
            last = getattr(self, "_last_motion_print", 0)
            if time.time() - last > 0.8:
                self._last_motion_print = time.time()
                print("motion", e.x, e.y, flush=True)

    def _on_press(self, e):
        # 先看看是不是点在按钮上（按钮自己处理，不参与拖拽）
        key = self._hit_button(e.x, e.y)
        if os.environ.get("PHOEBE_DEBUG"):
            print("press at", e.x, e.y, "btn=", key, flush=True)
        if key:
            self.drag = False
            self._on_button(key)
            return
        self.drag = True
        self._press_pt = (e.x_root, e.y_root)
        self._win_pt = (self.x, self.y)
        self._moved = False

    def _hit_button(self, x, y):
        """判断画布坐标 (x, y) 落在哪个按钮上，返回 'feed' / 'sleep' / 'pat' 或 None"""
        for item in self.canvas.find_overlapping(x - 1, y - 1, x + 1, y + 1):
            for tag in self.canvas.gettags(item):
                if tag.startswith("btn_"):
                    return tag[4:]
        return None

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

    def _on_release(self, e):
        if os.environ.get("PHOEBE_DEBUG"):
            print("release drag=%s moved=%s" % (self.drag, getattr(self, "_moved", None)),
                  flush=True)
        if not self.drag:
            return
        self.drag = False
        if self._moved:
            # 松手后贴一下边界，别把她丢出屏幕
            l, t, r, b = self.work
            self.x = max(l - self.win_w // 3, min(self.x, r - self.win_w // 2))
            self.y = max(t - self.win_h // 6, min(self.y, b - self.win_h // 2))
            self._place_window()
            self._save_data()
        else:
            # 单击（没拖动）→ 打开聊天框
            self.open_chat()

    def _on_right_click(self, e):
        m = tk.Menu(self.root, tearoff=0, font=(UI_FONT, 10),
                    bg="#FFF8FC", fg="#4A3E5C", activebackground="#FFE3EE",
                    activeforeground="#4A3E5C", bd=0)
        m.add_command(label="和她聊天…", command=self.open_chat)
        m.add_command(label="她现在怎么样？", command=lambda: self.say(self._status_text(), 4))
        m.add_separator()
        m.add_command(label="回到右下角", command=self._go_corner)
        m.add_command(label="退出", command=self._quit)
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()

    def _on_wheel(self, e):
        """滚轮微调整体大小（会重建整个画面）"""
        global S
        step = 0.05 if e.delta > 0 else -0.05
        ns = max(0.7, min(2.0, round(S + step, 2)))
        if abs(ns - S) < 0.001:
            return
        # 以她的脚底中心为基准缩放，位置不会乱跳
        cx, by = self.x + self.win_w // 2, self.y + self.win_h
        S = ns
        self.win_w, self.win_h = int(CW * S), int(CH * S)
        self.canvas.delete("all")
        self._build_scene()
        self._apply_expression(force=True)
        self._refresh_bars()
        self.x, self.y = cx - self.win_w // 2, by - self.win_h
        self._place_window()
        self._save_data()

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
    # 7. 三个按钮
    # ========================================================
    def _on_button(self, key):
        if key == "feed":
            self.feed()
        elif key == "sleep":
            self.sleep()
        elif key == "pat":
            self.pat()

    def feed(self):
        """投喂：饱食度大涨，心情小涨"""
        if self.fullness > 92:
            self.say("吃不下了啦…肚子要炸了。", 3)
            return
        self.fullness = clamp(self.fullness + 28)
        self.mood = clamp(self.mood + 6)
        self.energy = clamp(self.energy + 4)
        self.feeds += 1
        self.action = "eat"
        self.action_until = self.t + 2.6
        self._apply_expression(force=True)
        self.say(random.choice(LINES["feed"]), 2.6)
        self._spawn_cookie()
        self._spawn_hearts(2)
        self._save_data()

    def sleep(self):
        """哄睡觉：精力大涨"""
        if self.energy > 90:
            self.say("我现在超精神，睡不着啦！", 3)
            return
        self.energy = clamp(self.energy + 45)
        self.mood = clamp(self.mood + 4)
        self.action = "sleep"
        self.action_until = self.t + 5.0
        self._apply_expression(force=True)
        self.say(random.choice(LINES["sleep"]), 3)
        self._save_data()

    def pat(self):
        """摸头：心情上涨；摸太多她会烦"""
        now = time.time()
        if now - self.pat_streak_t > 3.0:
            self.pat_streak = 0
        self.pat_streak += 1
        self.pat_streak_t = now
        self.pats += 1

        if self.pat_streak > 8 and self.mood < 70:
            self.mood = clamp(self.mood - 6)
            self.say(random.choice(LINES["pat_angry"]), 2.4)
            self._spawn_angry_mark()
            self._save_data()
            return

        self.mood = clamp(self.mood + 7)
        self.action = "pat"
        self.action_until = self.t + 1.4
        self._apply_expression(force=True)
        self.say(random.choice(LINES["pat"]), 2.2)
        self._spawn_hearts(3)
        self._save_data()

    def _status_text(self):
        return "饱食 %d · 精力 %d · 心情 %d\n现在我%s" % (
            self.fullness, self.energy, self.mood, self.state_cn())

    def state_cn(self):
        return {STATE_HAPPY: "很开心", STATE_HUNGRY: "有点饿了…",
                STATE_SLEEPY: "困得不行", STATE_ANGRY: "在生气！"}[self.state]

    # ========================================================
    # 8. 小特效
    # ========================================================
    def _spawn_hearts(self, n=3):
        """飘起来的爱心"""
        for _ in range(n):
            item = self.canvas.create_text(
                random.uniform(90, 270) * S, random.uniform(130, 200) * S,
                text=random.choice(["♥", "♡"]),
                fill=random.choice([C["red"], C["pink"]]),
                font=(UI_FONT, int(random.uniform(12, 20) * S)),
                tags=("fx",))
            self.hearts.append([item, time.time(), random.uniform(20, 40)])

    def _spawn_cookie(self):
        """投喂时嘴边出现的小饼干"""
        x, y = 168 * S, 242 * S
        body = self.canvas.create_oval(x - 12 * S, y - 12 * S, x + 12 * S, y + 12 * S,
                                       fill="#EBC28E", outline=C["ink"],
                                       width=2 * S, tags=("fx",))
        items = [body]
        for dx, dy in ((-5, -4), (4, -6), (2, 5), (-4, 4)):
            items.append(self.canvas.create_oval(
                x + (dx - 2) * S, y + (dy - 2) * S,
                x + (dx + 2) * S, y + (dy + 2) * S,
                fill="#8A5A38", outline="", tags=("fx",)))
        self.root.after(2600, lambda: self._delete_items(items))

    def _spawn_angry_mark(self):
        item = self.canvas.create_text(276 * S, 118 * S, text="💢",
                                       font=(UI_FONT, int(18 * S)),
                                       fill=C["red"], tags=("fx",))
        self._bump(item)

    def _bump(self, item):
        """让某个图元向上弹一下"""
        for i in range(1, 9):
            self.root.after(i * 28, lambda i=i: self.canvas.move(
                item, 0, -2.5 * S if i < 5 else 1.2 * S))

    def _delete_items(self, items):
        for it in items:
            try:
                self.canvas.delete(it)
            except Exception:
                pass

    # ========================================================
    # 9. 对话气泡（也是用 Canvas 画的）
    # ========================================================
    def say(self, text, duration=3.0):
        """在她头顶弹出一个气泡"""
        f = tkfont.Font(family=UI_FONT, size=max(9, int(11 * S)))
        max_w = int(260 * S)
        # 手动折行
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
        line_h = int(22 * S)
        pad = int(13 * S)
        bw = tw + pad * 2
        bh = len(lines) * line_h + pad * 2 + int(10 * S)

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
        # 圆角气泡主体
        self._round_rect(cv, 2, 2, bw - 2, bh - int(10 * S), int(12 * S))
        # 小尾巴
        cx = bw // 2
        cv.create_polygon(cx - 8 * S, bh - 12 * S, cx + 8 * S, bh - 12 * S, cx, bh - 2,
                          fill="#FFFDFE", outline="#9CC3E4", width=2)
        # 文字
        ty = pad
        for line in lines:
            cv.create_text(pad, ty, text=line, anchor="nw", fill="#4A3E5C",
                           font=(UI_FONT, max(9, int(11 * S))))
            ty += line_h

        # 气泡位置：头顶上方，顶不下就放脚边
        l, t, r, b = self.work
        bx = self.x + self.win_w // 2 - bw // 2
        by = self.y + int(10 * S) - bh
        bx = max(l + 4, min(bx, r - bw - 4))
        if by < t + 4:
            by = self.y + self.win_h - int(90 * S)
        self.bubble_win.geometry("%dx%d+%d+%d" % (bw, bh, bx, by))
        self.bubble_win.deiconify()
        self.bubble_win.lift()

        self.bubble_hide_at = time.time() + duration
        self.root.after(int(duration * 1000) + 30, self._hide_bubble)

    @staticmethod
    def _round_rect(cv, x0, y0, x1, y1, r, fill="#FFFDFE", outline="#9CC3E4"):
        pts = [x0 + r, y0, x1 - r, y0, x1, y0 + r, x1, y1 - r,
               x1 - r, y1, x0 + r, y1, x0, y1 - r, x0, y0 + r]
        cv.create_polygon(pts, fill=fill, outline=outline, width=2, smooth=True)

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
        """点她一下弹出的输入框"""
        # 先把气泡收起来，免得挡住输入框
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

        w, h = int(300 * S), int(46 * S)
        x = self.x + self.win_w // 2 - w // 2
        y = self.y - h - int(8 * S)
        if y < 10:
            y = self.y + self.win_h + 6
        x = max(6, min(x, self.work[2] - w - 6))

        self.chat_win = tk.Toplevel(self.root)
        self.chat_win.overrideredirect(True)
        self.chat_win.attributes("-topmost", True)
        self.chat_win.configure(bg="#9CC3E4")
        frame = tk.Frame(self.chat_win, bg="#9CC3E4", padx=3, pady=3)
        frame.pack(fill="both", expand=True)
        self.entry = tk.Entry(frame, font=(UI_FONT, max(9, int(11 * S))), bd=0,
                              bg="#FFFDFE", fg="#4A3E5C", relief="flat",
                              insertbackground="#4A3E5C")
        self.entry.pack(fill="both", expand=True, ipady=int(6 * S), padx=6)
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
        """后台线程里请求 DeepSeek，结果通过队列交回主线程"""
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
            msg = "HTTP %d" % e.code
            if e.code == 401:
                msg = "Key 好像不对哦"
            self.reply_queue.put(("err", msg))
        except Exception as e:
            self.reply_queue.put(("err", str(e)[:40]))

    def _local_reply(self, text):
        """没 Key / 没网时的本地关键词兜底"""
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

            # ---- 数值随时间下降（每分钟：饱食 -1.2 / 精力 -0.8 / 心情 -0.5）----
            self.fullness = clamp(self.fullness - dt * (1.2 / 60.0))
            self.energy = clamp(self.energy - dt * (0.8 / 60.0))
            self.mood = clamp(self.mood - dt * (0.5 / 60.0))

            # ---- 临时动作到点结束 ----
            if self.action and self.t >= self.action_until:
                self.action = ""
                self._apply_expression(force=True)

            # ---- 表情 & 数值条 ----
            self._apply_expression()
            self._refresh_bars()

            # ---- 呼吸：整体上下浮动 1~2 像素 ----
            bob = int(round(1.6 * (0.5 + 0.5 * math.sin(self.t * 1.8)) * S))
            if bob != self.bob:
                self.canvas.move("char", 0, bob - self.bob)
                self.bob = bob

            # ---- 眨眼 ----
            if self.t > self.next_blink and self.state == STATE_HAPPY and not self.action:
                self._blink()
                self.next_blink = self.t + random.uniform(2.0, 5.0)

            # ---- 特效动画 ----
            self._animate_fx()

            # ---- 网络回复 ----
            self._poll_reply()

            # ---- 眼珠跟着鼠标 ----
            self._look_at_cursor()
        except Exception:
            self._on_error(*sys.exc_info())
        self.root.after(40, self._tick)

    def _blink(self):
        self.canvas.itemconfigure("eyes_open", state="hidden")
        self.canvas.itemconfigure("eyes_blink", state="normal")
        self.root.after(130, self._end_blink)

    def _end_blink(self):
        if self.state == STATE_HAPPY and not self.action:
            self.canvas.itemconfigure("eyes_blink", state="hidden")
            self.canvas.itemconfigure("eyes_open", state="normal")

    def _animate_fx(self):
        # 爱心往上飘
        alive = []
        for item, born, speed in self.hearts:
            if time.time() - born > 1.6:
                self.canvas.delete(item)
                continue
            self.canvas.move(item, 0, -speed / 25.0)
            alive.append([item, born, speed])
        self.hearts = alive

        # 睡觉冒 z
        if self.action == "sleep" and random.random() < 0.05:
            z = self.canvas.create_text(
                250 * S, 150 * S, text="z", fill="#8FA9D8",
                font=(UI_FONT, int(random.uniform(10, 16) * S)), tags=("fx",))
            self.zzz.append([z, time.time()])
        alive = []
        for z, born in self.zzz:
            if time.time() - born > 2.0:
                self.canvas.delete(z)
                continue
            self.canvas.move(z, 4 / 25.0, -22 / 25.0)
            alive.append([z, born])
        self.zzz = alive

    def _look_at_cursor(self):
        """眼珠跟着鼠标转一点点（只移动虹膜，不移动整个眼睛）"""
        if self.state != STATE_HAPPY or self.action:
            return
        try:
            px, py = self.root.winfo_pointerx(), self.root.winfo_pointery()
        except Exception:
            return
        dx = (px - (self.x + self.win_w / 2)) / max(1.0, self.win_w)
        dy = (py - (self.y + self.win_h * 0.42)) / max(1.0, self.win_h)
        tx = int(max(-3, min(3, dx * 5)))
        ty = int(max(-3, min(3, dy * 4)))
        if (tx, ty) == self.look:
            return
        ddx, ddy = tx - self.look[0], ty - self.look[1]
        for item in self.canvas.find_withtag("iris"):
            self.canvas.move(item, ddx * S, ddy * S)
        self.look = (tx, ty)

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
