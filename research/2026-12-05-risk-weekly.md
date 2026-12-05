# Risk Boss, 2026-12-05: Weekly portfolio check

Assumption: unattended mode. No trade is being sized (all pipeline runs ended NO TRADE). Flags only. No orders, no trade recommendations.

## Data and dates (read this first)
- Source of truth: `portfolio/holdings.csv`. Vested/sellable lots only (mandate §8). Unvested AMZN (301 sh) excluded.
- **Weights use holdings.csv values as given.** Date per row: funds, IBIT, BTC, ETH, ETHE, MGK, QQQ, cash = **2026-11-23** (bank screen, ILS converted at the file's implied rate, about 3.343 ILS/USD). TSLA, NVDA, MU, AMZN = 2026-11-27. META, SOFI, MSFT, CRWV, UBER, MSTR = 2026-11-25. BMNR = 2026-11-23.
- **2026-12-04 closes: not obtained.** WebSearch returned mixed-year and low-quality aggregator pages, with no usable primary close. Not used. Nothing was invented.
- Cross-check against `data/prices/*.csv` (2026-11-27 closes) moves total value by +0.2% and no weight by more than 0.1 pt, so conclusions are not price-sensitive. Differences: META 609.89 vs 628.96, MSFT 489.93 vs 492.85, CRWV 42.57 vs 44.15, SOFI 13.07 vs 13.37, MSTR 79.96 vs 81.62, BMNR 14.42 vs 13.88.
- **TSLA 400.0:** it is not a stray placeholder. It matches the 2026-11-27 row in `data/prices/TSLA.csv` (O 391.34, H 401.18, L 384.66, C 400.0, source of that file not re-verified). Round number is plausible but unverified against a primary source. TSLA is 8.0% of the portfolio, so a 5% error moves it by about 0.4 pt.
- Total sellable value (holdings.csv): **$349,921**. Fund rows are bank-screen values and stale, so weights are approximate.

## 1. Sleeve weights vs targets
Classification (stated assumptions; mandate has no `employer` or `bonds` sleeve):
- `employer` (vested AMZN) → **Core**. Reason: AMZN is a profitable, FCF-positive mega-cap and the mandate puts such names in core. PM to confirm.
- `bonds` (4 ILS funds) → **not a mandate sleeve.** Shown separately; the alternate view counts them as Cash-like. PM to decide.
- `unassigned` sleeve: none present, so no 3-year default was needed.

| Sleeve | $ | Weight | Target | Drift (pts) | Flag |
|---|---|---|---|---|---|
| Core (incl. AMZN vested) | 252,260 | 72.1% | 60 | +12.1 | **DRIFT > 5** |
| 3-year | 30,767 | 8.8% | 25 | -16.2 | **DRIFT > 5** |
| Crypto | 38,213 | 10.9% | 10 | +0.9 | ok |
| Cash | 3,007 | 0.9% | 5 | -4.1 | ok (near) |
| Bonds (unmapped) | 25,673 | 7.3% | n/a | n/a | not in mandate |

- Alternate view, bonds counted as cash: Cash 8.2% (+3.2, ok). Core and 3-year drift unchanged.
- Ex-AMZN view (investable ex employer): Core 55.1%, 3-year 14.2%, Crypto 17.6%, Bonds 11.8%, Cash 1.4%. Even ex-AMZN, 3-year is -10.8 pts and Crypto is +7.6 pts (**drift > 5**).
- Core without AMZN is $119,609 (34.2% of total).

## 2. Single-stock limit (15%, ETFs exempt)
| Position | Value | Weight | Limit | Status |
|---|---|---|---|---|
| **AMZN vested (employer)** | $132,651 (522 sh x 254.12, 2026-11-27) | **37.9%** | 15% | **BREACH, +22.9 pts** |
| TSLA | $28,000 | 8.0% | 15% | ok |
| META | $8,538 | 2.4% | 15% | ok |
| NVDA | $7,825 | 2.2% | 15% | ok |
| all other single stocks | each < 2% | | | ok |

Math (no recommendation; sizing reference only):
```
limit_value = 0.15 * 349,921 = 52,488
excess      = 132,651 - 52,488 = 80,163  (22.9 pts)
# if sale proceeds stay in the portfolio (e.g. cash): 80,163 to reach 15%
# if proceeds leave the portfolio: (132,651 - 52,488)/0.85 = 94,309
unvested (not counted, never assumed sellable): 301 * 254.12 = 76,490
```
- Employer exposure is understated by the weights above. Vested plus unvested is $209,141 at 2026-11-27 prices, and salary and job risk sit on top, all tied to the same company.
- Tax note for the PM: a sale of vested RSUs is taxed on gain over value at vest (mandate §7: 25%). **Discrepancy:** the holdings.csv note says "~40% tax on sale" (likely labour-income-rate component). Unresolved; confirm with the tax adviser before any decision. Cost basis (vest value) is not in holdings.csv, so the tax drag in $ is **unknown**.
- Flag only: AMZN concentration above limit, PM to consider. Mandate §8: never add AMZN.

## 3. Sector exposure vs 40% cap
Direct holdings only. **This view is understated.** ETF and fund look-through was not sourced (no holdings files for QQQ, MGK, MTF Nasdaq 100, Harel S&P 500, Tamir Fishman; all tech-heavy, together $77,903 or 22.3%). Not estimated.

| Bucket (direct) | Names | Weight | vs 40% |
|---|---|---|---|
| Software and internet | AMZN 37.9, META 2.4, MSFT 1.7 | **42.0%** | **BREACH (+2.0), before look-through** |
| Semis and AI infra | NVDA 2.2, MU 1.3, CRWV 1.5 | 5.0% | ok direct (look-through would add) |
| Fintech and consumer platforms | SOFI 1.9, UBER 1.7 | 3.6% | ok |
| Outside focus sectors | TSLA 8.0 (autos; PM OK for sector not on file) | 8.0% | flag |
| Broad tech/mega-cap (all above ex TSLA) | | 50.6% | n/a, informational |

- Sector classification of AMZN is judgment (cloud and internet vs retail). If it were classed as retail, Software and internet falls to 4.1% and the breach disappears; mandate §5 counts employer stock toward the sector limit, so the conservative reading is used.
- TSLA: sector is outside the three focus sectors and no PM waiver is on file. Process flag, not a size breach.

## 4. Factor and theme concentration (direct holdings, % of total)
| Theme | Members | Weight |
|---|---|---|
| Mag-7 | AMZN 37.9, TSLA 8.0, META 2.4, NVDA 2.2, MSFT 1.7 | **52.3%** (plus unsourced look-through via QQQ, MGK, NDX and S&P funds) |
| AI-capex (hyperscaler capex plus suppliers) | AMZN, MSFT, META + NVDA, MU, CRWV | **47.0%** (suppliers only: 5.0%) |
| Crypto beta | Crypto sleeve 10.9%: BTC-linked (IBIT, wallet, MSTR) 7.4%, ETH-linked (ETH, ETHE, BMNR) 3.5% | 10.9% (plus equity risk-on beta in SOFI, CRWV, TSLA) |
| Duplicate exposure | IBIT and BTC wallet are the same asset (6.9%); ETH wallet and ETHE are the same asset (2.9%) | info |
| US large-cap growth via funds | QQQ, MGK, MTF NDX (and S&P fund) overlap with AMZN, MSFT, NVDA, META, TSLA | adds to Mag-7 above; unquantified |

- Single macro event that hits most of the book at once: **an AI-capex or megacap-growth de-rating** (hits AMZN, MSFT, META, NVDA, MU, CRWV, QQQ, MGK, NDX fund). A liquidity or rates shock also hits crypto and CRWV, SOFI, BMNR, MSTR together.
- Employer link: AMZN is both salary risk and 37.9% of the investable book.
- Currency: about 22% of the book (the ILS funds, bonds, cash) is in ILS and is converted to USD here; FX moves change the weights.

## 5. Pre-profit names (3-year sleeve only, max 3% each)
| Name | Weight | Sleeve held in | Profitability (primary filing) | Status |
|---|---|---|---|---|
| CRWV | 1.5% | 3-year | **Not verified from filings.** The 2026-11-28 scan screen (yfinance-based, not a filing) shows negative earnings and flags "pre-profit" | Sleeve ok, size ok (<3%). Treat as pre-profit. Position is -49.8% vs cost 84.72 (42.57 vs cost). |
| BMNR | 0.7% | **crypto** | **Unknown** (reported results swing with crypto fair-value marks; no filing pulled) | Crypto-proxy rule in §2 allows it in the crypto sleeve. Whether the "pre-profit = 3-year only" rule applies is a PM question. Size ok. -63% vs cost. |
| MSTR | 0.5% | crypto | **Unknown** (same fair-value issue) | Same as BMNR. |
| SOFI | 1.9% | 3-year | Not checked this week (L8 history). | no flag |
| MU, META, UBER, NVDA, MSFT, TSLA, AMZN | | | Believed profitable; not re-verified this week. | no flag |

- None exceeds 3%. Unknown profitability is an FA V6 issue and should be resolved in the first `/review` batch.

## 6. Reviews and invalidations (mandate §5): PROCESS BREACH
`watchlist/` holds notes only for ANET, TSM, GOOGL, QCOM, VRT, FTNT (none held). **None of the 11 held single stocks has a note, written invalidation or next review date.**

| Ticker | Weight | Note / invalidation / next review |
|---|---|---|
| AMZN | 37.9% | none / none / none |
| TSLA | 8.0% | none |
| META | 2.4% | none |
| NVDA | 2.2% | none |
| SOFI | 1.9% | none |
| UBER | 1.7% | none |
| MSFT | 1.7% | none |
| CRWV | 1.5% | none (about -50% vs cost) |
| MU | 1.3% | none |
| BMNR | 0.7% | none (about -63% vs cost) |
| MSTR | 0.5% | none |

- Also uncovered: all funds, ETFs and crypto holdings have no written invalidation (mandate says "every position").
- Past-review-date or close-to-invalidation tests cannot be run, because no invalidation or review date exists.
- Consistent with Tester P1/P2 (P2 pending PM approval): backfill via `/review`, max 3 tickers per run (L7). Risk priority by exposure and impairment: AMZN, CRWV, BMNR, then MSTR, TSLA.
- Unrealized losses worth noting (price vs avg cost, holdings.csv): CRWV -49.8%, BMNR -63.0%, MSTR -13.1%, NVDA -15.8%, SOFI -7.3%, UBER -3.7%, META -7.0%, MU -4.7%. No averaging down without a fresh pipeline run (§5).

## 7. Tax and funding
No switch or trade proposed, so no break-even computed. Any future sale of AMZN vested RSUs or of lots with gains: mandate §7 rate 25% on real gain; holdings.csv note suggests ~40% on RSUs. Needs resolution first.

## Summary of limit checks
| Check | Result |
|---|---|
| Single stock 15% | **BREACH: AMZN 37.9%** |
| Sector 40% | **BREACH (direct view): Software and internet 42.0%, understated** |
| Sleeve drift ±5 | **Core +12.1, 3-year -16.2** (Crypto +0.9, Cash -4.1 ok) |
| Pre-profit ≤3% | ok (CRWV 1.5%); BMNR, MSTR profit unknown |
| Invalidation + review date | **0 of 11 stocks** |
