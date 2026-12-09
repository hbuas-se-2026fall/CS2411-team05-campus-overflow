# -*- coding: utf-8 -*-
"""把 D2 正文 markdown 组装为符合模板排版的 docx（宋体小四 / 1.5 倍行距 / 首行缩进 2 字符）。

约定语法：
  # 1　项目概述              -> 一级标题
  ## 1.1　产品愿景           -> 二级标题
  ### 5.2.1　安全           -> 三级标题
  普通段落（支持 **加粗** 与 `行内代码`）
  - 列表项
  | a | b |                 -> 表格（首行为表头）
  T: 表 1-1　标题            -> 紧随其后的表格的表题（表题在上）
  F: figs/x.png|图 4-1　标题 -> 插图 + 图题（图题在下）
  P: 分页                    -> 分页符
"""
import sys
import os
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SONG = "宋体"
HEI = "黑体"
BODY_PT = 12          # 小四
TABLE_PT = 10       # 五号
CAP_PT = 10.5


def set_font(run, name=SONG, size=BODY_PT, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), name)
    rfonts.set(qn("w:ascii"), "Times New Roman" if name == SONG else name)
    rfonts.set(qn("w:hAnsi"), "Times New Roman" if name == SONG else name)


def style_base(doc):
    st = doc.styles["Normal"]
    st.font.name = SONG
    st.font.size = Pt(BODY_PT)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)
    pf = st.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)


def para(doc, text="", first_indent=True, align=None, size=BODY_PT,
         bold=False, space_before=0, space_after=0, line=1.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    if first_indent:
        pf.first_line_indent = Pt(size * 2)
    pf.line_spacing = line
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if align is not None:
        p.alignment = align
    # 行内加粗 / 代码
    for seg in re.split(r"(\*\*.+?\*\*|`[^`]+`)", text):
        if not seg:
            continue
        if seg.startswith("**") and seg.endswith("**"):
            set_font(p.add_run(seg[2:-2]), SONG, size, True)
        elif seg.startswith("`") and seg.endswith("`"):
            set_font(p.add_run(seg[1:-1]), "Consolas", size - 1.5, False)
        else:
            set_font(p.add_run(seg), SONG, size, bold)
    return p


def heading(doc, text, level):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt({1: 12, 2: 9, 3: 6}[level])
    pf.space_after = Pt({1: 9, 2: 6, 3: 4}[level])
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    if level == 1:
        size, align = 16, WD_ALIGN_PARAGRAPH.LEFT
        pf.page_break_before = False
    elif level == 2:
        size, align = 14, WD_ALIGN_PARAGRAPH.LEFT
    else:
        size, align = 12, WD_ALIGN_PARAGRAPH.LEFT
    p.alignment = align
    set_font(p.add_run(text), HEI, size, True, (0, 0, 0))
    # 大纲级别，供目录域识别
    ppr = p._element.get_or_add_pPr()
    ol = OxmlElement("w:outlineLvl")
    ol.set(qn("w:val"), str(level - 1))
    ppr.append(ol)
    return p


def caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(3)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.2
    set_font(p.add_run(text), SONG, CAP_PT, True)
    return p


def shade(cell, hexcolor="F2F2F2"):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:fill"), hexcolor)
    tcpr.append(sh)


def add_table(doc, rows, cap=None):
    if cap:
        caption(doc, cap)
    ncol = len(rows[0])
    t = doc.add_table(rows=len(rows), cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    for i, row in enumerate(rows):
        for j in range(ncol):
            cell = t.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (i == 0 or j == 0 or len(row[j]) <= 12) else WD_ALIGN_PARAGRAPH.LEFT
            txt = row[j] if j < len(row) else ""
            for seg in re.split(r"(\*\*.+?\*\*)", txt):
                if not seg:
                    continue
                if seg.startswith("**") and seg.endswith("**"):
                    set_font(p.add_run(seg[2:-2]), SONG, TABLE_PT, True)
                else:
                    set_font(p.add_run(seg), SONG, TABLE_PT, i == 0)
            if i == 0:
                shade(cell)
    # 按内容长度分配列宽，避免长文本列被平均分配压窄、导致表格过高
    lens = []
    for j in range(ncol):
        mx = 0
        for row in rows:
            s = row[j] if j < len(row) else ""
            mx = max(mx, sum(2 if ord(ch) > 127 else 1 for ch in s))
        lens.append(min(max(mx, 8), 46))
    total_cm = 15.6
    ssum = sum(lens)
    t.autofit = False
    for j in range(ncol):
        w = Cm(total_cm * lens[j] / ssum)
        t.columns[j].width = w
        for cell in t.columns[j].cells:
            cell.width = w
    # 表头跨页重复，且行内不断裂
    for ri, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
        if ri == 0:
            th = OxmlElement("w:tblHeader")
            th.set(qn("w:val"), "true")
            trPr.append(th)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def add_figure(doc, path, cap, width_cm=15.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(path, width=Cm(width_cm))
    caption(doc, cap)


def add_toc_field(doc):
    p = doc.add_paragraph()
    r = p.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), r'TOC \o "1-2" \h \z \u')
    inner = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "（右键“更新域”生成目录）"
    inner.append(t)
    fld.append(inner)
    p._p.append(fld)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)
    set_font(run, SONG, 10.5)


def add_header_text(section, text):
    hp = section.header.paragraphs[0]
    hp.text = ""
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(hp.add_run(text), SONG, 9, False)
    # 页眉下划线
    ppr = hp._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "808080")
    pbdr.append(bottom)
    ppr.append(pbdr)


def build(md_path, out_path):
    with open(md_path, encoding="utf-8") as f:
        lines = f.read().splitlines()

    doc = Document()
    style_base(doc)
    sec = doc.sections[0]
    sec.page_height = Cm(29.7)
    sec.page_width = Cm(21.0)
    sec.top_margin = Cm(2.3)
    sec.bottom_margin = Cm(2.3)
    sec.left_margin = Cm(2.6)
    sec.right_margin = Cm(2.4)
    add_header_text(sec, "《软件工程》课程团队项目　项目总结报告　CampusOverflow 校园问答平台")
    add_page_number_footer(sec)
    sec.different_first_page_header_footer = True

    i = 0
    pending_cap = None
    while i < len(lines):
        raw = lines[i].rstrip()
        line = raw.strip()
        if not line:
            i += 1
            continue
        if line.startswith("T: "):
            pending_cap = line[3:].strip()
            i += 1
            continue
        if line.startswith("F: "):
            body = line[3:].strip()
            parts = [x.strip() for x in body.split("|")]
            path, cap = parts[0], parts[1]
            width = float(parts[2]) if len(parts) > 2 and parts[2] else 15.0
            if not os.path.isabs(path):
                path = os.path.join(os.path.dirname(md_path), path)
            add_figure(doc, path, cap, width)
            i += 1
            continue
        if line == "TC:":
            add_toc_field(doc)
            i += 1
            continue
        if line == "P: 分页":
            doc.add_page_break()
            i += 1
            continue
        if line.startswith("B: "):
            spec = line[3:].strip()
            size_s, txt = spec.split("|", 1)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = p.paragraph_format
            pf.line_spacing = 1.4
            pf.space_before = Pt(6)
            pf.space_after = Pt(6)
            set_font(p.add_run(txt.strip()), HEI, float(size_s), True, (0, 0, 0))
            i += 1
            continue
        if line.startswith("C: "):
            spec = line[3:].strip()
            if "|" in spec:
                size_s, txt = spec.split("|", 1)
                size_v = float(size_s)
            else:
                txt, size_v = spec, BODY_PT
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.4
            p.paragraph_format.space_after = Pt(4)
            set_font(p.add_run(txt.strip()), SONG, size_v, False)
            i += 1
            continue
        if line.startswith("# "):
            heading(doc, line[2:].strip(), 1)
            i += 1
            continue
        if line.startswith("## "):
            heading(doc, line[3:].strip(), 2)
            i += 1
            continue
        if line.startswith("### "):
            heading(doc, line[4:].strip(), 3)
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            add_table(doc, rows, pending_cap)
            pending_cap = None
            continue
        if line in ("- 分页-",):
            i += 1
            continue
        if line.startswith("- "):
            p = para(doc, "· " + line[2:].strip(), first_indent=False)
            p.paragraph_format.left_indent = Pt(BODY_PT)
            i += 1
            continue
        if re.match(r"^\d+\. ", line):
            p = para(doc, line, first_indent=False)
            p.paragraph_format.left_indent = Pt(BODY_PT)
            i += 1
            continue
        ref_m = re.match(r"^\[\d+\]", line)
        para(doc, line, first_indent=not bool(ref_m))
        i += 1

    doc.save(out_path)
    print("saved", out_path)


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    build(os.path.join(base, "D2-项目总结报告.md"),
          os.path.join(base, "D2-项目总结报告.docx"))
