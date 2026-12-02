# -*- coding: utf-8 -*-
"""离线渲染：把 PhoebePet 的画布图元用 PIL 重绘成 PNG。

窗口全程 withdraw()，桌面上不会出现任何东西。
"""
import os
import time

from PIL import Image, ImageDraw, ImageFont

FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"


def _num(v, default=0.0):
    try:
        return float(v)
    except Exception:
        return default


def _color(v):
    v = (v or "").strip()
    if not v or v in ("", "none"):
        return None
    return v


def _font(size):
    try:
        return ImageFont.truetype(FONT_PATH, max(6, int(size * 1.34)))
    except Exception:
        return ImageFont.load_default()


def _opts(canvas, item, *names):
    out = {}
    for n in names:
        try:
            out[n] = canvas.itemcget(item, n)
        except Exception:
            out[n] = ""
    return out


def render(app, path, w=300, h=420, bg=(0, 0, 0)):
    c = app.canvas
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)

    items = list(c.find_all())
    sprite_item = app.sprite_item

    def paste_sprite():
        if sprite_item is None or c.type(sprite_item) != "image":
            return
        try:
            name = c.itemcget(sprite_item, "image")
            img_pil = None
            for key, ph in app.sprites.items():
                if ph is not None and str(ph) == name:
                    img_pil = Image.open(os.path.join(app.base_dir,
                                                      app.sprite_files[key]))
                    break
            if img_pil is None:
                img_pil = Image.open(os.path.join(app.base_dir,
                                                  app.sprite_files[app.state]))
            img_pil = img_pil.convert("RGB")
            x, y = c.coords(sprite_item)
            img.paste(img_pil, (int(round(x - img_pil.width / 2)),
                                int(round(y - img_pil.height / 2))))
        except Exception as exc:
            d.text((4, 4), "sprite err %s" % exc, fill="#FF0000")

    # ---- 按堆叠顺序重画（贴图也插在它自己的层级上）----
    for item in items:
        if item == sprite_item:
            paste_sprite()
            continue
        t = c.type(item)
        o = _opts(c, item, "state", "fill", "outline", "width", "start", "extent",
                  "style", "text", "font", "anchor", "smooth")
        if o["state"] == "hidden":
            continue
        co = c.coords(item)
        try:
            if t == "oval":
                box = [co[0], co[1], co[2], co[3]]
                d.ellipse(box, fill=_color(o["fill"]), outline=_color(o["outline"]),
                          width=max(0, int(_num(o["width"]))))
            elif t == "rectangle":
                box = [co[0], co[1], co[2], co[3]]
                d.rectangle(box, fill=_color(o["fill"]), outline=_color(o["outline"]),
                            width=max(0, int(_num(o["width"]))))
            elif t == "polygon":
                pts = [(co[i], co[i + 1]) for i in range(0, len(co) - 1, 2)]
                if len(pts) >= 3:
                    d.polygon(pts, fill=_color(o["fill"]), outline=_color(o["outline"]))
                    if _num(o["width"]) >= 2:
                        d.line(pts + [pts[0]], fill=_color(o["outline"]),
                               width=int(_num(o["width"])), joint="curve")
            elif t == "line":
                pts = [(co[i], co[i + 1]) for i in range(0, len(co) - 1, 2)]
                if len(pts) >= 2:
                    d.line(pts, fill=_color(o["fill"]),
                           width=max(1, int(_num(o["width"]))), joint="curve")
            elif t == "arc":
                box = [co[0], co[1], co[2], co[3]]
                st = _num(o["start"])
                ex = _num(o["extent"])
                if o["style"] == "arc":
                    d.arc(box, -(st + ex), -st, fill=_color(o["outline"]),
                          width=max(1, int(_num(o["width"]))))
                else:
                    d.pieslice(box, -(st + ex), -st, fill=_color(o["fill"]),
                               outline=_color(o["outline"]))
            elif t == "text":
                size = 10
                f = o["font"]
                if isinstance(f, str) and f:
                    parts = f.replace("{", " ").replace("}", " ").split()
                    for p in reversed(parts):
                        if p.isdigit():
                            size = int(p)
                            break
                anchor = {"center": "mm", "w": "lm", "nw": "la", "sw": "ld",
                          "n": "ma", "s": "md", "e": "rm"}.get(o["anchor"], "mm")
                d.text((co[0], co[1]), o["text"], font=_font(size),
                       fill=_color(o["fill"]) or "#FFFFFF", anchor=anchor)
        except Exception:
            pass

    img.save(path)
    return img


def pump(root, seconds):
    end = time.time() + seconds
    while time.time() < end:
        try:
            root.update()
        except Exception:
            pass
        time.sleep(0.02)
