---
description: Re-check every active thesis on the watchlist; flag broken invalidations, hit triggers and material news
argument-hint: [optional ticker(s) to limit the review]
---

Houston, run a watchlist review. Scope: $ARGUMENTS (if empty, every ticker with status HOLDING, ACTIVE or WATCH-FOR-LEVEL).

1. Handle any unfinished run in `_state/` first.
2. For each ticker, cheaply check what changed since `Last reviewed`: latest close vs. saved levels, news, filings,
   earnings or guidance, and competitor results that touch the thesis. Don't deep-research unchanged names.
3. Flag in priority order:
   - 🔴 **Invalidation hit / thesis at risk** → run `dossi-redteam` on the updated facts. For holdings, also run
     `risk-manager` for the HOLD / TRIM / EXIT sizing and tax view
   - 🟢 **Entry trigger hit** (WATCH-FOR-LEVEL reached) → `steffi-ta` re-confirms with fresh data and vetoes,
     then `risk-manager` sizes it
   - ⏰ **Expiry passed** (a conditional buy past its expiry) → mark it EXPIRED and set a new review date
   - 🟡 **Material news / earnings within 10 days** → update the note, no agent run unless it touches the thesis
   - ⚪ **No change** → update price and `Last reviewed` only
4. Update every watchlist note: price, date retrieved, status, flag, next review date, history line.
5. Write `research/YYYY-MM-DD-review.md` with the table below, and commit
   (`fund: review YYYY-MM-DD — <n> flags`).
6. Reply with only the table, flagged tickers first:

| Ticker | Status | Flag | Price vs. level | Why (1 line) | Action for PM |
|---|---|---|---|---|---|
