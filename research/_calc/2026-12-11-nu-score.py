"""NU FA scoring per spec v1. None = null. Variant 1 = strict (TTM-only where spec says TTM; no FY fill). Variant 2 = fiscal-year fill (FY25 for TTM FCF items, total CAR 16.6% for CET1)."""
def avg(l):
    v=[x for x in l if x is not None]; return (sum(v)/len(v)*50) if v else None
def run(name,P1,P2,P3,P4,P5):
    ps=[avg(P1),avg(P2),avg(P3),avg(P4),avg(P5)]; w=[.25,.2,.25,.15,.15]
    comp=sum(p*x for p,x in zip(ps,w)); nulls=sum(x is None for L in (P1,P2,P3,P4,P5) for x in L)
    print(name,[round(p) for p in ps],'composite',round(comp,1),'->',round(comp),'nulls',nulls)
# P1: ROE, ROE trend, GM, OpM, FCF margin
# P2: rev CAGR, rev TTM yoy, FCF/sh CAGR, guidance
# P3: fwdPE, EV/FCF, FCF yield, reverse, scenario
# P4: CET1, int cov, OCF/NI, OBS
# P5: shares, SBC, cust conc, moat, governance
run('V1 strict',[2,None,None,None,None],[2,2,2,None],[None,None,None,-1,-1],[None,-2,2,None],[-1,2,2,1,0])
run('V2 FY-fill',[2,None,None,None,1],[2,2,2,None],[None,1,1,-1,-1],[2,-2,2,None],[-1,2,2,1,0])
# governance probe variant not applicable; sensitivity: moat 0, cust conc null
run('V2 harsh (moat 0, conc null, int cov -2)',[2,None,None,None,1],[2,2,2,None],[None,1,1,-1,-1],[2,-2,2,None],[-1,2,None,0,0])
run('V2 + reverse test scored on NI growth (+2)',[2,None,None,None,1],[2,2,2,None],[None,1,1,2,-1],[2,-2,2,None],[-1,2,2,1,0])
