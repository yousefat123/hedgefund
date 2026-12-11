def pil(xs):
    v=[x for x in xs if x is not None]; return sum(v)/len(v)*50, len(xs)-len(v)
def comp(p1,p2,p3,p4,p5):
    ps=[pil(x) for x in (p1,p2,p3,p4,p5)]
    c=.25*ps[0][0]+.20*ps[1][0]+.25*ps[2][0]+.15*ps[3][0]+.15*ps[4][0]
    return round(c,1),[round(p[0],1) for p in ps],sum(p[1] for p in ps)
# P1: ROE 19.1%->+1 (ROTCE 20.5% would be +2), trend +2 literal, GM null, op margin 45.7% +2, FCF margin +2
# P2: rev CAGR +2, TTM +1, FCF/sh -2 (neg FY22 base), guidance null
# P3: fwdPE null, EV/FCF(norm 35.2x) -1, yield(norm 2.7%) 0, reverse-vs-history null, weighted 0
# P4: net cash +2, coverage +2, OCF/NI .97 0, OBS null
# P5: shares -1 (1.5%/yr), SBC 6.9% 0, Citadel 17% 0, moat 0, governance 0 (dual-class disclosed)
base=dict(p1=[1,2,None,2,2],p2=[2,1,-2,None],p3=[None,-1,0,None,0],p4=[2,2,0,None],p5=[-1,0,0,0,0])
print('A headline (norm FCF, 9%, literal mult)',comp(**base))
v=dict(base); v['p1']=[2,2,None,2,2]; print('ROTCE +2',comp(**v))
v=dict(base); v['p1']=[1,-1,None,2,2]; print('trend falling -1',comp(**v))
v=dict(base); v['p3']=[None,1,1,None,0]; print('B reported FCF',comp(**v))
v=dict(base); v['p3']=[None,-1,0,None,-1]; print('12.5% CoE weighted -15.8% (-1)',comp(**v))
v=dict(base); v['p3']=[None,-1,0,None,-2]; print('judgment multiples -25% (-2)',comp(**v))
v=dict(base); v['p3']=[None,-1,0,None,-2]; v['p1']=[1,-1,None,2,2]; print('worst: judgment + trend -1',comp(**v))
v=dict(base); v['p3']=[None,1,1,None,0]; v['p1']=[2,2,None,2,2]; print('best: reported FCF + ROTCE',comp(**v))
