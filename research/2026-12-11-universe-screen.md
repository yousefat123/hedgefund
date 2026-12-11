# Universe screen, 2026-12-11 (screening only, unattended)

Assumption: PM asked for a screen of 15 universe names "never screened". In fact all 15 were already screened on 2026-11-28 (`research/2026-11-28-scan.md`, `_state/tmp/screen.csv`); none was deep-dived. This run refreshes what it can and applies a P1-style observation. AMD is a holding (per the 11-28 scan note), so a "buy" reading does not apply to it; it would be a review.

## Data limits (read first)
- **No fresh data was obtainable.** Shell has no internet (Yahoo = proxy 403), WebFetch on stockanalysis.com was refused (permission unanswered), WebSearch returned only headlines. So **no 12-10 closes, no filings, no SBC, no net cash/debt, no 3-yr revenue CAGR**: all "unknown" (L4). Nothing is estimated.
- Prices and fundamentals below are the **2026-11-27 close** and yfinance `.info` retrieved 2026-11-28 (aggregator, screening only; L5, and yfinance FCF has been wrong in 5 prior cases). They are **14 days old**; a +/-10% move since is plausible. Unverified headline snippets (not used in numbers) suggest AMD rallied sharply in early December (a ~$451 close on ~12-04 and a "+7.1% to $490.43" headline, dates unconfirmed vs $424.54 on 11-27), so AMD's row is the most stale.
- P1 as pending (filing-based normalized FCF yield, FCF after SBC) **cannot be run**. Observation uses aggregator FCF yield only; the implied-growth column is my reverse DCF on that yield (10 yr, 9% discount, 3% terminal; Python, constant yield-to-FCF, no SBC adjustment), so it is **flattering** (SBC and working capital would raise implied growth).

## Screen table (close 2026-11-27; fundamentals yfinance 2026-11-28)
| Ticker | Price | Mcap $B | FCF yld % (aggr.) | FCF after SBC yld | Implied 10-yr g % (agg. FCF) | Fwd P/E | Net cash/debt | 3-yr rev CAGR | vs 200 SMA % (1m slope) | V4 (TA) | Next earnings | V3 (TA) | FA veto risks | P1 obs (>=3% & g<=12%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AMD | 424.54 | unk | unk | unk | unk | unk | unk | unk | unk (not in 11-28 scan: holding) | unk | unk | unk | unk | n/a (held; review path) |
| ARM | 171.55 | 183.6 | 0.6 | unk | 33.5 | 55.4 | unk | unk | -27.1 (+3.04 rising) | not fired (rising) | 2027-02-03 | no | EPS -45%; V3 near-certain | FAIL |
| CEG | 238.10 | 83.7 | -6.4 | unk | n/a (neg) | 17.8 | unk | unk | -14.3 (-0.94 falling) | FIRED | reported 11-09; next unk | unk | neg FCF (L11 revenue test); heavy capex/nuclear deals | FAIL |
| COIN | 107.04 | 28.3 | 13.0 (unreliable: customer-asset flows) | unk | -7.8 (not meaningful) | 42.3 | unk | unk | -37.5 (-4.19 falling) | FIRED | 2027-02-11 | no | revenue -34%, op mgn 0.1%; V6 structural (crypto/broker items); V7 risk | FAIL (FCF not credible) |
| CYBR | unk | unk | unk | unk | unk | unk | unk | unk | no bars after 2026-02-11 | unk | unk | unk | likely acquired/delisted: unverified | n/a, remove from universe? |
| KLAC | 140.86 | 183.5 | 1.5 | unk | 20.9 | 19.9 | unk | unk | -22.5 (-0.14 falling) | FIRED | 2027-01-28 | no | L12 cyclical; V3 risk | FAIL |
| LRCX | 192.69 | 240.7 | 1.9 | unk | 17.7 | 15.7 | unk | unk | -31.8 (-0.50 falling) | FIRED | 2027-01-27 | no | L12 cyclical; V3 risk | FAIL |
| MDB | 320.12 | 25.8 | 2.2 | unk | 15.8 | 40.3 | unk | unk | -3.6 (-1.71 falling) | FIRED | reported 12-01 (outcome unchecked) | no | op mgn -0.5%, SBC heavy, fwd P/E 40; V3 | FAIL |
| MNDY | 76.72 | 3.2 | 7.3 | unk | 0.0 | 10.2 | unk | unk | -4.6 (-3.73 falling) | FIRED | 2027-02-08 | no | mcap $3.2B < $10B core: 3-yr sleeve only; SBC heavy; ICFR unk | PASS numerically, but mandate/V4 |
| NBIS | 89.46 | 26.2 | -77.8 | unk | n/a | neg | unk | unk | -50.2 (+1.42 rising) | not fired (rising) | 2027-02-11 | no | pre-profit (3-yr, max 3%), V8 burn, dilution V4, V3 | FAIL |
| SMCI | 23.76 | 15.7 | -52.3 | unk | n/a | 3.4 | unk | unk | -26.2 (-1.44 falling) | FIRED | 2027-02-02 | no | neg FCF; margin 8%; prior governance/ICFR history unverified | FAIL |
| TEVA | 39.94 | 46.6 | 3.2 | unk | 10.8 | 12.8 | unk (known high debt, unverified) | unk | +13.0 (+2.39 rising) | not fired | 2027-01-27 | no | **Pharma: outside the three mandate sectors (V5)**; V2 leverage risk | numeric PASS, but out of mandate |
| VST | 122.65 | 41.6 | 2.2 | unk | 15.8 | 12.6 | unk | unk | -18.6 (-2.05 falling) | FIRED | reported 11-06 | unk | levered, capex-heavy; V2 risk | FAIL |
| WIX | 65.25 | 2.8 | 14.4 | unk | -9.2 | 10.6 | unk | unk | -5.8 (-1.94 falling) | FIRED | reported 11-10 | unk | mcap $2.8B < $10B core; ADV $71M (3-yr sleeve OK); op mgn -8.6% (convertibles) | PASS numerically, but V4 |
| XYZ | 77.68 | 47.0 | 1.8 | unk | 18.4 | 14.4 | unk | unk | +6.5 (+2.64 rising) | not fired | reported 11-03; next unk | unk | op mgn 4.9%; SBC heavy; consensus fwd P/E likely non-GAAP; V3 | FAIL |

Sources: prices `data/prices/*.csv` (via yfinance, close 2026-11-27); fundamentals `research/2026-11-28-scan.md` (yfinance `.info`, retrieved 2026-11-28); implied growth computed here. V3 (TA) = earnings within ~3 sessions: none of the dated names reports before 2027-01-27; nothing in the next ~10 sessions is confirmed, but dates are aggregator-sourced and CEG/VST/XYZ/WIX/MDB next dates are unknown.

## Rank (strict)
No name clears all of: P1 observation + not under a falling 200 SMA + inside mandate + FCF credible.
1. **TEVA**: only name that is rising, positive FCF and implied growth ~11%. But pharma (outside sectors, V5) and leverage. Cannot go forward without a PM mandate ruling.
2. **XYZ**: only in-sector name above a rising 200 SMA (+6.5%, no V4). FCF yield 1.8% implies ~18% growth: fails valuation by the lessons' standard.
3. **ARM**: rising 200 SMA but 0.6% yield, 55x fwd: fails.
4. MNDY / WIX: numerically cheap (7-14% FCF yield, fwd P/E ~10) but below falling 200 SMAs (V4) and sized for the 3-year sleeve only; the yield is likely flattered by SBC and convertibles (unverified).
5. The rest: V4 or negative FCF.

## Shortlist
**None.** No name merits a full pipeline run now.
Near-misses to re-check only when data is fresh: XYZ (trend OK; needs FCF after SBC from the 10-Q), MNDY and WIX (cheap; need price to reclaim a flat/rising 200 SMA; 3-year sleeve only), TEVA (needs PM ruling on sector).

## Top drop reasons
1. **TA V4** (price below falling 200 SMA): CEG, COIN, KLAC, LRCX, MDB, MNDY, SMCI, VST, WIX (9 of 15).
2. **Valuation**: aggregator FCF yield <= 2.2% implies 16-34% growth (ARM, KLAC, LRCX, MDB, VST, XYZ): same failure as all prior deep dives.
3. **Negative FCF / pre-profit**: NBIS, SMCI, CEG (and COIN's FCF not credible).
4. **Mandate**: TEVA sector; MNDY and WIX below $10B core floor; CYBR no data since 2026-02-11 (propose removal from universe.md); AMD already held.

## Open data gaps (to close in a connected run)
12-10 closes for all 15; filings-based TTM FCF, SBC, net cash/debt, 3-yr revenue CAGR; confirmed earnings dates; AMD fundamentals; whether any of the 12-01 MDB print changed the picture.

## Lessons candidates (observation)
- Cloud unattended runs again had no price or fundamentals feed (WebFetch to stockanalysis needs approval): a "12-10 screen" is not producible without one. A fresh screen needs a connected session.
- The "never screened" list overlapped fully with the 11-28 scan; the result is unchanged on available data.
