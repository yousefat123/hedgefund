# Fund Mandate (Investment Policy)

> The fund's constitution. Big Boss and every agent read this before any task.
> All items confirmed by the PM on 2026-11-28.
> This file also serves as the filled-in `my-mandate.md` for the FA Desk framework.

## 1. Objective
- Primary: long-term compounding of personal capital.
- Secondary: opportunistic ~3-year positions in stocks that are undervalued against their fundamentals.
- Tertiary: a small crypto sleeve.
- Benchmark: both Nasdaq-100 (QQQ) and S&P 500 (SPY) total return; report results against each.

## 2. Sleeves & target allocation
| Sleeve | Target | Holding period | What belongs here |
|---|---|---|---|
| Core long-term | 60% | 5+ years | Profitable, FCF-positive quality compounders; broad/sector ETFs |
| 3-year value | 25% | ~1–3 years | Mispriced vs. fundamentals with a clear catalyst; small pre-profit bets allowed (see §5) |
| Crypto | 10% | flexible | BTC/ETH and listed crypto proxies (e.g. MSTR); proxies count toward this 10% |
| Cash | 5% | — | Dry powder |

Drift rule: flag any sleeve that drifts more than ±5 points from target.

## 3. Universe (circle of competence)
- **US-listed only.** Israeli companies only if they trade on a US exchange. No TASE-only listings.
- **Minimum market cap:** $10B for the core sleeve, $2B for the 3-year sleeve.
- **Liquidity:** average daily dollar volume ≥ $50M (core) / ≥ $20M (3-year)
- **Focus sectors** (circle of competence):
  1. Semiconductors & AI infrastructure (chips, memory, networking, neoclouds, data-center power)
  2. Software & internet (platforms, cloud, cybersecurity, SaaS)
  3. Fintech & consumer platforms (brokers, digital banks, payments, marketplaces, mobility)
- Anything outside these sectors requires the PM's explicit OK. Agents may flag it, but not recommend it.
- **Dual-class shares:** allowed, but always disclosed as a governance risk.
- **Excluded:** penny stocks (< $5), SPACs, leveraged/inverse ETFs, OTC listings, companies without
  audited annual filings.

## 4. Instruments
- **Shares and ETFs only.** No options, no shorting, no margin or leverage.
- The fund never connects to or instructs a broker. The PM executes every trade manually.

## 5. Position sizing & risk
| Rule | Limit |
|---|---|
| Max single stock position | 15% of portfolio (ETFs exempt) |
| Starter position | 2–3%, add only on confirmation |
| Pre-profit companies (negative earnings or FCF) | **3-year sleeve only, max 3% each**. Never in core |
| Max sector exposure | 40% |
| Employer stock (RSU/ESPP) | Counts toward the single-position and sector limits |

- Every position needs a written **invalidation** (what proves the thesis wrong) and a **next review date**.
- No all-in, no averaging down without a fresh pipeline run.

## 6. Binding frameworks
The PM's existing desks are **binding, not advisory**: vetoes are recorded, not debated, and deviations are
flagged, not quietly absorbed. The full specs live in `frameworks/`:

| Framework | Files | Used by |
|---|---|---|
| **FA Desk**: five-pillar fundamental scoring, vetoes V1–V8, reverse DCF + scenario valuation | `frameworks/fa-metric-spec.md`, `frameworks/fa-valuation-methods.md` | `research`, `police-redteam` |
| **TA Desk**: 11 weighted rules, event penalties, vetoes V1–V4, verdict tiers | `frameworks/ta-desk-rules.md` | `graphie-ta` |

Known rules (the full detail is in the framework files):
- **FA**: missing or null data is itself a veto (V6), never estimated or proxied. Primary filings (10-K/10-Q)
  beat aggregators. A strong theme never overrides failing company-specific unit economics.
- **TA**: Daily chart confirmed by Weekly. Vetoes: V1 R:R < 1.5 to target 1 · V2 stop too tight ·
  V3 earnings within 3 sessions · V4 price below a falling 200 SMA on a buy. Any veto → No Trade.
  −10 penalty when earnings fall inside the holding horizon. Tiers: No Trade → Stand Down (−29..+29) →
  Conditional buy with a named trigger.

## 7. Tax & practical (Israel)
- 25% capital gains tax on real gains. Any "sell A to buy B" recommendation must show that B beats A
  *after* the tax drag.
- Compensation is partly in USD (RSUs/ESPP): watch concentration in the employer's stock.

## 8. Current holdings
**Source of truth: `portfolio/holdings.csv`** (edited in the app's Portfolio page). Shares, lots, sleeves and costs live
there. No account numbers.

Rules for agents (Risk Boss especially):
- **Employer RSUs (AMZN):** only **vested / sellable** shares count as investable money and toward sizing and limits.
  Unvested RSUs are shown separately and never assumed sellable. Selling vested RSUs triggers the 25% tax on gains
  (cost basis = value at vest).
- AMZN is the employer stock and by far the largest position. Always flag this concentration, and never recommend
  adding more AMZN.
- Holdings with sleeve `unassigned` → ask the PM in attended mode; in unattended mode treat them as the 3-year sleeve
  and say so.
- Weights = value of sellable lots ÷ total sellable value, unless the PM's app filter says otherwise.

## 9. Never
- Never connect to or instruct a broker, or prepare orders.
- Never recommend leverage, options, shorting or all-in.
- Never act on a single source, or on aggregator data when primary filings disagree.
- Never estimate missing data silently. "Unknown" triggers the FA V6 veto.
