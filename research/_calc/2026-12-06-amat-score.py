# AMAT FA score (L12: P1/P3 on mid-cycle). Sub-metric scores justified in the report.
P={'P1':[2,-1,1,1,1],'P2':[0,1,-2,1],'P3':[-2,-1,0,-1,-1],'P4':[2,2,1,1],'P5':[1,1,-1,1,1]}
W={'P1':.25,'P2':.20,'P3':.25,'P4':.15,'P5':.15}
def comp(P):
    s={k:sum(v)/len(v)*50 for k,v in P.items()}; return s,sum(W[k]*s[k] for k in W)
s,c=comp(P); print({k:round(v) for k,v in s.items()},"composite %.2f -> %d"%(c,round(c)))
# sensitivity: P3 on reported/TTM basis (fwd P/E 16.7x -> 0; EV/FCF 40x -1; yield 2.1-2.4% -1; RDCF -1; weighted -1)
P2_=dict(P); P2_['P3']=[0,-1,-1,-1,-1]; print("alt P3 reported basis",round(comp(P2_)[1],1))
# sensitivity: customer conc 0 instead of -1, governance as is
P3_=dict(P); P3_['P5']=[1,1,0,1,1]; print("customer 0 ->",round(comp(P3_)[1],1))
# off-BS sens: +$5B Besi commitment -> (11,165+5,000)/256,988
print("commitments incl. hypothetical +5B: %.1f%%"%((11165+5000)/256988*100))
# best case: all sensitivities favourable
P4_=dict(P); P4_['P3']=[0,0,0,0,0]; P4_['P5']=[1,1,0,1,1]; print("generous (P3 all 0, customer 0):",round(comp(P4_)[1],1))
