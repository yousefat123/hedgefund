"""AMZN valuation, 2026-12-06. Reverse DCF (normalized + implied revenue growth), scenarios, targets, sensitivities.
Filed inputs: see 2026-12-06-amzn-fin.py. Scenario assumptions are OPINION. $M unless noted."""
import copy
PRICE = 254.52              # close 2026-12-04
SH = 10929.0                # Q3'26 weighted diluted shares (M), 10-Q
R, TG = 0.09, 0.03
NETDEBT0 = 179952 - 114226 + 1385   # debt (LT 173,125 + current 6,827) - cash&MS 114,226 (2026-09-30) + capped call 1,385 (8-K 2026-12-01; $13B convert in = out)
TAXN = 0.23                 # 9M26 calculated ETR (10-Q); tax on Anthropic unrealized gain
ANTH_SH = 3484.0            # M post-split shares: (164M pref + 184M note-convert, 10-Q) x10 (split inferred from aggregators, flagged)
ANTH_PX_NOW = 121.04        # 2026-12-03 close per aggregator (fourweekmba); 12-04 unknown. Reuters via The Star: 122.18 record
OTHER_PRIV = 143700 - 92500 # private equity investments less Anthropic preferred (OpenAI Series C 50.0B + other), carrying 2026-09-30
MCAP = PRICE * SH
STAKE_NOW_AT = ANTH_SH * ANTH_PX_NOW * (1 - TAXN)
EV_OPS = MCAP + NETDEBT0 - STAKE_NOW_AT - OTHER_PRIV
print("mcap %.0f netdebt %.0f Anthropic stake pre-tax %.0f after-tax %.0f (%.1f%% of mcap pre-tax; $%.1f/sh AT) other private %.0f -> EV_OPS %.0f" % (
    MCAP, NETDEBT0, ANTH_SH * ANTH_PX_NOW, STAKE_NOW_AT, 100 * ANTH_SH * ANTH_PX_NOW / MCAP, STAKE_NOW_AT / SH, OTHER_PRIV, EV_OPS))
print("Stake at 10-Q carrying 238,700 pre-tax; at IPO $83: %.0f ; at $121.04: %.0f" % (ANTH_SH * 83, ANTH_SH * ANTH_PX_NOW))
print("Core NOPAT TTM 82,970 -> EV_OPS/NOPAT = %.1fx" % (EV_OPS / 82970))

def dcf_const(f0, g, n=10, r=R, tg=TG):
    pv, f = 0.0, f0
    for t in range(1, n + 1):
        f *= 1 + g; pv += f / (1 + r) ** t
    return pv + f * (1 + tg) / (r - tg) / (1 + r) ** n
def solve(fn, target, lo=-0.5, hi=1.5):
    for _ in range(200):
        mid = (lo + hi) / 2
        if fn(mid) < target: lo = mid
        else: hi = mid
    return mid
print("\n--- Reverse DCF, constant 10-yr FCF growth on normalized bases (TTM FCF = -42,357 <= 0: not usable) ---")
bases = {"FY2024 FCF 38,219 (pre-ramp)": 38219, "FY2024 FCF less SBC 16,208": 16208,
         "TTM rev 797,455 x FY23-24 avg FCF margin 6.2% = 49,442": 797455 * (0.0640 + 0.0599) / 2,
         "FY2025 FCF 11,194": 11194}
for k, v in bases.items():
    print("%-62s EV_OPS %5.1f%%   EV(stakes left in %.0f) %5.1f%%" % (k, 100 * solve(lambda g: dcf_const(v, g), EV_OPS), MCAP + NETDEBT0,
          100 * solve(lambda g: dcf_const(v, g), MCAP + NETDEBT0)))
print("\n--- Implied 10-yr REVENUE growth (L11 substitution) : rev0 = FY26E 827.6B; FCF margin AFTER SBC ramps from FY27 m27=-7.5% to terminal mT by FY31, flat after ---")
REV0 = 584069 + 243500
def dcf_rev(g, mT, m27=-0.075):
    pv, rev = 0.0, REV0
    for t in range(1, 11):
        rev *= 1 + g
        m = m27 + (mT - m27) * min(t - 1, 4) / 4
        pv += rev * m / (1 + R) ** t
    return pv + rev * mT * (1 + TG) / (R - TG) / (1 + R) ** 10  # terminal on margin mT x rev10
for mT in (0.06, 0.085, 0.10, 0.12, 0.15):
    try:
        g = solve(lambda g: dcf_rev(g, mT), EV_OPS, -0.1, 0.8)
    except Exception: g = float('nan')
    print("terminal FCF margin (after SBC) %4.1f%% -> implied rev CAGR %5.1f%%  (V3 hurdle: >17.5%% [1.5x11.7] and >20%%)" % (100 * mT, 100 * g))
print("History: revenue CAGR FY23-25 11.7%%; TTM +15.4%%; FCF/sh CAGR FY23-25 -45.7%%/yr; 1.5x rev CAGR = %.1f%%" % (1.5 * 11.68))

# ---------------- Scenarios ----------------
Q4_REV = 243500.0
FY26_REV = REV0
Q4_NETCAPEX = 47800 * (1 - 0.021)
Q4_FCF = 0.22 * Q4_REV - Q4_NETCAPEX - 0.0249 * Q4_REV   # SBC-burdened
SBCP = 0.0249
SCEN = {
 "Bear": dict(g=[.11, .08, .07, .06, .05], g10=.03, ocf27=.21, ocf_t=.22, capex27=270000, cap_pct=[.25, .22, .19, .17], cap_term=.15,
              opm=.125, pe=18, apx=60.0, oth=0.5, w=.25),
 "Base": dict(g=[.16, .14, .12, .10, .09], g10=.05, ocf27=.23, ocf_t=.26, capex27=270000, cap_pct=[.25, .22, .19, .17], cap_term=.15,
              opm=.16, pe=24, apx=100.0, oth=1.0, w=.50),
 "Bull": dict(g=[.20, .19, .17, .14, .12], g10=.06, ocf27=.24, ocf_t=.29, capex27=290000, cap_pct=[.26, .21, .17, .15], cap_term=.13,
              opm=.19, pe=29, apx=140.0, oth=1.0, w=.25),
}
TAXO = 0.20
def build(p, r=R, sbc=SBCP, stakes_on=True, apx=None):
    apx = p["apx"] if apx is None else apx
    growth = list(p["g"]); nf = 10 - len(growth)
    for i in range(1, nf + 1): growth.append(p["g"][-1] + (p["g10"] - p["g"][-1]) * i / nf)
    rev, cur = [], FY26_REV
    for g in growth: cur *= 1 + g; rev.append(cur)
    cap = [p["capex27"]]
    for i in range(1, 10):
        if i <= 4: c = p["cap_pct"][i - 1]
        else: c = p["cap_pct"][-1] if i == 5 else p["cap_term"]
        # FY32+ : linear to terminal over FY32-34 then flat
        if 5 <= i <= 7: c = p["cap_pct"][-1] + (p["cap_term"] - p["cap_pct"][-1]) * (i - 4) / 3
        elif i > 7: c = p["cap_term"]
        cap.append(rev[i] * c)
    ocfp = [p["ocf27"] + (p["ocf_t"] - p["ocf27"]) * min(i, 4) / 4 for i in range(10)]
    fcf = [rev[i] * ocfp[i] - cap[i] - sbc * rev[i] for i in range(10)]
    nd, nds = NETDEBT0 - Q4_FCF, []
    for f in fcf:
        rate = 0.045 if nd > 0 else 0.035
        nd = nd - f + nd * rate * (1 - TAXO); nds.append(nd)
    nopat = [x * p["opm"] * (1 - TAXO) for x in rev]
    stake = (ANTH_SH * apx * (1 - TAXN) + OTHER_PRIV * p["oth"]) if stakes_on else 0.0
    pv0 = Q4_FCF / (1 + r) ** 0.25 + sum(fcf[k] / (1 + r) ** (k + 1.25) for k in range(10)) + fcf[9] * (1 + TG) / (r - TG) / (1 + r) ** 10.25
    accr = (1 + r) ** (65 / 365)  # 2026-09-30 -> 2026-12-04
    ND_SEP = NETDEBT0   # net debt at t0 (Sep 30 + capped call)
    B0 = (pv0 - ND_SEP + stake) * accr / SH
    res = {}
    for N, yrs in ((3, 3.07), (5, 5.07)):
        i = N - 1
        A = (nopat[i] * p["pe"] - nds[i] + stake) / SH
        rem = sum(fcf[k] / (1 + r) ** (k - i) for k in range(i + 1, 10)) + fcf[9] * (1 + TG) / (r - TG) / (1 + r) ** (9 - i)
        Bn = (rem - nds[i] + stake) / SH
        res[N] = dict(A=A, B=Bn, avg=(A + Bn) / 2, yrs=yrs, nd=nds[i],
                      ret=100 * (((A + Bn) / 2 / PRICE) ** (1 / yrs) - 1) if (A + Bn) > 0 else float('nan'))
    A0 = res[3]["A"] / (1 + r) ** 3.07
    return dict(rev=rev, fcf=fcf, cap=cap, nds=nds, nopat=nopat, B0=B0, A0=A0, res=res, stake=stake, ocfp=ocfp)
def run(label, scen=SCEN, r=R, verbose=True, w=None, **kw):
    rows = {}
    for k, p in scen.items():
        o = build(p, r, **kw); rows[k] = (o, max(0.0, (o["A0"] + o["B0"]) / 2))
    ww = w or {k: scen[k]["w"] for k in scen}
    wv = sum(ww[k] * rows[k][1] for k in rows)
    down = PRICE - rows["Bear"][1]
    asym = (rows["Bull"][1] - PRICE) / down if down > 0 else float('nan')
    if verbose:
        print("\n=== %s ===" % label)
        for k, (o, v) in rows.items():
            print("%s: A0 %.1f B0 %.1f value %.1f (%+.1f%%) | rev FY27/29/31 %.0f/%.0f/%.0f FCF27 %.0f FCF29 %.0f FCF31 %.0f FCF36 %.0f (%.1f%% mgn) | netdebt FY27/29/31 %.0f/%.0f/%.0f | stake(AT,other) %.0f ($%.1f/sh)" % (
                k, o["A0"], o["B0"], v, 100 * (v / PRICE - 1), o["rev"][0], o["rev"][2], o["rev"][4], o["fcf"][0], o["fcf"][2], o["fcf"][4], o["fcf"][9],
                100 * o["fcf"][9] / o["rev"][9], o["nds"][0], o["nds"][2], o["nds"][4], o["stake"], o["stake"] / SH))
        print("Q4'26E FCF (SBC-burdened) %.0f | Weighted %.1f vs price %.2f = %+.1f%% ; asymmetry %.2f:1" % (Q4_FCF, wv, PRICE, 100 * (wv / PRICE - 1), asym))
    return wv, asym, rows
wv, asym, rows = run("AS BUILT (SBC-burdened FCF, 9% discount, stakes at scenario Anthropic price)")
print("\nTargets (FY2029 / FY2031 year-end; annualised over 3.07 / 5.07 yrs from 2026-12-04)")
for k, (o, v) in rows.items():
    for N in (3, 5):
        r_ = o["res"][N]
        print("%s %dy: A %.1f  B %.1f  avg %.1f  (%+.1f%%/yr)  [net debt %.0f]" % (k, N, r_["A"], r_["B"], r_["avg"], r_["ret"], r_["nd"]))
for N, yrs in ((3, 3.07), (5, 5.07)):
    wavg = sum(SCEN[k]["w"] * rows[k][0]["res"][N]["avg"] for k in rows)
    print("Weighted avg target %dy: %.1f (%+.1f%%/yr)" % (N, wavg, 100 * ((wavg / PRICE) ** (1 / yrs) - 1)))
print("Bear scenario value vs price: %s" % ("ABOVE price (flag)" if rows["Bear"][1] > PRICE else "below price (ok)"))
# pieces
for k in SCEN:
    o = rows[k][0]
    print("%s stake per share (AT) $%.1f of value $%.1f -> operating value ex-stakes $%.1f" % (k, o["stake"] / SH, rows[k][1], rows[k][1] - o["stake"] / SH))
print("\n--- Sensitivities ---")
run("Discount 10%", r=0.10)
run("No credit for any stakes (operating only)", stakes_on=False)
run("No SBC burden (FCF as reported)", sbc=0.0)
s2 = copy.deepcopy(SCEN)
for k in s2: s2[k]["apx"] = 83.0
run("Anthropic at IPO price $83 in all scenarios", scen=s2)
s3 = copy.deepcopy(SCEN)
for k in s3: s3[k]["apx"] = 121.04
run("Anthropic at $121.04 (current) in all scenarios", scen=s3)
run("Weights 15/50/35", w={"Bear": .15, "Base": .50, "Bull": .35})
s4 = copy.deepcopy(SCEN); s4["Base"].update(ocf_t=.29, cap_term=.13, pe=29, opm=.19)
run("Base = bull steady state (OCF 29%, capex 13%, 29x, opm 19%)", scen=s4)
s5 = copy.deepcopy(SCEN)
for k in s5: s5[k]["capex27"] = 230000
run("2027 capex $230B (guide: 'meaningfully increase' from ~220B)", scen=s5)
s6 = copy.deepcopy(SCEN)
for k in s6: s6[k]["capex27"] = 330000
run("2027 capex $330B", scen=s6)
# price thresholds
print("\nPrice for weighted >= +15%%: %.1f ; for 2:1 asymmetry: P <= %.1f" % (wv / 1.15, (rows["Bull"][1] + 2 * rows["Bear"][1]) / 3))
# concentration math
SELL = 349921; AMZN_V = 522 * 254.12; AMZN_V_NEW = 522 * PRICE; U = 301 * PRICE
print("\nConcentration: vested 522 sh x 254.12 = %.0f (%.1f%% of 349,921); at 254.52 = %.0f ; unvested 301 x 254.52 = %.0f ; vested+unvested %.0f" % (AMZN_V, 100 * AMZN_V / SELL, AMZN_V_NEW, U, AMZN_V_NEW + U))
lim = .15 * SELL
print("15%% limit value %.0f ; excess %.0f (%.0f sh at %.2f) if proceeds stay in portfolio; %.0f sh if gross-of-tax proceeds leave" % (lim, AMZN_V_NEW - lim, (AMZN_V_NEW - lim) / PRICE, PRICE, (AMZN_V_NEW - lim) / .85 / PRICE))
print("Shares to sell to reach 15%% (proceeds stay): %.0f of 522 (%.0f%%)" % ((AMZN_V_NEW - lim) / PRICE, 100 * (AMZN_V_NEW - lim) / PRICE / 522))
# Tax drag illustration (cost basis unknown): drag per $1 of gain
for t in (.25, .40):
    print("Tax rate %.0f%%: each 1%% of price above vest value costs %.2f%% of sale proceeds-per-gain; on sale of 100 sh at 254.52 with gain g/sh: tax = %.2f x g x 100" % (100 * t, t, t))
# illustrative Q4 GAAP non-operating effect of Anthropic marks (accounting treatment unverified)
pref_sh, note_sh = 1640.0, 1840.0
pref_carry_ps = 92500 / pref_sh; note_fv_ps = 146200 / note_sh
for px in (83.0, 121.04):
    print("Illustrative at $%.2f: preferred mark-up pre-tax %.0f (if adjusted to price; carrying avg $%.1f/sh) ; AFS notes unrealized (OCI) %.0f (carrying $%.1f/sh)" % (
        px, pref_sh * (px - pref_carry_ps), pref_carry_ps, note_sh * (px - note_fv_ps), note_fv_ps))
