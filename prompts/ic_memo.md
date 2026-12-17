# Summary IC Memo: specification (16:9 deck, question-led)

**Company / Ticker:** {{COMPANY}} ({{TICKER}}) · **As at:** {{AS_OF}}

The IC memo is a **~22-slide 16:9 deck** built by `tools/build_ic_deck.py` from a JSON spec. Structure and style follow
the house reference deck (EPAM IC memo: navy cover, white content slides, blue accents, Archivo font). If you have the
reference locally, it is at `examples/private/EPAM_IC_Memo.pptx`. That folder is git-ignored because the repo is public.

**How to build:** copy `templates/ic_deck_spec_template.json` → `reports/{{TICKER}}/ic_deck.json`, replace every `TBD`,
put charts in `reports/{{TICKER}}/charts/`, then:

```bash
python tools/build_ic_deck.py reports/{{TICKER}}/ic_deck.json --pdf
```

The build aborts if any value still starts with `TBD`. Use `--allow-tbd` only for drafts.

## Narrative structure

The deck answers **five IC questions**. Every slide title is an **action title** that states the conclusion
("Cheap on every absolute measure, vs. its own history"), not the topic ("Valuation").

| # | Slide (kicker · tag) | Content | Feeds from DD sections |
|---|---|---|---|
| 1 | **Cover** | Company, the central question, recommendation, 12-mo target, ref. price / 52-wk / mkt cap / net cash, 3 headline stats | Exec summary, valuation, scenarios |
| 2 | **Executive summary** · Recommendation | One-line verdict; 5 KPI tiles; *Why now* (3–4 forces); *What has to go right*; position-sizing callout | Exec summary, 18, 19, 14 |
| 3 | **Business overview** · Context | Layman's description, scale, revenue model; segment table; geography chart (GeoRev); read-through | 0, 2, 6 |
| 4 | **The setup** · Context | 5-yr price chart with de-rating; dated key catalysts (>10% moves) | 1, 22 |
| 5 | **Q1: Is it undervalued?** · Valuation | Multiples vs 10-yr median / low / high; consensus multiples LTM → FY+3; *What today's multiple implies* | 10, 8 |
| 6 | Q1 · Valuation | **Peer regressions**: TEV/Sales (x) vs EBIT margin (y), plus a second lens; peer set footnote | 10 (`peer_regression.py`) |
| 7 | Q1 · Valuation | Share price vs consensus EPS revisions: did the multiple or the earnings move? | 7, 8 |
| 8 | **Q2: Value trap, or will margins re-rate it?** · Value trap? | Margin history chart; bull / bear / swing-factor callouts | 6, 7 |
| 9 | Q2 · Diligence | Quality of earnings: OCF / FCF vs EPS, working capital; *Why this matters* | 21 |
| 10 | Q2 · Scenarios | Bear / Base / Bull table (growth, margin, EPS, multiple, value, return) + probability-weighted value panel | 19, 8 |
| 11 | **Q3: Is this a special situation?** · Activism / Event | The event (activist, spin, demerger, restructuring, strategic review): the ask, why the setup favours it, what to watch | 14, 15, 16, 11 |
| 12 | Q3 · Activism | Activist track record; our probability read of outcomes | 14 + web |
| 13 | **Q4: Take-private or acquisition target?** · M&A | Precedent transactions table; why credible now; sector M&A multiples | 11 |
| 14 | Q4 · M&A | Implied takeout price by buyer type (multiple → $/sh → premium); potential acquirers; obstacles | 11, 9, 14 |
| 15 | **Q5: The company-specific key debate** · Debate | Bull evidence (chart + KPIs) and why it is accretive | 3, 4, 6, 7, 18 |
| 16 | Q5 · Debate | Bear counter-case from the same data; the most dangerous competitor | 18, 21, Supply chain |
| 17 | Q5 · Debate | Net verdict: tailwind evidence vs structural-threat evidence; bottom line | Synthesis |
| 18 | **Balance sheet & capital allocation** · Capital | Net cash / debt, facilities, buyback capacity, leverage; buyback chart; the legitimate criticism | 9, 17, 12 |
| 19 | **Catalyst calendar** · Catalysts | Dated events with CRITICAL / HIGH / MEDIUM priority and the question each resolves | 22 |
| 20 | **Key risks** · Risks | 6 tiles: what would make the thesis wrong (worst one in red) | 18, 21 |
| 21 | **If we escalate: our own activist agenda** · Our agenda | 6 numbered asks with rationale | 20, 12, 13, 17 |
| 22 | **IC decision** | Recommendation; 4 stat tiles; 5 reasons to own it; sizing and monitoring (hard reassessment trigger) | Synthesis |

**Adapting to the situation**
- Q5 is the company's own key debate (EPAM: "Is AI a threat or a growth engine?"). Rename the kicker and tag.
- Q3 and Q4 frame the event-driven angle. For a spin or demerger, Q3 becomes "Is the separation value-unlocking?" and
  slide 12 becomes a sum-of-the-parts. For a pending merger, Q4 becomes deal spread and completion risk.
- Set `"skip": true` on slides that do not apply (e.g. 12 or 21 when there is no activist angle, or for a short).
- For a **short / sell**, keep the structure, invert the framing, and present slide 21 as "What would make us cover".

## Charts
- Create charts with matplotlib using `tools/chart_style.py` (`apply("deck")`), so colours match the deck. Save them at
  `dpi=200` into `reports/{{TICKER}}/charts/`.
- Peer regression: `python tools/peer_regression.py reports/{{TICKER}}/data/peers_regression.csv -o reports/{{TICKER}}/peer_regression.png`
  (deck style is the default).
- Charts referenced by the template: `geo_growth`, `price_history`, `price_vs_eps`, `margin_history`, `qoe`, `regression_2`,
  `debate_bull`, `debate_bear`, `buybacks`.

## Rules
- Every number must trace to the DD report or a FactSet / filing source (same audit rules as `CLAUDE.md`). Put the source
  basis in the caption or footnote of each chart or table.
- Prefer FactSet consensus to Bloomberg; label it "FactSet consensus".
- Keep text to what fits: about 4 bullets per column and ≤ 25 words per bullet. Render, look at every slide, and fix any overflow.
