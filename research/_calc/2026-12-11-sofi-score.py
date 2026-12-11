"""SOFI FA scoring 2026-12-11 per frameworks/fa-metric-spec.md v1. Inputs from -fin.py / -val.py outputs.
Variants shown side by side (open PM decisions): A = literal spec (FCF-based metrics scored from filed OCF-capex, FCF<=0 -> -2);
B = strict-null (FCF-based metrics null: spec lacks lender substitutes). OBS: notional vs accrued. Governance: probe(-2) vs minor(+1)."""
import json, itertools
V=json.load(open('/home/claude/hedgefund/research/_calc/2026-12-11-sofi-val.json'))
W=V['weighted']; P=V['price']; wv=W/P-1
cagr=lambda a,b,n:(b/a)**(1/n)-1
rev_cagr=cagr(1573.535,3613.354,3); print(f"3-yr revenue CAGR FY22-25 {rev_cagr:.1%} (1,573.535 -> 3,613.354, FY22 from 8-K Q4'23 release)")
print(f"weighted vs price {wv:+.1%}")
def sc_wv(x): return 2 if x>=.30 else 1 if x>=.10 else 0 if x>=-.10 else -1 if x>=-.30 else -2
def build(var,obs,gov):
    N=None
    P1=dict(ROTCE_TTM=-1,ROTCE_trend=2,gross_margin=N,op_margin=N,FCF_margin=-2 if var=='A' else N)
    P2=dict(rev_cagr_3y=2 if rev_cagr>=.25 else 1,rev_ttm=2,FCF_sh_cagr=-2 if var=='A' else N,guidance=1)
    P3=dict(fwdPE_vs_5y_median=N,EV_FCF=-2 if var=='A' else N,FCF_yield=-2 if var=='A' else N,reverse_RI=-2,weighted_vs_price=sc_wv(wv))
    P4=dict(CET1=2,int_cov=-2,OCF_NI=-2,OBS=-2 if obs=='notional' else 2)
    P5=dict(share_chg=-2,SBC_rev=0,cust_conc=N,moat=0,governance=-2 if gov=='probe' else 1)
    return [P1,P2,P3,P4,P5]
wts=[.25,.20,.25,.15,.15]
def comp(var,obs,gov):
    ps=build(var,obs,gov); sc=[]; nulls=0
    for p in ps:
        v=[x for x in p.values() if x is not None]; nulls+=len(p)-len(v); sc.append(sum(v)/len(v)*50)
    c=sum(w*s for w,s in zip(wts,sc)); return sc,round(c),nulls
def band(c): return 'Buy' if c>=65 else 'Buy on weakness' if c>=45 else 'Watchlist' if c>=30 else 'Pass' if c>=0 else 'Avoid'
print(f"{'variant':32s} P1 P2 P3 P4 P5  composite band  nulls")
for var,obs,gov in itertools.product('AB',('notional','accrued'),('probe','minor')):
    sc,c,n=comp(var,obs,gov)
    print(f"{var} | OBS {obs:8s} | gov {gov:5s}  "+" ".join(f"{s:4.0f}" for s in sc)+f"   {c:4d} {band(c):10s} {n}")
sc,c,n=comp('A','notional','probe'); print("\nHEADLINE (A, notional, probe):",[round(s,1) for s in sc],c,band(c),"nulls",n)
# headline detail
for i,p in enumerate(build('A','notional','probe'),1): print(f"P{i}",p)
print("\nNon-binding sensitivity: pretax margin TTM 19.2% as 'operating margin' proxy would score 0 (10-20%) -> not used (L4: no proxies).")
# vetoes
print(f"\nVETOES: V3 test (L11, revenue base): implied 10-yr NI growth 24.9% (12.5% CoE) vs 1.5 x {rev_cagr:.1%} = {1.5*rev_cagr:.1%} -> NOT fired")
# bear-floor stress: if bear scenario value floored at 0.6x TBV/share (diluted 9,981/1,357.8 = 7.35)
fl=0.6*9981/1357.811; bull=V['bull']['val']; print(f"Bear floor test: 0.6x TBV/sh = {fl:.2f}; weighted would be {0.25*max(fl,V['bear']['val'])+0.5*V['base']['val']+0.25*bull:.2f}; asymmetry {(bull-P)/(P-fl):.2f}:1")
