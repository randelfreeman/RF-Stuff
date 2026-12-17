# Key Due Diligence Prompt

| Field | Value |
|---|---|
| **Company / Ticker** | {{COMPANY}} ({{TICKER}}) |
| **As-of date** | {{AS_OF}} |
| **Focus notes** | {{FOCUS_NOTES}} |

> Placeholders `{{...}}` are filled from `company.yaml` or from the ticker passed to `/dd`.
> The **[Data]** line under each section is the source hierarchy for that section — FactSet first,
> then company filings / IR site, then reputable web sources. Every number must be traceable (see `CLAUDE.md` → Audit).

---

## 0. Introduction
You are an experienced institutional-grade equity analyst. Provide an in-depth detailed analysis of the operations and the investment case for the company, following the below questions, prompts and areas of interest. Also provide a **short layman's guide** to what the company does, how it makes money and how each division contributes.

[Data] FactSet EntityReference, RBICS (focus + revenue-weighted segments), Fundamentals (segments); annual report strategic review.

## 1. Stock Price Analysis
Help me understand historical catalysts behind the company's stock price. What news or events moved the stock up or down more than 10% in the last 5 years?

[Data] FactSet GlobalPrices (daily prices, compute all ±10% single-day and multi-day (≤5 trading days) moves vs. local index); FactSet UnstructuredContent / CalendarEvents to attribute each move; RNS / 8-K / press. Present as a dated table: Date · Move % · Relative move vs index · Catalyst · Source. Include a 5-year price chart annotated with the catalysts.

## 2. Business Model
Identify the key drivers of the business (volume, pricing, mix, regulation, capex cycles, etc.). Explain the company's business model in simple terms. What are its key products and services? Who are its main customers, suppliers, and competitors? Which are their key markets and geographies? What are the contracts and key payment terms if disclosed?

[Data] FactSet RBICS, GeoRev (Revere Geographic Revenue), SupplyChainV2 (customers / suppliers / competitors), Fundamentals segments; annual report / 10-K (customer concentration, contract terms, revenue recognition note).

## 3. Macro influences
Discuss the key macro and micro factors that influence the company's operations and summarise the main tailwinds and headwinds.

[Data] FactSet Macroeconomics (rates, FX, GDP/PMI for top GeoRev countries), GeoRev exposure weights; management commentary. Summarise in a Tailwinds vs Headwinds table.

## 4. Competitive Advantages / Moats
I want to understand the strength of the company's products and services. How do the products and services compare with competitors in terms of perceived value, branding, marketing, etc.? What competitive advantages does the company have that will protect it from future competition, so-called economic moats? In a table show what are the company's competitive moats if any. Please assess the following categories: **Brand, Hard assets, Long-term contracts, Network effect, Regulatory and switching costs, Oligopolistic / monopolistic industry, Cashflow predictability, Scalability, Risk/history of government interference, Bargaining power over other stakeholders**.

Output table columns: Moat category · Rating (Strong / Moderate / Weak / None) · Evidence · Durability (trend ↑ → ↓).

[Data] RBICS market-share context, SupplyChainV2 competitors, Fundamentals (margin & ROIC stability vs peers), filings.

## 5. Supply Chain
Explain the supply chain that the company operates in and where the company sits within it. I want the output to be a **map from upstream inputs all the way to the end customer**, with all stakeholders accounted for. Make sure to capture the **names of all the companies** interacting with the company.

[Data] FactSet SupplyChainV2 (suppliers, customers, partners, competitors – with relationship type and % revenue where available), RBICS of each counterparty; filings for named customers/suppliers. Output: (a) a diagram (upstream → company → downstream → end customer) and (b) a table: Stage · Counterparty · Ticker/Listed? · Relationship · Materiality · Source.

## 6. KPIs & Segment metrics
Look at revenue (sales), EBITDA, EBIT (operating income) and net income by division and geography using the most recent 5 full years available data. Present this in one or more clearly labelled tables. Comment on historical trends in growth and margins. Describe how these numbers have changed over time and why. Discuss both product segments and geographical segments. Explicitly list the most relevant operational KPIs (e.g., order backlog, utilisation, installed base, churn, price/mix, capex intensity) and comment on recent trends.

[Data] FactSet Fundamentals (segment & geographic), GeoRev (economic exposure vs reported geography – flag differences), Metrics; annual reports for KPIs not in FactSet. Tables: (1) Group P&L 5yr, (2) Segment revenue/EBIT & margin 5yr, (3) Geographic revenue 5yr reported + GeoRev, (4) KPI table.

## 7. Recent earnings
Create a summary of the company's recent earnings calls and tell me what management is focused on. Perform sentiment analysis and describe how sentiment has shifted over time. Analyze the company's latest earnings result:
- **Revenue & profit vs. expectations.** Did the company beat or miss consensus? By how much?
- **Key segment drivers.** Which business lines drove the result? Any notable acceleration or deceleration?
- **Margin trends.** What happened to gross/operating margins and why?
- **Guidance & outlook.** What did management guide for next quarter/full year? Any change in tone?
- **Balance sheet flags.** Anything notable in cash flow, inventory, receivables, or debt?
- **Market reaction.** How did the stock react and what does that signal about what was priced in?
- Flag anything that looks unusual relative to the company's recent history.

[Data] FactSet UnstructuredContent (call transcripts, last 4–8 calls), EstimatesConsensus (consensus at time of print → actual, surprise %), GlobalPrices (1d/5d reaction). Sentiment: score each call (−5 … +5) on tone, guidance confidence, hedging language; show as a table/trend.

## 8. Forward projection
Estimate the company's earnings per share in the following three years. Consider industry growth, market share gains, price increases, cost pressures, operating leverage, financing costs and share count dilution in your final earnings per share estimates.

[Data] **FactSet EstimatesConsensus is mandatory** for consensus revenue / EBITDA / EBIT / EPS (mean, high, low, # estimates, revisions trend). Build own EPS bridge (revenue → EBIT → interest → tax → minorities → share count) and show "Our estimate vs Consensus" with the variance explained.

## 9. Capital Structure
Describe the company's capital structure, focusing on debt and cash levels, debt maturities, debt covenants, interest costs and liquidity.

[Data] FactSet DebtCapitalStructure & TermsConditions (instrument-level: coupon, maturity, ratings, covenants), Fundamentals (cash, leases, pensions); debt note in filings. Include maturity ladder table and net debt reconciliation (incl. leases, pensions, minorities, associates).

## 10. Financial Analysis — Peer Analysis
Focusing on **EV/Sales, EV/EBITDA, EV/EBIT, P/E, Net debt/EBITDA (leverage ratio), EBITDA and EBIT margins, sales growth, and cashflow metrics**. Compare the valuation of the company to its peers and to its own historical trading ranges on these multiples, and highlight whether it screens **cheap, fair, or expensive**. Using a table format, provide a list of public and private competitors (names and tickers) and note if they are listed on a stock exchange or not. Include current and historical valuation relative to direct listed peer competitors.

Please include a **regression analysis and graph** by statistically comparing the company's TEV/Sales multiples vs EBIT margins vs. its listed peers in a scatter regression graph — **TEV/Sales on the x-axis and EBIT margin on the y-axis**. (Run `tools/peer_regression.py`; report slope, intercept, R², n, and the company's residual / implied fair TEV/Sales.)

[Data] FactSet CompanyScreener / RBICS / SupplyChainV2 competitors for peer set; Fundamentals + EstimatesConsensus (LTM, NTM, NTM+1) + GlobalPrices for multiples; Metrics for 5-yr historical multiple ranges (min / median / max / current percentile).

## 11. M&A
Describe the recent M&A that has transpired in the company's industry(ies), and if the company should be considered a potential takeover target. Please give the pros and impediments to a potential takeover. What would be the potential takeout multiples for the company if a takeover of the company did happen. List in a table the relevant comparable transactions in the industry over the last 5 years (target, acquirer, dates, cost, transaction multiples). Also, provide in table format a list of acquisitions that the company itself has undertaken in the last 10 years, include target, dates, cost, transaction multiples.

[Data] FactSet MergersAcquisitions (deals by target RBICS industry; deals where company is acquirer), Ownership (blocking stakes, controlling holders), filings / press for multiples. Include implied takeout price range (premium analysis + comp multiples), likely bidders (strategic / PE), and impediments (control, regulation, size, poison pills, golden shares).

## 12. Management
Give a brief assessment of the CEO, CFO and other key executives:
1. **Track record** — What have they actually built, turned around, or delivered in their current and prior roles?
2. **Tenure & insider ownership** — How long in the role, and how much skin in the game?
3. **Capital allocation history** — Do they reinvest wisely, acquire disciplined, or destroy value? ROE/ROIC trends under their watch.
4. **Red flags** — related-party transactions, excessive compensation, history or frequency of strategy pivots, or promotional behaviour.
5. **Founder vs. professional manager** — Which archetype, and what does that imply for this stage of the business?

Detail any recent changes to senior management.

[Data] FactSet People (bios, tenure, compensation), Ownership (insider holdings & transactions), Fundamentals (ROE/ROIC by year mapped to CEO tenure); remuneration report / proxy (DEF 14A).

## 13. Board of Directors
Include in a table format each Board of Directors member, their tenure, professional background and other business affiliates; detail any changes to the Board of Directors in the last 5 years.

[Data] FactSet People (board, independence, committees, other directorships); annual report governance section / proxy.

## 14. Shareholders / Activists
List the top 10 shareholders with a description (i.e., institutional, insider, etc.). Highlight and give detail if there has been any notable shareholder activism campaign launched against the company. If an activist campaign(s) have taken place against the company, list the activist(s) and break down the central tenets of the activist's demands and detail to what extent they have been successful. Also highlight the short interest in the stock and key short sellers.

[Data] FactSet Ownership (top holders, type, % held, change QoQ, insiders); activism – web/press/13D/RNS; short interest – FactSet where available, else exchange data / FCA / ESMA net short position disclosures (name key short sellers > 0.5%).

## 15. Strategic Initiatives
Detail any strategic initiatives that have been undertaken by the company in the last 10 years, and discuss their success or failure and current status.

[Data] Annual reports, capital markets day materials, FactSet UnstructuredContent, M&A history. Table: Year · Initiative · Objective · Outcome / KPI · Status (Success / Mixed / Failed / Ongoing).

## 16. Stakes held
Detail any stakes held by the company in other listed and unlisted companies which are relevant to the business and explain how strategically and financially relevant they are.

[Data] FactSet Ownership (holdings by the company as an institution / holder), filings (associates, JVs, investments note). For listed stakes, mark to market and show value per share of the company and % of market cap.

## 17. Dividends and Share Buybacks
Please detail the historical timeline of dividends, share buybacks, treasury shares currently held and treasury shares cancellations from the last 5 years. Please display output in a table.

[Data] FactSet Fundamentals (DPS, payout, buyback cash, share count), GlobalPrices (dividend history), filings / RNS for treasury share holdings and cancellations. Include FCF coverage of dividends + buybacks.

## 18. Bull vs. Bear Case
Acting as an institutional-grade equity analyst, perform a deep-dive, adversarial analysis of the company. Start with the **bull case** (competitive advantages, moat sustainability, growth levers including secular tailwinds or potential earnings surprises, capital allocation). Then the **bear case** (2–3 risks that could permanently impair the business, potential margin compression or revenue deceleration, high expectations). Perform a **pre-mortem**. Consider whether current valuation multiples are too high. Finally, generate a **contrarian view** of what the market is currently refusing to see.

## 19. Scenario Analysis
Add a short section with scenario analysis (bull / base / bear) highlighting the key assumptions (growth, margins, multiples) and the implied valuation range. Include probability weights and the probability-weighted value vs current price (% upside/downside).

## 20. Management Questions
Create 15 precise questions for the CEO / Chairman of the Board about the company's long-term strategy, competitive advantages, capital allocation and risks that they see on the horizon. **Order by information value.**

## 21. Devil's Advocate / Red Flags
You are a sceptical short-seller and a forensic equity analyst analysing the company. Your job is to dismantle the bull case.
- What could structurally break the way this company makes money?
- Where is the revenue concentrated, and what happens if that concentration shifts?
- Why might the moat be weaker than bulls think?
- Who is the most dangerous competitor that bulls are underestimating, and why?
- What are the worst ways management has allocated capital?
- Any related-party transactions, aggressive accounting, or misaligned incentives?
- What assumptions need to hold for the current price to be justified?
- What happens to the valuation if growth disappoints by 20–30%?
- What is the single scenario that would permanently impair this business, and how plausible is it?

Identify red flags and accounting risks in the financial statements, including revenue recognition, segment reporting, leases, related parties, contingencies, stock-based comp, goodwill/intangibles across the income statement, balance sheet and cash flow statement.

Also assess (score each Green / Amber / Red in a table):
1. Quality of earnings (accruals, cash conversion, one-offs)
2. Constant reporting changes and restatements
3. Opaque, misleading financial reporting
4. Organic growth transparency
5. Selective disclosure (8-K / RNS vs. press release)
6. Adversarial towards criticism
7. Greater emphasis on dividend than free cash flow supporting it
8. Management quality
9. Nomadic financiers chasing fads
10. Related party transactions
11. Regulatory risk
12. Hidden liabilities (off-balance sheet, pensions, guarantees, litigation)
13. Terminally challenged balance sheet

[Data] FactSet Fundamentals (accruals ratio, CFO/NI, DSO/DIO/DPO trends, capitalised costs, SBC, goodwill/total assets), auditor report & notes, restatement history.

## 22. Timeline / key upcoming events
Provide a timeline of key past events and a calendar of upcoming catalysts (earnings results, trading statements, capital markets days, major project awards, regulatory decisions, M&A, etc.).

[Data] FactSet CalendarEvents (confirmed/projected dates), company IR financial calendar, regulatory dockets.

## 23. Data Sources, Audit & Limitations
Mandatory closing section — see `CLAUDE.md` → *Audit trail*.

---

## Output
Use concise, professional language suitable for a buy-side / sell-side research note. Structure the output as a clear report with headings, sub-headings, tables and bullet points where helpful. Begin with a one-page **Executive Summary** (thesis in 3 bullets, recommendation/stance, valuation range, key catalysts, key risks). When finished, provide content in **printable DOCX** format (`tools/build_docx.py`).

## Summary IC Report
In addition, produce a summary IC memo as a 16:9 deck that answers five IC questions (undervalued? value trap? special situation?
takeover target? key debate?). For the structure, slide mapping and build steps, see `prompts/ic_memo.md`. For peer tables
inside the DD report, use the listed / unlisted layout of `examples/Impax_Peer_Comparison.pdf`.
