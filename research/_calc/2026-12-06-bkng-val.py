"""BKNG valuation: reverse DCF, scenarios, targets, asymmetry, pass price, sensitivities.
Price = 150.49 (Fool quote page, 'last close dated 2026-12-04', internally inconsistent; local file 11-27 close 150.39). Post-split.
Shares 746.7M (743.70 basic 10-Q cover 2026-10-26 + 3M dilution Q3). Discount 9%, 10-yr explicit.
FCF base = TTM reported FCF 9,237 - 1,000 (unpaid FTC accrual inflating OCF) - SBC 594 = 7,643 ($M).
One-offs (debt-like, deducted from equity value): FTC 1,000 pre-tax + Spain CNMC accrual 469 (suspended) = 1,469 base/bull.
Equity DCF (FCF after interest; net cash ignored as operating/merchant float)."""
PX=150.49; SH=746.7; R=0.09; TG=0.03
FCF_TTM=9237; FTC=1000; SBC=594
BASE=FCF_TTM-FTC-SBC
ONE=1469
def dcf(base,growth,r=R,tg=TG,start=0):
    f=base; flows=[]
    for g in growth: f*=1+g; flows.append(f)
    pv=sum(fl/(1+r)**(i+1-start) for i,fl in enumerate(flows) if i+1>start)
    pv+=flows[-1]*(1+tg)/(r-tg)/(1+r)**(10-start)
    return pv,flows
def implied(base,r=R,tg=TG,px=PX,sh=SH,one=ONE):
    lo,hi=-0.3,0.5
    for _ in range(200):
        mid=(lo+hi)/2; v=(dcf(base,[mid]*10,r,tg)[0]-one)/sh
        lo,hi=(mid,hi) if v<px else (lo,mid)
    return mid
print("BASE FCF after SBC normalised = %d ; mcap %.0f"%(BASE,PX*SH))
print("== Reverse DCF (9%%, TG 3%%) ==")
cases=[("PRIMARY: norm FCF after SBC 7,643, less one-offs 1,469",BASE,R,TG,ONE),
       ("no one-off deduction",BASE,R,TG,0),
       ("reported TTM FCF 9,237 (no SBC, no norm.) ",FCF_TTM,R,TG,0),
       ("TTM FCF after SBC 8,643 (no FTC norm.)",FCF_TTM-SBC,R,TG,ONE),
       ("FY25 FCF after SBC 8,470",9087-617,R,TG,ONE),
       ("PRIMARY at 10% discount",BASE,0.10,TG,ONE),
       ("PRIMARY at 8% discount",BASE,0.08,TG,ONE)]
for n,b,r,tg,one in cases: print("%-60s implied 10-yr FCF g = %.2f%%"%(n,100*implied(b,r,tg,one=one)))
imp=implied(BASE)
print("History: FCF/sh CAGR 21.75%%, FCF CAGR 13.68%%, rev CAGR 16.35%% -> implied/FCFps %.2f ; implied/FCF %.2f ; implied/rev %.2f"%(imp/0.2175,imp/0.1368,imp/0.1635))
print("Perpetual-growth equiv g = r - FCF/mcap = %.2f%%"%(100*(R-BASE/(PX*SH))))
print("Zero-growth-10y value/share: %.2f"%((dcf(BASE,[0]*10)[0]-ONE)/SH))
S={
 "Bear":dict(w=.25,g=[.02,-.06,-.08,-.06,-.04,-.02,0,0,0,0],shrink=.03,mult=11.0,tg=.015,one=2764),
 "Base":dict(w=.50,g=[.05,.08,.08,.08,.07,.06,.06,.05,.04,.04],shrink=.035,mult=17.0,tg=.03,one=ONE),
 "Bull":dict(w=.25,g=[.09,.11,.11,.10,.10,.09,.08,.07,.06,.05],shrink=.04,mult=20.0,tg=.03,one=ONE)}
def run(S,r=R,verbose=True,base=BASE,price=PX):
    out={}
    for k,s in S.items():
        pv,flows=dcf(base,s["g"],r,s["tg"])
        B=(pv-s["one"])/SH
        fps=lambda n: flows[n-1]/(SH*(1-s["shrink"])**n)
        A3=fps(3)*s["mult"]; A5=fps(5)*s["mult"]; A3pv=A3/(1+r)**3
        def Bn(n):
            rem=sum(fl/(1+r)**(i+1-n) for i,fl in enumerate(flows) if i+1>n)+flows[-1]*(1+s["tg"])/(r-s["tg"])/(1+r)**(10-n)
            return rem/(SH*(1-s["shrink"])**n)
        B3,B5=Bn(3),Bn(5); val=(A3pv+B)/2
        out[k]=dict(w=s["w"],fcf3=flows[2],fcf5=flows[4],fps3=fps(3),fps5=fps(5),A3=A3,A5=A5,A3pv=A3pv,B=B,B3=B3,B5=B5,val=val)
        if verbose:
            print("\n%s w=%.2f FCF(after SBC) y3 %.0f y5 %.0f ; FCF/sh now %.2f y3 %.2f y5 %.2f ; exit %.0fx"%(k,s["w"],flows[2],flows[4],BASE/SH,fps(3),fps(5),s["mult"]))
            print("  A3 %.2f (PV %.2f) A5 %.2f | B today %.2f B3 %.2f B5 %.2f | scenario value %.2f (%+.1f%%)"%(A3,A3pv,A5,B,B3,B5,val,100*(val/price-1)))
            for h,(a,b) in {3:(A3,B3),5:(A5,B5)}.items():
                m=(a+b)/2
                print("  %dy: A %.2f (%+.1f%%/yr)  B %.2f (%+.1f%%/yr)  avg %.2f (%+.1f%%/yr)"%(h,a,100*((a/price)**(1/h)-1),b,100*((b/price)**(1/h)-1),m,100*((m/price)**(1/h)-1)))
    W=sum(o["w"]*o["val"] for o in out.values()); bear,bull=out["Bear"]["val"],out["Bull"]["val"]
    asym=(bull-price)/(price-bear) if price>bear else float('nan')
    return out,W,asym
out,W,asym=run(S)
print("\nWEIGHTED value %.2f vs %.2f = %+.1f%%"%(W,PX,100*(W/PX-1)))
print("Bear scenario value %.2f vs price %.2f -> %s ; bear DCF leg B %.2f ; bear A_PV %.2f ; bear A3 %.2f"%(out['Bear']['val'],PX,"ABOVE price (FLAG)" if out['Bear']['val']>PX else "below price (genuine)",out['Bear']['B'],out['Bear']['A3pv'],out['Bear']['A3']))
print("Asymmetry (bull-px)/(px-bear) = %.2f:1"%asym)
for h in (3,5):
    wt=sum(o["w"]*((o["A3"] if h==3 else o["A5"])+(o["B3"] if h==3 else o["B5"]))/2 for o in out.values())
    wa=sum(o["w"]*(o["A3"] if h==3 else o["A5"]) for o in out.values())
    print("Weighted %dy target (avg A,B) %.2f (%+.1f%%/yr, ex-dividends ~1.1%%/yr); A-only %.2f (%+.1f%%/yr)"%(h,wt,100*((wt/PX)**(1/h)-1),wa,100*((wa/PX)**(1/h)-1)))
# method-only
Wa=sum(o['w']*o['A3pv'] for o in out.values()); Wb=sum(o['w']*o['B'] for o in out.values())
print("Weighted A-only (PV of yr-3 multiple) %.2f (%+.1f%%) ; B-only (DCF) %.2f (%+.1f%%)"%(Wa,100*(Wa/PX-1),Wb,100*(Wb/PX-1)))
# pass price
bear,bull=out['Bear']['val'],out['Bull']['val']
p_val=W/1.15; p_asym=(bull+2*bear)/3
print("\nPass price: value-rule (W/1.15, +15%% margin) = %.2f ; asymmetry-rule ((bull+2*bear)/3, 2:1) = %.2f ; binding = %.2f"%(p_val,p_asym,min(p_val,p_asym)))
# note: values do not depend on price
print("Price needed for 2:1 given current bull/bear: %.2f (current price %.2f)"%(p_asym,PX))
# ---------- sensitivities -----------
print("\n== Sensitivities ==")
def show(label,S2,r=R,base=BASE):
    o,w,a=run(S2,r,False,base); print("%-70s W %.1f (%+.0f%%) bear %.1f asym %.2f:1"%(label,w,100*(w/PX-1),o['Bear']['val'],a))
import copy
show("Primary",S)
show("Discount 10%",S,0.10)
S2=copy.deepcopy(S); S2['Bear']['w'],S2['Base']['w'],S2['Bull']['w']=.40,.45,.15; show("Weights 40/45/15 (bear-heavy)",S2)
S2=copy.deepcopy(S); S2['Bear']['w'],S2['Base']['w'],S2['Bull']['w']=.35,.45,.20; show("Weights 35/45/20",S2)
S2=copy.deepcopy(S); S2['Bull']['mult']=15.0; show("Bull multiple 15x (spec-literal: 'near current ~14.9x')",S2)
S2=copy.deepcopy(S); S2['Base']['mult']=15.0; S2['Bull']['mult']=16.0; show("Base 15x, Bull 16x (no re-rating at all)",S2)
S2=copy.deepcopy(S); S2['Bear']['g']=[0,-.10,-.12,-.10,-.08,-.05,-.03,0,0,0]; S2['Bear']['mult']=9.0; show("Harsher bear: FCF -35% by y6 path, 9x",S2)
S2=copy.deepcopy(S); S2['Bear']['g']=[0,-.10,-.12,-.10,-.08,-.05,-.03,0,0,0]; S2['Bear']['mult']=9.0; S2['Bear']['w'],S2['Base']['w'],S2['Bull']['w']=.40,.45,.15; show("Harsher bear + 40/45/15",S2)
S2=copy.deepcopy(S); show("Base FCF = reported TTM less SBC (8,643; no FTC norm.)",S2,base=8643)
for k in S2: S2[k]['tg']=min(S2[k]['tg'],.025)
show("TG capped 2.5%",S2)
# bear detail
g=S['Bear']['g']; f=BASE
for x in g: f*=1+x
print("\nBear: FCF-after-SBC y10 %.0f vs now %d (%.0f%%); y3 %.0f"%(f,BASE,100*(f/BASE-1),out['Bear']['fcf3']))
# what bear FCF fall does price imply? Find uniform decline over 10 yrs making equity value = price with tg 1.5%
lo,hi=-0.3,0.1
for _ in range(100):
    mid=(lo+hi)/2; v=(dcf(BASE,[mid]*10,R,0.015)[0]-ONE)/SH
    lo,hi=(mid,hi) if v<PX else (lo,mid)
print("Break-even: FCF can change %.2f%%/yr for 10 yrs (then TG 1.5%%) before DCF value = price (equity, one-offs deducted)"%(100*mid))
