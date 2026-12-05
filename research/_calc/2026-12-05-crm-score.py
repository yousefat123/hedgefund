"""CRM FA composite per frameworks/fa-metric-spec.md. Sub-metric scores are justified in research/2026-12-05-crm.md.
None = null (excluded from the pillar average, counts toward V6)."""
from decimal import Decimal, ROUND_HALF_UP

P = {
    "P1 Profitability & returns (25%)": (0.25, {"ROIC TTM 10.4%": 0, "ROIC trend (7.0%->9.7%, +2.7pt)": 1, "GM vs 3y avg (+0.5pt)": 0, "Op margin TTM 20.3%": 1, "FCF margin TTM 31.9%": 2}),
    "P2 Growth (20%)": (0.20, {"Rev CAGR FY23-26 9.8%": 0, "Rev TTM YoY 12.4%": 1, "FCF/share CAGR 33.5%": 2, "Guidance vs consensus": 0}),
    "P3 Valuation (25%)": (0.25, {"Fwd P/E vs 5y median": None, "EV/FCF TTM 12.4x": 2, "FCF yield 9.8%": 2, "Reverse DCF implied -3.9% vs hist 33.5%": 2, "Weighted value vs price +45%": 2}),
    "P4 Balance sheet & cash conv. (15%)": (0.15, {"ND/EBITDA 2.4x": -1, "Interest coverage 6.7x": 0, "OCF/NI 3y 2.15": 2, "Off-BS commitments/mcap 11.3%": -1}),
    "P5 Quality & governance (15%)": (0.15, {"Share count -1.4%/yr": 1, "SBC 8.5% rev": 0, "Top customer <10% (bounded)": 1, "Moat": 1, "Governance": 1}),
}

def comp(P, override=None):
    tot, nulls, rows = 0.0, 0, []
    for name, (w, subs) in P.items():
        vals = [v for v in subs.values() if v is not None]
        nulls += sum(v is None for v in subs.values())
        score = sum(vals) / len(vals) * 50
        rows.append((name, w, score))
        tot += w * score
    return tot, nulls, rows

tot, nulls, rows = comp(P)
for n, w, s in rows:
    print("%-40s weight %.0f%%  pillar %.1f" % (n, 100 * w, s))
print("Composite %.2f -> rounded half-up %s ; nulls %d" % (tot, Decimal(str(round(tot, 4))).quantize(Decimal("1"), rounding=ROUND_HALF_UP), nulls))

# Sensitivities
import copy
for lab, mod in (
    ("FCF margin scored after SBC (23.4% -> +1)", lambda Q: Q["P1 Profitability & returns (25%)"][1].__setitem__("FCF margin TTM 31.9%", 1)),
    ("Guidance scored -1", lambda Q: Q["P2 Growth (20%)"][1].__setitem__("Guidance vs consensus", -1)),
    ("Rev TTM growth scored organic (0)", lambda Q: Q["P2 Growth (20%)"][1].__setitem__("Rev TTM YoY 12.4%", 0)),
    ("Weighted value at r=12% (+12% -> 0)", lambda Q: Q["P3 Valuation (25%)"][1].__setitem__("Weighted value vs price +45%", 0)),
    ("All four of the above", None),
):
    Q = copy.deepcopy(P)
    if mod:
        mod(Q)
    else:
        Q["P1 Profitability & returns (25%)"][1]["FCF margin TTM 31.9%"] = 1
        Q["P2 Growth (20%)"][1]["Guidance vs consensus"] = -1
        Q["P2 Growth (20%)"][1]["Rev TTM YoY 12.4%"] = 0
        Q["P3 Valuation (25%)"][1]["Weighted value vs price +45%"] = 0
    t, n, _ = comp(Q)
    print("  sensitivity: %-45s composite %.1f" % (lab, t))

# Targets table (A, B per scenario from 2026-12-05-crm-val.py), annualized price-only return vs 182.88
PRICE = 182.88
T = {  # (A3, B3, A5, B5)
    "Bear": (96.48, 117.89, 81.74, 117.67),
    "Base": (251.49, 368.36, 289.27, 395.94),
    "Bull": (368.51, 516.12, 474.45, 561.46),
}
W = {"Bear": 0.25, "Base": 0.5, "Bull": 0.25}
print("\nTargets (avg of A and B) and annualized price-only return from 182.88")
wt3 = wt5 = 0
for k, (a3, b3, a5, b5) in T.items():
    t3, t5 = (a3 + b3) / 2, (a5 + b5) / 2
    wt3 += W[k] * t3
    wt5 += W[k] * t5
    print("  %s: yr3 %.1f (%.1f%%/yr) yr5 %.1f (%.1f%%/yr)" % (k, t3, 100 * ((t3 / PRICE) ** (1 / 3) - 1), t5, 100 * ((t5 / PRICE) ** (1 / 5) - 1)))
print("  Weighted: yr3 %.1f (%.1f%%/yr) yr5 %.1f (%.1f%%/yr)" % (wt3, 100 * ((wt3 / PRICE) ** (1 / 3) - 1), wt5, 100 * ((wt5 / PRICE) ** (1 / 5) - 1)))
# Method A only weighted
wa3 = sum(W[k] * T[k][0] for k in T); wa5 = sum(W[k] * T[k][2] for k in T)
print("  Method-A-only weighted: yr3 %.1f (%.1f%%/yr) yr5 %.1f (%.1f%%/yr)" % (wa3, 100 * ((wa3 / PRICE) ** (1 / 3) - 1), wa5, 100 * ((wa5 / PRICE) ** (1 / 5) - 1)))

# TTM GAAP P/E (sum of reported diluted EPS: Q4 FY26 2.07 + 9M FY27 9.15) -- includes strategic gains
eps_ttm = 2.07 + 9.15
print("\nTTM GAAP EPS (sum of reported) %.2f -> P/E %.1fx (includes pre-tax strategic-investment gains of ~$4.46B)" % (eps_ttm, PRICE / eps_ttm))
# liquidity
print("ADDV approx: 20-day avg volume 7.7M x $182.88 = $%.2fB" % (7.7e6 * 182.88 / 1e9))
