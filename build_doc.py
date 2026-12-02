# -*- coding: utf-8 -*-
"""生成《计算机导论·期末重点（第2～4章）详细讲解》Word 文档。"""
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = r"C:\Users\li091\Desktop\计算机导论_期末重点_第2-4章.docx"
ALT = r"C:\Users\li091\Desktop\计算机导论_期末重点与练习_第2-4章.docx"

BODY_ASCII = "Calibri"
BODY_EA = "宋体"
HEAD_FONT = "微软雅黑"
CODE_FONT = "Consolas"

C_H1 = RGBColor(0x1F, 0x3B, 0x63)
C_H2 = RGBColor(0x1F, 0x5C, 0x99)
C_H3 = RGBColor(0x33, 0x33, 0x33)
C_TIP = RGBColor(0x9A, 0x5B, 0x00)
C_GRAY = RGBColor(0x66, 0x66, 0x66)

USABLE = 16.6  # cm，A4 减去左右页边距

# ---------------------------------------------------------------- 基础工具

PPR_AFTER_PBDR = (
    "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap",
    "w:overflowPunct", "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN",
    "w:bidi", "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind",
    "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc",
    "w:textDirection", "w:textAlignment", "w:textboxTightWrap", "w:outlineLvl",
    "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange",
)
PPR_AFTER_SHD = PPR_AFTER_PBDR[1:]


def fmt(run, size=10.5, bold=False, font=BODY_ASCII, ea=BODY_EA,
        color=None, italic=False):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font)
    rFonts.set(qn("w:hAnsi"), font)
    rFonts.set(qn("w:eastAsia"), ea)
    return run


TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")


def rich(p, text, size=10.5, color=None, bold=False):
    """解析 **加粗** 与 `等宽` 标记并写入段落。"""
    for part in TOKEN.split(text):
        if not part:
            continue
        if len(part) > 4 and part.startswith("**") and part.endswith("**"):
            fmt(p.add_run(part[2:-2]), size=size, bold=True, color=color)
        elif len(part) > 2 and part.startswith("`") and part.endswith("`"):
            fmt(p.add_run(part[1:-1]), size=size - 0.5, font=CODE_FONT, color=color)
        else:
            fmt(p.add_run(part), size=size, bold=bold, color=color)
    return p


def shade_p(p, fill, border=None, border_color="D0D7DE", border_sz="18"):
    pPr = p._p.get_or_add_pPr()
    if border:
        pbdr = OxmlElement("w:pBdr")
        el = OxmlElement("w:" + border)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), border_sz)
        el.set(qn("w:space"), "6")
        el.set(qn("w:color"), border_color)
        pbdr.append(el)
        pPr.insert_element_before(pbdr, *PPR_AFTER_PBDR)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.insert_element_before(shd, *PPR_AFTER_SHD)


def para(text, size=10.5, first_line=True, space_after=6, align=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.35
    if first_line:
        pf.first_line_indent = Pt(size * 2)
    if align is not None:
        p.alignment = align
    rich(p, text, size=size)
    return p


def bullet(text, level=1, size=10.5):
    style = "List Bullet" if level == 1 else ("List Bullet 2" if level == 2 else "List Bullet 3")
    p = doc.add_paragraph(style=style)
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.3
    rich(p, text, size=size)
    return p


def numbered(idx, text, size=10.5, indent=0.75):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(indent)
    pf.first_line_indent = Cm(-indent)
    pf.space_before = Pt(0)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.3
    fmt(p.add_run(f"{idx}. "), size=size, bold=True)
    rich(p, text, size=size)
    return p


def h1(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(20)
    pf.space_after = Pt(10)
    pf.keep_with_next = True
    fmt(p.add_run(text), size=17, bold=True, font=HEAD_FONT, ea=HEAD_FONT, color=C_H1)
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    el = OxmlElement("w:bottom")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), "12")
    el.set(qn("w:space"), "4")
    el.set(qn("w:color"), "1F3B63")
    pbdr.append(el)
    pPr.insert_element_before(pbdr, *PPR_AFTER_PBDR)
    return p


def h2(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(14)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    fmt(p.add_run(text), size=13, bold=True, font=HEAD_FONT, ea=HEAD_FONT, color=C_H2)
    return p


def h3(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(9)
    pf.space_after = Pt(4)
    pf.keep_with_next = True
    fmt(p.add_run(text), size=11, bold=True, font=HEAD_FONT, ea=HEAD_FONT, color=C_H3)
    return p


def tip(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.35)
    pf.space_before = Pt(5)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.3
    shade_p(p, "FFF8E6", border="left", border_color="E8A33D", border_sz="24")
    fmt(p.add_run("考点提示："), size=9.5, bold=True, color=C_TIP)
    rich(p, text, size=9.5)
    return p


def code_block(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.5)
    pf.right_indent = Cm(0.3)
    pf.space_before = Pt(4)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.15
    pf.keep_together = True
    shade_p(p, "F3F5F8", border="left", border_color="9AA7B8", border_sz="18")
    lines = text.strip("\n").split("\n")
    for i, line in enumerate(lines):
        r = fmt(p.add_run(line if line else " "), size=8.5, font=CODE_FONT, ea="宋体")
        if i < len(lines) - 1:
            r.add_break()
    return p


def gap(pts=2):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    fmt(p.add_run(""), size=pts)
    return p


def table(header, rows, widths, size=9, header_fill="DCE6F1"):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    scale = USABLE / sum(widths)

    hdr = t.rows[0]
    hdr.height = Cm(0.64)
    for i, htext in enumerate(header):
        cell = hdr.cells[i]
        cell.width = Cm(widths[i] * scale)
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), header_fill)
        tcPr.append(shd)
        cell.vertical_alignment = 1
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        fmt(p.add_run(htext), size=size, bold=True, color=C_H1)

    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].width = Cm(widths[i] * scale)
            cells[i].vertical_alignment = 1
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.2
            if i == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            rich(p, str(val), size=size)

    # 行内不拆分；整表尽量不跨页
    for ri, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.insert_element_before(
            OxmlElement("w:cantSplit"),
            "w:trHeight", "w:tblHeader", "w:tblCellSpacing", "w:jc", "w:hidden",
            "w:ins", "w:del", "w:trPrChange",
        )
        if ri < len(t.rows) - 1:
            for cell in row.cells:
                for para in cell.paragraphs:
                    para.paragraph_format.keep_with_next = True

    gap(6)
    return t


def callout_box(lines, fill="EEF4FA", border_color="4A7DB5"):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    cell = t.rows[0].cells[0]
    cell.width = Cm(USABLE)
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)
    first = True
    for text in lines:
        p = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.3
        rich(p, text, size=9.5)
    gap(6)


def add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for el, attr, txt in (
        ("w:fldChar", "begin", None),
        ("w:instrText", None, " PAGE "),
        ("w:fldChar", "end", None),
    ):
        e = OxmlElement(el)
        if attr:
            e.set(qn("w:fldCharType"), attr)
        if txt:
            e.set(qn("xml:space"), "preserve")
            e.text = txt
        run._r.append(e)
    fmt(run, size=9, color=C_GRAY)


# ---------------------------------------------------------------- 文档初始化

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.2)
sec.right_margin = Cm(2.2)
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(2.0)

normal = doc.styles["Normal"]
normal.font.name = BODY_ASCII
normal.font.size = Pt(10.5)
rPr = normal.element.get_or_add_rPr()
rFonts = rPr.find(qn("w:rFonts"))
if rFonts is None:
    rFonts = OxmlElement("w:rFonts")
    rPr.insert(0, rFonts)
rFonts.set(qn("w:ascii"), BODY_ASCII)
rFonts.set(qn("w:hAnsi"), BODY_ASCII)
rFonts.set(qn("w:eastAsia"), BODY_EA)

add_page_number(sec)

# ---------------------------------------------------------------- 封面标题

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(4)
fmt(p.add_run("计算机导论 · 期末重点"), size=24, bold=True, font=HEAD_FONT, ea=HEAD_FONT, color=C_H1)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(4)
fmt(p.add_run("第 2 ～ 4 章 详细讲解"), size=15, bold=True, font=HEAD_FONT, ea=HEAD_FONT, color=C_H2)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(14)
fmt(p.add_run("数据表达与计算 · 计算机体系结构 · 操作系统"), size=10.5, font=HEAD_FONT, ea=HEAD_FONT, color=C_GRAY)

callout_box([
    "**使用说明**：第 1 章「计算机绪论」与第 5 章「人工智能」在考纲中明确标注**不考**，本册只针对第 2～4 章逐条展开。",
    "每节按「核心概念 → 规则方法 → 例题 → 考点提示」组织；每章末附**速记清单**，全书末附**复习建议**与**自测练习（含答案）**。",
])

# ================================================================ 第二章

h1("二、数据表达与计算")

h2("2.1 二进制、十进制、八进制、十六进制的表示及相互转换")

para("**核心概念**：任何一种进制都由「基数」和「位权」决定。基数就是这种进制允许使用的数字符号个数；位权是每一位所代表的实际大小，等于「基数 ^ 位数」。")

table(
    ["进制", "基数", "数字符号", "常用后缀", "例子"],
    [
        ["二进制", "2", "0、1", "B", "1101B"],
        ["八进制", "8", "0 ～ 7", "O 或 Q", "17O"],
        ["十进制", "10", "0 ～ 9", "D（可省略）", "15D"],
        ["十六进制", "16", "0 ～ 9、A ～ F", "H", "FH"],
    ],
    [2.6, 1.5, 4.2, 3.2, 5.1],
)

para("**位权举例**：二进制权为 … 8、4、2、1、0.5、0.25 …；十六进制权为 … 256、16、1、1/16 …。所以任何进制数都可以「按权展开」还原成十进制。")

h3("四种转换方法")

numbered(1, "**其他进制 → 十进制：按权展开求和**")
bullet("(1101.101)₂ = 8 + 4 + 1 + 0.5 + 0.125 = **13.625**")
bullet("(2A.8)₁₆ = 2 × 16 + 10 + 8/16 = **42.5**")
numbered(2, "**十进制 → 其他进制：整数除基取余（倒序），小数乘基取整（正序）**")
bullet("25 → 二进制：25÷2 余 1、12÷2 余 0、6÷2 余 0、3÷2 余 1、1÷2 余 1，倒序写出 → **11001B**")
bullet("0.625 → 二进制：0.625×2 = 1.25 取 1；0.25×2 = 0.5 取 0；0.5×2 = 1.0 取 1 → **0.101B**")
bullet("所以 25.625 = **11001.101B**")
numbered(3, "**二进制 ↔ 八进制：3 位一组**（以小数点为界向两边分组，不足补 0）")
bullet("11011011B = 011 011 011 = **333O**")
numbered(4, "**二进制 ↔ 十六进制：4 位一组**")
bullet("11011011B = 1101 1011 = **DBH**")
bullet("八进制与十六进制互转时，先化成二进制再按位分组即可。")

tip("转换题几乎必考，重点是「除 2 取余」和「4 位一组」。小数部分一定写清「乘 2 取整」的先后顺序，别写反。")

h2("2.2 原码、反码、补码的表示及计算")

para("**引入原因**：计算机里只有 0 和 1，没有「负号」，所以约定用**最高位作符号位**（0 表示正、1 表示负），并把减法转化成加法，从而简化运算电路。")

table(
    ["编码", "正数", "负数", "说明"],
    [
        ["原码", "符号位 0 + 数值绝对值", "符号位 1 + 数值绝对值", "最直观，但减法不方便"],
        ["反码", "同原码", "符号位不变，数值位按位取反", "过渡编码"],
        ["补码", "同原码", "反码 + 1", "**计算机实际采用**"],
    ],
    [2.2, 4.0, 4.8, 5.6],
)

h3("例子（以 8 位为例）")
code_block(
    "+5:  原码 0000 0101   反码 0000 0101   补码 0000 0101\n"
    "-5:  原码 1000 0101   反码 1111 1010   补码 1111 1011"
)

h3("关键性质")
bullet("**补码 = 2ⁿ − |x|**（n 为字长）。8 位下 −5 的补码 = 256 − 5 = 251 = 11111011B。")
bullet("**0 的表示**：原码、反码都有 +0（00000000）和 −0（10000000）两种；**补码的 0 唯一**（00000000）。")
bullet("**表示范围（8 位）**：原码与反码为 **−127 ～ +127**；补码为 **−128 ～ +127**，因为 −128 没有对应的原码，多占了一个编码。")

h3("补码运算")
bullet("加法：`[x+y]补 = [x]补 + [y]补`，符号位一起参加运算，最高位的进位直接丢弃。")
bullet("减法：`[x−y]补 = [x]补 + [−y]补`，其中 `[−y]补` 是把 `[y]补` **连同符号位一起取反再加 1**。")
para("例：5 − 3 = 5 + (−3)")
code_block(
    "  0000 0101   (+5)\n"
    "+ 1111 1101   (-3 的补码)\n"
    "= 0000 0010   (+2)   ✔"
)

h3("溢出判断（三种方法，任选其一）")
numbered(1, "**符号位法**：两个同号数相加，结果的符号位发生改变 → 溢出。")
numbered(2, "**进位异或法**：最高位进位 C₁ 与符号位进位 C₀ 异或，`C₁ ⊕ C₀ = 1` → 溢出。")
numbered(3, "**双符号位法**：结果两个符号位为 01 或 10 → 溢出；为 00 或 11 → 正常。")

tip("常考「给真值写三种码」「给补码求真值」「补码加减」「判断溢出」。记住一句话：**正数三码相同，负数反码取反、补码再加 1**。")

h2("2.3 字符编码规则（ASCII、汉字编码、Unicode）")

h3("（1）ASCII 码")
bullet("用 **7 位二进制**表示，共 **2⁷ = 128** 个字符；存储时占 1 个字节（最高位补 0 或作奇偶校验位）。")
bullet("**0 ～ 31**：控制字符（回车 CR = 13、换行 LF = 10、退格 BS = 8 等）。")
bullet("**32**：空格 SP。")
bullet("**48 ～ 57**：数字字符 `'0' ～ '9'`。")
bullet("**65 ～ 90**：大写字母 `'A' ～ 'Z'`；**97 ～ 122**：小写字母 `'a' ～ 'z'`。")
bullet("**必背**：`'0' = 48 = 30H`、`'A' = 65 = 41H`、`'a' = 97 = 61H`；**大小写相差 32**（只是第 5 位不同）。")
bullet("扩展 ASCII 用 8 位，可表示 256 个字符。")

h3("（2）汉字编码（一条完整的「编码链」）")
table(
    ["编码", "作用", "说明"],
    [
        ["输入码（外码）", "供人输入汉字", "拼音码、五笔码、区位码等"],
        ["国标码", "交换码", "GB2312-80，94 × 94 个位置"],
        ["机内码", "计算机内部存储与处理", "每个字节最高位置 1，与 ASCII 区分"],
        ["字形码（字模）", "输出显示与打印", "点阵或矢量"],
    ],
    [3.4, 4.2, 9.0],
)

para("**区位码 → 国标码 → 机内码 的换算（高频考点）**")
bullet("区位码：区号、位号各取 1 ～ 94。")
bullet("国标码 = 区位码 + **2020H**（区号、位号分别加 32）。")
bullet("机内码 = 国标码 + **8080H** = 区位码 + **A0A0H**。")
para("例：汉字「中」的区位码是 5448")
code_block("区位码 5448  →  国标码 5650H  →  机内码 D6D0H")
para("**点阵字模容量**：16×16 点阵的一个汉字需要 16 × 16 ÷ 8 = **32 字节**；24×24 点阵需要 72 字节。GB2312 共收录 6763 个汉字（一级 3755、二级 3008），后续 GBK、GB18030 的字符集更大。")

h3("（3）Unicode（统一码 / 万国码）")
bullet("目标：给世界上**所有字符**一个唯一编号（码点），范围为 U+0000 ～ U+10FFFF。")
bullet("常见实现：**UTF-8**（变长 1 ～ 4 字节，兼容 ASCII）、UTF-16、UTF-32。")
bullet("UTF-8 中 ASCII 字符仍占 1 字节，常用汉字通常占 3 字节。")

tip("ASCII 码值要能背；汉字「区位码 → 国标码 → 机内码」的 +2020H、+8080H 要熟；Unicode 是字符集，UTF-8 是编码方式，两者别混。")

h2("2.4 数字化的三个主要步骤")

para("**定义**：把连续的模拟信号（声音、图像等）转换成计算机能处理的二进制数据，需要三步。")

numbered(1, "**采样（取样）**：按固定的时间间隔取模拟信号的瞬时值，把「连续时间」变成「离散时间」。")
bullet("采样频率越高，还原越真实。**奈奎斯特采样定理**：采样频率必须 ≥ 信号最高频率的 **2 倍**，才能无失真地还原。")
bullet("例：人耳可听范围约 20Hz ～ 20kHz，CD 音质采样频率取 **44.1kHz**。")
numbered(2, "**量化**：把采样得到的幅值用有限个等级表示，即用 n 位二进制表示幅值，共分成 2ⁿ 个等级，并会产生量化误差。")
bullet("例：16 位量化 → 65536 个等级。")
numbered(3, "**编码**：把量化后的整数值用二进制码表示，形成最终的数字序列。")

para("**例：CD 立体声数据率**")
code_block(
    "44100（采样/秒） × 16（位/样本） × 2（声道） = 1,411,200 bit/s ≈ 1.41 Mbps\n"
    "每分钟数据量约 10 MB"
)

tip("三步顺序不能乱：**采样 → 量化 → 编码**。会算奈奎斯特定理与数据率。")

h2("2.5 二进制逻辑运算（与、或、非、异或）")

table(
    ["运算", "符号", "规则", "记忆"],
    [
        ["与 AND", "∧ 或 ·", "全 1 才 1，有 0 则 0", "串联开关：都通才通"],
        ["或 OR", "∨ 或 +", "有 1 则 1，全 0 才 0", "并联开关：通一个就通"],
        ["非 NOT", "¬", "0 变 1，1 变 0", "取反"],
        ["异或 XOR", "⊕", "**相同为 0，不同为 1**", "相异为 1"],
    ],
    [2.6, 2.4, 6.2, 5.4],
)

para("**真值表**")
table(
    ["A", "B", "A ∧ B", "A ∨ B", "A ⊕ B", "¬ A"],
    [
        ["0", "0", "0", "0", "0", "1"],
        ["0", "1", "0", "1", "1", "1"],
        ["1", "0", "0", "1", "1", "0"],
        ["1", "1", "1", "1", "0", "0"],
    ],
    [2.7, 2.7, 2.8, 2.8, 2.8, 2.8],
)

h3("常用性质与应用")
bullet("任何数 **与 0 得 0**（清零、掩码屏蔽某些位）；**与 1 保持不变**。")
bullet("任何数 **或 1 得 1**（置位）；**或 0 保持不变**。")
bullet("任何数 **异或 1 取反**；**异或 0 保持不变**；同一个数异或两次可还原（可用于简单加密）。")
bullet("判断奇偶：最低位为 1 是奇数，为 0 是偶数。")
bullet("复合运算：与非（NAND）、或非（NOR）、同或（XNOR，异或取反）。")
bullet("优先级：一般 **非 > 与 > 或**，异或介于与、或之间；有括号先算括号。")

tip("给两个二进制数做按位逻辑运算时，注意**逐位对齐、不产生进位**，这与算术加法完全不同。")

h2("2.6 二进制数据的应用范围")

para("计算机内部**一切信息都用二进制表示**，原因是：")
numbered(1, "**物理上易实现**：高低电平、有无电荷、磁化方向两种状态稳定可靠，器件容易制造。")
numbered(2, "**抗干扰能力强**：只有两个状态，容错性好。")
numbered(3, "**运算规则简单**：算术运算与逻辑运算可用同一套电路实现。")
numbered(4, "**便于存储、复制和传输**。")

table(
    ["数据类型", "二进制表示方式"],
    [
        ["数值", "定点数（原码/反码/补码）、浮点数（IEEE 754）"],
        ["字符文本", "ASCII、GB2312/GBK、Unicode"],
        ["图像", "像素点阵，每个像素用若干位表示颜色（如 24 位真彩色）"],
        ["声音", "采样、量化、编码后的数字序列"],
        ["视频", "连续图像帧 + 音频 + 压缩编码"],
        ["指令与程序", "操作码 + 操作数地址组成的机器指令"],
        ["逻辑控制", "用 0/1 表示开关、真假、通断"],
    ],
    [4.0, 12.6],
)

tip("可能出简答：「为什么计算机采用二进制」「二进制能表示哪些信息」。答「物理易实现、抗干扰、运算简单、逻辑运算方便」四点即可。")

h2("2.7 浮点数的表示")

para("**基本思想**：类似科学计数法，把数拆成「**符号 + 阶码 + 尾数**」三部分：")
code_block("真值 = (−1)^S × M × 基数^E")
bullet("**S**：符号位（0 正 1 负）。")
bullet("**E**：阶码（指数），决定表示**范围**。")
bullet("**M**：尾数（有效数字），决定表示**精度**。")

para("**IEEE 754 标准（重点）**")
table(
    ["类型", "总位数", "符号 S", "阶码 E", "尾数 M", "偏移量"],
    [
        ["单精度 float", "32", "1", "8", "23", "127"],
        ["双精度 double", "64", "1", "11", "52", "1023"],
    ],
    [3.4, 2.2, 2.2, 2.4, 2.6, 3.8],
)
bullet("阶码用**移码**表示：实际指数 = E − 偏移量。")
bullet("**规格化数隐藏最高位 1**：真值 = (−1)^S × **1.M** × 2^(E−127)。")
bullet("单精度范围约 ±3.4×10³⁸，有效十进制位约 7 位；双精度约 ±1.8×10³⁰⁸，约 15 ～ 16 位。")

para("**特殊值**")
table(
    ["阶码 E", "尾数 M", "含义"],
    [
        ["全 0", "全 0", "±0"],
        ["全 0", "非 0", "非规格化数（非常接近 0）"],
        ["全 1", "全 0", "±∞（无穷大）"],
        ["全 1", "非 0", "NaN（非数）"],
    ],
    [4.0, 4.0, 8.6],
)

para("**例题：把 −12.5 写成 IEEE 754 单精度**")
code_block(
    "① 12.5 = 1100.1B = 1.1001 × 2³\n"
    "② S = 1（负数）\n"
    "③ E = 3 + 127 = 130 = 1000 0010\n"
    "④ M = 1001 0000 0000 0000 0000 000（共 23 位）\n"
    "⑤ 拼接：1 10000010 10010000000000000000000\n"
    "   = 1100 0001 0100 1000 0000 0000 0000 0000\n"
    "   = C148 0000H"
)

tip("会走通「十进制小数 → 二进制 → 规格化 → 填 S/E/M」这一流程；记住单精度 1+8+23、偏移 127；千万不要漏掉隐藏位。")

h2("二、速记清单")
bullet("进制转换：整数「除基取余倒着写」，小数「乘基取整顺着写」；二↔八 3 位一组、二↔十六 4 位一组。")
bullet("补码：正数三码相同；负数「取反加一」；8 位补码范围 −128 ～ +127；0 的补码唯一。")
bullet("ASCII：`'0'=48`、`'A'=65`、`'a'=97`，大小写相差 32。")
bullet("汉字：国标码 = 区位码 + 2020H，机内码 = 国标码 + 8080H。")
bullet("数字化三步：**采样 → 量化 → 编码**。")
bullet("逻辑：与全 1 才 1，或有 1 就 1，异或相同为 0。")
bullet("浮点：(−1)^S × 1.M × 2^(E−127)，单精度 1+8+23。")

# ================================================================ 第三章

doc.add_page_break()
h1("三、计算机体系结构")

h2("3.1 计算机系统的组成")

para("计算机系统 = **硬件系统 + 软件系统**，二者缺一不可。")
code_block(
    "计算机系统\n"
    "├── 硬件系统（看得见摸得着）\n"
    "│   ├── 主机：CPU（运算器 + 控制器）、内存、总线、主板\n"
    "│   └── 外设：外存、输入设备、输出设备\n"
    "└── 软件系统\n"
    "    ├── 系统软件：操作系统、语言处理程序、数据库管理系统、工具软件\n"
    "    └── 应用软件：Word、浏览器、游戏、各类业务系统"
)

h3("冯·诺依曼体系结构（必考）")
bullet("**五大部件**：运算器、控制器、存储器、输入设备、输出设备。")
bullet("**核心思想**：① **存储程序**——程序和数据一样，事先存入存储器；② **程序控制**——计算机按指令顺序自动逐条执行。")
bullet("**结构特点**：以运算器为中心（现代计算机已转向以存储器为中心）、指令和数据都用二进制、按地址访问。")
bullet("**哈佛结构**（对比了解）：指令与数据分开存储，可同时读取，速度更快，常用于嵌入式与 DSP。")

h2("3.2 计算机的硬件组成")

table(
    ["部件", "作用", "举例"],
    [
        ["CPU", "运算 + 控制，是计算机的核心", "Intel i7、AMD Ryzen、ARM 芯片"],
        ["内存储器", "存放正在运行的程序和数据", "RAM、ROM、Cache"],
        ["外存储器", "长期保存数据", "硬盘 HDD、固态盘 SSD、U 盘、光盘"],
        ["输入设备", "把信息送入计算机", "键盘、鼠标、扫描仪、摄像头、麦克风"],
        ["输出设备", "把处理结果送出计算机", "显示器、打印机、音箱、投影仪"],
        ["总线", "连接各部件、传输信息", "数据总线、地址总线、控制总线"],
        ["主板 / 芯片组", "提供插槽与部件连接", "主板、北桥 / 南桥"],
    ],
    [3.4, 7.8, 5.4],
)

h3("总线三分类")
bullet("**数据总线 DB**：传送数据，宽度决定一次能传多少位（常等于字长）。")
bullet("**地址总线 AB**：传送地址，宽度决定**寻址空间**（n 位 → 2ⁿ 个单元）。")
bullet("**控制总线 CB**：传送控制信号（读 / 写、中断、时钟等）。")

h2("3.3 I/O 设备")

para("**I/O = Input / Output**，即输入输出设备，是人与计算机、计算机与外部世界交互的桥梁。")
bullet("输入设备：键盘、鼠标、触摸屏、扫描仪、摄像头、麦克风、手写板。")
bullet("输出设备：显示器、打印机、绘图仪、音箱、投影仪。")
bullet("既输入又输出：硬盘、U 盘、网卡、触摸屏、光驱。")

h3("为什么需要 I/O 接口")
bullet("**速度不匹配**：CPU 快、外设慢。")
bullet("**信号形式不同**：串行 / 并行、电平标准不一致。")
bullet("**需要缓冲、格式转换、错误检测**。")

h3("三种 I/O 控制方式（了解）")
numbered(1, "**程序查询方式**：CPU 不断查询外设状态，CPU 利用率低。")
numbered(2, "**中断方式**：外设完成后发出中断请求，CPU 再处理，效率较高。")
numbered(3, "**DMA 方式**（直接存储器访问）：由 DMA 控制器直接在内存与外设之间传输数据，**不经过 CPU**，效率最高，适合大批量数据传输。")

h2("3.4 CPU 的功能和组成")

h3("CPU 的两大功能")
numbered(1, "**运算功能**：算术运算（加、减、乘、除）与逻辑运算（与、或、非、比较、移位）。")
numbered(2, "**控制功能**：取指令、分析指令、执行指令，控制各部件协调工作。")

h3("CPU 的组成")
code_block(
    "CPU\n"
    "├── 运算器（ALU，算术逻辑单元）\n"
    "│   ├── 算术逻辑单元 ALU\n"
    "│   ├── 累加器 ACC\n"
    "│   ├── 通用寄存器组\n"
    "│   └── 状态寄存器 PSW（标志寄存器）\n"
    "├── 控制器（CU）\n"
    "│   ├── 程序计数器 PC\n"
    "│   ├── 指令寄存器 IR\n"
    "│   ├── 指令译码器 ID\n"
    "│   ├── 时序控制电路\n"
    "│   └── 微操作控制部件\n"
    "└── 寄存器组、Cache、总线接口"
)

h3("指令周期（重点）")
code_block("取指令（Fetch） → 指令译码（Decode） → 执行指令（Execute） → 存结果 / 更新 PC")
bullet("**取指**：PC 中的地址送 MAR → 读内存 → 指令送 IR → PC 自动加 1（指向下一条）。")
bullet("**译码**：指令译码器分析操作码，产生控制信号。")
bullet("**执行**：由控制器发出微操作命令，完成运算或数据传送。")
bullet("一条指令的执行可包含多个**机器周期**，一个机器周期又包含多个**时钟周期**。")

tip("会画 / 会写「CPU = 运算器 + 控制器 + 寄存器」；能说清指令周期的四个阶段；知道 PC 的作用是「存放下一条指令的地址」。")

h2("3.5 寄存器与存储设备")

h3("（1）常用寄存器（必背）")
table(
    ["寄存器", "全称", "作用"],
    [
        ["**PC**", "程序计数器", "存放下一条要执行指令的**地址**"],
        ["**IR**", "指令寄存器", "存放**当前正在执行**的指令"],
        ["**MAR**", "地址寄存器", "存放要访问的内存单元**地址**"],
        ["**MDR**", "数据寄存器", "存放从内存读出或要写入内存的**数据**"],
        ["**PSW**", "程序状态字", "存放标志位（进位、零、溢出、符号等）"],
        ["**ACC**", "累加器", "存放运算的中间结果"],
        ["**SP**", "堆栈指针", "指向栈顶，用于函数调用、中断现场保护"],
        ["通用寄存器", "AX / BX / CX / DX 等", "暂存操作数和运算结果"],
    ],
    [3.0, 4.2, 9.4],
)

h3("（2）存储设备分类")
table(
    ["类型", "特点", "例子"],
    [
        ["**RAM** 随机存取存储器", "**易失性**，断电数据丢失；可读可写", "内存条 DDR4 / DDR5"],
        ["**ROM** 只读存储器", "**非易失**，断电不丢；通常只读", "BIOS 芯片、固件"],
        ["**Cache** 高速缓存", "速度极快、容量小、价格贵", "L1 / L2 / L3"],
        ["**外存**", "非易失、容量大、速度慢", "硬盘、SSD、U 盘、光盘、磁带"],
    ],
    [4.4, 7.0, 5.2],
)
bullet("**DRAM**（动态 RAM）：用电容存储，需要定时刷新，用作主存。")
bullet("**SRAM**（静态 RAM）：用触发器存储，速度快、不需刷新、成本高，用作 Cache。")
bullet("容量单位：1B = 8bit；1KB = 2¹⁰B、1MB = 2²⁰B、1GB = 2³⁰B、1TB = 2⁴⁰B。")

h2("3.6 存储器的层次结构")

para("**金字塔结构**（从上到下：速度越来越慢、容量越来越大、价格越来越低）")
code_block(
    "        寄存器          最快、最小、最贵（CPU 内）\n"
    "          ↓\n"
    "        Cache          高速缓存（CPU 内 / 附近）\n"
    "          ↓\n"
    "        主存（内存）      RAM\n"
    "          ↓\n"
    "        外存（辅存）      硬盘、SSD、U 盘\n"
    "          ↓\n"
    "        离线存储          光盘、磁带、云备份"
)

para("**设计目标**：利用**局部性原理**，用较少的成本获得接近最快存储器的速度、接近最大存储器的容量。")
bullet("**时间局部性**：刚被访问的数据或指令，近期很可能再次被访问（如循环变量）。")
bullet("**空间局部性**：刚被访问单元附近的单元，近期很可能被访问（如数组、顺序执行的指令）。")

table(
    ["层次", "解决的矛盾", "实现者", "对程序员"],
    [
        ["Cache ↔ 主存", "**速度**", "硬件自动完成", "透明"],
        ["主存 ↔ 外存", "**容量**", "操作系统 + 硬件（虚拟存储）", "可见"],
    ],
    [4.4, 3.4, 5.0, 3.8],
)

tip("会画层次图、会解释「为什么要有层次结构」「Cache 与虚拟存储各解决什么问题」；记住局部性原理是共同基础。")

h2("3.7 CPU 寄存器的操作")

para("寄存器是 CPU 内部**速度最快**的存储单元，其操作由控制器发出的微命令完成。")
numbered(1, "**读寄存器**：把某个寄存器的内容送到内部总线，再送到 ALU 或另一个寄存器。")
numbered(2, "**写寄存器**：把内部总线上的数据打入某个寄存器（如 `PC ← PC + 1`）。")
numbered(3, "**清零 / 置位**：把寄存器某位或整体置为 0 或 1。")
numbered(4, "**移位**：左移、右移（算术移位、逻辑移位、循环移位）。")
numbered(5, "**计数**：自增 / 自减（如 PC 加 1）。")

para("**典型数据通路（以取指为例）**")
code_block(
    "PC → MAR → 地址总线 → 主存\n"
    "主存 → 数据总线 → MDR → IR\n"
    "PC ← PC + 1"
)
bullet("**地址总线**由 CPU 输出地址（MAR 驱动）；")
bullet("**数据总线**是双向的，读时数据从内存到 MDR，写时从 MDR 到内存；")
bullet("**控制总线**由控制器发出读 / 写命令。")

tip("能说清「PC、MAR、MDR、IR 在取指过程中的先后配合」，这是体系结构最常考的一道流程题。")

h2("3.8 内存单元的数据访问")

h3("内存的组织方式")
bullet("内存由许多**存储单元**组成，每个单元有一个**地址**，通常**按字节编址**（一个地址对应 1 字节）。")
bullet("**字长**：CPU 一次能处理的二进制位数（如 32 位、64 位）。")
bullet("**寻址空间**由**地址总线宽度**决定：n 位地址总线 → 2ⁿ 个单元。")
bullet("20 位 → 2²⁰ = 1M 个单元 = **1MB**（按字节编址）；32 位 → 2³² = 4G 个单元 = **4GB**。")

h3("读内存的过程（重点）")
code_block(
    "① CPU 把地址送入 MAR\n"
    "② 控制器通过控制总线发出「读」信号\n"
    "③ 内存按地址取出数据，送上数据总线\n"
    "④ 数据送入 MDR，再送到目标寄存器"
)

h3("写内存的过程")
code_block(
    "① CPU 把地址送入 MAR，把数据送入 MDR\n"
    "② 控制器发出「写」信号\n"
    "③ 内存把数据写入对应地址单元"
)

h3("字节顺序（大端 / 小端，了解）")
bullet("**大端（Big-Endian）**：高位字节存放在低地址（网络字节序）。")
bullet("**小端（Little-Endian）**：低位字节存放在低地址（x86 采用）。")
bullet("**存取时间**：从给出地址到数据稳定所需的时间；**存取周期**：连续两次访问所需的最小时间间隔（含恢复时间），存取周期 ≥ 存取时间。")

tip("会由地址总线位数算寻址空间；能描述读 / 写内存的四步流程；分清「按字节编址」与「字长」。")

h2("三、速记清单")
bullet("冯·诺依曼五大部件：运算器、控制器、存储器、输入、输出；核心是**存储程序 + 程序控制**。")
bullet("CPU = 运算器（ALU）+ 控制器（CU）+ 寄存器。")
bullet("指令周期：**取指 → 译码 → 执行 → 更新 PC**。")
bullet("PC 存下一条指令地址，IR 存当前指令，MAR 存地址，MDR 存数据。")
bullet("存储层次：寄存器 → Cache → 主存 → 外存；上快小贵，下慢大廉。")
bullet("地址总线 n 位 → 2ⁿ 个单元；20 位 = 1MB，32 位 = 4GB。")
bullet("Cache 解决速度，虚拟存储解决容量，基础都是**局部性原理**。")

# ================================================================ 第四章

doc.add_page_break()
h1("四、操作系统")

h2("4.1 分时（time-sharing）与多任务")

para("**操作系统的基本功能**：处理机管理、存储器管理、设备管理、文件管理、用户接口（五大功能）。")

h3("分时系统（Time-Sharing System）")
bullet("**定义**：多个用户通过终端同时使用一台计算机，操作系统把 CPU 时间划分成很短的时间片，**轮流**分配给各用户程序使用。")
bullet("由于切换极快，每个用户都感觉「独占」了整台计算机。")
bullet("**四大特点**：多路性、独立性、及时性、交互性。")
bullet("典型代表：Unix、Linux 多用户终端。")

h3("多任务（Multitasking）")
bullet("**定义**：操作系统能同时管理多个正在运行的程序，让它们交替使用 CPU。")
bullet("宏观上「同时运行」，微观上「轮流执行」。")
bullet("实现基础：**进程 / 线程调度 + 时间片轮转**。")

table(
    ["类型", "特点", "目标", "例子"],
    [
        ["批处理", "成批提交、无交互", "提高吞吐量", "早期大型机"],
        ["分时", "时间片轮转、多用户交互", "响应及时、公平", "Unix / Linux"],
        ["实时", "严格时限、可预测", "在截止时间内响应", "工业控制、航天、车载"],
    ],
    [3.0, 6.0, 4.4, 3.2],
)

tip("分时系统的核心是「**时间片**」；「多任务」是单用户多程序，「分时」是多用户多程序，二者都依赖快速切换。")

h2("4.2 并行与并发、轮转机制")

h3("并发（Concurrency）vs 并行（Parallelism）——最容易混")
table(
    ["对比维度", "并发", "并行"],
    [
        ["时间", "**同一时间段**内", "**同一时刻**"],
        ["本质", "交替执行（宏观同时、微观串行）", "真正同时执行"],
        ["硬件条件", "单核即可实现", "**需要多核 / 多处理器**"],
        ["例子", "一边下载一边听歌（单核交替）", "双核同时跑两个程序"],
    ],
    [3.0, 6.8, 6.8],
)
para("一句话：**并发是「看起来同时」，并行是「真的同时」**。并发是并行的基础。")

h3("轮转机制（时间片轮转，Round Robin）")
bullet("**原理**：就绪队列中的进程按顺序各运行一个**时间片**（如 10 ～ 100ms），时间片用完就排到队尾，等待下一轮。")
bullet("**优点**：公平、响应快，适合分时 / 交互式系统。")
bullet("**缺点**：时间片太小 → 切换开销大；太大 → 退化为先来先服务。")
bullet("时间片大小的选择要兼顾**响应时间**与**切换开销**。")

h3("进程调度其他算法（了解）")
bullet("**先来先服务 FCFS**：简单，但长作业会让短作业「饿死」。")
bullet("**短作业优先 SJF**：平均等待时间最短，但可能饿死长作业。")
bullet("**优先级调度**：按优先级分配，可能产生饥饿（可用「老化」解决）。")
bullet("**多级反馈队列**：综合折中，实际系统常用。")

tip("选择题常考「并发与并行的区别」「时间片轮转的特点」；简答题可能问「为什么单核也能实现并发」。")

h2("4.3 虚拟地址 / 物理地址")

table(
    ["对比维度", "物理地址", "虚拟地址（逻辑地址）"],
    [
        ["定义", "内存条上真实单元的地址", "程序中使用、CPU 生成的地址"],
        ["谁看到", "内存硬件", "程序员、编译后的程序"],
        ["范围", "受实际内存大小限制", "可大于物理内存（虚拟存储）"],
        ["例子", "0x0000A000", "程序中的 &a、0x00401000"],
    ],
    [3.0, 6.8, 6.8],
)

h3("为什么需要虚拟地址")
numbered(1, "**隔离与保护**：每个进程有独立地址空间，互不干扰。")
numbered(2, "**方便编程**：程序不必关心数据实际放在哪里。")
numbered(3, "**支持虚拟存储**：程序可以比物理内存更大。")
numbered(4, "**便于多道程序**：地址重定位简单。")

h3("地址变换（重点）")
code_block("CPU 生成逻辑地址 → MMU（内存管理单元）查页表 / 段表 → 物理地址 → 访问内存")
bullet("**分页**：逻辑地址 = **页号 + 页内偏移**；页表记录「页号 → 物理块号」。")
bullet("例：页面大小 4KB = 2¹²，逻辑地址 0x1234 → 页号 = 0x1，页内偏移 = 0x234。")
bullet("物理地址 = 物理块号 × 页面大小 + 页内偏移。")
bullet("**分段**：按程序逻辑分段（代码段、数据段、栈段），段表记录「段号 → 段基址 + 段长」。")
bullet("**段页式**：先分段、段内再分页，兼顾两者优点。")
bullet("**快表 TLB**：页表的高速缓存，用于加速地址变换。")

tip("会给「页面大小 + 逻辑地址」让你算页号与页内偏移；记住 MMU 负责转换、页表由操作系统维护。")

h2("4.4 CACHE 存储 / 虚拟存储系统")

h3("（1）Cache（高速缓冲存储器）")
bullet("**位置**：CPU 与主存之间（L1 在 CPU 内，L2 / L3 在 CPU 内或附近）。")
bullet("**原理**：利用**局部性原理**，把主存中**近期最可能被访问**的数据块复制到 Cache。")
bullet("**工作过程**：CPU 访问 → 先查 Cache → **命中**则直接取（快）；**未命中**则访问主存并把数据块调入 Cache。")
bullet("**命中率 h**：平均访问时间 ≈ h × T_cache + (1 − h) × (T_cache + T_main)。")
bullet("**映射方式**：直接映射（固定行，简单但冲突多）、全相联映射（任意行，灵活但电路复杂）、组相联映射（折中，实际常用）。")
bullet("**替换算法**：LRU（最近最少使用）、FIFO（先进先出）、随机。")
bullet("**写策略**：写直达（write-through）、写回（write-back）。")

h3("（2）虚拟存储系统")
bullet("**思想**：把外存当作内存的「后备」，只把当前用到的部分调入内存，使程序可以比物理内存大。")
bullet("**实现**：请求分页（或请求分段）+ 缺页中断 + 页面置换。")
bullet("**缺页中断**：访问的页面不在内存 → 产生缺页中断 → 操作系统从外存调入 → 若内存已满则按置换算法淘汰一页。")
bullet("**页面置换算法**：")
bullet("**OPT（最佳）**：淘汰未来最久不用的页，理论最优但无法实现，只用作评价标准。", 2)
bullet("**FIFO**：先进先出，简单，可能出现 **Belady 异常**（分配页框多反而缺页多）。", 2)
bullet("**LRU**：最近最少使用，效果好，实现开销较大。", 2)
bullet("**抖动（Thrashing）**：内存不足导致频繁换页，CPU 利用率骤降。解决方法：工作集模型、增加内存、降低多道程度。")

h3("（3）两者对比（高频考点）")
table(
    ["对比项", "Cache", "虚拟存储"],
    [
        ["解决的矛盾", "**速度**", "**容量**"],
        ["位置", "CPU ↔ 主存", "主存 ↔ 外存"],
        ["实现者", "**纯硬件**", "**操作系统 + 硬件**"],
        ["对程序员", "透明", "部分可见（地址空间）"],
        ["替换单位", "块（Cache 行）", "页（或段）"],
        ["共同基础", "**局部性原理**", "**局部性原理**"],
    ],
    [4.2, 6.2, 6.2],
)

tip("一定要能说清「Cache 解决速度、虚拟存储解决容量」；会算命中率下的平均访问时间；知道 Belady 异常只出现在 FIFO。")

h2("4.5 绝对路径 / 相对路径")

h3("基本概念")
bullet("**根目录**：文件系统的最顶层。Windows 用盘符（`C:\\`），Linux / Unix 用 `/`。")
bullet("**路径分隔符**：Windows 用 `\\`，Linux / macOS 用 `/`。")
bullet("**当前目录**：用户当前所在的目录，Linux 下用 `pwd` 查看，Windows 下用 `cd` 切换。")

h3("绝对路径")
bullet("从**根目录**开始写起，**完整且唯一**，与当前位置无关。")
bullet("例：Windows `C:\\Users\\li091\\Documents\\笔记.docx`；Linux `/home/user/docs/note.txt`。")

h3("相对路径")
bullet("从**当前目录**开始写起，依赖当前位置。")
bullet("特殊符号：`.` 表示当前目录，`..` 表示上一级目录。")
bullet("例：当前在 `C:\\Users\\li091\\Documents`，则 `笔记.docx` 或 `.\\笔记.docx` 就是相对路径；`..\\Pictures\\a.jpg` 表示上一级的 Pictures 目录。")

table(
    ["对比项", "绝对路径", "相对路径"],
    [
        ["起点", "根目录", "当前目录"],
        ["是否唯一", "唯一", "随当前位置变化"],
        ["长度", "较长", "较短"],
        ["可移植性", "差（换机器可能失效）", "好（适合项目内引用）"],
    ],
    [4.0, 6.4, 6.2],
)

tip("会给「当前目录 + 相对路径」让你写出绝对路径，或反过来；注意 `..` 的层级别数错。")

h2("4.6 进程与线程、程序的区别")

table(
    ["对比项", "程序", "进程", "线程"],
    [
        ["本质", "**静态**的指令集合（文件）", "**动态**的程序一次执行过程", "进程内的**执行单元**"],
        ["存在形式", "存放在磁盘上", "在内存中运行，有生命周期", "依附于进程"],
        ["资源", "不占运行资源", "**资源分配的基本单位**（独立地址空间）", "**CPU 调度的基本单位**，共享进程资源"],
        ["并发性", "无", "进程间可并发", "线程间可并发，切换开销更小"],
        ["数量关系", "一个程序可对应多个进程", "一个进程可包含多个线程", "—"],
        ["开销", "—", "创建 / 切换开销大", "创建 / 切换开销小"],
    ],
    [3.4, 4.4, 4.8, 4.0],
    size=8.5,
)

bullet("**进程的特征**：动态性、并发性、独立性、异步性、结构性。")
bullet("**进程控制块 PCB**：进程存在的唯一标志，记录进程标识、状态、程序计数器、寄存器现场、资源清单、优先级等。")

h3("进程的三种基本状态")
code_block(
    "        调度\n"
    "  就绪 ────────→ 运行\n"
    "   ↑              │\n"
    "   │ 时间片到 /   │ 等待 I/O\n"
    "   │ 被抢占       ↓\n"
    "   └──────────── 阻塞\n"
    "        I/O 完成"
)
bullet("五态模型再增加「新建」和「终止」。")
bullet("注意：**阻塞 → 运行**不能直接转换，必须先回到「就绪」。")

h3("线程的两种实现")
bullet("**用户级线程**：由用户库管理，切换快，但一个线程阻塞会导致整个进程阻塞。")
bullet("**内核级线程**：由操作系统管理，可多核并行，切换开销较大。")

tip("最常考「进程与程序的区别」「进程与线程的区别」。记住两句话：**进程是资源分配的基本单位，线程是 CPU 调度的基本单位**。")

h2("4.7 中断处理机制")

para("**定义**：CPU 在执行程序的过程中，遇到紧急事件或异常，暂时**中止**当前程序，转去执行相应的**中断服务程序**，处理完后再**返回**原程序继续执行。")

table(
    ["类型", "来源", "例子"],
    [
        ["**外中断**（中断）", "CPU 外部", "I/O 完成、时钟、键盘、电源故障"],
        ["**内中断**（异常）", "CPU 内部", "除零、溢出、非法指令、缺页、越界、断点"],
    ],
    [4.0, 3.4, 9.2],
)

h3("中断处理过程（重点，按顺序）")
code_block(
    "① 中断请求：中断源发出中断信号\n"
    "② 中断判优：多个请求时按优先级排队\n"
    "③ 中断响应：当前指令执行完，CPU 响应\n"
    "④ 保护现场：把 PC、PSW、通用寄存器压栈\n"
    "⑤ 转入中断服务程序：根据中断向量表找到入口地址\n"
    "⑥ 执行中断服务：处理具体事件\n"
    "⑦ 恢复现场：出栈恢复各寄存器\n"
    "⑧ 中断返回：返回原程序断点继续执行"
)
bullet("**中断向量表**：存放各中断服务程序**入口地址**的表格，CPU 按中断号查表跳转。")
bullet("**中断优先级与嵌套**：高优先级中断可以打断低优先级的中断服务，形成**中断嵌套**；同级或低级中断不能打断当前服务。")

h3("中断的作用")
numbered(1, "**提高 CPU 利用率**：I/O 期间 CPU 去做别的事，I/O 完成后再中断通知。")
numbered(2, "**实现实时处理**：紧急事件立即响应。")
numbered(3, "**故障处理**：除零、缺页等异常处理。")
numbered(4, "**实现系统调用**：用户程序通过软中断（如 int 0x80、syscall）进入内核。")
numbered(5, "**支持多道程序与分时**：时钟中断是时间片轮转的基础。")

tip("中断处理八步要能默写；分清「中断」与「异常」；知道「保护现场 / 恢复现场」保护的是寄存器内容；中断是**硬件**机制，系统调用是**软件**触发的中断。")

h2("四、速记清单")
bullet("分时 = 时间片轮转 + 多用户交互；特点：多路性、独立性、及时性、交互性。")
bullet("**并发**：同一时间段、交替执行，单核可实现；**并行**：同一时刻、同时执行，需要多核。")
bullet("虚拟地址 → 物理地址：**MMU + 页表**；逻辑地址 = 页号 + 页内偏移。")
bullet("Cache 解决**速度**（纯硬件、透明）；虚拟存储解决**容量**（OS + 硬件）；都依赖**局部性原理**。")
bullet("绝对路径从根开始，相对路径从当前目录开始；`.` 当前、`..` 上级。")
bullet("**进程 = 资源分配基本单位，线程 = CPU 调度基本单位，程序 = 静态指令集合**。")
bullet("中断八步：请求 → 判优 → 响应 → 保护现场 → 转服务程序 → 执行服务 → 恢复现场 → 返回。")

# ================================================================ 复习建议

h1("附一：复习建议（按分值优先级）")

h3("1. 必拿分（计算 / 流程题）")
bullet("进制转换、补码运算与溢出判断、IEEE 754 浮点数、由地址总线算容量、由逻辑地址算页号、Cache 命中率。")

h3("2. 必背（简答 / 选择）")
bullet("ASCII 三个关键值；汉字编码换算；冯·诺依曼五大部件；指令周期；进程 / 线程 / 程序区别；并发与并行区别；中断处理流程。")

h3("3. 理解即可")
bullet("I/O 三种控制方式；Cache 映射与替换；页面置换算法；进程调度算法；大端与小端。")

# ---------------------------------------------------------------- 附二 自测练习

doc.add_page_break()
h1("附二：自测练习（含答案）")

para("本练习覆盖第 2～4 章的全部考点，共 49 道小题：选择题 12、填空题 12、判断题 8、计算题 8、简答题 9。建议先独立完成，再对照后文的参考答案与解析。")

h2("一、选择题（12 题）")

numbered(1, "下列各数与十进制 45 等值的是（　）　A. 2DH　B. 101101B　C. 55O　D. 以上都是")
numbered(2, "8 位补码所能表示的整数范围是（　）　A. −127 ～ +127　B. −128 ～ +127　C. −128 ～ +128　D. 0～255")
numbered(3, "已知 `'A'` 的 ASCII 码为 65，则 `'g'` 的 ASCII 码是（　）　A. 71　B. 97　C. 103　D. 105")
numbered(4, "汉字「中」的机内码表示为（　）　A. 5650H　B. D6D0H　C. 5448H　D. A0A0H")
numbered(5, "二进制数 1011 与 1101 进行异或运算，结果是（　）　A. 1001　B. 0110　C. 1111　D. 1010")
numbered(6, "IEEE 754 单精度浮点数中，阶码占（　）位　A. 7　B. 8　C. 11　D. 23")
numbered(7, "CPU 中存放「下一条要执行指令地址」的寄存器是（　）　A. IR　B. MAR　C. PC　D. MDR")
numbered(8, "冯·诺依曼计算机的核心思想是（　）　A. 并行计算　B. 存储程序与程序控制　C. 流水线技术　D. 虚拟存储")
numbered(9, "下列关于并发与并行的说法，正确的是（　）　A. 单核 CPU 上可以实现并行　B. 并发是指同一时刻同时执行　C. 并行需要多核或多处理器　D. 并行是并发的一种特殊情况")
numbered(10, "在分时系统中，CPU 分配给进程的运行时间单位称为（　）　A. 机器周期　B. 时间片　C. 指令周期　D. 时钟周期")
numbered(11, "中断处理过程中，「保护现场」保存的主要是（　）　A. 内存中的数据　B. 外存中的文件　C. 程序计数器、状态字和通用寄存器　D. 硬盘分区表")
numbered(12, "地址总线为 20 位、按字节编址时，最大寻址空间是（　）　A. 1MB　B. 1GB　C. 640KB　D. 4GB")

h2("二、填空题（12 题）")

numbered(1, "(1101.01)₂ = （　　　）₁₀")
numbered(2, "(37.375)₁₀ = （　　　）₂")
numbered(3, "8 位补码 11110011 的真值是（　　　）")
numbered(4, "8 位补码 10000000 的真值是（　　　）")
numbered(5, "GB2312 中某汉字的区位码为 5448，其机内码为（　　　）")
numbered(6, "字符 `'9'` 的 ASCII 码是（　　　）")
numbered(7, "1GB = 2 的（　　　）次方字节")
numbered(8, "32 位地址总线的最大寻址空间是（　　　）")
numbered(9, "页面大小为 4KB 时，逻辑地址 0x2A5F 的页号是（　　　），页内偏移是（　　　）")
numbered(10, "一个 16×16 点阵汉字所占的存储空间是（　　　）字节")
numbered(11, "IEEE 754 双精度浮点数的阶码偏移量是（　　　）")
numbered(12, "进程的三种基本状态是就绪、（　　　）、（　　　）")

h2("三、判断题（8 题，正确打 √，错误打 ×）")

numbered(1, "原码和补码都能表示 −128。")
numbered(2, "补码加减运算中，符号位不参与运算。")
numbered(3, "单核 CPU 上不能实现并发。")
numbered(4, "线程切换的开销比进程切换小。")
numbered(5, "Cache 对程序员是透明的。")
numbered(6, "中断是硬件机制，系统调用通常由软中断实现。")
numbered(7, "虚拟存储的主要目的是提高访问速度。")
numbered(8, "八进制与十六进制之间的转换，通常借助十进制完成。")

h2("四、计算题（8 题，写出过程）")

numbered(1, "将 (2C7.4)₁₆ 分别转换为二进制数和十进制数。")
numbered(2, "用 8 位补码计算 (−13) + 22，并判断是否溢出。")
numbered(3, "用 8 位补码计算 (−100) + (−50)，并判断是否溢出。")
numbered(4, "将 8.75 转换为 IEEE 754 单精度浮点数，写出 16 进制结果。")
numbered(5, "地址总线为 24 位、按字节编址时，最大寻址空间是多少？")
numbered(6, "页面大小为 2KB，逻辑地址 0x3B4C 的页号与页内偏移各是多少？")
numbered(7, "Cache 存取时间为 5ns，主存存取时间为 60ns，命中率为 90%，求平均访问时间。")
numbered(8, "已知某数的 8 位补码为 10110100，求其真值，并写出它的原码和反码。")

h2("五、简答题（9 题）")

numbered(1, "为什么计算机内部采用二进制表示所有信息？")
numbered(2, "简述数字化的三个主要步骤。")
numbered(3, "写出冯·诺依曼体系结构的五大部件及其核心思想。")
numbered(4, "简述指令周期的四个阶段。")
numbered(5, "并发与并行有什么区别？")
numbered(6, "进程与线程有什么区别？")
numbered(7, "简述中断处理过程的八个步骤。")
numbered(8, "Cache 与虚拟存储系统有什么区别？")
numbered(9, "存储器的层次结构为什么能提高整体性能？")

# ------------------------------ 答案

h2("参考答案与解析")

h3("一、选择题")
numbered(1, "**D**。2DH = 2×16 + 13 = 45；101101B = 32 + 8 + 4 + 1 = 45；55O = 5×8 + 5 = 45。三者都等于 45。")
numbered(2, "**B**。补码没有 −0，多出一个编码 10000000，故为 −128 ～ +127。原码与反码才是 −127 ～ +127。")
numbered(3, "**C**。`'a'` = 97，`'g'` 是第 7 个字母，97 + 6 = 103。")
numbered(4, "**B**。「中」的区位码 5448 → 国标码 5650H → 机内码 D6D0H。")
numbered(5, "**B**。1011 ⊕ 1101：逐位异或得 0110（相同为 0、不同为 1）。")
numbered(6, "**B**。单精度为 1 位符号 + 8 位阶码 + 23 位尾数；双精度的阶码才是 11 位。")
numbered(7, "**C**。PC 存放下一条指令的地址；IR 存当前指令；MAR 存地址；MDR 存数据。")
numbered(8, "**B**。冯·诺依曼结构的核心是「存储程序」与「程序控制」。")
numbered(9, "**C**。并发是同一时间段内交替执行，单核可完成；并行是同一时刻同时执行，必须有多核或多处理器。")
numbered(10, "**B**。分时系统把 CPU 时间划分为很短的时间片，轮转分配给各进程。")
numbered(11, "**C**。保护现场就是把 PC、PSW 和通用寄存器的内容压栈保存，以便中断返回后恢复。")
numbered(12, "**A**。2²⁰ = 1M 个地址单元，按字节编址即 1MB。")

h3("二、填空题")
numbered(1, "**13.25**。8 + 4 + 1 + 0.25 = 13.25。")
numbered(2, "**100101.011**。37 = 100101B；0.375×2 = 0.75 取 0、0.75×2 = 1.5 取 1、0.5×2 = 1.0 取 1。")
numbered(3, "**−13**。10110011 取反加 1 得 00001101 = 13，符号为负。")
numbered(4, "**−128**。这是补码特有的编码，没有对应的原码与反码。")
numbered(5, "**D6D0H**。区位码 + A0A0H，即 5448 + A0A0H。")
numbered(6, "**57**。`'0'` = 48，`'9'` = 48 + 9 = 57。")
numbered(7, "**30**。1KB = 2¹⁰B，1MB = 2²⁰B，1GB = 2³⁰B。")
numbered(8, "**4GB**。2³² = 4G 个地址单元，按字节编址即 4GB。")
numbered(9, "**页号 0x2，页内偏移 0xA5F**。4KB = 2¹²，低 12 位为页内偏移。")
numbered(10, "**32**。16×16 ÷ 8 = 32 字节；24×24 点阵则为 72 字节。")
numbered(11, "**1023**。单精度偏移量为 127，双精度为 1023。")
numbered(12, "**运行、阻塞**。完整五态模型再加「新建」与「终止」。")

h3("三、判断题")
numbered(1, "**×**。只有补码能表示 −128（编码 10000000）；原码和反码的 −128 无法表示，且都有 ±0 两个编码。")
numbered(2, "**×**。补码运算中符号位与数值位一起参加运算，最高位的进位直接丢弃。")
numbered(3, "**×**。单核 CPU 通过时间片轮转实现并发（宏观同时、微观交替），只是不能实现并行。")
numbered(4, "**√**。线程共享进程的地址空间和资源，切换时不需要切换页表，开销更小。")
numbered(5, "**√**。Cache 的调度与替换全部由硬件自动完成，程序员无需干预。")
numbered(6, "**√**。中断由硬件产生并响应；系统调用是程序主动执行软中断指令（如 int 0x80、syscall）陷入内核。")
numbered(7, "**×**。虚拟存储解决的是**容量**矛盾（主存 ↔ 外存）；提高速度是 Cache 的作用。")
numbered(8, "**×**。应借助二进制：八进制 3 位一组、十六进制 4 位一组互相转换。")

h3("四、计算题")
numbered(1, "**二进制 1011000111.01B；十进制 711.25**。逐位展开：2C7H = 0010 1100 0111，4H = 0100；十进制 2×256 + 12×16 + 7 + 4/16 = 711.25。")
code_block(
    "  2C7.4H = 0010 1100 0111 . 0100\n"
    "         = 1011000111.01B\n"
    "  十进制 = 2×256 + 12×16 + 7 + 4/16 = 711.25"
)
numbered(2, "**结果为 9，不溢出**。异号相加不会溢出（−13 与 22 的绝对值都小于 128）。")
code_block(
    "  -13 的补码  1111 0011\n"
    "+ 22         0001 0110\n"
    "=            1 0000 1001 → 0000 1001 = +9  ✔"
)
numbered(3, "**结果为 0110 1010（+106），发生溢出**。两个负数相加得到正数，说明结果超出 8 位补码范围（真值 −150 < −128）。")
code_block(
    "  -100 的补码  1001 1100\n"
    "+ -50 的补码  1100 1110\n"
    "=             1 0110 1010 → 0110 1010 = +106  ✘ 溢出"
)
numbered(4, "**410C 0000H**。")
code_block(
    "① 8.75 = 1000.11B = 1.00011 × 2³\n"
    "② S = 0，E = 3 + 127 = 130 = 1000 0010\n"
    "③ M = 0001 1000 0000 0000 0000 000\n"
    "④ 0 10000010 00011000000000000000000\n"
    "   = 0100 0001 0000 1100 0000 0000 0000 0000 = 410C0000H"
)
numbered(5, "**16MB**。2²⁴ = 16M 个单元，按字节编址即 16MB。")
numbered(6, "**页号 0x7，页内偏移 0x34C**。2KB = 0x800，0x3B4C ÷ 0x800 = 7 余 0x34C。")
numbered(7, "**11ns**。平均访问时间 = 5 + (1 − 90%) × 60 = 5 + 6 = 11ns。")
numbered(8, "**真值 −76；原码 1100 1100，反码 1011 0011**。10110100 的数值部分为 180，180 − 256 = −76。")
code_block(
    "补码 1011 0100\n"
    "→ 取反加一：0100 1100 = 76，故真值 = -76\n"
    "→ 原码：符号位 1 + 76 = 1100 1100\n"
    "→ 反码：1100 1100 数值位取反 = 1011 0011\n"
    "→ 补码：1011 0011 + 1 = 1011 0100  ✔ 回到原值"
)

h3("五、简答题")
numbered(1, "① **物理上易实现**：高低电平、有无电荷、磁化方向都只有两个稳定状态；② **抗干扰能力强**，容错性好；③ **运算规则简单**，算术运算与逻辑运算可用同一套电路实现；④ **便于存储、复制和传输**。")
numbered(2, "① **采样**：按固定时间间隔取模拟信号的瞬时值，把连续时间离散化，采样频率应 ≥ 信号最高频率的 2 倍（奈奎斯特采样定理）；② **量化**：用 n 位二进制把幅值分成 2ⁿ 个等级，并产生量化误差；③ **编码**：把量化后的整数值转换为二进制码，形成数字序列。")
numbered(3, "**五大部件**：运算器、控制器、存储器、输入设备、输出设备。**核心思想**：① 存储程序——程序和数据一样事先存入存储器；② 程序控制——计算机按指令序列自动逐条执行。")
numbered(4, "① **取指**：PC 中的地址送 MAR，读出指令送入 IR，PC 加 1；② **译码**：指令译码器分析操作码，产生控制信号；③ **执行**：由控制器发出微操作命令，完成运算或数据传送；④ **存结果并更新 PC**，进入下一条指令。")
numbered(5, "**并发**指同一时间段内多个程序交替执行，宏观上同时、微观上串行，单核即可实现；**并行**指同一时刻多个程序真正同时执行，必须有多核或多处理器。并发是并行的基础。（一句话：并发是「看起来同时」，并行是「真的同时」。）")
numbered(6, "① **本质**：进程是程序的一次动态执行过程，线程是进程内的执行单元；② **资源**：进程是**资源分配的基本单位**，有独立地址空间；线程是 **CPU 调度的基本单位**，共享所属进程的资源；③ **开销**：进程创建、切换开销大，线程小；④ **并发性**：同一进程的多个线程可并发，通信更方便。")
numbered(7, "① 中断请求；② 中断判优；③ 中断响应；④ 保护现场（PC、PSW、通用寄存器压栈）；⑤ 根据中断向量表转入中断服务程序；⑥ 执行中断服务；⑦ 恢复现场；⑧ 中断返回，继续执行原程序。")
numbered(8, "① **解决的矛盾**：Cache 解决「速度」，虚拟存储解决「容量」；② **位置**：Cache 位于 CPU 与主存之间，虚拟存储位于主存与外存之间；③ **实现者**：Cache 完全由硬件实现、对程序员透明，虚拟存储由操作系统与硬件共同实现；④ **替换单位**：Cache 以块为单位，虚拟存储以页或段为单位；⑤ **共同基础**：都依赖程序的局部性原理。")
numbered(9, "依据**局部性原理**：① **时间局部性**——刚被访问的数据或指令近期很可能再次被访问；② **空间局部性**——刚被访问单元附近的单元近期很可能被访问。因此把最常访问的数据放在最快、最小的存储器中（寄存器、Cache），把大量不常用的数据放在慢而大的外存中，用较低的成本同时获得接近最快存储器的速度和接近最大存储器的容量。")

# ---------------------------------------------------------------- 保存

try:
    doc.save(OUT)
    print("SAVED_MAIN")
except PermissionError:
    doc.save(ALT)
    print("SAVED_ALT")
