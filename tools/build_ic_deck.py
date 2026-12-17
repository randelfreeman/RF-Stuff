#!/usr/bin/env python3
"""Build the Investment Committee memo deck (16:9 PPTX, house style of the EPAM IC memo deck)
from a JSON spec. Optionally converts to PDF with LibreOffice.

Usage:
    python tools/build_ic_deck.py 2026-12-17_EPAM_Systems_EPAM/ic_deck.json [-o out.pptx] [--pdf]

Spec format: see templates/ic_deck_spec_template.json and prompts/ic_memo.md.
Inline markup inside any text: **bold**, [red]..[/red], [blue]..[/blue], [green]..[/green], [grey]..[/grey].
Any string still starting with "TBD" aborts the build (unfilled template).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---- palette / type (measured from the reference deck) -------------------------------------
NAVY, NAVY_DK, NAVY_MID, NAVY_LN = "14243F", "12233D", "2A3F61", "263C5E"
BLUE, RED, GREEN = "2F6FD0", "B3392B", "2E7D4F"
GREY_BG, GREY_LN, GREY_LN2 = "F1F3F6", "C9D0DA", "D9DEE6"
INK, INK2, MUTED, PALE, PALE2 = "14243F", "2B3A52", "5C6A7F", "DCE6F4", "8EA4C2"
WHITE = "FFFFFF"
FONT = "Archivo"
W, H = 20.0, 11.25
LM, CW = 0.79, 18.42            # left margin, content width
TAG_COLORS = {"red": RED, "blue": BLUE, "green": GREEN, "grey": MUTED}
MARK = re.compile(r"(\*\*.+?\*\*|\[(?:red|blue|green|grey)\].+?\[/(?:red|blue|green|grey)\])")


def rgb(h):
    return RGBColor.from_string(h)


# ---- primitives -----------------------------------------------------------------------------
def rect(slide, x, y, w, h, fill, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def runs(par, text, size, color, bold=False):
    for part in MARK.split(str(text)):
        if not part:
            continue
        b, c = bold, color
        if part.startswith("**"):
            part, b = part[2:-2], True
        else:
            m = re.match(r"\[(red|blue|green|grey)\](.+)\[/\1\]$", part, re.S)
            if m:
                part, c, b = m.group(2), TAG_COLORS[m.group(1)], True
        r = par.add_run()
        r.text = part
        r.font.name, r.font.size, r.font.bold = FONT, Pt(size), b
        r.font.color.rgb = rgb(c)


def text(slide, x, y, w, h, content, size=18, color=INK2, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=1.12, italic=False, caps_track=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(0.02))
    paras = content if isinstance(content, list) else [content]
    for i, ptxt in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment, p.line_spacing = align, spacing
        if i:
            p.space_before = Pt(size * 0.45)
        runs(p, ptxt, size, color, bold)
        for r in p.runs:
            r.font.italic = italic
            if caps_track:
                r.font._rPr.set("spc", "300")
    return tb


def est_h(content, width_in, size, spacing=1.12, gap=0.45):
    """Rough height (in) of wrapped text — keeps the flow layout from overlapping."""
    paras = content if isinstance(content, list) else [content]
    cpl = max(8, width_in * 72 / (size * 0.50))
    lines = sum(max(1, -(-len(re.sub(r"\*\*|\[/?\w+\]", "", str(p))) // int(cpl))) for p in paras)
    return lines * size * spacing * 1.2 / 72 + (len(paras) - 1) * size * gap / 72


# ---- chrome -------------------------------------------------------------------------------
def header(slide, kicker, tag, title):
    text(slide, LM, 0.46, 13.5, 0.43, kicker.upper(), 18, BLUE, True, caps_track=True)
    if tag:
        tw = max(1.25, 0.95 + 0.16 * len(tag))
        rect(slide, W - LM - tw, 0.46, tw, 0.53, NAVY)
        text(slide, W - LM - tw, 0.46, tw, 0.53, tag.upper(), 15, WHITE, True, PP_ALIGN.CENTER,
             MSO_ANCHOR.MIDDLE, caps_track=True)
    rect(slide, LM, 1.16, CW, 0.02, NAVY)
    size = 34.5 if len(title) <= 70 else 30
    th = est_h(title, CW, size, 1.0) + 0.1
    text(slide, LM, 1.40, CW, th, title, size, INK, True, spacing=1.0)
    return 1.40 + th + 0.22


def footnote(slide, note, y=None):
    if note:
        text(slide, LM, y or 10.55, CW, 0.5, note, 13.5, MUTED, italic=True)


def kpi_row(slide, y, kpis, x=LM, w=CW, dark=False, h=2.05):
    n = len(kpis)
    if not dark:
        rect(slide, x, y, w, h, GREY_LN)
    gap = 0.12
    tw = (w - gap * (n - 1)) / n
    for i, k in enumerate(kpis):
        tx = x + i * (tw + gap)
        hl = k.get("highlight")
        fill = BLUE if (dark and hl) else NAVY_DK if dark else (WHITE if hl else GREY_BG)
        rect(slide, tx, y, tw, h, fill, line=BLUE if (hl and not dark) else None)
        vcol = WHITE if dark else TAG_COLORS.get(k.get("color"), BLUE if hl else INK)
        vs = 45 if dark else 36
        text(slide, tx + 0.25, y + 0.25, tw - 0.4, 0.95, k["value"], vs, vcol, True)
        text(slide, tx + 0.25, y + 0.25 + vs / 44 + 0.05, tw - 0.4, h - 1.2, k["label"],
             17.25 if dark else 16, PALE if dark else MUTED)
    return y + h + 0.3


def bullets(slide, x, y, w, items, marker=BLUE, size=17, color=INK2, bold=False, gap=0.16):
    for it in items:
        h = est_h(it, w - 0.4, size)
        rect(slide, x, y + size / 72 * 0.62, 0.17, 0.10, marker)
        text(slide, x + 0.33, y, w - 0.33, h, it, size, color, bold)
        y += h + gap
    return y


def table(slide, x, y, w, spec, size=15.5):
    cols, rows = spec["columns"], spec["rows"]
    widths = spec.get("widths") or [1] * len(cols)
    tot = sum(widths)
    rh = spec.get("row_height", 0.58)
    shp = slide.shapes.add_table(len(rows) + 1, len(cols), Inches(x), Inches(y), Inches(w),
                                 Inches(rh * (len(rows) + 1)))
    t = shp.table
    tblPr = t._tbl.tblPr
    tblPr.set("bandRow", "0")
    tblPr.set("firstRow", "0")
    style = tblPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}tableStyleId")
    if style is not None:
        style.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"  # "No Style, Table Grid"
    for j, wd in enumerate(widths):
        t.columns[j].width = Inches(w * wd / tot)
    hdr_fill = BLUE if spec.get("header") == "blue" else NAVY
    hl_col = spec.get("highlight_col")
    for i in range(len(rows) + 1):
        t.rows[i].height = Inches(rh)
        for j in range(len(cols)):
            c = t.cell(i, j)
            val = cols[j] if i == 0 else (rows[i - 1][j] if j < len(rows[i - 1]) else "")
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(hdr_fill if i == 0 else (GREY_BG if i % 2 == 0 else WHITE))
            for side in ("left", "right"):
                setattr(c, f"margin_{side}", Inches(0.1))
            c.margin_top = c.margin_bottom = Inches(0.04)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT if spec.get("numeric", True) else PP_ALIGN.LEFT
            if i == 0:
                runs(p, str(val).upper(), size - 2, WHITE, True)
            else:
                bold = (j == 0 and spec.get("bold_first", True)) or (hl_col is not None and j == hl_col)
                runs(p, val, size, BLUE if (hl_col is not None and j == hl_col) else INK2, bold)
    return y + rh * (len(rows) + 1) + 0.25


# ---- block flow inside a column -------------------------------------------------------------
def render_blocks(slide, x, y, w, blocks, dark=False, base=None):
    ink = WHITE if dark else INK2
    head = WHITE if dark else INK
    for b in blocks:
        if "heading" in b:
            text(slide, x, y, w, 0.5, b["heading"], 20.25, head, True)
            y += 0.55
            if b.get("rule", True):
                rect(slide, x, y, min(w, 8.88) if not dark else 1.25, 0.02, BLUE if dark else GREY_LN)
                y += 0.22
        elif "subheading" in b:
            text(slide, x, y, w, 0.45, b["subheading"], 17, head if not dark else PALE2, True)
            y += 0.5
        elif "text" in b:
            sz = b.get("size", 17)
            h = est_h(b["text"], w, sz)
            text(slide, x, y, w, h, b["text"], sz, PALE if dark else ink, b.get("bold", False),
                 italic=b.get("italic", False))
            y += h + 0.15
        elif "bullets" in b:
            mk = {"grey": GREY_LN, "blue": BLUE, "red": RED}.get(b.get("marker", "blue"), BLUE)
            y = bullets(slide, x, y, w, b["bullets"], mk, b.get("size", 17),
                        PALE if dark else ink, b.get("bold", False)) + 0.05
        elif "table" in b:
            y = table(slide, x, y, w, b["table"], b["table"].get("size", 15.5))
        elif "image" in b:
            p = (base / b["image"]) if base else Path(b["image"])
            hh = b.get("height", 4.5)
            if p.exists():
                slide.shapes.add_picture(str(p), Inches(x), Inches(y), width=Inches(w), height=Inches(hh)) \
                    if b.get("stretch") else _fit_picture(slide, p, x, y, w, hh)
            else:
                rect(slide, x, y, w, hh, GREY_BG)
                text(slide, x, y, w, hh, f"[missing chart: {b['image']}]", 16, RED, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
                print(f"warning: image not found {p}", file=sys.stderr)
            y += hh + 0.08
            if b.get("caption"):
                h = est_h(b["caption"], w, 13.5)
                text(slide, x, y, w, h, b["caption"], 13.5, MUTED, italic=True)
                y += h + 0.1
        elif "kpis" in b:
            y = kpi_row(slide, y, b["kpis"], x, w, dark, h=b.get("height", 1.75))
        elif "big" in b:
            g = b["big"]
            text(slide, x, y, w, 0.46, g.get("label", "").upper(), 19.5, PALE2, True, caps_track=True)
            vs = 97.5 if len(g["value"]) <= 6 else 66
            text(slide, x, y + 0.55, w, 1.5, g["value"], vs, WHITE, True, spacing=0.9)
            y += 2.45
            if g.get("text"):
                h = est_h(g["text"], w, 18)
                text(slide, x, y, w, h, g["text"], 18, PALE)
                y += h + 0.2
            rect(slide, x, y, 1.25, 0.02, BLUE)
            y += 0.3
        elif "callout" in b:
            h = est_h(b["callout"], w - 0.6, 17) + 0.45
            rect(slide, x, y, w, h, GREY_BG if not dark else NAVY_MID)
            rect(slide, x, y, 0.06, h, BLUE if b.get("accent") == "blue" else NAVY)
            text(slide, x + 0.34, y + 0.22, w - 0.6, h - 0.3, b["callout"], 17, ink)
            y += h + 0.2
        elif "bars" in b:   # probability / ranking bars: [{"label","value","text","highlight"}]
            for bar in b["bars"]:
                rect(slide, x, y, w, 0.5, BLUE if bar.get("highlight") else (NAVY_MID if dark else GREY_LN))
                text(slide, x + 0.2, y, w - 2.2, 0.5, bar["label"], 16, WHITE, True, anchor=MSO_ANCHOR.MIDDLE)
                text(slide, x + w - 2.0, y, 1.85, 0.5, bar["value"], 16, WHITE, True, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)
                y += 0.6
                if bar.get("text"):
                    h = est_h(bar["text"], w, 15)
                    text(slide, x, y, w, h, bar["text"], 15, PALE if dark else ink)
                    y += h + 0.2
        elif "spacer" in b:
            y += b["spacer"]
    return y


def _fit_picture(slide, p, x, y, w, h):
    from PIL import Image
    iw, ih = Image.open(p).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    slide.shapes.add_picture(str(p), Inches(x + (w - pw) / 2), Inches(y), Inches(pw), Inches(ph))


# ---- slide types ----------------------------------------------------------------------------
def s_cover(prs, d, meta, base):
    sl = blank(prs)
    rect(sl, 0, 0, W, H, NAVY)
    text(sl, 0.92, 1.87, 10.3, 0.43, "INVESTMENT COMMITTEE MEMO", 18, PALE2, True, caps_track=True)
    rect(sl, 0.92, 2.53, 1.88, 0.03, BLUE)
    name = meta["company"]
    text(sl, 0.92, 3.01, 9.9, 2.2, name, 78 if len(name) <= 22 else 60, WHITE, True, spacing=0.95)
    text(sl, 0.92, 5.36, 10.3, 0.62, f"{meta['ticker_display']} — {d['question']}", 27, PALE)
    rect(sl, 0.92, 6.53, 4.34, 0.72, BLUE)
    text(sl, 0.92, 6.53, 4.34, 0.72, f"RECOMMENDATION: {meta['recommendation']}", 18, WHITE, True,
         PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, caps_track=True)
    rect(sl, 5.42, 6.53, 4.89, 0.72, NAVY, line=PALE2)
    text(sl, 5.42, 6.53, 4.89, 0.72, d.get("target_text", ""), 18, WHITE, True, PP_ALIGN.CENTER,
         MSO_ANCHOR.MIDDLE, caps_track=True)
    mx, mw = 0.92, 9.4 / max(1, len(d.get("meta", [])))
    for m in d.get("meta", []):
        text(sl, mx, 7.79, mw - 0.15, 0.9, [m["label"], m["value"]], 15, PALE2)
        mx += mw
    rect(sl, 11.23, 0, 0.02, 10.29, NAVY_LN)
    rect(sl, 11.91, 3.42, 7.42, 6.25, NAVY_LN)
    for i, s in enumerate(d.get("stats", [])[:3]):
        yy = 3.42 + i * 2.09
        rect(sl, 11.91, yy, 7.42, 2.07, NAVY_DK)
        text(sl, 12.2, yy + 0.25, 7.0, 1.14, s["value"], 51, BLUE if i == 2 else WHITE, True)
        text(sl, 12.2, yy + 1.43, 7.0, 0.5, s["label"], 18, PALE2)
    rect(sl, 0, 10.29, W, 0.02, NAVY_LN)
    text(sl, 1.0, 10.6, 18.6, 0.4, d.get("footer", f"Prepared for Investment Committee review | {meta['date']}"), 16.5, PALE2)


def s_content(prs, d, meta, base):
    """Generic: header, optional KPI row, 1–3 columns of blocks, optional footnote / bottom bar."""
    sl = blank(prs)
    y = header(sl, d["kicker"], d.get("tag"), d["title"])
    if d.get("kpis"):
        y = kpi_row(sl, y, d["kpis"], h=d.get("kpi_height", 2.05))
    cols = d.get("columns", [])
    gap = 0.55
    widths = [c.get("width", 1) for c in cols]
    avail = CW - gap * (len(cols) - 1)
    x = LM
    bottom = 10.6 if d.get("footnote") or d.get("bar") else 10.9
    if d.get("bar"):
        bottom -= 1.05
    for c, wd in zip(cols, widths):
        cw = avail * wd / sum(widths)
        style = c.get("style", "plain")
        dark = style == "dark"
        inner_x, inner_w, top = x, cw, y
        if style in ("grey", "dark", "bar"):
            ph = (c.get("height") or (bottom - y))
            rect(sl, x, y, cw, ph, NAVY_DK if dark else GREY_BG)
            if style == "bar":
                rect(sl, x, y, 0.06, ph, NAVY)
            elif style == "grey" and c.get("accent"):
                rect(sl, x, y, 0.06, ph, RED if c["accent"] == "red" else NAVY)
            inner_x, inner_w, top = x + 0.38, cw - 0.7, y + 0.33
        render_blocks(sl, inner_x, top, inner_w, c.get("blocks", []), dark, base)
        x += cw + gap
    if d.get("bar"):
        rect(sl, LM, 9.6, CW, 0.95, NAVY)
        text(sl, LM + 0.35, 9.6, CW - 0.7, 0.95, d["bar"], 16, WHITE, anchor=MSO_ANCHOR.MIDDLE)
    footnote(sl, d.get("footnote"))


def s_scenarios(prs, d, meta, base):
    sl = blank(prs)
    y = header(sl, d["kicker"], d.get("tag", "Scenarios"), d["title"])
    cases = d["cases"]   # [{"name":"Bear","prob":"27.5%"}...]
    cols = [""] + [f"{c['name']} ({c['prob']})" for c in cases]
    tspec = {"columns": cols, "rows": d["rows"], "widths": [1.5] + [1] * len(cases), "row_height": 0.62,
             "numeric": True, "size": 17}
    yy = table(sl, LM, y, 11.0, tspec, 17)
    if d.get("note"):
        bullets(sl, LM, yy + 0.1, 11.0, [d["note"]], BLUE, 16)
    rect(sl, 12.25, y, 6.96, 10.7 - y, NAVY_DK)
    render_blocks(sl, 12.66, y + 0.45, 6.3, [{"big": {"label": "Probability-weighted", "value": d["pw_value"],
                                                      "text": d.get("pw_text", "")}}] +
                  ([{"text": d["pw_note"], "size": 16}] if d.get("pw_note") else []), dark=True)
    footnote(sl, d.get("footnote"))


def s_tiles(prs, d, meta, base):
    sl = blank(prs)
    y = header(sl, d["kicker"], d.get("tag"), d["title"])
    tiles = d["tiles"][:6]
    ncol = 3 if len(tiles) > 4 else 2 if len(tiles) > 1 else 1
    nrow = -(-len(tiles) // ncol)
    gh = 10.85 - y
    rect(sl, LM, y, CW, gh, GREY_LN)
    tw, th = (CW - 0.02 * (ncol - 1)) / ncol, (gh - 0.02 * (nrow - 1)) / nrow
    for i, t in enumerate(tiles):
        tx, ty = LM + (i % ncol) * (tw + 0.02), y + (i // ncol) * (th + 0.02)
        rect(sl, tx, ty, tw, th, GREY_BG)
        text(sl, tx + 0.38, ty + 0.36, tw - 0.6, 0.46, f"{i + 1:02d}", 19.5,
             RED if t.get("severity") == "high" else BLUE, True)
        text(sl, tx + 0.38, ty + 0.88, tw - 0.6, 0.5, t["title"], 21, INK, True)
        text(sl, tx + 0.38, ty + 1.48, tw - 0.75, th - 1.6, t["text"], 17, INK2)


def s_calendar(prs, d, meta, base):
    sl = blank(prs)
    y = header(sl, d["kicker"], d.get("tag", "Catalysts"), d["title"])
    pr_col = {"CRITICAL": RED, "HIGH": BLUE, "MEDIUM": MUTED, "LOW": GREY_LN}
    rh = min(1.12, (10.85 - y) / max(1, len(d["events"])))
    for e in d["events"]:
        rect(sl, LM, y + 0.12, 2.6, 0.5, NAVY)
        text(sl, LM, y + 0.12, 2.6, 0.5, e["date"], 15, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        text(sl, LM + 2.95, y + 0.05, 12.6, 0.45, e["event"], 18.75, INK, True)
        text(sl, LM + 2.95, y + 0.5, 12.6, rh - 0.5, e.get("why", ""), 15.5, INK2)
        pr = e.get("priority", "HIGH").upper()
        rect(sl, W - LM - 2.0, y + 0.12, 2.0, 0.5, pr_col.get(pr, BLUE))
        text(sl, W - LM - 2.0, y + 0.12, 2.0, 0.5, pr, 14, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, caps_track=True)
        rect(sl, LM, y + rh - 0.05, CW, 0.01, GREY_LN2)
        y += rh
    footnote(sl, d.get("footnote"))


def s_numbered(prs, d, meta, base):
    sl = blank(prs)
    y = header(sl, d["kicker"], d.get("tag"), d["title"])
    items = d["items"]
    rh = min(1.25, (10.7 - y) / max(1, len(items)))
    for i, it in enumerate(items, 1):
        rect(sl, LM, y + 0.05, 0.55, 0.55, BLUE)
        text(sl, LM, y + 0.05, 0.55, 0.55, str(i), 18, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        text(sl, LM + 0.85, y, 5.6, rh - 0.1, it["title"], 18, INK, True)
        text(sl, LM + 6.8, y, CW - 6.8, rh - 0.1, it["text"], 16, INK2)
        rect(sl, LM, y + rh - 0.08, CW, 0.01, GREY_LN2)
        y += rh
    footnote(sl, d.get("footnote"))


def s_decision(prs, d, meta, base):
    sl = blank(prs)
    rect(sl, 0, 0, W, H, NAVY)
    text(sl, LM, 0.46, CW, 0.43, "INVESTMENT COMMITTEE DECISION", 18, PALE2, True, caps_track=True)
    rect(sl, LM, 1.07, CW, 0.02, BLUE)
    text(sl, LM, 1.41, CW, 1.4, f"Recommendation: {meta['recommendation']}", 63, WHITE, True)
    stats = d["stats"][:4]
    rect(sl, 0.92, 3.22, 18.17, 1.97, NAVY_MID)
    sw = 18.17 / len(stats)
    for i, s in enumerate(stats):
        hl = i == len(stats) - 1 and d.get("highlight_last", True)
        rect(sl, 0.92 + i * sw, 3.22, sw - 0.02, 1.97, BLUE if hl else NAVY_DK)
        text(sl, 1.21 + i * sw, 3.49, sw - 0.4, 1.01, s["value"], 45, WHITE, True)
        text(sl, 1.21 + i * sw, 4.55, sw - 0.4, 0.5, s["label"], 17.25, PALE)
    bullets(sl, 0.92, 5.65, 9.6, d["reasons"], BLUE, 18.75, PALE, gap=0.12)
    rect(sl, 10.94, 5.65, 8.14, 4.37, WHITE)
    render_blocks(sl, 11.3, 5.98, 7.5, [{"heading": d.get("box_heading", "Sizing & monitoring"), "rule": False},
                                        {"spacer": 0.05}] + [{"bullets": d["sizing"], "marker": "blue", "size": 16.5}])
    rect(sl, 0, 10.33, W, 0.02, NAVY_MID)
    text(sl, 0.92, 10.62, 18.77, 0.4,
         d.get("footer", f"{meta['company']} | {meta['ticker_display']} | Reference price {meta['ref_price']} | {meta['date']}"),
         16.5, PALE2)


TYPES = {"cover": s_cover, "content": s_content, "scenarios": s_scenarios, "tiles": s_tiles,
         "calendar": s_calendar, "numbered": s_numbered, "decision": s_decision}


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def check_unfilled(obj, path="spec"):
    if isinstance(obj, dict):
        for k, v in obj.items():
            check_unfilled(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            check_unfilled(v, f"{path}[{i}]")
    elif isinstance(obj, str) and obj.strip().upper().startswith("TBD"):
        raise SystemExit(f"unfilled template value at {path}: {obj[:80]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--pdf", action="store_true", help="also export PDF via LibreOffice (soffice)")
    ap.add_argument("--allow-tbd", action="store_true", help="build even if TBD placeholders remain (drafting)")
    a = ap.parse_args()
    spec = json.loads(a.spec.read_text(encoding="utf-8"))
    if not a.allow_tbd:
        check_unfilled(spec)
    meta = spec["meta"]
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    base = a.spec.parent
    skipped = 0
    for i, sd in enumerate(spec["slides"], 1):
        if sd.get("skip"):
            skipped += 1
            continue
        TYPES[sd["type"]](prs, sd, meta, base)
    out = a.out or a.spec.with_name(f"{meta['file_stem']}_IC_Memo.pptx")
    prs.save(out)
    print(f"wrote {out} ({len(spec['slides']) - skipped} slides)")
    if a.pdf:
        soffice = shutil.which("soffice") or shutil.which("libreoffice")
        if not soffice:
            print("warning: LibreOffice not found — open the PPTX and Save As PDF", file=sys.stderr)
            return
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(out.parent), str(out)],
                       check=True, capture_output=True)
        print(f"wrote {out.with_suffix('.pdf')}")


if __name__ == "__main__":
    main()
