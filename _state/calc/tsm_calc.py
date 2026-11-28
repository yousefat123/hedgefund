"""TSM FA Desk calculations, 2026-11-28. Inputs are from TSMC 6-K / 20-F exhibits (see research/2026-11-28-tsm.md).
All NT$ in billions unless noted. USD in billions unless noted. Run: python -I tsm_calc.py"""
import csv, math, statistics as st

# ---------- quarterly inputs (4Q25, 1Q26, 2Q26, 3Q26) ----------
Q = ["4Q25", "1Q26", "2Q26", "3Q26"]
rev_nt = [1046.09, 1134.10, 1270.38, 1494.24]
rev_usd = [33.73, 35.90, 40.20, 46.72]
gm = [62.3, 66.2, 67.7, 66.4]
om = [54.0, 58.1, 60.3, 58.7]
ni = [505.74, 572.48, 706.56, 763.06]
eps_nt = [19.50, 22.08, 27.25, 29.43]
cfo = [725.51, 698.97, 783.36, 919.77]
capex = [356.91, 350.76, 496.00, 443.21]
fx = [31.01, 31.59, 31.60, 31.98]
opinc = [564.903, round(1134.10 * 0.581, 3), 766.603, 876.445]  # 1Q26 derived = rev x reported op margin (rounded margin)
nonop = [592.363 - 564.903, 28.83, 95.83, 34.59]
gp = [651.987, round(1134.10 * 0.662, 3), 860.311, 992.379]  # 1Q26 derived

ttm = lambda x: sum(x)
rev_ttm = ttm(rev_nt); rev_usd_ttm = ttm(rev_usd)
fcf_q = [a - b for a, b in zip(cfo, capex)]
fcf_ttm_nt = ttm(fcf_q)
fcf_ttm_usd = sum(f / x for f, x in zip(fcf_q, fx))
print("TTM rev NT", round(rev_ttm, 2), "USD", round(rev_usd_ttm, 2))
print("quarterly FCF NT", [round(f, 2) for f in fcf_q], "FCF margin q", [round(f / r * 100, 1) for f, r in zip(fcf_q, rev_nt)])
print("TTM CFO", round(ttm(cfo), 2), "capex", round(ttm(capex), 2), "FCF NT", round(fcf_ttm_nt, 2), "FCF USD", round(fcf_ttm_usd, 2))
print("TTM FCF margin %", round(fcf_ttm_nt / rev_ttm * 100, 1))
print("TTM GM % (derived from GP)", round(ttm(gp) / rev_ttm * 100, 1), " TTM op margin %", round(ttm(opinc) / rev_ttm * 100, 1))
ni_ttm = ttm(ni); print("TTM NI", round(ni_ttm, 2), "NI margin %", round(ni_ttm / rev_ttm * 100, 1), "TTM EPS NT", round(ttm(eps_nt), 2))
eps_usd_adr = [e * 5 / x for e, x in zip(eps_nt, fx)]
print("EPS/ADR USD q", [round(e, 2) for e in eps_usd_adr], "TTM", round(sum(eps_usd_adr), 2))

# prior-year TTM revenue (4Q24, 1Q25, 2Q25, 3Q25); 1Q25 = FY25 - others
fy25_rev = 3809.05
q1_25 = fy25_rev - 1046.09 - 989.92 - 933.79
prior_ttm = 868.46 + q1_25 + 933.79 + 989.92
print("1Q25 rev (derived)", round(q1_25, 2), "prior TTM", round(prior_ttm, 2), "TTM YoY %", round((rev_ttm / prior_ttm - 1) * 100, 1))

# ---------- fiscal years ----------
FY = [2022, 2023, 2024, 2025]
f_rev = [2263.89, 2161.74, 2894.31, 3809.05]
f_gm = [59.6, 54.4, 56.1, 59.9]
f_om = [49.5, 42.6, 45.7, 50.8]
f_cfo = [1610.60, 1241.97, 1826.18, 2274.98]
f_capex = [1082.67, 949.82, 956.01, 1272.41]
f_fcf = [a - b for a, b in zip(f_cfo, f_capex)]
f_fcfm = [a / b * 100 for a, b in zip(f_fcf, f_rev)]
print("FY FCF", [round(x, 2) for x in f_fcf], "FCF margin", [round(x, 1) for x in f_fcfm])
cagr = lambda a, b, n: (b / a) ** (1 / n) - 1
print("Rev CAGR FY22-25 NT$ %", round(cagr(f_rev[0], f_rev[3], 3) * 100, 1))
print("USD rev CAGR FY23-25 (2 yrs only, FY22 USD not retrieved) %", round(cagr(69.30, 122.42, 2) * 100, 1))
print("FCF CAGR FY22-25 NT$ %", round(cagr(f_fcf[0], f_fcf[3], 3) * 100, 1))
f_ni = {2023: 838.50, 2024: 1173.27, 2025: 1212.139 + 505.744}
print("FY NI", {k: round(v, 2) for k, v in f_ni.items()})
cum_cfo = sum(f_cfo[1:]); cum_ni = sum(f_ni.values())
print("3yr cum CFO", round(cum_cfo, 2), "cum NI", round(cum_ni, 2), "CFO/NI", round(cum_cfo / cum_ni, 2))
eps_fy = {2023: 32.34, 2024: 45.25, 2025: 66.25}
print("implied diluted shares (NI/EPS, bn)", {k: round(f_ni[k] / eps_fy[k], 3) for k in eps_fy}, " 3Q26 weighted 25.932")
print("share count CAGR FY23->3Q26 (2.75y) %", round(((25.932 / (f_ni[2023] / eps_fy[2023])) ** (1 / 2.75) - 1) * 100, 3))
mid_gm = st.mean(f_gm); mid_om = st.mean(f_om); mid_fcfm = st.mean(f_fcfm)
print("mid-cycle FY22-25 avg GM", round(mid_gm, 1), "OM", round(mid_om, 1), "FCF margin", round(mid_fcfm, 1))
print("3yr avg GM FY23-25", round(st.mean(f_gm[1:]), 2), " TTM GM minus 3yr avg", round(ttm(gp) / rev_ttm * 100 - st.mean(f_gm[1:]), 1))
fy_nim = [None, f_ni[2023] / f_rev[1] * 100, f_ni[2024] / f_rev[2] * 100, f_ni[2025] / f_rev[3] * 100]
print("FY NI margin 23/24/25", [round(x, 1) for x in fy_nim[1:]], "TTM", round(ni_ttm / rev_ttm * 100, 1))

# ---------- ROIC (NOPAT / ending invested capital = equity + LT interest-bearing debt) ----------
pbt = {2023: 979.17, 2024: 1405.84, 2025: 2041.66}
tax = {y: 1 - f_ni[y] / pbt[y] for y in pbt}
opinc_fy = {2023: f_rev[1] * 0.426, 2024: f_rev[2] * 0.457, 2025: f_rev[3] * 0.508}
eq = {2023: 3483.26, 2024: 4323.58, 2025: 5460.79, "3Q26": 7043.23}
ltd = {2023: 918.28, 2024: 958.43, 2025: 896.06, "3Q26": 818.38}
cash_ms = {2023: 1687.65, 2024: 2422.02, 2025: 3068.59, "3Q26": 4016.98}
pbt_ttm = ttm(opinc) + ttm(nonop)
tax_ttm = 1 - ni_ttm / pbt_ttm
print("effective tax FY", {y: round(t * 100, 1) for y, t in tax.items()}, "TTM", round(tax_ttm * 100, 1), "PBT TTM", round(pbt_ttm, 1))
roic = {}
for y in (2023, 2024, 2025):
    nopat = opinc_fy[y] * (1 - tax[y]); ic = eq[y] + ltd[y]
    roic[y] = (nopat / ic * 100, nopat / (ic - cash_ms[y]) * 100)
nopat_ttm = ttm(opinc) * (1 - tax_ttm); ic = eq["3Q26"] + ltd["3Q26"]
roic["TTM"] = (nopat_ttm / ic * 100, nopat_ttm / (ic - cash_ms["3Q26"]) * 100)
print("ROIC gross-IC / net-of-cash-IC %", {k: (round(v[0], 1), round(v[1], 1)) for k, v in roic.items()})
print("ROIC trend FY23->TTM (gross IC) pts", round(roic["TTM"][0] - roic[2023][0], 1), " FY23->FY25", round(roic[2025][0] - roic[2023][0], 1))
print("EBIT/finance cost 3Q26", round(876.445 / 3.159915, 0), " EBITDA n/a (D&A not retrieved) -> net cash, so net debt/EBITDA scored by net cash")

# ---------- price, market cap, EV ----------
price = 353.34
adr_sh = 25932 / 5 / 1000  # bn ADR-equivalents (5 ordinary shares per ADR; verified via EPS per ADR in releases)
mcap = price * adr_sh
debt_nt = 818.38 + 213.198 + 34.409
netcash_nt = 4016.98 - debt_nt
netcash_usd = netcash_nt / 31.98
ev = mcap - netcash_usd
print("ADR-eq shares (bn)", round(adr_sh, 4), "mcap $bn", round(mcap, 1), "debt NT", round(debt_nt, 1), "net cash NT", round(netcash_nt, 1), "USD", round(netcash_usd, 1), "EV", round(ev, 1))
print("EV/FCF TTM", round(ev / fcf_ttm_usd, 1), " FCF yield TTM % (FCF/mcap)", round(fcf_ttm_usd / mcap * 100, 2))
fy25_fx = fy25_rev / 122.42
fcf_fy25_usd = f_fcf[3] / fy25_fx
mid_fcf_usd = mid_fcfm / 100 * rev_usd_ttm
print("FY25 FX implied", round(fy25_fx, 2), "FCF FY25 USD", round(fcf_fy25_usd, 2), "mid-cycle FCF USD (avg margin x TTM rev)", round(mid_fcf_usd, 2))
print("EV/FCF FY25", round(ev / fcf_fy25_usd, 1), " EV/FCF mid-cycle", round(ev / mid_fcf_usd, 1), " yield mid-cycle %", round(mid_fcf_usd / mcap * 100, 2))
print("EV/Sales TTM", round(ev / rev_usd_ttm, 1), " trailing P/E (GAAP, USD ADR)", round(price / sum(eps_usd_adr), 1))
print("div: NT$7.00/qtr -> USD/ADR/yr", round(7.0 * 4 * 5 / 31.98, 2), "yield %", round(7.0 * 4 * 5 / 31.98 / price * 100, 2))
print("implied fwd EPS/ADR at fwd P/E 15.1 (yfinance)", round(price / 15.1, 2))

# ---------- liquidity ----------
rows = list(csv.DictReader(open(r"C:\Users\youse\projects\hedgefund\data\prices\TSM.csv")))
last = rows[-20:]
addv = sum(float(r["close"]) * float(r["volume"]) for r in last) / len(last)
print("ADDV 20d $M", round(addv / 1e6, 0), "window", last[0]["date"], last[-1]["date"])

# ---------- reverse DCF ----------
def dcf_ev(f0, g, r=0.09, tg=0.03, n=10):
    pv = 0.0; f = f0
    for t in range(1, n + 1):
        f *= (1 + g); pv += f / (1 + r) ** t
    tv = f * (1 + tg) / (r - tg) / (1 + r) ** n
    return pv + tv

def solve(f0, target):
    lo, hi = -0.5, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if dcf_ev(f0, mid) < target: lo = mid
        else: hi = mid
    return mid
for name, f0 in (("TTM", fcf_ttm_usd), ("FY25", fcf_fy25_usd), ("mid-cycle", mid_fcf_usd)):
    print("reverse DCF implied 10y FCF growth, base", name, round(f0, 2), "->", round(solve(f0, ev) * 100, 1), "%")
hist_fcf_cagr = cagr(f_fcf[0], f_fcf[3], 3) * 100
print("history: FCF(/share, shares flat) CAGR FY22-25 %", round(hist_fcf_cagr, 1), "V3 threshold 1.5x =", round(1.5 * hist_fcf_cagr, 1))

# ---------- scenarios ----------
fy26_rev = 35.90 + 40.20 + 46.72 + 53.3  # 4Q26 guidance midpoint $52.3-54.3B
print("FY26E rev USD (3 actual qtrs + 4Q guide midpoint)", round(fy26_rev, 1), "YoY %", round((fy26_rev / 122.42 - 1) * 100, 1))
W = {"bear": 0.25, "base": 0.50, "bull": 0.25}
S = {
    "bear": dict(g=[.12, .08, .06, .05, .04, .04, .03, .03, .03, .03], nm=.38, fm=.17, pe=12),
    "base": dict(g=[.25, .20, .16, .13, .11, .09, .07, .06, .05, .04], nm=.47, fm=.24, pe=17),
    "bull": dict(g=[.32, .26, .21, .17, .14, .11, .09, .07, .06, .05], nm=.52, fm=.28, pe=20),
}
res = {}
for k, s in S.items():
    revs = []; r = fy26_rev
    for g in s["g"]:
        r *= 1 + g; revs.append(r)
    fcfs = [x * s["fm"] for x in revs]
    def dcf_at(N):  # value at end of year N (N=0 today) of FCFs N+1..10 + TV, plus current net cash held flat
        pv = sum(fcfs[t] / 1.09 ** (t + 1 - N) for t in range(N, 10))
        tv = fcfs[9] * 1.03 / 0.06 / 1.09 ** (10 - N)
        return (pv + tv + netcash_usd) / adr_sh
    out = {}
    for N in (3, 5):
        eps = revs[N - 1] * s["nm"] / adr_sh
        A = eps * s["pe"]; B = dcf_at(N)
        out[N] = dict(eps=eps, A=A, B=B, avg=(A + B) / 2)
    B0 = dcf_at(0)
    # today's value: A = discount year-3 A target back at 9%? spec: A = year-3 EPS x multiple (a 3-yr forward value); today value uses PV of A at 9% to be comparable to DCF
    A0 = out[3]["A"] / 1.09 ** 3
    res[k] = dict(rev3=revs[2], rev5=revs[4], fcf_y10=fcfs[9], B0=B0, A0=A0, today=(A0 + B0) / 2, t=out)
    print(k, "rev FY29", round(revs[2], 1), "FY31", round(revs[4], 1), "EPS3", round(out[3]["eps"], 2), "EPS5", round(out[5]["eps"], 2),
          "| today A(PV9%)", round(A0, 0), "B(DCF)", round(B0, 0), "avg", round((A0 + B0) / 2, 0))
    for N in (3, 5):
        o = out[N]
        print("   yr", N, "A", round(o["A"], 0), "B", round(o["B"], 0), "avg", round(o["avg"], 0), "ann.ret avg %", round(((o["avg"] / price) ** (1 / N) - 1) * 100, 1),
              "A-only %", round(((o["A"] / price) ** (1 / N) - 1) * 100, 1))
wv = sum(W[k] * res[k]["today"] for k in W)
print("WEIGHTED value today", round(wv, 1), "vs price", price, "->", round((wv / price - 1) * 100, 1), "%")
for k in W: print("  ", k, round(res[k]["today"], 1), "vs price %", round((res[k]["today"] / price - 1) * 100, 1))
bull, bear = res["bull"]["today"], res["bear"]["today"]
print("asymmetry (bull-price)/(price-bear) =", round((bull - price) / (price - bear), 2) if price > bear else "bear above price")
for N in (3, 5):
    w = sum(W[k] * res[k]["t"][N]["avg"] for k in W)
    print("weighted yr", N, "target", round(w, 0), "ann ret %", round(((w / price) ** (1 / N) - 1) * 100, 1))
# sensitivity: base with exit PE 15 and 20 ; FCF-margin 20/28
for pe in (12, 15, 17, 20, 22):
    eps3 = res["base"]["t"][3]["eps"]
    print("base yr3 EPS", round(eps3, 2), "x", pe, "=", round(eps3 * pe, 0))

# ---------- sensitivity ----------
import copy
def run(Sx, Wx=W):
    tot = {}
    for k, s in Sx.items():
        revs = []; r = fy26_rev
        for g in s["g"]:
            r *= 1 + g; revs.append(r)
        fcfs = [x * s["fm"] for x in revs]
        pv = sum(fcfs[t] / 1.09 ** (t + 1) for t in range(10)); tv = fcfs[9] * 1.03 / 0.06 / 1.09 ** 10
        B0 = (pv + tv + netcash_usd) / adr_sh
        A0 = revs[2] * s["nm"] / adr_sh * s["pe"] / 1.09 ** 3
        tot[k] = (A0 + B0) / 2
    wv = sum(Wx[k] * tot[k] for k in Wx)
    asym = (tot["bull"] - price) / (price - tot["bear"]) if price > tot["bear"] else float("nan")
    return tot, wv, asym
print("SENSITIVITY")
cases = {"as-is": S}
c = copy.deepcopy(S); c["base"]["nm"] = .51; c["base"]["fm"] = .27; cases["base at current margins (NI 51%, FCF 27%)"] = c
c = copy.deepcopy(S); c["bear"]["pe"] = 14; c["bear"]["nm"] = .42; c["bear"]["fm"] = .20; cases["milder bear (14x, NI 42%, FCF 20%)"] = c
c = copy.deepcopy(S); c["base"]["nm"] = .51; c["base"]["fm"] = .27; c["bear"]["pe"] = 14; c["bear"]["nm"] = .42; c["bear"]["fm"] = .20; cases["both generous"] = c
c = copy.deepcopy(S); c["base"]["pe"] = 18.1; cases["base exit 18.1x (TIKR 5y avg fwd P/E)"] = c
for n, sx in cases.items():
    t, wv, a = run(sx)
    print(n, {k: round(v) for k, v in t.items()}, "weighted", round(wv), "vs price %", round((wv / price - 1) * 100, 1), "asym", round(a, 2))
