"""BKNG FA scoring per frameworks/fa-metric-spec.md v1. Inputs from -fin.py / -val.py outputs (2026-12-06)."""
def pillar(xs):
    x=[v for v in xs if v is not None]; return sum(x)/len(x)*50, len(x), len(xs)-len(x)
W=[.25,.20,.25,.15,.15]
def comp(ps): return sum(w*p for w,p in zip(W,ps))
# P1: ROIC TTM 75.5% (+2), trend 39.9%(FY23)->53.1%(FY25)->75.5% (+2), GM null (no cost of revenue), op margin 32.8% (+2), FCF margin 32.8% (+2)
P1=pillar([2,2,None,2,2])
# P2: rev CAGR FY22-25 16.35% (+1), TTM rev growth 8.0% GAAP / 11.5% adj (0), FCF/sh CAGR 21.75% (+2), guidance: FY26 maintained, Q3 beat top of guide, Q4 soft (0)
P2=pillar([1,0,2,0])
# P3: fwd P/E vs own 5-yr median NULL, EV/FCF norm after SBC 15.3x (+1), FCF yield norm after SBC 6.80% (+2), rDCF implied 1.1% vs FCF/sh hist 21.7% (+2), weighted +25.1% (+1)
def p3(fpe=None,wtd=1,evfcf=1,yld=2,rdcf=2): return pillar([fpe,evfcf,yld,rdcf,wtd])
P3=p3()
# P4: ND/EBITDA 0.43x (+1), coverage 8.3x (0), OCF/NI 1.61 (+2), off-BS 1.93% (+2)
P4=pillar([1,0,2,2])
# P5: shares -6.6%/yr (+2), SBC 2.1% (+1), customer conc (+2, inferred: consumer base, no 10% customer disclosure), moat strong not widening (+1), governance literal 'probe' bucket (-2)
def p5(gov=-2,cust=2,moat=1): return pillar([2,1,cust,moat,gov])
P5=p5()
ps=[P1[0],P2[0],P3[0],P4[0],P5[0]]
print("P1 %.1f P2 %.1f P3 %.1f P4 %.1f P5 %.1f"%tuple(ps)); print("COMPOSITE %.2f -> %d"%(comp(ps),round(comp(ps))))
print("nulls: P1 %d, P3 %d total %d (V6 threshold 3)"%(P1[2],P3[2],P1[2]+P3[2]+P2[2]+P4[2]+P5[2]))
print("\nSensitivities")
def c(**kw):
    p3k={k:kw[k] for k in ('fpe','wtd','evfcf','yld','rdcf') if k in kw}
    p5k={k:kw[k] for k in ('gov','cust','moat') if k in kw}
    return comp([P1[0],P2[0],p3(**p3k)[0],P4[0],p5(**p5k)[0]])
print("governance +1 (minor issue) instead of -2: %.1f"%c(gov=1))
print("fwd P/E scored vs aggregator FY-end median 20.8x (current 12.4x = -41%% -> +2): %.1f ; with gov +1: %.1f"%(c(fpe=2),c(fpe=2,gov=1)))
print("weighted value sub-metric 0 (if bear-heavy weights, +10%%): %.1f"%c(wtd=0))
print("weighted -> 0 and EV/FCF reported (+2): %.1f"%c(wtd=0,evfcf=2))
print("customer concentration null (3 nulls -> V6 fires): composite on non-null %.1f"%c(cust=None) if False else "customer concentration treated null -> V6 would fire (3 nulls)")
print("moat eroding (-1): %.1f ; moat moderate (0): %.1f"%(c(moat=-1),c(moat=0)))
print("worst combined: gov -2, moat -1, wtd 0, fpe null: %.1f"%c(moat=-1,wtd=0))
