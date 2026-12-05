"""CHKP valuation 2026-12-05. Price 181.75 = Nasdaq close 2026-12-04 (QuiverQuant, retrieved 2026-12-05). Scenario assumptions = OPINION."""
PRICE, SH = 181.75, 101.9          # SH = Q3'26 weighted diluted (M); period-end count not disclosed in the 6-K
R, TG = 0.09, 0.03
NC = 4122.9 - 2000.0               # cash+securities+ST deposits (2026-09-30) less convert principal
TAX = 0.15
FCF_TTM = 1126.5                   # CFO(20-F-basis Q4) - capex
INT_AT = 153.3 * (1 - TAX)         # TTM net financial income after tax (strip: cash valued separately)
UNL = FCF_TTM - INT_AT             # 996.2
REV0 = 2756.7
SBC_PCT = 0.0823
MCAP = PRICE * SH; EV = MCAP - NC
print("mcap %.0f EV %.0f unlevered FCF base %.1f (%.1f%% of rev)" % (MCAP, EV, UNL, 100 * UNL / REV0))

def dcf_const(f0, g, n=10, r=R, tg=TG):
    pv, f = 0.0, f0
    for t in range(1, n + 1):
        f *= (1 + g); pv += f / (1 + r) ** t
    return pv + f * (1 + tg) / (r - tg) / (1 + r) ** n
def solve(f0, target, r=R):
    lo, hi = -0.5, 1.5
    for _ in range(200):
        m = (lo + hi) / 2
        if dcf_const(f0, m, r=r) < target: lo = m
        else: hi = m
    return m

print("\n--- Reverse DCF (constant 10-yr FCF growth to match price; 3% terminal) ---")
bases = {
 "Unlevered TTM FCF 996.2 -> EV 16,397 (primary)": (UNL, EV),
 "Unlevered FCF-SBC (996.2-226.9=769.3) -> EV": (UNL - 226.9, EV),
 "Equity view: total FCF 1126.5 vs mcap 18,520 (no cash added)": (FCF_TTM, MCAP),
 "FY2025 FCF 1172.8 less AT interest FY25 (114.0*.85=96.9) = 1075.9 -> EV": (1172.8 - 114.0 * .85, EV),
}
for k, (f, tgt) in bases.items():
    print("%-66s 9%%: %5.2f%%   10%%: %5.2f%%" % (k, 100 * solve(f, tgt), 100 * solve(f, tgt, 0.10)))
print("History: FCF/share CAGR FY22-25 7.79%% ; revenue CAGR 5.37%% ; TTM rev +2.70%%. Half of FCF/sh hist = %.2f%% ; 1.5x = %.2f%%" % (7.79 / 2, 7.79 * 1.5))
for p in (162.77, 141.50, 130.35):
    e = p * SH - NC
    print("  at price %.2f implied g (primary base) %.2f%%" % (p, 100 * solve(UNL, e)))

# ---------------- Scenarios ----------------
SCEN = {
 "Bear": dict(g=[0.00, 0.01, 0.02, 0.02, 0.02], g10=0.025, m=[.345, .335, .325, .32, .32], mt=.32, mult=10.0, w=.25, shrink=.04),
 "Base": dict(g=[0.035, 0.045, 0.05, 0.05, 0.05], g10=0.04, m=[.36, .36, .36, .36, .36], mt=.36, mult=15.0, w=.50, shrink=.04),
 "Bull": dict(g=[0.05, 0.07, 0.08, 0.08, 0.08], g10=0.05, m=[.365, .37, .38, .39, .40], mt=.40, mult=17.0, w=.25, shrink=.04),
}
def build(p, r=R, sbc=False, nc=NC):
    growth = list(p["g"]); nf = 10 - len(growth)
    for i in range(1, nf + 1): growth.append(p["g"][-1] + (p["g10"] - p["g"][-1]) * i / nf)
    marg = list(p["m"]) + [p["mt"]] * (10 - len(p["m"]))
    rev, cur = [], REV0
    for g in growth: cur *= (1 + g); rev.append(cur)
    fcf = [rev[i] * (marg[i] - (SBC_PCT if sbc else 0)) for i in range(10)]
    def ev_at(i):  # EV at end of year index i (0-based; i=-1 -> today): PV of flows i+1..9 + TV
        s = sum(fcf[k] / (1 + r) ** (k - i) for k in range(i + 1, 10))
        return s + fcf[9] * (1 + TG) / (r - TG) / (1 + r) ** (9 - i + 1)
    B0 = (ev_at(-1) + nc) / SH
    out = dict(rev=rev, fcf=fcf, B0=B0, res={})
    for N in (3, 5):
        i = N - 1
        shN = SH * (1 - p["shrink"]) ** N
        A = (fcf[i] * p["mult"] + nc) / shN
        Bn = (ev_at(i) + nc) / shN
        out["res"][N] = dict(A=A, B=Bn, avg=(A + Bn) / 2, sh=shN,
                             ret_A=100 * ((A / PRICE) ** (1 / N) - 1), ret_B=100 * ((Bn / PRICE) ** (1 / N) - 1),
                             ret=100 * (((A + Bn) / 2 / PRICE) ** (1 / N) - 1))
    out["A0"] = out["res"][3]["A"] / (1 + r) ** 3
    return out

def run(label, scen=SCEN, r=R, sbc=False, price=PRICE, w=None, verbose=True, nc=NC):
    rows, vals = {}, {}
    for k, p in scen.items():
        o = build(p, r, sbc, nc); v = (o["A0"] + o["B0"]) / 2; rows[k] = o; vals[k] = v
    wts = w or {k: scen[k]["w"] for k in scen}
    wv = sum(wts[k] * vals[k] for k in vals)
    asym = (vals["Bull"] - price) / (price - vals["Bear"]) if price > vals["Bear"] else float("inf")
    if verbose:
        print("\n=== %s (price %.2f) ===" % (label, price))
        for k, o in rows.items():
            print("%s: rev Y1/Y3/Y5 %.0f/%.0f/%.0f  FCF Y1/Y3/Y5/Y10 %.0f/%.0f/%.0f/%.0f | A0 %.1f B0 %.1f -> value %.1f (%+.1f%%)" % (
                k, o["rev"][0], o["rev"][2], o["rev"][4], o["fcf"][0], o["fcf"][2], o["fcf"][4], o["fcf"][9], o["A0"], o["B0"], vals[k], 100 * (vals[k] / price - 1)))
            for N in (3, 5):
                x = o["res"][N]
                print("    yr%d: A %.1f (%+.1f%%/yr)  B %.1f (%+.1f%%/yr)  avg %.1f (%+.1f%%/yr)  shares %.1fM" % (N, x["A"], x["ret_A"], x["B"], x["ret_B"], x["avg"], x["ret"], x["sh"]))
        print("WEIGHTED %.1f vs %.2f = %+.1f%% ; asymmetry %.2f:1" % (wv, price, 100 * (wv / price - 1), asym))
        # weighted 3/5-yr targets
        for N in (3, 5):
            wt = sum(wts[k] * rows[k]["res"][N]["avg"] for k in rows)
            print("  weighted yr%d target %.1f (%+.1f%%/yr)" % (N, wt, 100 * ((wt / price) ** (1 / N) - 1)))
    return wv, asym, vals

wv, asym, vals = run("AS BUILT")
print("\nPrice at which weighted >= +15%% ; and asymmetry >= 2:1, scenario set unchanged:")
import math
def thresh(fn):
    lo, hi = 50, 400
    for _ in range(100):
        m = (lo + hi) / 2
        if fn(m): hi = m
        else: lo = m
    return hi
w_ = {k: SCEN[k]["w"] for k in SCEN}
print("  weighted +15%%: price <= %.1f" % (sum(w_[k] * vals[k] for k in vals) / 1.15))
# asym: (bull - P) >= 2(P - bear)  -> P <= (bull+2 bear)/3
print("  2:1 asymmetry: price <= %.1f" % ((vals["Bull"] + 2 * vals["Bear"]) / 3))

print("\n--- Sensitivities ---")
run("Price 162.77 (2026-12-02 close, pre-sector-pop)", price=162.77)
run("Discount rate 10%", r=0.10)
run("SBC-burdened FCF (subtract 8.23% of rev)", sbc=True)
run("Weights 35/50/15 (bear-heavy)", w={"Bear": .35, "Base": .50, "Bull": .15})
run("Weights 15/50/35 (bull-heavy)", w={"Bear": .15, "Base": .50, "Bull": .35})
alt = {k: dict(v) for k, v in SCEN.items()}
alt["Bear"]["mult"] = 12.0; alt["Base"]["mult"] = 17.0; alt["Bull"]["mult"] = 19.0
run("Higher exit multiples 12/17/19x", scen=alt)
alt2 = {k: dict(v) for k, v in SCEN.items()}
alt2["Base"]["g"] = [0.035, 0.06, 0.06, 0.06, 0.06]; alt2["Base"]["g10"] = 0.05
run("Base growth lifted to ~6% (consensus-ish)", scen=alt2)
run("Net cash incl. convert at fair claim excluded (NC = cash only 4122.9)", nc=4122.9)
