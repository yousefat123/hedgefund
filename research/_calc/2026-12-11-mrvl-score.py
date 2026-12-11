import itertools
def pillar(v): 
    v=[x for x in v if x is not None]; return sum(v)/len(v)*50
def comp(P): return round(.25*P[0]+.20*P[1]+.25*P[2]+.15*P[3]+.15*P[4])
base=dict(
 P1=[0,2,2,0,0],   # ROIC 8.9% (0), trend -3.1%->+8.9% (+2), GM GAAP +7.9pts (+2), GAAP op margin 17.5% (0), FCF margin after SBC 8.0% (0)
 P2=[0,2,1,2],     # rev CAGR 11.4% (0), TTM 35.1% (+2), FCF/sh CAGR post-SBC 14.2% (+1), guidance raised above cons (+2)
 P3=[None,-2,-2,-2,1],  # fwdPE vs 5y median NULL; EV/FCF post-SBC 170x; FCF yield 0.59%; RDCF 33.9% vs 14.2% (>1.5x); weighted +20% (+1)
 P4=[1,0,2,0],     # ND/EBITDA 0.46x (+1), cov 8.1x (0), OCF/NI 5.6 (+2), commitments 9.7% mcap (0)
 P5=[-1,0,-2,1,2]) # dilution 2.2%/yr (-1), SBC 9.3% (0), top counterparty 46% (-2), moat strong (+1), governance clean (+2)
def run(b,label):
    P=[pillar(b[k]) for k in ('P1','P2','P3','P4','P5')]
    print(f"{label}: pillars {[round(x,1) for x in P]} composite {comp(P)}")
run(base,"PRIMARY")
import copy
b=copy.deepcopy(base); b['P5'][4]=-2; run(b,"governance=probe(-2)")
b=copy.deepcopy(base); b['P5'][2]=-1; run(b,"customer=direct A 22% (-1)")
b=copy.deepcopy(base); b['P1'][2]=-1; run(b,"GM non-GAAP basis (-1)")
b=copy.deepcopy(base); b['P1'][4]=1; b['P2'][2]=0; b['P3'][2]=-1; run(b,"pre-SBC FCF reads (FCFm +1, FCF/sh 0, yield -1)")
b=copy.deepcopy(base); b['P4'][3]=-1; run(b,"OBS incl. merger termination fee (-1)")
b=copy.deepcopy(base); b['P3'][4]=0; run(b,"weighted vs price at standalone +13% -> +1 (same) / at 0 (if overlay removed)")
b=copy.deepcopy(base); b['P1'][0]=-1; run(b,"ROIC end-IC 8.0% (-1)")
# best-case stack
b=copy.deepcopy(base); b['P1'][4]=1; b['P2'][2]=0; b['P3'][2]=-1; b['P5'][2]=-1; run(b,"best reasonable stack")
b=copy.deepcopy(base); b['P5'][4]=-2; b['P5'][2]=-2; b['P4'][3]=-1; b['P1'][2]=-1; run(b,"worst reasonable stack")
