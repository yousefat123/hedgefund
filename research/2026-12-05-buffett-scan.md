# Opportunity scan, 2026-12-05: Buffett-style (long only)

Assumption: the PM asked (in chat) for "great companies with good value, like Warren Buffett". This scan reads that as **quality first, then price**. A name needs a durable moat, high operating margin, consistent positive FCF and a strong balance sheet, at a fair-or-better price. Practical bar: FCF yield ≥ ~3% (in line with Tester's pending P1) and fwd P/E ≤ ~25. It must pass the mandate gates and must not sit below a falling 200 SMA (TA V4, binding).
Assumption: holdings are skipped (mandate: no adding AMZN; held names are not "new"). So are the 6 watchlist names reviewed 2026-12-05 with no material news: GOOGL, TSM, ANET, FTNT, QCOM, VRT. QCOM would otherwise rank (FCF yld 4.7%, fwd P/E 14.7) and is already next week's focus.

**Data:** there is no live price feed in this session (no yfinance, and the shell has no internet). The screen reuses the **2026-11-27 close** bars in `data/prices/` and the yfinance fundamentals from `research/2026-11-28-scan.md` (retrieved 2026-11-28). These are aggregator figures for screening only, and filings win in a deep dive (L5). Prices are 1 week stale, so the deep dives re-verify the latest close.

## Buffett screen (quality × price), 2026-11-27 close
| Ticker | Moat (opinion) | Op mgn % | FCF yld % | Fwd P/E | Rev g % | Off high % | vs 200 SMA % (slope 1m) | Result |
|---|---|---|---|---|---|---|---|---|
| **CRM** | Switching costs, CRM system of record | 21.5 | 10.9 | 12.4 | 10.8 | −26.3 | +0.2 (−0.28) | **Shortlist #1**: cheapest FCF in large-cap software; V4 is on a knife-edge |
| **CHKP** | Installed base, net cash, buybacks | 28.3 | 4.2 | 15.3 | −1.1 | −15.7 | +21.9 (−2.09) | **Shortlist #2**: very shareholder-friendly; growth stalled |
| **PYPL** | Two-sided network (eroding) | 17.7 | 9.1 | 10.0 | 2.0 | −7.5 | +16.5 (+1.55) | **Shortlist #3**: deep value; is it a value trap? |
| **V** | Payments network, the widest moat in the universe | 66.3 | 2.6 | 25.1 | 13.2 | −2.9 | +22.4 (+2.69) | **Shortlist #4**: great business, priced fair-to-full |
| **MA** | Payments network | 60.1 | 2.9 | 28.8 | 14.0 | −2.2 | +22.0 (+2.11) | **Shortlist #5**: same as V, slightly richer |
| ADBE | Creative suite lock-in | 36.3 | 10.2 | 8.6 | 12.9 | −35.3 | −4.4 (−2.00) | Drop: V4. Cheap but not yet; earnings 2026-12-09 |
| BKNG | Scale, direct traffic | 32.8 | 6.8 | 12.3 | −1.3 | −31.9 | −13.2 (−2.23) | Drop: V4 |
| NICE | Contact-center software | 17.2 | 10.4 | 7.1 | 8.0 | −33.4 | −12.7 (−1.58) | Drop: V4 |
| MSFT | Wide | 47.1 | 0.1 | 20.3 | 18.8 | −11.9 | +10.7 (+1.76) | Drop: FCF yield ~0 (capex ramp, same issue as GOOGL) |
| IBKR | Low-cost broker | 77.6 | n/a | 23.6 | 13.5 | −20.8 | −5.9 (+0.25) | Reserve: FCF not meaningful for a broker |
| ABNB | Network | 22.5 | 3.0 | 28.2 | 18.9 | −9.5 | +18.3 (+3.37) | Drop: extended, P/E > 25 |
| NVDA, AVGO, ORCL, NOW, UBER, DASH, MELI, APP | | | | | | | | Drop: V4 and/or FCF ≤ 0 (see the 11-28 scan) |
| PANW, CRWD, NET, ZS, SNOW, DDOG, PLTR, SHOP, SPOT | | | | | | | | Drop: not value (fwd P/E > 40 or GAAP loss) |

## Shortlist (top 5)
| # | Ticker | Why it's interesting (Buffett lens) | Main risk | Action |
|---|---|---|---|---|
| 1 | CRM | ~11% FCF yield at 12x fwd earnings for a sticky enterprise franchise. Buybacks and a dividend. | AI agents compress seat-based pricing. Reported 2026-12-02 (reaction unchecked). 200 SMA is flat-to-falling, so V4 could fire if the price slipped | **Deep dive** |
| 2 | CHKP | Net cash, decades of buybacks, 28% op margin, 15x fwd. US-listed Israeli company | Revenue −1.1%: a "melting ice cube" risk vs. faster cyber peers | **Deep dive** |
| 3 | PYPL | 9% FCF yield, 10x fwd, heavy buybacks | 2% growth; branded checkout share loss to Apple Pay; possible value trap | Watchlist note |
| 4 | V | The best business in the universe (66% op margin, toll road) | 25x fwd and 2.6% FCF yield: fair, not on sale. Regulatory (interchange, DOJ) | Watchlist note |
| 5 | MA | Same as V | 28.8x fwd: richer than V | Watchlist note |

## Results (deep dives)
| Ticker | Decision | Gate | Key numbers |
|---|---|---|---|
| CRM | **NO TRADE** | Police 5/10 (also TA V1+V4) | Research weighted $265.7 vs $180.23 (3.0:1). Police M&A-adjusted $228 (1.96:1), 1.40:1 at 10%. Re-look ≤ ~$163 |
| CHKP | **NO TRADE** | Research (valuation) | Weighted $178.6 vs $181.75 (0.81:1). Re-look ≤ ~$159 |

PYPL, V and MA got watchlist notes (WATCH-FOR-LEVEL, screen only).
