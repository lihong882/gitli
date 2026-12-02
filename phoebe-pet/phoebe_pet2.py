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
7. 按键表：照《DS鲸鱼娘》那份按键表的键位，做了 45 个动作 / 表情 / 道具
   （左Alt+数字、Del·+小键盘、*+小键盘、左Alt+字母表情、右Ctrl+PageUp/Del 动画、
   PageUp+PageDown 归位）。键位说明见同目录「菲比-按键表.txt」，右键菜单里也能看。

运行
----
* PyCharm：直接右键本文件 → Run 'phoebe_pet'
* 命令行：python phoebe_pet.py
* 只用标准库（tkinter + urllib + threading + ctypes），不需要 pip 装任何东西。
* 聊天需要 API Key：把 Key 写进同目录 deepseek_key.txt（或设环境变量 DEEPSEEK_API_KEY）。
  没填也能玩，聊天会退回本地台词。

实现要点
--------
* 透明：Windows 的「颜色键」方案，纯黑 #000000 视为透明。
  所以画布背景是黑的，贴图也已经预先合成到黑底上。
* 无边框置顶：overrideredirect(True) + attributes("-topmost", True)。
* 拖动：按下记坐标，移动时改窗口 geometry。
* 状态：数值低于 45 就进入对应状态；再根据状态换贴图 + 飘特效。
* 按键：WH_KEYBOARD_LL 全局钩子 + GetAsyncKeyState 轮询两条通道，任一条能用就行；
  两条都上报同一个键时，靠「已按住的键集合」去重，切换类动作不会一按两下。
"""

import ctypes
from ctypes import wintypes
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
# 0.5 按键表（照《DS鲸鱼娘》那份按键表做的，动作全部改用 Canvas 画）
# ============================================================
# 菲比身上几个固定位置（都是 300×420 画布坐标，标定自 phoebe_normal.png）
EYE_L, EYE_R, EYE_Y = 114, 176, 148     # 左眼 / 右眼中心
MOUTH_X, MOUTH_Y = 146, 165             # 嘴巴
CHEEK_Y = 160                           # 脸颊高度
HEAD_CX = 150                           # 脑袋中线
SIDE_L, SIDE_R = 74, 226                # 左右两只手附近
DESK_Y = 286                            # 桌面道具的摆放高度

INK = "#3A2F46"      # 线稿色（绝对不能用纯黑：纯黑＝透明，会被抠掉）
SKIN = "#FFFFFF"     # 脸的颜色：表情打白底时用来盖住原来的眼睛 / 嘴
EXPR_HOLD = 30.0     # 表情多少秒后自动收起；改成 0 就一直挂着

P = {
    "whale": "#9FD8F5", "whale_d": "#6FB8E0", "whale_b": "#EAF7FE",
    "hair": "#FFF3C9", "hair_d": "#E8D49A",
    "pink": "#FFB7CD", "pink_d": "#E0648A", "red": "#F0607C",
    "gold": "#FFD452", "gold_d": "#E0A93C",
    "water": "#BFE6FF", "water_d": "#7FC4E8",
    "plate": "#F2EEF8", "gray": "#B9B0C7", "dark": "#3B3350",
    "cloth": "#3A3248", "purple": "#8A6AA8", "wood": "#C79A6B",
}

# ---- 按键：统一用 Windows 虚拟键码（全局钩子和 Tk 本地事件都换算到这里）----
VK_ALT_L, VK_MENU = 0xA4, 0x12       # 左 Alt（有些输入法发通用 VK_MENU）
VK_CTRL_R = 0xA3                     # 右 Ctrl
VK_DELETE, VK_DECIMAL = 0x2E, 0x6E   # Del / 小键盘小数点
VK_MULTIPLY = 0x6A                   # 小键盘 *
VK_PAGEUP, VK_PAGEDOWN = 0x21, 0x22

# 组合键里「需要按住」的那些键。一项里可以有多个写法：
# 只要按住了其中任意一种，就算这个修饰键按下了（左 Alt 有时报 0xA4，有时报 0x12）
HOLDS = {
    "alt":   (frozenset({VK_ALT_L}), frozenset({VK_MENU})),
    "rctrl": (frozenset({VK_CTRL_R}),),
    "del":   (frozenset({VK_DELETE}), frozenset({VK_DECIMAL})),
    "mul":   (frozenset({VK_MULTIPLY}),),
    "pgup":  (frozenset({VK_PAGEUP}),),
    "pgdn":  (frozenset({VK_PAGEDOWN}),),
}
HOLD_CN = {"alt": "左Alt", "rctrl": "右Ctrl", "del": "Del·", "mul": "*",
           "pgup": "PageUp", "pgdn": "PageDown"}


def vk_of(name):
    """按键名 → 虚拟键码"""
    if name.startswith("d") and name[1:].isdigit():       # 上排数字 1~9
        return 0x30 + int(name[1:])
    if name.startswith("num") and name[3:].isdigit():     # 小键盘 1~9
        return 0x60 + int(name[3:])
    if len(name) == 1 and name.isalpha():                 # 字母
        return ord(name.upper())
    return {"pageup": VK_PAGEUP, "pagedown": VK_PAGEDOWN, "del": VK_DELETE}.get(name)


def key_cn(name):
    """按键名的中文写法（给帮助窗口用）"""
    if name.startswith("d") and name[1:].isdigit():
        return name[1:]
    if name.startswith("num") and name[3:].isdigit():
        return "Num" + name[3:]
    return name.upper()


# (按住, 主键, 动作id, 名字, 分类) —— 这个顺序就是帮助窗口里的顺序
KEYS = [
    ("alt", "d1", "whale_head", "头顶鲸", "头饰"),
    ("alt", "d2", "ponytail", "单边马尾（发型切换）", "头饰"),
    ("alt", "d3", "headband", "摘掉发箍 / 戴回去", "头饰"),
    ("alt", "d4", "darkcloth", "深色桌布", "头饰"),

    ("del", "num1", "whale_desk", "鲸鱼放桌上", "桌面道具"),
    ("del", "num2", "omurice", "蛋包饭模式", "桌面道具"),
    ("del", "num3", "ketchup", "挤番茄酱 Moe moe Q～", "动作"),
    ("del", "num4", "phone", "自拍手机 & 放下", "桌面道具"),
    ("del", "num5", "selfie", "自拍动画", "动作"),
    ("del", "num6", "selfie_fast", "快速自拍", "动作"),
    ("del", "num7", "neko", "喵喵手～喵～", "动作"),
    ("del", "num8", "love_hearts", "冒爱心", "动作"),
    ("del", "num9", "peace", "双手比耶", "动作"),
    ("rctrl", "m", "ex_tongue", "吐舌", "表情"),

    ("mul", "num3", "parfait", "摆上 / 收起桌面芭菲", "桌面道具"),
    ("mul", "num4", "claw", "桌面粉魔爪", "桌面道具"),
    ("mul", "num5", "claw_white", "粉魔爪变白", "桌面道具"),

    ("alt", "q", "ex_sad", "悲伤", "表情"),
    ("alt", "w", "ex_star", "星星眼", "表情"),
    ("alt", "e", "ex_heart", "爱心眼", "表情"),
    ("alt", "r", "ex_daze", "呆呆眼", "表情"),
    ("alt", "t", "ex_drool", "闭眼口水", "表情"),
    ("alt", "y", "ex_cry", "大哭", "表情"),
    ("alt", "u", "ex_excited", "兴奋", "表情"),
    ("alt", "i", "ex_dizzy", "晕晕眼", "表情"),
    ("alt", "o", "ex_angry", "生气", "表情"),
    ("alt", "p", "ex_naughty", "调皮", "表情"),
    ("alt", "s", "ex_gloom", "阴暗", "表情"),
    ("alt", "d", "ex_blush", "脸红", "表情"),
    ("alt", "f", "ex_question", "问号", "表情"),
    ("alt", "g", "ex_sweat", "汗", "表情"),
    ("alt", "h", "ex_exclaim", "感叹号", "表情"),
    ("alt", "j", "ex_glasses_round", "圆眼镜", "表情"),
    ("alt", "k", "ex_glasses_square", "方眼镜", "表情"),
    ("alt", "l", "ex_glasses_oval", "椭圆眼镜", "表情"),
    ("alt", "z", "ex_sunglasses", "墨镜", "表情"),
    ("alt", "x", "ex_flowers", "情绪花花", "表情"),
    ("alt", "c", "ex_heartbeat", "心跳", "表情"),
    ("alt", "v", "ex_cat", "猫猫贴纸", "表情"),
    ("alt", "b", "ex_rabbit", "兔兔贴纸", "表情"),
    ("alt", "n", "ex_bow", "蝴蝶结贴纸", "表情"),
    ("alt", "m", "ex_soul", "吐魂", "表情"),

    ("rctrl", "pageup", "gum", "吹泡泡糖", "动画"),
    ("rctrl", "del", "hammer", "重锤出击", "动画"),

    ("pgup", "pagedown", "reset", "按键归位（全部收起来）", "通用"),
]
GROUP_ORDER = ["头饰", "桌面道具", "动作", "表情", "动画", "通用"]

# (要按住的键集合, 触发键) → 动作
BINDINGS = {(HOLDS[_hold], vk_of(_key)): _act for _hold, _key, _act, _nm, _gp in KEYS}
BINDINGS[(HOLDS["pgdn"], VK_PAGEUP)] = "reset"   # 反过来按也算归位

# 需要盯着状态的键：所有修饰键 + 所有主键（轮询方案用）
POLL_VKS = tuple(sorted({VK_ALT_L, VK_MENU, VK_CTRL_R, VK_DELETE, VK_DECIMAL,
                         VK_MULTIPLY, VK_PAGEUP, VK_PAGEDOWN}
                        | {vk_of(k[1]) for k in KEYS}))


def match_action(vk, down):
    """按下 vk 时（此时 down 里是其它按住的键）命中了哪个动作？"""
    for (holds, key), act in BINDINGS.items():
        if key != vk:
            continue
        for hold in holds:
            if hold <= down:          # 修饰键任意一种写法按住就算
                return act
    return None


def vk_cn(vk):
    """虚拟键码 → 看得懂的名字（自检显示用）"""
    if 0x41 <= vk <= 0x5A:
        return chr(vk)
    if 0x30 <= vk <= 0x39:
        return chr(vk)
    if 0x60 <= vk <= 0x69:
        return "Num" + chr(0x30 + vk - 0x60)
    return {VK_ALT_L: "左Alt", 0xA5: "右Alt", VK_MENU: "Alt", VK_CTRL_R: "右Ctrl",
            VK_DELETE: "Del", VK_DECIMAL: "Num.", VK_MULTIPLY: "Num*",
            VK_PAGEUP: "PageUp", VK_PAGEDOWN: "PageDown"}.get(vk, "VK%02X" % vk)


KEYSYM_VK = {    "alt_l": VK_ALT_L, "alt_r": 0xA5, "control_r": VK_CTRL_R,
    "delete": VK_DELETE, "kp_delete": VK_DELETE, "kp_decimal": VK_DECIMAL,
    "multiply": VK_MULTIPLY, "kp_multiply": VK_MULTIPLY,
    "prior": VK_PAGEUP, "page_up": VK_PAGEUP,
    "next": VK_PAGEDOWN, "page_down": VK_PAGEDOWN,
}


def keysym_to_vk(keysym):
    """Tk 的 keysym → 虚拟键码（全局钩子装不上时的兜底方案要用）"""
    ks = (keysym or "").lower()
    if ks in KEYSYM_VK:
        return KEYSYM_VK[ks]
    if len(ks) == 1:
        if ks.isalpha():
            return ord(ks.upper())
        if ks.isdigit():
            return 0x30 + int(ks)
    if ks.startswith("kp_") and ks[3:].isdigit():
        return 0x60 + int(ks[3:])
    return None


class GlobalKeyHook:
    """全局键盘钩子（WH_KEYBOARD_LL）

    只「看」不「拦」：按键照样传给别的程序，打字、游戏都不受影响。
    用户在哪都能按，不要求桌宠窗口有焦点。
    """

    WH_KEYBOARD_LL = 13
    LLKHF_INJECTED = 0x10

    def __init__(self, sink):
        self.sink = sink            # sink(vk, is_down)，在钩子线程里被调用
        self.ok = False
        self.enabled = True
        self.accept_injected = False   # 只在自测时打开：也接受程序模拟的按键
        self.err = 0                   # 装钩子失败时的 Windows 错误码
        self._cb = None
        self._thread = None
        self._hook = None
        self._tid = 0
        self._user32 = None
    def start(self):
        self._thread = threading.Thread(target=self._run, name="phoebe-keyhook",
                                        daemon=True)
        self._thread.start()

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
            if n_code >= 0 and self.enabled:
                try:
                    kb = ctypes.cast(l_param,
                                     ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                    if self.accept_injected or not (kb.flags & self.LLKHF_INJECTED):
                        if w_param == 0x100 or w_param == 0x104:      # 按下
                            self.sink(int(kb.vkCode), True)
                        elif w_param == 0x101 or w_param == 0x105:    # 抬起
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
                                           ctypes.c_void_p, wintypes.UINT,
                                           wintypes.UINT]
            # 注意：这里必须声明返回类型，否则 64 位下句柄会被截断，
            # SetWindowsHookExW 会报 126（找不到模块）而装不上钩子。
            kernel32.GetModuleHandleW.restype = ctypes.c_void_p
            kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
            hmod = kernel32.GetModuleHandleW(None)
            hook = user32.SetWindowsHookExW(self.WH_KEYBOARD_LL, self._cb,
                                            ctypes.c_void_p(hmod), 0)
            if not hook:
                self.err = ctypes.get_last_error()
                return
            self.ok = True
            self._hook = hook
            self._tid = kernel32.GetCurrentThreadId()
            self._user32 = user32
            msg = wintypes.MSG()
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                pass
        except Exception:
            self.ok = False

    def stop(self):
        """退出时把钩子卸掉、把钩子线程的循环收掉"""
        self.enabled = False
        try:
            if self._hook:
                self._user32.UnhookWindowsHookEx(ctypes.c_void_p(self._hook))
                self._hook = None
            if self._tid:
                self._user32.PostThreadMessageW(self._tid, 0x0012, 0, 0)  # WM_QUIT
                self._tid = 0
        except Exception:
            pass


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

        # ---- 按键表相关的状态 ----
        self.props = {}                 # 已经摆出来的道具：头顶鲸 / 芭菲 / 手机…
        self.anims = []                 # 正在播放的临时动画
        self.expr = None                # 当前表情
        self.expr_until = 0.0
        self.hop = 0                    # 蹦一下的竖直偏移
        self.pressed = set()            # 现在按住的键
        self.key_queue = queue.Queue()  # 钩子线程 → Tk 线程
        self.hook_on = tk.BooleanVar(value=True)
        self.hook = GlobalKeyHook(lambda vk, down: self.key_queue.put((vk, down)))
        # 兜底：直接轮询按键状态（不依赖钩子，兼容性最好）
        self.user32 = ctypes.windll.user32
        self.poll_down = set()
        self.poll_ready = False
        self.last_key_text = tk.StringVar(value="最近收到的按键：—")

        # ---- 画界面 ----
        self._build_scene()
        self._apply_state(force=True)
        self._refresh_bars()
        self._place_window()
        self._draw_headband()           # 发箍默认是戴着的（Alt+3 摘掉）

        # ---- 事件与主循环 ----
        self._bind_events()
        self.hook.start()               # 全局按键：只观察，不抢键
        self.root.after(400, self._sync_hook_state)
        self.root.after(50, self._tick)
        self.root.after(700, lambda: self.say("嗨，我是菲比～点我聊天，右键看按键表！", 5))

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
            SPRITE_CX, 20, text="点我聊天 ✦ 右键＝按键表", fill=C["text2"],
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
        # 全局钩子万一装不上的兜底：窗口有焦点时也能按键
        self.root.bind("<KeyPress>", self._on_local_key)
        self.root.bind("<KeyRelease>", self._on_local_key)
        self.canvas.bind("<KeyPress>", self._on_local_key)
        self.canvas.bind("<KeyRelease>", self._on_local_key)

    def _hit_button(self, x, y):
        """判断点是否落在按钮上，返回按钮名"""
        for key, (x0, y0, x1, y1) in self.buttons.items():
            if x0 <= x <= x1 and y0 <= y <= y1:
                return key
        return None

    def _on_press(self, e):
        try:
            self.root.focus_force()      # 兜底的本地按键要窗口有焦点
        except Exception:
            pass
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
        m.add_command(label="按键表（快捷键一览）…", command=self.show_keytable)
        m.add_command(label="全部归位（PageUp+PageDown）", command=lambda: self._act("reset"))
        m.add_checkbutton(label="接收全局按键", variable=self.hook_on,
                          command=self._toggle_global_keys)
        m.add_separator()
        m.add_command(label="回到右下角", command=self._go_corner)
        m.add_command(label="退出", command=self._quit)
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()

    def _toggle_global_keys(self):
        """右键菜单里勾掉「接收全局按键」就不再理键盘（她还是照常活着）"""
        self.hook.enabled = bool(self.hook_on.get())
        if self.hook_on.get():
            self.say("好，你在哪按我都听得见～", 2.5)
        else:
            self.say("那我先不管键盘啦。", 2.5)

    def _go_corner(self):
        self.x, self.y = self._corner_pos()
        self._place_window()
        self._save_data()

    def _quit(self):
        self._save_data()
        try:
            self.hook.stop()
        except Exception:
            pass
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

            # 处理全局按键（钩子线程把按键塞进队列）
            try:
                while True:
                    vk, down = self.key_queue.get_nowait()
                    self._key_event(vk, down)
            except queue.Empty:
                pass

            # 兜底通道：直接轮询按键状态
            try:
                self._poll_keys()
            except Exception:
                pass

            # 表情超时：自动收回来（EXPR_HOLD = 0 就不收）
            if self.expr is not None and self.expr_until and time.perf_counter() > self.expr_until:
                self._clear_expr()

            self._apply_state()
            self._refresh_bars()

            # 呼吸：贴图上下浮动（+ 蹦一下的偏移）
            bob = int(round(1.6 * (0.5 + 0.5 * math.sin(self.t * 1.7)))) + self.hop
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

        # 按键表里的临时动画：吹泡泡、重锤、自拍闪光…
        if self.anims:
            now2 = time.perf_counter()
            alive = []
            for a in self.anims:
                p = (now2 - a["t0"]) / a["dur"]
                if p >= 1.0:
                    self.canvas.delete(a["tag"])
                    if a["on_end"] is not None:
                        try:
                            a["on_end"]()
                        except Exception:
                            self._on_error(*sys.exc_info())
                    continue
                try:
                    a["step"](max(0.0, p), a["ids"])
                except Exception:
                    self._on_error(*sys.exc_info())
                alive.append(a)
            self.anims = alive

    # ========================================================
    # 12. 按键输入：全局钩子 / 本地兜底 → 动作
    # ========================================================
    def _sync_hook_state(self):
        """钩子装上了没？没装上就取消菜单里的勾（还有轮询兜底，功能不受影响）"""
        if not self.hook.ok:
            try:
                self.hook_on.set(False)
            except Exception:
                pass

    def _key_event(self, vk, down):
        if down:
            if vk in self.pressed:          # 长按时的自动重复、以及两条通道重复上报
                return
            self.pressed.add(vk)
            try:
                self.last_key_text.set("最近收到的按键：%s (VK %#04x)" % (vk_cn(vk), vk))
            except Exception:
                pass
            act = match_action(vk, self.pressed - {vk})
            if act:
                self._act(act)
        else:
            self.pressed.discard(vk)

    def _poll_keys(self):
        """直接读按键状态：钩子万一装不上（或被安全软件拦了）也能用"""
        u = self.user32
        now_down = set()
        for vk in POLL_VKS:
            if u.GetAsyncKeyState(vk) & 0x8000:
                now_down.add(vk)
        if not self.poll_ready:             # 第一轮只记状态，不触发
            self.poll_down = now_down
            self.poll_ready = True
            return
        new_down = now_down - self.poll_down
        gone_up = self.poll_down - now_down
        self.poll_down = now_down
        for vk in gone_up:
            self._key_event(vk, False)
        fresh = [vk for vk in new_down if vk not in self.pressed]
        for vk in fresh:                    # 同一帧里按下的键先全部登记
            self.pressed.add(vk)
            try:
                self.last_key_text.set("最近收到的按键：%s (VK %#04x)" % (vk_cn(vk), vk))
            except Exception:
                pass
        for vk in fresh:                    # 再判定动作，免得先按后按影响组合键
            act = match_action(vk, self.pressed - {vk})
            if act:
                self._act(act)

    def _on_local_key(self, e):
        """兜底：窗口有焦点时用 Tk 自己的按键事件（和钩子重复上报也没关系，
        同一个键在 _key_event 里会被「已按下」集合挡掉）"""
        vk = keysym_to_vk(e.keysym)
        if vk is None:
            return
        self._key_event(vk, e.type == "2")   # "2" = KeyPress， "3" = KeyRelease

    def _act(self, act):
        """执行一个按键动作"""
        fn = getattr(self, "act_" + act, None)
        if fn is None:
            return
        try:
            fn()
        except Exception:
            self._on_error(*sys.exc_info())

    # ========================================================
    # 13. 画图小工具（都是 Canvas 图元；颜色不能用纯黑）
    # ========================================================
    def _tag(self, name):
        return "t_" + name

    def _o(self, tags, x0, y0, x1, y1, fill, outline=INK, w=2):
        """椭圆 / 圆"""
        return self.canvas.create_oval(x0, y0, x1, y1, fill=fill, outline=outline,
                                       width=w, tags=tags)

    def _poly(self, tags, pts, fill, outline=INK, w=2, smooth=False):
        """多边形（smooth=True 时自动圆滑）"""
        return self.canvas.create_polygon(pts, fill=fill, outline=outline, width=w,
                                          smooth=smooth, splinesteps=28, tags=tags)

    def _line(self, tags, pts, fill=INK, w=2, smooth=False):
        return self.canvas.create_line(pts, fill=fill, width=w, smooth=smooth,
                                       splinesteps=28, tags=tags, capstyle="round",
                                       joinstyle="round")

    def _arc(self, tags, box, start, extent, fill=INK, w=3):
        return self.canvas.create_arc(box[0], box[1], box[2], box[3], start=start,
                                      extent=extent, style="arc", outline=fill,
                                      width=w, tags=tags)

    def _txt(self, tags, x, y, text, size=10, fill=INK, anchor="center"):
        return self.canvas.create_text(x, y, text=text, fill=fill, anchor=anchor,
                                       font=(UI_FONT, size), tags=tags)

    def _round_rect(self, tags, x0, y0, x1, y1, r=8, fill="", outline=INK, w=2):
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        pts = [x0 + r, y0, x1 - r, y0, x1, y0 + r, x1, y1 - r, x1 - r, y1,
               x0 + r, y1, x0, y1 - r, x0, y0 + r]
        return self._poly(tags, pts, fill, outline, w, smooth=True)

    def _cover_eyes(self, tags, pad=22):
        """用纯白的脸把原来的眼睛盖住，再画新的"""
        for cx in (EYE_L, EYE_R):
            self._o(tags, cx - pad, EYE_Y - 17, cx + pad, EYE_Y + 16, SKIN,
                    outline="", w=0)

    def _cover_mouth(self, tags):
        self._o(tags, MOUTH_X - 15, MOUTH_Y - 11, MOUTH_X + 15, MOUTH_Y + 7, SKIN,
                outline="", w=0)

    def _mouth_arc(self, tags, up=True, w=3, rw=11, rh=10):
        """up=True 画 ∩（难过），False 画 ∪（开心）；都以下巴上方为准"""
        box = (MOUTH_X - rw, MOUTH_Y - 5, MOUTH_X + rw, MOUTH_Y - 5 + rh)
        if up:
            self._arc(tags, box, 20, 140, w=w)
        else:
            self._arc(tags, box, 200, 140, w=w)

    def _heart_pts(self, cx, cy, r):
        pts = []
        for i in range(48):
            t = math.pi * 2 * i / 48
            x = 16 * math.sin(t) ** 3
            y = -(13 * math.cos(t) - 5 * math.cos(2 * t)
                  - 2 * math.cos(3 * t) - math.cos(4 * t))
            pts += [cx + x * r / 16.0, cy + y * r / 16.0]
        return pts

    def _heart(self, tags, cx, cy, r, fill="#FF7AA2", outline="#E04D7D", w=2):
        return self._poly(tags, self._heart_pts(cx, cy, r), fill, outline, w)

    def _star(self, tags, cx, cy, r, fill="#FFD452", outline="#E0A93C", w=2, inner=0.42):
        pts = []
        for i in range(8):
            ang = math.radians(-90 + i * 45)
            rr = r if i % 2 == 0 else r * inner
            pts += [cx + rr * math.cos(ang), cy + rr * math.sin(ang)]
        return self._poly(tags, pts, fill, outline, w)

    def _flower(self, tags, cx, cy, r, color="#FFB7CD", center="#FFE066"):
        for i in range(5):
            a = math.radians(-90 + i * 72)
            px, py = cx + math.cos(a) * r, cy + math.sin(a) * r
            self._o(tags, px - r * 0.82, py - r * 0.82, px + r * 0.82, py + r * 0.82,
                    color, "#E0648A", 2)
        self._o(tags, cx - r * 0.5, cy - r * 0.5, cx + r * 0.5, cy + r * 0.5,
                center, "#E0A93C", 2)

    def _sparkles(self, tags, n=3, cx=None, cy=None, spread=90):
        cx = HEAD_CX if cx is None else cx
        cy = 70 if cy is None else cy
        for _ in range(n):
            self._txt(tags, cx + random.uniform(-spread, spread),
                      cy + random.uniform(-26, 34),
                      random.choice(["✦", "✧", "＊"]), random.randint(9, 15),
                      random.choice(["#FFD452", "#FFB7CD", "#8FD0EF"]))

    def _blush(self, tags):
        for cx in (EYE_L - 18, EYE_R + 18):
            self._o(tags, cx - 17, CHEEK_Y - 2, cx + 17, CHEEK_Y + 13, "#FFB3C4",
                    outline="", w=0)
            for k in range(3):
                self._line(tags, [cx - 7 + k * 7, CHEEK_Y + 1,
                                  cx - 3 + k * 7, CHEEK_Y + 9],
                           fill="#F2768B", w=2)

    def _tongue(self, tags, rw=8, rh=9):
        self._cover_mouth(tags)
        self._line(tags, [MOUTH_X - 8, MOUTH_Y - 1, MOUTH_X + 8, MOUTH_Y - 1], w=3)
        self._poly(tags, [MOUTH_X - rw + 1, MOUTH_Y, MOUTH_X + rw - 1, MOUTH_Y,
                          MOUTH_X + rw - 3, MOUTH_Y + rh, MOUTH_X, MOUTH_Y + rh + 4,
                          MOUTH_X - rw + 3, MOUTH_Y + rh],
                   "#FF8FAE", "#E0648A", w=2, smooth=True)
        self._line(tags, [MOUTH_X, MOUTH_Y + 2, MOUTH_X, MOUTH_Y + rh - 2],
                   fill="#E0648A", w=1)

    def _whale(self, tags, cx, cy, rw=36, rh=15, spout=True):
        """小鲸鱼：头顶鲸、桌上鲸都用它"""
        self._poly(tags, [cx - rw * 0.9, cy + rh * 0.1, cx - rw * 1.5, cy - rh * 0.9,
                          cx - rw * 1.42, cy + rh * 0.8],
                   P["whale"], P["whale_d"], w=2, smooth=True)          # 尾巴
        self._o(tags, cx - rw, cy - rh, cx + rw, cy + rh, P["whale"], P["whale_d"], 2)
        self._o(tags, cx - rw * 0.52, cy - rh * 0.15, cx + rw * 0.72, cy + rh * 0.95,
                P["whale_b"], outline="", w=0)                            # 肚皮
        self._o(tags, cx + rw * 0.42, cy - rh * 0.62, cx + rw * 0.42 + 5,
                cy - rh * 0.62 + 5, INK, outline="")                      # 眼睛
        self._arc(tags, (cx + rw * 0.2, cy - rh * 0.1, cx + rw * 0.8, cy + rh * 0.5),
                  300, 90, w=2)                                           # 嘴
        if spout:
            self._line(tags, [cx - rw * 0.15, cy - rh * 1.0,
                              cx - rw * 0.15, cy - rh * 1.75],
                       fill=P["water_d"], w=2)
            self._o(tags, cx - rw * 0.45, cy - rh * 2.1, cx - rw * 0.1,
                    cy - rh * 1.55, P["water"], outline="", w=0)
            self._o(tags, cx - rw * 0.05, cy - rh * 2.25, cx + rw * 0.3,
                    cy - rh * 1.65, P["water"], outline="", w=0)

    def _paw(self, tags, cx, cy, color="#FFB7CD", r=17):
        """一只猫爪（粉魔爪 / 喵喵手）"""
        self._o(tags, cx - r, cy - r * 0.5, cx + r, cy + r * 1.1, color, INK, 2)
        for dx, dy in ((-0.55, -0.75), (0.0, -0.95), (0.55, -0.75)):
            self._o(tags, cx + dx * r - r * 0.3, cy + dy * r - r * 0.3,
                    cx + dx * r + r * 0.3, cy + dy * r + r * 0.3, color, INK, 2)
        self._o(tags, cx - r * 0.45, cy + r * 0.15, cx - r * 0.05, cy + r * 0.6,
                "#FFE3EE", outline="", w=0)
        self._o(tags, cx + r * 0.05, cy + r * 0.15, cx + r * 0.45, cy + r * 0.6,
                "#FFE3EE", outline="", w=0)

    def _peacesign(self, tags, cx, cy, s=1):
        """比耶的小手（s = 左右镜像）"""
        self._o(tags, cx - 13, cy + 4, cx + 13, cy + 26, "#FFFFFF", INK, 2)
        for ang in (-32, 12):
            a = math.radians(ang)
            self._line(tags, [cx, cy + 8,
                              cx + s * 22 * math.cos(a), cy + 8 - 22 * math.sin(a)],
                       fill=INK, w=9)
            self._line(tags, [cx, cy + 8,
                              cx + s * 22 * math.cos(a), cy + 8 - 22 * math.sin(a)],
                       fill="#FFFFFF", w=5)
        self._line(tags, [cx - 3, cy + 12, cx + 3 * s, cy + 12], fill=INK, w=2)

    def _anim(self, tag, dur, step, ids=None, on_end=None):
        """登记一段临时动画：step(进度0~1, ids)，播完自动删掉 tag 里的图元"""
        self.anims.append({"tag": tag, "t0": time.perf_counter(),
                           "dur": max(0.05, float(dur)), "step": step,
                           "ids": ids if ids is not None else {},
                           "on_end": on_end})

    def _hop(self, height=7, dur=0.45):
        self._anim(self._tag("hop"), dur,
                   lambda p, ids: setattr(self, "hop",
                                          int(-height * math.sin(math.pi * p))),
                   on_end=lambda: setattr(self, "hop", 0))

    def _shake(self, amount=4, dur=0.32):
        base = [self.x, self.y]

        def step(p, ids):
            self.x = base[0] + int(amount * math.sin(p * math.pi * 7) * (1 - p))
            self._place_window()

        def done():
            self.x = base[0]
            self._place_window()

        self._anim(self._tag("shake"), dur, step, on_end=done)

    # ---- 道具的开关 ----
    def _clear_prop(self, name):
        self.canvas.delete(self._tag(name))
        self.props.pop(name, None)

    def _toggle_prop(self, name):
        """切换道具：返回 True 表示「刚摆上去」"""
        if name in self.props:
            self._clear_prop(name)
            return False
        self.props[name] = True
        return True

    # ---- 表情的开关 ----
    def _set_expr(self, name):
        """换表情；同一表情再按一次就收起来。True = 这次要重新画"""
        if self.expr == name:
            self._clear_expr()
            return False
        self._clear_expr()
        self.expr = name
        self.expr_until = (time.perf_counter() + EXPR_HOLD) if EXPR_HOLD > 0 else 0.0
        return True

    def _clear_expr(self):
        self.expr = None
        self.expr_until = 0.0
        self.canvas.delete("expr")

    # ---- 帮助窗口：按键表 ----
    def show_keytable(self):
        win = tk.Toplevel(self.root)
        win.title("菲比 · 按键表")
        win.configure(bg=C["card"])
        win.attributes("-topmost", True)
        tk.Label(win, justify="left", bg=C["card"], fg=C["text2"],
                 font=(UI_FONT, 9), padx=14, pady=10,
                 text="按键在别的程序里按也有效，不会影响你打字。\n"
                      "同一表情再按一次就收起来；PageUp+PageDown 全部归位。"
                 ).pack(fill="x")
        if self.hook.ok:
            status = "监听状态：正常（键盘钩子 + 轮询双通道）"
        else:
            status = "监听状态：轮询模式（钩子没装上，不影响使用）"
        tk.Label(win, justify="left", bg=C["card"], fg="#7A8FA6",
                 font=(UI_FONT, 9), padx=14, text=status).pack(fill="x")
        tk.Label(win, justify="left", bg=C["card"], fg="#B4639B",
                 font=(UI_FONT, 9), padx=14, textvariable=self.last_key_text,
                 ).pack(fill="x", pady=(0, 6))
        body = tk.Text(win, bg="#FFFDFE", fg=C["text"], font=(UI_FONT, 10), bd=0,
                       padx=14, pady=8, width=46, height=32, spacing1=2, spacing3=2,
                       highlightthickness=0)
        body.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        body.tag_configure("group", foreground="#B4639B", font=(UI_FONT, 11, "bold"))
        body.tag_configure("key", foreground="#4A7FAE", tabs=("150",))
        body.tag_configure("name", foreground=C["text"])
        body.configure(state="normal")
        for group in GROUP_ORDER:
            rows = [k for k in KEYS if k[4] == group]
            if not rows:
                continue
            body.insert("end", "\n【%s】\n" % group, ("group",))
            for hold, key, act, name, _g in rows:
                body.insert("end", "  %s + %s" % (HOLD_CN[hold], key_cn(key)), ("key",))
                body.insert("end", "\t%s\n" % name, ("name",))
        body.insert("end", "\n\n（想改键位就改 phoebe_pet2.py 里的 KEYS 表）\n")
        body.configure(state="disabled")
        win.geometry("470x580+%d+%d" % (max(0, self.x - 90), max(10, self.y - 470)))
        win.lift()

    # ========================================================
    # 14. 按键表的动作（照《DS鲸鱼娘》按键表逐条实现）
    # ========================================================
    # ---------------------- 头饰 ----------------------
    def _draw_headband(self):
        """发箍默认戴着（Alt+3 摘掉 / 戴回去）"""
        self._clear_prop("headband")
        tg = (self._tag("headband"), "prop")
        self._line(tg, [100, 108, 124, 100, 150, 97, 176, 100, 200, 108],
                   fill="#FF9FBB", w=6, smooth=True)
        self._poly(tg, [196, 103, 210, 91, 210, 113], "#FF8FB1", "#E0648A", 2,
                   smooth=True)
        self._poly(tg, [210, 101, 224, 91, 224, 113], "#FF8FB1", "#E0648A", 2,
                   smooth=True)
        self._o(tg, 205, 97, 217, 109, "#FFD9E6", "#E0648A", 2)
        self.props["headband"] = True

    def act_whale_head(self):
        """左Alt+1 头顶鲸"""
        if self._toggle_prop("whale_head"):
            self._whale((self._tag("whale_head"), "prop"), HEAD_CX, 22,
                        rw=34, rh=14, spout=False)
            self.say("鲸鱼趴在头顶啦～", 2.6)
        else:
            self.say("鲸鱼游走咯。", 2.2)

    def act_ponytail(self):
        """左Alt+2 发型切换：拨到一边的单马尾"""
        if self._toggle_prop("ponytail"):
            tg = (self._tag("ponytail"), "prop")
            self._poly(tg, [230, 142, 252, 146, 264, 168, 266, 196, 258, 222,
                            240, 234, 244, 200, 234, 172, 226, 152],
                       P["hair"], P["hair_d"], 2, smooth=True)
            self._line(tg, [246, 160, 258, 186, 250, 214], fill=P["hair_d"], w=2,
                       smooth=True)
            self._o(tg, 236, 132, 254, 148, "#FF8FB1", "#E0648A", 2)
            self.say("换个发型～单边马尾！", 2.6)
        else:
            self.say("还是原来的发型好看。", 2.4)

    def act_headband(self):
        """左Alt+3 摘掉发箍"""
        if "headband" in self.props:
            self._clear_prop("headband")
            self.say("发箍摘掉啦，头发要乱了…", 2.6)
        else:
            self._draw_headband()
            self.say("戴回去，这样就整齐了。", 2.4)

    def act_darkcloth(self):
        """左Alt+4 深色桌布"""
        if self._toggle_prop("darkcloth"):
            tg = (self._tag("darkcloth"), "prop")
            rag = self._round_rect(tg, 6, 34, CW - 6, 302, 16, P["cloth"], "#5B4E68", 2)
            self.canvas.tag_lower(rag, self.sprite_item)   # 桌布垫在她身后
            self._o(tg, 44, 268, 256, 300, "#463C58", outline="", w=0)
            self.say("深色桌布，气氛一下就有了。", 2.6)
        else:
            self.say("桌布收起来了。", 2.2)

    # ---------------------- 桌面道具 ----------------------
    def act_whale_desk(self):
        """Del·+Num1 鲸鱼放桌上"""
        if self._toggle_prop("whale_desk"):
            self._whale((self._tag("whale_desk"), "prop"), 150, 282, rw=44, rh=17)
            self.say("鲸鱼在桌上打滚～", 2.6)
        else:
            self.say("鲸鱼回去了。", 2.2)

    def act_omurice(self):
        """Del·+Num2 蛋包饭模式"""
        if self._toggle_prop("omurice"):
            tg = (self._tag("omurice"), "prop")
            cx, cy = 78, 288
            self._o(tg, cx - 40, cy - 13, cx + 40, cy + 13, P["plate"], P["gray"], 2)
            self._o(tg, cx - 31, cy - 17, cx + 31, cy + 8, P["gold"], P["gold_d"], 2)
            self._poly(tg, [cx - 28, cy - 6, cx - 12, cy - 15, cx + 10, cy - 11,
                            cx + 26, cy - 3, cx + 12, cy + 4, cx - 12, cy + 3],
                       "#FFE9A3", outline="", smooth=True)
            self.say("蛋包饭上桌！", 2.6)
        else:
            self.say("蛋包饭收走了。", 2.2)

    def act_ketchup(self):
        """Del·+Num3 挤番茄酱 Moe moe Q～"""
        if "omurice" not in self.props:
            self.say("先按 Del·+Num2 端上蛋包饭啦。", 3)
            return
        self._clear_prop("ketchup")
        tg = self._tag("ketchup")
        tags = (tg, "fx")
        # 从右边挤一道番茄酱到蛋包饭上
        path = [(198, 256), (170, 268), (140, 276), (112, 280), (88, 282)]
        stream = self._line(tags, path[0] + path[1], fill=P["red"], w=5, smooth=True)
        heart = self._heart(tags, 74, 282, 12, P["red"], "#C0506A")
        self.canvas.itemconfigure(heart, state="hidden")

        def step(p, ids):
            if p < 0.6:
                n = max(2, int(len(path) * (p / 0.6)))
                self.canvas.coords(ids["s"], *[c for pt in path[:n] for c in pt])
            else:
                self.canvas.itemconfigure(ids["h"], state="normal")

        def done():
            if "omurice" in self.props:
                self._heart((self._tag("omurice"), "prop"), 74, 282, 12,
                            P["red"], "#C0506A")

        self._anim(tg, 1.4, step, ids={"s": stream, "h": heart}, on_end=done)
        self.say("Moe moe Q～♥", 2.4)

    def act_phone(self):
        """Del·+Num4 自拍手机 & 放下"""
        if self._toggle_prop("phone"):
            tg = (self._tag("phone"), "prop")
            self._poly(tg, [204, 216, 240, 208, 252, 258, 216, 266],
                       "#E9E5F2", INK, 2)
            self._poly(tg, [210, 222, 235, 216, 245, 252, 220, 258],
                       P["dark"], outline="", w=0)
            self._o(tg, 224, 230, 240, 246, "#FFFFFF", outline="")     # 屏里的小脸
            self._o(tg, 228, 235, 231, 238, INK, outline="")
            self._o(tg, 233, 235, 236, 238, INK, outline="")
            self._o(tg, 206, 256, 250, 280, "#FFFFFF", INK, 2)          # 手
            self._line(tg, [212, 264, 244, 256], fill=INK, w=2)
            self.say("举着手机…自拍模式！", 2.6)
        else:
            self.say("手机收起来了。", 2.2)

    def act_selfie(self):
        """Del·+Num5 自拍动画"""
        self._selfie(fast=False)

    def act_selfie_fast(self):
        """Del·+Num6 快速自拍"""
        self._selfie(fast=True)

    def _selfie(self, fast=False):
        if "phone" not in self.props:
            self.say("先把手机拿出来呀（Del·+Num4）。", 3)
            return
        tg = self._tag("selfie")
        tags = (tg, "fx")
        for i in range(10):                       # 快门闪光
            a = math.radians(i * 36)
            self._line(tags, [246, 232, 246 + 30 * math.cos(a), 232 + 30 * math.sin(a)],
                       fill="#FFF4C2", w=3)
        self._txt(tags, 250, 196, "咔嚓！", 11, "#F2A03C")
        px, py = 64, 194                           # 刚拍出来的小照片
        self._round_rect(tags, px, py, px + 58, py + 76, 6, "#FFFFFF", "#9CC3E4", 2)
        self._o(tags, px + 8, py + 8, px + 50, py + 58, "#FFF1E3", outline="", w=0)
        for dx in (18, 32):
            self._o(tags, px + dx, py + 26, px + dx + 8, py + 38, "#8A6AA8", outline="")
        self._arc(tags, (px + 20, py + 40, px + 38, py + 52), 200, 140, w=2)
        self._heart(tags, px + 46, py + 12, 7, "#FF7AA2", "#E04D7D", 1)
        self._show_hearts(2)
        self._anim(tg, 1.2 if fast else 2.6, lambda p, ids: None)
        self.say("拍好啦～快点看！" if fast else "自拍成功！这张可以哦～", 2.6)

    # ---------------------- 动作 ----------------------
    def act_neko(self):
        """Del·+Num7 喵喵手～喵～"""
        tg = self._tag("neko")
        tags = (tg, "fx")
        for cx in (SIDE_L - 6, SIDE_R + 6):
            self._paw(tags, cx, 230, "#FFFFFF", 20)
        self._txt(tags, HEAD_CX, 60, "喵～", 14, "#E0648A")
        last = [0]

        def step(p, ids):
            dx = int(4 * math.sin(p * math.pi * 8))
            if dx != last[0]:
                self.canvas.move(tg, dx - last[0], 0)
                last[0] = dx

        self._anim(tg, 1.8, step)
        self._show_hearts(2)
        self.say("喵喵喵～", 2.2)

    def act_love_hearts(self):
        """Del·+Num8 冒爱心"""
        self._show_hearts(7)
        self.say("喜欢你喜欢你～", 2.4)

    def act_peace(self):
        """Del·+Num9 双手比耶"""
        tg = self._tag("peace")
        tags = (tg, "fx")
        self._peacesign(tags, 66, 212, s=-1)
        self._peacesign(tags, 234, 212, s=1)
        self._txt(tags, HEAD_CX, 58, "✌", 16, "#7FB6E0")
        self._hop(9, 0.5)
        self._show_hearts(2)
        self.say("双手比耶！耶～", 2.4)

    def act_parfait(self):
        """*★+Num3 摆上 / 收起桌面芭菲"""
        if self._toggle_prop("parfait"):
            tg = (self._tag("parfait"), "prop")
            cx = 222
            self._poly(tg, [cx - 20, 300, cx + 20, 300, cx + 13, 250, cx - 13, 250],
                       P["whale_b"], "#9CC7E4", 2)
            self._o(tg, cx - 13, 262, cx + 13, 286, P["pink"], outline="", w=0)
            self._o(tg, cx - 12, 276, cx + 12, 294, P["gold"], outline="", w=0)
            self._o(tg, cx - 17, 240, cx + 17, 258, "#FFFFFF", INK, 2)
            self._poly(tg, [cx - 17, 250, cx - 8, 243, cx + 2, 251, cx + 12, 245,
                            cx + 17, 252], "#FFFFFF", INK, 2, smooth=True)
            self._o(tg, cx - 6, 226, cx + 6, 238, "#F2768B", "#C0506A", 2)
            self._line(tg, [cx + 1, 228, cx + 6, 218], fill="#7A9E5E", w=2)
            self.say("餐后芭菲～要不要来一勺？", 2.8)
        else:
            self.say("芭菲收起来啦。", 2.2)

    def act_claw(self):
        """*★+Num4 桌面粉魔爪"""
        if self._toggle_prop("claw"):
            tg = (self._tag("claw"), "prop")
            for cx in (64, 236):
                self._paw(tg, cx, 284, P["pink"], 16)
            self.say("粉粉的爪子伸出来了！", 2.6)
        else:
            self.say("爪子收回去了。", 2.2)

    def act_claw_white(self):
        """*★+Num5 粉魔爪变白"""
        if "claw" not in self.props:
            self.say("先把爪子按出来呀（*★+Num4）。", 3)
            return
        self.canvas.delete(self._tag("claw"))
        tg = (self._tag("claw"), "prop")
        for cx in (64, 236):
            self._paw(tg, cx, 284, "#FFFFFF", 16)
        self.say("爪子…变白了？", 2.6)

    # ---------------------- 动画 ----------------------
    def act_gum(self):
        """右Ctrl+PageUp 吹泡泡糖"""
        tg = self._tag("gum")
        tags = (tg, "fx")
        cx, cy = MOUTH_X, MOUTH_Y + 12
        bubble = self._o(tags, cx - 2, cy - 2, cx + 2, cy + 2, P["pink"],
                         P["pink_d"], 2)
        pop = self._txt(tags, cx + 2, cy - 34, "啪！", 12, "#F2768B")
        self.canvas.itemconfigure(pop, state="hidden")

        def step(p, ids):
            if p < 0.72:
                r = 3 + 21 * (p / 0.72)
                self.canvas.coords(ids["b"], cx - r, cy - r, cx + r, cy + r)
            else:
                self.canvas.itemconfigure(ids["b"], state="hidden")
                self.canvas.itemconfigure(ids["p"], state="normal")

        self._anim(tg, 1.9, step, ids={"b": bubble, "p": pop})
        self.say("呼～噗。", 1.6)

    def act_hammer(self):
        """右Ctrl+Del 重锤出击"""
        tg = self._tag("hammer")
        tags = (tg, "fx")
        pivot = (302, 150)
        length = 79
        info = {"hit": False}

        def draw(ang):
            self.canvas.delete(tg)
            hx = pivot[0] + length * math.cos(ang)
            hy = pivot[1] + length * math.sin(ang)
            self._line(tags, [pivot[0], pivot[1], hx, hy], fill=P["wood"], w=7)
            pts = []
            for u, v in ((-22, -11), (22, -11), (22, 11), (-22, 11)):
                pts += [hx + u * math.cos(ang) - v * math.sin(ang),
                        hy + u * math.sin(ang) + v * math.cos(ang)]
            self._poly(tags, pts, P["gray"], "#6E6280", 2)
            return hx, hy

        def step(p, ids):
            q = min(1.0, p / 0.6)
            ang = math.radians(245 - 58 * q)
            hx, hy = draw(ang)
            if q >= 1.0 and not info["hit"]:
                info["hit"] = True
                for i in range(6):
                    a = math.radians(i * 60)
                    self._line(tags, [hx, hy, hx + 22 * math.cos(a),
                                      hy + 22 * math.sin(a)], fill=P["gold"], w=3)
                self._shake(5, 0.3)

        self._anim(tg, 1.5, step)
        self.say("嘿呀——！", 1.4)

    # ---------------------- 表情 ----------------------
    def act_ex_sad(self):
        """左Alt+Q 悲伤"""
        if not self._set_expr("sad"):
            return
        tg = ("expr", self._tag("ex_sad"))
        self._cover_eyes(tg)
        for cx in (EYE_L, EYE_R):
            self._o(tg, cx - 17, EYE_Y - 15, cx + 17, EYE_Y + 19, "#FFFFFF")
            self._o(tg, cx - 13, EYE_Y + 2, cx + 13, EYE_Y + 19, "#F8C4DA", outline="")
            self._o(tg, cx - 8, EYE_Y - 10, cx + 8, EYE_Y + 15, P["purple"],
                    outline="")
            self._o(tg, cx - 7, EYE_Y - 8, cx + 1, EYE_Y, "#FFFFFF", outline="")
        self._line(tg, [EYE_L - 20, EYE_Y - 22, EYE_L + 14, EYE_Y - 32], w=4)
        self._line(tg, [EYE_R + 20, EYE_Y - 22, EYE_R - 14, EYE_Y - 32], w=4)
        self._cover_mouth(tg)
        self._mouth_arc(tg, up=True, w=3)
        self._poly(tg, [EYE_L + 22, EYE_Y + 17, EYE_L + 27, EYE_Y + 29,
                        EYE_L + 17, EYE_Y + 29], P["water"], P["water_d"], smooth=True)
        self.say("唔…有点难过。", 3)

    def act_ex_star(self):
        """左Alt+W 星星眼"""
        if not self._set_expr("star"):
            return
        tg = ("expr", self._tag("ex_star"))
        self._cover_eyes(tg)
        for cx in (EYE_L, EYE_R):
            self._star(tg, cx, EYE_Y + 2, 18)
        self._cover_mouth(tg)
        self._mouth_arc(tg, up=False, w=3)
        self._sparkles(tg, 4)
        self.say("哇啊——好厉害！", 3)

    def act_ex_heart(self):
        """左Alt+E 爱心眼"""
        if not self._set_expr("heart"):
            return
        tg = ("expr", self._tag("ex_heart"))
        self._cover_eyes(tg)
        for cx in (EYE_L, EYE_R):
            self._heart(tg, cx, EYE_Y + 2, 17, "#FF6E9C", "#E04D7D")
        self._cover_mouth(tg)
        self._mouth_arc(tg, up=False, w=3)
        self._blush(tg)
        self.say("唔…好喜欢你呀。", 3)

    def act_ex_daze(self):
        """左Alt+R 呆呆眼"""
        if not self._set_expr("daze"):
            return
        tg = ("expr", self._tag("ex_daze"))
        self._cover_eyes(tg)
        for cx in (EYE_L, EYE_R):
            self._o(tg, cx - 15, EYE_Y - 15, cx + 15, EYE_Y + 16, "#FFFFFF")
            self._o(tg, cx - 5, EYE_Y - 5, cx + 5, EYE_Y + 5, "#5B4E68", outline="")
        self._cover_mouth(tg)
        self._line(tg, [MOUTH_X - 8, MOUTH_Y + 4, MOUTH_X + 8, MOUTH_Y + 4], w=3)
        self._txt(tg, HEAD_CX + 62, 96, "…", 16, C["text2"])
        self.say("诶…？我在哪…", 3)

    def act_ex_drool(self):
        """左Alt+T 闭眼口水"""
        if not self._set_expr("drool"):
            return
        tg = ("expr", self._tag("ex_drool"))
        self._cover_eyes(tg)
        for cx in (EYE_L, EYE_R):
            self._arc(tg, (cx - 16, EYE_Y - 14, cx + 16, EYE_Y + 10), 20, 140, w=3)
            self._line(tg, [cx - 13, EYE_Y - 9, cx + 13, EYE_Y - 9], fill=INK, w=1)
        self._cover_mouth(tg)
        self._o(tg, MOUTH_X - 5, MOUTH_Y - 2, MOUTH_X + 5, MOUTH_Y + 6, "#F2A3B8",
                outline="")
        self._poly(tg, [MOUTH_X + 9, MOUTH_Y + 2, MOUTH_X + 14, MOUTH_Y + 16,
                        MOUTH_X + 11, MOUTH_Y + 30, MOUTH_X + 5, MOUTH_Y + 14],
                   "#CFE9FF", "#9CC7E4", smooth=True)
        self.say("呼…呼…（睡着了）", 3.5)

    def act_ex_cry(self):
        """左Alt+Y 大哭"""
        if not self._set_expr("cry"):
            return
        tg = ("expr", self._tag("ex_cry"))
        self._cover_eyes(tg)
        for cx in (EYE_L, EYE_R):
            self._arc(tg, (cx - 16, EYE_Y - 16, cx + 16, EYE_Y + 8), 20, 140, w=4)
            self._poly(tg, [cx - 10, EYE_Y + 4, cx + 10, EYE_Y + 4, cx + 6,
                            EYE_Y + 62, cx - 6, EYE_Y + 62],
                       P["water"], P["water_d"], smooth=True)
        self._cover_mouth(tg)
        self._o(tg, MOUTH_X - 12, MOUTH_Y - 5, MOUTH_X + 12, MOUTH_Y + 10, "#C05A76",
                INK, 2)
        self._o(tg, MOUTH_X - 7, MOUTH_Y + 1, MOUTH_X + 7, MOUTH_Y + 7, "#F494AC",
                outline="")
        self.say("呜哇啊啊——", 3)

    def act_ex_excited(self):
        """左Alt+U 兴奋"""
        if not self._set_expr("excited"):
            return
        tg = ("expr", self._tag("ex_excited"))
        self._cover_eyes(tg)
        for cx in (EYE_L, EYE_R):
            self._star(tg, cx, EYE_Y + 2, 15)
        self._cover_mouth(tg)
        self._poly(tg, [MOUTH_X - 13, MOUTH_Y - 5, MOUTH_X + 13, MOUTH_Y - 5,
                        MOUTH_X + 9, MOUTH_Y + 8, MOUTH_X - 9, MOUTH_Y + 8],
                   "#C05A76", INK, 2, smooth=True)
        self._o(tg, MOUTH_X - 7, MOUTH_Y, MOUTH_X + 7, MOUTH_Y + 5, "#F494AC",
                outline="")
        self._blush(tg)
        self._sparkles(tg, 5)
        self._hop(9, 0.5)
        self.say("呀呼——！今天超棒的！", 3)

    def act_ex_dizzy(self):
        """左Alt+I 晕晕眼"""
        if not self._set_expr("dizzy"):
            return
        tg = ("expr", self._tag("ex_dizzy"))
        self._cover_eyes(tg)
        for cx in (EYE_L, EYE_R):
            for i, r in enumerate((16, 11, 6)):
                self._arc(tg, (cx - r, EYE_Y - r, cx + r, EYE_Y + r), i * 150, 260,
                          fill=P["purple"], w=3)
        self._cover_mouth(tg)
        self._line(tg, [MOUTH_X - 10, MOUTH_Y + 3, MOUTH_X - 3, MOUTH_Y - 1,
                        MOUTH_X + 3, MOUTH_Y + 7, MOUTH_X + 10, MOUTH_Y + 3],
                   w=3, smooth=True)
        self._txt(tg, HEAD_CX, 60, "@_@", 12, C["text2"])
        self.say("头好晕哦…", 3)

    def act_ex_angry(self):
        """左Alt+O 生气"""
        if not self._set_expr("angry"):
            return
        tg = ("expr", self._tag("ex_angry"))
        self._line(tg, [EYE_L - 20, EYE_Y - 32, EYE_L + 16, EYE_Y - 22], w=4)
        self._line(tg, [EYE_R + 20, EYE_Y - 32, EYE_R - 16, EYE_Y - 22], w=4)
        self._txt(tg, HEAD_CX + 60, 92, "💢", 20, C["red"])
        self._o(tg, MOUTH_X - 36, MOUTH_Y - 8, MOUTH_X - 16, MOUTH_Y + 12, "#FFFFFF",
                "#F2A3B8", 2)
        self._o(tg, MOUTH_X + 16, MOUTH_Y - 8, MOUTH_X + 36, MOUTH_Y + 12, "#FFFFFF",
                "#F2A3B8", 2)
        self._cover_mouth(tg)
        self._line(tg, [MOUTH_X - 9, MOUTH_Y + 7, MOUTH_X, MOUTH_Y + 1,
                        MOUTH_X + 9, MOUTH_Y + 7], w=3, smooth=True)
        for x, y in ((HEAD_CX - 62, 74), (HEAD_CX + 62, 74)):
            self._o(tg, x - 10, y - 8, x + 10, y + 8, "#E9E4F2", P["gray"], 2)
            self._o(tg, x - 4, y - 17, x + 8, y - 2, "#E9E4F2", P["gray"], 2)
        self._shake(3, 0.3)
        self.say("哼！不理你了！", 3)

    def act_ex_naughty(self):
        """左Alt+P 调皮"""
        if not self._set_expr("naughty"):
            return
        tg = ("expr", self._tag("ex_naughty"))
        self._cover_eyes(tg)
        self._arc(tg, (EYE_L - 16, EYE_Y - 14, EYE_L + 16, EYE_Y + 10), 200, 140, w=3)
        self._o(tg, EYE_R - 15, EYE_Y - 15, EYE_R + 15, EYE_Y + 16, "#FFFFFF")
        self._o(tg, EYE_R - 8, EYE_Y - 10, EYE_R + 8, EYE_Y + 14, P["purple"],
                outline="")
        self._o(tg, EYE_R - 7, EYE_Y - 8, EYE_R + 1, EYE_Y, "#FFFFFF", outline="")
        self._tongue(tg)
        self._sparkles(tg, 2, spread=110)
        self.say("略～才不告诉你呢。", 3)

    def act_ex_gloom(self):
        """左Alt+S 阴暗"""
        if not self._set_expr("gloom"):
            return
        tg = ("expr", self._tag("ex_gloom"))
        # 头顶一朵小乌云 + 细的竖线阴影（不盖住眼睛，只加气氛）
        self._o(tg, 118, 40, 182, 66, "#B9B0C7", "#6E6280", 2)
        self._o(tg, 104, 46, 136, 68, "#B9B0C7", "#6E6280", 2)
        self._o(tg, 164, 46, 196, 68, "#B9B0C7", "#6E6280", 2)
        for x in range(92, 210, 7):
            self._line(tg, [x, 106, x, 152], fill="#A79CBB", w=1)
        self._cover_mouth(tg)
        self._line(tg, [MOUTH_X - 9, MOUTH_Y + 2, MOUTH_X + 9, MOUTH_Y + 2], w=3)
        self._txt(tg, HEAD_CX, 82, "……", 13, "#7A6E93")
        self.say("……我没事。", 3)

    def act_ex_blush(self):
        """左Alt+D 脸红"""
        if not self._set_expr("blush"):
            return
        tg = ("expr", self._tag("ex_blush"))
        self._blush(tg)
        self._cover_mouth(tg)
        self._mouth_arc(tg, up=False, w=3)
        self.say("别、别看了啦…", 3)

    def act_ex_question(self):
        """左Alt+F 问号"""
        if not self._set_expr("question"):
            return
        tg = ("expr", self._tag("ex_question"))
        self._txt(tg, HEAD_CX + 52, 84, "？", 28, "#7A6E93")
        self._txt(tg, HEAD_CX + 86, 60, "？", 15, "#A79CBB")
        self._txt(tg, HEAD_CX - 34, 58, "？", 12, "#A79CBB")
        self.say("诶…？为什么呀？", 3)

    def act_ex_sweat(self):
        """左Alt+G 汗"""
        if not self._set_expr("sweat"):
            return
        tg = ("expr", self._tag("ex_sweat"))
        x, y = 198, 106
        self._poly(tg, [x, y, x + 9, y + 14, x + 3, y + 26, x - 3, y + 26,
                        x - 9, y + 14], P["water"], P["water_d"], smooth=True)
        self._txt(tg, 222, 128, "…", 14, C["text2"])
        self.say("啊…那个…", 3)

    def act_ex_exclaim(self):
        """左Alt+H 感叹号"""
        if not self._set_expr("exclaim"):
            return
        tg = ("expr", self._tag("ex_exclaim"))
        cx = HEAD_CX + 58
        self._poly(tg, [cx - 6, 58, cx + 6, 58, cx + 4, 86, cx - 4, 86],
                   "#F2768B", "#D0506A", 2)
        self._o(tg, cx - 5, 92, cx + 5, 102, "#F2768B", "#D0506A", 2)
        self.say("哎？！", 2.4)

    def _glasses(self, tags, shape="round", lens="", w=3, color="#4A3E5C"):
        self._line(tags, [EYE_L - 38, EYE_Y - 4, EYE_L - 22, EYE_Y - 2], fill=color, w=w)
        self._line(tags, [EYE_R + 22, EYE_Y - 2, EYE_R + 38, EYE_Y - 4], fill=color, w=w)
        for cx in (EYE_L, EYE_R):
            if shape == "round":
                self._o(tags, cx - 22, EYE_Y - 22, cx + 22, EYE_Y + 22, lens, color, w)
            elif shape == "oval":
                self._o(tags, cx - 25, EYE_Y - 18, cx + 25, EYE_Y + 18, lens, color, w)
            else:
                self._round_rect(tags, cx - 23, EYE_Y - 19, cx + 23, EYE_Y + 19, 7,
                                 lens, color, w)
        self._line(tags, [EYE_L + 22, EYE_Y - 4, EYE_R - 22, EYE_Y - 4], fill=color, w=w)

    def act_ex_glasses_round(self):
        """左Alt+J 圆眼镜"""
        if not self._set_expr("glasses_round"):
            return
        tg = ("expr", self._tag("ex_gr"))
        self._glasses(tg, "round")
        for cx in (EYE_L, EYE_R):
            self._line(tg, [cx - 12, EYE_Y - 12, cx - 2, EYE_Y - 18], fill="#FFFFFF", w=2)
        self.say("圆框眼镜，好看吗？", 3)

    def act_ex_glasses_square(self):
        """左Alt+K 方眼镜"""
        if not self._set_expr("glasses_square"):
            return
        tg = ("expr", self._tag("ex_gs"))
        self._glasses(tg, "square")
        for cx in (EYE_L, EYE_R):
            self._line(tg, [cx - 14, EYE_Y - 10, cx - 4, EYE_Y - 16], fill="#FFFFFF", w=2)
        self.say("方框眼镜，有点正经。", 3)

    def act_ex_glasses_oval(self):
        """左Alt+L 椭圆眼镜"""
        if not self._set_expr("glasses_oval"):
            return
        tg = ("expr", self._tag("ex_go"))
        self._glasses(tg, "oval")
        for cx in (EYE_L, EYE_R):
            self._line(tg, [cx - 14, EYE_Y - 8, cx - 4, EYE_Y - 14], fill="#FFFFFF", w=2)
        self.say("椭圆框～有点书卷气。", 3)

    def act_ex_sunglasses(self):
        """左Alt+Z 墨镜"""
        if not self._set_expr("sunglasses"):
            return
        tg = ("expr", self._tag("ex_sun"))
        self._glasses(tg, "round", lens=P["dark"], w=4, color="#2F2A3C")
        for cx in (EYE_L, EYE_R):
            self._line(tg, [cx - 14, EYE_Y - 10, cx - 2, EYE_Y - 20], fill=P["gray"], w=3)
        self.say("……（酷）", 3)

    def act_ex_flowers(self):
        """左Alt+X 情绪花花"""
        if not self._set_expr("flowers"):
            return
        tg = ("expr", self._tag("ex_flowers"))
        for cx, cy, r in ((70, 96, 9), (230, 96, 9), (98, 58, 7), (202, 58, 7),
                          (150, 46, 6)):
            self._flower(tg, cx, cy, r)
        self._sparkles(tg, 3, spread=120, cy=110)
        self.say("心里开出小花花～", 3)

    def act_ex_heartbeat(self):
        """左Alt+C 心跳"""
        if not self._set_expr("heartbeat"):
            return
        tg = ("expr", self._tag("ex_beat"))
        self._heart(tg, HEAD_CX, 214, 20, "#FF7AA2", "#E04D7D")
        self._heart(tg, HEAD_CX, 214, 13, "#FFC2D4", outline="")
        self._blush(tg)
        self._show_hearts(3)
        self.say("心跳得好快…", 3)

    def _sticker_cat(self, tags, cx, cy, r=17):
        self._o(tags, cx - r, cy - r, cx + r, cy + r, "#FFFFFF", INK, 2)
        self._poly(tags, [cx - r * 0.9, cy - r * 0.45, cx - r * 0.95, cy - r * 1.3,
                          cx - r * 0.2, cy - r * 0.8], "#FFC2D4", INK, 2, smooth=True)
        self._poly(tags, [cx + r * 0.9, cy - r * 0.45, cx + r * 0.95, cy - r * 1.3,
                          cx + r * 0.2, cy - r * 0.8], "#FFC2D4", INK, 2, smooth=True)
        for dx in (-r * 0.4, r * 0.4):
            self._o(tags, cx + dx - 2, cy - 4, cx + dx + 2, cy + 1, INK, outline="")
        self._poly(tags, [cx - 3, cy + 6, cx + 3, cy + 6, cx, cy + 10], "#F2768B",
                   outline="")
        for s in (-1, 1):
            for k in (0, 4, 8):
                self._line(tags, [cx + s * r * 0.5, cy + 3 + k * 0.5,
                                  cx + s * r * 1.3, cy + 1 + k * 1.1], fill=INK, w=1)

    def _sticker_rabbit(self, tags, cx, cy, r=16):
        self._o(tags, cx - r * 0.8, cy - r * 0.9, cx + r * 0.8, cy + r * 0.9,
                "#FFFFFF", INK, 2)
        for s in (-1, 1):
            self._o(tags, cx + s * r * 0.45 - r * 0.24, cy - r * 2.2,
                    cx + s * r * 0.45 + r * 0.24, cy - r * 0.7, "#FFFFFF", INK, 2)
            self._o(tags, cx + s * r * 0.45 - r * 0.1, cy - r * 1.95,
                    cx + s * r * 0.45 + r * 0.1, cy - r * 0.95, "#FFB7CD", outline="")
        for dx in (-r * 0.35, r * 0.35):
            self._o(tags, cx + dx - 2, cy - 2, cx + dx + 2, cy + 2, INK, outline="")
        self._o(tags, cx - 2, cy + 5, cx + 2, cy + 8, "#F2768B", outline="")

    def _sticker_bow(self, tags, cx, cy, r=15):
        self._poly(tags, [cx - r, cy - r * 0.7, cx, cy, cx - r, cy + r * 0.7],
                   "#FF9FBB", "#E0648A", 2, smooth=True)
        self._poly(tags, [cx + r, cy - r * 0.7, cx, cy, cx + r, cy + r * 0.7],
                   "#FF9FBB", "#E0648A", 2, smooth=True)
        self._o(tags, cx - r * 0.32, cy - r * 0.32, cx + r * 0.32, cy + r * 0.32,
                "#FFD9E6", "#E0648A", 2)
        self._line(tags, [cx - r * 0.4, cy + r * 0.35, cx - r * 0.9, cy + r * 1.4],
                   fill="#E0648A", w=3)
        self._line(tags, [cx + r * 0.4, cy + r * 0.35, cx + r * 0.9, cy + r * 1.4],
                   fill="#E0648A", w=3)

    def act_ex_cat(self):
        """左Alt+V 猫猫贴纸"""
        if not self._set_expr("cat"):
            return
        tg = ("expr", self._tag("ex_cat"))
        self._sticker_cat(tg, 236, 108)
        self.say("猫猫贴纸，啪！", 2.6)

    def act_ex_rabbit(self):
        """左Alt+B 兔兔贴纸"""
        if not self._set_expr("rabbit"):
            return
        tg = ("expr", self._tag("ex_rabbit"))
        self._sticker_rabbit(tg, 64, 112)
        self.say("兔兔贴纸～", 2.6)

    def act_ex_bow(self):
        """左Alt+N 蝴蝶结贴纸"""
        if not self._set_expr("bow"):
            return
        tg = ("expr", self._tag("ex_bow"))
        self._sticker_bow(tg, 236, 104)
        self.say("蝴蝶结，可爱吧？", 2.6)

    def act_ex_soul(self):
        """左Alt+M 吐魂"""
        if not self._set_expr("soul"):
            return
        tg = ("expr", self._tag("ex_soul"))
        self._cover_eyes(tg)
        for cx in (EYE_L, EYE_R):
            self._line(tg, [cx - 11, EYE_Y - 11, cx + 11, EYE_Y + 11], w=4)
            self._line(tg, [cx + 11, EYE_Y - 11, cx - 11, EYE_Y + 11], w=4)
        self._cover_mouth(tg)
        self._o(tg, MOUTH_X - 9, MOUTH_Y - 3, MOUTH_X + 9, MOUTH_Y + 9, "#C05A76",
                INK, 2)
        cx, cy = 214, 74                              # 飘出来的一小只魂
        self._o(tg, cx - 13, cy - 16, cx + 13, cy + 10, "#F2F6FF", P["gray"], 2)
        self._poly(tg, [cx - 13, cy + 2, cx - 6, cy + 2, cx - 6, cy + 12, cx, cy + 4,
                        cx, cy + 14, cx + 6, cy + 5, cx + 6, cy + 12, cx + 13, cy + 2],
                   "#F2F6FF", P["gray"], 2, smooth=True)
        for dx in (-5, 5):
            self._o(tg, cx + dx - 2, cy - 6, cx + dx + 2, cy - 1, INK, outline="")
        self._o(tg, cx - 3, cy + 2, cx + 3, cy + 7, "#C05A76", outline="")
        self.say("我的魂…飘出来了…", 3)

    def act_ex_tongue(self):
        """右Ctrl+M 吐舌"""
        tg = self._tag("tongue")
        tags = (tg, "fx")
        self._o(tags, EYE_R - 22, EYE_Y - 17, EYE_R + 22, EYE_Y + 16, SKIN,
                outline="", w=0)
        self._arc(tags, (EYE_R - 16, EYE_Y - 14, EYE_R + 16, EYE_Y + 10), 200, 140, w=3)
        self._tongue(tags)
        last = [0]

        def step(p, ids):
            dy = int(3 * math.sin(p * math.pi * 6))
            if dy != last[0]:
                self.canvas.move(tg, 0, dy - last[0])
                last[0] = dy

        self._anim(tg, 2.0, step)
        self.say("略～", 1.8)

    # ---------------------- 通用 ----------------------
    def act_reset(self):
        """PageUp+PageDown 按键归位"""
        self.canvas.delete("expr")
        self.canvas.delete("prop")
        self.canvas.delete("fx")
        self.props.clear()
        self.anims = []
        self.hearts = []
        self.zzz = []
        self.expr = None
        self.expr_until = 0.0
        self.hop = 0
        self._draw_headband()          # 发箍回到默认的「戴着」
        self.say("全部归位～", 2.2)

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
