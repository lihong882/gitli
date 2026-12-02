"""Build a self-contained HTML sheet of the key figures of a chapter.

Each figure = one slide image (base64 embedding, so the file travels alone)
plus the plain-language note and example of the node that pointed at it.
"""
import argparse
import base64
import json
import os

from mindmap import load_nodes, normalize, label, merge_sections


def b64(path):
    with open(path, "rb") as fh:
        return base64.b64encode(fh.read()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", nargs="+", required=True)
    ap.add_argument("--slides", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--subtitle", default="")
    args = ap.parse_args()

    nodes = merge_sections(normalize(load_nodes(args.parts)))

    # keep only the nodes flagged as "must see the picture", keep page order
    seen, cards = set(), []
    section = ""
    for n in nodes:
        if n["d"] == 1:
            section = n["t"]
        if not n.get("img"):
            continue
        page = int(n["p"])
        if page in seen:
            continue
        seen.add(page)
        cards.append((section, page, n))

    rows = []
    for i, (section, page, n) in enumerate(cards, 1):
        img_path = os.path.join(args.slides, "page-%04d.jpg" % page)
        if not os.path.exists(img_path):
            continue
        data = b64(img_path)
        ex = ("<p class='ex'>例：%s</p>" % n["e"]) if n.get("e") else ""
        x = ("<p class='x'>%s</p>" % n["x"]) if n.get("x") else ""
        rows.append(
            "<figure class='card'>"
            "<div class='hd'><span class='no'>%02d</span>"
            "<span class='tt'>%s</span><span class='pg'>课件 p%d</span></div>"
            "<img src='data:image/jpeg;base64,%s' alt='%s'>"
            "<figcaption><p class='t'>%s</p>%s%s</figcaption>"
            "</figure>" % (i, section, page, data, n["t"], n["t"], x, ex))

    html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>%s · 关键图</title>
<style>
:root{--navy:#1F3864;--orange:#B14A0B;--gray:#5B6B84}
*{box-sizing:border-box}
body{margin:0;padding:34px 40px 60px;background:#F6F8FC;color:#1A1A1A;
 font-family:"Microsoft YaHei","PingFang SC","Hiragino Sans GB",sans-serif;
 line-height:1.65}
header{max-width:1180px;margin:0 auto 26px}
h1{font-size:30px;color:var(--navy);margin:0 0 8px}
.sub{color:var(--gray);font-size:15px;margin:0}
.wrap{max-width:1180px;margin:0 auto;display:grid;
 grid-template-columns:repeat(auto-fill,minmax(520px,1fr));gap:26px}
.card{margin:0;background:#fff;border:1px solid #DCE3EE;border-radius:14px;
 overflow:hidden;box-shadow:0 2px 10px rgba(31,56,100,.06)}
.hd{display:flex;align-items:center;gap:10px;padding:12px 16px;
 background:#E9EFF9;border-bottom:1px solid #DCE3EE}
.no{font-weight:700;color:#fff;background:var(--navy);border-radius:6px;
 padding:1px 8px;font-size:13px}
.tt{font-weight:700;color:var(--navy);font-size:16px;flex:1}
.pg{color:var(--gray);font-size:12px}
.card img{display:block;width:100%%;height:auto;background:#fff;
 border-bottom:1px solid #EEF1F6}
figcaption{padding:14px 16px 16px}
figcaption .t{font-weight:700;margin:0 0 6px;font-size:15px}
.x{margin:0 0 6px;font-size:14px}
.ex{margin:0;font-size:13.5px;color:#7A4A16;background:#FDF3E7;
 border-left:3px solid var(--orange);padding:6px 10px;border-radius:0 6px 6px 0}
footer{max-width:1180px;margin:34px auto 0;color:var(--gray);font-size:13px}
</style></head><body>
<header><h1>%s · 关键图（%d 张）</h1>
<p class="sub">%s</p></header>
<div class="wrap">
%s
</div>
<footer>图片取自课件原图；文字为“讲给零基础同学”的版本，每张图都配了一个具体例子。</footer>
</body></html>
""" % (args.title, args.title, len(rows), args.subtitle, "\n".join(rows))

    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("figures:", len(rows), "->", args.out)


if __name__ == "__main__":
    main()
