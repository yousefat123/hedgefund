import numpy as np
from scipy.optimize import brentq
price=1462.01; sh=50.697; r=.09; g=.03
rev0=38523.0   # TTM rev $M (filed: FY25 + 9M26 - 9M25)
def dcf(f0,gr,N=10):
    f=f0;pv=0
    for t in range(1,N+1):
        f*=1+gr; pv+=f/(1+r)**t
    tv=f*(1+g)/(r-g)/(1+r)**N
    return (pv+tv)/sh
print("== Reverse DCF (const 10y FCF growth, 9%/3%, equity-level FCF, 50.697M sh, price 1462.01 close 2026-12-09)")
bases={"A company-adjusted FCF after LTRP accrual (TTM 920)":920,"A' company-adjusted FCF TTM 1206":1206,"A'' adj FCF FY25 1481":1481,
"B ex-credit-growth OCF-capex-dLoans TTM 3969 (inflated by customer-fund float)":3969,"B' ex-credit FY25 4114":4114}
for k,v in bases.items():
    imp=brentq(lambda x:dcf(v,x)-price,-.5,1.0)
    print("%-80s implied 10y growth %.1f%%"%(k,imp*100))
print("history: rev CAGR FY22-25 40.0%; adj FCF FY23-25 2y CAGR 1.4% (FY22 null); ex-credit FCF CAGR FY22-25 73.7%")
print("V3 test: A implied vs 1.5x hist(1.4%%) and >20%%: see above; revenue-CAGR cross-check 40%% -> implied<1.5x40")
# scenarios
sc={
 'bear':dict(w=.25,gr=[.14,.12,.10,.08,.07],nm=[.035]*5,pe=16,tm=.035,fade=.04),
 'base':dict(w=.50,gr=[.28,.24,.20,.17,.15],nm=[.055,.065,.07,.075,.08],pe=25,tm=.08,fade=.05),
 'bull':dict(w=.25,gr=[.33,.28,.24,.20,.17],nm=[.065,.08,.09,.095,.10],pe=29,tm=.10,fade=.05)}
res={}
for n,s in sc.items():
    rev=[rev0]
    for x in s['gr']: rev.append(rev[-1]*(1+x))
    eps=[rev[i+1]*s['nm'][i]/sh for i in range(5)]
    y3=eps[2]*s['pe']; y5=eps[4]*s['pe']
    pvA=y3/(1+r)**3
    # DCF: yrs1-5 growth s['gr']; 6-10 linear fade to s['fade']; FCF margin from 2.4% linear to terminal by yr7
    gs=list(s['gr'])+list(np.linspace(s['gr'][-1],s['fade'],6)[1:])
    R=rev0;pv=0;fm0=.024
    for t in range(1,11):
        R*=1+gs[t-1]; m=fm0+(s['tm']-fm0)*min(t,7)/7
        F=R*m; pv+=F/(1+r)**t
    tv=F*(1+g)/(r-g)/(1+r)**10
    dc=(pv+tv)/sh
    # DCF-implied value at yr3 and yr5 (forward value of remaining flows) 
    def val_at(T):
        R=rev0;out=0;Fs=[]
        for t in range(1,11):
            R*=1+gs[t-1]; Fs.append(R*(fm0+(s['tm']-fm0)*min(t,7)/7))
        v=sum(Fs[t-1]/(1+r)**(t-T) for t in range(T+1,11))+Fs[9]*(1+g)/(r-g)/(1+r)**(10-T)
        return v/sh
    res[n]=dict(eps3=eps[2],eps5=eps[4],A3=y3,A5=y5,pvA=pvA,B=dc,B3=val_at(3),B5=val_at(5),rev3=rev[3],rev5=rev[5])
    d=res[n]; d['val']=(pvA+dc)/2; d['T3']=(y3+d['B3'])/2; d['T5']=(y5+d['B5'])/2
    print(f"\n{n}: rev3 {rev[3]:,.0f} rev5 {rev[5]:,.0f} EPS3 {eps[2]:.1f} EPS5 {eps[4]:.1f} exitPE {s['pe']}")
    print(f"  A: yr3 {y3:,.0f} (PV {pvA:,.0f}) yr5 {y5:,.0f} | B DCF today {dc:,.0f}, @yr3 {d['B3']:,.0f}, @yr5 {d['B5']:,.0f}")
    print(f"  scenario value (avg A-PV,B) {d['val']:,.0f} vs price {d['val']/price-1:+.0%}; 3y target avg {d['T3']:,.0f} ({(d['T3']/price)**(1/3)-1:+.1%}/yr) ; 5y {d['T5']:,.0f} ({(d['T5']/price)**(1/5)-1:+.1%}/yr)")
    print(f"  A-only ann ret 3y {(y3/price)**(1/3)-1:+.1%}, 5y {(y5/price)**(1/5)-1:+.1%}; B-only ann ret 3y {(d['B3']/price)**(1/3)-1:+.1%}, 5y {(d['B5']/price)**(1/5)-1:+.1%}")
W=sum(sc[n]['w']*res[n]['val'] for n in sc)
print(f"\nWEIGHTED value {W:,.0f} vs price {price} -> {W/price-1:+.1%}")
for m,k in (('A-PV only','pvA'),('B only','B')):
    w=sum(sc[n]['w']*res[n][k] for n in sc); print(f"  {m}: {w:,.0f} ({w/price-1:+.1%})")
bear,bull=res['bear']['val'],res['bull']['val']
print(f"bear {bear:,.0f} (below price: {bear<price}); bull {bull:,.0f}; asymmetry {(bull-price)/(price-bear):.2f}:1")
bA,buA=res['bear']['pvA'],res['bull']['pvA']; print("A-only asym %.2f"%((buA-price)/(price-bA)),"B-only asym %.2f"%((res['bull']['B']-price)/(price-res['bear']['B'])))
# pass price: price at which weighted >= +15% & asym>=2 ; solve both
import math
def asym(p): return (bull-p)/(p-bear)
p15=W/1.15
lo=bear+1; 
p2=(bull+2*bear)/3
print(f"price for +15% weighted: {p15:,.0f}; price for 2:1 asym: {p2:,.0f}; pass price=min {min(p15,p2):,.0f} ({min(p15,p2)/price-1:+.1%})")
# sensitivity: base exit PE and base net margin
for pe in (20,25,30):
  for nm in (.065,.08,.10):
    e3=38523*1.28*1.24*1.20*nm/sh; print(f"base-growth yr3 EPS {e3:.0f} @NM {nm:.1%} x PE {pe} = {e3*pe:,.0f}/{(e3*pe/price)**(1/3)-1:+.1%} per yr", end=' | ')
  print()
# what yr-3 EPS & PE does price imply
print("price-implied: at 25x yr3 EPS needs",price*(1.09**3)/25,"; at 29x",price*(1.09**3)/29)

print("\n== STRESS: margins stuck (no recovery), base growth")
for nm in (.049,.06):
    rev3=rev0*1.28*1.24*1.20; e3=rev3*nm/sh
    for pe in (16,20,25):
        print(f"NM {nm:.1%} EPS3 {e3:.1f} x{pe} = {e3*pe:,.0f}; PV {e3*pe/1.09**3:,.0f} ({(e3*pe/1.09**3)/price-1:+.0%}); 3y ret {(e3*pe/price)**(1/3)-1:+.1%}/yr")
# alt weights 30/50/20
W2=.30*res['bear']['val']+.5*res['base']['val']+.2*res['bull']['val']; print("weights 30/50/20:",round(W2),f"{W2/price-1:+.1%}")
# implied: yr3 EPS needed for 9% return at 20x/25x
for pe in (20,25): print(f"EPS3 needed for 9%/yr at {pe}x: {price*1.09**3/pe:.0f} -> NM at base rev {price*1.09**3/pe*sh/(rev0*1.28*1.24*1.20):.1%}")
