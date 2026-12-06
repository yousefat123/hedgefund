"""PYPL FA scoring 2026-12-06 per frameworks/fa-metric-spec.md v1. Inputs from 2026-12-06-pypl-fin.py / -val.py outputs."""
import statistics as st
PRICE = 57.51
# own history (aggregator StockAnalysis ratios page, FY-end points FY2021..FY2025; retrieved 2026-11-22) -- cross-check only
fwd_pe_hist = [38.82, 15.48, 11.37, 18.15, 10.42]
med = st.median(fwd_pe_hist)
fwd_adj = PRICE / 5.60; fwd_gaap = PRICE / 5.07
print("Fwd P/E (FY26 guided non-GAAP 5.60) %.2f vs 5y median(FY-end pts) %.2f -> %+.1f%% ; GAAP guided 5.07: %.2f -> %+.1f%%" % (
    fwd_adj, med, 100 * (fwd_adj / med - 1), fwd_gaap, 100 * (fwd_gaap / med - 1)))
print("  ex-FY2021 (4 pts) median %.2f -> %+.1f%%" % (st.median(fwd_pe_hist[1:]), 100 * (fwd_adj / st.median(fwd_pe_hist[1:]) - 1)))
for nm, hist, cur in (("EV/FCF", [44.59, 16.0, 15.62, 12.84, 10.07], 7.7), ("EV/Sales", [8.59, 2.97, 2.21, 2.73, 1.69], 1.42), ("P/E trailing", [53.15, 33.57, 15.59, 20.63, 10.44], 11.0)):
    print("%-12s own FY-end range %.2f-%.2f median %.2f ; now %.2f (%+.0f%% vs median)" % (nm, min(hist), max(hist), st.median(hist), cur, 100 * (cur / st.median(hist) - 1)))

def band(c): return "Buy" if c >= 65 else "Buy on weakness" if c >= 45 else "Watchlist" if c >= 30 else "Pass" if c >= 0 else "Avoid"
def pillar(xs):
    v = [x for x in xs if x is not None]; return 50 * sum(v) / len(v), len(xs) - len(v)
P = {}
P['P1'] = pillar([1, None, 0, 0, 1])      # ROIC 24.6%; trend NULL; TM% -0.49pt; op margin 17.0%; FCF margin 18.4%
P['P2'] = pillar([0, -1, 0, 1])           # rev CAGR 6.43; TTM yoy 4.36; FCF/sh CAGR 9.23; guidance raised
P['P3'] = pillar([2, 2, 2, 2, 2])         # fwd PE -33%; EV/FCF 7.7x; FCF yld 12.9%; implied -5.4% < half hist; weighted +63%
P['P4'] = pillar([1, 1, 2, 0])            # ND/EBITDA 0.02x (ex-strategic cash); cov 11.5x; OCF/NI 1.37; off-BS 9.5%
P['P5'] = pillar([2, 1, 1, -1, 1])        # shares -5.8%/yr; SBC 2.85%; top cust <10%; moat eroding; governance minor
W = dict(P1=.25, P2=.20, P3=.25, P4=.15, P5=.15)
def comp(P): return sum(W[k] * P[k][0] for k in W)
c = comp(P)
print("\nPillars:", {k: (round(v[0], 1), "nulls %d" % v[1]) for k, v in P.items()})
print("Composite %.2f -> %d  band %s ; total nulls %d" % (c, round(c), band(round(c)), sum(v[1] for v in P.values())))
# sensitivities
def alt(label, **chg):
    Q = dict(P); Q.update(chg); cc = comp(Q); print("  %-62s composite %.2f -> %d %s" % (label, cc, round(cc), band(round(cc))))
print("Sensitivities:")
alt("fwd P/E on GAAP guided EPS (+1 instead of +2)", P3=pillar([1, 2, 2, 2, 2]))
alt("net cash incl. strategic investments (ND/EBITDA +2)", P4=pillar([2, 1, 2, 0]))
alt("ROIC with all cash netted (27%: +2)", P1=pillar([2, None, 0, 0, 1]))
alt("moat 'moderate' (0) instead of eroding", P5=pillar([2, 1, 1, 0, 1]))
alt("valuation on Method-A-only weighted (+28%: +1)", P3=pillar([2, 2, 2, 2, 1]))
alt("FCF margin/after-SBC identical scoring (check)", P1=pillar([1, None, 0, 0, 1]))
alt("worst combo: GAAP PE + A-only + moat eroding + off-BS 0", P3=pillar([1, 2, 2, 2, 1]))
alt("best combo: net cash, ROIC 27%, moat moderate", P1=pillar([2, None, 0, 0, 1]), P4=pillar([2, 1, 2, 0]), P5=pillar([2, 1, 1, 0, 1]))
