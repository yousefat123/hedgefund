# Current run: marathon batch 5: held-position reviews MU, CRWV, AMZN (intent: review-held)

- Started: 2026-12-06
- Mode: attended-but-away (no questions)
- Why: mandate §5 breach (no held stock has an invalidation or review date; Tester P2, Risk Boss weekly). MU reports 2026-12-17 (confirmed).
- Outcomes: HOLD / ADD / TRIM / EXIT. TRIM/EXIT need the Risk Boss tax check. AMZN = employer stock: never ADD; vested RSUs only; cost basis = vest value (unknown in holdings.csv).
- Holdings (portfolio/holdings.csv): MU 7 sh @ 678.94 (3-year); CRWV 122 sh @ 84.72 (3-year); AMZN 522 vested + 301 unvested RSUs.

## Stages
- [ ] Research: CRWV ✓ (FA −59 AVOID; vetoes V1, V2, V4, V8; weighted 42.71 vs 47.94; HELD VIEW lean EXIT) · MU ✓ rerun (FA 49 Buy-on-weakness, no veto, weighted 1,228 vs 727.08, 4.3:1; lean HOLD, ADD only after 12-17 print) · AMZN ✗ interrupted (nothing saved)
- [x] Police: CRWV 8/10 (EXIT holds) · MU 5/10 (no ADD)
- [x] Graphie: skipped (CRWV exit by vetoes; MU no ADD, V3 window)
- [x] Risk: CRWV APPROVE EXIT; MU post-print ADD ≤ 2–2.5% (moot)
- [x] Memo: CRWV EXIT, MU HOLD (AMZN pending)
- [x] Brain: watchlist/CRWV.md, watchlist/MU.md (HOLDING)
- [ ] Commit

## Interruption
2026-12-06 ~11:00Z: 5-hour usage limit hit mid-research (resets 12:20Z). The heartbeats queued but only reached the session at 20:42Z, when the PM wrote. Resume: rerun MU (reuse research/_calc/2026-12-06-mu-*.py) and AMZN research, then Police/Graphie/Risk on all three.

## Next
AMZN research ✓ (FA −9 Avoid; V5 literal pre-profit fired; weighted 233.2 vs 254.52, 0.88:1; lean TRIM). Next: Police + Risk (tax, size) in parallel, then memo.
