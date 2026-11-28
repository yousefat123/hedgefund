---
description: Hunt for long-only opportunities (quality on sale + buy setups), shortlist, and run the full pipeline on the best 1-2
argument-hint: [optional focus: e.g. "semis", "cheap quality", "pullbacks", or tickers]
---

Big Boss, run an opportunity scan. **Long only**: we look for things to BUY, never to short.
Focus: $ARGUMENTS (if empty → the whole `universe.md`).

## 1. Prepare
- Handle any unfinished run in `_state/` first. Create `_state/current-run.md` (stages: Screen, Shortlist,
  Pipeline 1, Pipeline 2, Brain, Commit).
- Read `mandate.md`, `lessons.md` and `universe.md`. Skip tickers already HOLDING, plus WATCH/REJECTED tickers
  reviewed in the last 14 days with no material news.

## 2. Screen (cheap and wide: no subagents, quick data only)
For each ticker in scope, collect a few fast numbers (one table, note the source + date):
price, % off its 52-week high, price vs. the 200 SMA (+ slope), forward P/E vs. its own 5-yr median, FCF yield,
revenue growth (TTM), and next earnings date.

Score two lenses:
- **A. Quality on sale:** profitable + FCF-positive + growing, but forward P/E ≥ 15% below its 5-yr median OR
  ≥ 20% off its high **without** a broken thesis (no guidance cut, no fraud/audit news).
- **B. Buy setup:** uptrend intact (price above a **rising** 200 SMA), pulling back to support / the 50 SMA, or
  breaking out of a tight base on volume, with no earnings in the next 3 sessions.

Drop anything that fails a mandate gate, is below a **falling** 200 SMA (TA V4), or is cheap for a reason
(guidance cut, collapsing margins, dilution: "value trap").

## 3. Shortlist
Rank and keep the **top 5** with one line each: lens (A / B / both), why it's interesting, and the main risk.
Write `research/YYYY-MM-DD-scan.md` with the screen table + shortlist, **and** `research/YYYY-MM-DD-scan.json`
(schema in `tools/SCHEMA.md`, which the desktop app reads). Set `deep_dived: true` on the names you run the pipeline on. Commit.

## 4. Deep-dive the best 1–2 (usage budget)
Run the full pipeline (`/idea` flow: Research → Police → Graphie → Risk Boss → memo) on the **top 1**, and on
the **top 2** only if budget remains. Checkpoint and commit after each stage.
Shortlist names 3–5 get a `watchlist/` note with status WATCH and the scan's one-liner (no deep dive).

## 5. Report
- Attended: the shortlist table + the decision(s) for the deep-dived names.
- Unattended: ≤ 6 lines. First line = the best actionable finding, e.g. "🟢 CONDITIONAL BUY XYZ: trigger 123.40,
  expires 2026-12-12" or "No buy today: top idea XYZ is STAND DOWN, watch 118".

Default is NO TRADE. Long only. Never touch a broker. Never invent numbers.
