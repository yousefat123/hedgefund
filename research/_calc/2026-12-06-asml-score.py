# FA composite for ASML (cyclical -> L12: profitability/valuation on mid-cycle; peak shown). Inputs from -fin.py and -val.py outputs.
def avg(xs):
    xs=[x for x in xs if x is not None]; return sum(xs)/len(xs)*50
W=dict(P1=.25,P2=.20,P3=.25,P4=.15,P5=.15)
# P1: ROIC TTM 52.6% (+2); ROIC trend FY22 44.8% -> FY25 41.7% = -3.2 pts (falling, -1); GM TTM 54.3 vs 3y avg 51.8 = +2.5 (+1) [vs 5y mid 51.7: +2.6, +1];
#     OM mid-cycle FY21-25 avg 33.3% (+2) [TTM peak 38.6% also +2]; FCF margin mid-cycle 31.5% (+2) [reported TTM 53.2% also +2]
P1=[2,-1,1,2,2]
# P2: rev CAGR FY22-25 15.6% (+1); TTM YoY 22.5% (+1); FCF/sh CAGR FY22-25 16.3% (+1); guidance FY26 raised 3rd time to 44-45B, consensus ~44.5B = in line, raised (+1)
P2=[1,1,1,1]
# P3: fwd P/E vs own 5y median = NULL (only aggregator ~38x avg, unusable L4/L5); EV/FCF mid-cycle after SBC 37.7x (-1) [reported TTM 21.9x = +1];
#     FCF yield mid-cycle 2.60% (0) [reported 4.47% = +1]; rDCF implied 13.3% vs hist 16.3% (diff -3.0 pts -> within +-3 => 0); weighted -17.9% (-1)
impl,hist=0.133,0.163
print("rDCF diff vs FCF/sh hist: %.1f pts ; vs rev hist 15.6%%: %.1f pts"%((impl-hist)*100,(impl-0.156)*100))
P3=[None,-1,0,0,-1]
P3_reported=[None,1,1,0,-1]
# P4: net cash (+2) ; EBIT/interest FY25 95.5x (+2) ; OCF/NI FY23-25 1.17 (+1) ; purchase obligations 12.7B / mcap EUR 469.9B = 2.70% (+1)
P4=[2,2,1,1]
# P5: share count FY22-25 -0.77%/yr (+1) ; SBC 0.55% of sales (+2) ; top customer 23.9% (-1) ; moat strong+widening (+2, judgement) ; governance clean (+2)
P5=[1,2,-1,2,2]
sc=dict(P1=avg(P1),P2=avg(P2),P3=avg(P3),P4=avg(P4),P5=avg(P5))
comp=sum(W[k]*sc[k] for k in W)
print("PRIMARY (mid-cycle, null excluded):",{k:round(v,1) for k,v in sc.items()},"composite %.2f -> %d"%(comp,round(comp)))
sc2=dict(sc); sc2['P3']=avg(P3_reported); c2=sum(W[k]*sc2[k] for k in W)
print("REFERENCE (peak/reported TTM FCF in P3 -- NOT binding, L12):",round(sc2['P3'],1),"composite %.2f -> %d"%(c2,round(c2)))
# sensitivity: if the fwd P/E null were scored +2 from aggregator (not permitted), or 0/-2
for v in (2,1,0,-2):
    s3=avg([v,-1,0,0,-1]); c=sum(W[k]*(s3 if k=='P3' else sc[k]) for k in W)
    print(f"  if fwd P/E sub-metric were {v:+d}: P3 {s3:.1f}, composite {c:.1f} -> {round(c)}")
# P1 without trend (if PM prefers) etc
print("Nulls: 1 (fwd P/E vs 5y median) -> V6 not triggered (needs >=3)")
# base-exit multiple needed for base to hit price (A leg) -- cross-check on aggregator 37x
R=0.09; DIV=7.52; FX=1.0801
eps3=55.3; B0=857.0
for m in (25,30,35,37):
    A0=eps3*m/(1+R)**3+sum(DIV/(1+R)**t for t in (1,2,3)); v=(A0+B0)/2*FX
    print(f"  Base value if exit trailing P/E {m}x: USD {v:,.0f} ({(v/1323.35-1)*100:+.0f}% vs price)")
