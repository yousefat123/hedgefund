# MU valuation. $B unless noted. Price = verified close 2026-12-04 (StockAnalysis stored copy; Dec-3 close 761.10 cross-verified by 2nd source).
P=727.08; SH=1.147            # diluted shares (B), Q4 FY26 GAAP diluted wtd (PR). 10-K cover basic 1.131B (2026-10-02)
MC=P*SH; CASH=73.48; DEBT=5.179; DEP=12.895   # PR: cash+inv+restricted; debt; noncurrent customer contract liabilities (repay 2029-31) -> debt-like
NC=CASH-DEBT-DEP; EV=MC-NC; R=0.09; TG=0.03; TAX=0.155; NWC=0.20
print(f"mcap {MC:,.1f}B ; net cash {CASH-DEBT:.1f}B ; net cash after deposits {NC:.1f}B ; EV {EV:,.1f}B (EV w/o deposit adj {MC-(CASH-DEBT):,.1f})")
def dcf(f0,g,n=10):
    v=0;f=f0
    for t in range(1,n+1): f*=1+g; v+=f/(1+R)**t
    return v+f*(1+TG)/(R-TG)/(1+R)**n
def implied(f0,target=EV):
    lo,hi=-.5,3.0
    for _ in range(200):
        m=(lo+hi)/2
        if dcf(f0,m)<target: lo=m
        else: hi=m
    return m
print("\n== Reverse DCF (EV target, 9%, tg 3%, 10y constant growth) ==")
bases={"PEAK: FY26/TTM FCF (OCF-capex) 58.963":58.963,
 "PEAK after SBC 57.630":57.630,
 "Q4 FY26 annualised FCF (32.863x4) -- run-rate, informational":32.863*4,
 "MID-CYCLE alt: 5y cumulative-weighted FCF margin 23.9pct x FY26 rev 133.2 = %.1f"%(0.2387*133.188):0.2387*133.188,
 "MID-CYCLE (L12 base): 5y avg annual FCF FY22-26 = 11.550":11.550,
 "MID-CYCLE after SBC 10.700":10.700}
imp={}
for k,v in bases.items():
    imp[k]=implied(v); print(f"  {k:92s} implied g {imp[k]*100:6.1f}%  FCF yield on EV {v/EV*100:5.1f}%  EV/FCF {EV/v:5.1f}x")
print("History: rev CAGR 3y (FY23->26, trough base) 104.6%; 4y FY22->26 44.3%; FCF/sh 3y n/a (FY23 FCF negative); 4y FY22->26 ~107%")
gm=imp["MID-CYCLE (L12 base): 5y avg annual FCF FY22-26 = 11.550"]
print(f"  L12 mid-cycle implied {gm*100:.1f}% vs 4y rev CAGR 44.3% -> ratio {gm/0.443:.2f} ; vs 3y 104.6% -> {gm/1.046:.2f}")
# What FCF is needed? solve flat-FCF base for g=3% (price = steady state)
for g in (0.0,0.03,0.05):
    # base f0 s.t. dcf(f0,g)=EV
    f0=EV/dcf(1.0,g); print(f"  FCF base required for implied g={g*100:.0f}%: {f0:.1f}B  (= {f0/58.963*100:.0f}% of TTM FCF; {f0/133.188*100:.0f}% of FY26 rev)")

print("\n== Scenarios (opinion; consensus = StockAnalysis FY27E rev 274.8 / EPS 174.62 (43 analysts), FY28 EPS 203.89 (Yahoo/Zacks), GM FY27 86.9, FY28 85.2, FY29 76.3, FY30 64.6) ==")
S={'Bear':dict(w=.25,rev=[212,150,90,80,95],m=[.78,.55,.25,.18,.28],cx=[52,45,32,28,30],da=[12,16,19,21,22],tm=.08,pe=9),
   'Base':dict(w=.50,rev=[270,290,250,220,220],m=[.84,.80,.68,.58,.52],cx=[55,65,55,45,42],da=[12,17,21,24,25],tm=.16,pe=11),
   'Bull':dict(w=.25,rev=[300,380,400,400,420],m=[.86,.84,.78,.72,.68],cx=[60,85,90,85,80],da=[12,18,24,29,33],tm=.28,pe=13)}
res={}; prev0=133.188
for n,s in S.items():
    rev=s['rev']; prev=prev0; fcf=[];eps=[]
    for i in range(5):
        ebit=rev[i]*s['m'][i]; nopat=ebit*(1-TAX)
        f=nopat+s['da'][i]-s['cx'][i]-NWC*(rev[i]-prev); prev=rev[i]
        fcf.append(f); eps.append(nopat/SH)
    tv_f=rev[4]*s['tm']*(1+TG)
    def dcf_at(N):
        pv=sum(fcf[t]/(1+R)**(t+1-N) for t in range(N,5)); tv=tv_f/(R-TG)/(1+R)**(5-N)
        return pv+tv
    cum=lambda N:sum(fcf[:N])
    mid_eps=sum(eps)/5
    A0=(mid_eps*s['pe'])+NC/SH
    B0=(dcf_at(0)+NC)/SH
    A={N:mid_eps*s['pe']+(NC+cum(N))/SH for N in (3,5)}
    B={N:(dcf_at(N)+NC+cum(N))/SH for N in (3,5)}
    val=(A0+B0)/2; t={N:(A[N]+B[N])/2 for N in (3,5)}
    res[n]=dict(w=s['w'],val=val,A0=A0,B0=B0,A=A,B=B,t=t)
    print(f"\n{n} w={s['w']:.0%}  rev FY27-31 {rev}  EBIT m {s['m']}  terminal FCF m {s['tm']:.0%}  exit P/E {s['pe']}x on mid-cycle EPS")
    print(f"  EPS FY27-31 {[round(x,1) for x in eps]}  (consensus FY27 174.6 / FY28 203.9); mid-cycle EPS (5y avg) {mid_eps:.1f}")
    print(f"  FCF FY27-31 {[round(x,1) for x in fcf]} ; cum3 {cum(3):.0f} cum5 {cum(5):.0f}")
    print(f"  A (mid-cycle EPS x PE + net cash/sh): today {A0:.0f} ; yr3 {A[3]:.0f} ; yr5 {A[5]:.0f}")
    print(f"  B (5y explicit + terminal DCF 9%/3%): today {B0:.0f} ; yr3 {B[3]:.0f} ; yr5 {B[5]:.0f}")
    print(f"  scenario value today {val:.0f} ({(val/P-1)*100:+.0f}% vs {P}) | DCF leg {'ABOVE' if B0>P else 'below'} price, A leg {'ABOVE' if A0>P else 'below'} price")
    for N in (3,5): print(f"  yr{N} target {t[N]:.0f} -> {((t[N]/P)**(1/N)-1)*100:+.1f}%/yr (div ~0.15x4/P = {0.6/P*100:.2f}% not added)")
W=sum(r['w']*r['val'] for r in res.values())
bear,base,bull=[res[k]['val'] for k in ('Bear','Base','Bull')]
print(f"\nWEIGHTED value {W:.0f} vs price {P} -> {(W/P-1)*100:+.1f}% ; A-only {sum(r['w']*r['A0'] for r in res.values()):.0f} ; B-only {sum(r['w']*r['B0'] for r in res.values()):.0f}")
print(f"BEAR value {bear:.0f} is {'ABOVE' if bear>P else 'below'} price ({(bear/P-1)*100:+.0f}%)  | bear A {res['Bear']['A0']:.0f} B {res['Bear']['B0']:.0f}")
asym=(bull-P)/(P-bear) if P>bear else float('inf')
print(f"Asymmetry (bull {bull:.0f} - P)/(P - bear {bear:.0f}) = {asym:.2f}:1")
for N in (3,5):
    Wt=sum(r['w']*r['t'][N] for r in res.values()); print(f"Weighted yr{N} target {Wt:.0f} ({((Wt/P)**(1/N)-1)*100:+.1f}%/yr); bear {res['Bear']['t'][N]:.0f} base {res['Base']['t'][N]:.0f} bull {res['Bull']['t'][N]:.0f}")
print("Pass price at +15pct and 2:1 -> price<= weighted/1.15 = %.0f ; 2:1 price=(bull+2*bear)/3 = %.0f"%(W/1.15,(bull+2*bear)/3))
print("Weights sens:")
for w in ((.35,.45,.20),(.40,.40,.20),(.20,.50,.30),(.33,.34,.33)):
    Wx=w[0]*bear+w[1]*base+w[2]*bull; print("  ",w,"-> %.0f (%+.0f%%)"%(Wx,(Wx/P-1)*100))
# haircut sensitivity: exit P/E +-2, NWC
print("Bear/base/bull A-leg P/E sens (A0 with PE +/-2):")
# lab verdict
print("Lab verdict:", "SELL/AVOID" if W/P-1<-.20 else ("BUY" if (W/P-1>=.15 and asym>=2) else ("HOLD (asym short)" if W/P-1>=.15 else "HOLD")))
# Multiples
print("\n== Multiples ==")
print(f"Trailing GAAP P/E (FY26 GAAP EPS 74.33): {P/74.33:.1f}x ; non-GAAP 75.52: {P/75.52:.1f}x ; fwd (cons FY27 174.62) {P/174.62:.1f}x ; FY28 203.89 {P/203.89:.1f}x")
print(f"5y avg NI FY22-26 19.43B / 1.147 = EPS {19.428/SH:.1f} -> P/E on mid-cycle EPS {P/(19.428/SH):.0f}x (own fwd P/E median FY-end FY22-26 aggregator: 11.93x)")
print(f"EV/Sales FY26 {EV/133.188:.1f}x ; EV/FCF TTM {EV/58.963:.1f}x ; FY27E cons rev 274.8 -> EV/Sales {EV/274.8:.1f}x")
print("Peers (StockAnalysis): SNDK fwd P/E 2.78 (2026-11-27), EV/FCF 5.18; WDC fwd 10.96, EV/FCF 27.5, EV/Sales 8.13 (2026-12-04). MU own FY-end: fwd P/E 11.93/203/12.78/10.15/6.64 (FY22-26), EV/Sales 1.92/5.10/4.41/3.76/7.95")
# P&L vs cost
sh=7; cost=678.94; print(f"\n== Position == cost {sh*cost:,.2f} ; value @727.08 {sh*P:,.2f} ; unrealised {sh*(P-cost):,.2f} ({(P/cost-1)*100:+.1f}%) ; 25% tax on gain if sold now ~ {max(0,sh*(P-cost))*.25:,.2f} (ILS FX/indexation ignored)")
print(f"  @ weighted value: {sh*W:,.0f}; at bear {sh*bear:,.0f}; at bull {sh*bull:,.0f}. Breakeven vs cost: {(cost/P-1)*100:+.1f}%")
print(f"  Price vs 52w high 1,213.56 (2026-06-25 close): {(P/1213.56-1)*100:.1f}%")
