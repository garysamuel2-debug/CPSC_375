"""Render report_content.BLOCKS to Project_Final_Report.pdf (via HTML + Chromium) and .docx.

Run from anywhere:  _build/.venv/Scripts/python.exe _build/build_report.py
"""
import html
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from playwright.sync_api import sync_playwright

import report_content as rc

BUILD = Path(__file__).resolve().parent
ROOT = BUILD.parent
OUT_PDF = ROOT / "Project_Final_Report.pdf"
OUT_DOCX = ROOT / "Project_Final_Report.docx"
HTML_PATH = BUILD / "report.html"

INLINE = re.compile(r"(\*\*.+?\*\*|\*.+?\*)")


def inline_runs(text):
    """Split **bold** / *italic* markup into (text, bold, italic) runs."""
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            yield part[2:-2], True, False
        elif part.startswith("*") and part.endswith("*"):
            yield part[1:-1], False, True
        else:
            yield part, False, False


def inline_html(text):
    out = []
    for t, b, i in inline_runs(text):
        t = html.escape(t)
        out.append(f"<b>{t}</b>" if b else f"<i>{t}</i>" if i else t)
    return "".join(out)


def split_caption(cap):
    """'Table 1. Rest...' -> ('Table 1.', 'Rest...')"""
    m = re.match(r"^((?:Table|Figure) [A-Z]?\w*\.)\s*(.*)$", cap, re.S)
    return (m.group(1), m.group(2)) if m else ("", cap)


# --------------------------------------------------------------------------- HTML / PDF
CSS = """
@page { size: Letter; margin: 1in 1in 0.9in 1in; }
body { font-family: 'Times New Roman', Times, serif; font-size: 11.5pt; line-height: 1.38; color: #111; }
.title { text-align: center; font-size: 19pt; font-weight: bold; margin: 0 0 6pt; line-height: 1.2; }
.meta { text-align: center; font-size: 12pt; margin: 2pt 0; }
h2 { font-size: 14.5pt; margin: 18pt 0 6pt; page-break-after: avoid; }
h3 { font-size: 12.5pt; margin: 13pt 0 5pt; page-break-after: avoid; }
p { margin: 0 0 8pt; }
ul { margin: 0 0 8pt; padding-left: 22pt; }
li { margin-bottom: 4pt; }
.cap { font-size: 10pt; margin: 4pt 0 10pt; line-height: 1.3; }
.cap b { font-weight: bold; }
.tblwrap { page-break-inside: avoid; margin: 6pt 0 12pt; }
.tblwrap .cap { margin: 0 0 4pt; }
table { border-collapse: collapse; font-size: 10pt; line-height: 1.25; }
th { background: #e6e6e6; font-weight: bold; text-align: left; }
th, td { border: 1px solid #444; padding: 3pt 5pt; vertical-align: top; }
figure { margin: 8pt 0 6pt; text-align: center; page-break-inside: avoid; }
figure img { display: block; margin: 0 auto 2pt; }
figure .cap { text-align: left; }
ol.refs { padding-left: 0; list-style: none; font-size: 11pt; }
ol.refs li { padding-left: 26pt; text-indent: -26pt; margin-bottom: 5pt; word-break: break-word; }
"""


def block_html(block):
    kind = block[0]
    if kind == "h2":
        return f"<h2>{inline_html(block[1])}</h2>"
    if kind == "h3":
        return f"<h3>{inline_html(block[1])}</h3>"
    if kind == "p":
        return f"<p>{inline_html(block[1])}</p>"
    if kind == "bullets":
        return "<ul>" + "".join(f"<li>{inline_html(x)}</li>" for x in block[1]) + "</ul>"
    if kind == "refs":
        return '<ol class="refs">' + "".join(
            f"<li>[{n}] {inline_html(x)}</li>" for n, x in enumerate(block[1], 1)) + "</ol>"
    if kind == "figure":
        _, rel, cap, width = block
        src = (BUILD / rel).resolve().as_uri()
        label, rest = split_caption(cap)
        return (f'<figure><img src="{src}" style="width:{width}in"><div class="cap"><b>{html.escape(label)}</b> '
                f"{inline_html(rest)}</div></figure>")
    if kind == "table":
        _, headers, rows, cap, widths = block
        label, rest = split_caption(cap)
        cols = "".join(f'<col style="width:{w}in">' for w in widths)
        head = "".join(f"<th>{inline_html(h)}</th>" for h in headers)
        body = "".join("<tr>" + "".join(f"<td>{inline_html(c)}</td>" for c in r) + "</tr>" for r in rows)
        return (f'<div class="tblwrap"><div class="cap"><b>{html.escape(label)}</b> {inline_html(rest)}</div>'
                f'<table style="width:{sum(widths)}in"><colgroup>{cols}</colgroup><thead><tr>{head}</tr></thead>'
                f"<tbody>{body}</tbody></table></div>")
    raise ValueError(kind)


def build_pdf():
    parts = [f'<div class="title">{html.escape(rc.TITLE)}</div>',
             f'<div class="meta">{html.escape(rc.SUBTITLE)}</div>',
             f'<div class="meta">{html.escape(rc.AUTHORS)}</div>',
             f'<div class="meta" style="margin-bottom:14pt">{html.escape(rc.DATE)}</div>']
    parts += [block_html(b) for b in rc.BLOCKS]
    HTML_PATH.write_text(f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(rc.TITLE)}</title>'
                         f"<style>{CSS}</style></head><body>{''.join(parts)}</body></html>", encoding="utf-8")
    footer = ('<div style="width:100%;text-align:center;font-family:Times New Roman,serif;font-size:10pt;">'
              '<span class="pageNumber"></span></div>')
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(HTML_PATH.as_uri(), wait_until="load")
        page.pdf(path=str(OUT_PDF), format="Letter", print_background=True, display_header_footer=True,
                 header_template="<span></span>", footer_template=footer,
                 margin={"top": "1in", "bottom": "0.9in", "left": "1in", "right": "1in"})
        browser.close()


# --------------------------------------------------------------------------- DOCX
def add_runs(par, text, size=None):
    for t, b, i in inline_runs(text):
        r = par.add_run(t)
        r.bold, r.italic = b or None, i or None
        if size:
            r.font.size = Pt(size)


def shade(cell, fill="E6E6E6"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def caption(doc, cap, before=True):
    label, rest = split_caption(cap)
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(4 if not before else 8)
    par.paragraph_format.space_after = Pt(3 if before else 10)
    r = par.add_run(label + " ")
    r.bold = True
    r.font.size = Pt(10)
    add_runs(par, rest, size=10)
    if before:
        par.paragraph_format.keep_with_next = True
    return par


def add_page_number(section):
    par = section.footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    run.append(t)
    fld.append(run)
    par._p.append(fld)


def build_docx():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(1))
    add_page_number(sec)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(11.5)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.15
    for name, size in (("Heading 2", 14.5), ("Heading 3", 12.5)):
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        st.element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        st.element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.italic = False
        st.font.color.rgb = RGBColor(0x11, 0x11, 0x11)
        st.paragraph_format.space_before = Pt(16 if name == "Heading 2" else 11)
        st.paragraph_format.space_after = Pt(5)

    for text, size, bold in ((rc.TITLE, 19, True), (rc.SUBTITLE, 12, False), (rc.AUTHORS, 12, False),
                             (rc.DATE, 12, False)):
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_after = Pt(2 if size == 12 else 6)
        r = par.add_run(text)
        r.bold, r.font.size = bold, Pt(size)
    doc.paragraphs[-1].paragraph_format.space_after = Pt(14)

    for block in rc.BLOCKS:
        kind = block[0]
        if kind == "h2":
            doc.add_heading(block[1], level=2)
        elif kind == "h3":
            doc.add_heading(block[1], level=3)
        elif kind == "p":
            add_runs(doc.add_paragraph(), block[1])
        elif kind == "bullets":
            for item in block[1]:
                par = doc.add_paragraph(style="List Bullet")
                par.paragraph_format.space_after = Pt(4)
                add_runs(par, item)
        elif kind == "refs":
            for n, item in enumerate(block[1], 1):
                par = doc.add_paragraph()
                par.paragraph_format.left_indent = Inches(0.36)
                par.paragraph_format.first_line_indent = Inches(-0.36)
                par.paragraph_format.space_after = Pt(5)
                add_runs(par, f"[{n}] {item}", size=11)
        elif kind == "figure":
            _, rel, cap, width = block
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.keep_with_next = True
            par.paragraph_format.space_after = Pt(0)
            par.add_run().add_picture(str((BUILD / rel).resolve()), width=Inches(width))
            caption(doc, cap, before=False)
        elif kind == "table":
            _, headers, rows, cap, widths = block
            caption(doc, cap, before=True)
            t = doc.add_table(rows=1, cols=len(headers))
            t.style = "Table Grid"
            t.alignment = WD_TABLE_ALIGNMENT.LEFT
            t.autofit = False
            for row_cells, values, is_head in [(t.rows[0].cells, headers, True)] + \
                    [(t.add_row().cells, r, False) for r in rows]:
                for cell, val, w in zip(row_cells, values, widths):
                    cell.width = Inches(w)
                    par = cell.paragraphs[0]
                    par.paragraph_format.space_after = Pt(0)
                    par.paragraph_format.line_spacing = 1.0
                    add_runs(par, f"**{val}**" if is_head and val else val, size=10)
                    if is_head:
                        shade(cell)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        else:
            raise ValueError(kind)
    doc.save(OUT_DOCX)


if __name__ == "__main__":
    build_docx()
    print("wrote", OUT_DOCX)
    build_pdf()
    print("wrote", OUT_PDF)
