"""MSFT FA composite per fa-metric-spec v1. None = null (excluded from pillar average, counted for V6). SBC treated as a cost (after-SBC FCF) in scoring and valuation."""
def pillar(xs):
    v = [x for x in xs if x is not None]; return 50 * sum(v) / len(v), len(xs) - len(v)
W = dict(P1=.25, P2=.20, P3=.25, P4=.15, P5=.15)
def comp(S):
    out = {}; nulls = 0
    for k, xs in S.items():
        s, n = pillar(xs); out[k] = s; nulls += n
    c = sum(W[k] * out[k] for k in W)
    return out, c, nulls
def band(c): return "Buy" if c >= 65 else "Buy on weakness" if c >= 45 else "Watchlist" if c >= 30 else "Pass" if c >= 0 else "Avoid"
PRIMARY = dict(
 P1=[2, None, -1, 2, 0],      # ROIC 29.0% (+2) | trend null | GM TTM 67.66 vs 68.84 avg = -1.19 pts (-1) | OM 47.1% (+2) | FCF margin after SBC 13.7% (0) [pre-SBC 17.3% = +1]
 P2=[1, 1, -2, 2],            # rev CAGR FY24-26 16.4% (+1) | rev growth 17.8% FY26 / 18.8% Q1 (+1) | FCF/sh CAGR -4.8% (pre-SBC), -7.1% after SBC (-2) | guide Q2 rev 96.0-97.1 vs cons 95.6, Azure 49-50% vs 45.1% (+2)
 P3=[None, -2, -1, -2, -1],   # fwd PE vs 5y median null | EV/FCF after SBC 72.8x (-2) [pre-SBC 57.6x -2] | FCF yield after SBC 1.39% (-1) [1.76% -1] | rev-DCF implied 21.9% vs hist FCF/sh -4.8% (> 1.5x) (-2) | weighted -18.8% (-1)
 P4=[1, 2, 2, -1],            # ND/EBIT 0.26x incl. finance leases (+1; net cash ex leases) | coverage 50.6x (+2) | OCF/NI 1.35 (+2) | off-BS 11.7% mcap (-1)
 P5=[0, 1, 0, 1, -2],         # share count -0.1%/yr (0) | SBC 3.6% (+1) | top customer OpenAI 10.8% of Q1 rev (0) | moat strong (+1) | governance literal probe (-2)
)
o, c, n = comp(PRIMARY); print("PRIMARY pillars", {k: round(v, 1) for k, v in o.items()}, "composite %.2f -> %d band %s ; nulls %d" % (c, round(c), band(c), n))
alts = {
 "governance minor (+1)": dict(PRIMARY, P5=[0, 1, 0, 1, 1]),
 "FCF margin pre-SBC (+1)": dict(PRIMARY, P1=[2, None, -1, 2, 1]),
 "fwd PE vs 5y median scored +1 (aggregator trailing 24x vs median 33x; NOT verified, not used)": dict(PRIMARY, P3=[1, -2, -1, -2, -1]),
 "reverse-DCF vs revenue CAGR history (-1)": dict(PRIMARY, P3=[None, -2, -1, -1, -1]),
 "ALL favourable readings combined": dict(PRIMARY, P5=[0, 1, 0, 1, 1], P1=[2, None, -1, 2, 1], P3=[1, -2, -1, -1, -1]),
}
for k, S in alts.items():
    o2, c2, n2 = comp(S); print(" ALT %-92s composite %.1f -> %d %s nulls %d" % (k, c2, round(c2), band(c2), n2))
# vetoes
print("\nVETO checks")
impl_ttm_sbc, impl_fy_sbc, impl_ttm_pre = 21.9, 20.0, 18.7
hist = -4.8
print("V3 literal: implied 21.9%% (TTM FCF after SBC) > 1.5 x hist (%.1f%% -> %.1f%%) and > 20%% -> FIRED. Pre-SBC base 18.7%% < 20%% -> not. FY26 after-SBC base 20.0%% -> borderline (rounded; see calc). Rev-CAGR sub (16.4%% x1.5 = 24.5%%): 21.9 < 24.5 -> not." % (hist, 1.5 * hist))
nulls = 2
print("V6: nulls =", nulls, "(<3) ; audit/ICFR verified (Deloitte 2026-07-29 unqualified); latest quarterly CF verified (Q1 FY27 10-Q); 3-yr IS verified -> not fired")
print("V7: 3-yr OCF/NI 1.352 -> not fired")
print("V2: ND/EBIT 0.26x (net cash ex leases), coverage 50.6x; debt due FY27 remainder 4.4B vs cash+STI 64.5B -> not fired")
print("V4: share count -0.1%/yr -> not fired. V5: gates pass; TTM FCF +59,957 and NI positive so pre-profit rule N/A -> not fired. V8: N/A (profitable).")
