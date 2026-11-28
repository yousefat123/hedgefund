"""GOOGL valuation, 2026-11-28. Reverse DCF, scenarios (bear/base/bull), targets, sensitivities.
Inputs: filed figures (see 2026-11-28-googl-fin.py). Scenario assumptions are OPINION and listed below."""
import copy

PRICE = 274.96
SH = 12368.0                # Q3'26 weighted diluted shares (M)
R, TG = 0.09, 0.03          # discount rate, terminal growth (framework defaults)
NETCASH = 49612.0           # cash + debt securities (174,714) - LT debt (125,102), 2026-09-30, ex marketable equity
STAKES_AT = (90384 + 135230) * (1 - 0.219)   # equity stakes at carrying, after 21.9% tax (Q3'26 footnote ratio)
PREF = 19000.0              # mandatory convertible preferred, $1,000 x 19M sh (2026-09-30)
MCAP = PRICE * SH
EV_A = MCAP - NETCASH                   # EV, stakes left in (conservative-for-EV)
EV_OPS = MCAP - NETCASH - STAKES_AT + PREF   # operating EV: stakes valued separately, preferred a claim
print("mcap %.0f EV_A %.0f EV_OPS %.0f stakes_AT %.0f" % (MCAP, EV_A, EV_OPS, STAKES_AT))

# ---------------- Reverse DCF ----------------
def dcf_const(f0, g, n=10, r=R, tg=TG):
    pv, f = 0.0, f0
    for t in range(1, n + 1):
        f *= (1 + g)
        pv += f / (1 + r) ** t
    return pv + f * (1 + tg) / (r - tg) / (1 + r) ** n

def solve(f0, target, r=R):
    lo, hi = -0.5, 1.5
    for _ in range(200):
        mid = (lo + hi) / 2
        if dcf_const(f0, mid, r=r) < target: lo = mid
        else: hi = mid
    return mid

REV_TTM, FCF_TTM, FCF_FY25, FCF_FY25_M = 471097.0, 19747.0, 73266.0, 73266.0 / 402836.0
bases = {
    "FY2025 FCF (73,266)": FCF_FY25,
    "TTM FCF (19,747)": FCF_TTM,
    "Normalized: TTM rev x FY25 FCF margin 18.19%": REV_TTM * FCF_FY25_M,
    "Normalized: TTM rev x FY23-25 avg FCF margin 20.5%": REV_TTM * (0.2261 + 0.2079 + 0.1819) / 3,
    "FY2025 FCF less FY25 SBC (24,953)": FCF_FY25 - 24953,
}
print("\nReverse DCF implied 10-yr constant FCF growth")
print("%-52s %10s %9s %9s %9s" % ("base", "$M", "EV_OPS 9%", "EV_A 9%", "EV_OPS 10%"))
for k, v in bases.items():
    print("%-52s %10.0f %8.1f%% %8.1f%% %9.1f%%" % (k, v, 100 * solve(v, EV_OPS), 100 * solve(v, EV_A), 100 * solve(v, EV_OPS, 0.10)))
print("History: rev CAGR FY22-25 12.51%, FY23-25 14.48%; FCF/share CAGR FY23-25 4.72%; FCF/sh TTM vs FY23 -36%/yr")
print("V3 test lines: 1.5x rev CAGR = %.1f%% ; 1.5x FCF/sh CAGR = %.1f%% ; hurdle 20%%" % (1.5 * 12.51, 1.5 * 4.72))

# ---------------- Scenario model ----------------
Q4_REV = 113828 * 1.24                 # ASSUMPTION: Q4'26 revenue +24% YoY (Q3: +24.7%)
FY26_REV = 357269 + Q4_REV
Q4_CAPEX = 200000 - 131953             # guidance midpoint (195-205B) less 9M actual
print("\nFY26E revenue %.0f (Q4E %.0f); Q4 capex implied %.0f" % (FY26_REV, Q4_REV, Q4_CAPEX))

SCEN = {
    "Bear": dict(g=[.12, .08, .07, .06, .05], g10=.03, ocf=.32, q4ocf=.33,
                 capex27=300000, cap_pct=[.28, .26, .24, .22], cap_term=.22,
                 opm=.25, creep=.015, pe=14, w=.25),
    "Base": dict(g=[.20, .17, .14, .12, .10], g10=.05, ocf=.37, q4ocf=.36,
                 capex27=310000, cap_pct=[.36, .30, .26, .22], cap_term=.19,
                 opm=.30, creep=.010, pe=18, w=.50),
    "Bull": dict(g=[.26, .24, .20, .16, .13], g10=.06, ocf=.40, q4ocf=.38,
                 capex27=320000, cap_pct=[.31, .26, .22, .19], cap_term=.17,
                 opm=.35, creep=.005, pe=22, w=.25),
}
TAX = 0.18
NI_RATE = 0.04 * (1 - TAX)  # after-tax carry on net cash / cost on net debt

def build(p, r=R, sbc_burden=False, stakes=STAKES_AT):
    """Returns dict of yearly arrays FY27..FY36 and valuation outputs."""
    growth = list(p["g"])
    n_fade = 10 - len(growth)
    for i in range(1, n_fade + 1):
        growth.append(p["g"][-1] + (p["g10"] - p["g"][-1]) * i / n_fade)
    rev, cur = [], FY26_REV
    for g in growth:
        cur *= (1 + g); rev.append(cur)
    # capex % path: FY27 fixed dollars, FY28-31 given, FY32-34 linear to terminal, then flat
    cap = [p["capex27"]]
    pct = list(p["cap_pct"])
    for i in range(1, 10):
        if i <= 4: c = pct[i - 1]
        elif i <= 7: c = pct[-1] + (p["cap_term"] - pct[-1]) * (i - 4) / 3
        else: c = p["cap_term"]
        cap.append(rev[i] * c)
    ocf = [x * p["ocf"] for x in rev]
    sbc_pct = 0.064 if sbc_burden else 0.0
    fcf = [o - c - s * rev[i] for i, (o, c, s) in enumerate(zip(ocf, cap, [sbc_pct] * 10))]
    q4_fcf = Q4_REV * p["q4ocf"] - Q4_CAPEX
    # net cash path (year-end), carry on opening balance
    nc, ncs = NETCASH + q4_fcf, []
    nc += NETCASH * NI_RATE * 0.25  # small stub carry
    for f in fcf:
        nc = nc + f + nc * NI_RATE
        ncs.append(nc)
    nopat = [x * p["opm"] * (1 - TAX) for x in rev]
    # B: DCF at t0 (2026-09-30), flows at year-ends t=1.25..10.25, stub at 0.25
    def dcf_from(i0, t0):
        pv = 0.0
        for k in range(i0, 10):
            pv += fcf[k] / (1 + r) ** (k - i0 + 1)
        tv = fcf[9] * (1 + TG) / (r - TG) / (1 + r) ** (10 - i0)
        return pv + tv
    pv0 = q4_fcf / (1 + r) ** 0.25 + sum(fcf[k] / (1 + r) ** (k + 1.25) for k in range(10)) \
        + fcf[9] * (1 + TG) / (r - TG) / (1 + r) ** 10.25
    accr = (1 + r) ** (59 / 365)  # 2026-09-30 -> 2026-11-28
    B0 = (pv0 + NETCASH + stakes - PREF) * accr / SH
    out = dict(rev=rev, fcf=fcf, q4_fcf=q4_fcf, ncs=ncs, nopat=nopat, cap=cap, B0=B0, pv_ops=pv0 * accr)
    res = {}
    for N, yrs in ((3, 3.09), (5, 5.09)):
        i = N - 1  # index of FY(2026+N): FY27->0, so FY29 -> 2, FY31 -> 4
        sh = SH * (1 + p["creep"]) ** N
        A = (nopat[i] * p["pe"] + ncs[i] + stakes - PREF) / sh
        # B at that date: remaining FCF after year i, discounted to year i
        rem = sum(fcf[k] / (1 + r) ** (k - i) for k in range(i + 1, 10)) + fcf[9] * (1 + TG) / (r - TG) / (1 + r) ** (9 - i)
        Bn = (rem + ncs[i] + stakes - PREF) / sh
        res[N] = dict(A=A, B=Bn, avg=(A + Bn) / 2, yrs=yrs, sh=sh,
                      A_ret=100 * ((A / PRICE) ** (1 / yrs) - 1), B_ret=100 * ((Bn / PRICE) ** (1 / yrs) - 1),
                      avg_ret=100 * (((A + Bn) / 2 / PRICE) ** (1 / yrs) - 1))
    # method A for present value: FY29 NOPAT x PE, discounted
    A3 = res[3]["A"]
    A0 = A3 / (1 + r) ** 3.09
    out.update(A0=A0, res=res)
    return out

def run(label="As built", scen=SCEN, r=R, sbc_burden=False, stakes=STAKES_AT, verbose=True, w=None):
    tot, rows = 0.0, {}
    asym_vals = {}
    for k, p in scen.items():
        o = build(p, r, sbc_burden, stakes)
        v = (o["A0"] + o["B0"]) / 2
        rows[k] = (o, v)
        asym_vals[k] = v
    weights = w or {k: scen[k]["w"] for k in scen}
    wv = sum(weights[k] * rows[k][1] for k in rows)
    asym = (rows["Bull"][1] - PRICE) / (PRICE - rows["Bear"][1]) if PRICE > rows["Bear"][1] else float('nan')
    if verbose:
        print("\n=== %s ===" % label)
        for k, (o, v) in rows.items():
            print("%s: A0 %.1f  B0 %.1f  scenario value %.1f (%+.1f%%)  | FY27/FY29/FY31 rev %.0f/%.0f/%.0f  FCF27 %.0f FCF29 %.0f FCF31 %.0f FCF36 %.0f  FCF mgn36 %.1f%%  net cash FY27 %.0f FY29 %.0f FY31 %.0f" % (
                k, o["A0"], o["B0"], v, 100 * (v / PRICE - 1), o["rev"][0], o["rev"][2], o["rev"][4], o["fcf"][0], o["fcf"][2], o["fcf"][4], o["fcf"][9],
                100 * o["fcf"][9] / o["rev"][9], o["ncs"][0], o["ncs"][2], o["ncs"][4]))
        print("Q4'26E FCF base %.0f" % rows["Base"][0]["q4_fcf"])
        print("Weighted %.1f vs price %.2f = %+.1f%% ; asymmetry %.2f:1" % (wv, PRICE, 100 * (wv / PRICE - 1), asym))
    return wv, asym, rows

wv, asym, rows = run()
print("\nTargets (FY2029 / FY2031 year-end; annualised over 3.09 / 5.09 yrs from 2026-11-28)")
for k, (o, v) in rows.items():
    for N in (3, 5):
        r_ = o["res"][N]
        print("%s %dy: A %.1f (%+.1f%%/yr) B %.1f (%+.1f%%/yr) avg %.1f (%+.1f%%/yr) shares %.0f" % (
            k, N, r_["A"], r_["A_ret"], r_["B"], r_["B_ret"], r_["avg"], r_["avg_ret"], r_["sh"]))
for N in (3, 5):
    wavg = sum(SCEN[k]["w"] * rows[k][0]["res"][N]["avg"] for k in rows)
    yrs = 3.09 if N == 3 else 5.09
    print("Weighted avg target %dy: %.1f (%+.1f%%/yr)" % (N, wavg, 100 * ((wavg / PRICE) ** (1 / yrs) - 1)))

# price needed
print("\nPrice for weighted >= +15%%: %.1f ; for 2:1 asymmetry with built bear/bull: P <= %.1f" % (
    wv / 1.15, (rows["Bull"][1] + 2 * rows["Bear"][1]) / 3))

# ---------------- Sensitivities ----------------
print("\n--- Sensitivities ---")
run("Discount 10%", r=0.10, verbose=True)
run("SBC burdened FCF (6.4% of rev deducted)", sbc_burden=True)
run("No credit for equity stakes", stakes=0.0)
run("Stakes at 2x carrying (Anthropic/SpaceX upside)", stakes=2 * STAKES_AT)
run("Weights 15/50/35", w={"Bear": .15, "Base": .50, "Bull": .35})
# base with higher steady-state FCF margin
s2 = copy.deepcopy(SCEN)
s2["Base"].update(ocf=.40, cap_term=.17, pe=22)   # base takes bull-like steady state
run("Base margins/multiple = bull steady state (OCF 40%, capex 17%, 22x)", scen=s2)
s3 = copy.deepcopy(SCEN)
for k in s3: s3[k]["capex27"] = 260000
run("2027 capex $260B in all scenarios (below mgmt 'top $300B')", scen=s3)
s4 = copy.deepcopy(SCEN)
s4["Bull"].update(g=[.30, .28, .24, .20, .16], g10=.07, ocf=.42, cap_term=.15, opm=.37, pe=25)
run("Stretch bull (growth 30/28/24/20/16, OCF 42%, capex 15%, 25x)", scen=s4)
