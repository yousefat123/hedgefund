# CRWV scenario valuation (pre-profit: no reverse DCF on FCF; scenario method per fa-valuation-methods §5). $B unless noted.
# ALL scenario inputs below are my assumptions (opinion), anchored to: FY26 guide rev 13.0-13.3, capex 37-39, backlog 132.5 (36% in 24m, 38% m25-48, 26% m49+),
# exit-2026 ARR 20-21, adj EBITDA margin 59% TTM, Q4 interest guide 1.05-1.15/qtr.
import copy
PX=47.94; SH0=556.126; ND_SEP=42.689
Q4_CAPEX=38.0-23.558; Q4_REV=13.15-8.314; Q4_INT=1.10
DISC=0.10; TG=0.03
S = {
 "bear":dict(w=.25, rev=[13.0,20,23,25,26,26.5], ebm=.52, maint=.40, k=3.5, rate=.10, dil=.06, mult=5.0, tail=[.02]*5),
 "base":dict(w=.50, rev=[13.15,24,31,36,40,43], ebm=.60, maint=.35, k=3.0, rate=.093, dil=.04, mult=7.0, tail=[.08,.07,.06,.05,.04]),
 "bull":dict(w=.25, rev=[13.3,27,38,47,55,62], ebm=.62, maint=.32, k=2.6, rate=.085, dil=.03, mult=9.0, tail=[.12,.10,.08,.06,.05]),
}
CONV=[(97.85,4.2*10.2194/1000*1000/1000),(119.60,4.0*8.3612/1000)]  # (conv px, shares in B... ) computed below properly
CONV=[(97.85,4.2e9*10.2194/1000/1e9*1e3,4.2),(119.60,4.0e9*8.3612/1000/1e9*1e3,4.0)] # px, shares M, principal $B
def path(s,scale=1.0):
    r=list(s["rev"]); 
    if scale!=1.0: r=[r[0]]+[r[0]+(x-r[0])*scale for x in r[1:]]
    for g in s["tail"]: r.append(r[-1]*(1+g))
    return r  # index 0=FY26 ... 10=FY36
def model(s,scale=1.0):
    r=path(s,scale); n=len(r)
    nd=[None]*n; sh=[None]*n; ebitda=[None]*n; fcff=[None]*n; capex=[None]*n
    # FY26 end net debt: Sep-30 net debt + Q4 capex - Q4 (EBITDA - interest). Customer prepayments (~9B expected) treated as deferred revenue (liability), not netted.
    ebitda[0]=r[0]*0.59
    nd[0]=ND_SEP+Q4_CAPEX-(Q4_REV*0.60-Q4_INT)
    sh[0]=SH0*(1+s["dil"]*2/12)
    for t in range(1,n):
        ebitda[t]=r[t]*s["ebm"]
        nxt=r[t+1] if t+1<n else r[t]*(1+TG)
        capex[t]=s["k"]*max(nxt-r[t],0)+s["maint"]*r[t]
        intr=s["rate"]*nd[t-1]
        da=s["maint"]*r[t]
        tax=0.0 if t<=5 else max(0,0.21*(ebitda[t]-da-intr))
        fcff[t]=ebitda[t]-capex[t]-tax
        nd[t]=nd[t-1]-(ebitda[t]-capex[t]-tax-intr)
        sh[t]=sh[t-1]*(1+s["dil"])
    return r,ebitda,capex,fcff,nd,sh
def dcf_at(s,r,ebitda,fcff,t0,nd,sh):
    # DCF at end of year t0 of FCFF t0+1..10 + TV; equity per share (with if-converted test)
    pv=0
    for t in range(t0+1,11): pv+=fcff[t]/(1+DISC)**(t-t0)
    term=(ebitda[10]-s["maint"]*r[10]-0.21*max(0,ebitda[10]-s["maint"]*r[10]-s["rate"]*nd[10]))*(1+TG)-s["k"]*TG*r[10]
    tv=term/(DISC-TG); pv+=tv/(1+DISC)**(10-t0)
    return pv-nd[t0], pv
def per_share(eqv,shares):
    if eqv<=0: return 0.0   # limited liability: equity floored at 0 (negative = wipe-out, not a short)
    p=eqv/shares*1e3
    # if-converted tests (ignores capped calls = conservative)
    d=0;add=0
    for cp,csh,pr in sorted(CONV):
        if p>cp: d+=pr; add+=csh
    if d: p=(eqv+d)/(shares+add)*1e3
    return p
out={}
for name,s in S.items():
    r,e,cx,f,nd,sh=model(s)
    res={}
    for yrs,idx in ((3,3),(5,5)):   # FY2029, FY2031
        A=per_share(s["mult"]*e[idx]-nd[idx],sh[idx])
        eqB,_=dcf_at(s,r,e,f,idx,nd,sh); B=per_share(eqB,sh[idx])
        res[yrs]=(A,B,(A+B)/2)
    eq0,pv0=dcf_at(s,r,e,f,0,nd,sh); B0=per_share(eq0,SH0)
    # today value: A = discount yr3 A value back at 10%
    A0=res[3][0]/(1+DISC)**3
    out[name]=dict(res=res,B0=B0,A0=A0,val=(A0+B0)/2,nd=nd,r=r,e=e,cx=cx,f=f,sh=sh,pv0=pv0)
    print(f"\n== {name} (w={s['w']}) ==")
    print("rev",[round(x,1) for x in r[:6]],"EBITDA",[round(x,1) for x in e[:6]])
    print("capex",[None]+[round(x,1) for x in cx[1:6]],"FCFF",[None]+[round(x,1) for x in f[1:6]])
    print("net debt",[round(x,1) for x in nd[:6]],"shares",[round(x) for x in sh[:6]])
    print(f"EV0 DCF {pv0:.1f}B -> equity/sh today (B) {B0:.1f}; A (yr3 mult x EBITDA, disc. back 3y @10%) {A0:.1f}; scenario value {(A0+B0)/2:.1f}")
    for y in (3,5): 
        A,B,m=res[y]; print(f" yr{y}: A {A:.1f} B {B:.1f} avg {m:.1f}  annual return from {PX}: {100*((max(m,0.01)/PX)**(1/y)-1):.1f}%")
wv=sum(S[k]["w"]*out[k]["val"] for k in S)
print(f"\nWeighted value {wv:.2f} vs price {PX}: {100*(wv/PX-1):.1f}%")
bear,bull=out["bear"]["val"],out["bull"]["val"]
print("bear",bear,"bull",bull,"bear above price?",bear>PX)
print("asymmetry (bull-px)/(px-bear):",(bull-PX)/(PX-bear) if PX>bear else "n/a (bear >= price)")
for y in (3,5):
    wt=sum(S[k]["w"]*out[k]["res"][y][2] for k in S); print(f"weighted yr{y} target {wt:.1f}, return/yr {100*((wt/PX)**(1/y)-1):.1f}%")
# sensitivity: weights 35/45/20 and multiples
for w in [(.35,.45,.20),(.40,.40,.20),(.25,.50,.25)]:
    v=sum(wi*out[k]["val"] for wi,k in zip(w,["bear","base","bull"])); print("weights",w,"->",round(v,1),f"{100*(v/PX-1):.0f}%")
# Reverse test: scale base revenue growth (FY27-31) until DCF value = price (method B only, base margins/capex)
lo,hi=0.0,15.0
for _ in range(60):
    mid=(lo+hi)/2
    r,e,cx,f,nd,sh=model(S["base"],mid)
    eq0,_=dcf_at(S["base"],r,e,f,0,nd,sh); p=per_share(eq0,SH0)
    if p<PX: lo=mid
    else: hi=mid
print("\nPrice-implied scale of base revenue uplift (15 = search cap):",round(mid,3))
r=path(S["base"],mid); print("implied revenue FY26-31",[round(x,1) for x in r[:6]],"FY36",round(r[10],1))
print("implied 10y revenue CAGR FY26->FY36 %",100*((r[10]/r[0])**0.1-1), "FY26->FY31 %",100*((r[5]/r[0])**0.2-1))
print("3FY hist revenue CAGR 373%  -> V3 test: implied >1.5x hist AND >20%?", 100*((r[10]/r[0])**0.1-1)>1.5*373.35 and 100*((r[10]/r[0])**0.1-1)>20)
# base case FCF reality check at zero growth: backlog-only
b=S["base"]; r,e,cx,f,nd,sh=model(b)
print("Base: cumulative FCFF FY27-31",sum(f[1:6]),"ND FY31",nd[5])

# Sensitivities on base (method A multiple; capex intensity k; margin)
import itertools
print("\nSensitivity: base scenario value (avg A,B) by exit multiple and k")
for mult in (5,7,9):
    for k in (2.6,3.0,3.5):
        b=copy.deepcopy(S["base"]); b["mult"]=mult; b["k"]=k
        r,e,cx,f,nd,sh=model(b); A0=per_share(mult*e[3]-nd[3],sh[3])/(1+DISC)**3
        eq0,_=dcf_at(b,r,e,f,0,nd,sh); B0=per_share(eq0,SH0)
        print(f" mult {mult}x k {k}: A0 {A0:.1f} B0 {B0:.1f} avg {(A0+B0)/2:.1f}")
# method A only weighted (floor 0)
wA=sum(S[k]["w"]*out[k]["A0"] for k in S); wB=sum(S[k]["w"]*out[k]["B0"] for k in S)
print("weighted A-only",round(wA,1),f"{100*(wA/PX-1):.0f}%","weighted B-only",round(wB,1))
# EV sensitivity: equity leverage
print("Equity/EV today",26.66/69.35, "ND end-FY26 (model)",model(S['base'])[4][0])
