"""PYPL valuation 2026-12-06. Price $57.51 = Nasdaq close 2026-12-04 (StockAnalysis daily history, single source for 12-04; retrieved 2026-12-05).
Inputs from 2026-12-06-pypl-fin.py. Scenario assumptions are OPINION, anchored to management guidance (labeled). Discount 9%, TG 3% (bear 2%)."""
PRICE, SH = 57.51, 846.0
NETDEBT = 135.0                       # debt 13,472 - cash/inv ex-strategic 13,337
MCAP = PRICE * SH; EV = MCAP + NETDEBT
R = 0.09
REV0 = 34295.0
FCF_TTM, SBC_TTM, FCF_FY25 = 6299.0, 977.0, 5564.0
FCF_POST = FCF_TTM - SBC_TTM          # 5322 (SBC treated as a cost)
M0 = FCF_POST / REV0
DIV = 0.56                            # $/share/yr (4 x $0.14)

def dcf_const(f0, g, n=10, r=R, tg=0.03):
    pv, f = 0.0, f0
    for t in range(1, n + 1):
        f *= 1 + g; pv += f / (1 + r) ** t
    return pv + f * (1 + tg) / (r - tg) / (1 + r) ** n
def solve(f0, target, r=R, tg=0.03):
    lo, hi = -0.6, 1.5
    for _ in range(200):
        m = (lo + hi) / 2
        if dcf_const(f0, m, r=r, tg=tg) < target: lo = m
        else: hi = m
    return m

print("mcap %.0f EV %.0f ; FCF margin after SBC %.2f%%" % (MCAP, EV, 100 * M0))
print("\n=== Reverse DCF: constant 10-yr FCF growth that equates DCF to EV (TG 3%) ===")
bases = [("GAAP FCF TTM 6,299", FCF_TTM), ("FY25 GAAP FCF 5,564", FCF_FY25), ("TTM FCF after SBC 5,322 (primary, SBC as cost)", FCF_POST),
         ("FY25 FCF after SBC 4,562", FCF_FY25 - 1002), ("mgmt-adjusted TTM 7,694 (reference only)", 7694.0)]
for k, f in bases:
    print("%-52s 9%%: %6.2f%%   10%%: %6.2f%%   (TG 2%%, 9%%: %6.2f%%)" % (k, 100 * solve(f, EV), 100 * solve(f, EV, 0.10), 100 * solve(f, EV, 0.09, 0.02)))
print("History: FCF/share CAGR FY22-25 9.23%%; FCF CAGR 2.90%%; revenue CAGR 6.43%%. Half of FCF/sh hist = %.2f%%" % (9.23 / 2))
# what if FCF after SBC reverts to FY25 level and stays flat forever
print("Flat-forever check: FCF after SBC / (r - 0) = %.0f vs EV %.0f ; implied perpetual g at 9%%: %.2f%%" % (FCF_POST / R, EV, 100 * (R - FCF_POST / EV)))

# ---------------- scenarios ----------------
S = {
 "Bear": dict(w=.25, g=[-.01, -.01, 0.0, .01, .01], gfade=.02, m=[.14, .13, .12, .12, .115], mt=.115, M=7.5, tg=.02, payout=.60),
 "Base": dict(w=.50, g=[.02, .035, .04, .04, .04], gfade=.035, m=[.155, .16, .165, .165, .165], mt=.165, M=10.5, tg=.03, payout=.85),
 "Bull": dict(w=.25, g=[.04, .05, .06, .06, .06], gfade=.04, m=[.17, .18, .185, .19, .19], mt=.19, M=13.0, tg=.03, payout=.85),
}
CAP = 0.08
def path(p):
    g = list(p['g']); 
    for i in range(1, 6): g.append(p['g'][-1] + (p['gfade'] - p['g'][-1]) * i / 5)
    m = list(p['m']) + [p['mt']] * 5
    rev, cur = [], REV0
    for x in g: cur *= 1 + x; rev.append(cur)
    return rev, [rev[i] * m[i] for i in range(10)]
def run(p, M=None):
    M = M or p['M']
    rev, fcf = path(p)
    shrink = min(p['payout'] / M, CAP)
    sh = [SH * (1 - shrink) ** (t + 1) for t in range(10)]
    # Method B: 10-yr DCF today
    pv = sum(fcf[t] / (1 + R) ** (t + 1) for t in range(10)) + fcf[9] * (1 + p['tg']) / (R - p['tg']) / (1 + R) ** 10
    B0 = (pv - NETDEBT) / SH
    out = dict(rev=rev, fcf=fcf, shrink=shrink, B0=B0, sh=sh)
    for N in (3, 5):
        A = fcf[N - 1] / sh[N - 1] * M
        Bn = B0 * (1 + R) ** N - DIV * ((1 + R) ** N - 1) / R
        out[N] = (A, Bn)
    out['A_pv'] = out[3][0] / (1 + R) ** 3
    out['val'] = (out['A_pv'] + B0) / 2
    return out
res = {k: run(p) for k, p in S.items()}
print("\n=== Scenarios (FCF after SBC; opinion assumptions anchored to guidance) ===")
for k, r in res.items():
    p = S[k]
    print(f"{k}: w={p['w']:.0%} exit mult {p['M']}x ; rev yr3 {r['rev'][2]:.0f} yr5 {r['rev'][4]:.0f} ; FCF-SBC yr1 {r['fcf'][0]:.0f} yr3 {r['fcf'][2]:.0f} yr5 {r['fcf'][4]:.0f} yr10 {r['fcf'][9]:.0f} ; "
          f"net share shrink {100*r['shrink']:.1f}%/yr -> sh yr3 {r['sh'][2]:.0f} yr5 {r['sh'][4]:.0f} ; FCF/sh yr3 {r['fcf'][2]/r['sh'][2]:.2f} (today {FCF_POST/SH:.2f})")
    print(f"   Method A (yr3 FCF/sh x mult) yr3 ${r[3][0]:.2f} -> PV ${r['A_pv']:.2f} ; Method B DCF today ${r['B0']:.2f} ; scenario value (avg A_pv,B) ${r['val']:.2f}")
    for N in (3, 5):
        a, b = r[N]
        print(f"   {N}-yr target: A ${a:.2f} ({100*((a/PRICE)**(1/N)-1):+.1f}%/yr)  B ${b:.2f} ({100*((b/PRICE)**(1/N)-1):+.1f}%/yr)  avg ${(a+b)/2:.2f} ({100*(((a+b)/2/PRICE)**(1/N)-1):+.1f}%/yr)")
W = sum(S[k]['w'] * res[k]['val'] for k in S)
print(f"\nWeighted value ${W:.2f} vs price ${PRICE} = {100*(W/PRICE-1):+.1f}%")
bear, bull = res['Bear']['val'], res['Bull']['val']
den = PRICE - bear
print(f"Bear ${bear:.2f}  Bull ${bull:.2f}  Asymmetry (bull-price)/(price-bear) = " + (f"{(bull-PRICE)/den:.2f}:1" if den > 0 else f"n/a (bear {bear:.2f} >= price; downside leg <= 0)"))
# weighted 3y and 5y targets (avg of A,B)
for N in (3, 5):
    wt = sum(S[k]['w'] * (res[k][N][0] + res[k][N][1]) / 2 for k in S)
    print(f"Weighted {N}-yr target ${wt:.2f} ({100*((wt/PRICE)**(1/N)-1):+.1f}%/yr ex-dividends)")
# Stress: bear on the Method-B-only and a harsher bear
print("\n=== Sensitivities ===")
print("Method A only weighted (PV): %.2f ; Method B only weighted: %.2f" % (sum(S[k]['w'] * res[k]['A_pv'] for k in S), sum(S[k]['w'] * res[k]['B0'] for k in S)))
hb = dict(S['Bear']); hb.update(g=[-.03, -.03, -.02, 0, 0], m=[.13, .11, .10, .10, .10], mt=.10, M=6.0)
rh = run(hb); print("Harsh bear (rev -3,-3,-2 pct; margin to 10 pct; 6.0x): value $%.2f (A_pv %.2f, B %.2f)" % (rh['val'], rh['A_pv'], rh['B0']))
W2 = .25 * rh['val'] + .5 * res['Base']['val'] + .25 * res['Bull']['val']
print("  weighted with harsh bear: $%.2f (%+.1f%%); asymmetry %.2f:1" % (W2, 100 * (W2 / PRICE - 1), (bull - PRICE) / (PRICE - rh['val']) if PRICE > rh['val'] else float('nan')))
# spec-literal multiples: base = 5y median year-end P/FCF 15.7x (pre-SBC; aggregator) -> post-SBC equiv = 15.7*FCF_TTM/FCF_POST ; bull = current post-SBC multiple
post_equiv = 15.7 * FCF_TTM / FCF_POST; cur = EV / FCF_POST
print("Spec-literal: base mult %.1fx (5y median 15.7x pre-SBC, post-SBC equiv), bear 9.8x pre -> %.1fx, bull = current %.1fx" % (post_equiv, 9.8 * FCF_TTM / FCF_POST, cur))
rb = run(S['Base'], M=post_equiv); rbear = run(S['Bear'], M=9.8 * FCF_TTM / FCF_POST); rbull = run(S['Bull'], M=cur)
W3 = .25 * rbear['val'] + .5 * rb['val'] + .25 * rbull['val']
print("  spec-literal weighted $%.2f (%+.1f%%) [bear %.2f base %.2f bull %.2f]  -> not relied on (median reflects 2021-23 growth regime)" % (W3, 100 * (W3 / PRICE - 1), rbear['val'], rb['val'], rbull['val']))
# no-rerate: all scenarios at current multiple
cm = {k: run(S[k], M=cur)['val'] for k in S}
W4 = sum(S[k]['w'] * cm[k] for k in S)
print("No-rerate (all exit at current %.1fx): weighted $%.2f (%+.1f%%) [%s]" % (cur, W4, 100 * (W4 / PRICE - 1), ", ".join(f"{k} {v:.2f}" for k, v in cm.items())))
# buyback-off check: shrink 0
print("Buybacks cut to 40 pct payout, base only: value $%.2f" % run(dict(S['Base'], payout=.40))['val'])

# ---- extra sensitivities ----
print("\n=== Discount-rate / terminal grid: Base scenario Method B DCF value per share today ===")
rev, fcf = path(S['Base'])
for r_ in (.09, .10, .11):
    row = []
    for tg_ in (.02, .03):
        pv = sum(fcf[t] / (1 + r_) ** (t + 1) for t in range(10)) + fcf[9] * (1 + tg_) / (r_ - tg_) / (1 + r_) ** 10
        row.append("TG %.0f%%: $%.2f" % (100 * tg_, (pv - NETDEBT) / SH))
    print("r=%.0f%%  " % (100 * r_) + "   ".join(row))
# Loans-held-for-investment funding normalization (investing activities, outside FCF): 9M26 net = 12,322 - 11,662 = 660
HFI9 = 12322 - 11662; HFI_ann = HFI9 * 4 / 3
print("\nHFI loan net funding 9M26 %d (annualized %.0f; ANNUALIZATION = sensitivity only). 9M25 net = %d (inflow)" % (HFI9, HFI_ann, 15904 - 15945))
fpost_c = FCF_POST - HFI_ann
print("Conservative normalized FCF after SBC and after net HFI loan funding: %.0f (%.2f%% of rev)" % (fpost_c, 100 * fpost_c / REV0))
print("  reverse-DCF implied growth (9%%): %.2f%% ; FCF yield %.1f%%" % (100 * solve(fpost_c, EV), 100 * fpost_c / MCAP))
# rerun scenarios scaled to conservative base margin (scale margins by ratio)
ratio = fpost_c / FCF_POST
sc = {k: dict(S[k], m=[x * ratio for x in S[k]['m']], mt=S[k]['mt'] * ratio) for k in S}
rc = {k: run(sc[k]) for k in S}
Wc = sum(S[k]['w'] * rc[k]['val'] for k in S)
print("  scenarios scaled by %.3f: bear %.2f base %.2f bull %.2f -> weighted $%.2f (%+.1f%%), asymmetry %s" % (
    ratio, rc['Bear']['val'], rc['Base']['val'], rc['Bull']['val'], Wc, 100 * (Wc / PRICE - 1),
    ("%.2f:1" % ((rc['Bull']['val'] - PRICE) / (PRICE - rc['Bear']['val']))) if PRICE > rc['Bear']['val'] else "n/a"))
# alt weights
for w in ((.30, .50, .20), (.40, .40, .20)):
    Wx = w[0] * res['Bear']['val'] + w[1] * res['Base']['val'] + w[2] * res['Bull']['val']
    Wh = w[0] * rh['val'] + w[1] * res['Base']['val'] + w[2] * res['Bull']['val']
    print("weights bear/base/bull %s: weighted $%.2f (%+.1f%%); with harsh bear $%.2f (%+.1f%%)" % (w, Wx, 100 * (Wx / PRICE - 1), Wh, 100 * (Wh / PRICE - 1)))
# Method A only, conservative (the lower method) for the 3 scenarios
print("Method-A-only (PV) values: " + ", ".join("%s %.2f" % (k, res[k]['A_pv']) for k in S) + " -> weighted %.2f (%+.1f%%)" % (sum(S[k]['w'] * res[k]['A_pv'] for k in S), 100 * (sum(S[k]['w'] * res[k]['A_pv'] for k in S) / PRICE - 1)))
# Market-implied multiple/margin: what yr-3 FCF/share x 10.5x equals today's price (no PV)?
print("Break-even: yr3 value equals price today if yr3 FCF/sh x 10.5 = %.2f -> FCF/sh %.2f vs today %.2f" % (PRICE, PRICE / 10.5, FCF_POST / SH))
