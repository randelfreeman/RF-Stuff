#!/usr/bin/env python3
"""Peer regression: TEV/Sales (x-axis) vs EBIT margin (y-axis).

Input CSV (one row per company, the subject included):
    name,ticker,tev_sales,ebit_margin,is_subject
    EPAM Systems,EPAM-US,0.9,15.2,1
    Globant,GLOB-US,1.6,14.8,0
ebit_margin may be in % (18.5) or decimal (0.185) - detected automatically.

Usage:
    python tools/peer_regression.py 2026-12-17_EPAM_Systems_EPAM/data/peers_regression.csv \
        --title "EPAM vs listed peers (NTM)" -o 2026-12-17_EPAM_Systems_EPAM/peer_regression.png [--style report]

Prints OLS stats (slope, intercept, R², n, p-value of slope), the subject's residual and
the TEV/Sales implied for its EBIT margin by the peer line (x on y inversion), and writes
the PNG plus a JSON of the stats next to it.
"""
import argparse
import csv
import json
import math
from pathlib import Path

import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from chart_style import apply  # noqa: E402


def t_pvalue(t, df):
    """Two-sided p-value from Student's t without scipy (regularised incomplete beta)."""
    x = df / (df + t * t)
    a, b = df / 2.0, 0.5

    def betacf(a, b, x, it=200, eps=3e-12):
        qab, qap, qam = a + b, a + 1, a - 1
        c, d = 1.0, 1 - qab * x / qap
        d = 1 / (d if abs(d) > 1e-30 else 1e-30)
        h = d
        for m in range(1, it):
            m2 = 2 * m
            aa = m * (b - m) * x / ((qam + m2) * (a + m2))
            d = 1 + aa * d; d = 1 / (d if abs(d) > 1e-30 else 1e-30)
            c = 1 + aa / c if abs(1 + aa / c) > 1e-30 else 1e-30
            h *= d * c
            aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
            d = 1 + aa * d; d = 1 / (d if abs(d) > 1e-30 else 1e-30)
            c = 1 + aa / c if abs(1 + aa / c) > 1e-30 else 1e-30
            de = d * c
            h *= de
            if abs(de - 1) < eps:
                break
        return h

    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log(1 - x))
    ib = front * betacf(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - front * betacf(b, a, 1 - x) / b
    return min(1.0, max(0.0, ib))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--title", default="TEV/Sales vs EBIT margin — listed peers")
    ap.add_argument("--style", choices=["deck", "report"], default="deck",
                    help="deck = navy/blue IC-memo palette, report = green DOCX palette")
    ap.add_argument("--exclude-subject-from-fit", action="store_true", default=True,
                    help="fit the line on peers only (default) so the subject's residual is meaningful")
    a = ap.parse_args()

    rows = list(csv.DictReader(a.csv.open(encoding="utf-8-sig")))
    data = []
    for r in rows:
        try:
            x, y = float(r["tev_sales"]), float(r["ebit_margin"])
        except (ValueError, KeyError):
            continue
        data.append((r.get("name") or r.get("ticker"), r.get("ticker", ""), x, y,
                     str(r.get("is_subject", "0")).strip().lower() in ("1", "true", "yes", "y")))
    if all(abs(d[3]) <= 1.5 for d in data):  # decimals -> %
        data = [(n, t, x, y * 100, s) for n, t, x, y, s in data]

    fit = [d for d in data if not d[4]] if a.exclude_subject_from_fit else data
    X, Y = np.array([d[2] for d in fit]), np.array([d[3] for d in fit])
    n = len(fit)
    if n < 3:
        raise SystemExit("need at least 3 peers with valid data")
    slope, intercept = np.polyfit(X, Y, 1)
    yhat = intercept + slope * X
    ss_res, ss_tot = float(((Y - yhat) ** 2).sum()), float(((Y - Y.mean()) ** 2).sum())
    r2 = 1 - ss_res / ss_tot if ss_tot else float("nan")
    se_slope = math.sqrt(ss_res / (n - 2) / float(((X - X.mean()) ** 2).sum())) if n > 2 else float("nan")
    t = slope / se_slope if se_slope else float("nan")
    p = t_pvalue(t, n - 2) if n > 2 and not math.isnan(t) else float("nan")

    stats = {"n_peers": n, "slope": slope, "intercept": intercept, "r2": r2, "slope_t": t, "slope_p": p,
             "equation": f"EBIT margin % = {intercept:.2f} + {slope:.2f} × TEV/Sales"}
    subj = next((d for d in data if d[4]), None)
    if subj:
        _, tk, sx, sy, _ = subj
        stats["subject"] = {
            "ticker": tk, "tev_sales": sx, "ebit_margin": sy,
            "predicted_margin_at_actual_multiple": intercept + slope * sx,
            "margin_residual_pp": sy - (intercept + slope * sx),
            "implied_tev_sales_for_actual_margin": (sy - intercept) / slope if slope else None,
        }
        imp = stats["subject"]["implied_tev_sales_for_actual_margin"]
        if imp:
            stats["subject"]["rerating_to_line_pct"] = (imp / sx - 1) * 100

    pal = apply(a.style)
    PEER, SUBJ, GREY = pal["peer"], pal["highlight"], pal["muted"]
    fig, ax = plt.subplots(figsize=(8, 5.2), dpi=200)
    for name, tk, x, y, s in data:
        ax.scatter(x, y, s=70 if s else 40, color=SUBJ if s else PEER, zorder=3,
                   edgecolor="white", linewidth=0.8)
        ax.annotate(f"{name}" + (f" ({tk})" if tk else ""), (x, y), xytext=(5, 4),
                    textcoords="offset points", fontsize=7, color=pal["ink"] if not s else SUBJ,
                    fontweight="bold" if s else "normal")
    xs = np.linspace(min(d[2] for d in data) * 0.9, max(d[2] for d in data) * 1.05, 50)
    ax.plot(xs, intercept + slope * xs, color=GREY, linestyle="--", linewidth=1.2,
            label=f"Peer OLS fit: y = {intercept:.1f} + {slope:.1f}x   R² = {r2:.2f}   n = {n}")
    ax.set_xlabel("TEV / Sales (x)")
    ax.set_ylabel("EBIT margin (%)")
    ax.set_title(a.title)
    ax.legend(fontsize=7.5, loc="best")
    fig.tight_layout()
    out = a.out or a.csv.with_name("peer_regression.png")
    fig.savefig(out)
    out.with_suffix(".json").write_text(json.dumps(stats, indent=2))
    print(json.dumps(stats, indent=2))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
