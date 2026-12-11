import csv, importlib.util, sys
P=61.61; SH=351.8
# composite variants
def comp(p1,p2,p3,p4,p5): return .25*p1+.20*p2+.25*p3+.15*p4+.15*p5
def pill(xs):
    v=[x for x in xs if x is not None]; return sum(v)/len(v)*50
# headline A: ROE 0, trend +2, GM null, opm 0, FCF A +1
P1=pill([0,2,None,0,1]); P2=pill([2,2,-2,1]); P3=pill([None,1,0,-2,-2]); P4=pill([2,-1,2,-2]); P5=pill([-2,-1,-1,0,0])
print('A pillars',[round(x,1) for x in (P1,P2,P3,P4,P5)],'composite %.1f'%comp(P1,P2,P3,P4,P5))
# variants
P1b=pill([0,2,None,0,-2]); P3b=pill([None,-2,-2,-2,-2]); P4b=pill([2,-1,-2,-2])
print('B (FCF after net HFI growth) pillars',[round(x,1) for x in (P1b,P2,P3b,P4b,P5)],'composite %.1f'%comp(P1b,P2,P3b,P4b,P5))
P4c=pill([2,-1,2,2]); print('A, OBS accrued: P4 %.1f composite %.1f'%(P4c,comp(P1,P2,P3,P4c,P5)))
P5c=pill([-2,0,-1,0,0]); print('A, SBC ex-warrants 6.0%% (0): P5 %.1f composite %.1f'%(P5c,comp(P1,P2,P3,P4,P5c)))
P3d=pill([None,1,0,1,-2]); print('A, reverse test = FCF DCF (below hist, +1): P3 %.1f composite %.1f'%(P3d,comp(P1,P2,P3d,P4,P5)))
P3e=pill([None,1,0,1,0]); print('best case: FCF-DCF reverse +1, scenario value fair(0): P3 %.1f; OBS accrued, SBC ex-warr: composite %.1f'%(P3e,comp(P1,P2,P3e,P4c,P5c)))
print('interest cover (OI+funding)/funding TTM: %.2f'%((540.3+478.4)/478.4),' funding TTM %.1f'%(454.016-110.027+134.373))
print('provision+LPC pct GMV Q1FY27 %.2f vs %.2f'%((259.357+82.573)/14400*100,(162.752+71.552)/10800*100), ' TTM LPC %.1f'%(311.864-71.552+82.573))
# V3 lender-form: implied constant 10y NI growth from FY27 NI 717 s.t. RI value == price (CoE 12.5%, 9%)
def ri_val(ni0,g,coe,k=1.0,BV0=5483.824):
    ni=[ni0*(1+g)**i for i in range(10)]
    bv=[BV0]
    for x in ni: bv.append(bv[-1]+k*x)
    pv=sum((ni[t-1]-coe*bv[t-1])/(1+coe)**t for t in range(1,11))
    roe10=ni[9]/bv[9]; roeT=coe+.5*(roe10-coe)
    pv+=(roeT-coe)*bv[10]/(coe-.03)/(1+coe)**10
    return (bv[0]+pv)/SH*(1+coe)**.45
for coe in (.125,.09):
    for k in (1.0,0.6):
        lo,hi=0,1.5
        for _ in range(100):
            m=(lo+hi)/2
            if ri_val(717,m,coe,k)<P: lo=m
            else: hi=m
        print('implied 10y NI growth from FY27 717: CoE %.1f%% k=%.1f -> %.1f%%'%(coe*100,k,m*100))
# bear floor test
bvps=5750/338.919
bear,base,bull=11.66,39.99,74.03
for fl in (bear,bvps):
    w=.25*fl+.5*base+.25*bull; print('bear %.2f weighted %.2f %+.1f%% asym %.2f'%(fl,w,(w/P-1)*100,(bull-P)/(P-fl)))
# price series stats (data to 2026-11-27)
rows=list(csv.DictReader(open('/home/claude/hedgefund/data/prices/AFRM.csv')))
c=[float(r['close']) for r in rows]; 
sma200=sum(c[-200:])/200; sma200p=sum(c[-210:-10])/200
print('last csv close',rows[-1]['date'],c[-1],'SMA200 %.2f (10 sessions earlier %.2f)'%(sma200,sma200p),'52w high %.2f low %.2f'%(max(c[-252:]),min(c[-252:])))
print('price 61.61 vs SMA200 %+.1f%%'%((P/sma200-1)*100), 'vs 52wk high %.1f%%'%((P/max(c[-252:])-1)*100))
print('ADV20 $M %.0f'%(sum(float(r['close'])*float(r['volume']) for r in rows[-20:])/20/1e6))
# P/S window
for d,sh,rev,px in (('2025-06-30',342.565,3224.412,69.14),('2026-06-30',349.731,4261.082,81.55),('2026-09-30',351.8,4590.0,69.23),('2026-12-10',351.8,4590.0,61.61)):
    print('P/S',d,'%.2f'%(px*sh/rev))
