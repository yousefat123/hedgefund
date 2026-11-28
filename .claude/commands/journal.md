---
description: Log a trade you actually executed (or deliberately skipped) into the brain
argument-hint: <e.g. "bought NBIS 2% at 92.40" or "skipped AVGO trigger">
---

Houston, the PM reports a trade:

> $ARGUMENTS

1. Parse it: ticker, action (buy / add / trim / sell / skipped), approximate size as % of portfolio, price, date
   (default today). If something essential is missing, ask once.
2. Find the latest decision memo for that ticker in `decisions/`. If there is none, record it as an
   **off-process trade** in a new memo (that's useful audit data, not a scolding).
3. Append an **Execution** section to the memo: date, action, size %, price, and whether it followed the
   recommendation (yes / partly / no).
4. Update `watchlist/<TICKER>.md`: status (HOLDING / CLOSED), entry or exit price, stop/invalidation, next review
   date, history line. Update `mandate.md` §8 holdings (ticker, sleeve, avg cost, approx. weight).
   This is the only automatic edit allowed to `mandate.md`.
5. If the PM deviated from the recommendation, ask one short question about why, and record the answer
   for Desmond's audit.
6. Commit (`fund: journal <TICKER> <action>`) and confirm in 2 lines.

Never store account numbers or broker details.
