---
description: Full institutional due-diligence report (DOCX) + IC memo deck on a company — usage /dd <TICKER or company name>
argument-hint: <TICKER-REGION or company name>  (blank = use company.yaml)
---

Run the full due-diligence workflow for: **$ARGUMENTS**

1. **Resolve the company.** If `$ARGUMENTS` is blank, read `company.yaml`. Otherwise treat `$ARGUMENTS` as the
   ticker or name (values in `company.yaml` such as peers/focus notes apply only if they refer to the same company).
   Resolve to a FactSet entity with `FactSet_EntityReference` and confirm name, ticker-region, exchange, currency,
   fiscal year-end. Set `{{TICKER}}` to the FactSet ticker-region (e.g. `IPX-GB`) and create `reports/{{TICKER}}/`.
2. **Read** `CLAUDE.md` (data hierarchy, audit rules, output conventions) and `prompts/due_diligence.md` (the 24 sections).
3. **Gather data** section by section, FactSet first, as mapped in each section's **[Data]** line. Parallelise
   independent pulls (e.g. use sub-agents per section group: market/price · fundamentals/segments/KPIs ·
   estimates/earnings · capital structure · peers/valuation · M&A · people/board/ownership · supply chain/RBICS/GeoRev).
   Save raw pulls you rely on as CSV/JSON under `reports/{{TICKER}}/data/`.
4. **Peer regression:** write `reports/{{TICKER}}/data/peers_regression.csv` (name,ticker,tev_sales,ebit_margin,is_subject)
   and run `python tools/peer_regression.py reports/{{TICKER}}/data/peers_regression.csv -o reports/{{TICKER}}/peer_regression.png --title "..."`.
   Produce other charts (5-yr price with catalysts, segment mix, margins, buybacks) with matplotlib into
   `reports/{{TICKER}}/charts/`, styled via `tools/chart_style.py` (`apply("report")` for the DOCX; the IC deck re-uses or
   re-styles them with `apply("deck")`).
5. **Write** `reports/{{TICKER}}/{{TICKER}}_DD_Report.md` following the section order in `prompts/due_diligence.md`,
   starting with the Executive Summary and ending with *Data Sources, Audit & Limitations*.
6. **Build** the printable DOCX: `python tools/build_docx.py reports/{{TICKER}}/{{TICKER}}_DD_Report.md`
   (add `--landscape` if tables are very wide). Open-check: no unresolved `{{` placeholders, all images embedded.
7. Then run the **IC memo** step exactly as in `.claude/commands/ic-memo.md`.
8. Reply with: 5-line executive summary, paths to the DOCX, PPTX and PDF, and the audit/limitations list.
   Do **not** commit `reports/`: it is git-ignored because the repo is public and reports contain licensed FactSet data.
