"""Visa FA scoring + pass-price sensitivities. Inputs: see 2026-12-06-v-fin.py / -val.py outputs."""
def pillar(xs):
    x=[v for v in xs if v is not None]; return sum(x)/len(x)*50, len(x), len([v for v in xs if v is None])
P1=pillar([2,2,None,2,2])      # ROIC 53.5%, trend +7.4pts, GM null, OM 61.2%, FCF m 48.1%
P2=pillar([1,1,0,0])           # rev CAGR 12.02%, TTM 14.8%, FCF/sh CAGR 6.98%, guidance in line
def p3(fpe): return pillar([fpe,-1,0,-2,-1])  # fwd PE vs 5yr median (null), EV/FCF 37.1x, FCF yld 2.72%, RDCF 1.94x hist, wtd -22.4%
P3=p3(None)
P4=pillar([1,2,1,2]); P5=pillar([2,1,0,1,0])
w=[.25,.20,.25,.15,.15]
def comp(p1,p2,p3_,p4,p5): return sum(a*b for a,b in zip(w,[p1,p2,p3_,p4,p5]))
c=comp(P1[0],P2[0],P3[0],P4[0],P5[0])
print("P1 %.0f P2 %.0f P3 %.0f P4 %.0f P5 %.0f -> composite %.2f"%(P1[0],P2[0],P3[0],P4[0],P5[0],c))
print("nulls: P1 %d, P3 %d => total %d (+0 others)"%(P1[2],P3[2],P1[2]+P3[2]))
for f in (-2,-1,0): print("  if fwd P/E sub-metric = %d: composite %.1f"%(f,comp(P1[0],P2[0],p3(f)[0],P4[0],P5[0])))
# sensitivity: reverse DCF vs revenue history (-1), weighted vs price using Method A only (-1 -> 0)
alt=pillar([-1,0,-1 if False else 0,-1,-1]); print("  rDCF vs rev history (-1) & A-only valuation (0):",round(comp(P1[0],P2[0],pillar([None,-1,0,-1,0])[0],P4[0],P5[0]),1))
print("  best case (fwdPE 0, rDCF -1, wtd 0): %.1f"%comp(P1[0],P2[0],pillar([0,-1,0,-1,0])[0],P4[0],P5[0]))
