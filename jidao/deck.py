"""Build the annotated deck: every original slide followed by explanation pages."""
import json
import math
import os

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement

ROOT = os.path.dirname(os.path.abspath(__file__))
SLIDES = os.path.join(ROOT, "slides")
CONTENT = os.path.join(ROOT, "content")

NAVY = RGBColor(0x1F, 0x38, 0x64)
NAVY_LIGHT = RGBColor(0x2E, 0x54, 0x96)
ORANGE = RGBColor(0xC5, 0x5A, 0x11)
ORANGE_BG = RGBColor(0xFD, 0xF1, 0xE4)
YELLOW_BG = RGBColor(0xFF, 0xF8, 0xD9)
GRAY = RGBColor(0x59, 0x59, 0x59)
GRAY_LIGHT = RGBColor(0x80, 0x80, 0x80)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLUE_TAG = RGBColor(0x9D, 0xC3, 0xE6)
BODY = RGBColor(0x26, 0x26, 0x26)
BOX_BG = RGBColor(0xF2, 0xF5, 0xFA)
BOX_LINE = RGBColor(0xD6, 0xDF, 0xEC)

FONT = "微软雅黑"

SW, SH = 10.0, 7.5


# ---------------------------------------------------------------- primitives
def set_run(run, size, bold=False, color=BODY, font=FONT, italic=False):
    f = run.font
    f.name = font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        e = rPr.find(qn(tag))
        if e is None:
            e = OxmlElement(tag)
            rPr.append(e)
        e.set("typeface", font)


def rect(slide, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(0.9)
    # drop the theme shape style so no inherited shadow / outline is exported
    sp = shp._element
    style = sp.find(qn("p:style"))
    if style is not None:
        sp.remove(style)
    shp.shadow.inherit = False
    if shp.has_text_frame:
        shp.text_frame.word_wrap = True
    return shp


def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return tf


def para(tf, first=False, space_before=0, space_after=0, line=1.25,
         align=PP_ALIGN.LEFT, indent=0.0):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    p.line_spacing = line
    p.alignment = align
    if indent:
        p.level = 0
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(Inches(indent))))
        pPr.set("indent", "0")
    return p


def add_run(p, text, size, bold=False, color=BODY, italic=False):
    r = p.add_run()
    r.text = text
    set_run(r, size, bold, color, italic=italic)
    return r


# ------------------------------------------------------------ text measuring
def text_width_pt(text, size):
    w = 0.0
    for ch in text:
        w += size * (1.18 if ord(ch) > 0x2E80 else 0.60)
    return w


def count_lines(text, width_pt, size):
    if not text:
        return 1
    lines, cur = 1, 0.0
    for ch in text:
        cw = size * (1.18 if ord(ch) > 0x2E80 else 0.60)
        if cur + cw > width_pt:
            lines += 1
            cur = cw
        else:
            cur += cw
    return lines


def block_height_pt(paras, width_pt, size, line=1.25, space_after=0):
    """paras: list of str. returns estimated height in points."""
    h = 0.0
    for t in paras:
        h += count_lines(t, width_pt, size) * size * line * 1.07 + space_after
    return h


# ------------------------------------------------------------------- slides
class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(SW)
        self.prs.slide_height = Inches(SH)
        self.blank = self.prs.slide_layouts[6]

    def new(self):
        return self.prs.slides.add_slide(self.blank)

    def save(self, path):
        self.prs.save(path)

    # ---------------------------------------------------------------- chrome
    def band(self, slide, left_small, title, right_tag, accent=ORANGE):
        rect(slide, 0, 0, SW, 0.82, NAVY)
        rect(slide, 0, 0.82, SW, 0.055, accent)
        tf = textbox(slide, 0.42, 0.13, 7.4, 0.6, MSO_ANCHOR.MIDDLE)
        p = para(tf, first=True, line=1.0)
        add_run(p, left_small, 11.5, False, BLUE_TAG)
        add_run(p, "  ｜  ", 11.5, False, RGBColor(0x6E, 0x8A, 0xB5))
        add_run(p, title, 20, True, WHITE)
        tf2 = textbox(slide, 8.2, 0.13, 1.4, 0.6, MSO_ANCHOR.MIDDLE)
        p2 = para(tf2, first=True, line=1.0, align=PP_ALIGN.RIGHT)
        add_run(p2, right_tag, 10.5, False, BLUE_TAG)

    def footer(self, slide, left, right):
        tf = textbox(slide, 0.42, 7.12, 6.0, 0.3)
        p = para(tf, first=True, line=1.0)
        add_run(p, left, 8.5, False, GRAY_LIGHT)
        tf2 = textbox(slide, 8.2, 7.12, 1.4, 0.3)
        p2 = para(tf2, first=True, line=1.0, align=PP_ALIGN.RIGHT)
        add_run(p2, right, 8.5, False, GRAY_LIGHT)

    # ------------------------------------------------------------ slide kinds
    def image_slide(self, page, path):
        s = self.new()
        s.shapes.add_picture(path, 0, 0, Inches(SW), Inches(SH))
        return s

    def explain_slide(self, rec):
        s = self.new()
        page = rec["page"]
        topic = rec.get("topic", "")
        self.band(s, "第 %d 页" % page, topic, "讲 解")

        # highlight: one line takeaway
        one = rec.get("one_line", "")
        n = count_lines(one, 9.0 * 72 - 90, 15.5)
        h = 0.44 if n == 1 else 0.44 + 0.28 * (n - 1)
        rect(s, 0.42, 1.02, 9.16, h, ORANGE_BG)
        rect(s, 0.42, 1.02, 0.075, h, ORANGE)
        tf = textbox(s, 0.62, 1.02, 8.9, h, MSO_ANCHOR.MIDDLE)
        p = para(tf, first=True, line=1.15)
        add_run(p, "一句话看懂：", 13, True, ORANGE)
        add_run(p, one, 14.5, True, RGBColor(0x7A, 0x36, 0x08))

        top = 1.02 + h + 0.22

        # left column: explanation
        lw = 4.72
        tf = textbox(s, 0.42, top, lw, 0.3)
        p = para(tf, first=True, line=1.0)
        add_run(p, "▍怎么理解", 12.5, True, NAVY)
        avail = (5.86 - top - 0.36) * 72
        force = rec.get("_size")
        paras = rec.get("explain", [])
        size = 11.0
        cands = (15.5, 15.0, 14.5, 14.0, 13.5, 13.0, 12.5, 12.0, 11.5, 11.0, 10.5, 10.0, 9.5)
        if force:
            cands = (force,)
        for cand in cands:
            if block_height_pt(paras, lw * 72 - 4, cand, 1.32, 8) * 1.05 <= avail:
                size = cand
                break
        # spread the leftover space between paragraphs instead of leaving a gap
        used = block_height_pt(paras, lw * 72 - 4, size, 1.32, 0)
        extra = 0.0
        if len(paras) > 1:
            extra = max(0.0, min(16.0, (avail - used) / (len(paras) - 1) - 8))
        tf = textbox(s, 0.42, top + 0.36, lw, 5.86 - top)
        first = True
        for t in paras:
            p = para(tf, first=first, space_after=8 + extra, line=1.32)
            add_run(p, t, size, False, BODY)
            first = False

        # right column: key points
        rx, rw = 5.42, 4.16
        tf = textbox(s, rx, top, rw, 0.3)
        p = para(tf, first=True, line=1.0)
        add_run(p, "▍考点 · 关键概念", 12.5, True, NAVY)
        tf = textbox(s, rx, top + 0.36, rw, 5.84 - top - 0.36)
        pts = rec.get("points", [])[:4]
        psize = 11.5 if size < 13.5 else 12.0
        first = True
        for pt in pts:
            p = para(tf, first=first, space_before=0, space_after=1, line=1.15)
            add_run(p, "● ", 9, False, ORANGE)
            add_run(p, pt["term"], psize, True, NAVY_LIGHT)
            if pt.get("en"):
                add_run(p, " %s" % pt["en"], 9, False, GRAY)
            first = False
            p2 = para(tf, space_after=7, line=1.22, indent=0.16)
            add_run(p2, pt.get("say", ""), psize - 1, False, GRAY)

        # bottom: pitfall + think
        pit = rec.get("pitfall") or ""
        quiz = rec.get("quiz", [])[:1]
        qtext = ""
        if quiz:
            q = quiz[0]
            qtext = q.get("q", "")
            if q.get("type") == "choice" and q.get("options"):
                qtext += "  " + "  ".join(q["options"])

        y = 6.06
        if pit:
            tf = textbox(s, 0.42, y - 0.02, 9.16, 0.24)
            p = para(tf, first=True, line=1.0)
            add_run(p, "⚠ 易错提醒：", 10, True, ORANGE)
            add_run(p, pit, 10, False, GRAY)
            y += 0.28

        qh = 0.42 + 0.24 * (count_lines(qtext, 9.16 * 72 - 130, 11.0) - 1)
        qh = max(0.55, min(qh, 7.08 - y))
        rect(s, 0.42, y, 9.16, qh, YELLOW_BG)
        rect(s, 0.42, y, 0.075, qh, RGBColor(0xE8, 0xB9, 0x0B))
        tf = textbox(s, 0.62, y, 8.86, qh, MSO_ANCHOR.MIDDLE)
        p = para(tf, first=True, line=1.15)
        add_run(p, "想一想：", 10.5, True, RGBColor(0x8A, 0x64, 0x00))
        add_run(p, qtext, 10.5, False, RGBColor(0x59, 0x45, 0x00))

        self.footer(s, "计算机导论 · 第一章 · 讲解版", "第 %d 页" % page)

        # speaker notes: answer of the think question
        if quiz:
            q = quiz[0]
            notes = "参考答案：%s" % q.get("answer", "")
            if q.get("why"):
                notes += "\n解析：%s" % q["why"]
            if pit:
                notes += "\n易错提醒：%s" % pit
            s.notes_slide.notes_text_frame.text = notes
        return s

    def quiz_slide(self, rec):
        s = self.new()
        page = rec["page"]
        self.band(s, "第 %d 页" % page, rec.get("topic", ""), "练 一 练")
        quizzes = rec.get("quiz", [])

        # answer block pinned to the bottom; measure it first
        probe = "参考答案："
        for i, q in enumerate(quizzes, 1):
            probe += "%d. %s（%s）  " % (i, q.get("answer", ""), q.get("why", ""))
        ans_h = 0.24 + 0.185 * count_lines(probe, 8.75 * 72, 9.5)
        ans_h = min(max(ans_h, 0.52), 1.3)
        ay = 7.02 - ans_h

        # questions: largest font that fits, then spread the leftover space
        avail = (ay - 1.06 - 0.12) * 72
        size = 10.5
        for cand in (15.0, 14.5, 14.0, 13.5, 13.0, 12.5, 12.0, 11.5, 11.0, 10.5):
            h = 0.0
            for q in quizzes:
                h += count_lines(q.get("q", ""), 9.0 * 72, cand + 0.5) * (cand + 0.5) * 1.3
                if q.get("type") == "choice":
                    for opt in q.get("options", []):
                        h += count_lines(opt, 8.4 * 72, cand - 0.5) * (cand - 0.5) * 1.25
            if h * 1.06 <= avail:
                size = cand
                break

        n = max(1, len(quizzes))
        used = 0.0
        for q in quizzes:
            used += count_lines(q.get("q", ""), 9.0 * 72, size + 0.5) * (size + 0.5) * 1.3
            if q.get("type") == "choice":
                for opt in q.get("options", []):
                    used += count_lines(opt, 8.4 * 72, size - 0.5) * (size - 0.5) * 1.25
        gap = max(5.0, min(26.0, (avail - used) / n))

        # writing space for the leftover room, so the page does not look empty
        rest_top = 1.10 + used * 1.32 / 72 + 0.14
        if ay - 0.18 - rest_top > 1.05:
            box = rect(s, 0.42, rest_top, 9.16, ay - 0.18 - rest_top,
                       RGBColor(0xFC, 0xFD, 0xFE), line=RGBColor(0xD2, 0xD9, 0xE4))
            box.line.dash_style = MSO_LINE_DASH_STYLE.DASH
            tfb = textbox(s, 0.62, ay - 0.62, 8.7, 0.3)
            pb = para(tfb, first=True, line=1.0)
            add_run(pb, "作答区：先在这里写下答案或思路，再对照底部参考答案。", 9, False,
                    RGBColor(0xA6, 0xB1, 0xC2))

        tf = textbox(s, 0.42, 1.10, 9.16, ay - 1.14)
        first = True
        for i, q in enumerate(quizzes, 1):
            p = para(tf, first=first, space_before=0, space_after=gap * 0.35, line=1.3)
            add_run(p, "%d. " % i, size + 0.5, True, ORANGE)
            add_run(p, q.get("q", ""), size + 0.5, True, BODY)
            first = False
            if q.get("type") == "choice":
                for opt in q.get("options", []):
                    po = para(tf, space_after=2.5, line=1.22, indent=0.32)
                    add_run(po, opt, size - 0.5, False, GRAY)

        # answers
        rect(s, 0.42, ay, 9.16, ans_h, BOX_BG, line=BOX_LINE)
        tf = textbox(s, 0.6, ay + 0.03, 8.8, ans_h - 0.06, MSO_ANCHOR.MIDDLE)
        p = para(tf, first=True, line=1.28)
        add_run(p, "参考答案：", 9.5, True, NAVY_LIGHT)
        for i, q in enumerate(quizzes, 1):
            a = "%d. %s" % (i, q.get("answer", ""))
            if q.get("why"):
                a += "（%s）" % q["why"]
            add_run(p, a + "  ", 9.5, False, GRAY)

        self.footer(s, "计算机导论 · 第一章 · 讲解版", "第 %d 页" % page)
        return s


# ------------------------------------------------------------------ build
def load_content(content_dir=None):
    data = {}
    base = content_dir or CONTENT
    if not os.path.isdir(base):
        return data
    for name in sorted(os.listdir(base)):
        if name.startswith("batch") and name.endswith(".json"):
            with open(os.path.join(base, name), encoding="utf-8") as fh:
                for rec in json.load(fh):
                    data[int(rec["page"])] = rec
    return data






