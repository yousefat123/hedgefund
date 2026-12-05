"""CRM reverse DCF + bear/base/bull scenario lab. Methods per frameworks/fa-valuation-methods.md.
Inputs: price 182.88 (2026-12-03 close; 2026-12-04 close unverified). Shares 807M diluted (mgmt Q4 FY27 guide; 10-Q cover 796M basic 2026-11-27).
FCF values are levered (after interest) -> equity DCF; no net-debt bridge. SBC treated as a cash-like cost in the 'after-SBC' series."""
from math import isclose

PRICE = 182.88
SH = 807.0
R = 0.09
TG = 0.03

# ---------- reverse DCF ----------
def dcf_ps(base_fcf_ps, g, n=10, r=R, tg=TG):
    pv, f = 0.0, base_fcf_ps
    for t in range(1, n + 1):
        f *= 1 + g
        pv += f / (1 + r) ** t
    tv = f * (1 + tg) / (r - tg)
    return pv + tv / (1 + r) ** n

def solve_g(base_fcf_ps, price=PRICE):
    lo, hi = -0.30, 0.60
    for _ in range(200):
        mid = (lo + hi) / 2
        if dcf_ps(base_fcf_ps, mid) > price:
            hi = mid
        else:
            lo = mid
    return mid

bases = {
    "TTM FCF as filed (14,443)": 14443,
    "FY26 FCF as filed (14,402)": 14402,
    "TTM FCF after SBC (14,443-3,836=10,607)": 10607,
    "FY26 FCF after SBC (14,402-3,509=10,893)": 10893,
    "TTM after SBC, pro-forma full-yr interest (-386 after-tax)": 10607 - 386,
}
print("REVERSE DCF  price %.2f, shares %.0fM, r=%.0f%%, tg=%.0f%%, 10y" % (PRICE, SH, 100 * R, 100 * TG))
rev_dcf = {}
for k, v in bases.items():
    ps = v / SH
    g = solve_g(ps)
    rev_dcf[k] = g
    print("  %-62s FCF/sh %.2f  implied 10y growth %.2f%%" % (k, ps, 100 * g))
# at 823M shares sensitivity
g823 = solve_g(14443 / 823, price=PRICE)
print("  sensitivity: TTM FCF as filed @823M shares -> implied %.2f%%" % (100 * g823))
# price sensitivity +/-10%
for p in (PRICE * 0.9, PRICE * 1.1):
    print("  price %.2f -> implied (TTM as filed) %.2f%% ; (TTM after SBC) %.2f%%" % (p, 100 * solve_g(14443 / SH, p), 100 * solve_g(10607 / SH, p)))
hist = dict(fcf_ps_cagr=0.3350, fcf_cagr=0.3164, rev_cagr=0.0982)
print("  history: FCF/sh CAGR FY23-26 %.1f%%, FCF CAGR %.1f%%, revenue CAGR %.1f%%" % (100 * hist["fcf_ps_cagr"], 100 * hist["fcf_cagr"], 100 * hist["rev_cagr"]))
print("  implied/hist FCF/sh (as filed) = %.2f ; vs rev CAGR = %.2f" % (rev_dcf["TTM FCF as filed (14,443)"] / hist["fcf_ps_cagr"], rev_dcf["TTM FCF as filed (14,443)"] / hist["rev_cagr"]))
print("  V3 test: implied > 1.5x hist AND > 20%%? -> %s" % ((rev_dcf["TTM FCF as filed (14,443)"] > 1.5 * hist["fcf_ps_cagr"]) and rev_dcf["TTM FCF as filed (14,443)"] > 0.20))

# ---------- scenario lab ----------
REV0 = 46325.0           # FY27E revenue = guidance midpoint ($46.25-46.40B), mgmt guidance 2026-12-02
FCF0_FILED = 14402 * 1.045   # FY27E FCF = FY26 FCF x (1+4.5%) = guidance midpoint of +4-5%
SBC0 = 0.09 * REV0       # guidance: SBC = 9.0% of revenue (GAAP->non-GAAP margin reconciliation)
M0 = (FCF0_FILED - SBC0) / REV0
print("\nFY27E base: revenue %.0f ; FCF as filed %.0f (%.1f%%) ; SBC %.0f ; FCF after SBC %.0f (%.2f%% margin)" % (
    REV0, FCF0_FILED, 100 * FCF0_FILED / REV0, SBC0, FCF0_FILED - SBC0, 100 * M0))

scen = {
    # Bear = AI seat-compression / de-rating: revenue growth halves then turns negative, margin mean-reverts to 18%,
    # exit multiple 8x (below today's ~13.6x), terminal growth 1% (DEVIATION from 3% default, flagged in report)
    "Bear": dict(w=0.25,
                 g=[0.03, 0.01, 0.0, -0.02, -0.03, -0.03, -0.02, 0.0, 0.0, 0.0],
                 m_end=0.18, m_ramp=5, mult=8.0, tg=0.01),
    "Base": dict(w=0.50,
                 g=[0.09, 0.085, 0.08, 0.075, 0.07, 0.065, 0.06, 0.055, 0.05, 0.045],
                 m_end=0.245, m_ramp=3, mult=14.0, tg=0.03),
    "Bull": dict(w=0.25,
                 g=[0.11, 0.11, 0.105, 0.10, 0.095, 0.09, 0.085, 0.08, 0.075, 0.07],
                 m_end=0.28, m_ramp=5, mult=18.0, tg=0.03),
}

def path(s):
    rev, out = REV0, []
    for i, g in enumerate(s["g"], start=1):
        rev *= 1 + g
        k = min(i, s["m_ramp"]) / s["m_ramp"]
        m = M0 + (s["m_end"] - M0) * k
        out.append((i, rev, m, rev * m))
    return out

res = {}
print("\nSCENARIOS (year 1 = FY28 ... year 3 = FY30, year 5 = FY32)")
for name, s in scen.items():
    p = path(s)
    fcfps = [x[3] / SH for x in p]
    # Method A: 3-year PV of FCF/share + year-3 exit (mult x FCF/sh), discounted
    def valA(n):
        pv = sum(fcfps[t - 1] / (1 + R) ** t for t in range(1, n + 1))
        tgt = fcfps[n - 1] * s["mult"]
        return pv + tgt / (1 + R) ** n, tgt
    A3, T3 = valA(3)
    A5, T5 = valA(5)
    # Method B: 10-yr DCF + Gordon TV
    pv = sum(fcfps[t - 1] / (1 + R) ** t for t in range(1, 11))
    tv = fcfps[9] * (1 + s["tg"]) / (R - s["tg"])
    B = pv + tv / (1 + R) ** 10
    # B-based year-3 / year-5 targets: remaining-DCF value at that horizon
    def dcf_at(n):
        pv_ = sum(fcfps[t - 1] / (1 + R) ** (t - n) for t in range(n + 1, 11))
        return pv_ + tv / (1 + R) ** (10 - n)
    B3, B5 = dcf_at(3), dcf_at(5)
    cum3, cum5 = sum(fcfps[:3]), sum(fcfps[:5])
    val_today = (A3 + B) / 2    # Method A (3y exit) and B averaged
    res[name] = dict(w=s["w"], A=A3, B=B, V=val_today, T3A=T3, T5A=T5, B3=B3, B5=B5, cum3=cum3, cum5=cum5, fcfps=fcfps, p=p, mult=s["mult"])
    print("\n%s  weight %.0f%%  exit multiple %.0fx FCF-after-SBC  | rev yr3 %.0f yr5 %.0f | margin yr3 %.1f%% yr5 %.1f%%" % (
        name, 100 * s["w"], s["mult"], p[2][1], p[4][1], 100 * p[2][2], 100 * p[4][2]))
    print("  FCF-after-SBC/sh: yr1 %.2f yr3 %.2f yr5 %.2f yr10 %.2f" % (fcfps[0], fcfps[2], fcfps[4], fcfps[9]))
    print("  Method A today-value (3y PV + exit) %.2f | Method B (10y DCF) %.2f | scenario value (avg A,B) %.2f" % (A3, B, val_today))
    print("  Targets yr3: A %.2f  B %.2f | yr5: A %.2f  B %.2f ; cumulative FCF/sh yr3 %.2f yr5 %.2f" % (T3, B3, T5, B5, cum3, cum5))
    for lab, tgt, n, cum in (("A yr3", T3, 3, cum3), ("A yr5", T5, 5, cum5), ("B yr3", B3, 3, cum3), ("B yr5", B5, 5, cum5)):
        pr = (tgt / PRICE) ** (1 / n) - 1
        tot = ((tgt + cum) / PRICE) ** (1 / n) - 1
        print("    %s target %.2f -> annual return price-only %.1f%% ; incl. cumulative FCF/sh (no reinvest) %.1f%%" % (lab, tgt, 100 * pr, 100 * tot))

W = sum(r["w"] * r["V"] for r in res.values())
bear, base, bull = res["Bear"]["V"], res["Base"]["V"], res["Bull"]["V"]
print("\nWEIGHTED VALUE %.2f vs price %.2f -> %+.1f%%" % (W, PRICE, 100 * (W / PRICE - 1)))
print("Bear %.2f (%+.1f%%) Base %.2f (%+.1f%%) Bull %.2f (%+.1f%%)" % (bear, 100 * (bear / PRICE - 1), base, 100 * (base / PRICE - 1), bull, 100 * (bull / PRICE - 1)))
asym = (bull - PRICE) / (PRICE - bear) if PRICE > bear else float("inf")
print("ASYMMETRY (bull-price)/(price-bear) = %.2f : 1" % asym)

# method-by-method weighted values
for m in ("A", "B"):
    wm = sum(r["w"] * r[m] for r in res.values())
    print("Weighted value, Method %s only: %.2f (%+.1f%%)  | bear %.2f base %.2f bull %.2f" % (m, wm, 100 * (wm / PRICE - 1), res["Bear"][m], res["Base"][m], res["Bull"][m]))

# ---------- sensitivities ----------
print("\nSENSITIVITIES")
for p_ in (PRICE * 0.95, PRICE * 1.05, 198.21):
    print("  price %.2f: weighted %+.1f%% ; asymmetry %.2f:1" % (p_, 100 * (W / p_ - 1), (bull - p_) / (p_ - bear)))
# shares 823M: scale per-share values by 807/823
sc = 807 / 823
print("  823M shares: weighted %.2f (%+.1f%%)" % (W * sc, 100 * (W * sc / PRICE - 1)))
# Base with multiple 12x / 16x
for mm in (12.0, 16.0, 20.0):
    b = res["Base"]
    A = sum(b["fcfps"][t - 1] / (1 + R) ** t for t in range(1, 4)) + b["fcfps"][2] * mm / (1 + R) ** 3
    V = (A + b["B"]) / 2
    Wm = 0.25 * bear + 0.5 * V + 0.25 * bull
    print("  base exit multiple %.0fx -> base value %.2f ; weighted %.2f (%+.1f%%)" % (mm, V, Wm, 100 * (Wm / PRICE - 1)))
# Bear probability 35%
for wb in (0.35, 0.40):
    wbase = 1 - wb - 0.15
    Wt = wb * bear + wbase * base + 0.15 * bull
    print("  weights bear %.0f / base %.0f / bull 15 -> %.2f (%+.1f%%)" % (100 * wb, 100 * wbase, Wt, 100 * (Wt / PRICE - 1)))
# add strategic investments (not credited) per share, after 21% tax drag on gains
si = 12226 * (1 - 0.21) / SH
print("  strategic investments not credited: 12,226 x 0.79 / 807 = %.2f /sh (%.1f%% of price)" % (si, 100 * si / PRICE))
print("  weighted incl. strategic investments (after-tax): %.2f (%+.1f%%)" % (W + si, 100 * ((W + si) / PRICE - 1)))
# Framework-default base multiple check: if base reverted to 27x fwd non-GAAP P/E ~ (non-GAAP EPS ex-gains unknown) -> NOT computed (5-yr median is null)
print("\nCurrent multiple: price / FY27E FCF-after-SBC per share = %.1fx ; TTM %.1fx" % (PRICE / ((FCF0_FILED - SBC0) / SH), PRICE / (10607 / SH)))

# ---------- discount-rate sensitivity (opinion: leverage 2.4x + AI uncertainty may justify >9%) ----------
print("\nDISCOUNT RATE SENSITIVITY (method A+B average, framework weights)")
def run(rr):
    out = {}
    for name, s in scen.items():
        p = path(s)
        f = [x[3] / SH for x in p]
        A = sum(f[t - 1] / (1 + rr) ** t for t in range(1, 4)) + f[2] * s["mult"] / (1 + rr) ** 3
        B = sum(f[t - 1] / (1 + rr) ** t for t in range(1, 11)) + f[9] * (1 + s["tg"]) / (rr - s["tg"]) / (1 + rr) ** 10
        out[name] = (A + B) / 2
    Wt = sum(scen[n]["w"] * out[n] for n in out)
    return out, Wt
for rr in (0.09, 0.10, 0.11, 0.12):
    o, Wt = run(rr)
    print("  r=%.0f%%: bear %.2f base %.2f bull %.2f weighted %.2f (%+.1f%%) asym %.2f:1" % (
        100 * rr, o["Bear"], o["Base"], o["Bull"], Wt, 100 * (Wt / PRICE - 1), (o["Bull"] - PRICE) / (PRICE - o["Bear"]) if PRICE > o["Bear"] else float('inf')))
