# -*- coding: utf-8 -*-
"""受控实验：验证 docx->png 渲染的字号与表格宽度是否按 dpi 正确缩放。"""
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(2)
sec.right_margin = Cm(2)
sec.top_margin = Cm(2)

p = doc.add_paragraph()
r = p.add_run("A" * 10)
r.font.name = "Calibri"
r.font.size = Pt(10.5)

p2 = doc.add_paragraph()
r2 = p2.add_run("中" * 10)
r2.font.name = "SimSun"
r2.font.size = Pt(10.5)
rPr = r2._element.get_or_add_rPr()
rf = rPr.find(qn("w:rFonts"))
rf.set(qn("w:eastAsia"), "SimSun")

t = doc.add_table(rows=1, cols=1)
t.style = "Table Grid"
t.autofit = False
cell = t.rows[0].cells[0]
cell.width = Cm(10)
cell.text = "X"

doc.save(r"C:\Users\li091\Documents\deepseek-harness\default-workspace\scale_test.docx")
print("ok")
