# Paper portfolio (the bot's track record)

Every **BUY / ADD / CONDITIONAL BUY** the fund recommends becomes a paper trade here, so you can see whether
the bot actually makes money **before** you trust it with real money. `trades.csv` is the ledger;
`tools/build_site.py` advances it from price data and draws the result on the dashboard.

## Rules (fixed, so the record is honest)
| Step | Rule |
|---|---|
| Open the ledger row | Big Boss adds a row with status **PENDING** for every recommendation that has a trigger. |
| Size | Risk Boss's starter size (% of a $100,000 paper portfolio). |
| Fill | `trigger_type=above` (breakout): the first **close ≥ trigger**, filled at that close. `below` (pullback): the first **low ≤ trigger**, filled at min(open, trigger). |
| Expire | No fill by `expiry` → **EXPIRED** (no P&L, still counted). |
| Exit | First **low ≤ stop** → filled at min(open, stop). First **high ≥ T1** → filled at max(open, T1). Same day both → assume the stop. A later EXIT/TRIM decision closes it manually (`exit_reason=decision`). |
| Benchmarks | QQQ and SPY buy-and-hold from the first fill, indexed to 100. |

No fees or taxes. Gaps are filled at the open (realistic, not flattering). The ledger is append-only:
never edit or delete a past row except via these rules.

## Columns
`id, ticker, decision_file, status, created, trigger_type, trigger, stop, t1, expiry, size_pct,
entry_date, entry_price, exit_date, exit_price, exit_reason`
