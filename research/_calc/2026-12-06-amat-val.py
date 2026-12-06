# AMAT valuation: reverse DCF + scenarios. $M unless noted. Price = last VERIFIED close 2026-11-27 (322.04).
PRICE=322.04; SH=798; MCAP=PRICE*SH; NC=7563; EV=MCAP-NC; R=0.09; TG=0.03
print(f"mcap {MCAP:,.0f} EV {EV:,.0f}")
def dcf(f0,g,n=10):
    v=0;f=f0
    for t in range(1,n+1): f*=1+g; v+=f/(1+R)**t
    return v+f*(1+TG)/(R-TG)/(1+R)**n
def implied(f0,target=EV):
    lo,hi=-.5,1.0
    for _ in range(200):
        m=(lo+hi)/2
        if dcf(f0,m)<target: lo=m
        else: hi=m
    return m
rev26=34446; avg_fs=0.204  # 5y avg FCF-after-SBC margin FY22-26 (fin script)
bases={"FY26/TTM FCF (OCF-capex) 6,196":6196,"FY26 FCF after SBC 5,477":5477,"FY25 FCF after SBC 5,030":5030,
 "FY26 FCF after SBC, ex-working-capital build 7,413":7413,
 "MID-CYCLE: FY26 rev 34,446 x 5y avg FCF-SBC margin 20.4%% = %.0f (L12 base)"%(rev26*avg_fs):rev26*avg_fs,
 "Sens: mid-cycle rev 38,000 x 20.4%":38000*avg_fs}
print("\nReverse DCF (EV target, 9%, tg 3%, 10y constant growth, year-1 = base x (1+g))")
for k,v in bases.items(): print(f"  {k:78s} implied g {implied(v)*100:5.1f}%  FCF/EV {v/EV*100:.1f}%")
print("Hist: rev CAGR 3y 9.1%; FCF/sh CAGR 3y -4.8%; FCF-SBC/sh -6.6%")

# Scenarios. Revenue FY27,28,29 ($B) then growth g45 for FY30,31; op margin; FCF-after-SBC margin; exit fwd P/E on mid-cycle EPS
TAX=0.13; NETINT=0.12  # net interest: income ~0.40B (9mo 297M x4/3, 10-Q) - expense 0.274B
SHR=-0.011            # annual share count change (diluted 808->799 FY25->26 = -1.1%)
S={'Bear':dict(w=.25,rev=[40.0,33.0,30.0],g45=.03,om=.26,fm=.17,pe=13.2),
   'Base':dict(w=.50,rev=[47.65,53.0,50.0],g45=.05,om=.32,fm=.204,pe=17.3),
   'Bull':dict(w=.25,rev=[49.5,58.0,62.0],g45=.06,om=.35,fm=.24,pe=21.0)}
res={}
for n,s in S.items():
    rev=s['rev']+[s['rev'][2]*(1+s['g45']),s['rev'][2]*(1+s['g45'])**2]
    shs=[SH*(1+SHR)**t for t in range(1,6)]
    fcf=[r*1000*s['fm'] for r in rev]
    # mid-cycle EPS = cycle-average revenue over window x scenario op margin
    def eps_mid(yr):
        avg=sum(rev[:yr])/yr*1000
        ni=(avg*s['om']+NETINT*1000)*(1-TAX); return ni/shs[yr-1]
    e3,e5=eps_mid(3),eps_mid(5)
    A3,A5=e3*s['pe'],e5*s['pe']; A0=A3/(1+R)**3
    # DCF: FY27-31 explicit, FY32-36 growth fades linearly to TG
    f=fcf[:]; gl=f[4]/f[3]-1
    for t in range(5,10): f.append(f[-1]*(1+gl+(TG-gl)*(t-4)/6))
    def Bat(yr):
        pv=sum(f[t]/(1+R)**(t+1-yr) for t in range(yr,10)); tv=f[9]*(1+TG)/(R-TG)/(1+R)**(10-yr)
        return pv+tv+NC
    B0=(sum(f[t]/(1+R)**(t+1) for t in range(10))+f[9]*(1+TG)/(R-TG)/(1+R)**10+NC)/SH
    B3,B5=Bat(3)/shs[2],Bat(5)/shs[4]
    val=(A0+B0)/2
    t3,t5=(A3+B3)/2,(A5+B5)/2
    res[n]=dict(w=s['w'],val=val,A0=A0,B0=B0,A3=A3,B3=B3,A5=A5,B5=B5,t3=t3,t5=t5)
    print(f"\n{n} w={s['w']:.0%}: rev FY27-31 {[round(x,1) for x in rev]} $B; opm {s['om']:.0%}; FCF-SBC margin {s['fm']:.1%}; FCF-SBC FY27-29 {[round(x/1000,1) for x in fcf[:3]]} $B")
    print(f"  mid-cycle EPS yr3 {e3:.2f} (avg rev FY27-29 {sum(rev[:3])/3:.1f}B) yr5 {e5:.2f}; exit P/E {s['pe']}x; shares yr3 {shs[2]:.0f}")
    print(f"  A (EPS x PE): today(disc) {A0:.0f}; yr3 {A3:.0f}; yr5 {A5:.0f}")
    print(f"  B (DCF 9%/3%): today {B0:.0f}; yr3 {B3:.0f}; yr5 {B5:.0f}")
    print(f"  scenario value today {val:.0f} ({(val/PRICE-1)*100:+.0f}% vs price); DCF leg {'ABOVE' if B0>PRICE else 'below'} price; A leg {'ABOVE' if A0>PRICE else 'below'} price")
    for yr,t in ((3,t3),(5,t5)): print(f"  yr{yr} target avg(A,B) {t:.0f}: CAGR from price {((t/PRICE)**(1/yr)-1)*100:+.1f}% (+div ~1.0%/yr: yield {0.53*4/PRICE*100:.2f}%)")
W=sum(r['w']*r['val'] for r in res.values())
print(f"\nWEIGHTED value today {W:.1f} vs price {PRICE} -> {(W/PRICE-1)*100:+.1f}%")
print("  A-only %.0f ; B-only %.0f"%(sum(r['w']*r['A0'] for r in res.values()),sum(r['w']*r['B0'] for r in res.values())))
bear,base,bull=[res[k]['val'] for k in ('Bear','Base','Bull')]
print(f"Asymmetry (bull {bull:.0f}-P)/(P-bear {bear:.0f}) = {(bull-PRICE)/(PRICE-bear):.2f}:1")
for yr in (3,5):
    Wt=sum(r['w']*r[f't{yr}'] for r in res.values()); a=(res['Bull'][f't{yr}']-PRICE)/(PRICE-res['Bear'][f't{yr}'])
    print(f"Weighted yr{yr} target {Wt:.0f} ({((Wt/PRICE)**(1/yr)-1)*100:+.1f}%/yr); asymmetry on yr{yr} targets {a:.2f}:1")
print("Pass prices: weighted/1.15 = %.0f ; 2:1 asymmetry price = (bull+2*bear)/3 = %.0f ; binding = %.0f"%(W/1.15,(bull+2*bear)/3,min(W/1.15,(bull+2*bear)/3)))
# probability sensitivity & mid-cycle sensitivity
for w in ((.20,.45,.35),(.15,.45,.40),(.33,.34,.33)):
    Wx=w[0]*bear+w[1]*base+w[2]*bull; print("weights",w,"-> weighted %.0f (%+.0f%%)"%(Wx,(Wx/PRICE-1)*100))
# consensus cross-check: FY28 EPS 24.63 x 17.3 / FY27 19.29 x 17.3
print("Consensus cross-check (aggregator, TIKR 2026-11-18): FY27 EPS 19.29 -> %.1fx ; FY28 24.63 -> %.1fx ; FY28 x 17.3 = %.0f ; x21 = %.0f"%(PRICE/19.29,PRICE/24.63,24.63*17.3,24.63*21))
# mid-cycle EPS today
oi=rev26*0.299; ni=(oi+NETINT*1000)*(1-TAX); e=ni/SH
print("Mid-cycle EPS today: FY26 rev x 29.9%% opm -> NI %.0f EPS %.2f ; P/E %.1fx vs 5y fwd median 17.34 -> %+.0f%%"%(ni,e,PRICE/e,(PRICE/e/17.34-1)*100))
print("Reported fwd P/E 322.04/19.29 = %.1fx vs 17.34 -> %+.1f%%"%(PRICE/19.29,(PRICE/19.29/17.34-1)*100))
print("EV/FCF mid-cycle %.1fx ; FCF yield mid-cycle %.2f%%"%(EV/(rev26*avg_fs),rev26*avg_fs/MCAP*100))
