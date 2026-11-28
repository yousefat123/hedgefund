# FA Desk: Valuation Methods (v1)

> **Status:** v1, reconstructed on 2026-11-28 from the FA Desk's known methods (reverse DCF, scenario lab, 3/5-yr
> targets, the 2:1 asymmetry bar, sector substitutions). If the original `valuation-methods.md` is added, **it wins**
> wherever the two differ. Binding for `research` and `police-redteam`. All math is done in code, with inputs shown.

## 1. Default assumptions
| Input | Default | Notes |
|---|---|---|
| Discount rate | 9% | 10% for pre-profit or high-beta names; 12.5% cost of equity for banks |
| Explicit forecast period | 10 years | |
| Terminal growth | 3% | Never above 4% |
| Share count | Latest diluted shares | Include in-the-money options/RSUs |
| FCF base | TTM and last fiscal year, both shown | Use the more representative one and say why (e.g. a capex ramp) |

## 2. Reverse DCF (what is the price assuming?)
Solve for the constant 10-year FCF growth rate that makes the DCF value equal today's price.
Compare it with the 3-yr FCF/share CAGR and the 3-yr revenue CAGR.
- Implied ≪ history → "price assumes deterioration" (supportive).
- Implied ≫ history → "price assumes acceleration" (warning; check veto V3).
- **Not used** when the FCF base ≤ 0 (pre-profit): use the scenario method, and V3 compares against revenue growth (L11).
- **Cyclicals:** run it on mid-cycle FCF, not the peak (L12).
- **Banks / lenders:** replaced by a residual-income reverse test: what sustained ROTCE does the price-to-tangible-book
  imply vs. the cost of equity?

## 3. Scenario lab (bear / base / bull)
Three scenarios, each with **explicit assumptions** (revenue growth path, margin, multiple or FCF) and a probability weight.

| Scenario | Default weight | Construction |
|---|---|---|
| Bear | 25% | Growth halves or margins mean-revert; multiple to the low end of its 5-yr range |
| Base | 50% | Guidance / consensus-ish growth, stable margins, multiple at its 5-yr median |
| Bull | 25% | Execution beats; multiple holds near the current level |

Value each scenario with up to three methods, and show them side by side:
- **A, earnings/FCF multiple:** year-3 EPS or FCF/share × the exit multiple
- **B, DCF:** 10-yr DCF with the scenario's growth path
- **C, reference multiple:** P/E or EV/Sales vs. peers (reference only, if it distorts)

Scenario value = the average of the methods that apply (state which). **Weighted value** = Σ weight × scenario value.

### 3- and 5-year targets
For each scenario: the projected value at year 3 and year 5, and the implied annual return from today's price.
Show a targets table: method × scenario × horizon.

### Asymmetry
**Asymmetry = (bull value − price) / (price − bear value).** The bar is **≥ 2:1** for a new position.
Below 2:1 → state it; it weighs against BUY even with a strong composite (UBER precedent: 1.5:1 fell short).

## 4. Computed rating (lab verdict)
| Weighted value vs. price | Asymmetry | Lab verdict |
|---|---|---|
| ≥ +15% | ≥ 2:1 | **BUY** |
| ≥ +15% | < 2:1 | HOLD (asymmetry short) |
| −20% to +15% | any | **HOLD** |
| < −20% | any | **SELL / AVOID** |

The lab verdict and the FA composite band are both reported. A fired veto overrides both.

## 5. Sector substitutions
| Company type | Replace | With |
|---|---|---|
| Banks, brokers, lenders | DCF, ROIC, net debt/EBITDA | Residual income, ROE/ROTCE, P/TBV, CET1 |
| Pre-profit | Reverse DCF, P/E | Scenario method on revenue × target margin × multiple; runway analysis |
| Cyclicals (memory, semicap, shipping…) | Trailing/peak FCF and margins | Mid-cycle earnings power (avg over ≥ 1 full cycle) |
| Asset holders (e.g. MSTR) | DCF | Net asset value: holdings − debt − preferred, per share; premium/discount to NAV |

## 6. Always disclose
The FCF base chosen and why · the discount rate · any one-off excluded from EPS · the scenario weights ·
whether the price is a close or intraday (and its date).
