# TA Desk: Rules (v1)

> **Status:** v1, reconstructed on 2026-11-28 from the TA Desk's known rules (11 weighted rules, the earnings penalty,
> vetoes V1–V4, verdict tiers, data handling). If the original TA Desk rules file is added, **it wins** wherever the two
> differ. Binding for `graphie-ta`.

## 1. Setup
- **Intent:** buy / add / review-held. **Horizon:** multi-month by default. **Timeframe:** Daily, confirmed by Weekly.
- Max **3 tickers per run** (L7). Indicators are **computed in code** from real OHLCV; the SMA200 is cross-checked
  against a published value, and if they differ the freshest is used and the spread disclosed.
- Indicators are computed on the **latest close**. A pre-market or intraday print may be used as the live price and is
  labeled as such. Thin pre-market prints are unreliable levels (L10).
- Every report says: *indicator signs are reliable; exact levels are indicative.*

## 2. The 11 rules
Each rule scores **−1, −0.5, 0, +0.5 or +1** × its weight. The weights sum to 100, so the **score ranges −100..+100**.

| # | Rule | Weight | +1 when | −1 when |
|---|---|---|---|---|
| R1 | Weekly trend | 12 | Higher highs/lows; price > rising 40-week MA | Lower highs/lows; price < falling 40-week MA |
| R2 | Daily trend | 10 | Price > 50 SMA > 200 SMA, 50 SMA rising | Price < 50 SMA < 200 SMA, 50 SMA falling |
| R3 | 200 SMA position & slope | 12 | Price above a rising 200 SMA | Price below a falling 200 SMA |
| R4 | MA alignment | 8 | 20 > 50 > 200, all rising | 20 < 50 < 200, all falling |
| R5 | Entry location | 10 | Within 3% above defined support or a breakout retest | Mid-range or into resistance, no nearby support |
| R6 | Base / pattern quality | 8 | Textbook base (duration, depth, tightening, volume dry-up) (L3) | Wide, loose, failed or no pattern |
| R7 | Volume | 8 | Up-volume > down-volume (20-day), accumulation days dominate | Distribution dominates |
| R8 | Momentum (RSI14) | 8 | 50–65, rising | < 40 falling, or > 75 |
| R9 | Extension | 8 | Within 5% of the 50 SMA | > 15% above the 50 SMA or > 2.5 ATR from the entry |
| R10 | Relative strength | 8 | Outperforming QQQ and its sector ETF over 3 and 6 months | Underperforming both |
| R11 | Reward/risk to T1 | 8 | R:R ≥ 3 | R:R < 1.5 (also veto V1) |

## 3. Event penalty
**−10** when an earnings date falls inside the holding horizon (L2). Applied after the rules.

## 4. Vetoes (any fired → **NO TRADE**, regardless of score)
| Veto | Fires when |
|---|---|
| **V1** | R:R to target 1 < 1.5 |
| **V2** | Stop too tight: stop distance < 1× ATR14, or inside the last 10 days' normal range |
| **V3** | Earnings within 3 sessions |
| **V4** | Price below a **falling** 200 SMA on a buy intent |

## 5. Verdict tiers
| Verdict | Condition | Output |
|---|---|---|
| **NO TRADE** | Any veto fired, or score ≤ −30 | Name the veto (or "bearish structure") |
| **STAND DOWN** | No veto, score −29 to +29 | What would turn it: the level/condition to watch |
| **CONDITIONAL BUY** | No veto, score ≥ +30 | **Named trigger** (exact price/condition), stop, T1, T2, R:R, and a **hard expiry** (default: before the next earnings date, max 30 sessions) |

## 6. Levels
- **Stop:** below the structure (swing low / base low) and at least 1× ATR14 from the entry.
- **T1:** nearest meaningful resistance. **T2:** next resistance or a measured move.
- Entries are triggers, not market buys: e.g. "close above 216.40 on volume ≥ 1.2× the 50-day average".

## 7. Report checklist
Setup line · data line (close date, live price + source, retrieval time, SMA200 spread) · rules table with the score ·
penalty · every veto row · verdict · levels table · standing caveat.
