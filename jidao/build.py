"""Assemble the annotated deck.

Rule (per user): only pages that carry examinable knowledge points get an
annotation.  Such a page is followed by
  - a 讲解 page (one-line takeaway + plain-language explanation + 考点 + 想一想)
  - a 练一练 page (the remaining questions, answers in a grey box)
Cover / photo / section-transition / thanks pages are left untouched.
"""
import argparse
import glob
import json
import os
import sys

from pptx.util import Inches
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck import (  # noqa: E402
    Deck, ROOT, SLIDES, NAVY, NAVY_LIGHT, ORANGE, GRAY, WHITE, BLUE_TAG, BODY,
    BOX_BG, BOX_LINE, rect, textbox, para, add_run, count_lines, load_content,
    SW,
)

OUT = os.path.join(ROOT, "计导第一章_讲解版.pptx")

SECTIONS = [
    ("① 计算系统：分层与抽象", "第 5–16 页",
     "计算机由硬件、软件、数据和人组成；理解它的钥匙是“分层”和“抽象”。"),
    ("② 计算的历史：从算盘到机械", "第 17–31 页",
     "算盘、帕斯卡机、差分机、分析机；布尔代数、图灵机为电子计算机铺路。"),
    ("③ 电子计算机的诞生", "第 32–38 页",
     "ENIAC 之后，冯·诺依曼提出“五大部件 + 存储程序”，今天所有计算机都照这个图纸造。"),
    ("④ 硬件的四代与新型计算", "第 39–56 页",
     "电子管→晶体管→集成电路→大规模集成；再往上是并行、分布式、集群、云计算。"),
    ("⑤ 软件的发展", "第 57–67 页",
     "机器语言→汇编→高级语言→系统软件→结构化→面向对象/Web；软件越来越“不针对某一台机器”。"),
    ("⑥ 计算工具、学科与伦理", "第 68–74 页",
     "计算既是工具也是学科（数学/科学/工程三面）；系统领域与应用领域分工不同，伦理是“第十股线”。"),
]


def intro_slide(d):
    s = d.new()
    rect(s, 0, 0, SW, 7.5, RGBColor(0xF7, 0xF9, 0xFC))
    rect(s, 0, 0, SW, 1.42, NAVY)
    rect(s, 0, 1.42, SW, 0.06, ORANGE)
    tf = textbox(s, 0.55, 0.26, 8.9, 0.62, MSO_ANCHOR.MIDDLE)
    p = para(tf, first=True, line=1.05)
    add_run(p, "计算机导论 · 第一章 · 讲解版", 25, True, WHITE)
    tf = textbox(s, 0.55, 0.88, 8.9, 0.45)
    p = para(tf, first=True, line=1.1)
    add_run(p, "原 PPT 74 页：68 个有考点的页后面都补了讲解页（多数再加一页“练一练”），其余 6 页保持原样。",
            10.5, False, BLUE_TAG)

    steps = [
        ("①", "先看原页", "先合上解释，只看原始幻灯片，试着说出这页在讲什么、哪句话可能考。"),
        ("②", "再看讲解", "翻到紧跟的讲解页：橙色框是结论，左边是“怎么理解”，右边是“考点·关键概念”。"),
        ("③", "动脑想一想", "讲解页底部的“想一想”先自己答，答案写在幻灯片备注里（PowerPoint / WPS 点“备注”）。"),
        ("④", "做练一练", "“练一练”页先遮住底部灰框，做完再对答案和解析。"),
    ]
    y = 1.78
    for num, title, body in steps:
        rect(s, 0.55, y, 8.9, 0.95, WHITE, line=BOX_LINE)
        tf = textbox(s, 0.7, y + 0.1, 0.5, 0.72, MSO_ANCHOR.MIDDLE)
        p = para(tf, first=True, line=1.0)
        add_run(p, num, 18, True, ORANGE)
        tf = textbox(s, 1.24, y + 0.1, 8.0, 0.78)
        p = para(tf, first=True, line=1.1, space_after=2)
        add_run(p, title, 12.5, True, NAVY)
        p = para(tf, line=1.2)
        add_run(p, body, 10.2, False, GRAY)
        y += 1.06

    tf = textbox(s, 0.55, y + 0.02, 8.9, 0.8)
    p = para(tf, first=True, line=1.2, space_after=3)
    add_run(p, "颜色约定：", 10, True, NAVY)
    add_run(p, "橙底 = 一句话结论；蓝 ▍ = 讲解与考点；黄底 = 想一想；灰框 = 参考答案与解析。",
            10, False, GRAY)
    p = para(tf, line=1.2)
    add_run(p, "时间有限的话：", 10, True, ORANGE)
    add_run(p, "只看每页的橙底 + 右侧考点，再做章末两组综合练习，就能覆盖本章全部考法。",
            10, False, GRAY)
    d.footer(s, "计算机导论 · 第一章 · 讲解版", "")


def knowledge_map(d):
    s = d.new()
    d.band(s, "全章", "第一章讲了什么：六段主线", "总 结")
    y = 0.98
    for title, pages, body in SECTIONS:
        rect(s, 0.42, y, 9.16, 0.88, BOX_BG, line=BOX_LINE)
        rect(s, 0.42, y, 0.075, 0.88, NAVY_LIGHT)
        tf = textbox(s, 0.62, y + 0.06, 6.9, 0.5)
        p = para(tf, first=True, line=1.05)
        add_run(p, title, 12.5, True, NAVY)
        tf2 = textbox(s, 7.5, y + 0.09, 2.0, 0.4)
        p2 = para(tf2, first=True, line=1.0, align=PP_ALIGN.RIGHT)
        add_run(p2, pages, 9.5, False, ORANGE)
        tf = textbox(s, 0.62, y + 0.42, 8.75, 0.42)
        p = para(tf, first=True, line=1.15)
        add_run(p, body, 9.8, False, GRAY)
        y += 0.95
    tf = textbox(s, 0.42, y + 0.06, 9.16, 0.6)
    p = para(tf, first=True, line=1.2)
    add_run(p, "复习方法：", 10.5, True, ORANGE)
    add_run(p, "合上讲义，用这六句话把整章讲一遍；哪句卡住，就回到对应页码的讲解页。",
            10.5, False, GRAY)
    d.footer(s, "计算机导论 · 第一章 · 讲解版", "")


def exercise_slides(d, items, part, total_parts, answers=False):
    s = d.new()
    first_n, last_n = items[0]["n"], items[-1]["n"]
    span = ("第 %d 题" % first_n) if first_n == last_n else ("第 %d–%d 题" % (first_n, last_n))
    if answers:
        d.band(s, span, "参考答案与解析", "答 案")
        tf = textbox(s, 0.42, 1.08, 9.16, 5.9)
        first = True
        for it in items:
            p = para(tf, first=first, space_after=1, line=1.2)
            add_run(p, "%d. " % it["n"], 11.5, True, ORANGE)
            add_run(p, it["answer"], 11.5, True, NAVY)
            first = False
            p = para(tf, space_after=7, line=1.2, indent=0.26)
            add_run(p, it.get("why", ""), 9.8, False, GRAY)
        d.footer(s, "计算机导论 · 第一章 · 讲解版", "")
        return

    d.band(s, span, "把整章串起来做一遍", "自 测")
    ay = 6.94
    size = 8.5
    for cand in (12.5, 12.0, 11.5, 11.0, 10.5, 10.0, 9.6, 9.2, 8.8, 8.5):
        h = 0.0
        for it in items:
            h += count_lines(it["q"], 9.0 * 72, cand + 0.5) * (cand + 0.5) * 1.32
            for opt in it.get("options", []):
                h += count_lines(opt, 8.6 * 72, cand - 0.5) * (cand - 0.5) * 1.26
        if h * 1.16 <= (ay - 1.14) * 72:
            size = cand
            break
    tf = textbox(s, 0.42, 1.08, 9.16, ay - 1.12)
    first = True
    for it in items:
        p = para(tf, first=first, space_after=3, line=1.28)
        add_run(p, "%d. " % it["n"], size + 0.5, True, ORANGE)
        add_run(p, it["q"], size + 0.5, True, BODY)
        first = False
        for opt in it.get("options", []):
            po = para(tf, space_after=0.5, line=1.2, indent=0.3)
            add_run(po, opt, size - 0.5, False, GRAY)
    d.footer(s, "计算机导论 · 第一章 · 讲解版", "参考答案见下一页")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=74)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--content", default=None)
    ap.add_argument("--no-intro", action="store_true")
    args = ap.parse_args()

    content = load_content(args.content)
    overrides_path = os.path.join(ROOT, "overrides.json")
    if os.path.exists(overrides_path):
        with open(overrides_path, encoding="utf-8") as fh:
            ov = json.load(fh)
        for page, size in ov.get("explain", {}).items():
            if int(page) in content:
                content[int(page)]["_size"] = float(size)
    missing = [p for p in range(1, args.limit + 1) if p not in content]
    if missing:
        print("missing pages:", missing)

    d = Deck()
    if not args.no_intro:
        intro_slide(d)

    annotated = 0
    for page in range(1, args.limit + 1):
        img = os.path.join(SLIDES, "page-%04d.jpg" % page)
        if not os.path.exists(img):
            print("no image for", page)
            continue
        d.image_slide(page, img)
        rec = content.get(page)
        if not rec or rec.get("light"):
            continue
        annotated += 1
        d.explain_slide(rec)
        quizzes = rec.get("quiz", [])
        if len(quizzes) >= 2:
            d.quiz_slide(dict(rec, quiz=quizzes[1:]))

    knowledge_map(d)

    for ex_path in sorted(glob.glob(os.path.join(ROOT, "exercises*.json"))):
        with open(ex_path, encoding="utf-8") as fh:
            data = json.load(fh)
        parts = data.get("parts", []) if isinstance(data, dict) else data
        chunks = []
        for part in parts:
            for i in range(0, len(part), 3):
                chunks.append(part[i:i + 3])
        for k, chunk in enumerate(chunks, 1):
            exercise_slides(d, chunk, k, len(chunks))
        for i, part in enumerate(parts, 1):
            exercise_slides(d, part, i, len(parts), answers=True)

    d.save(args.out)
    print("annotated pages:", annotated, "slides:", len(d.prs.slides))


if __name__ == "__main__":
    main()





