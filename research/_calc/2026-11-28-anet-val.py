"""ANET reverse DCF + bear/base/bull. $M unless noted. Price = 2026-11-27 close (data/prices/ANET.csv), 174.73.
Net cash 14,359.0 = cash 2,288.1 + marketable securities 12,070.9 at 2026-09-30 (no debt). Diluted shares 1,278.2M (Q3 FY26 weighted).
FCF in the scenarios is OPERATING FCF (excludes after-tax interest/other income on the cash pile, which is added separately as net cash).
"""
import csv

PX, SH, CASH = 174.73, 1278.2, 14359.0
MC = PX * SH
EV = MC - CASH
R, TG = 0.09, 0.03


def dcf_ev(f0, g, r=R, tg=TG, n=10):
    pv, f = 0.0, f0
    for t in range(1, n + 1):
        f *= 1 + g
        pv += f / (1 + r) ** t
    return pv + f * (1 + tg) / (r - tg) / (1 + r) ** n


def implied_g(f0, target_ev, r=R):
    lo, hi = -0.2, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if dcf_ev(f0, mid, r) < target_ev:
            lo = mid
        else:
            hi = mid
    return mid


print("MktCap %.0f EV %.0f  price %.2f" % (MC, EV, PX))
bases = {
    "FY2025 FCF (4,252.4)": 4252.4,
    "TTM FCF (5,017.4)": 5017.4,
    "Last-2Q annualised (Q2+Q3 FCF x2 = 4,306.9)": (1053.3 + 1100.2) * 2,
    "TTM FCF ex after-tax other income (4,514.0)": 4514.0,
    "FY2025 FCF less SBC (3,813.2)": 3813.2,
    "TTM FCF less SBC (4,504.9)": 4504.9,
}
for k, v in bases.items():
    print("%-48s implied g @9%%: %.1f%%   @10%%: %.1f%%" % (k, 100 * implied_g(v, EV), 100 * implied_g(v, EV, 0.10)))
print("equity-basis check (FY2025 FCF vs market cap, no cash add): %.1f%%" % (100 * implied_g(4252.4, MC)))

# ---- scenarios ----
REV26 = 13300.0  # mgmt guidance midpoint "just over $13.3B" (Q3 call 2026-11-03)
S = {
    "Bear": dict(w=0.25, g=[0.10, -0.05, 0.05, 0.06, 0.06], g10=0.03, m=0.30, mult=20, sh=0.005),
    "Base": dict(w=0.50, g=[0.30, 0.18, 0.14, 0.11, 0.09], g10=0.05, m=0.36, mult=28, sh=0.0025),
    "Bull": dict(w=0.25, g=[0.39, 0.28, 0.20, 0.16, 0.13], g10=0.06, m=0.40, mult=35, sh=0.0),
}


def path(sc):
    g = list(sc["g"])
    last = g[-1]
    for i in range(1, 6):  # linear fade yrs 6-10
        g.append(last + (sc["g10"] - last) * i / 5)
    rev, r = [], REV26
    for x in g:
        r *= 1 + x
        rev.append(r)
    return g, rev


def run(sc, r=R, mult=None, m=None, verbose=False):
    mult = mult or sc["mult"]
    m = m or sc["m"]
    g, rev = path(sc)
    fcf = [x * m for x in rev]
    shares = [SH * (1 + sc["sh"]) ** (t + 1) for t in range(10)]
    # B: 10yr DCF (operating FCF) + net cash today, per current diluted share
    pv = sum(fcf[t] / (1 + r) ** (t + 1) for t in range(10))
    tv = fcf[9] * (1 + TG) / (r - TG) / (1 + r) ** 10
    B = (pv + tv + CASH) / SH
    # A: year-3 FCF/share x exit multiple + net cash/share (cash retains all FCF), discounted 3 yrs
    cash3 = CASH + sum(fcf[:3])
    A_fut = (fcf[2] * mult + cash3) / shares[2]
    A = A_fut / (1 + r) ** 3
    # targets at year N
    out = {"A": A, "B": B, "val": (A + B) / 2, "rev": rev, "fcf": fcf, "g": g}
    for N in (3, 5):
        cashN = CASH + sum(fcf[:N])
        a = (fcf[N - 1] * mult + cashN) / shares[N - 1]
        rem = sum(fcf[t] / (1 + r) ** (t + 1 - N) for t in range(N, 10)) + fcf[9] * (1 + TG) / (r - TG) / (1 + r) ** (10 - N)
        b = (rem + cashN) / shares[N - 1]
        out["tA%d" % N] = a
        out["tB%d" % N] = b
        out["tAvg%d" % N] = (a + b) / 2
        out["fps%d" % N] = fcf[N - 1] / shares[N - 1]
    return out


res = {k: run(v) for k, v in S.items()}
for k, v in S.items():
    o = res[k]
    print("\n%s (w=%.0f%%): growth %s -> yr10 %.0f%%, op-FCF margin %.0f%%, exit EV/FCF %dx, shares %+.2f%%/yr" % (k, 100 * v["w"], [round(100 * x) for x in v["g"]], 100 * v["g10"], 100 * v["m"], v["mult"], 100 * v["sh"]))
    print("  rev FY27..FY31:", [round(x) for x in o["rev"][:5]], " FY36:", round(o["rev"][9]))
    print("  FCF FY29 %.0f FY31 %.0f ; FCF/sh FY29 %.2f FY31 %.2f" % (o["fcf"][2], o["fcf"][4], o["fps3"], o["fps5"]))
    print("  A %.1f  B %.1f  value %.1f (%+.0f%%)" % (o["A"], o["B"], o["val"], 100 * (o["val"] / PX - 1)))
    for N, y in ((3, 3), (5, 5)):
        print("  %dy target: A %.1f (%+.1f%%/yr)  B %.1f (%+.1f%%/yr)  avg %.1f (%+.1f%%/yr)" % (N, o["tA%d" % N], 100 * ((o["tA%d" % N] / PX) ** (1 / y) - 1), o["tB%d" % N], 100 * ((o["tB%d" % N] / PX) ** (1 / y) - 1), o["tAvg%d" % N], 100 * ((o["tAvg%d" % N] / PX) ** (1 / y) - 1)))
W = sum(S[k]["w"] * res[k]["val"] for k in S)
bear, base, bull = (res[k]["val"] for k in ("Bear", "Base", "Bull"))
print("\nWEIGHTED %.1f vs price %.2f = %+.1f%%" % (W, PX, 100 * (W / PX - 1)))
print("Asymmetry (bull-px)/(px-bear) = %.1f / %.1f = %.2f:1" % (bull - PX, PX - bear, (bull - PX) / (PX - bear)))
for N in (3, 5):
    wt = sum(S[k]["w"] * res[k]["tAvg%d" % N] for k in S)
    print("Prob-weighted %dy avg target %.1f (%+.1f%%/yr)" % (N, wt, 100 * ((wt / PX) ** (1 / N) - 1)))
# price thresholds
print("Price for weighted >= +15%%: %.1f ; 2:1 asym using these bear/bull: P <= %.1f" % (W / 1.15, (bull + 2 * bear) / 3))

# ---- sensitivities ----
def weighted(r=R, over=None):
    vals = {}
    for k, v in S.items():
        o = over.get(k, {}) if over else {}
        vals[k] = run(v, r=r, mult=o.get("mult"), m=o.get("m"))["val"]
    return sum(S[k]["w"] * vals[k] for k in S), vals


print("\nSENSITIVITIES")
w, v = weighted(r=0.10)
print("discount 10%%: weighted %.1f (%+.1f%%) bear/base/bull %.1f/%.1f/%.1f" % (w, 100 * (w / PX - 1), v["Bear"], v["Base"], v["Bull"]))
w, v = weighted(over={"Base": {"m": 0.40, "mult": 35}})
print("base margin 40%% + exit 35x: weighted %.1f (%+.1f%%) base %.1f" % (w, 100 * (w / PX - 1), v["Base"]))
w, v = weighted(over={"Base": {"m": 0.42, "mult": 35}, "Bull": {"m": 0.42, "mult": 40}})
print("base 42%% (TTM-like) 35x, bull 42%% 40x: weighted %.1f (%+.1f%%) base %.1f bull %.1f" % (w, 100 * (w / PX - 1), v["Base"], v["Bull"]))
w, v = weighted(over={"Bear": {"m": 0.34, "mult": 25}})
print("softer bear (34%%, 25x): weighted %.1f (%+.1f%%) bear %.1f ; asym %.2f" % (w, 100 * (w / PX - 1), v["Bear"], (v["Bull"] - PX) / (PX - v["Bear"])))
# probability-weight sensitivity: 15/50/35
w2 = 0.15 * bear + 0.50 * base + 0.35 * bull
print("weights 15/50/35: %.1f (%+.1f%%)" % (w2, 100 * (w2 / PX - 1)))
# mgmt 2027 target case at base margins/multiple
mg = dict(S["Base"])
mg["g"] = [0.39, 0.28, 0.20, 0.16, 0.13]
mg["g10"] = 0.06
o = run(mg)
print("mgmt-target growth with BASE margin/mult/shares: value %.1f (%+.1f%%)" % (o["val"], 100 * (o["val"] / PX - 1)))
# what does the price need? bull-growth with 35x on 42% margin
# own-history trailing P/E at fiscal year ends (GAAP diluted EPS: FY2024 2.23, FY2025 2.75), price csv is split-adjusted
rows = list(csv.DictReader(open("C:/Users/youse/projects/hedgefund/data/prices/ANET.csv")))
px = {r_["date"]: float(r_["close"]) for r_ in rows}
for d, eps in (("2024-12-31", 2.23), ("2025-12-31", 2.75)):
    if d in px:
        print("trailing GAAP P/E at", d, "= %.1f (close %.2f / FY EPS %.2f)" % (px[d] / eps, px[d], eps))
cl = [float(r_["close"]) for r_ in rows]
print("52w high", max(float(r_["high"]) for r_ in rows[-252:]), "bars", len(rows), rows[0]["date"], rows[-1]["date"])
print("200SMA %.2f 50SMA %.2f last %.2f" % (sum(cl[-200:]) / 200, sum(cl[-50:]) / 50, cl[-1]))
dv = [float(r_["close"]) * float(r_["volume"]) for r_ in rows[-60:]]
print("60d ADV $M %.0f" % (sum(dv) / 60 / 1e6))
