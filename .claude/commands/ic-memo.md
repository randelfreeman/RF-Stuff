---
description: Investment Committee memo deck (16:9 PPTX + PDF, question-led house structure) — usage /ic-memo <TICKER>
argument-hint: <TICKER-REGION or company name>  (blank = use company.yaml)
---

Produce the Summary IC memo deck for: **$ARGUMENTS** (blank → `company.yaml`).

1. Resolve the company and query folder `{{FOLDER}}` as in `/dd` step 1. If a DD run for this company exists today, reuse its folder.
2. Read `prompts/ic_memo.md` (22-slide structure, the five IC questions, rules). If `examples/private/EPAM_IC_Memo.pptx`
   exists, use it as the visual and tonal reference.
3. Source content from `{{FOLDER}}/{{TICKER}}_DD_Report.md` if it exists. Otherwise gather the data directly
   (FactSet first, same audit rules as `CLAUDE.md`).
4. Make the charts with `tools/chart_style.py` (`apply("deck")`) into `{{FOLDER}}/charts/`, and make the peer regression with
   `tools/peer_regression.py` (deck style).
5. Copy `templates/ic_deck_spec_template.json` → `{{FOLDER}}/ic_deck.json`. Fill every `TBD` with action titles and
   sourced numbers, adapt Q3/Q4/Q5 to the situation, and set `"skip": true` on slides that don't apply.
6. Build: `python tools/build_ic_deck.py {{FOLDER}}/ic_deck.json --pdf`.
7. QA: render the PDF pages to PNG (`pdftoppm -r 60 -png`) and inspect every slide. Fix overflow or overlap by shortening text
   or adjusting `size` / `height` / `width` in the spec, then rebuild.
8. Reply with the PPTX and PDF paths and a 3-bullet summary (recommendation, target, key catalyst).
