import csv,statistics as st
rows=list(csv.DictReader(open('/home/claude/hedgefund/data/prices/DASH.csv')))
cl=[float(r['close']) for r in rows]; hi=[float(r['high']) for r in rows]
last=cl[-1]; w=rows[-252:]
mx=max(float(r['high']) for r in w); mxd=[r['date'] for r in w if float(r['high'])==mx][0]
mn=min(float(r['low']) for r in w); mnd=[r['date'] for r in w if float(r['low'])==mn][0]
print("last",rows[-1]['date'],last,"252d high",mx,mxd,"low",mn,mnd,"off high %.1f%%"%((last/mx-1)*100))
sma=lambda n,o=0: st.mean(cl[len(cl)-n-o:len(cl)-o])
print("SMA200",round(sma(200),2),"SMA200 21d ago",round(sma(200,21),2),"slope %.2f%%"%((sma(200)/sma(200,21)-1)*100),"px vs SMA %.1f%%"%((last/sma(200)-1)*100))
print("FCF/sh CAGR precise",(((1826/439.686)/(1349/392.9))**0.5-1)*100)
def comp(p1,p2,p3,p4,p5): return .25*p1+.20*p2+.25*p3+.15*p4+.15*p5
avg=lambda l:sum(l)/len(l)*50
P1=avg([0,2,1,-1,0]); P2=avg([1,1,0,0]); P3=avg([-2,-1,0,0]); P4=avg([2,2,2,0]); P5=avg([-2,0,1,0])
print("P1..P5",P1,P2,P3,P4,P5,"composite",round(comp(P1,P2,P3,P4,P5),1))
P3a=avg([0,0,0,0]); print("alt SBC-not-costed in P3:",round(comp(P1,P2,P3a,P4,P5),1))
P4b=avg([2,2,2,-2]); P5b=avg([-2,0,1,-2]); print("alt worst (Instacart in commitments, probe=-2):",round(comp(P1,P2,P3,P4b,P5b),1))
print("alt best (SBC not costed, governance 0, no Instacart):",round(comp(P1,P2,P3a,P4,P5),1))
# V3 check
print("V3: implied 20.3 vs 1.5x10.0=15.0 and >20 -> mixed basis borderline; consistent reported basis 10.9<20 -> not fired")
