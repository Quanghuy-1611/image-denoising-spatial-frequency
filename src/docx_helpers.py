"""Tiện ích dựng file Word: font Times New Roman, chữ đen, công thức OMML thật (Equation của Word),
bảng có viền, hình có chú thích, mục lục tự động (TOC field), đánh số trang (PAGE field).
"""

import re
from pathlib import Path

import latex2mathml.converter as l2m
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from lxml import etree

FONT = "Times New Roman"
BODY_PT = 13
HEAD_PT = 14
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XSL_PATH = r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"
_XSLT = etree.XSLT(etree.parse(XSL_PATH))


# ----------------------------------------------------------------------------- font / style
def _set_rfonts(rpr, name=FONT):
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for att in list(rfonts.attrib):
        del rfonts.attrib[att]
    for att in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(att), name)


def style_font(style, size, bold=False, italic=False):
    style.font.name = FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = RGBColor(0, 0, 0)
    rpr = style.element.get_or_add_rPr()
    _set_rfonts(rpr)
    color = rpr.find(qn("w:color"))
    if color is not None:
        for att in ("w:themeColor", "w:themeShade", "w:themeTint"):
            if color.get(qn(att)) is not None:
                del color.attrib[qn(att)]


def run_font(run, size=BODY_PT, bold=False, italic=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    _set_rfonts(run._r.get_or_add_rPr())


def setup_document():
    doc = Document()
    for s in doc.sections:
        s.page_height, s.page_width = Inches(11.69), Inches(8.27)  # A4
        s.top_margin = s.bottom_margin = Inches(0.79)  # 2 cm
        s.left_margin = Inches(1.18)  # 3 cm
        s.right_margin = Inches(0.79)  # 2 cm
    styles = doc.styles
    style_font(styles["Normal"], BODY_PT)
    for lvl in (1, 2, 3):
        st = styles[f"Heading {lvl}"]
        style_font(st, HEAD_PT, bold=True)
        st.paragraph_format.space_before = Pt(14 if lvl == 1 else 10)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.line_spacing = 1.2
    # kiểu cho các dòng mục lục (TOC 1..3) để khi cập nhật mục lục vẫn là Times New Roman 13 đen
    for lvl in (1, 2, 3):
        name = f"toc {lvl}"
        try:
            st = styles[name]
        except KeyError:
            st = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = styles["Normal"]
        style_font(st, BODY_PT, bold=(lvl == 1))
        st.paragraph_format.left_indent = Inches(0.0 + 0.25 * (lvl - 1))
        st.paragraph_format.space_after = Pt(3)
        st.paragraph_format.line_spacing = 1.15
    return doc


def fmt(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=4.5, line=1.22, first=None, left=None):
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line
    if first is not None:
        pf.first_line_indent = Inches(first)
    if left is not None:
        pf.left_indent = Inches(left)


# ----------------------------------------------------------------------------- công thức OMML
def latex_to_oMath(latex: str):
    """LaTeX -> MathML -> OMML (m:oMath), định dạng Times/Cambria Math 13pt, màu đen."""
    mathml = l2m.convert(latex)
    omml = _XSLT(etree.fromstring(mathml.encode("utf-8"))).getroot()
    omath = omml if omml.tag == f"{{{M_NS}}}oMath" else next(omml.iter(f"{{{M_NS}}}oMath"))
    for r in omath.iter(f"{{{M_NS}}}r"):
        for old in r.findall(f"{{{W_NS}}}rPr"):
            r.remove(old)
        rpr = etree.Element(f"{{{W_NS}}}rPr")
        rf = etree.SubElement(rpr, f"{{{W_NS}}}rFonts")
        for att in ("ascii", "hAnsi"):
            rf.set(f"{{{W_NS}}}{att}", "Cambria Math")
        etree.SubElement(rpr, f"{{{W_NS}}}color").set(f"{{{W_NS}}}val", "000000")
        etree.SubElement(rpr, f"{{{W_NS}}}sz").set(f"{{{W_NS}}}val", str(BODY_PT * 2))
        etree.SubElement(rpr, f"{{{W_NS}}}szCs").set(f"{{{W_NS}}}val", str(BODY_PT * 2))
        t = r.find(f"{{{M_NS}}}t")
        r.insert(list(r).index(t) if t is not None else len(r), rpr)
    return omath


_TOKEN = re.compile(r"(\$[^$]+\$|\*\*[^*]+\*\*|__[^_]+__)")


def add_rich(p, text, size=BODY_PT, bold=False, italic=False):
    """Thêm văn bản có đánh dấu: $latex$ = công thức nội dòng, **đậm**, __nghiêng__."""
    for tok in _TOKEN.split(text):
        if not tok:
            continue
        if tok.startswith("$") and tok.endswith("$") and len(tok) > 2:
            p._p.append(latex_to_oMath(tok[1:-1]))
        elif tok.startswith("**"):
            run_font(p.add_run(tok[2:-2]), size, True, italic)
        elif tok.startswith("__"):
            run_font(p.add_run(tok[2:-2]), size, bold, True)
        else:
            run_font(p.add_run(tok), size, bold, italic)


# ----------------------------------------------------------------------------- bộ dựng báo cáo
class Report:
    def __init__(self):
        self.doc = setup_document()
        self.chapter = 0
        self.counters = {}
        self.expected = {}

    # --- tiêu đề
    def h(self, level, text):
        p = self.doc.add_paragraph(style=f"Heading {level}")
        fmt(p, WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.LEFT, 14 if level == 1 else 10, 6, 1.2)
        p.paragraph_format.keep_with_next = True
        if level == 1:
            p.paragraph_format.page_break_before = True
        run_font(p.add_run(text), HEAD_PT, True)
        return p

    def chapter_h1(self, number, text):
        self.chapter = number
        self.h(1, text)

    def page_break(self):
        pass

    # --- đoạn văn
    def p(self, text, indent=True, after=4.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
        par = self.doc.add_paragraph()
        fmt(par, align, 0, after, 1.22, first=0.4 if indent else None)
        add_rich(par, text)
        return par

    def bullets(self, items, marker="–"):
        for it in items:
            par = self.doc.add_paragraph()
            fmt(par, WD_ALIGN_PARAGRAPH.JUSTIFY, 0, 2.5, 1.22, first=-0.25, left=0.65)
            add_rich(par, f"{marker}\u00A0\u00A0{it}")

    def numbered(self, items):
        for i, it in enumerate(items, 1):
            par = self.doc.add_paragraph()
            fmt(par, WD_ALIGN_PARAGRAPH.JUSTIFY, 0, 2.5, 1.22, first=-0.3, left=0.7)
            add_rich(par, f"{i}.\u00A0\u00A0{it}")

    def code(self, text):
        for line in text.strip("\n").split("\n"):
            par = self.doc.add_paragraph()
            fmt(par, WD_ALIGN_PARAGRAPH.LEFT, 0, 0, 1.0, left=0.4)
            r = par.add_run(line if line else " ")
            run_font(r, BODY_PT)
            r.font.name = "Courier New"
            _set_rfonts(r._r.get_or_add_rPr(), "Courier New")
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # --- nhãn đánh số
    def _label(self, kind):
        key = (kind, self.chapter)
        self.counters[key] = self.counters.get(key, 0) + 1
        n = self.counters[key]
        return f"{self.chapter}.{n}" if self.chapter else str(n)

    def caption(self, kind, text, key=None):
        label = self._label(kind)
        if key is not None:
            assert self.expected.get(key, label) == label, f"{key}: số thứ tự {label} khác dự kiến {self.expected[key]}"
        name = {"fig": "Hình", "tab": "Bảng", "eq": "Công thức"}[kind]
        par = self.doc.add_paragraph()
        fmt(par, WD_ALIGN_PARAGRAPH.CENTER, 2, 10, 1.15)
        add_rich(par, f"**{name} {label}.** {text}", italic=False)
        return label

    # --- công thức hiển thị có số thứ tự bên phải
    def eq(self, latex, key=None):
        label = self._label("eq")
        if key is not None:
            assert self.expected.get(key, label) == label, f"{key}: {label} != {self.expected[key]}"
        tbl = self.doc.add_table(rows=1, cols=3)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        widths = [Inches(0.45), Inches(4.95), Inches(0.9)]
        for cell, w in zip(tbl.rows[0].cells, widths):
            cell.width = w
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        mid = tbl.rows[0].cells[1].paragraphs[0]
        fmt(mid, WD_ALIGN_PARAGRAPH.CENTER, 3, 3, 1.0)
        omp = OxmlElement("m:oMathPara")
        omp.append(latex_to_oMath(latex))
        mid._p.append(omp)
        right = tbl.rows[0].cells[2].paragraphs[0]
        fmt(right, WD_ALIGN_PARAGRAPH.RIGHT, 3, 3, 1.0)
        run_font(right.add_run(f"({label})"))
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)
        return label

    # --- bảng
    def table(self, headers, rows, widths, caption, key=None, align=None):
        label = self._label("tab")
        if key is not None:
            assert self.expected.get(key, label) == label, f"{key}: {label} != {self.expected[key]}"
        cap = self.doc.add_paragraph()
        fmt(cap, WD_ALIGN_PARAGRAPH.CENTER, 6, 4, 1.15)
        cap.paragraph_format.keep_with_next = True
        add_rich(cap, f"**Bảng {label}.** {caption}")
        tbl = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tblPr = tbl._tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "6"); el.set(qn("w:space"), "0"); el.set(qn("w:color"), "000000")
            borders.append(el)
        tblPr.append(borders)
        align = align or ["L"] + ["C"] * (len(headers) - 1)
        amap = {"L": WD_ALIGN_PARAGRAPH.LEFT, "C": WD_ALIGN_PARAGRAPH.CENTER, "J": WD_ALIGN_PARAGRAPH.JUSTIFY}
        for r_i, row in enumerate([headers] + rows):
            for c_i, val in enumerate(row):
                cell = tbl.rows[r_i].cells[c_i]
                cell.width = Inches(widths[c_i])
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                par = cell.paragraphs[0]
                fmt(par, WD_ALIGN_PARAGRAPH.CENTER if r_i == 0 else amap[align[c_i]], 2, 2, 1.1)
                add_rich(par, str(val), bold=(r_i == 0))
                if r_i == 0:
                    shd = OxmlElement("w:shd")
                    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "D9D9D9")
                    cell._tc.get_or_add_tcPr().append(shd)
        if rows:
            # tiêu đề bảng lặp lại khi sang trang
            trPr = tbl.rows[0]._tr.get_or_add_trPr()
            th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
        sp = self.doc.add_paragraph(); fmt(sp, WD_ALIGN_PARAGRAPH.LEFT, 0, 4, 1.0)
        return label

    # --- hình
    def figure(self, path, width, caption, key=None):
        label_preview = None
        par = self.doc.add_paragraph()
        fmt(par, WD_ALIGN_PARAGRAPH.CENTER, 6, 2, 1.0)
        par.paragraph_format.keep_with_next = True
        par.add_run().add_picture(str(path), width=Inches(width))
        return self.caption("fig", caption, key)

    # --- mục lục & số trang
    def toc(self):
        par = self.doc.add_paragraph()
        fmt(par, WD_ALIGN_PARAGRAPH.LEFT, 0, 0, 1.15)
        run = par.add_run()
        for typ, text in (("begin", None), (None, r'TOC \o "1-3" \h \z \u'), ("separate", None), ("text", "Nhấn chuột phải vào đây và chọn «Update Field» (hoặc nhấn F9) để cập nhật mục lục."), ("end", None)):
            if typ in ("begin", "separate", "end"):
                fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), typ); run._r.append(fc)
            elif typ == "text":
                t = OxmlElement("w:t"); t.text = text; run._r.append(t)
            else:
                it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = text; run._r.append(it)
        run_font(run, BODY_PT)

    def page_numbers(self):
        for s in self.doc.sections:
            p = s.footer.paragraphs[0]
            fmt(p, WD_ALIGN_PARAGRAPH.CENTER, 0, 0, 1.0)
            run = p.add_run()
            for typ in ("begin", "instr", "separate", "text", "end"):
                if typ in ("begin", "separate", "end"):
                    fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), typ); run._r.append(fc)
                elif typ == "instr":
                    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = "PAGE"; run._r.append(it)
                else:
                    t = OxmlElement("w:t"); t.text = "1"; run._r.append(t)
            run_font(run, BODY_PT)

    def save(self, path):
        self.doc.save(path)
