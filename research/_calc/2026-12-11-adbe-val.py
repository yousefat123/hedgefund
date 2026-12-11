# ADBE valuation. $M. FCF base = FCF after SBC, normalized ex deferred-revenue build. Discount 9%, terminal 3% (bear 1.5%).
import numpy as np
from scipy.optimize import brentq
PRICE=208.10; PRICE_AH=196.55           # 12-09 close (pre-print, verified); AH indicative (stockanalysis 12-09 5:06pm ET)
SH=388.0; NETDEBT=145.0; R=0.09
FCF_REP=10218-2102   # 8116
FCF_NORM=8116-422    # 7694
def dcf(base,path,term,fade_to=0.03):
    # fade_to: growth reached in yr 10 (linear fade yrs 6-10)
    """path: explicit growth yrs1-5; yrs6-10 linear fade to fade_to; returns equity value/share"""
    g=list(path)
    last=path[-1]
    for k in range(1,6): g.append(last+(fade_to-last)*k/5)
    f=base; pv=0
    for t,gg in enumerate(g,1):
        f*=1+gg; pv+=f/(1+R)**t
    tv=f*(1+term)/(R-term)/(1+R)**10
    return (pv+tv-NETDEBT)/SH
def const(base,g,term=0.03):
    f=base;pv=0
    for t in range(1,11):
        f*=1+g; pv+=f/(1+R)**t
    return (pv+f*(1+term)/(R-term)/(1+R)**10-NETDEBT)/SH
print("== Reverse DCF (constant 10y growth, 9%, term 3%) ==")
for lab,p in [("close 208.10",PRICE),("AH 196.55",PRICE_AH)]:
    for bl,b in [("reported FCFa 8116",FCF_REP),("normalized 7694",FCF_NORM)]:
        g=brentq(lambda x:const(b,x)-p,-0.4,0.5)
        print(f"{lab} base {bl}: implied g = {g*100:.2f}%")
print("zero-growth value/share on 7694:",round(const(FCF_NORM,0),2)," on 8116:",round(const(FCF_REP,0),2))
# scenarios
base0=FCF_NORM
S={ # name: (weight, FCFa growth yrs1-5, terminal, exit multiple on yr3/yr5 FCFa per share, net share shrink/yr, fade_to yr10)
 'Bear':(0.25,[-0.02,-0.08,-0.08,-0.06,-0.05],0.0,7.0,0.04,-0.02),
 'Base':(0.50,[0.06,0.01,0.03,0.03,0.03],0.03,12.0,0.04,0.03),
 'Bull':(0.25,[0.08,0.08,0.08,0.07,0.07],0.03,16.0,0.04,0.03),
}
res={}
def run(price,S,verbose=True):
    out={}
    for n,(w,path,term,mult,shr,fade) in S.items():
        f=[base0]
        for gg in path: f.append(f[-1]*(1+gg))
        sh3=SH*(1-shr)**3; sh5=SH*(1-shr)**5
        ps3=f[3]/sh3; ps5=f[5]/sh5
        t3=ps3*mult; t5=ps5*mult
        A=t3/(1+R)**3
        B=dcf(base0,path,term,fade)
        val=(A+B)/2
        out[n]=dict(w=w,fcf3=f[3],fcf5=f[5],ps3=ps3,ps5=ps5,t3=t3,t5=t5,A=A,B=B,val=val,
            r3=(t3/price)**(1/3)-1,r5=(t5/price)**(1/5)-1,
            B3=B*(1+R)**3,B5=B*(1+R)**5)
    W=sum(o['w']*o['val'] for o in out.values()); WA=sum(o['w']*o['A'] for o in out.values()); WB=sum(o['w']*o['B'] for o in out.values())
    bear,bull=out['Bear']['val'],out['Bull']['val']
    asym=(bull-price)/(price-bear) if price>bear else float('inf')
    return out,W,WA,WB,asym
for lab,p in [("close 208.10",PRICE),("AH 196.55",PRICE_AH)]:
    out,W,WA,WB,asym=run(p,S)
    print(f"\n== Scenarios @ {lab} ==")
    for n,o in out.items():
        print(f"{n}: FCFa yr3 {o['fcf3']:.0f} yr5 {o['fcf5']:.0f} | FCFa/sh yr3 {o['ps3']:.2f} yr5 {o['ps5']:.2f} | A(PV) {o['A']:.1f} B(DCF) {o['B']:.1f} value {o['val']:.1f} ({(o['val']/p-1)*100:+.0f}%) | yr3 tgt {o['t3']:.0f} ({o['r3']*100:+.1f}%/yr) yr5 tgt {o['t5']:.0f} ({o['r5']*100:+.1f}%/yr) | B-accrual 3y {o['B3']:.0f} 5y {o['B5']:.0f}")
    print(f"Weighted {W:.1f} vs {p} = {(W/p-1)*100:+.1f}% ; A-only {WA:.1f} B-only {WB:.1f}; asymmetry {asym:.2f}:1")
    bear=out['Bear']['val']; print("Bear above price?", bear>p, " bear value vs price %.0f%%"%((bear/p-1)*100))
    pw3=sum(o['w']*o['t3'] for o in out.values()); pw5=sum(o['w']*o['t5'] for o in out.values())
    print(f"prob-weighted yr3 tgt {pw3:.0f} ({(pw3/p)**(1/3)*100-100:+.1f}%/yr) yr5 {pw5:.0f} ({(pw5/p)**(1/5)*100-100:+.1f}%/yr)")
    if lab.startswith("close"):
        o=out; Wv=W
        pass1=Wv/1.15; pass2=(o['Bull']['val']+2*o['Bear']['val'])/3
        print(f"PASS PRICE: value rule <= {pass1:.2f}; asymmetry rule <= {pass2:.2f}; binding {min(pass1,pass2):.2f}")
        base_out=out
# sensitivities
print("\n== Sensitivities @208.10 ==")
def sens(name,S2,p=PRICE):
    out,W,WA,WB,asym=run(p,S2); print(f"{name}: weighted {W:.1f} ({(W/p-1)*100:+.0f}%), bear {out['Bear']['val']:.1f}, bull {out['Bull']['val']:.1f}, asym {asym:.2f}:1")
import copy
S2=copy.deepcopy(S); S2['Bull']=(0.25,S['Bull'][1],0.03,10.0,0.04,0.03); sens("bull multiple 10x (current-level default)",S2)
S2=copy.deepcopy(S); 
for k in S2: S2[k]=S2[k][:4]+(0.0,)+S2[k][5:]
sens("no net share shrink (method A)",S2)
S2=copy.deepcopy(S); S2['Base']=(0.50,[0.02,0.0,0.02,0.02,0.02],0.03,10.0,0.04,0.02); sens("weak base: FCFa +2%/yr, 10x",S2)
S2=copy.deepcopy(S); S2['Bear']=(0.35,)+S['Bear'][1:]; S2['Base']=(0.45,)+S['Base'][1:]; S2['Bull']=(0.20,)+S['Bull'][1:]; sens("weights 35/45/20",S2)
S2=copy.deepcopy(S); S2['Bear']=(0.25,[-0.05,-0.12,-0.12,-0.10,-0.08],-0.02,6.0,0.04,-0.05); sens("severe bear (-12%/yr, 6x, term 0%)",S2)
R0=R
for r in (0.10,0.08):
    R=r; sens(f"discount {r*100:.0f}%",S); 
R=R0
# V3 check, and fwd P/E
print("\nFwd P/E non-GAAP FY27 mid 28.10: %.1fx ; GAAP (SBC-burdened) 21.35: %.1fx (at 208.10)"%(PRICE/28.10,PRICE/21.35))
print("at AH 196.55: %.1fx / %.1fx"%(PRICE_AH/28.10,PRICE_AH/21.35))
mc=PRICE*SH; ev=mc+NETDEBT
print("mcap %.0f EV %.0f ; EV/FCF rep %.1fx, EV/FCFa rep %.1fx, EV/FCFa norm %.1fx, EV/Sales %.2fx; FCF yield (FCFa rep) %.1f%% norm %.1f%% ; pre-SBC FCF yield %.1f%%"%(mc,ev,ev/10218,ev/8116,ev/7694,ev/26642,8116/mc*100,7694/mc*100,10218/mc*100))
print("purchase obligations 6820 / mcap = %.1f%%"%(6820/mc*100))
print("FY27 guide: rev mid 28000 vs FY26 26642 = %.1f%%; ex 53rd wk (520) = %.1f%%"%((28000/26642-1)*100,((28000-520)/26642-1)*100))
print("FY27 implied FCFa from OCF guide 11000 - capex ~230 - SBC ~2102 = %.0f vs 7694 base"%(11000-230-2102))
