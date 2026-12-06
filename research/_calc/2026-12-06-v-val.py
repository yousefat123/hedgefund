"""Visa valuation: reverse DCF, scenarios, targets, asymmetry. Price = close 2026-12-04 $430.97. Shares = Q4 FY26 diluted 1,881.5M.
Discount 9%, terminal 3%, 10-yr explicit. FCF = OCF - capex (filed, after litigation payments), then minus SBC (cost). Equity DCF (FCF is after interest)."""
import json
PX=430.97; SH=6002/3.19; R=0.09; TG=0.03
FCF_REP=22057; SBC=928; FCF_SBC=FCF_REP-SBC; NI=23504
def dcf(base, growth, r=R, tg=TG, start=0):
    """PV at t=start of flows start+1..10 (aggregate $M), terminal at yr10."""
    f=base; flows=[]
    for g in growth: f*=1+g; flows.append(f)
    pv=sum(fl/(1+r)**(i+1-start) for i,fl in enumerate(flows) if i+1>start)
    pv+=flows[-1]*(1+tg)/(r-tg)/(1+r)**(10-start)
    return pv,flows
def implied(base, r=R, tg=TG, px=PX, sh=SH):
    lo,hi=-0.2,0.5
    for _ in range(100):
        mid=(lo+hi)/2; v=dcf(base,[mid]*10,r,tg)[0]/sh
        lo,hi=(mid,hi) if v<px else (lo,mid)
    return mid
print("== Reverse DCF (9%, TG 3%, price 430.97) ==")
for name,b in [("TTM=FY26 FCF reported 22,057",FCF_REP),("FY26 after SBC 21,129 (PRIMARY)",FCF_SBC),("FY25 after SBC 20,680",21577-897),("NI-based 23,504 (litigation-normalised proxy, reference)",NI)]:
    print("%-58s implied g %.2f%% | at 10%%: %.2f%%"%(name,100*implied(b),100*implied(b,r=0.10)))
imp=implied(FCF_SBC)
print("History: FCF/sh CAGR 6.98%%, FCF CAGR 3.85%%, rev CAGR 12.02%%. implied/FCFps hist = %.2f ; implied/rev hist = %.2f"%(imp/0.0698,imp/0.1202))
print("Perpetual-growth equivalent (g such that FCF/(r-g)=mcap): %.2f%%"%(100*(R-FCF_SBC/(PX*SH))))
# ------------- scenarios -------------
S={
 "Bear": dict(w=.25,g=[.05,-.08,.04,.04,.04,.03,.03,.03,.03,.03],shrink=.015,mult=24.0,tg=0.025),
 "Base": dict(w=.50,g=[.11,.11,.11,.10,.10,.09,.08,.07,.06,.05],shrink=.020,mult=32.0,tg=0.03),
 "Bull": dict(w=.25,g=[.13,.13,.13,.12,.12,.11,.10,.09,.08,.07],shrink=.022,mult=38.0,tg=0.03),
}
out={}
for k,s in S.items():
    pv,flows=dcf(FCF_SBC,s["g"],tg=s["tg"])
    B=pv/SH
    def fps(n): return flows[n-1]/(SH*(1-s["shrink"])**n)
    A3=fps(3)*s["mult"]; A5=fps(5)*s["mult"]
    A3pv=A3/(1+R)**3
    # B at yr N: remaining flows after N, per then-shares
    def Bn(n):
        rem=sum(fl/(1+R)**(i+1-n) for i,fl in enumerate(flows) if i+1>n)+flows[-1]*(1+s["tg"])/(R-s["tg"])/(1+R)**(10-n)
        return rem/(SH*(1-s["shrink"])**n)
    B3=Bn(3); B5=Bn(5)
    val=(A3pv+B)/2
    out[k]=dict(w=s["w"],fps3=fps(3),fps5=fps(5),fcf3=flows[2],fcf5=flows[4],A3=A3,A3pv=A3pv,A5=A5,B=B,B3=B3,B5=B5,val=val)
    print("\n%s w=%.2f  FCFsbc y3 %.0f y5 %.0f ; FCF/sh y3 %.2f y5 %.2f (now %.2f)"%(k,s["w"],flows[2],flows[4],fps(3),fps(5),FCF_SBC/SH))
    print("  A3 %.2f (PV %.2f) A5 %.2f | B today %.2f B3 %.2f B5 %.2f | scenario value %.2f (%.1f%% vs px)"%(A3,A3pv,A5,B,B3,B5,val,100*(val/PX-1)))
    for h,(a,b) in {3:(A3,B3),5:(A5,B5)}.items():
        print("  %dy: A %.2f (%.1f%%/yr)  B %.2f (%.1f%%/yr)  avg %.2f (%.1f%%/yr)"%(h,a,100*((a/PX)**(1/h)-1),b,100*((b/PX)**(1/h)-1),(a+b)/2,100*(((a+b)/2/PX)**(1/h)-1)))
W=sum(o["w"]*o["val"] for o in out.values())
print("\nWEIGHTED value %.2f vs %.2f = %+.1f%%"%(W,PX,100*(W/PX-1)))
bear,bull=out["Bear"]["val"],out["Bull"]["val"]
print("Bear scenario value %.2f vs price %.2f -> bear %s price"%(bear,PX,"ABOVE" if bear>PX else "below"))
print("Bear DCF leg B %.2f ; A_PV %.2f"%(out["Bear"]["B"],out["Bear"]["A3pv"]))
asym=(bull-PX)/(PX-bear) if PX>bear else float('nan')
print("Asymmetry (bull-px)/(px-bear) = %.2f:1"%asym)
for h in (3,5):
    wt=sum(o["w"]*((o["A3"] if h==3 else o["A5"])+(o["B3"] if h==3 else o["B5"]))/2 for o in out.values())
    wa=sum(o["w"]*(o["A3"] if h==3 else o["A5"]) for o in out.values())
    print("Weighted %dy target (avg A,B) %.2f (%.1f%%/yr); A-only %.2f (%.1f%%/yr)"%(h,wt,100*((wt/PX)**(1/h)-1),wa,100*((wa/PX)**(1/h)-1)))
# ------------- robustness -------------
def weighted(mod_w=None, mult_override=None, base=FCF_SBC, r=R, method="avg", tgs=None):
    tot=0
    for k,s in S.items():
        w=(mod_w or {}).get(k,s["w"]); tg=s["tg"] if tgs is None else tgs
        pv,flows=dcf(base,s["g"],r=r,tg=tg); B=pv/SH
        m=s["mult"] if mult_override is None else mult_override
        A=flows[2]/(SH*(1-s["shrink"])**3)*m/(1+r)**3
        v={"avg":(A+B)/2,"A":A,"B":B}[method]; tot+=w*v
    return tot
print("\nRobustness (weighted value, vs price):")
tests={
 "Headline (avg A_PV,B)":weighted(),
 "Method A only":weighted(method="A"),
 "Method B only":weighted(method="B"),
 "Base on reported FCF 22,057 (pre-SBC)":weighted(base=FCF_REP),
 "Base on NI 23,504":weighted(base=NI),
 "Discount 8%":weighted(r=0.08),
 "Discount 10%":weighted(r=0.10),
 "Weights 40/40/20":weighted(mod_w={"Bear":.4,"Base":.4,"Bull":.2}),
 "No re-rating (all exit 38.4x)":weighted(mult_override=38.4),
}
for k,v in tests.items(): print("  %-42s %.2f  %+.1f%%"%(k,v,100*(v/PX-1)))
# price that passes: weighted >= +15% AND asymmetry >=2:1. Scenario values are independent of price (except none), so required price:
P_15=W/1.15
# asymmetry: (bull-P)/(P-bear)>=2 -> bull-P >= 2P-2bear -> P <= (bull+2bear)/3
P_asym=(bull+2*bear)/3
print("\nPass price: weighted/1.15 = %.2f ; asymmetry>=2 -> P <= %.2f ; binding = %.2f"%(P_15,P_asym,min(P_15,P_asym)))
print("Break-even price (weighted = price): %.2f"%W)
# what does price assume vs base: base implied multiple
print("Base-case 3y annual return A: see above")
# --- genuine-bear check: harsher bear
S2=dict(S); S2["Bear"]=dict(w=.25,g=[.04,-.15,.03,.03,.03,.02,.02,.02,.02,.02],shrink=.01,mult=20.0,tg=0.02)
pv,fl=dcf(FCF_SBC,S2["Bear"]["g"],tg=0.02); B=pv/SH; A=fl[2]/(SH*(1-.01)**3)*20/(1.09**3)
print("\nHarsh bear (-15%% FCF step y2, 20x, TG2%%): A_PV %.2f B %.2f value %.2f"%(A,B,(A+B)/2))

# ---- extra: pass-price variants and market-implied multiple ----
wa=weighted(method="A")
print("\nA-only: weighted %.2f -> /1.15 = %.2f"%(wa,wa/1.15))
# bull/bear under A only
def A_only(k):
    s=S[k]; pv,fl=dcf(FCF_SBC,s["g"],tg=s["tg"]); return fl[2]/(SH*(1-s["shrink"])**3)*s["mult"]/(1+R)**3
ab,au=A_only("Bear"),A_only("Bull"); print("A-only bear %.2f bull %.2f -> asym pass price <= %.2f"%(ab,au,(au+2*ab)/3))
# base exit multiple that makes headline weighted == price
lo,hi=20,80
for _ in range(60):
    m=(lo+hi)/2
    tot=0
    for k,s in S.items():
        mult=s["mult"]+(m-S["Base"]["mult"]) # shift all exits equally
        pv,fl=dcf(FCF_SBC,s["g"],tg=s["tg"]); B=pv/SH
        A=fl[2]/(SH*(1-s["shrink"])**3)*mult/(1+R)**3; tot+=s["w"]*(A+B)/2
    lo,hi=(m,hi) if tot<PX else (lo,m)
print("Base exit multiple (bear/bull shifted equally) needed for weighted = price: %.1fx (vs 32x base, 38.4x now)"%m)
# Base-case constant FCF growth needed (10y) at 9% = reverse DCF
