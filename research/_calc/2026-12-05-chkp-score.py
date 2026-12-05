"""CHKP FA score per frameworks/fa-metric-spec.md v1. Inputs from 2026-12-05-chkp-fin.py / -val.py. None = null."""
def pillar(scores):
    v = [s for s in scores.values() if s is not None]
    return 50 * sum(v) / len(v), len(scores) - len(v)
def comp(P):
    return .25 * P["P1"] + .20 * P["P2"] + .25 * P["P3"] + .15 * P["P4"] + .15 * P["P5"]
def band(c):
    c = round(c)
    return "Buy" if c >= 65 else "Buy on weakness" if c >= 45 else "Watchlist" if c >= 30 else "Pass" if c >= 0 else "Avoid"

S = {
 "P1": {"ROIC TTM 14.4% (NOPAT/(equity+convert), gross)": 0, "ROIC trend FY23 27.1% -> TTM 14.4% = -12.7 pts": -2,
        "GM TTM 85.73% vs FY23-25 avg 87.52% = -1.79 pts": -1, "Op margin TTM 28.3%": 1, "FCF margin TTM 40.9%": 2},
 "P2": {"Rev CAGR FY22-25 5.37%": 0, "Rev TTM YoY +2.70%": -1, "FCF/sh CAGR FY22-25 7.79%": 0, "Guidance: FY26 rev cut 3x (2.83-2.95 -> 2.77-2.85 -> 2.732-2.782)": -1},
 "P3": {"Fwd P/E vs own 5-yr median": None, "EV/unlevered FCF 16.5x (EV/reported FCF 14.6x -> +2)": 1, "FCF yield 6.08%": 2,
        "Reverse DCF implied 2.45% vs FCF/sh hist 7.79% (<1/2)": 2, "Weighted scenario -1.7% vs price": 0},
 "P4": {"Net cash (4,123 cash vs 2,000 convert)": 2, "Interest coverage (0% coupon; ~$5.6M/yr non-cash accretion)": 2,
        "OCF/NI 3-yr cum 1.199": 1, "Off-B/S commitments (leases <= ROU 209 / mcap 18.5B = 1.1%)": 2},
 "P5": {"Share count FY22-25 diluted wtd CAGR -4.54%": 2, "SBC % rev 8.23%": 0, "Top customer concentration (top-3 distributors 39%; top-1 not extracted)": None,
        "Moat evidence": 0, "Governance (unqualified, ICFR effective; FPI exemptions, concentrated holders)": 1},
}
P, nulls = {}, 0
for k, d in S.items():
    P[k], n = pillar(d); nulls += n
    print(k, "%.1f" % P[k], "(nulls %d)" % n)
c = comp(P)
print("COMPOSITE %.2f -> %d  band %s ; nulls total %d (V6 fires at >=3)" % (c, round(c), band(c), nulls))

print("\nSensitivities")
import copy
def variant(label, edits):
    S2 = copy.deepcopy(S)
    for (pil, key), val in edits.items(): S2[pil][key] = val
    P2 = {k: pillar(d)[0] for k, d in S2.items()}
    c2 = comp(P2); print("%-80s composite %.1f -> %d %s" % (label, c2, round(c2), band(c2)))
variant("ROIC on equity-only capital (25.1%, trend -1.9): +2 / 0",
        {("P1", "ROIC TTM 14.4% (NOPAT/(equity+convert), gross)"): 2, ("P1", "ROIC trend FY23 27.1% -> TTM 14.4% = -12.7 pts"): 0})
variant("EV/reported FCF 14.6x (+2) instead of unlevered", {("P3", "EV/unlevered FCF 16.5x (EV/reported FCF 14.6x -> +2)"): 2})
variant("Reverse DCF vs AGGREGATE FCF CAGR 2.9% (~history): 0", {("P3", "Reverse DCF implied 2.45% vs FCF/sh hist 7.79% (<1/2)"): 0})
variant("Moat = eroding (-1)", {("P5", "Moat evidence"): -1})
variant("Moat strong (+1)", {("P5", "Moat evidence"): 1})
variant("Weighted value 15/50/35 weights (+4.0% -> 0)", {})
variant("Price 162.77 (12-02): weighted +9.7% -> 0 ; EV/FCF 14.5x unlev +2 ; FCF yld 6.79 +2", {("P3", "EV/unlevered FCF 16.5x (EV/reported FCF 14.6x -> +2)"): 2})
variant("Reverse-DCF 0 AND moat eroding AND ROIC as built", {("P3", "Reverse DCF implied 2.45% vs FCF/sh hist 7.79% (<1/2)"): 0, ("P5", "Moat evidence"): -1})
