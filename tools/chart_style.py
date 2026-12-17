"""Shared matplotlib styling so charts match the IC deck (navy/blue) or the DOCX report (green).

    from chart_style import apply, PALETTE
    pal = apply("deck")      # or "report"
    fig, ax = plt.subplots(figsize=(9, 5), dpi=200)
    ax.plot(x, y, color=pal["primary"])
    finish(ax, title="Share price ($)", source="Source: FactSet GlobalPrices, 28 Aug 2026")
"""
import logging

import matplotlib

matplotlib.use("Agg")
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
import matplotlib.pyplot as plt  # noqa: E402

PALETTE = {
    "deck": {"primary": "#2F6FD0", "ink": "#14243F", "secondary": "#14243F", "muted": "#8E99AB",
             "neg": "#B3392B", "grid": "#D9DEE6", "highlight": "#2F6FD0", "peer": "#8E99AB"},
    "report": {"primary": "#0b5e3c", "ink": "#1c1c1c", "secondary": "#7a7a7a", "muted": "#9aa5a0",
               "neg": "#b3261e", "grid": "#d5e3db", "highlight": "#d9822b", "peer": "#0b5e3c"},
}


def _font():
    from matplotlib import font_manager
    have = {f.name for f in font_manager.fontManager.ttflist}
    return next((f for f in ("Archivo", "Helvetica", "Arial", "Liberation Sans") if f in have), "DejaVu Sans")


def apply(style="deck"):
    pal = PALETTE[style]
    plt.rcParams.update({
        "font.family": _font(),
        "font.size": 10, "axes.edgecolor": pal["grid"], "axes.labelcolor": pal["ink"],
        "xtick.color": "#5C6A7F", "ytick.color": "#5C6A7F", "axes.grid": True, "grid.color": pal["grid"],
        "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
        "axes.titleweight": "bold", "axes.titlesize": 11, "axes.titlecolor": pal["ink"], "axes.titlelocation": "left",
        "legend.frameon": False, "savefig.bbox": "tight", "savefig.dpi": 200,
    })
    return pal


def finish(ax, title=None, source=None):
    if title:
        ax.set_title(title)
    if source:
        ax.figure.text(0.01, -0.02, source, fontsize=7.5, color="#7D889A", style="italic", ha="left")
