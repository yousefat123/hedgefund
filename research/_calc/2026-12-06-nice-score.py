"""NICE FA score per fa-metric-spec.md. Inputs from nice-fin.py / nice-val.py."""
def pil(xs):
    v=[x for x in xs if x is not None]; return sum(v)/len(v)*50
P1=pil([0,-1,-1,0,0])
P2=pil([0,0,1,-1])
P3=pil([None,1,1,2,1])          # fwd P/E vs 5y median null; EV/FCF & yield after SBC; reverse DCF; scenario +23.5%
P3_rep=pil([None,2,2,2,1])      # reported (pre-SBC) FCF basis, for reference
P4=pil([2,2,2,0])
P5=pil([1,0,None,0,2])          # customer concentration null
def comp(a,b,c,d,e): return 0.25*a+0.20*b+0.25*c+0.15*d+0.15*e
print("P1 %.1f P2 %.1f P3 %.1f (reported-FCF basis %.1f) P4 %.1f P5 %.1f"%(P1,P2,P3,P3_rep,P4,P5))
c=comp(P1,P2,P3,P4,P5); c2=comp(P1,P2,P3_rep,P4,P5)
print("composite %.2f -> %d ; reported-FCF basis %.2f -> %d"%(c,round(c),c2,round(c2)))
# best case: P3 all +2 and P1 trend flat
print("ceiling check P3=100: %.1f"%comp(P1,P2,100,P4,P5))
