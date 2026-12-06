# MU FA composite (L12 mid-cycle basis) + sensitivities. Inputs from 2026-12-06-mu-fin.py / -val.py output.
P1=[2,2,2,1,-1]   # ROIC 5y avg 30.0 (+2); trend +130pts (+2); GM vs 3y avg +33pts (+2); OM 5y avg 22.9 (+1); FCF m 5y simple avg 4.0 (-1)
P2=[2,2,-2,2]     # rev CAGR 3y 104.6 / TTM YoY 256 / FCF/sh neg base / guide 61.5 vs cons 56.77
P3=[None,-2,-1,2,2] # fwd PE vs 5y median NULL; EV/FCF mid-cycle 67x; FCF yield mid-cycle 1.4%; rDCF 21.0% vs 44.3% (0.47x); weighted +69%
P4=[2,2,2,2]
P5=[-1,2,1,0,2]   # dilution ~1.0%/yr; SBC 1.0%; top cust <10% (bound); moat moderate; governance clean
def pil(x):
    v=[a for a in x if a is not None]; return sum(v)/len(v)*50
def comp(a):
    w=[.25,.20,.25,.15,.15]; return sum(wi*pil(p) for wi,p in zip(w,a))
base=[P1,P2,P3,P4,P5]
print("pillars",[round(pil(p),1) for p in base],"composite %.1f"%comp(base))
# peak basis (TTM as reported)
P1p=[2,2,2,2,2]; P3p=[None,2,2,2,2]
print("PEAK basis pillars P1 %.0f P3 %.0f composite %.1f"%(pil(P1p),pil(P3p),comp([P1p,P2,P3p,P4,P5])))
# conservative: ROIC ex-FY26 6.8% (-1), trend 0 ; FCF yield/EV-FCF same; rDCF on alt base 21% unchanged; scenario value haircut to B-only +24% -> +1
P1c=[-1,0,2,1,-1]; P3c=[None,-2,-1,2,1]
print("CONSERVATIVE pillars P1 %.0f P3 %.0f composite %.1f"%(pil(P1c),pil(P3c),comp([P1c,P2,P3c,P4,P5])))
# bear-weight breakeven (base:bull stay 2:1 of remainder)
bear,base_,bull=356,1117,2321
for pb in (.25,.4,.5,.6,.7):
    r=1-pb; W=pb*bear+r*(2/3*base_+1/3*bull); print("bear w %.0f%% -> %.0f (%+.0f%%)"%(pb*100,W,(W/727.08-1)*100))
from math import isclose
lo,hi=0,1
for _ in range(60):
    m=(lo+hi)/2; W=m*bear+(1-m)*(2/3*base_+1/3*bull)
    lo,hi=(m,hi) if W>727.08 else (lo,m)
print("breakeven bear weight (W=price): %.0f%%"%(m*100))
# ADV
print("ADV $ ~ %.1fB (36.4M sh x 727)"%(36.436*727.08/1000))
print("buyback auth 35.16B / mcap 833.96B = %.1f%%"%(35.16/833.96*100))
print("Pre-print position: 7 sh; +/-10%% move = %+.0f USD"%(7*727.08*.10))
print("FQ1 guide EPS 37.84 x4 = %.0f -> P/E on run-rate %.1fx ; Q1 guide rev vs Q4 +%.1f%%"%(37.84*4,727.08/(37.84*4),(61.5/54.229-1)*100))
