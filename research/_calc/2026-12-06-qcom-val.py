# QCOM valuation: reverse DCF + bear/base/bull. $M unless noted.
from math import isclose
PRICE=161.97        # close 2026-12-04 (StockAnalysis + SeekingAlpha, retrieved 2026-12-05/06)
SH=1073             # Q4 FY26 diluted shares (earnings release 2026-11-04)
MCAP=PRICE*SH
ND=7431             # debt 15,112 - cash&securities 7,681 at 2026-09-27 (10-K / release)
EV=MCAP+ND
R=0.09; TG=0.03; DIV=3.68   # dividend/sh/yr = 4 x $0.92 (Q4 FY26 release)
print(f"mcap {MCAP:,.0f}  EV {EV:,.0f}  (SA mcap 173,310)")

def dcf(f0,g,n=10,r=R,tg=TG,fade=False):
    v=0;f=f0
    for t in range(1,n+1):
        f*=1+g; v+=f/(1+r)**t
    tv=f*(1+tg)/(r-tg); return v+tv/(1+r)**n
def implied(f0,target=EV):
    lo,hi=-0.5,1.0
    for _ in range(200):
        mid=(lo+hi)/2
        if dcf(f0,mid)<target: lo=mid
        else: hi=mid
    return mid
bases={"FY26 FCF (OCF-capex) 8,651":8651,"FY26 FCF after SBC 5,199":5199,"FY25 FCF 12,820 (Apple-inflated)":12820,
       "FY25 FCF after SBC 10,037":10037,"FY26 FCF after SBC + inventory build add-back (5,199+2,049)":5199+2049,
       "H2 FY26 annualised after SBC (2*616)":2*616,"5y avg FCF after SBC FY22-26 (17.6% x 43,120 = 7,6xx) calc below":None}
avg_fs=sum([4803,7365,8513,10037,5199])/5
bases["5y avg FCF after SBC FY22-26 (nominal avg)"]=avg_fs; bases.pop("5y avg FCF after SBC FY22-26 (17.6% x 43,120 = 7,6xx) calc below")
print("\nReverse DCF (EV target, 9%, tg 3%, 10y constant growth):")
for k,v in bases.items(): print(f"  {k:70s} base {v:8,.0f} -> implied g {implied(v)*100:6.1f}%  (FCF/EV {v/EV*100:.1f}%)")
print("FCF/mcap yields: pre-SBC %.2f%%, post-SBC %.2f%%; EV/FCF %.1fx pre, %.1fx post"%(8651/MCAP*100,5199/MCAP*100,EV/8651,EV/5199))
print("Hist: FCF/sh CAGR -2.7%, FCF-SBC/sh CAGR -9.5%, rev CAGR 6.4%")

# Scenarios. Revenue by segment ($B): handsets, auto, IoT, DC, QTL, other. FY27, FY28, FY29 then growth to FY31.
seg26=dict(h=24.072,a=6.004,i=7.132,d=0.476,q=5.556,o=-0.120)  # FY26 actuals (other = eliminations/settlement)
S={
 'Bear':dict(w=.25,h=[17.0,15.0,14.0],a=[7.5,8.0,8.5],i=[7.2,7.2,7.3],d=[2.5,3.5,4.5],q=[5.4,5.0,4.6],o=[0,0,0],
             m=[.07,.09,.12],g45=0.02,sh=-0.010,mult=17,m5=.12),
 'Base':dict(w=.50,h=[19.0,18.5,18.9],a=[8.2,9.4,10.6],i=[7.5,8.1,8.7],d=[4.0,6.5,8.5],q=[5.5,5.5,5.6],o=[0,0,0],
             m=[.10,.14,.17],g45=0.07,sh=-0.015,mult=20,m5=.18),
 'Bull':dict(w=.25,h=[20.0,20.5,21.5],a=[8.6,10.4,12.0],i=[7.8,8.7,9.6],d=[5.0,8.5,12.0],q=[5.6,5.7,5.9],o=[0,0,0],
             m=[.12,.17,.21],g45=0.10,sh=-0.020,mult=24,m5=.23),
}
res={}
print("\nScenarios (FCF after SBC basis; discount 9%, tg 3%; net debt held at 7,431)")
for n,s in S.items():
    rev=[sum(s[k][t] for k in 'haidqo')*1000 for t in range(3)]
    fcf=[rev[t]*s['m'][t] for t in range(3)]
    # years 4-5
    rev+= [rev[2]*(1+s['g45']), rev[2]*(1+s['g45'])**2]
    fcf+= [rev[3]*(s['m'][2]+(s['m5']-s['m'][2])/2), rev[4]*s['m5']]
    shs=[SH*(1+s['sh'])**t for t in range(1,6)]
    fps=[fcf[t]/shs[t] for t in range(5)]
    # A: exit multiple on FCF after SBC at yr3 and yr5
    A={}
    for yr in (3,5):
        ev=fcf[yr-1]*s['mult']; eq=ev-ND; A[yr]=eq/shs[yr-1]
    # B: 10y DCF: explicit FY27-31 path from scenario, years 6-10 fade growth linearly to terminal 3%
    f=fcf[:]; g_last=f[4]/f[3]-1
    for t in range(5,10):
        gg=g_last+(TG-g_last)*(t-4)/6; f.append(f[-1]*(1+gg))
    pv=sum(f[t]/(1+R)**(t+1) for t in range(10)); tv=f[9]*(1+TG)/(R-TG)/(1+R)**10
    B0=(pv+tv-ND)/SH
    # B at yr3/yr5: DCF value of remaining flows at that date, same shares path
    def Bat(yr):
        pv=sum(f[t]/(1+R)**(t+1-yr) for t in range(yr,10)); tv=f[9]*(1+TG)/(R-TG)/(1+R)**(10-yr)
        return (pv+tv-ND)/shs[yr-1]
    B={3:Bat(3),5:Bat(5)}
    # today value: A discounted from yr3 at 9% plus nothing else (price-only) -> report both
    A0=A[3]/(1+R)**3+sum(DIV/(1+R)**t for t in (1,2,3))  # + PV of 3 yrs dividends
    val_today=(A0+B0)/2
    cum_div=lambda y: DIV*y
    res[n]=dict(w=s['w'],A0=A0,B0=B0,val=val_today,A3=A[3],A5=A[5],B3=B[3],B5=B[5])
    print(f"\n{n} (w={s['w']:.0%}): rev FY27/28/29/30/31 = "+"/".join(f"{x/1000:.1f}" for x in rev)+" $B; FCF-SBC = "+"/".join(f"{x/1000:.2f}" for x in fcf)+" $B; margin FY29 "+f"{s['m'][2]:.0%}")
    print(f"   FCF/sh after SBC FY29 {fps[2]:.2f}, FY31 {fps[4]:.2f}; shares FY29 {shs[2]:.0f}")
    print(f"   A (exit {s['mult']}x EV/FCF-SBC): yr3 {A[3]:.0f}, yr5 {A[5]:.0f}; A discounted to today {A0:.0f}")
    print(f"   B (DCF): today {B0:.0f}; yr3 {B[3]:.0f}; yr5 {B[5]:.0f}")
    print(f"   Scenario value today (avg A-disc,B) = {val_today:.0f}  ({(val_today/PRICE-1)*100:+.0f}%)")
    # implied FY29 non-GAAP-like cross check: FY29 FCF-SBC/sh vs price
    for yr in (3,5):
        tgt=(A[yr]+B[yr])/2
        tot=((tgt+DIV*yr)/PRICE)**(1/yr)-1; px=(tgt/PRICE)**(1/yr)-1
        res[n][f't{yr}']=tgt
        print(f"   target yr{yr} avg(A,B) {tgt:.0f}: price CAGR {px*100:+.1f}%, total-return CAGR incl. ${DIV}/yr div {tot*100:+.1f}%")
W=sum(r['w']*r['val'] for r in res.values())
print(f"\nWeighted value today = {W:.1f} vs price {PRICE} -> {(W/PRICE-1)*100:+.1f}%")
# also weighted using A only / B only
print("  A-only weighted %.1f ; B-only weighted %.1f"%(sum(r['w']*r['A0'] for r in res.values()),sum(r['w']*r['B0'] for r in res.values())))
bear,bull=res['Bear']['val'],res['Bull']['val']
print(f"Asymmetry = (bull {bull:.0f} - price)/(price - bear {bear:.0f}) = {(bull-PRICE)/(PRICE-bear):.2f}:1")
for yr in (3,5):
    Wt=sum(r['w']*r[f't{yr}'] for r in res.values()); print(f"Weighted yr{yr} target {Wt:.0f}; asym on yr{yr} targets {(res['Bull'][f't{yr}']-PRICE)/(PRICE-res['Bear'][f't{yr}']):.2f}:1")
# cross-check: base FY28 FCF-SBC/share vs consensus-implied. Consensus (aggregator, pre-print): FY28 non-GAAP EPS 12.95, FY27 10.20
print("\nCross-check: price/fwd non-GAAP EPS (SA fwd P/E 16.83 -> EPS %.2f)"%(PRICE/16.83))
