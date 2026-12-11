import numpy as np
avg=lambda l:np.mean([x for x in l if x is not None])*50
W=dict(P1=.25,P2=.20,P3=.25,P4=.15,P5=.15)
def comp(p): 
    s={k:avg(v) for k,v in p.items()}; return s,round(sum(W[k]*s[k] for k in W))
# Reading A (primary): company-adjusted FCF after LTRP accrual
A=dict(
 P1=[+1,None,-2,-1,-1],           # ROIC 17.0% ; trend NULL ; GM -4.9pts ; OM 7.4% ; FCF margin 2.4% (adj after LTRP)
 P2=[+2,+2,None,None],            # rev CAGR 40.0% ; 9M YoY 47.8% ; FCF/sh CAGR NULL ; guidance NULL (none issued)
 P3=[None,-2,-1,-2,+2],           # fwd PE vs 5y median NULL ; EV/FCF 65x ; FCF yld 1.2% ; revDCF 23.4% vs hist 1.4% ; scenario +45%
 P4=[0,+1,+2,0],                  # ND/EBIT<=1.5x (EBITDA unknown, upper bound) ; EBIT/int 10.6x (9M) ; OCF/NI 5.1 ; commitments 6.1% mcap
 P5=[0,+2,+2,+1,+1])              # shares -0.42%/y ; LTRP 0.74% rev ; no top customer ; moat strong ; tax disputes minor
print("A primary",comp(A))
# Reading B: ex-credit-growth FCF (OCF-capex-dLoans), 10.3% margin; EV/FCF 19.8x, yield 5.35%, revDCF 4.1% vs hist 73.7%
B=dict(A); B['P1']=[+1,None,-2,-1,0]; B['P3']=[None,+1,+1,+2,+2]
print("B ex-credit",comp(B))
# Reading C: ROE substitution (23.0% -> +2) on top of A
C=dict(A); C['P1']=[+2,None,-2,-1,-1]; print("A + ROE substitution",comp(C))
# Reading D: A with off-BS incl. buyer-protection max exposure (18.5% -> -1)
D=dict(A); D['P4']=[0,+1,+2,-1]; print("A + off-BS incl buyer protection",comp(D))
# weighted value sensitivity: scenario score if weighted<=+30%? A-only +30.1% ->+2 still ; if B... 
E=dict(A); E['P3']=[None,-2,-1,-2,+1]; print("A with scenario +10..30%",comp(E))
# null count (primary)
print("nulls primary:",sum(x is None for v in A.values() for x in v))
