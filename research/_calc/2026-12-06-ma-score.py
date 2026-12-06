"""MA FA scoring per frameworks/fa-metric-spec.md v1. Inputs from 2026-12-06-ma-fin.py / -val.py. None = null."""
import csv, itertools
rows=list(csv.DictReader(open('/home/claude/hedgefund/data/prices/MA.csv')))
last=rows[-20:]; adv=sum(float(r['close'])*float(r['volume']) for r in last)/len(last)
print("20-day avg dollar volume (data/prices/MA.csv, last row %s): $%.2fB"%(rows[-1]['date'],adv/1e9))
def band(x,th,hi_good=True):
    # th = thresholds for +2,+1,0,-1 boundaries (descending if hi_good)
    a,b,c,d=th
    if hi_good: return 2 if x>=a else 1 if x>=b else 0 if x>=c else -1 if x>=d else -2
    return 2 if x<a else 1 if x<b else 0 if x<c else -1 if x<d else -2
roic=84.6; trend_pts=24.7; opm=58.6; fcfm=42.5
P1=[band(roic,(25,15,8,0)),2 if trend_pts>5 else 1,None,band(opm,(30,20,10,0)),band(fcfm,(25,15,5,0))]
rev_cagr=13.82; rev_ttm=14.6; fcfps=20.37
P2=[band(rev_cagr,(25,12,5,0)),band(rev_ttm,(25,12,5,0)),band(fcfps,(20,10,3,0)),0]
fpe=28.8; med=31.20; fpe_vs=100*(fpe/med-1)
P3=[(2 if fpe_vs<-30 else 1 if fpe_vs<-10 else 0 if fpe_vs<=10 else -1 if fpe_vs<=30 else -2),
    band(38.6,(15,25,35,50),hi_good=False),band(2.65,(6,4,2.5,1)),1,(-1 if -30<=-20.4<-10 else -2)]
P4=[1,2,1,2]
P5=[2,2,1,1,-2]
def pillar(l):
    v=[x for x in l if x is not None]; return 50*sum(v)/len(v), len(v)
w=(.25,.20,.25,.15,.15)
def comp(ps): return sum(a*b for a,b in zip(w,ps))
P=[pillar(x)[0] for x in (P1,P2,P3,P4,P5)]
print("fwd P/E %.1f vs own 5y FY-end median %.2f = %+.1f%%"%(fpe,med,fpe_vs))
for n,x in zip(("P1","P2","P3","P4","P5"),(P1,P2,P3,P4,P5)): print(n,x,"-> %.0f (n=%d)"%pillar(x))
c=comp(P); print("COMPOSITE %.2f -> %d"%(c,round(c)))
# sensitivities
alts={'gov 0 (dual-class only, no probe)':dict(P5=[2,2,1,1,0]),'off-BS -1 (net settlement exposure 13%)':dict(P4=[1,2,1,-1]),
      'fwd P/E on 2026E 33.3x (+6.7%->0)':dict(),'reverse DCF 0 (implied vs FCF CAGR 17.6 within?)':dict(P3=[P3[0],P3[1],P3[2],0,P3[4]]),
      'scenario score 0 (A-only -4%)':dict(P3=[P3[0],P3[1],P3[2],P3[3],0]),'EV/FCF after SBC 40.3x (still -1)':dict()}
res=[]
for k,d in alts.items():
    ps=dict(P1=P1,P2=P2,P3=P3,P4=P4,P5=P5); ps.update(d)
    v=comp([pillar(ps[n])[0] for n in ('P1','P2','P3','P4','P5')]); res.append(v); print("  %-50s %.1f"%(k,v))
lo=comp([pillar(P1)[0],pillar(P2)[0],pillar([0,-1,0,1,-2])[0],pillar([1,2,1,-1])[0],pillar([2,2,1,1,-2])[0]])
hi=comp([pillar(P1)[0],pillar(P2)[0],pillar([0,-1,0,1,0])[0],pillar([1,2,1,2])[0],pillar([2,2,1,1,0])[0]])
print("worst-case combo (P3 scenario=-2? no: scenario -1 kept; off-BS -1; probe -2) %.1f ; best %.1f"%(lo,hi))
print("nulls: gross margin (MA reports no cost of revenue) = 1 (<3, V6 not fired)")
