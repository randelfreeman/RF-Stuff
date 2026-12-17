#!/usr/bin/env python3
"""Convert a Markdown due-diligence report into a printable, styled DOCX.

Usage:
    python tools/build_docx.py 2026-12-17_EPAM_Systems_EPAM/EPAM_DD_Report.md [-o out.docx] [--landscape]

Supports: # headings (1-4), paragraphs, **bold**, *italic*, `code`, [links](url),
- / * bullets (nested by 2 spaces), 1. numbered lists, > callouts, --- rules,
| pipe | tables |, ![caption](image.png) images (paths relative to the .md file),
and a <!-- pagebreak --> marker.
"""
import argparse
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

GREEN = RGBColor(0x0B, 0x5E, 0x3C)
GREY = RGBColor(0x55, 0x55, 0x55)
HEADER_FILL = "0B5E3C"
ZEBRA_FILL = "EAF3EE"
CALLOUT_FILL = "FBF6E3"

INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def shade(cell_or_par, fill):
    el = cell_or_par._tc if hasattr(cell_or_par, "_tc") else cell_or_par._p
    pr = el.get_or_add_tcPr() if hasattr(cell_or_par, "_tc") else el.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pr.append(shd)


def add_runs(par, text, size=None, color=None, bold=False):
    for part in INLINE.split(text):
        if not part:
            continue
        b, i, mono = bold, False, False
        if part.startswith("**") and part.endswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("`") and part.endswith("`"):
            part, mono = part[1:-1], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        elif part.startswith("["):
            m = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part)
            part = f"{m.group(1)} ({m.group(2)})" if m.group(2).startswith("http") else m.group(1)
        run = par.add_run(part)
        run.bold, run.italic = b, i
        if mono:
            run.font.name = "Consolas"
        if size:
            run.font.size = Pt(size)
        if color:
            run.font.color.rgb = color


def page_number_footer(section, label):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"{label}  ·  Page ")
    r.font.size, r.font.color.rgb = Pt(8), GREY
    for code in ("begin", None, "end"):
        run = p.add_run()
        run.font.size = Pt(8)
        if code:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), code)
            run._r.append(fc)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = "PAGE"
            run._r.append(it)


def setup(doc, landscape, label):
    s = doc.sections[0]
    s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    if landscape:
        s.orientation = WD_ORIENT.LANDSCAPE
        s.page_width, s.page_height = s.page_height, s.page_width
    for m in ("left_margin", "right_margin"):
        setattr(s, m, Cm(1.8))
    s.top_margin = s.bottom_margin = Cm(1.6)
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Arial", Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    st.paragraph_format.space_after = Pt(4)
    for lvl, size in ((1, 16), (2, 13), (3, 11), (4, 10)):
        h = doc.styles[f"Heading {lvl}"]
        h.font.name, h.font.size, h.font.color.rgb, h.font.bold = "Arial", Pt(size), GREEN, True
        h.element.rPr.rFonts.set(qn("w:asciiTheme"), "")  # stop theme font override
        h.paragraph_format.space_before = Pt(12 if lvl <= 2 else 8)
        h.paragraph_format.space_after = Pt(4)
    page_number_footer(s, label)


def flush_table(doc, rows):
    rows = [r for r in rows if not re.match(r"^\s*\|?\s*:?-{2,}", r)]
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    ncol = max(len(r) for r in cells)
    t = doc.add_table(rows=len(cells), cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ri, row in enumerate(cells):
        for ci in range(ncol):
            txt = row[ci] if ci < len(row) else ""
            cell = t.cell(ri, ci)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            if re.fullmatch(r"[-+(]?[\d.,%x×$£€¥\s)]+[a-zA-Z%]{0,3}", txt or "-") and ri > 0:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if ri == 0:
                add_runs(p, txt.replace("**", ""), size=8, color=RGBColor(255, 255, 255), bold=True)
                shade(cell, HEADER_FILL)
            else:
                add_runs(p, txt, size=8, bold=(ci == 0))
                if ri % 2 == 1:
                    shade(cell, ZEBRA_FILL)
    # repeat header row on each page
    trPr = t.rows[0]._tr.get_or_add_trPr()
    h = OxmlElement("w:tblHeader")
    h.set(qn("w:val"), "true")
    trPr.append(h)
    doc.add_paragraph()


def convert(md_path: Path, out: Path, landscape: bool):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), md_path.stem)
    doc = Document()
    setup(doc, landscape, title)
    table_buf, in_code = [], False
    for raw in lines + [""]:
        line = raw.rstrip()
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            p = doc.add_paragraph()
            add_runs(p, f"`{line}`" if line else "", size=8.5)
            continue
        if line.lstrip().startswith("|"):
            table_buf.append(line)
            continue
        if table_buf:
            flush_table(doc, table_buf)
            table_buf = []
        if not line.strip():
            continue
        if line.strip() == "<!-- pagebreak -->":
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            continue
        if line.strip().startswith("<!--"):
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            lvl = len(m.group(1))
            if lvl == 1:
                p = doc.add_paragraph()
                add_runs(p, m.group(2), size=20, color=GREEN, bold=True)
                bar = doc.add_paragraph()
                shade(bar, HEADER_FILL)
                bar.paragraph_format.space_after = Pt(8)
                bar.add_run(" ").font.size = Pt(2)
            else:
                doc.add_heading(m.group(2).replace("**", ""), level=lvl - 1 if lvl > 1 else 1)
            continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", line.strip())
        if m:
            img = (md_path.parent / m.group(2)).resolve()
            if img.exists():
                width = Cm(24) if landscape else Cm(16.5)
                doc.add_picture(str(img), width=width)
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                if m.group(1):
                    cap = doc.add_paragraph()
                    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    add_runs(cap, f"*{m.group(1)}*", size=8, color=GREY)
            else:
                print(f"warning: image not found: {img}", file=sys.stderr)
            continue
        if re.match(r"^\s*(-{3,}|\*{3,})\s*$", line):
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            continue
        m = re.match(r"^(\s*)[-*+]\s+(.*)", line)
        if m:
            depth = min(len(m.group(1)) // 2, 2)
            p = doc.add_paragraph(style="List Bullet" + (f" {depth + 1}" if depth else ""))
            add_runs(p, m.group(2))
            continue
        m = re.match(r"^(\s*)\d+[.)]\s+(.*)", line)
        if m:
            p = doc.add_paragraph(style="List Number")
            add_runs(p, m.group(2))
            continue
        if line.startswith(">"):
            p = doc.add_paragraph()
            shade(p, CALLOUT_FILL)
            p.paragraph_format.left_indent = Cm(0.3)
            add_runs(p, line.lstrip("> "), size=9.5)
            continue
        add_runs(doc.add_paragraph(), line.strip())
    doc.save(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("markdown", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--landscape", action="store_true")
    a = ap.parse_args()
    convert(a.markdown, a.out or a.markdown.with_suffix(".docx"), a.landscape)
