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

## Open decisions for the PM
Carried over from the FA Desk. Until decided, agents flag the issue and apply the conservative reading.
- **Negative-FCF-base V3 convention:** when the FCF base is negative (e.g. BE), how should "implied growth vs.
  history" be measured? Conservative reading: treat V3 as borderline and say so.
- **Cyclical adjustment:** score profitability and valuation pillars on **mid-cycle** margins for memory,
  semicap and similar cyclicals (e.g. MU)? Conservative reading: show both peak and mid-cycle, and score on mid-cycle.

## Observations (auto-logged)
<!-- YYYY-MM-DD: observation, source file -->

## Proposals (pending PM approval)
<!-- YYYY-MM-DD: proposed rule, evidence, proposed by -->
