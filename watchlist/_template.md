---
ticker: <TICKER>
company: <Company name>
status: WATCH-FOR-LEVEL   # WATCH-FOR-LEVEL | ACTIVE | HOLDING | CLOSED | REJECTED | EXPIRED
sleeve: 3-year            # core | 3-year | crypto
sector: <semis-ai | software-internet | fintech-consumer>
flag: none                # none | red | green | yellow | expiry
last_reviewed: YYYY-MM-DD
next_review: YYYY-MM-DD
next_earnings: YYYY-MM-DD (confirmed | unconfirmed)
---

# <TICKER>: <Company name>

> **One line:** <what the fund thinks right now, e.g. "Quality name, too expensive. Wait for $X or a margin beat.">

## Current scorecard
| Gate | Result | Date | Source file |
|---|---|---|---|
| Mandate fit | in / out (<reason>) | | |
| FA composite / band | <n> / <band> | | research/… |
| FA vetoes | none / V#: reason | | |
| Police (red team) | <n>/10 | | research/… |
| Graphie (technicals) | NO TRADE (V#) / STAND DOWN / CONDITIONAL BUY (score <n>) | | research/… |
| Risk Boss | APPROVE / APPROVE SMALLER / BLOCK | | research/… |
| Valuation | price <p> vs weighted <v> (<+/-%>) · 3y <t> · 5y <t> | | |

## Thesis
<one paragraph: why it's mispriced, and why now>

- **Lead falsifier:** <the one metric most likely to prove it wrong>
- **Invalidation:** <concrete, checkable condition>
- **What would change Police's mind:** <one line>

## Levels (Graphie)
Data: close YYYY-MM-DD · live <price> (<source, pre-market/intraday>) · retrieved YYYY-MM-DD HH:MM
| Type | Price | Reason |
|---|---|---|
| Entry trigger | | |
| Trigger expiry | YYYY-MM-DD | e.g. before earnings |
| Stop / invalidation | | |
| Target 1 / Target 2 | | |
| Support 1 / 2 | | |
| Resistance 1 / 2 | | |
| 200 SMA (slope) | | rising / falling |

## Position (if held)
| Entry date | Avg cost | Approx. weight | Starter → max size | Unrealized |
|---|---|---|---|---|

## Catalysts ahead
- YYYY-MM-DD: <event>

## History (newest first)
- YYYY-MM-DD: <event / decision / review flag>, see [[decisions/…]] or [[research/…]]
