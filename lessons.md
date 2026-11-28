# Lessons Learned

> Every agent reads this before working. Rules have IDs so memos can cite them ("blocked by L4").
> **Who writes what:** Big Boss and agents append **Observations**. Tester adds **Proposals** in the weekly audit.
> Only the PM promotes a proposal to an **Active rule**. Unattended runs never edit Active rules.

## Active rules (approved by PM)
| ID | Rule | Origin |
|---|---|---|
| L1 | Default is NO TRADE. The best fund decision is usually not to trade. | Fund charter |
| L2 | Earnings: TA veto V3 if earnings are within 3 sessions; −10 penalty if earnings fall inside the holding horizon. Conditional buys carry a hard expiry before the next earnings date. | TA Desk |
| L3 | A chart pattern only counts if it meets the textbook definition, including volume. | TA Desk |
| L4 | Vetoes are recorded, not debated. Missing or null data is a veto (V6), never estimated or proxied. | FA Desk |
| L5 | Primary filings (10-K/10-Q) beat aggregators. When they disagree, filings win and the gap is disclosed. | FA Desk (NKE re-run) |
| L6 | A strong theme never overrides failing company-specific unit economics. | FA Desk (SERV) |
| L7 | Max 3 tickers per deep run. Bigger batches lead to guessed numbers. | TA Desk |
| L8 | V7 (operating cash flow vs. net income) applies literally to lenders too. No carve-out. | PM decision, 2026-11-16 (SOFI) |
| L9 | Disclose any material relationship between a researched company and Anthropic (which makes Claude). | FA Desk (AVGO, GOOGL) |
| L10 | Compute indicators on the latest close; a thin pre-market print is an unreliable level and is disclosed as such. | TA Desk |
| L11 | Negative-FCF base (e.g. BE): V3 compares the price-implied growth with the 3-year **revenue** CAGR on fiscal years, instead of FCF history. State the substitution in the report. | PM decision, 2026-11-28 |
| L12 | Cyclicals (memory, semicap and similar): score the profitability and valuation pillars on **mid-cycle** margins and earnings power. Show peak figures alongside for reference. | PM decision, 2026-11-28 (MU) |

## Open decisions for the PM
_None right now._

## Observations (auto-logged)
<!-- YYYY-MM-DD: observation, source file -->
- 2026-11-28: Both /scan deep dives (TSM, FTNT) passed the screen on "≥ 20% off high" but failed on reverse-DCF valuation (weighted value below price). A drawdown from a peak multiple is not "on sale". The screen lacks a 5-yr median fwd P/E source, so lens A leans on off-high alone. Consider a cheap pre-filter (e.g. EV/FCF or implied growth) before spending a deep dive. Source: research/2026-11-28-scan.md, research/2026-11-28-tsm.md, research/2026-11-28-ftnt.md
- 2026-11-28: yfinance FCF yield for foreign ADRs (TSM) mixes currencies (TWD FCF / USD mcap = 56.9%). Never trust it in a screen. FTNT's yfinance FCF ($2.49B) also differed from the filings ($3.43B TTM). Source: same files

- 2026-11-28: ANET (scan #3, lens B "uptrend pullback") also failed on valuation (weighted $152.5 vs $174.73, 0.61:1), making 3 of 3 scan deep dives NO CANDIDATE on the same gate. Lens B ranks on chart position only. Reinforces the pre-filter idea above (implied growth or EV/FCF vs own history before a deep dive). Also: FY-end FCF margins boosted by deferred-revenue prepayments (ANET FY2025 47% vs Q3 2026 30%) inflate a reverse DCF; normalize the margin. Source: research/2026-11-28-anet.md

## Proposals (pending PM approval)
<!-- YYYY-MM-DD: proposed rule, evidence, proposed by -->
