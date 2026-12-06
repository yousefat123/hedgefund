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
- 2026-12-06: Brokers (IBKR, HOOD, SOFI): add broker substitutes for the FCF/gross-margin sub-metrics (e.g. pretax margin vs 3-yr avg, P/B vs ROE, net-capital excess), and set the binding discount rate for brokers (12.5% vs 9%)? Until then V6 fires on every broker. Source: research/2026-12-06-ibkr.md

## Observations (auto-logged)
<!-- YYYY-MM-DD: observation, source file -->
- 2026-11-28: Both /scan deep dives (TSM, FTNT) passed the screen on "≥ 20% off high" but failed on reverse-DCF valuation (weighted value below price). A drawdown from a peak multiple is not "on sale". The screen lacks a 5-yr median fwd P/E source, so lens A leans on off-high alone. Consider a cheap pre-filter (e.g. EV/FCF or implied growth) before spending a deep dive. Source: research/2026-11-28-scan.md, research/2026-11-28-tsm.md, research/2026-11-28-ftnt.md
- 2026-11-28: yfinance FCF yield for foreign ADRs (TSM) mixes currencies (TWD FCF / USD mcap = 56.9%). Never trust it in a screen. FTNT's yfinance FCF ($2.49B) also differed from the filings ($3.43B TTM). Source: same files

- 2026-11-28: ANET (scan #3, lens B "uptrend pullback") also failed on valuation (weighted $152.5 vs $174.73, 0.61:1), making 3 of 3 scan deep dives NO CANDIDATE on the same gate. Lens B ranks on chart position only. Reinforces the pre-filter idea above (implied growth or EV/FCF vs own history before a deep dive). Also: FY-end FCF margins boosted by deferred-revenue prepayments (ANET FY2025 47% vs Q3 2026 30%) inflate a reverse DCF; normalize the margin. Source: research/2026-11-28-anet.md
- 2026-12-05: GOOGL (resumed /idea) also failed on valuation (weighted $228.1 vs $285.39, 0.49:1): 4 of 4 deep dives since 2026-11-28 are NO CANDIDATE on the same gate. A 30% drawdown with collapsing FCF (capex ramp) is a de-rating, not a discount. Also: cloud scheduled runs have no working price feed (no yfinance, no shell internet, quote pages blocked/stale), so weekly price checks are mostly stale. Source: research/2026-12-05-googl.md, research/2026-12-05-review.md
- 2026-12-05: Buffett /scan: CRM was the first deep dive to pass valuation (reverse DCF ~0% growth after SBC), but Police found $10.6B of post-quarter M&A in the 10-Q's subsequent-events note that research had missed. Research should read the latest 10-Q through to subsequent events and pending acquisitions before scoring. When valuation treats SBC as a cost, FA scoring should too (or flag the gap). CHKP passed the proposed P1 pre-filter yet sat at fair value: P1 is necessary, not sufficient. Screen data went stale fast (CHKP +7.8%, CRM −9% in a week), and yfinance FCF yield and single-quarter revenue growth were wrong again (CHKP 4.2% vs 6.1% filed). StockAnalysis history pages are fetchable via WebFetch for stocks (not ETFs), a partial price feed for cloud runs. Source: research/2026-12-05-crm.md, research/2026-12-05-chkp.md, research/2026-12-05-crm-ta.md
- 2026-12-06: Marathon batch 1 (PYPL, QCOM, VRT): all NO TRADE, which makes 0 BUYs in 8 deep dives since 11-28. PYPL was the 2nd candidate to pass research, and Police cut it to 5/10 for the same reason as CRM: a bear case whose DCF leg sits ABOVE the price inflates asymmetry (PYPL research bear $49 vs Police $38.5). Flag any bear scenario valued above the current price. SBC is still treated inconsistently between valuation (a cost) and fwd P/E scoring (non-GAAP); this repeats the 12-05 CRM note. QCOM passed the P1 pre-filter on aggregator FCF yield (4.7%) but not after SBC (3.0%); VRT's 4.3% was 2.7% once customer-deposit inflows were normalized. If P1 is adopted, it should use FCF after SBC and ex working capital. Source: research/2026-12-06-{pypl,qcom,vrt}.md
- 2026-12-06: Marathon batch 2 (V, MA, IBKR): all NO CANDIDATE on valuation, which makes 0 BUYs in 11 deep dives. Premium compounders (V and MA at ~37x EV/FCF) structurally fail a 9% discount / 3% terminal rate above ~32x FCF; that is the framework working as designed (no margin of safety), not an error. Brokers: V6 fires structurally, because the FA spec has no broker substitutes for the gross-margin and FCF metrics; IBKR's composite also swings 30→49 on the discount rate (12.5% vs 9%). PM decision needed on broker substitutions and the broker discount rate. Up-C share counts rise mechanically on exchanges. Source: research/2026-12-06-{v,ma,ibkr}.md

## Proposals (pending PM approval)
<!-- YYYY-MM-DD: proposed rule, evidence, proposed by -->
- 2026-12-05 (Tester, audit research/2026-12-05-audit.md): PROPOSAL P1, valuation pre-filter before any scan deep dive. A name takes a deep-dive slot only if (a) normalized FCF yield >= 3.0% (lower of TTM and last-fiscal-year FCF from filings or the latest 10-Q/20-F, divided by market cap; yfinance FCF alone not allowed, L5) AND (b) a one-line 10-year reverse DCF (9% discount, 3% terminal) gives implied FCF growth <= 12%. Evidence: ANET, FTNT and TSM all failed on valuation with implied growth 16.8%, 15.5% and 16.4%, and FY-basis FCF yields of about 2.1-2.25% (ANET, FTNT). Caveat: thresholds were set after seeing these 3 (in-sample). Out-of-sample test on the next scan: QCOM (4.7% FCF yield) and VRT (4.3%). Implied/historical growth is NOT a usable filter (ANET 0.62, TSM 0.69 pass it yet failed).
- 2026-12-05 (Tester): PROPOSAL P2, backfill mandate section 5 for held names. Create `watchlist/<TICKER>.md` with a written invalidation and next review date for each held single stock (AMZN, TSLA, NVDA, META, SOFI, MSFT, CRWV, UBER, MU, BMNR, MSTR), via /review batches of at most 3 (L7), starting with AMZN, CRWV, BMNR, MSTR. Evidence: 0 of 11 held single stocks have a note, so 0 of 11 meet section 5.
