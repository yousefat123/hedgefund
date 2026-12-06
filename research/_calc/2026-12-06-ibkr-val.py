"""IBKR valuation 2026-12-06. Price $78.23 = Nasdaq close 2026-11-27 (latest VERIFIED close; 2026-12-04 close could not be verified, see report).
Per-Class-A-share basis. Method: framework 'brokers -> residual income / ROE, no FCF DCF'. Ke 12.5% (framework default for banks/brokers), terminal growth 3% (bear 2%).
Scenario assumptions are OPINION anchored to consensus (aggregator) and filings."""
P = 78.23; KE = 0.125
BV_SEP = 6215/453.1          # 13.72 parent equity per Class A share, 2026-09-30 (10-Q)
EPS_TTM, DPS = 2.62, 0.60    # GAAP TTM; dividend $0.15/qtr from Q4'26 (8-K 2026-10-15)
Q4EST = 0.74                 # consensus-implied Q4'26 (2.70 - 9M adj 1.96), aggregator-derived
BV26 = BV_SEP + Q4EST - 0.15  # Dec-26 book/share (assumes Q4 EPS = consensus-implied, $0.15 dividend)
print(f"BV/share Sep-26 {BV_SEP:.2f}; est Dec-26 {BV26:.2f}; P/B {P/BV_SEP:.2f}x")

def solve(f, lo, hi, tgt):
    for _ in range(200):
        m = (lo+hi)/2
        if f(m) < tgt: lo = m
        else: hi = m
    return m
# ---- (1) Residual-income reverse test: sustained ROE (on opening BV) for 10 yrs, payout p, terminal RI growth tg
def ri_value(roe_path, bv0, ke, tg, payout, divfix=None):
    bv, pv, eps_l = bv0, 0.0, []
    for t, roe in enumerate(roe_path, 1):
        eps = roe*bv; ri = eps - ke*bv
        pv += ri/(1+ke)**t; eps_l.append(eps)
        bv = bv + eps - payout*eps
    tv = ri*(1+tg)/(ke-tg)/(1+ke)**len(roe_path)
    return bv0 + pv + tv
print("\n== Reverse residual-income: sustained ROE that equates value to price (start BV Sep-26 13.72, payout 22%, 10y + terminal RI growth 3%) ==")
for ke in (0.09, 0.10, 0.11, 0.125):
    r = solve(lambda x: ri_value([x]*10, BV_SEP, ke, 0.03, 0.22), 0.05, 1.5, P)
    print(f"ke {ke:.1%}: implied sustained ROE {r:.1%}  (vs 9M26 ROE 20.6% parent-basis; FY25 20.4%)")
for ke in (0.09, 0.125):
    print(f"Justified P/B at ROE 20.6%, ke {ke:.1%}, g 3% (steady state) = {(0.206-0.03)/(ke-0.03):.2f}x vs actual {P/BV_SEP:.2f}x")
# ---- (2) Reverse earnings test (EPS treated as distributable = generous upper bound; retained earnings actually fund regulatory capital)
def dcf_e(e0, g, r, tg=0.03, n=10):
    pv, e = 0, e0
    for t in range(1, n+1):
        e *= 1+g; pv += e/(1+r)**t
    return pv + e*(1+tg)/(r-tg)/(1+r)**n
print("\n== Reverse earnings test (EPS as FCFE proxy, generous) ==")
for lab, e0 in (("TTM GAAP EPS 2.62", 2.62), ("FY25 EPS 2.22", 2.22), ("2026E cons 2.70", 2.70)):
    out = []
    for r in (0.09, 0.125):
        out.append(f"r={r:.1%}: {100*solve(lambda g: dcf_e(e0,g,r), -0.3, 1.0, P):.1f}%")
    print(f"{lab}: implied 10-yr EPS growth  " + "   ".join(out))
print("History: EPS CAGR FY22-25 33.3% (3 fiscal yrs); FY23-25 (2y) 25.0%; revenue CAGR FY22-25 26.5%; consensus 2027E EPS growth +22.5% (aggregator)")
# ---- (3) Scenarios
S = {
 "Bear": dict(w=.25, g=[0.02,0.036,0.07,0.06,0.05], fade=.02, tg=.02, M=14.8, note="150bp USD+non-USD cuts (-$0.38/sh), margin loans deleverage (Nov -13% m/m), DARTs normalize; EPS ~flat 2027; exit = FY23 trough P/E 14.8x"),
 "Base": dict(w=.50, g=[3.31/2.70-1,0.15,0.13,0.12,0.10], fade=.03, tg=.03, M=25.3, note="consensus 2027E 3.31 (+22.5%), then 15/13/12/10%, fade to 3%; exit = own FY-end median trailing P/E 25.3x"),
 "Bull": dict(w=.25, g=[3.50/2.70-1,0.22,0.20,0.18,0.15], fade=.03, tg=.03, M=29.9, note="accounts +30%/yr, rates hold, EPS 3.50 in 2027 then 22/20/18/15%; multiple holds at current 29.9x trailing"),
}
def path(p):
    g = list(p['g'])
    for i in range(1,6): g.append(p['g'][-1] + (p['fade']-p['g'][-1])*i/5)
    e, eps = 2.70, []
    for x in g: e *= 1+x; eps.append(e)          # eps[0]=2027 ... eps[9]=2036
    return g, eps
def run(p, ke=KE, M=None):
    M = M or p['M']; g, eps = path(p)
    # Method B = residual income with capital held proportional to earnings: BV_t = BV_{t-1}*(1+g_t)  (equity grows with the business; surplus
    # is distributable). RI_t = EPS_t - ke*BV_{t-1}. Equivalent to an FCFE DCF; framework prefers RI for brokers.
    bv = BV26; pv = 0
    for t, e in enumerate(eps, 1):
        ri = e - ke*bv; pv += ri/(1+ke)**t; bv *= 1+g[t-1]
    B0 = BV26 + pv + ri*(1+p['tg'])/(ke-p['tg'])/(1+ke)**10
    divs = [0.22*e for e in eps]   # cash dividends to Class A (policy ~22% of EPS; Method A only)
    out = dict(eps=eps, g=g, B0=B0)
    for N in (3,5):
        fvdiv = sum(divs[i]*(1+ke)**(N-1-i) for i in range(N))  # divs reinvested at ke, FV at year N (diversion: excluded from price target below)
        A = eps[N-1]*M                                          # price target (ex-dividends)
        B = B0*(1+ke)**N - fvdiv
        out[N] = (A, B)
    pvdiv3 = sum(divs[i]/(1+ke)**(i+1) for i in range(3))
    out['A_pv'] = out[3][0]/(1+ke)**3 + pvdiv3
    out['val'] = (out['A_pv'] + B0)/2
    return out
res = {k: run(p) for k,p in S.items()}
print(f"\n== Scenarios (per Class A share; ke {KE:.1%}; Method A = yr-3 (FY2029) EPS x exit P/E, PV'd + PV dividends; Method B = residual income; value = avg(A,B)) ==")
for k,r in res.items():
    p = S[k]
    print(f"{k} w={p['w']:.0%}: {p['note']}")
    print("   EPS 2027-31: " + ", ".join(f"{x:.2f}" for x in r['eps'][:5]) + f"  (CAGR 26E-29E {(r['eps'][2]/2.70)**(1/3)-1:.1%}); exit {p['M']}x")
    print(f"   A_pv ${r['A_pv']:.2f}   B (RI) ${r['B0']:.2f}   scenario value ${r['val']:.2f}  ({r['val']/P-1:+.0%} vs price)")
    for N in (3,5):
        a,b = r[N]; av=(a+b)/2
        print(f"   {N}y target: A ${a:.2f} ({(a/P)**(1/N)-1:+.1%}/yr)  B ${b:.2f} ({(b/P)**(1/N)-1:+.1%}/yr)  avg ${av:.2f} ({(av/P)**(1/N)-1:+.1%}/yr ex-div)")
W = sum(S[k]['w']*res[k]['val'] for k in S)
bear, bull = res['Bear']['val'], res['Bull']['val']
print(f"\nWeighted value ${W:.2f} vs price ${P} = {W/P-1:+.1%}")
print(f"Bear ${bear:.2f} (below price: {'YES' if bear<P else 'NO - FLAG'}), Bull ${bull:.2f}; asymmetry (bull-price)/(price-bear) = {(bull-P)/(P-bear):.2f}:1")
for N in (3,5):
    wt = sum(S[k]['w']*sum(res[k][N])/2 for k in S)
    print(f"Weighted {N}y target ${wt:.2f} ({(wt/P)**(1/N)-1:+.1%}/yr ex-div)")
print("A-only weighted:", f"{sum(S[k]['w']*res[k]['A_pv'] for k in S):.2f}", " B-only weighted:", f"{sum(S[k]['w']*res[k]['B0'] for k in S):.2f}")
print("\n== Sensitivities ==")
for ke in (0.09, 0.10, 0.11, 0.125):
    rr = {k: run(p, ke=ke) for k,p in S.items()}
    Wk = sum(S[k]['w']*rr[k]['val'] for k in S)
    print(f"ke {ke:.1%}: bear {rr['Bear']['val']:.1f} base {rr['Base']['val']:.1f} bull {rr['Bull']['val']:.1f} weighted {Wk:.1f} ({Wk/P-1:+.0%}) asym {(rr['Bull']['val']-P)/(P-rr['Bear']['val']) if P>rr['Bear']['val'] else float('nan'):.2f}:1")
rr = {k: run(p, ke=0.09) for k,p in S.items()}
print("  at ke 9% Method A only weighted:", f"{sum(S[k]['w']*rr[k]['A_pv'] for k in S):.1f}")
# spec-literal: base multiple at median, bear at low end, bull at current
# alt weights
for w in ((.30,.50,.20),(.20,.50,.30)):
    Wx = sum(wi*res[k]['val'] for wi,k in zip(w,('Bear','Base','Bull')))
    print(f"weights {w}: weighted {Wx:.1f} ({Wx/P-1:+.0%})")
# base with bull-multiple everywhere (no de-rating)
cm = {k: run(p, M=29.9)['val'] for k,p in S.items()}
Wc = sum(S[k]['w']*cm[k] for k in S); print(f"No-de-rating (all exit 29.9x): weighted {Wc:.1f} ({Wc/P-1:+.0%}); bear {cm['Bear']:.1f}")
# what base EPS growth justifies price at ke 12.5% in Method A (3y IRR)
irr = lambda tgt: tgt
for k in S:
    a = res[k][3][0]; d = sum(0.22*res[k]['eps'][i] for i in range(3))
    print(f"{k}: 3y price-only IRR from $78.23: {(a/P)**(1/3)-1:+.1%}; incl. dividends approx {((a+d)/P)**(1/3)-1:+.1%}")
# harsher bear check
hb = dict(S['Bear']); hb.update(g=[-0.05,0.0,0.03,0.04,0.04], M=12.0)
rh = run(hb); print(f"Harsh bear (EPS -5% 2027, 12x): value {rh['val']:.1f}; weighted w/ harsh bear {0.25*rh['val']+0.5*res['Base']['val']+0.25*bull:.1f}")

# ---- Method-A-only view (what you get if the terminal-fade Method B is ignored) ----
a = {k: res[k]['A_pv'] for k in S}
Wa = sum(S[k]['w']*a[k] for k in S)
print(f"\nMethod-A-only (ke 12.5%): bear {a['Bear']:.1f} base {a['Base']:.1f} bull {a['Bull']:.1f} weighted {Wa:.1f} ({Wa/P-1:+.1%}); asymmetry {(a['Bull']-P)/(P-a['Bear']):.2f}:1")
for ke in (0.09,0.10):
    rr = {k: run(p, ke=ke)['A_pv'] for k,p in S.items()}
    Wk = sum(S[k]['w']*rr[k] for k in S)
    print(f"Method-A-only ke {ke:.0%}: bear {rr['Bear']:.1f} base {rr['Base']:.1f} bull {rr['Bull']:.1f} weighted {Wk:.1f} ({Wk/P-1:+.1%}); asymmetry {(rr['Bull']-P)/(P-rr['Bear']):.2f}:1")
# price-target asymmetry (3y, undiscounted, method A): (bull3 - P)/(P - bear3)
b3, u3 = res['Bear'][3][0], res['Bull'][3][0]
print(f"3y undiscounted Method-A targets: bear {b3:.1f} base {res['Base'][3][0]:.1f} bull {u3:.1f}; asymmetry {(u3-P)/(P-b3):.2f}:1")
print("Spec-literal summary: framework asymmetry = (bull value - price)/(price - bear value) uses scenario VALUE (avg A,B): see above.")
