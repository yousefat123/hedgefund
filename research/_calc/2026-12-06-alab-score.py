# ALAB FA score per frameworks/fa-metric-spec.md v1. None = null (excluded from average, counts toward V6).
def pil(xs):
    v=[x for x in xs if x is not None]; return 50*sum(v)/len(v)
def comp(P1,P2,P3,P4,P5): return .25*P1+.20*P2+.25*P3+.15*P4+.15*P5
# SBC-consistent primary
P1=pil([2,2,0,1,0])          # ROIC 51% ; trend rising ; GM +0.2pt ; OPM 25.5% ; FCF margin after SBC 6.9% (reported 22.1% would be +1)
P2=pil([2,2,-2,None])        # CAGR 171% ; TTM 115% ; FCF/sh negative base FY23 ; guidance vs consensus null
P3=pil([0,-2,-2,2,-2])       # fwd PE (SBC-consistent: 0; literal +2) ; EV/FCF 337x/105x ; FCF yld 0.29%/0.92% ; RDCF implied 47% < 1/2 of 115-171% ; weighted -38%
P4=pil([2,2,2,2])
P5=pil([-1,-2,-2,0,1])
c=comp(P1,P2,P3,P4,P5)
print('PRIMARY (SBC-consistent): P1 %.1f P2 %.1f P3 %.1f P4 %.1f P5 %.1f -> composite %.1f => %d'%(P1,P2,P3,P4,P5,c,round(c)))
P1l=pil([2,2,0,1,1]); P3l=pil([2,-2,-2,2,-2])
cl=comp(P1l,P2,P3l,P4,P5)
print('LITERAL (reported FCF margin, non-GAAP fwd PE vs own avg): P1 %.1f P3 %.1f -> composite %.1f => %d'%(P1l,P3l,cl,round(cl)))
# bounds: what if the null (guidance) were +2 / -2
for g in (2,-2):
    print('guidance null=%d -> composite %.1f'%(g,comp(P1,pil([2,2,-2,g]),P3,P4,P5)))
