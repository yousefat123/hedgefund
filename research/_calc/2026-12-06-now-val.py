"""NOW reverse DCF + bear/base/bull lab. Per frameworks/fa-valuation-methods.md.
All $M, per-share split-adjusted (5:1, 2025-12-17). Price 84.46 = 2026-12-04 close (marketscreener; aggregator, single source).
Cash flows = levered OCF - capex ("as filed" series) and the same minus SBC ("owner" series; SBC treated as a cash-like cost, so shares held flat).
Method A = PV(owner FCF/sh yrs1-3) + PV(yr-3 owner FCF/sh x exit multiple). Method B = 10-yr DCF, 9%, tg 3%."""
import json
PRICE=84.46; SH=1043.0; R=0.09; TG=0.03
REV0=15431.0; FCF0=4750.0; SBC0=2323.0
OWN0=FCF0-SBC0
print("TTM owner FCF %.0f (%.2f/sh), as filed FCF/sh %.3f, P/owner-FCF %.1fx"%(OWN0,OWN0/SH,FCF0/SH,PRICE/(OWN0/SH)))

def dcf_ps(base, g, n=10, r=R, tg=TG):
    pv,f=0,base
    for t in range(1,n+1):
        f*=1+g; pv+=f/(1+r)**t
    return pv+f*(1+tg)/(r-tg)/(1+r)**n
def solve(base, price=PRICE, r=R):
    lo,hi=-0.3,0.8
    for _ in range(200):
        m=(lo+hi)/2
        if dcf_ps(base,m,r=r)>price: hi=m
        else: lo=m
    return m
print("\nREVERSE DCF (price %.2f, r=9%%, tg=3%%, 10y constant growth)"%PRICE)
rd={}
for k,v in {"TTM as filed (OCF-capex)":FCF0,"FY25 as filed":4576,"TTM after SBC":OWN0,"FY25 after SBC":4576-1955}.items():
    rd[k]=solve(v/SH); print("  %-28s FCF/sh %.3f implied g %.2f%%"%(k,v/SH,100*rd[k]))
for r in (0.10,0.11):
    print("  r=%.0f%%: TTM after SBC implied %.2f%%, as filed %.2f%%"%(100*r,100*solve(OWN0/SH,r=r),100*solve(FCF0/SH,r=r)))
for p in (PRICE*0.8,PRICE*1.2):
    print("  price %.2f: after-SBC implied %.2f%%"%(p,100*solve(OWN0/SH,p)))
h=dict(fcfps=0.2703,fcfps_sbc=0.4890,rev=0.2243)
print("  history FY22-25: FCF/sh CAGR 27.0%%, FCF-after-SBC/sh 48.9%%, revenue 22.4%%")
print("  implied/hist (as filed FCF/sh) %.2f ; after-SBC implied/hist(after-SBC) %.2f ; implied(after SBC) vs rev CAGR %.2f"%(rd["TTM as filed (OCF-capex)"]/h["fcfps"],rd["TTM after SBC"]/h["fcfps_sbc"],rd["TTM after SBC"]/h["rev"]))
v3 = (rd["TTM after SBC"]>1.5*h["fcfps"]) and rd["TTM after SBC"]>0.20
print("  V3 (implied > 1.5x hist FCF/sh CAGR AND >20%%) using after-SBC implied vs reported-FCF history: %s"%v3)

# ---- scenarios ----
def path(start, steps, fade_to, n=10):
    g=list(steps)
    last=g[-1]; k=n-len(g)
    for i in range(1,k+1): g.append(last+(fade_to-last)*i/k)
    return g
def lin(a,b,n,hold=None):
    # margin path: from a to b across n years then hold
    out=[a+(b-a)*min(i,n)/n for i in range(1,11)]
    return out
S={}
S["Bear"]=dict(w=.25,g=path(0,[.14,.09,.06,.05,.04],.035),
   fcfm=lin(.308,.27,3),sbc=[.15]*10, mult3=14,mult5=14,
   story="AI agents compress seats; organic growth halves; services/FDE drag; pricing concessions; SBC stays 15%")
S["Base"]=dict(w=.50,g=path(0,[.185,.165,.155,.145,.135],.08),
   fcfm=lin(.308,.35,5),sbc=lin(.151,.12,5)[:5]+lin(.12,.10,5)[:5],mult3=28,mult5=26,
   story="Guide-like: Armis annualizes then organic ~15-16%; FCF margin 33->35%; SBC 15->12% by yr5; multiple compresses from 36x to 28x owner FCF")
S["Bull"]=dict(w=.25,g=path(0,[.20,.19,.18,.17,.16],.10),
   fcfm=lin(.308,.38,5),sbc=lin(.151,.11,5)[:5]+lin(.11,.08,5)[:5],mult3=36,mult5=32,
   story="AI ACV converts (30% of ACV by 2030), re-accelerates; op leverage; multiple holds near current 36x owner FCF at yr3")
res={}
for name,s in S.items():
    rev=REV0; own=[]; rv=[]
    for i in range(10):
        rev*=1+s["g"][i]; rv.append(rev)
        own.append(rev*(s["fcfm"][i]-s["sbc"][i]))
    ps=[x/SH for x in own]
    def pv_at(N):
        # value at year N of remaining yrs N+1..10 + TV
        tot=sum(ps[t-1]/(1+R)**(t-N) for t in range(N+1,11))
        tot+=ps[9]*(1+TG)/(R-TG)/(1+R)**(10-N)
        return tot
    B0=pv_at(0)
    A0=sum(ps[t-1]/(1+R)**t for t in (1,2,3))+ps[2]*s["mult3"]/(1+R)**3
    A3=ps[2]*s["mult3"]; A5=ps[4]*s["mult5"]
    B3=pv_at(3); B5=pv_at(5)
    val=(A0+B0)/2
    res[name]=dict(w=s["w"],rev3=rv[2],rev5=rv[4],own_m3=s["fcfm"][2]-s["sbc"][2],own_m5=s["fcfm"][4]-s["sbc"][4],own_m10=s["fcfm"][9]-s["sbc"][9],
        ps3=ps[2],ps5=ps[4],A0=A0,B0=B0,val=val,A3=A3,B3=B3,A5=A5,B5=B5,y3=(A3+B3)/2,y5=(A5+B5)/2,
        g=[round(100*x,1) for x in s["g"]])
    r=res[name]
    print("\n%s (w=%.0f%%) %s"%(name,100*s["w"],s["story"]))
    print("  growth %% %s"%r["g"])
    print("  rev yr3 %.0f yr5 %.0f ; owner margin yr3 %.1f%% yr5 %.1f%% yr10 %.1f%% ; owner FCF/sh yr3 %.2f yr5 %.2f"%(r["rev3"],r["rev5"],100*r["own_m3"],100*r["own_m5"],100*r["own_m10"],r["ps3"],r["ps5"]))
    print("  Method A today %.2f ; Method B today %.2f ; scenario value %.2f (%+.0f%%)"%(r["A0"],r["B0"],r["val"],100*(r["val"]/PRICE-1)))
    print("  yr3 target A %.2f B %.2f avg %.2f (%+.1f%%/yr) ; yr5 A %.2f B %.2f avg %.2f (%+.1f%%/yr)"%(r["A3"],r["B3"],r["y3"],100*((r["y3"]/PRICE)**(1/3)-1),r["A5"],r["B5"],r["y5"],100*((r["y5"]/PRICE)**(1/5)-1)))
    print("  FLAG bear-above-price? A %s B %s"%(r["A0"]>PRICE, r["B0"]>PRICE) if name=="Bear" else "")
W=sum(r["w"]*r["val"] for r in res.values())
bear,bull=res["Bear"]["val"],res["Bull"]["val"]
asym=(bull-PRICE)/(PRICE-bear)
print("\nWEIGHTED value %.2f vs price %.2f = %+.1f%% ; asymmetry %.2f:1"%(W,PRICE,100*(W/PRICE-1),asym))
print("Method A only weighted %.2f (%+.1f%%); Method B only %.2f (%+.1f%%)"%(sum(r['w']*r['A0'] for r in res.values()),100*(sum(r['w']*r['A0'] for r in res.values())/PRICE-1),sum(r['w']*r['B0'] for r in res.values()),100*(sum(r['w']*r['B0'] for r in res.values())/PRICE-1)))
w3=sum(r["w"]*r["y3"] for r in res.values()); w5=sum(r["w"]*r["y5"] for r in res.values())
print("Weighted yr3 target %.2f (%+.1f%%/yr), yr5 %.2f (%+.1f%%/yr)"%(w3,100*((w3/PRICE)**(1/3)-1),w5,100*((w5/PRICE)**(1/5)-1)))
# pass price: weighted >= +15% AND asymmetry>=2
p1=W/1.15
p2=(bull+2*bear)/3
print("Pass price: weighted>=+15%% -> <= %.2f ; asymmetry>=2:1 -> <= %.2f ; binding %.2f"%(p1,p2,min(p1,p2)))
# sensitivities
def weighted_with(wts=(.25,.5,.25), rr=R, mult_shift=0):
    global R
    old=R; R=rr
    # recompute quickly
    vals=[]
    for name in ("Bear","Base","Bull"):
        s=S[name]; rev=REV0; ps=[]
        for i in range(10):
            rev*=1+s["g"][i]; ps.append(rev*(s["fcfm"][i]-s["sbc"][i])/SH)
        B=sum(ps[t-1]/(1+R)**t for t in range(1,11))+ps[9]*(1+TG)/(R-TG)/(1+R)**10
        A=sum(ps[t-1]/(1+R)**t for t in (1,2,3))+ps[2]*(s["mult3"]+mult_shift)/(1+R)**3
        vals.append((A+B)/2)
    R=old
    Wt=sum(w*v for w,v in zip(wts,vals)); return Wt,(vals[2]-PRICE)/(PRICE-vals[0]),vals
for lab,kw in {"base":{}, "r=10%":dict(rr=.10),"r=11%":dict(rr=.11),"weights 35/45/20":dict(wts=(.35,.45,.20)),"weights 40/40/20":dict(wts=(.40,.40,.20)),"multiples -4x":dict(mult_shift=-4),"multiples +4x":dict(mult_shift=4)}.items():
    Wt,a,v=weighted_with(**kw); print("  %-18s weighted %.2f (%+.1f%%) asym %.2f  [bear %.1f base %.1f bull %.1f]"%(lab,Wt,100*(Wt/PRICE-1),a,*v))
for p in (79.0,84.46,90.04,100.0):
    print("  price %.2f -> weighted %+.1f%% asym %.2f"%(p,100*(W/p-1),(bull-p)/(p-bear) if p>bear else float('nan')))
json.dump(dict(price=PRICE,weighted=W,asym=asym,res=res,rd=rd),open('/tmp/claude-0/-home-claude-hedgefund/8e489b38-9b98-540b-a5ca-244eb3a83d27/scratchpad/now-val.json','w'),default=str)
