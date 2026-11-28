---
description: Weekly fund memo: watchlist review, portfolio risk check, self-audit, earnings calendar, next week's focus
---

Houston, produce the weekly fund memo:

1. Handle any unfinished run in `_state/` first.
2. Run the `/review` process on the whole watchlist.
3. `risk-manager` (Rita): weekly portfolio check, covering sleeve drift vs. targets, positions over limits, sector and
   factor concentration, and overdue reviews.
4. `desmond-backtest` (job B): audit of `decisions/`, covering calibration, veto effectiveness, process health, and 0–3
   proposals into `lessons.md`.
5. Earnings calendar: next 14 days for held + watchlist tickers (mark each date confirmed / unconfirmed).
6. Write `research/YYYY-MM-DD-weekly.md`:
   - **Top of mind**: max 3 bullets the PM must act on or know
   - **Portfolio & risk**: sleeves vs. target, limit breaches, concentration
   - **Watchlist table**: ticker, status, flag, price vs. levels
   - **Decisions this week** (including NO TRADE) and how earlier ones are tracking
   - **Earnings calendar** (14 days)
   - **Proposed lessons** from Desmond, pending PM approval
   - **Focus next week**: max 2 ideas to research, inside the mandate, each with one line of why
7. Commit (`fund: weekly YYYY-MM-DD`).
8. Reply with only **Top of mind** + **Focus next week** + the file path.
