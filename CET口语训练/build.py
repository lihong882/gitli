# -*- coding: utf-8 -*-
"""生成《四级口语训练手册》（CET-SET4）"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

import data_cet4 as D4

# ---------------- 配色 ----------------
INK     = "23313C"
NAVY    = "1E3A5F"
SUB     = "5C7285"
ACCENT  = "A9744F"
CARD_BG = "F7F4EE"
CARD_BD = "E4D8C8"
LINE    = "D8E0E6"
ZEBRA   = "F4F6F8"

SERIF    = "Cambria"
CJK_BODY = "宋体"
CJK_HEAD = "微软雅黑"
SANS_EN  = "Microsoft YaHei"

W = 16.4  # 版心宽度 cm

ORDER = {
    "pPr": ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl",
            "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens",
            "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN",
            "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind", "contextualSpacing",
            "mirrorIndents", "suppressOverlap", "jc", "textDirection", "textAlignment",
            "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr", "pPrChange"],
    "rPr": ["rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps", "strike", "dstrike",
            "outline", "shadow", "emboss", "imprint", "noProof", "snapToGrid", "vanish",
            "webHidden", "color", "spacing", "w", "kern", "position", "sz", "szCs", "highlight",
            "u", "effect", "bdr", "shd", "fitText", "vertAlign", "rtl", "cs", "em", "lang",
            "eastAsianLayout", "specVanish", "oMath"],
    "tblPr": ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
              "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders",
              "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription"],
    "trPr": ["cnfStyle", "divId", "gridBefore", "gridAfter", "wBefore", "wAfter", "cantSplit",
             "trHeight", "tblHeader", "tblCellSpacing", "jc", "hidden"],
    "tcPr": ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap",
             "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark"],
}


def put(parent, tag, el, group):
    """按 OOXML schema 顺序插入/替换子元素。"""
    order = ORDER[group]
    for old in parent.findall(qn("w:" + tag)):
        parent.remove(old)
    idx = order.index(tag)
    for child in list(parent):
        name = child.tag.split("}")[-1]
        if name in order and order.index(name) > idx:
            child.addprevious(el)
            return el
    parent.append(el)
    return el


def _rfonts(run, ascii_font, ea_font):
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), ascii_font)
    rFonts.set(qn("w:hAnsi"), ascii_font)
    rFonts.set(qn("w:eastAsia"), ea_font)
    rFonts.set(qn("w:cs"), ascii_font)


def _char_spacing(run, twips):
    rPr = run._element.get_or_add_rPr()
    el = OxmlElement("w:spacing")
    el.set(qn("w:val"), str(twips))
    put(rPr, "spacing", el, "rPr")


def add_runs(par, text, size=10.5, bold=False, italic=False, color=INK,
             ascii_font=SERIF, ea_font=CJK_BODY):
    for i, seg in enumerate(text.split("**")):
        if not seg:
            continue
        run = par.add_run(seg)
        run.bold = bold or (i % 2 == 1)
        run.italic = italic
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor.from_string(color)
        _rfonts(run, ascii_font, ea_font)
    return par


def P(text="", size=10.5, bold=False, italic=False, color=INK, align=None,
      before=0, after=4, line=1.38, indent=0, first=0, keep=False,
      ascii_font=SERIF, ea_font=CJK_BODY):
    par = doc.add_paragraph()
    pf = par.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if indent:
        pf.left_indent = Cm(indent)
    if first:
        pf.first_line_indent = Cm(first)
    if align is not None:
        par.alignment = align
    if keep:
        pf.keep_with_next = True
    if text:
        add_runs(par, text, size=size, bold=bold, italic=italic, color=color,
                 ascii_font=ascii_font, ea_font=ea_font)
    return par


def bullet(text, level=0, size=10.5, after=2.4, color=INK, line=1.32):
    mark = "•" if level == 0 else "–"
    par = doc.add_paragraph()
    pf = par.paragraph_format
    pf.left_indent = Cm(0.72 + 0.6 * level)
    pf.first_line_indent = Cm(-0.52)
    pf.space_before = Pt(0)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    r = par.add_run(mark + "  ")
    r.font.size = Pt(size)
    r.font.color.rgb = RGBColor.from_string(ACCENT if level == 0 else SUB)
    _rfonts(r, SANS_EN, CJK_BODY)
    add_runs(par, text, size=size, color=color)
    return par


def numbered(text, idx, size=10.5, after=2.6):
    par = doc.add_paragraph()
    pf = par.paragraph_format
    pf.left_indent = Cm(0.95)
    pf.first_line_indent = Cm(-0.95)
    pf.space_before = Pt(0)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.32
    r = par.add_run(str(idx) + ".")
    r.font.size = Pt(size)
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(ACCENT)
    _rfonts(r, SANS_EN, CJK_BODY)
    par.add_run("\t")
    add_runs(par, text, size=size)
    return par


def rule(par, color=LINE, sz=6, space=6):
    pPr = par._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), str(space))
    bottom.set(qn("w:color"), color)
    borders.append(bottom)
    put(pPr, "pBdr", borders, "pPr")


def left_bar(par, color=ACCENT, sz=14, space=12):
    pPr = par._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), str(sz))
    left.set(qn("w:space"), str(space))
    left.set(qn("w:color"), color)
    borders.append(left)
    put(pPr, "pBdr", borders, "pPr")


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    put(tcPr, "shd", shd, "tcPr")


def cell_valign(cell, val="center"):
    tcPr = cell._tc.get_or_add_tcPr()
    el = OxmlElement("w:vAlign")
    el.set(qn("w:val"), val)
    put(tcPr, "vAlign", el, "tcPr")


def table_borders(table, color=LINE, sz=4, left_color=None, left_sz=18):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(left_sz if (edge == "left" and left_color) else sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), left_color if (edge == "left" and left_color) else color)
        borders.append(el)
    put(tblPr, "tblBorders", borders, "tblPr")


def table_cellmar(table, top=70, bottom=70, left=110, right=110):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for k, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement("w:" + k)
        el.set(qn("w:w"), str(v))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    put(tblPr, "tblCellMar", mar, "tblPr")


def fix_layout(table, total_cm=W):
    table.autofit = False
    tblPr = table._tbl.tblPr
    w = OxmlElement("w:tblW")
    w.set(qn("w:w"), str(int(Cm(total_cm).twips)))
    w.set(qn("w:type"), "dxa")
    put(tblPr, "tblW", w, "tblPr")
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    put(tblPr, "tblLayout", layout, "tblPr")


def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    put(trPr, "cantSplit", OxmlElement("w:cantSplit"), "trPr")


def is_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    put(trPr, "tblHeader", el, "trPr")


def cell_text(cell, text, size=9.5, bold=False, color=INK, align=None,
              ascii_font=SANS_EN, ea_font=CJK_BODY, line=1.25):
    par = cell.paragraphs[0]
    par.paragraph_format.space_before = Pt(0)
    par.paragraph_format.space_after = Pt(0)
    par.paragraph_format.line_spacing = line
    if align is not None:
        par.alignment = align
    add_runs(par, text, size=size, bold=bold, color=color,
             ascii_font=ascii_font, ea_font=ea_font)


def set_grid(table, widths_cm):
    grid = table._tbl.find(qn("w:tblGrid"))
    if grid is None:
        return
    cols = grid.findall(qn("w:gridCol"))
    for gc, w in zip(cols, widths_cm):
        gc.set(qn("w:w"), str(int(Cm(w).twips)))


def make_table(headers, rows, widths, size=9.5, zebra=True, first_col_bold=False,
               center_first=False):
    table = doc.add_table(rows=1, cols=len(widths))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    fix_layout(table)
    set_grid(table, widths)
    table_borders(table)
    table_cellmar(table)

    hdr = table.rows[0]
    is_header(hdr)
    no_split(hdr)
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        shade(c, NAVY)
        cell_valign(c, "center")
        cell_text(c, h, size=size, bold=True, color="FFFFFF",
                  align=WD_ALIGN_PARAGRAPH.CENTER)

    for ri, row in enumerate(rows):
        tr = table.add_row()
        no_split(tr)
        for ci, val in enumerate(row):
            c = tr.cells[ci]
            c.width = Cm(widths[ci])
            cell_valign(c, "center")
            if zebra and ri % 2 == 1:
                shade(c, ZEBRA)
            al = WD_ALIGN_PARAGRAPH.CENTER if (ci == 0 and center_first) else None
            cell_text(c, str(val), size=size, bold=(first_col_bold and ci == 0), align=al)
    return table


def card(lines, label=None, bg=CARD_BG, bd=CARD_BD, accent=ACCENT, size=10.2):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    fix_layout(table, W)
    table_borders(table, color=bd, sz=4, left_color=accent, left_sz=20)
    table_cellmar(table, top=110, bottom=110, left=150, right=150)
    row = table.rows[0]
    no_split(row)
    c = row.cells[0]
    c.width = Cm(W)
    shade(c, bg)
    cell_valign(c, "top")

    first = True
    for item in lines:
        kind, text = item if isinstance(item, tuple) else ("p", item)
        par = c.paragraphs[0] if first else c.add_paragraph()
        first = False
        pf = par.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(3)
        pf.line_spacing = 1.34
        if kind == "b":
            pf.left_indent = Cm(0.55)
            pf.first_line_indent = Cm(-0.4)
            r = par.add_run("·  ")
            r.font.size = Pt(size)
            r.font.color.rgb = RGBColor.from_string(accent)
            _rfonts(r, SANS_EN, CJK_BODY)
            add_runs(par, text, size=size)
        elif kind == "en":
            add_runs(par, text, size=size, ascii_font="Georgia")
        elif kind == "lab":
            add_runs(par, text, size=8.6, bold=True, color=accent,
                     ascii_font=SANS_EN, ea_font=CJK_HEAD)
            pf.space_after = Pt(4)
        else:
            add_runs(par, text, size=size)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def quote(text, label="示范答案", size=10.3):
    lab = P(label, size=8.6, bold=True, color=ACCENT, after=2, keep=True,
            ascii_font=SANS_EN, ea_font=CJK_HEAD)
    _char_spacing(lab.runs[0], 40)
    par = P(text, size=size, indent=0.62, after=9, line=1.42)
    left_bar(par)
    par.paragraph_format.space_before = Pt(2)
    return par


HEADING_P = []


def h1(num, title, en=""):
    kick = P("", size=8.5, after=0, keep=True)
    kick.paragraph_format.page_break_before = True
    r = kick.add_run(num)
    r.font.size = Pt(8.5)
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(ACCENT)
    _rfonts(r, SANS_EN, CJK_HEAD)
    _char_spacing(r, 80)
    if en:
        r2 = kick.add_run("   " + en.upper())
        r2.font.size = Pt(7.6)
        r2.font.color.rgb = RGBColor.from_string(SUB)
        _rfonts(r2, SANS_EN, CJK_HEAD)
        _char_spacing(r2, 40)
    t = P(title, size=19, bold=True, color=NAVY, before=2, after=6,
          ascii_font=SANS_EN, ea_font=CJK_HEAD, line=1.2)
    rule(t, color=ACCENT, sz=8, space=8)


def h2(title, num=None):
    p = P((num + "  " if num else "") + title, size=13, bold=True, color=NAVY,
          before=15, after=5, keep=True, ascii_font=SANS_EN, ea_font=CJK_HEAD, line=1.25)
    HEADING_P.append(p._p)
    return p


def h3(title, num=None):
    p = P((num + "  " if num else "") + title, size=10.8, bold=True, color="2F4A63",
          before=9, after=3, keep=True, ascii_font=SANS_EN, ea_font=CJK_HEAD, line=1.28)
    HEADING_P.append(p._p)
    return p


def tiny(text, after=6):
    return P(text, size=8.6, color=SUB, after=after, line=1.35)


def small_label(text):
    return P(text, size=9.6, bold=True, color=NAVY, before=4, after=2, keep=True,
             ascii_font=SANS_EN, ea_font=CJK_HEAD)


def timeline(items):
    table = doc.add_table(rows=2, cols=len(items))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    fix_layout(table)
    table_borders(table)
    table_cellmar(table, top=50, bottom=50, left=60, right=60)
    w = W / len(items)
    for i, (t, d) in enumerate(items):
        c1 = table.rows[0].cells[i]
        c2 = table.rows[1].cells[i]
        for c in (c1, c2):
            c.width = Cm(w)
            cell_valign(c, "center")
        shade(c1, "EDF2F5")
        cell_text(c1, t, size=8.4, bold=True, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(c2, d, size=8.4, color=INK, align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def dialogue(items):
    for spk, line in items:
        par = doc.add_paragraph()
        pf = par.paragraph_format
        pf.left_indent = Cm(0.95)
        pf.first_line_indent = Cm(-0.95)
        pf.space_before = Pt(0)
        pf.space_after = Pt(3)
        pf.line_spacing = 1.32
        r = par.add_run(spk)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor.from_string(NAVY)
        _rfonts(r, SANS_EN, CJK_BODY)
        par.add_run("   ")
        add_runs(par, line, size=10.1)


def field(par, instr, size=8.6, color=SUB):
    r1 = par.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    r1._r.append(f1)
    r2 = par.add_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
    r2._r.append(it)
    r3 = par.add_run()
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "separate")
    r3._r.append(f3)
    r4 = par.add_run("1")
    r5 = par.add_run()
    f5 = OxmlElement("w:fldChar"); f5.set(qn("w:fldCharType"), "end")
    r5._r.append(f5)
    for r in (r1, r2, r3, r4, r5):
        r.font.size = Pt(size)
        r.font.color.rgb = RGBColor.from_string(color)
        _rfonts(r, SANS_EN, CJK_BODY)


# ---------------- 文档骨架 ----------------
doc = Document()

st = doc.styles["Normal"]
st.font.name = SERIF
st.font.size = Pt(10.5)
st.font.color.rgb = RGBColor.from_string(INK)
rpr = st.element.get_or_add_rPr()
rf = rpr.find(qn("w:rFonts"))
if rf is None:
    rf = OxmlElement("w:rFonts")
    rpr.insert(0, rf)
rf.set(qn("w:ascii"), SERIF)
rf.set(qn("w:hAnsi"), SERIF)
rf.set(qn("w:eastAsia"), CJK_BODY)

sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.25)
sec.bottom_margin = Cm(2.1)
sec.left_margin = Cm(2.3)
sec.right_margin = Cm(2.3)
sec.header_distance = Cm(1.2)
sec.footer_distance = Cm(1.1)
sec.different_first_page_header_footer = True

hp = sec.header.paragraphs[0]
hp.paragraph_format.space_after = Pt(0)
hp.paragraph_format.space_before = Pt(0)
hp.paragraph_format.line_spacing = Pt(1)

ht = sec.header.add_table(rows=1, cols=2, width=Cm(W))
ht.alignment = WD_TABLE_ALIGNMENT.CENTER
fix_layout(ht)
tblBorders = OxmlElement("w:tblBorders")
for edge in ("top", "left", "right", "insideH", "insideV"):
    el = OxmlElement("w:" + edge)
    el.set(qn("w:val"), "none")
    el.set(qn("w:sz"), "0")
    tblBorders.append(el)
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "4")
bottom.set(qn("w:space"), "0")
bottom.set(qn("w:color"), LINE)
tblBorders.append(bottom)
put(ht._tbl.tblPr, "tblBorders", tblBorders, "tblPr")
table_cellmar(ht, top=0, bottom=40, left=0, right=0)

hc1, hc2 = ht.rows[0].cells
hc1.width = Cm(11.6)
hc2.width = Cm(4.8)
cell_text(hc1, "CET-SET4 四级口语训练手册", size=8, color=SUB)
cell_text(hc2, "训练材料", size=8, color=SUB, align=WD_ALIGN_PARAGRAPH.RIGHT)

tail = sec.header.add_paragraph()
tail.paragraph_format.space_before = Pt(0)
tail.paragraph_format.space_after = Pt(0)
tail.paragraph_format.line_spacing = Pt(1)
tr = tail.add_run("")
tr.font.size = Pt(1)

fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.paragraph_format.space_before = Pt(4)
r = fp.add_run("—  ")
r.font.size = Pt(8.6); r.font.color.rgb = RGBColor.from_string(SUB)
field(fp, " PAGE ")
r = fp.add_run("  —")
r.font.size = Pt(8.6); r.font.color.rgb = RGBColor.from_string(SUB)

doc.core_properties.title = "四级口语训练手册（CET-SET4）"
doc.core_properties.subject = "大学英语四级口语考试训练材料"
doc.core_properties.author = "四级口语训练手册"
doc.core_properties.keywords = "CET-SET4, 四级口语, 训练"
doc.core_properties.comments = "依据全国大学英语四级口语考试（CET-SET4）内容及流程编制"

# =====================================================================
# 封面
# =====================================================================
for _ in range(3):
    P("", after=0)

p = P("", after=0)
r = p.add_run("NATIONAL COLLEGE ENGLISH TEST  ·  CET-SET4")
r.font.size = Pt(7.8)
r.font.color.rgb = RGBColor.from_string(SUB)
_rfonts(r, SANS_EN, CJK_HEAD)
_char_spacing(r, 50)

P("", after=12)

p = P("", after=0, line=1.05)
r = p.add_run("四级口语")
r.font.size = Pt(26)
r.bold = True
r.font.color.rgb = RGBColor.from_string(SUB)
_rfonts(r, SANS_EN, CJK_HEAD)
_char_spacing(r, 60)

p = P("", after=6, line=1.05)
r = p.add_run("训练手册")
r.font.size = Pt(46)
r.bold = True
r.font.color.rgb = RGBColor.from_string(NAVY)
_rfonts(r, SANS_EN, CJK_HEAD)
_char_spacing(r, 40)

p = P("", after=4)
r = p.add_run("CET-SET4  ·  大学英语四级口语考试")
r.font.size = Pt(12)
r.font.color.rgb = RGBColor.from_string(ACCENT)
_rfonts(r, SANS_EN, CJK_HEAD)
_char_spacing(r, 25)

rule(p, color=ACCENT, sz=10, space=10)

P("按官方流程编成的五个训练动作：读、答、述、谈、评。",
  size=10.8, color=SUB, before=8, after=24, line=1.6)

card([
    ("lab", "本册包含"),
    ("p", "**流程** 官方五项任务的原文时限，逐项拆成今天就能练的动作"),
    ("p", "**朗读** 5 篇 120 词短文＋朗读要点＋10 个追问及参考答案"),
    ("p", "**陈述** 7 道提示题，45 秒提纲＋1 分钟示范答案"),
    ("p", "**互动** 6 个情景卡＋功能句＋完整示范对话"),
    ("p", "**工具** 全真模考脚本、组卷表、四周计划、录音自评量表"),
], label="README", bg=CARD_BG)

P("", after=0)
P("适用 · CET-SET4 备考 / 两人互练 / 单人录音自练        版本 · 第一版",
  size=8.4, color=SUB, before=168, after=0, line=1.5)

# =====================================================================
# 使用说明与目录
# =====================================================================
t = P("使用说明与目录", size=18, bold=True, color=NAVY, after=10,
      ascii_font=SANS_EN, ea_font=CJK_HEAD)
t.paragraph_format.page_break_before = True
rule(t, color=ACCENT, sz=8, space=8)

P("这本手册只做一件事：把官方那张流程表，翻译成你今天就能开口练的动作。",
  size=11.2, color="2F4A63", after=8, line=1.55)

P("表中每一项任务都有固定的准备时间、固定的发言时间和固定的产出，所以训练不必靠感觉，可以按“秒”来练。"
  "建议按以下三种方式之一使用：", size=10.3, after=5, line=1.5)

bullet("**单人录音法**：手机录音，精确计时，先不看示范答案，说完再逐句对照。一套约 10 分钟。")
bullet("**两人互练法**：一人照第四部分的脚本念考官指令并掐表，两人同考；互动题必须两人都开口。")
bullet("**拆件练法**：只练一项。例如今天只做“45 秒准备 + 1 分钟陈述”，连做 5 题，不碰其他环节。")

P("目录", size=11, bold=True, color=NAVY, before=10, after=6,
  ascii_font=SANS_EN, ea_font=CJK_HEAD)

toc = [
    ("第一部分", "考试全景与评分逻辑", "官方流程原文、评分三维度、五条得分要点、每段词数"),
    ("第二部分", "通用底功：语音、结构与救场", "连读重音、四步骨架、卡壳救场的 3 秒句型"),
    ("第三部分", "五项任务专项训练", "自我介绍、朗读 5 篇、追问、陈述 7 题、互动 6 景"),
    ("第四部分", "全真模考", "可直接照读的考官脚本、五套组卷、自己跑模考的方法"),
    ("第五部分", "训练计划与自评", "四周计划、每日 20 分钟、自评量表与记录表、应急策略"),
    ("附录", "词汇与纠错", "六类高频话题的核心词，十条中式表达对照"),
]
for num, title, desc in toc:
    par = doc.add_paragraph()
    pf = par.paragraph_format
    pf.space_before = Pt(7)
    pf.space_after = Pt(1)
    pf.line_spacing = 1.3
    r = par.add_run(num + "   ")
    r.font.size = Pt(9)
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(ACCENT)
    _rfonts(r, SANS_EN, CJK_HEAD)
    r = par.add_run(title)
    r.font.size = Pt(11.5)
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(NAVY)
    _rfonts(r, SANS_EN, CJK_HEAD)
    P(desc, size=9.2, color=SUB, indent=1.55, after=2, line=1.4)

P("", after=6)
tiny("说明：本册依据考试官网公布的《大学英语四级口语考试（CET-SET4）内容及流程》表编制，"
     "任务名称、顺序、准备时间与答题时间均照原文；示范答案为训练用参考，非官方答案。")

# =====================================================================
# 第一部分
# =====================================================================
h1("PART 01", "考试全景与评分逻辑", "the shape of the test")

P("四级口语在计算机上进行：考生面对模拟考官，与另一名考生配对完成五项任务。整场约 10 分钟，"
  "没有任何一段允许你长时间准备——最长的一次准备是互动题的 1 分钟。因此这项考试的真正难点不是“想得多深”，"
  "而是“开口快、句子整、时间准”。", size=10.4, after=8, line=1.55)

timeline([("20 秒", "自我介绍"), ("45 秒准备", "朗读短文"), ("40 秒×2", "回答两问"),
          ("45 秒准备", "个人陈述"), ("1 分钟准备", "两人互动 3 分钟")])

h2("官方流程：五段，五个产出", "1.1")
P("官方那张表规定了每一段的时间与做法。下面把它和“这一段你实际要交付什么”并排放，练的时候两边对照看。",
  size=10.2, after=6, line=1.5)
make_table(
    ["任务", "答题时间", "考试过程（原文）", "你要交付什么"],
    [
        ["热身\n自我介绍", "20 秒 ×2\n依次进行",
         "根据考官指令，每位考生作一个简短的自我介绍。考试时间约 1 分钟。",
         "四句话、约 50 词；最后一句说完就停住"],
        ["任务 1\n短文朗读", "45 秒准备\n1 分钟朗读",
         "考生准备 45 秒后朗读一篇 120 词左右的短文。考试时间约 2 分钟。",
         "120 词读顺：意群清楚、句末降调、55—65 秒"],
        ["任务 2\n简短回答", "40 秒 ×2\n同步进行",
         "考生回答 2 个与朗读短文有关的问题。考试时间约 1 分钟。",
         "两个各 3 句的回答，句句贴原文"],
        ["任务 3\n个人陈述", "45 秒准备\n1 分钟发言",
         "考生准备 45 秒后，根据所给提示作陈述。考试时间约 2 分钟。",
         "一个带具体细节的小故事，约 130 词"],
        ["任务 4\n两人互动", "1 分钟准备\n3 分钟交谈",
         "考生准备 1 分钟后，根据设定的情景和任务进行交谈。考试时间约 4 分钟。",
         "有来有往，每轮推进一个任务点，最后给出决定"],
    ],
    [2.4, 3.0, 6.8, 4.2], size=8.8, first_col_bold=True,
)
tiny("“同步进行”＝两位考生同时对着各自的麦克风说；“依次进行”＝轮流说，另一人须保持安静。")

h2("评分看什么：三个维度", "1.2")
P("成绩以 A/B/C/D 等级呈现（分数线以官方说明为准）。训练时不必猜分数，只看这三列“能做什么”。",
  size=10.2, after=6, line=1.5)
make_table(
    ["维度", "这一档“能做什么”", "没做到会怎样", "训练抓手"],
    [
        ["语言准确性\n与范围", "语音语调基本正确；能用常见词汇与简单句完成交流",
         "词不达意，听者需要反复猜", "每天 10 分钟跟读；5 个句式做替换"],
        ["话语长短与\n连贯性", "能就熟悉话题连续说 5—8 句，有基本衔接",
         "两句就停，只能回答不能叙述", "四步骨架：观点—理由—例子—回扣"],
        ["语言的灵活性\n与适合性", "能回应提问，能完成互动任务",
         "听不懂就沉默，或答非所问", "背 12 个功能句，换内容不换骨架"],
    ],
    [3.4, 6.2, 4.0, 3.0], size=8.9,
)
tiny("表中描述为便于备考的概括，非官方评分细则原文。")

h2("得分要点：五条最容易被忽略的规则", "1.3")
bullet("**流利优先于复杂。** 一个磕绊的长句不如三个干净短句；考官听的是“能不能持续说下去”。")
bullet("**说满时间。** 提前 20 秒静音，等于放弃这一档的上限；宁可多补一句总结。")
bullet("**互动分是“给”出来的。** 提问、回应、接话、确认，都算互动；一个人独白三分钟必然低分。")
bullet("**朗读考节奏，不考演技。** 意群停顿、实词重音、句末降调；读错一个词不要回头重读。")
bullet("**口音不扣分，含糊才扣分。** 不必模仿英音美音，务必把词尾 -s、-ed 和辅音尾说清楚。")

h2("每一段该说多少词", "1.4")
P("把“说满时间”变成可数的目标：按每分钟约 120 词估算，先用这个数练，再用录音校准。",
  size=10.2, after=6, line=1.5)
make_table(
    ["段落", "时长", "建议词数", "大约句数", "要点"],
    [
        ["自我介绍", "20 秒", "45—55 词", "4—5 句", "每句不超过 12 词，尾句必须说完"],
        ["短文朗读", "1 分钟", "120 词（原文）", "8—10 句", "55—65 秒读完，留几秒收尾"],
        ["简短回答", "40 秒", "55—70 词", "3 句", "每句带一个文中细节"],
        ["个人陈述", "1 分钟", "120—140 词", "7—9 句", "四步骨架各占一到两句"],
        ["两人互动", "3 分钟", "350—450 词（两人合计）", "20—25 轮", "每轮 2—3 句，说完就抛回去"],
    ],
    [2.8, 2.4, 4.6, 3.2, 3.4], size=8.8, first_col_bold=True,
)
tiny("校准方法：录 1 分钟陈述并数词数。多数人第一次只有 90 词左右——不是没内容，而是停顿太多。")

# =====================================================================
# 第二部分
# =====================================================================
h1("PART 02", "通用底功：语音、结构与救场", "the shared foundation")

P("五项任务共用一套底功：把词连起来、把话搭起来、卡住时把自己救回来。每天 15 分钟，两周即可见效。",
  size=10.4, after=8, line=1.55)

h2("把词连起来：四项语音微技能", "2.1")
make_table(
    ["技能与规则", "例子", "怎么练"],
    [
        ["辅音＋元音连读\n前词以辅音结尾、后词以元音开头，合成一个音节",
         "take it easy → /teɪk‿ɪt‿ˈiːzi/；an hour → /ən‿ˈaʊə/",
         "把句子当一列火车，只在标点处停"],
        ["失去爆破\n爆破音后接辅音，只做口型不送气",
         "next day → /neks deɪ/；good book → /gʊb bʊk/",
         "慢速做口型三遍，再正常速读"],
        ["句子重音\n实词重读，虚词弱读，对比信息加重",
         "I didn't SAY he was wrong, I said he was LATE.",
         "每句只挑 2—3 个词重读，其余放轻"],
        ["语调走向\n陈述与特殊疑问降调；列举前升后降",
         "We need bread↗, milk↗ and eggs↘. / Are you ready↗?",
         "跟读时用手势画升降线"],
    ],
    [5.0, 6.8, 4.6], size=8.5, first_col_bold=False,
)
tiny("训练动作：任选一篇朗读材料，先做“只连读”的一遍，再做“只重音”的一遍，最后合成正常语速的一遍。")

h2("把话搭起来：四步骨架", "2.2")
make_table(
    ["步骤", "作用", "可直接用的句子", "句数"],
    [
        ["① 立场", "第一句就给结论，不要铺垫", "I'd like to talk about ... / The one I remember most is ...", "1 句"],
        ["② 理由", "两个理由，用 first / second 标号", "The first reason is ... / What matters more is ...", "2 句"],
        ["③ 例子", "一个具体的人、事、时间、数字", "For example, last term I ... / Once, in my first month ...", "2 句"],
        ["④ 回扣", "一句收束，回答“所以呢”", "So that's why ... / That's the part that stayed with me.", "1 句"],
    ],
    [1.9, 4.1, 8.6, 1.8], size=8.5, first_col_bold=True,
)
tiny("写提纲时只写“名词”不写句子：例如“高三物理老师 / 他不看课本 / 我等了一分钟”。写完整句子会花光 45 秒。")

h2("卡住时怎么救：3 秒句型", "2.3")
P("卡壳不可避免，沉默才致命。以下句子各花 2—3 秒，却能让思路接上，而且听上去是“在想”，不是“不会”。",
  size=10.2, after=6, line=1.5)
card([
    ("b", "**争取时间**：That's a good question. / Well, let me think for a second. / Let me put it this way."),
    ("b", "**换个说法**：What I mean is ... / In other words, ... / To put it simply, ..."),
    ("b", "**降低难度**：I can't speak for everyone, but in my case ... / I'm not an expert, but ..."),
    ("b", "**承认不会（仍拿分）**：I don't know the exact figure, but I'd guess ... / I've never thought about it, but my first reaction is ..."),
    ("b", "**把自己拉回主线**：Anyway, the main point is ... / Coming back to your question ..."),
], label="RESCUE KIT", bg="F4F8FA", bd="D6E2EA", accent="3F6E8A")

h2("跟读三遍法：同一段材料练三次", "2.4")
P("语音不是靠“多读”提高的，而是靠同一段材料的三遍不同练法。每天 10 分钟，材料直接用第三部分的任意一篇短文。",
  size=10.2, after=6, line=1.5)
make_table(
    ["第几遍", "做什么", "注意", "用时"],
    [
        ["第一遍\n只听连读", "不看文本，落后半句跟读，让连读和弱读自然带过去",
         "听不清的地方含糊带过，不要停下来", "3 分钟"],
        ["第二遍\n只标重音", "看文本，在每句 2—3 个词下面画横线",
         "重读的应是实词，不是 the / of / to", "3 分钟"],
        ["第三遍\n合成录音", "正常语速读一遍并录音，回听只挑一个毛病",
         "只改一个，改完再录一遍", "4 分钟"],
    ],
    [2.4, 7.2, 4.6, 2.2], size=8.6, first_col_bold=True,
)

h2("顺带修掉：八组易混音", "2.5")
P("中式口音最容易被听出来的不是“音标不会”，而是几组对立音合并。挑两组今天练，能立刻听出区别。",
  size=10.2, after=6, line=1.5)
make_table(
    ["音对", "最小对立", "音对", "最小对立"],
    [
        ["/ɪ/ — /iː/", "ship — sheep", "/æ/ — /e/", "bad — bed"],
        ["/θ/ — /s/", "think — sink", "/v/ — /w/", "very — wary"],
        ["/r/ — /l/", "rice — lice", "/n/ — /ŋ/", "thin — thing"],
        ["/tʃ/ — /ʃ/", "cheap — sheep", "/eə/ — /ɪə/", "hair — here"],
    ],
    [3.0, 5.2, 3.0, 5.2], size=8.6,
)
tiny("练法：每对读五遍，第五遍放进句子里——I need a ship, not a sheep. 句子能说对，才算真的会。")

# =====================================================================
# 第三部分
# =====================================================================
h1("PART 03", "五项任务专项训练", "task by task")

P("五项任务共享一个特点：短。20 秒、40 秒、1 分钟——每一段都不足以“展开”，只够“说清楚”。"
  "所以下面每一节只解决一件事：这一段里，先说哪句，后说哪句，什么时候停。", size=10.4, after=8, line=1.55)

# --- 3.1
h2("热身：20 秒自我介绍", "3.1")
tiny("对应流程：热身｜每位考生发言 20 秒（依次进行）｜本段约 1 分钟")
P("20 秒大约 45—55 个词。四句话即可：身份、专业（附一句解释）、一个具体兴趣、一句收尾。"
  "不要背整段范文，只背这四个“槽位”，临场填词。", size=10.2, after=6, line=1.5)
make_table(
    ["槽位", "套句"],
    [[a, b] for a, b in D4.SELF_INTRO["template"]],
    [3.2, 13.2], size=8.9,
)
quote(D4.SELF_INTRO["model"], label="示范答案 · 约 52 词 / 20 秒")
small_label("训练提示")
for t in D4.SELF_INTRO["tips"]:
    bullet(t, size=9.9)

# --- 3.2
h2("任务 1：短文朗读（45 秒准备 + 1 分钟朗读）", "3.2")
tiny("对应流程：准备 45 秒后朗读一篇 120 词左右的短文｜两位考生同步进行")
P("45 秒准备时间不要通读全文。按下面三步，正好用完：", size=10.2, after=4, line=1.5)
numbered("**10 秒扫结构**：看每句首词，判断是“描述—举例—结论”还是“过去—现在—变化”。", 1)
numbered("**20 秒标意群**：在逗号、分号、从句前画竖线，确定在哪里换气；长句至少切两刀。", 2)
numbered("**15 秒挑难词**：只挑 2—3 个可能读错的词，默念一遍，不要试图查所有生词。", 3)
P("朗读时三条硬规则：读错不回头、句末必降调、速度比平时慢一档。120 词用 55—65 秒读完最稳，"
  "剩下几秒安静收尾，不要补话。", size=10.2, before=6, after=8, line=1.5)

for idx, ps in enumerate(D4.READING, start=1):
    h3(ps["title"], "3.2." + str(idx))
    card([("en", ps["text"])], label="READING PASSAGE", bg="FBF9F5")
    small_label("朗读要点")
    for f in ps["focus"]:
        bullet(f, size=9.7, after=1.8)
    P("结构线：" + "  →  ".join(ps["structure"]), size=9.4, color=SUB, before=4, after=5, line=1.4)
    small_label("与短文相关的问题（任务 2 预演）")
    for qi, (q, a) in enumerate(ps["questions"], start=1):
        pq = P("", size=10, after=2, keep=True)
        r = pq.add_run("Q" + str(qi) + "  ")
        r.bold = True
        r.font.size = Pt(9.6)
        r.font.color.rgb = RGBColor.from_string(ACCENT)
        _rfonts(r, SANS_EN, CJK_BODY)
        add_runs(pq, q, size=10, bold=True, color="2F4A63")
        quote(a, label="A" + str(qi) + "  参考答案（40 秒 / 约 60 词）", size=9.9)

h3("朗读自测清单：每次录完打一遍", "3.2.6")
make_table(
    ["检查项", "合格标准", "我"],
    [
        ["意群停顿", "每句停 1—2 次，不在词组中间断气", "□"],
        ["句末语调", "陈述句降调，列举最后一项降调", "□"],
        ["重音位置", "每句 2—3 个实词重读，虚词放轻", "□"],
        ["词尾清晰", "-s、-ed、复数、过去式都读出来", "□"],
        ["速度", "120 词用 55—65 秒，全程匀速", "□"],
        ["失误处理", "读错立刻往下，没有回头重读", "□"],
    ],
    [3.2, 11.2, 2.0], size=8.9, first_col_bold=False,
)

# --- 3.3
h2("任务 2：简短回答（每题 40 秒）", "3.3")
tiny("对应流程：回答 2 个与朗读短文有关的问题｜两位考生同步进行")
P("这两个问题只考一件事：你有没有读懂刚才那段话。所以答案必须“贴原文”，不要展开成议论文。"
  "40 秒约 55—70 词，三句话足够：直接答—引用细节—一句总结。", size=10.2, after=6, line=1.5)
make_table(
    ["句子位置", "功能", "模板"],
    [
        ["第 1 句", "直接回答（判断 / 原因 / 态度）", "He likes it because ... / Yes, and the reason is simple: ..."],
        ["第 2 句", "给出文中细节，证明读懂了", "The passage says that ... / For example, it mentions ..."],
        ["第 3 句", "一句收束，避免戛然而止", "So the point is not X but Y. / That's what makes it work."],
    ],
    [2.2, 5.6, 8.6], size=8.9, first_col_bold=True,
)
P("常见失分：只答一个词、复述整段、把问题听成另一个问题。听不清可以礼貌请考官重复："
  "“Sorry, could you say that again, please?”——不扣分，但最多用一次。", size=9.9, before=5, after=6, line=1.5)

# --- 3.4
h2("任务 3：个人陈述（45 秒准备 + 1 分钟）", "3.4")
tiny("对应流程：准备 45 秒后根据所给提示作陈述｜每位考生 1 分钟｜两位考生同步进行")
P("1 分钟约 120—140 词。45 秒准备时间只够写三个关键词，所以务必用固定提纲："
  "**① 是什么 ② 一件具体的事 ③ 对我的影响**。写完三个词就开始说，不要打草稿。", size=10.2, after=6, line=1.5)
card([
    ("lab", "45 秒准备卡（照这个格式只写三个词）"),
    ("p", "① ____________　　② ____________　　③ ____________"),
    ("p", "开口第一句固定用：The one I'd like to talk about is ... / I want to talk about ..."),
    ("p", "中间必须有一句具体细节：时间、地点、数字、原话。没有细节，1 分钟会空。"),
    ("p", "最后一句固定回扣：So that's why ... / That's the part that stayed with me."),
], label="PREP CARD", bg="F4F8FA", bd="D6E2EA", accent="3F6E8A")

STATEMENT_TOPICS = ["影响我最深的老师", "时间管理", "一次艰难的选择", "该不该做兼职",
                    "想改掉的一个习惯", "我常去的一个地方", "手机里最有用的 App"]

for idx, s in enumerate(D4.STATEMENTS, start=1):
    h3("陈述题 " + str(idx) + "：" + STATEMENT_TOPICS[idx - 1], "3.4." + str(idx))
    card([("p", s["prompt"])], label="PROMPT", bg="FBF9F5")
    small_label("45 秒提纲")
    for i, o in enumerate(s["outline"], start=1):
        numbered(o, i, size=9.7)
    quote(s["model"], label="示范答案 · 约 130 词 / 1 分钟")

# --- 3.5
h2("任务 4：两人互动（1 分钟准备 + 3 分钟交谈）", "3.5")
tiny("对应流程：准备 1 分钟后，根据设定情景与任务交谈｜两位考生互动 3 分钟")
P("互动题的分数不完全由你说得多好决定，而由“你们两个人是否真的在谈”。三条铁律："
  "**每轮必须先回应对方**（接一句再转）、**每 20—30 秒推进一个任务点**、**最后 15 秒必须收尾并给出决定**。",
  size=10.2, after=6, line=1.5)
make_table(
    ["轮次", "你要做的", "可用句"],
    [
        ["第 1 轮\n0—30 秒", "打招呼、复述任务、提出第一个方案", "Shall we start with ...? / I was thinking we could ..."],
        ["第 2—5 轮", "回应＋补充＋比较，每轮推进一个任务点", "That works for me, but what about ...? / I see your point. Still, ..."],
        ["第 6—8 轮", "解决分歧，给出折中方案", "What if we ...? / We could split it: you do A, I do B."],
        ["最后 15 秒", "总结＋确认分工＋结束", "So we've agreed on ... I'll ... and you'll ..."],
    ],
    [2.8, 7.4, 6.2], size=8.9, first_col_bold=True,
)

for idx, it in enumerate(D4.INTERACTIONS, start=1):
    h3("情景 " + str(idx) + "：" + it["scenario"], "3.5." + str(idx))
    card([("p", it["card"])], label="SITUATION CARD", bg="FBF9F5")
    small_label("要完成的任务")
    for t in it["tasks"]:
        bullet(t, size=9.7, after=1.8)
    small_label("功能句")
    make_table(["功能", "说法"], [[a, b] for a, b in it["useful"]], [2.6, 13.8], size=8.9)
    small_label("示范对话")
    dialogue(it["dialogue"])
    P("", after=2)

# =====================================================================
# 第四部分 模考
# =====================================================================
h1("PART 04", "全真模考", "read it aloud, hold the clock")

P("以下脚本可以两人直接使用：一人念【考官】部分并掐表，一人（或两人）当考生。"
  "不用改词，官方流程本来就是这样推进的；括号里的中文是操作提示，不必念出来。",
  size=10.4, after=8, line=1.55)

h2("全流程脚本（约 10 分钟）", "4.1")
tiny("两位考生同时在场；【考官】＝念脚本的人或考场系统。中间不要暂停，错了也往下走。")
make_table(
    ["环节", "时长", "考官指令（照读）", "考生动作"],
    [
        ["候考", "—", "Good morning. Please check your microphone. Can you hear me clearly?",
         "答一句 “Yes, I can hear you.”，测音量"],
        ["热身", "20 秒 ×2",
         "Now let's begin. In this task, you are to introduce yourself briefly. Candidate A, you have 20 seconds. Please start.",
         "四句话；说完停住，等 B 说完"],
        ["任务 1\n准备", "45 秒",
         "Now you will read a passage. You have 45 seconds to prepare. The passage is on your screen.",
         "扫结构、标意群、挑 2—3 个难词"],
        ["任务 1\n朗读", "1 分钟 ×2",
         "Now please read the passage aloud. Candidate A, please start. (1 分钟后) Thank you. Candidate B, please.",
         "55—65 秒读完；不回头重读"],
        ["任务 2", "40 秒 ×2",
         "Now please answer the two questions on the screen. Candidate A, you have 40 seconds for each question.",
         "三句话：直接答、引细节、收一句"],
        ["任务 3\n准备", "45 秒",
         "In this task, you are to make a statement based on the prompt. You have 45 seconds to prepare.",
         "只写三个关键词，不打草稿"],
        ["任务 3\n陈述", "1 分钟 ×2",
         "Candidate A, you have one minute. Please start. (1 分钟后) Thank you. Candidate B, please.",
         "约 130 词；最后一句必须说完"],
        ["任务 4\n准备", "1 分钟",
         "Now you will talk with each other about the situation on the screen. You have one minute to prepare.",
         "两人迅速分工：谁开场、谁总结"],
        ["任务 4\n互动", "3 分钟",
         "Now please start your discussion. You have three minutes. (2 分 45 秒) You have 15 seconds left.",
         "每轮先回应再推进；最后 15 秒收尾"],
        ["结束", "—", "That is the end of the test. Thank you. Goodbye.", "道谢，离场"],
    ],
    [2.2, 2.2, 8.2, 3.8], size=8.5,
)

h2("同伴配合要点", "4.2")
bullet("互动环节如果对方沉默超过 3 秒，立刻接话：“So, what do you think about ...?”——救场也是加分项。", size=9.9)
bullet("对方说错或卡住时不要纠正、不要抢话，用 “Right, and ...?” 把它接过去。", size=9.9)
bullet("两人都不要长时间独白；一旦发现自己说了 4 句以上，抛一个问题给对方。", size=9.9)
bullet("朗读与陈述是“同步进行”的，旁边同伴的声音会干扰你：练的时候就把耳机戴上，只跟自己的麦克风说话。", size=9.9)

h2("五套组卷：不用另找题", "4.3")
P("下表把第三部分的材料直接组成五套完整题目。每套按“热身→朗读→两问→陈述→互动”的顺序走一遍，"
  "正好 10 分钟；第六、第七个陈述题与互动情景可替换进来，避免背答案。", size=10.2, after=6, line=1.5)
make_table(
    ["套", "短文朗读", "个人陈述", "两人互动", "用时"],
    [
        ["第 1 套", "3.2.1 图书馆的十点", "3.4.1 影响我的老师", "3.5.1 周末近郊一日游", "约 10 分钟"],
        ["第 2 套", "3.2.2 周六上午的志愿课", "3.4.2 时间管理", "3.5.2 挑生日礼物", "约 10 分钟"],
        ["第 3 套", "3.2.3 二十岁学做饭", "3.4.4 该不该做兼职", "3.5.4 暑期支教", "约 10 分钟"],
        ["第 4 套", "3.2.4 一座骑车的城市", "3.4.3 一次艰难的选择", "3.5.3 课堂展示分工", "约 10 分钟"],
        ["第 5 套", "3.2.5 为什么带笔记本", "3.4.7 最有用的 App", "3.5.5 每周英语角", "约 10 分钟"],
        ["备选", "任一篇", "3.4.5 想改掉的习惯／3.4.6 常去的地方", "3.5.6 三周复习计划", "—"],
    ],
    [1.8, 4.6, 4.4, 4.4, 1.8], size=8.8, center_first=True,
)

h2("自己怎么跑完一场模考", "4.4")
numbered("**掐表要狠**：用手机计时器，每段响铃立即停。真实考场不会因为你没说完就延长时间。", 1)
numbered("**先录后评**：整场录下来，当天不评价，隔 24 小时再听——那时你才听得见自己的问题。", 2)
numbered("**只改一处**：每场只挑一个最明显的问题（如句末全升调、每句都以 and 开头），下场只盯这一处。", 3)
numbered("**换角色再跑一遍**：念考官脚本的人会更快记住流程，也就更知道每一段该说什么。", 4)
numbered("**错题重说**：把最差的一题单独抽出来，隔天重录一遍；这是投入产出比最高的练习。", 5)

# =====================================================================
# 第五部分 计划与自评
# =====================================================================
h1("PART 05", "训练计划与自评", "four weeks, then measure")

P("下面这张表按“先修底功、再攻单项、最后整合”排。每天 30—40 分钟，四周足够把五个任务的流程走顺。"
  "如果时间紧，先做第二周和第四周。", size=10.4, after=8, line=1.55)

h2("四周训练计划", "5.1")
make_table(
    ["周次", "重点", "每日任务（约 35 分钟）", "周末检测"],
    [
        ["第 1 周", "语音与朗读",
         "10 分钟跟读（连读＋重音）／15 分钟朗读 1 篇并录音／10 分钟回听标问题",
         "5 篇中任选 2 篇，能 55—65 秒读完不卡"],
        ["第 2 周", "自我介绍与陈述",
         "5 分钟自我介绍（换 3 种开头）／20 分钟陈述 2 题（45 秒准备＋1 分钟）／10 分钟回听",
         "6 个陈述题全部过一遍，每题都能说出 3 个关键词"],
        ["第 3 周", "追问与互动",
         "10 分钟两问（每题 40 秒）／20 分钟互动 1 景（两人或自问自答）／5 分钟功能句替换",
         "互动能连续 3 分钟，且最后给出决定"],
        ["第 4 周", "整合与纠错",
         "隔天一次全真模考；非模考日只做“错题重说”，把上周最差的一题重录一遍",
         "两次模考对比，只盯一个指标是否改善"],
    ],
    [1.8, 2.8, 8.4, 3.4], size=8.8, first_col_bold=True,
)

h2("每日 20 分钟微训练（没时间时的最小方案）", "5.2")
make_table(
    ["时段", "内容", "目的"],
    [
        ["第 1—5 分钟", "影子跟读：选 1 分钟音频，落后半句跟读，不看文本", "练节奏与连读，不练理解"],
        ["第 6—10 分钟", "任选 1 题，45 秒准备 + 1 分钟说，录音", "练“准备—开口”的转换速度"],
        ["第 11—15 分钟", "回听，只数三样：停顿次数、重复词、句末语调", "把模糊的“说不好”变成可数的指标"],
        ["第 16—20 分钟", "把刚才那题重说一遍，只改一个问题", "形成“改一处”的习惯"],
    ],
    [3.0, 8.6, 4.8], size=8.9, first_col_bold=True,
)

h2("录音自评量表", "5.3")
P("每次模考后按 1—5 分打分，写在最后一列。分数不重要；重要的是同一维度连续两周不动，就该换练法。",
  size=10.1, after=6, line=1.5)
make_table(
    ["维度", "5 分（可冲 A）", "3 分（及格线附近）", "1—2 分（需专项）", "得分"],
    [
        ["流利度", "全程无长停顿；卡壳能用 3 秒句型接上",
         "有停顿，但意思能说完", "多次超过 5 秒的沉默或反复重来", ""],
        ["语音", "意群清楚，实词重音准，句末降调自然",
         "个别词读错，不影响理解", "重音乱、句末全升，听者需猜", ""],
        ["词汇与句式", "有具体动词与搭配，句式有变化",
         "以常见词为主，偶有中式表达", "只有 I think / very / good 反复使用", ""],
        ["结构", "有明确开头—展开—回扣",
         "有开头结尾，中间靠 and 连接", "想到哪说到哪，无收束", ""],
        ["互动", "主动提问、回应、推进、共同收尾",
         "能回应，但少主动提问", "各说各话，或长时间沉默", ""],
        ["时间控制", "误差 5 秒以内，说满且不超时",
         "略短或略长，但不至于被打断", "常提前 20 秒结束或严重超时", ""],
    ],
    [2.6, 4.6, 4.2, 4.2, 1.4], size=8.4,
)
tiny("记录示例：第 2 周｜流利 3｜语音 2｜词汇 3｜结构 2｜互动 3｜时间 4 → 下周只练“语音：句末降调”。")

h2("模考记录表", "5.4")
P("每跑完一场填一次，一分钟就够。四周后你会看到哪一维度原地不动——那一项才需要换练法。评分参照 5.3 的量表。",
  size=10.2, after=6, line=1.5)
make_table(
    ["日期", "套次", "流利", "语音", "词汇", "结构", "互动", "时间", "一句话复盘"],
    [[ " ", "第 ", " ", " ", " ", " ", " ", " ", " "] for _ in range(6)],
    [1.9, 1.6, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 4.1], size=8.6,
)
tiny("“一句话复盘”只写一个可执行的动作，例如“下次句末降调”。")

h2("应急策略：六种最可能发生的意外", "5.5")
card([
    ("b", "**没听懂问题**：Sorry, could you say that again? / Do you mean ...? —— 复述一遍确认，比乱答好。"),
    ("b", "**完全没想法**：从“身边最小的例子”开始：Last week I ... 具体例子能自然引出观点。"),
    ("b", "**同伴不说话**：主动分配：What do you think about the first part? I'll take the second."),
    ("b", "**同伴抢话**：不争抢，等半句，用 Right, and 接上，再补自己的点。"),
    ("b", "**说错了想改**：不要反复 Sorry, I mean；用 What I meant is ... 一次带过，继续往下。"),
    ("b", "**时间没到就说完了**：加一句限定或例子：For example ... / That's true at least in my case, because ..."),
], label="EMERGENCY", bg=CARD_BG)

h2("考前问答：六个常被问到的问题", "5.6")
card([
    ("b", "**两个考生水平差很多，会互相影响吗？** 不会。评分按个人，考官听的是你自己那一路声音；"
          "同伴沉默时你主动提问，反而给“互动”加分。"),
    ("b", "**麦克风有杂音、听不清考官怎么办？** 马上说 Sorry, the sound is not clear. Could you check it? "
          "考场允许调试，不要硬撑。"),
    ("b", "**题目没听清，能再问一遍吗？** 可以，但只用一次：Sorry, could you say that again, please? "
          "同一段里问两次会扣灵活性。"),
    ("b", "**说错了能整段重来吗？** 不能，也没必要。用 What I meant is ... 改一句就往下走，重来只会打乱时间。"),
    ("b", "**时间到了还没说完怎么办？** 考官会打断，不扣分。所以要主动在最后 10 秒收尾，而不是等被切断。"),
    ("b", "**两个人同时说话（同步进行）会互相干扰吗？** 会。练的时候就戴耳机，只对自己的麦克风说，"
          "先习惯旁边有人说话。"),
], label="FAQ", bg="F4F8FA", bd="D6E2EA", accent="3F6E8A")

# =====================================================================
# 附录
# =====================================================================
h1("APPENDIX", "附录：词汇与纠错", "reference")

h2("话题词汇与句型", "A")
P("考场上的词汇不需要多，需要“拿得出”。每题准备时先想三个词，说的时候围绕这三个词展开，"
  "比背一长串同义词更有效。下表按四级陈述与互动的常见话题分类。", size=10.4, after=6, line=1.55)

topics = [
    ("校园", "curriculum, elective, scholarship, dormitory, canteen, deadline, group work, attendance",
     "The best course I took was the one nobody told me to take."),
    ("习惯与时间", "routine, distraction, procrastinate, priority, schedule, willpower, shortcut",
     "I stopped trying to find time and started putting it in the calendar."),
    ("人际", "roommate, acquaintance, conflict, compromise, apology, trust, keep in touch",
     "We agreed to say the small thing in the first week, not the tenth."),
    ("科技", "app, algorithm, screen time, notification, privacy, digital divide, automate",
     "The tool is not the problem; the habit it replaces is."),
    ("工作", "internship, part-time job, workload, teamwork, promotion, work-life balance",
     "A job without feedback is a job without a future."),
    ("城市与出行", "commute, public transport, shared bike, green space, cost of living, crowd",
     "A city is judged by how it treats people who cannot drive."),
]
make_table(
    ["话题", "核心词（选 3 个用熟）", "可直接用的句子"],
    [[t, w, "“" + s + "”"] for t, w, s in topics],
    [2.2, 8.0, 6.2], size=8.6, first_col_bold=True,
)

h2("中式表达纠错：十条高频", "B")
P("这十句几乎每场都能听到。不必背语法解释，只要把左边那一列换掉——考场上一句顺口的短句，"
  "胜过一句犹豫的长句。", size=10.2, after=6, line=1.5)
make_table(
    ["常见说法", "改为", "原因"],
    [
        ["I very like it.", "I really like it. / I like it a lot.", "very 不能直接修饰动词"],
        ["I very agree with you.", "I completely agree. / I couldn't agree more.", "同上，agree 是动词"],
        ["Open the light.", "Turn on the light.", "固定搭配是 turn on / off"],
        ["I have a question want to ask you.", "Can I ask you a question?", "两个谓语不能直接相连"],
        ["How to say this in English?", "How do you say this in English?", "疑问句需要助动词"],
        ["I will go to abroad.", "I will go abroad.", "abroad 是副词，不加 to"],
        ["According to my opinion ...", "In my opinion ... / From my point of view ...", "according to 后接来源"],
        ["I think it is not a good idea.", "I don't think it's a good idea.", "否定前移更自然"],
        ["My English is very poor.", "My English is still improving. / I'm working on it.", "自我贬低会拉低印象分"],
        ["It is very delicious.", "It's delicious.", "delicious 已是极限形容词"],
    ],
    [5.4, 6.2, 4.8], size=8.8,
)
tiny("练法：把这十句写在便签上，每次开口前扫一眼；连续三场模考不再出现其中任何一句，就算过关。")

P("", after=6)
P("最后一句建议", size=10.5, bold=True, color=NAVY, before=10, after=4,
  ascii_font=SANS_EN, ea_font=CJK_HEAD)
P("口语不是想清楚了才说，而是说着想着清楚。表上每一段时间都很短，短到你没有资格犹豫——"
  "这恰恰是它的好处：它逼你先把嘴张开。把五个任务各练二十遍，比背两百个句型更有用。",
  size=10.4, after=10, line=1.6, color="2F4A63")

p = P("", after=0)
rule(p, color=LINE, sz=4, space=8)
P("本册依据考试官网公布的《大学英语四级口语考试（CET-SET4）内容及流程》表编制；任务名称、顺序、"
  "准备时间与答题时间照原文。示范答案与练习题均为训练用材料，非官方试题。",
  size=8.2, color=SUB, before=4, line=1.4)

# 小表整表不跨页：除最后一行外，所有单元格段落设“与下段同页”
for t in doc.tables:
    if 1 < len(t.rows) <= 8:
        for row in t.rows[:-1]:
            for cell in row.cells:
                for par in cell.paragraphs:
                    par.paragraph_format.keep_with_next = True

# 标题（及紧随的一行说明）与下表同页，避免“标题在页底、表在次页”
from docx.text.paragraph import Paragraph as _Par
body = list(doc.element.body.iterchildren())
for idx, el in enumerate(body):
    if el.tag != qn("w:tbl"):
        continue
    chain = []
    j = idx - 1
    while j >= 0 and body[j].tag == qn("w:p") and len(chain) < 2:
        chain.append(body[j])
        j -= 1
    if chain and any(chain[0] is e for e in HEADING_P):
        _Par(chain[0], doc).paragraph_format.keep_with_next = True
    elif len(chain) >= 2 and any(chain[1] is e for e in HEADING_P):
        _Par(chain[0], doc).paragraph_format.keep_with_next = True

out = "四级口语训练手册.docx"
doc.save(out)

for ps in D4.READING:
    print(ps["title"], len(ps["text"].split()), "words")
for s in D4.STATEMENTS:
    print("statement", len(s["model"].split()), "words")
print("saved", out)
