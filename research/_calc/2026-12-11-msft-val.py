"""MSFT valuation: reverse DCF + scenarios. $M unless noted. 9% discount, 3% terminal, 10y. Price = close 2026-12-09 457.89."""
from scipy.optimize import brentq
P = 457.89; SH = 7446.0; R = .09; TG = .03
NETADJ = 64509 - 35481 - 70973 + 37808   # cash&STI - debt - finance leases + equity investments (carrying) = -4,137 (Sep-26 10-Q)
print("Net adjustment (cash - debt - finance leases + equity inv at carrying)", NETADJ)
def dcf(f0, g, n=10):
    v = 0; f = f0
    for t in range(1, n + 1):
        f *= 1 + g; v += f / (1 + R) ** t
    return v + f * (1 + TG) / (R - TG) / (1 + R) ** n
tgt = P * SH - NETADJ
print("target EV %.0f" % tgt)
bases = {"NORMALIZED (FY24-26 avg FCF margin 25.3% less SBC 3.6% on TTM rev 346,445; NOT guided, capex intensity assumed to revert)": 0.2166*346445, "TTM FCF pre-SBC 59,957": 59957, "TTM FCF after SBC 47,401": 47401, "FY26 FCF after SBC 54,582": 54582, "FY26 FCF pre-SBC 66,987": 66987, "FY24 FCF after SBC 63,337 (pre-ramp)": 63337}
imp = {}
for k, f0 in bases.items():
    imp[k] = brentq(lambda g: dcf(f0, g) - tgt, -.5, 2)
    print("implied 10y FCF growth, base %-40s = %.1f%%" % (k, 100 * imp[k]))
print("History: FCF/share CAGR FY24-26 -4.8%% (pre-SBC); revenue CAGR 16.35%%; 1.5x rev CAGR = %.1f%%" % (1.5 * 16.35))
# price-implied if FCF margin normalizes: what FY36 FCF/ margin needed? Reverse on revenue path (base revenue) : required steady FCF margin
# ---- scenarios
REV0 = 331839.0   # FY26
def run(g, om, fm, sbcp=.037, ni_om=.82, shr=-.003):
    rev = []; r = REV0
    for x in g: r *= 1 + x / 100; rev.append(r)
    fcf_s = [rev[i] * (fm[i] - sbcp * 100) / 100 for i in range(10)]     # FCF after SBC
    oi = [rev[i] * om[i] / 100 for i in range(10)]
    shares = [7446 * (1 + shr) ** (i + .5) for i in range(10)]
    eps = [oi[i] * ni_om / shares[i] for i in range(10)]
    return rev, fcf_s, eps
def ext(lst, n=10):  # pad by holding the last value
    return lst + [lst[-1]] * (n - len(lst))
S = {
 "bear": dict(w=.25, mult=18, g=[17, 10, 7, 6, 5, 5, 4, 4, 3.5, 3], om=ext([45.5, 43, 40, 38]), fm=ext([12, 12, 15, 17, 19, 20])),
 "base": dict(w=.50, mult=23, g=[19.4, 16, 14, 12, 11, 10, 9, 8, 7, 6], om=ext([46, 45.5, 45]), fm=ext([14, 16, 20, 23, 25, 26])),
 "bull": dict(w=.25, mult=25, g=[20, 19, 17, 15, 13, 11, 10, 9, 8, 7], om=ext([46.5, 47]), fm=ext([15, 19, 24, 27, 29, 30])),
}
res = {}
for n, s in S.items():
    rev, fcf, eps = run(s["g"], s["om"], s["fm"])
    pv = sum(fcf[i] / (1 + R) ** (i + 1) for i in range(10)); tv = fcf[9] * (1 + TG) / (R - TG) / (1 + R) ** 10
    B0 = (pv + tv + NETADJ) / SH
    A3 = s["mult"] * eps[2]; A5 = s["mult"] * eps[4]            # FY29 / FY31 EPS
    A_now = A3 / (1 + R) ** 3
    B3 = B0 * (1 + R) ** 3; B5 = B0 * (1 + R) ** 5
    now = (A_now + B0) / 2; y3 = (A3 + B3) / 2; y5 = (A5 + B5) / 2
    res[n] = dict(A3=A3, A5=A5, A_now=A_now, B0=B0, B3=B3, B5=B5, now=now, y3=y3, y5=y5, eps=eps, rev=rev, fcf=fcf, tvshare=tv / (pv + tv))
    print("\n%s: rev FY27 %.0f FY29 %.0f FY31 %.0f FY36 %.0f | FCFaSBC FY27 %.0f FY29 %.0f FY31 %.0f FY36 %.0f | EPS FY27 %.2f FY29 %.2f FY31 %.2f" % (n, rev[0], rev[2], rev[4], rev[9], fcf[0], fcf[2], fcf[4], fcf[9], eps[0], eps[2], eps[4]))
    print("   A(exit %dx): y3 %.0f y5 %.0f, today(disc) %.0f | B DCF today %.0f (TV share %.0f%%), y3 %.0f y5 %.0f | scenario today %.0f y3 %.0f y5 %.0f" % (s["mult"], A3, A5, A_now, B0, 100 * tv / (pv + tv), B3, B5, now, y3, y5))
wv = sum(S[n]["w"] * res[n]["now"] for n in S); w3 = sum(S[n]["w"] * res[n]["y3"] for n in S); w5 = sum(S[n]["w"] * res[n]["y5"] for n in S)
asym = (res["bull"]["now"] - P) / (P - res["bear"]["now"])
print("\nWEIGHTED today %.1f (%+.1f%% vs %.2f) ; y3 %.0f (IRR %.1f%%) ; y5 %.0f (IRR %.1f%%) ; asym %.2f:1" % (wv, 100 * (wv / P - 1), P, w3, 100 * ((w3 / P) ** (1 / 3) - 1), w5, 100 * ((w5 / P) ** .2 - 1), asym))
for n in S:
    r = res[n]
    print("%s: today %.0f (%+.0f%%) | y3 %.0f (%.1f%%/yr) | y5 %.0f (%.1f%%/yr) | A_now %.0f B0 %.0f" % (n, r["now"], 100 * (r["now"] / P - 1), r["y3"], 100 * ((r["y3"] / P) ** (1 / 3) - 1), r["y5"], 100 * ((r["y5"] / P) ** .2 - 1), r["A_now"], r["B0"]))
print("Bear below price?", res["bear"]["now"] < P, "| bear y3", round(res["bear"]["y3"]), "y5", round(res["bear"]["y5"]))
# method-only weighted
wA = sum(S[n]["w"] * res[n]["A_now"] for n in S); wB = sum(S[n]["w"] * res[n]["B0"] for n in S)
print("Weighted A-only %.0f (%+.0f%%) ; B-only %.0f (%+.0f%%)" % (wA, 100 * (wA / P - 1), wB, 100 * (wB / P - 1)))
# sensitivities
print("\nSensitivities (weighted today):")
def weighted(mod):
    tot = 0; out = {}
    for n, s in S.items():
        s2 = mod(n, dict(s)); rev, fcf, eps = run(s2["g"], s2["om"], s2["fm"])
        pv = sum(fcf[i] / (1 + R) ** (i + 1) for i in range(10)); tv = fcf[9] * (1 + TG) / (R - TG) / (1 + R) ** 10
        B0 = (pv + tv + NETADJ) / SH; A_now = s2["mult"] * eps[2] / (1 + R) ** 3
        out[n] = (A_now + B0) / 2; tot += s["w"] * out[n]
    return tot, out
t, o = weighted(lambda n, s: dict(s, fm=[x - 4 for x in s["fm"]]))
print(" FCF margin -4 pts all years (finance-lease additions ~8%% of Q1 revenue not in FCF; partial): %.0f (%+.0f%%) | bear %.0f bull %.0f" % (t, 100 * (t / P - 1), o["bear"], o["bull"]))
t, o = weighted(lambda n, s: dict(s, mult=s["mult"] + 3)); print(" exit P/E +3x: %.0f (%+.0f%%)" % (t, 100 * (t / P - 1)))
t, o = weighted(lambda n, s: dict(s, mult=s["mult"] - 3)); print(" exit P/E -3x: %.0f (%+.0f%%)" % (t, 100 * (t / P - 1)))
R_save = R
for r_ in (.08, .10):
    R = r_
    t, o = weighted(lambda n, s: s); print(" discount %.0f%%: %.0f (%+.0f%%)" % (100 * r_, t, 100 * (t / P - 1)))
R = R_save
# base DCF only on FY26 FCF-after-SBC base vs price: what prob-weighted bear/base/bull weights give value = price? 
for wb, wm, wu in ((.25, .5, .25), (.35, .45, .20), (.20, .50, .30)):
    v = wb * res["bear"]["now"] + wm * res["base"]["now"] + wu * res["bull"]["now"]; print(" weights %.2f/%.2f/%.2f -> %.0f (%+.0f%%)" % (wb, wm, wu, v, 100 * (v / P - 1)))
# asymmetry on tax-adjusted HOLD vs sell: expected return base vs tax drag
import json; json.dump({n: {k: v for k, v in r.items() if isinstance(v, float)} for n, r in res.items()}, open("/tmp/claude-0/-home-claude-hedgefund/8e489b38-9b98-540b-a5ca-244eb3a83d27/scratchpad/msft_val.json", "w"))
# P&L
sh_h = 12; cost = 398.23
val = sh_h * P; basis = sh_h * cost; gain = val - basis; tax = .25 * gain
print("\nP&L: value %.2f basis %.2f gain %.2f (%.1f%%) ; 25%% tax %.2f ; net proceeds if sold %.2f" % (val, basis, gain, 100 * gain / basis, tax, val - tax))
print("Tax drag = %.2f%% of position value; a replacement must beat MSFT by %.2f%% (tax/net proceeds) just to break even" % (100 * tax / val, 100 * tax / (val - tax)))
print("Re-buy MSFT break-even price after selling: %.2f (%.1f%% below)" % (P * (val - tax) / val, 100 * tax / val))
print("Price at which gain = 0: %.2f (%.1f%% below price) ; vs last local 11-25 489.93: P&L then %.1f%%" % (cost, 100 * (1 - cost / P), 100 * (489.93 / cost - 1)))
print("Note: Israeli tax is on real (ILS/CPI-indexed) gain; USD/ILS and fees unknown -> USD figure is an approximation.")

# V3 clearing price and pass price
fclear=(dcf(47401,.20)+NETADJ)/SH
bear,bull=res["bear"]["now"],res["bull"]["now"]
print("\nPrice at which TTM after-SBC reverse DCF implied growth = 20.0%%: %.1f (%.1f%% below)"%(fclear,100*(1-fclear/P)))
print("Pass price asym>=2: %.1f ; weighted>=+15%%: %.1f"%((bull+2*bear)/3, wv/1.15))
print("norm base check", 0.2166*346445)
