# Police independent re-run, ADBE. $M. Inputs from Q4 FY26 8-K (verified 2026-12-11).
from scipy.optimize import brentq
SH=388.0; NETDEBT=6092-5947; R=0.09
FCFA=10448-230-2102          # OCF - capex - SBC (Q1-Q3 10-Q + Q4 8-K)
DEF=(7350+102)-(6905+125)    # deferred revenue build incl. acquired (Semrush) DR
BASE=FCFA-DEF
print("FCFa",FCFA,"DR build",DEF,"norm base",BASE,"net debt",NETDEBT)
def dcf(base,path,term,fade,r=R):
    g=list(path); last=path[-1]
    for k in range(1,6): g.append(last+(fade-last)*k/5)
    f=base; pv=0
    for t,gg in enumerate(g,1): f*=1+gg; pv+=f/(1+r)**t
    return (pv+f*(1+term)/(r-term)/(1+r)**10-NETDEBT)/SH
def A(base,path,mult,shr,r=R):
    f=base
    for gg in path[:3]: f*=1+gg
    return f/(SH*(1-shr)**3)*mult/(1+r)**3
def val(base,s): p,term,m,shr,fade=s; return (A(base,p,m,shr)+dcf(base,p,term,fade))/2, A(base,p,m,shr), dcf(base,p,term,fade)
const=lambda g,price: brentq(lambda x: dcf(BASE,[x]*5,0.03,x)-price,-0.4,0.4)
for P in (208.10,204.01):
    print(f"reverse DCF @{P}: {const(0,P)*100:.2f}%")
RB=([-0.02,-0.08,-0.08,-0.06,-0.05],0.0,7,0.04,-0.02)
RBASE=([0.06,0.01,0.03,0.03,0.03],0.03,12,0.04,0.03)
RBULL16=([0.08,0.08,0.08,0.07,0.07],0.03,16,0.04,0.03)
RBULL10=([0.08,0.08,0.08,0.07,0.07],0.03,10,0.04,0.03)
PBEAR=([-0.04,-0.10,-0.10,-0.08,-0.06],-0.01,6,0.03,-0.03)   # Police bear: Creativity -10%/yr, GM -1pt/yr AI compute, buyback slows
PBASE=([0.05,-0.01,0.00,0.01,0.02],0.02,10,0.04,0.02)       # Police base: ARR +3% decays toward 0-2%, terminal 2%
def show(name,bear,base,bull,w,P):
    b=val(BASE,bear)[0]; m=val(BASE,base)[0]; u=val(BASE,bull)[0]
    W=w[0]*b+w[1]*m+w[2]*u; asym=(u-P)/(P-b)
    print(f"{name:55s} @{P}: bear {b:6.1f} base {m:6.1f} bull {u:6.1f} | W {W:6.1f} ({(W/P-1)*100:+5.1f}%) asym {asym:4.2f}:1 | pass(asym) {(u+2*b)/3:6.1f} pass(val) {W/1.15:6.1f}")
for P in (208.10,204.01):
    show("Research as built",RB,RBASE,RBULL16,(.25,.5,.25),P)
    show("Literal framework bull (10x, current multiple)",RB,RBASE,RBULL10,(.25,.5,.25),P)
    show("Police bear, research base, bull 16x",PBEAR,RBASE,RBULL16,(.25,.5,.25),P)
    show("Police bear + Police base + bull 10x",PBEAR,PBASE,RBULL10,(.25,.5,.25),P)
    show("Police bear + Police base + bull 10x, w 35/45/20",PBEAR,PBASE,RBULL10,(.35,.45,.20),P)
    show("Police bear + Police base + bull 16x, w 35/45/20",PBEAR,PBASE,RBULL16,(.35,.45,.20),P)
for n,s in (("Police bear",PBEAR),("Police base",PBASE)):
    v,a,b=val(BASE,s); print(n,"A",round(a,1),"B",round(b,1),"val",round(v,1))
# Terminal value share of base DCF
p,term,m,shr,fade=RBASE; g=list(p); last=p[-1]
for k in range(1,6): g.append(last+(fade-last)*k/5)
f=BASE;pv=0
for t,gg in enumerate(g,1): f*=1+gg; pv+=f/(1+R)**t
tv=f*(1+term)/(R-term)/(1+R)**10; print("research base DCF: TV share %.0f%%"%(tv/(pv+tv)*100))
# buyback-driven EPS: FY27 guide
print("FY27 non-GAAP NI implied 28.10*365 =",round(28.10*365),"vs FY26 24.52*399 =",round(24.52*399), "growth %.1f%%"%((28.10*365/(24.52*399)-1)*100))
print("FY27 EPS growth %.1f%%; share count contribution %.1f%%"%((28.10/24.52-1)*100,(399/365-1)*100))
print("FY27 GAAP NI implied 21.35*365 =",round(21.35*365),"vs FY26 7293: %.1f%%"%((21.35*365/7293-1)*100))
