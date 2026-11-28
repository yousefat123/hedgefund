---
description: Log a trade you actually executed (or skipped) into the brain
argument-hint: <e.g. "bought NBIS 2% at 92.40, thesis per decisions/2026-11-28-NBIS">
---

Houston, the PM executed (or deliberately skipped) a trade:

> $ARGUMENTS

1. Find the related decision memo in `decisions/`. If none exists, say so and log it as an off-process trade.
2. Append an **Execution** section to that memo: date, action, approximate size (% of portfolio only, no
   account details), price, and whether it followed the recommendation.
3. Update `watchlist/<TICKER>.md`: status → HOLDING (or CLOSED), entry price, stop/invalidation, next review date.
4. If the PM deviated from the recommendation, ask one short question about why and record the answer.
   It's valuable for the self-audit.
5. Confirm in 2 lines what you updated.
