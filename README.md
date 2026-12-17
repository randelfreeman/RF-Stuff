# RF-Stuff — research repository + company due-diligence framework

A reusable workflow for institutional-grade equity due diligence. **You only change the ticker.**

## Run it
In Claude Code, with this repository open:

| Command | Output (in a new dated folder, e.g. `2026-12-17_EPAM_Systems_EPAM/`) |
|---|---|
| `/dd AAPL-US` | Full 24-section DD report → `<TICKER>_DD_Report.docx` (+ `.md`, charts, raw data), then the IC memo deck |
| `/ic-memo AAPL-US` | ~22-slide 16:9 IC memo → `<TICKER>_IC_Memo.pptx` + `.pdf` |
| `/dd` (no argument) | Uses `company.yaml` (optional peers and focus notes can be set there) |

Ticker format: FactSet ticker-region (`EPAM-US`, `SAP-DE`, `7203-JP`) or just the company name.

## IC memo structure (house format)
The deck is a question-led IC memo with action titles: cover → executive summary → business overview → the setup →
**Q1 undervalued?** (multiples vs history, peer regressions, price vs EPS revisions) → **Q2 value trap?** (margins,
quality of earnings, scenarios) → **Q3 special situation?** (activism or event) → **Q4 takeover target?** (precedents,
takeout price, obstacles) → **Q5 key debate** (bull, bear, verdict) → balance sheet and capital allocation → catalyst
calendar → key risks → our activist agenda → IC decision. See `prompts/ic_memo.md`.

## Layout
```
company.yaml                         # the one file to edit (or pass the ticker to /dd)
CLAUDE.md                            # data hierarchy (FactSet first), audit rules, conventions
prompts/due_diligence.md             # Key Due Diligence Prompt: 24 sections, with a data map per section
prompts/ic_memo.md                   # IC deck structure, mapped to the DD sections
templates/ic_deck_spec_template.json # 22-slide spec to fill (TBD placeholders)
.claude/commands/dd.md               # /dd
.claude/commands/ic-memo.md          # /ic-memo
tools/build_docx.py                  # Markdown -> printable DOCX
tools/build_ic_deck.py               # JSON spec -> IC deck PPTX (+ PDF via LibreOffice)
tools/peer_regression.py             # TEV/Sales (x) vs EBIT margin (y) OLS regression + chart
tools/chart_style.py                 # matplotlib palettes (deck navy / report green)
examples/private/                    # local-only reference decks (git-ignored)
YYYY-MM-DD_<Company>_<Ticker>/       # one output folder per run (repo convention)
```

## Setup (once per machine)
```bash
pip install -r tools/requirements.txt
```
You also need LibreOffice for PDF export, the Archivo font (Google Fonts) for exact styling, and the FactSet AI-Ready Data
MCP connected in Claude.

> This repository is public. `examples/private/` is git-ignored; research folders are committed only when you ask.

## Editing the questions
Edit `prompts/due_diligence.md` or `prompts/ic_memo.md`. The slash commands read them fresh on every run.
