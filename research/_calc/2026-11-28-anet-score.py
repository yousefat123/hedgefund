"""ANET FA composite per frameworks/fa-metric-spec.md v1. Sub-metric scores in -2..+2; pillar = avg(non-null) x 50."""


def pillar(xs):
    xs = [x for x in xs if x is not None]
    return 50 * sum(xs) / len(xs), len(xs)


def comp(p1, p2, p3, p4, p5):
    return 0.25 * p1 + 0.20 * p2 + 0.25 * p3 + 0.15 * p4 + 0.15 * p5


def band(c):
    c = round(c)
    return "Buy" if c >= 65 else "Buy on weakness" if c >= 45 else "Watchlist" if c >= 30 else "Pass" if c >= 0 else "Avoid"


# P1: ROIC 25.8% (+2), ROIC trend 26.9->25.8 (0), GM vs 3y avg -0.5pt (0), op margin 43.8% (+2), FCF margin 42.2% (+2)
P1 = [2, 0, 0, 2, 2]
# P2: rev CAGR FY22-25 27.1% (+2), TTM growth 40.7% (+2), FCF/sh CAGR (+2), guidance raised & above (+2)
P2 = [2, 2, 2, 2]
# P3: fwd P/E vs 5y median NULL, EV/FCF 41.7x (-1), FCF yield 2.25% (-1), reverse DCF 16.8% vs revenue CAGR 27.1% (+1), weighted -12.7% (-1)
P3 = [None, -1, -1, 1, -1]
# P4: net cash (+2), no debt (+2), OCF/NI 1.197 (+1), commitments/mcap 5.1% (0)
P4 = [2, 2, 1, 0]
# P5: share count +0.28%/yr (0), SBC 4.3% (+1), top customer 26% (-1), moat (+1), governance minor (+1)
P5 = [0, 1, -1, 1, 1]
ps = [pillar(x) for x in (P1, P2, P3, P4, P5)]
for n, (v, k) in zip(("P1", "P2", "P3", "P4", "P5"), ps):
    print(n, "%.1f (n=%d)" % (v, k))
vals = [v for v, _ in ps]
c = comp(*vals)
print("COMPOSITE %.2f -> %d  band %s" % (c, round(c), band(c)))
# robustness: flip each judgment-call sub-metric to its most favourable neighbour
alt = {
    "reverse DCF +2 (vs FCF/sh history)": (P1, P2, [None, -1, -1, 2, -1], P4, P5),
    "guidance 0": (P1, [2, 2, 2, 0], P3, P4, P5),
    "ROIC +1 (borderline 25.8)": ([1, 0, 0, 2, 2], P2, P3, P4, P5),
    "rev CAGR FY23-25 24.0% (+1)": (P1, [1, 2, 2, 2], P3, P4, P5),
    "governance +2 and moat +2": (P1, P2, P3, P4, [0, 1, -1, 2, 2]),
    "all favourable at once (RDCF +2, gov/moat +2, OCF/NI +2)": (P1, P2, [None, -1, -1, 2, -1], [2, 2, 2, 0], [0, 1, -1, 2, 2]),
    "all adverse at once (guid 0, ROIC +1, RDCF 0, scen -1, moat 0, gov 0)": ([1, 0, 0, 2, 2], [2, 2, 2, 0], [None, -1, -1, 0, -1], P4, [0, 1, -1, 0, 0]),
}
for k, v in alt.items():
    pv = [pillar(x)[0] for x in v]
    cc = comp(*pv)
    print("%-72s %.1f -> %d %s" % (k, cc, round(cc), band(cc)))
