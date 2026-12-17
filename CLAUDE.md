# Equity Due-Diligence Project — instructions for Claude

Repeatable, institutional-grade company analysis for a global event-driven / activist equity fund
(M&A, deep value, reorganisations, spin-offs / demergers, structural change).

## How it is used
- `/dd <TICKER>` → full 24-section DD report (`prompts/due_diligence.md`) → printable DOCX, then the IC memo.
- `/ic-memo <TICKER>` → ~22-slide 16:9 IC memo deck (PPTX + PDF) answering five IC questions (`prompts/ic_memo.md`),
  built by `tools/build_ic_deck.py` from `templates/ic_deck_spec_template.json`.
- With no argument, both read `company.yaml` — the only file the user changes between companies.
- Outputs go to `reports/<TICKER>/` (`<TICKER>_DD_Report.md/.docx`, `ic_deck.json`, `<TICKER>_IC_Memo.pptx/.pdf`,
  `charts/`, `data/`).
- **This GitHub repo is public.** Never commit `reports/` or `examples/private/` (both are git-ignored). They hold licensed
  FactSet data and internal views. Only the framework (prompts, templates, tools) is version-controlled.

## Data source hierarchy (always in this order)
1. **FactSet MCP** (`mcp__FactSet_AI-Ready_Data__*`) — primary for all numbers:
   - `EntityReference` (identity), `GlobalPrices` (prices, returns, dividends), `Fundamentals` (financials, segments),
     `EstimatesConsensus` (**mandatory for all forward estimates**), `Metrics`, `DebtCapitalStructure`, `TermsConditions`,
     `Ownership`, `People`, `MergersAcquisitions`, `CalendarEvents`, `UnstructuredContent` (transcripts, filings, news),
     `CompanyScreener`, `Macroeconomics`.
   - **FactSet Revere**: `GeoRev` (geographic revenue exposure), `RBICS` (business-industry classification, segment
     revenue mix, peer identification), `SupplyChainV2` (customers, suppliers, partners, competitors). Use these in
     Business Model, Macro, Supply Chain, KPIs/Segments, Peers and M&A sections.
2. **Company regulatory filings & IR website** — annual report / 10-K / 20-F, interim reports, RNS / 8-K,
   proxy / remuneration report, capital markets day decks.
3. **Reputable web sources** — FT, Reuters, Bloomberg news, regulators (SEC EDGAR, Companies House, FCA/ESMA short
   positions), exchange notices, trade press. Use web search for activism, short sellers, private-peer data and context.

## Audit trail (mandatory)
- Every table carries a source line: dataset / document, period, as-of date, currency, fiscal basis (reported vs
  adjusted, LTM / FY / NTM).
- Distinguish **reported** vs **consensus** vs **our estimate** explicitly.
- Reconcile FactSet to the filing for at least revenue, EBIT, net income and net debt for the latest FY; note
  differences > 2%.
- The report ends with **Data Sources, Audit & Limitations**: FactSet datasets and pull date; filings used (with dates);
  web sources; every data gap, stale field, coverage limitation, FX conversion, estimate or approximation; any FactSet
  tool errors encountered and the workaround used.
- Never fabricate. If a figure cannot be sourced, say "n/a — not disclosed" and list it under limitations.

## Writing conventions
- Concise buy-side / sell-side research-note register; headings, tables, bullets; numbers with units and periods.
- Native currency, with millions/billions stated; multiples to 1 dp, margins/growth to 1 dp %.
- Lead with an Executive Summary; flag event-driven angles (takeover candidacy, spin/demerger optionality,
  activist potential, balance-sheet restructuring, sum-of-the-parts discount) wherever relevant.
- Markdown must stay compatible with `tools/build_docx.py` (pipe tables, `![caption](file.png)` images,
  `<!-- pagebreak -->` between major parts).

## Tooling
- `pip install -r tools/requirements.txt`. PDF export of the deck needs LibreOffice (`soffice`). The Archivo font
  (Google Fonts) is recommended so that rendering matches the house deck.
- `tools/build_docx.py` (Markdown → styled DOCX), `tools/peer_regression.py` (TEV/Sales x vs EBIT margin y, OLS stats +
  chart), `tools/build_ic_deck.py` (JSON spec → IC deck PPTX [+PDF]), `tools/chart_style.py` (deck / report chart palettes).
