# Sensitivity of weighted value to base-case margin / multiple / weights (same model as -val.py)
px=191.54; sh0=392.7; nd=666.8; er=268.7; r=.09; tg=.03; rev26=14650.0
def val(g,fm,mult,earn):
    rev=rev26;revs=[]
    for x in g: rev*=1+x; revs.append(rev)
    f3=revs[2]*fm/(sh0*1.005**3)
    A0=(f3*mult-earn/(sh0*1.005**3))/(1+r)**3
    gp=list(g)+[g[-1]-(g[-1]-.03)*(i+1)/5 for i in range(5)]
    rv=rev26;fl=[]
    for x in gp: rv*=1+x; fl.append(rv*fm)
    pv=sum(x/(1+r)**t for t,x in enumerate(fl,1)); tv=fl[-1]*(1+tg)/(r-tg)/(1+r)**10
    B0=(pv+tv-nd-er-earn)/sh0
    return (A0+B0)/2
G={'bear':[.12,-.05,.05,.04,.04],'base':[.34,.18,.12,.09,.07],'bull':[.40,.25,.18,.12,.09]}
def run(bm,bmult,w=(.25,.5,.25),bearm=.11,bearx=16,bullm=.185,bullx=30):
    v=[val(G['bear'],bearm,bearx,0),val(G['base'],bm,bmult,575),val(G['bull'],bullm,bullx,1150)]
    W=sum(a*b for a,b in zip(w,v)); return v,W,(v[2]-px)/(px-v[0])
for label,kw in [('as modeled',dict(bm=.155,bmult=25)),
 ('base FCF margin 18.4% (FY26 guide incl. WC)',dict(bm=.184,bmult=25)),
 ('base exit 30x',dict(bm=.155,bmult=30)),
 ('base 18.4% + 30x',dict(bm=.184,bmult=30)),
 ('bear softer: margin 13%, 18x',dict(bm=.155,bmult=25,bearm=.13,bearx=18)),
 ('weights 15/50/35',dict(bm=.155,bmult=25,w=(.15,.5,.35))),
 ('optimistic combo: base 18.4%/30x, bear 13%/18x, w 20/50/30',dict(bm=.184,bmult=30,bearm=.13,bearx=18,w=(.2,.5,.3)))]:
    v,W,a=run(**kw); print('%-62s bear %.0f base %.0f bull %.0f | weighted %.0f (%+.0f%%) | asym %.2f:1'%(label,v[0],v[1],v[2],W,(W/px-1)*100,a))
