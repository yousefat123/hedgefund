---
description: Re-check every active thesis on the watchlist for changes, triggered levels, and broken invalidations
---

Houston, run a watchlist review:

1. Read every `watchlist/*.md` with status ACTIVE, HOLDING or WATCH-FOR-LEVEL.
2. For each ticker, check what changed since its last update: price vs. the saved levels, news, earnings,
   guidance, analyst changes, and any competitor results that affect the thesis.
3. Flag in priority order:
   - 🔴 **Invalidation hit**: the thesis may be broken → run `dossi-redteam` on the updated facts
   - 🟢 **Entry trigger hit**: price reached a WAIT-FOR-LEVEL zone → have `steffi-ta` re-confirm
   - 🟡 **Material news**: thesis needs an update
   - ⚪ No change
4. Update each watchlist note (last-reviewed date, current price, status).
5. Give me a table: Ticker · Status · Flag · One-line reason · Suggested action.

Keep it short. Don't re-research tickers with no material change.
