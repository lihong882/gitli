"""Build Mubu-ready mind maps (markdown + OPML) plus a two-sided PNG preview.

Input: one or more JSON node files from the content pass, each a list of
{"p": page, "d": depth 1..3, "t": title, "x": plain-language note,
 "e": example, "img": bool}.
"""
import argparse
import json

from PIL import Image, ImageDraw, ImageFont

FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"

PALETTE = [
    ("#1F3864", "#E9EFF9"), ("#B14A0B", "#FCEFE4"), ("#1B6B5A", "#E5F2EE"),
    ("#6A3D8F", "#F1EAF8"), ("#9A6B00", "#FCF4DC"), ("#1B5E8A", "#E4EFF7"),
    ("#8C2C4B", "#F9E7ED"),
]
GRAY = "#6B6B6B"

LEVELS = {
    1: dict(box=360, font=ImageFont.truetype(FONT_B, 24), lh=33, pad=12),
    2: dict(box=430, font=ImageFont.truetype(FONT, 21), lh=29, pad=11),
    3: dict(box=400, font=ImageFont.truetype(FONT, 19), lh=26, pad=10),
}
COLS = {1: 40, 2: 40 + 360 + 66, 3: 40 + 360 + 66 + 430 + 66}


# ------------------------------------------------------------------ model
def load_nodes(paths):
    nodes = []
    for p in paths:
        with open(p, encoding="utf-8") as fh:
            nodes.extend(json.load(fh))
    nodes.sort(key=lambda n: (n["p"], n.get("d", 2)))
    return nodes


def normalize(nodes):
    out, depth = [], 0
    for n in nodes:
        d = max(1, min(3, int(n.get("d", 2))))
        if d > depth + 1:
            d = depth + 1
        depth = d
        out.append(dict(n, d=d))
    return out


def to_tree(nodes, root_title):
    root = {"t": root_title, "children": [], "d": 0, "x": "", "e": ""}
    stack = [root]
    for n in nodes:
        while len(stack) - 1 >= n["d"]:
            stack.pop()
        node = {"t": n["t"].strip(), "x": (n.get("x") or "").strip(),
                "e": (n.get("e") or "").strip(), "p": n.get("p"),
                "img": bool(n.get("img")), "d": n["d"], "children": []}
        stack[-1]["children"].append(node)
        stack.append(node)
    return root


def label(node):
    if node["d"] >= 2 and node.get("x"):
        return "%s：%s" % (node["t"], node["x"])
    return node["t"]


CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮"


def number_sections(root):
    for i, ch in enumerate(root["children"]):
        ch["_num"] = CIRCLED[i % len(CIRCLED)]
        ch["t"] = "%s %s" % (ch["_num"], ch["t"])


# ------------------------------------------------------------------- text
def md_lines(root, indent=0):
    out = []
    for ch in root["children"]:
        out.append("%s- %s" % ("  " * indent, label(ch)))
        if ch.get("e") and ch["d"] >= 2:
            out.append("%s  - 例：%s" % ("  " * indent, ch["e"]))
        if ch["children"]:
            out.extend(md_lines(ch, indent + 1))
    return out


def write_md(root, path, title, intro):
    lines = ["# " + title, ""] + list(intro) + [""] + md_lines(root)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def write_opml(root, path, title, intro):
    def rec(node, depth, buf):
        pad = "  " * depth
        attrs = 'text="%s"' % esc(label(node))
        if node.get("e"):
            attrs += ' _note="%s"' % esc("例：" + node["e"])
        if node.get("p"):
            attrs += ' _source="%s"' % node["p"]
        if node["children"]:
            buf.append("%s<outline %s>" % (pad, attrs))
            for ch in node["children"]:
                rec(ch, depth + 1, buf)
            buf.append("%s</outline>" % pad)
        else:
            buf.append("%s<outline %s/>" % (pad, attrs))

    buf = ['<?xml version="1.0" encoding="UTF-8"?>', '<opml version="2.0">',
           "  <head>", "    <title>%s</title>" % esc(title), "  </head>",
           "  <body>"]
    for ch in root["children"]:
        rec(ch, 2, buf)
    buf += ["  </body>", "</opml>"]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(buf) + "\n")


# ---------------------------------------------------------------- drawing
def wrap(draw, text, font, width):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=font) <= width:
            cur += ch
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def layout_side(branches, measure):
    row = [0]

    def walk(node):
        lv = LEVELS[max(1, node["d"])]
        parts = [label(node)]
        if node.get("e") and node["d"] >= 2:
            parts.append("例：" + node["e"])
        lines = []
        for seg in parts:
            lines.extend(wrap(measure, seg, lv["font"],
                              lv["box"] - 2 * lv["pad"] - 6))
        node["_lines"] = lines
        node["_h"] = len(lines) * lv["lh"] + 2 * lv["pad"]
        node["_x"] = COLS[max(1, node["d"])]
        ys = []
        for ch in node["children"]:
            walk(ch)
            ys.append(ch["_y"])
        if ys:
            node["_y"] = (ys[0] + ys[-1]) / 2
        else:
            node["_y"] = row[0]
            row[0] += node["_h"] + 10

    for br in branches:
        walk(br)
        row[0] += 24
    return row[0]


def extent(nodes):
    m = 0
    stack = list(nodes)
    while stack:
        n = stack.pop()
        m = max(m, n["_x"] + LEVELS[max(1, n["d"])]["box"])
        stack.extend(n["children"])
    return m


def render(root, path, title, subtitle):
    measure = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    branches = root["children"]
    left, right = branches[0::2], branches[1::2]
    h_left = layout_side(left, measure)
    h_right = layout_side(right, measure)

    w_left, w_right = extent(left), extent(right)
    margin = 46
    width = int(margin + w_left + 70 + 148 + 70 + (w_right - margin) + margin)
    height = int(max(h_left, h_right)) + 230
    root_x = margin + w_left + 70 + 74
    root_y = height / 2

    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)

    f_title = ImageFont.truetype(FONT_B, 40)
    f_sub = ImageFont.truetype(FONT, 21)
    tw = d.textlength(title, font=f_title)
    d.text(((width - tw) / 2, 34), title, font=f_title, fill="#1F3864")
    if subtitle:
        sw = d.textlength(subtitle, font=f_sub)
        d.text(((width - sw) / 2, 88), subtitle, font=f_sub, fill="#5B6B84")

    def shift(node, top):
        node["_gy"] = node["_y"] + top
        for ch in node["children"]:
            shift(ch, top)

    for lst, bh in ((left, h_left), (right, h_right)):
        top = 140 + (max(h_left, h_right) - bh) / 2
        for br in lst:
            shift(br, top)

    def gx(node, side):
        lv = LEVELS[max(1, node["d"])]
        if side == "R":
            return root_x + 74 + 70 + (node["_x"] - margin)
        return margin + (w_left - (node["_x"] + lv["box"]))

    def draw(branch, side, color, bg):
        stack = [branch]
        while stack:
            n = stack.pop()
            lv = LEVELS[max(1, n["d"])]
            x, y, w, h = gx(n, side), n["_gy"], lv["box"], n["_h"]
            for ch in n["children"]:
                clv = LEVELS[max(1, ch["d"])]
                cx = gx(ch, side)
                cy = ch["_gy"] + ch["_h"] / 2
                sx = x + w if side == "R" else x
                sy = y + h / 2
                cxx = cx if side == "R" else cx + clv["box"]
                midx = (sx + cxx) / 2
                d.line([(sx, sy), (midx, sy), (midx, cy), (cxx, cy)],
                       fill=color, width=2)
            if n is branch:
                sx = x if side == "R" else x + w
                d.line([(root_x + (74 if side == "R" else -74), root_y),
                        (sx, y + h / 2)], fill=color, width=2)
            d.rounded_rectangle([x, y, x + w, y + h], radius=9, fill=bg,
                                outline=color, width=2)
            ty = y + lv["pad"] - 2
            for line in n["_lines"]:
                is_ex = line.startswith("例：")
                d.text((x + lv["pad"] + 2, ty), line,
                       font=ImageFont.truetype(FONT, 17 if is_ex else lv["lh"] - 6),
                       fill=GRAY if is_ex else "#1A1A1A")
                ty += lv["lh"]
            stack.extend(n["children"])

    for i, br in enumerate(left):
        color, bg = PALETTE[(i * 2) % len(PALETTE)]
        draw(br, "L", color, bg)
    for i, br in enumerate(right):
        color, bg = PALETTE[(i * 2 + 1) % len(PALETTE)]
        draw(br, "R", color, bg)

    d.rounded_rectangle([root_x - 74, root_y - 34, root_x + 74, root_y + 34],
                        radius=16, fill="#1F3864", outline="#1F3864", width=2)
    f_root = ImageFont.truetype(FONT_B, 26)
    rt = "本章"
    tw = d.textlength(rt, font=f_root)
    d.text((root_x - tw / 2, root_y - 19), rt, font=f_root, fill="white")

    img.save(path, "PNG", optimize=True)
    return img.size


def merge_sections(nodes):
    """Drop a level-1 node that repeats the previous section (split-page case)."""
    out = []
    last_title = None
    for n in nodes:
        if n["d"] == 1:
            t = "".join(ch for ch in n["t"] if not ch.isdigit() and ch not in
                        "、.． 一二三四五六七八九十()（）")
            if last_title and (t in last_title or last_title in t) and len(t) > 1:
                continue
            last_title = t
        out.append(n)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", nargs="+", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--intro", nargs="*", default=[])
    args = ap.parse_args()

    nodes = normalize(load_nodes(args.parts))
    nodes = merge_sections(nodes)
    root = to_tree(nodes, args.title)
    number_sections(root)
    for ch in root["children"]:
        for sub in ch["children"]:
            if not sub["t"].strip():
                sub["t"] = "（未命名）"
    write_md(root, args.prefix + ".md", args.title, args.intro)
    write_opml(root, args.prefix + ".opml", args.title, args.intro)
    size = render(root, args.prefix + "_预览.png", args.title, args.subtitle)
    n2 = sum(len(ch["children"]) for ch in root["children"])
    n3 = sum(len(s["children"]) for ch in root["children"] for s in ch["children"])
    print("sections %d, concepts %d, details %d, nodes %d" %
          (len(root["children"]), n2, n3, len(nodes)))
    print("preview", size)


if __name__ == "__main__":
    main()
