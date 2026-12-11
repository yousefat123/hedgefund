import csv, statistics as st
rows=list(csv.DictReader(open('/home/claude/hedgefund/data/prices/ADBE.csv')))
c=[float(r['close']) for r in rows]; v=[float(r['volume']) for r in rows]
print("rows",len(rows),"last",rows[-1]['date'],c[-1])
adv=sum(ci*vi for ci,vi in zip(c[-20:],v[-20:]))/20; print("20d ADV $M %.0f"%(adv/1e6))
sma200=sum(c[-200:])/200; sma200_prev=sum(c[-221:-21])/200
print("SMA200 %.2f (21d ago %.2f, %+.1f%%) close %.2f"%(sma200,sma200_prev,(sma200/sma200_prev-1)*100,c[-1]))
print("52w high in csv %.2f"%max(c[-252:]))
def pillar(xs):
    xs=[x for x in xs if x is not None]; return sum(xs)/len(xs)*50, len(xs)
P1=[2,2,0,2,2]       # ROIC 59.5%, ROIC trend (FY24-26, 21% notional: 45.0->60.5), GM -0.2pt vs 3yr avg, op margin 35.4, FCF margin 38.4 (30.5 after SBC)
P2=[0,1,2,-1]        # rev CAGR 11.1, TTM 12.1, FCFa/sh CAGR 21.4 (GAAP FCF/sh 19.2 -> +1), guidance -1
P3=[None,2,2,2,2]    # fwd P/E vs 5y median NULL; EV/FCFa 10.0x; FCF yield 10.1%; rev DCF -3.5% ; weighted +31.6%
P4=[1,2,2,0]         # ND/EBITDA 0.01; coverage 36x; OCF/NI 1.43; obligations 8.4% of mcap
P5=[2,0,1,-1,1]      # shares -4.6%/yr; SBC 7.9%; no 10% customer; moat eroding; governance minor
W=[.25,.20,.25,.15,.15]
def comp(p):
    ps=[pillar(x)[0] for x in p]; return sum(w*s for w,s in zip(W,ps)),ps
base,ps=comp([P1,P2,P3,P4,P5]); print("pillars",[round(x,1) for x in ps],"composite %.1f"%base)
def alt(name,**kw):
    d=dict(P1=P1,P2=P2,P3=P3,P4=P4,P5=P5); 
    for k,x in kw.items(): d[k]=x
    c_,p_=comp([d[k] for k in ['P1','P2','P3','P4','P5']]); print(f"{name}: {c_:.1f}")
alt("governance -2 (probe reading)",P5=[2,0,1,-1,-2])
alt("governance 0 (disclosed, unquantified)",P5=[2,0,1,-1,0])
alt("moat 0 (moderate)",P5=[2,0,1,0,1])
alt("guidance 0 (maintained)",P2=[0,1,2,0])
alt("GAAP FCF/sh (+1) instead of after-SBC",P2=[0,1,1,-1])
alt("weighted-value +1 (weights 35/45/20: +21%)",P3=[None,2,2,2,1])
alt("worst combined (gov -2, moat -1, guidance -1, weighted +1)",P5=[2,0,1,-1,-2],P3=[None,2,2,2,1])
alt("fwd P/E null scored -? (not allowed; shown if +2 / -2)",P3=[2,2,2,2,2]); alt("fwd P/E -2",P3=[-2,2,2,2,2])
# A-only asymmetry
A={'Bear':100.5,'Base':229.0,'Bull':348.8}; p=208.10
print("A-only asym %.2f:1 ; A-only weighted %.1f (%+.1f%%)"%((A['Bull']-p)/(p-A['Bear']),.25*A['Bear']+.5*A['Base']+.25*A['Bull'],(.25*A['Bear']+.5*A['Base']+.25*A['Bull'])/p*100-100))
