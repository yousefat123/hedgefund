# FA Desk: Metric Spec (v1)

> **Status:** v1, reconstructed on 2026-11-28 from the FA Desk's known rules and past reports (NKE, HOOD, OPEN, UBER,
> AVGO, SOFI, BE, MU, GOOGL, MSTR). If the original `metric-spec.md` from the FA Desk project is added, **it wins**
> wherever the two differ. Binding for `research` and `police-redteam`. Changes need PM approval.

## 1. Data rules
- **Source priority:** 10-K / 10-Q / 8-K and earnings releases > investor presentations / call transcripts >
  data providers > aggregators (cross-check only). Filings win every conflict, and the gap is disclosed.
- **Periods:** last 3 fiscal years + last 4 quarters + TTM. Label fiscal vs. calendar ("fiscal Q2 FY26 (Jan–Mar 2026)").
- **Nulls:** a sub-metric with no reliable value is **null**. It is never estimated, proxied or filled from memory.
  Nulls count toward veto V6.
- All math is done in code, with inputs shown.

## 2. Five pillars
Each sub-metric scores **−2, −1, 0, +1 or +2** against the thresholds below. A pillar score is the average of its
non-null sub-metrics, scaled to **−100..+100** (average × 50).

### P1: Profitability & returns (weight 25%)
| Sub-metric | +2 | +1 | 0 | −1 | −2 |
|---|---|---|---|---|---|
| ROIC (TTM) | ≥ 25% | 15–25% | 8–15% | 0–8% | < 0% |
| ROIC trend (3 yr) | rising > 5 pts | rising | flat ±2 pts | falling | falling > 10 pts |
| Gross margin vs. 3-yr avg | > +3 pts | +1..+3 | ±1 | −1..−3 | < −3 pts |
| Operating margin (TTM) | ≥ 30% | 20–30% | 10–20% | 0–10% | < 0% |
| FCF margin (TTM) | ≥ 25% | 15–25% | 5–15% | 0–5% | < 0% |

Substitutions: **banks / brokers / lenders** → ROE and ROTCE replace ROIC (thresholds: ≥ 20 / 15 / 10 / 5 / < 5%),
and the cost of equity (default 12.5%) is shown beside them. **Cyclicals** (memory, semicap and similar) → score on
**mid-cycle** margins (average over the last full cycle, min. 5 yrs), with peak shown for reference (lessons L12).

### P2: Growth (weight 20%)
| Sub-metric | +2 | +1 | 0 | −1 | −2 |
|---|---|---|---|---|---|
| Revenue CAGR (3 fiscal yrs) | ≥ 25% | 12–25% | 5–12% | 0–5% | < 0% |
| Revenue growth (TTM YoY) | ≥ 25% | 12–25% | 5–12% | 0–5% | < 0% |
| FCF/share CAGR (3 yrs) | ≥ 20% | 10–20% | 3–10% | 0–3% | < 0% or negative base |
| Guidance vs. consensus | raised, above | in line, raised | maintained | cut | cut + withdrawn |

### P3: Valuation (weight 25%)
| Sub-metric | +2 | +1 | 0 | −1 | −2 |
|---|---|---|---|---|---|
| Forward P/E vs. own 5-yr median | < −30% | −10..−30% | ±10% | +10..+30% | > +30% |
| EV/FCF (TTM) | < 15× | 15–25× | 25–35× | 35–50× | > 50× or FCF ≤ 0 |
| FCF yield | ≥ 6% | 4–6% | 2.5–4% | 1–2.5% | < 1% |
| Reverse-DCF implied growth vs. 3-yr history | implied < ½ of history | below history | ≈ history (±3 pts) | above history | > 1.5× history |
| Weighted scenario value vs. price | ≥ +30% | +10..+30% | ±10% | −10..−30% | < −30% |

GAAP P/E distorted by one-offs (e.g. equity gains) → use core/adjusted EPS and disclose both.
Cyclicals → mid-cycle earnings power (L12). Pre-profit → P/E and EV/FCF are scored −2, and the scenario method
carries the pillar.

### P4: Balance sheet & cash conversion (weight 15%)
| Sub-metric | +2 | +1 | 0 | −1 | −2 |
|---|---|---|---|---|---|
| Net debt / EBITDA | net cash | < 1× | 1–2× | 2–3.5× | > 3.5× or EBITDA ≤ 0 |
| Interest coverage (EBIT / interest) | > 20× or no debt | 10–20× | 5–10× | 2–5× | < 2× |
| OCF / net income (3-yr cumulative) | ≥ 1.2 | 1.0–1.2 | 0.8–1.0 | 0.5–0.8 | < 0.5 |
| Off-balance-sheet commitments / market cap | < 2% | 2–5% | 5–10% | 10–20% | > 20% |

Banks: CET1 ratio replaces net debt/EBITDA (≥ 14 / 12 / 10 / 8 / < 8%).

### P5: Quality, capital allocation & governance (weight 15%)
| Sub-metric | +2 | +1 | 0 | −1 | −2 |
|---|---|---|---|---|---|
| Share count change (3-yr CAGR) | shrinking > 2%/yr | shrinking | ±0.5% | diluting 0.5–3%/yr | diluting > 3%/yr |
| SBC % of revenue | < 2% | 2–5% | 5–10% | 10–15% | > 15% |
| Customer concentration (top customer) | < 5% | 5–10% | 10–20% | 20–35% | > 35% |
| Moat evidence (share, pricing power, switching costs) | strong + widening | strong | moderate | eroding | none |
| Governance | clean | minor issue | dual-class (disclosed) | related-party / restatement | material weakness / probe |

## 3. Composite
**Composite = 0.25·P1 + 0.20·P2 + 0.25·P3 + 0.15·P4 + 0.15·P5**, range −100..+100. Round to an integer.

| Band | Composite | Meaning |
|---|---|---|
| **Buy** | ≥ +65 | Clears the framework's buy bar |
| **Buy on weakness** | +45 to +64 | Good business; buy at a better price / trigger |
| **Watchlist** | +30 to +44 | Track; needs a better price or evidence |
| **Pass** | 0 to +29 | No edge |
| **Avoid** | < 0 | Don't own |

For a **held** position, the band maps to: Buy/Buy on weakness → may ADD · Watchlist/Pass → HOLD, no new money ·
Avoid or any fired veto → review for TRIM/EXIT (Risk Boss checks tax).

## 4. Vetoes (any fired → No position, regardless of composite)
Each veto is checked explicitly every time and recorded as **fired / not fired + one-line reason**. Vetoes are
recorded, not debated (L4).

| Veto | Fires when |
|---|---|
| **V1** Going concern / audit | Going-concern doubt, adverse or qualified audit opinion, or an unremediated material weakness (Item 9A) |
| **V2** Solvency | Net debt / EBITDA > 5× with EBITDA > 0, or interest coverage < 1.5×, or debt maturities in the next 24 months > cash + 2 yrs of FCF |
| **V3** Implied growth | Reverse-DCF implied 10-yr growth > 1.5× the 3-yr historical CAGR **and** > 20% a year. FCF base ≤ 0 → compare with the 3-yr **revenue** CAGR on fiscal years (L11) |
| **V4** Dilution | Share count growing > 5% a year over 3 yrs (excluding a disclosed, accretive acquisition) |
| **V5** Out of mandate | Fails a `mandate.md` gate (size, liquidity, sector, instrument, pre-profit rule) |
| **V6** Missing data | ≥ 3 null sub-metrics in total, **or** any of these unverified: audit opinion / Item 9A, latest quarterly cash flow statement, 3-yr income statement |
| **V7** Earnings quality | 3-yr cumulative operating cash flow < 50% of 3-yr cumulative net income (or negative while net income is positive). **Applies to lenders literally, no carve-out** (L8) |
| **V8** Unit economics | Pre-profit with gross margin falling for 3 straight quarters, or cash runway < 18 months at the current burn |

## 5. Report checklist
Composite + band · every pillar with its sub-metric table · every veto row · substitutions used and why ·
nulls listed · sources with dates · disclosures (e.g. an Anthropic relationship, L9).
