"""MA valuation 2026-12-06. Price $668.06 = NYSE close 2026-12-04 (StockAnalysis quote page, single source). Inputs from 2026-12-06-ma-fin.py.
FCF base = TTM FCF after SBC (SBC treated as a cost). Discount 9%, TG 3% (bear 2.5%), 10-yr. Scenario assumptions = OPINION."""
PRICE=668.06; SH=872.18; ND=13474.0; MCAP=PRICE*SH; EV=MCAP+ND
R=0.09; REV0=36288.0; FCF_TTM=15430.0; SBC=637.0; FCF0=FCF_TTM-SBC; M0=FCF0/REV0
print("mcap %.0f EV %.0f FCF after SBC %.0f margin %.2f%% ; P/FCF(post-SBC) %.1f"%(MCAP,EV,FCF0,100*M0,MCAP/FCF0))
def dcf(f0,g,n=10,r=R,tg=.03):
    pv=0;f=f0
    for t in range(1,n+1): f*=1+g; pv+=f/(1+r)**t
    return pv+f*(1+tg)/(r-tg)/(1+r)**n
def solve(f0,tgt,r=R,tg=.03):
    lo,hi=-.5,1.0
    for _ in range(200):
        m=(lo+hi)/2
        if dcf(f0,m,r=r,tg=tg)<tgt: lo=m
        else: hi=m
    return m
print("\n== Reverse DCF (constant 10-yr FCF growth s.t. DCF = EV; TG 3%) ==")
for k,f in (("TTM after SBC 14,793 (primary)",FCF0),("TTM pre-SBC 15,430",FCF_TTM),("FY25 pre-SBC 16,433",16433.),("FY25 after SBC 15,836",16433.-597)):
    print("%-34s 9%%: %5.2f%%  8%%: %5.2f%%  10%%: %5.2f%%  (TG2%%,9%%: %5.2f%%)"%(k,100*solve(f,EV),100*solve(f,EV,.08),100*solve(f,EV,.10),100*solve(f,EV,.09,.02)))
print("history: FCF/sh CAGR 20.37%, FCF CAGR 17.62%, revenue CAGR 13.82%, 9M26 revenue +14.6%")
g=solve(FCF0,EV); print("implied/FCF-CAGR %.2f ; implied/FCFsh-CAGR %.2f ; implied/rev-CAGR %.2f"%(g/.1762,g/.2037,g/.1382))
print("implied perpetual growth with zero explicit growth premium: FCF/EV yield %.2f%% => at 9%% r, perpetual g = %.2f%%"%(100*FCF0/EV,100*(R-FCF0*1.0/EV)))

DIVPAYOUT=0.22  # dividends ~22% of FCF after SBC (3.48/yr x 872 = 3.0B / 14.8B)
S={
 "Bear":dict(w=.25,g=[.08,.06,.055,.05,.05],gt=.04,m=[.39,.375,.36,.35,.35],mt=.35,M=26.0,tg=.025),
 "Base":dict(w=.50,g=[.11,.105,.10,.095,.09],gt=.055,m=[.41,.41,.41,.41,.41],mt=.41,M=35.2,tg=.03),
 "Bull":dict(w=.25,g=[.13,.125,.12,.115,.11],gt=.07,m=[.42,.43,.435,.44,.44],mt=.44,M=39.4,tg=.03),
}
def path(p):
    gs=list(p['g'])
    for i in range(1,6): gs.append(p['g'][-1]+(p['gt']-p['g'][-1])*i/5)
    ms=list(p['m'])+[p['mt']]*5
    rev=[];c=REV0
    for x in gs: c*=1+x; rev.append(c)
    return rev,[rev[i]*ms[i] for i in range(10)]
def run(p,M=None,r=R):
    M=M or p['M']; rev,f=path(p); shr=(1-DIVPAYOUT)/M
    sh=[SH*(1-shr)**(t+1) for t in range(10)]
    pv=sum(f[t]/(1+r)**(t+1) for t in range(10))+f[9]*(1+p['tg'])/(r-p['tg'])/(1+r)**10
    B0=(pv-ND)/SH; o=dict(rev=rev,f=f,shr=shr,sh=sh,B0=B0)
    for N in (3,5):
        A=f[N-1]/sh[N-1]*M; Bn=B0*(1+r)**N-3.48*((1+r)**N-1)/r
        o[N]=(A,Bn)
    o['Apv']=o[3][0]/(1+r)**3; o['val']=(o['Apv']+B0)/2
    return o
res={k:run(p) for k,p in S.items()}
print("\n== Scenarios ==")
for k,r in res.items():
    p=S[k]
    print(f"{k} w={p['w']:.0%} exit P/FCF(post-SBC) {p['M']}x ; rev yr3 {r['rev'][2]:.0f} yr5 {r['rev'][4]:.0f} yr10 {r['rev'][9]:.0f} ; FCF yr1 {r['f'][0]:.0f} yr3 {r['f'][2]:.0f} yr5 {r['f'][4]:.0f} ; shrink {100*r['shr']:.2f}%/yr sh3 {r['sh'][2]:.0f}; FCF/sh yr3 {r['f'][2]/r['sh'][2]:.2f} (today {FCF0/SH:.2f})")
    print(f"   A: yr3 ${r[3][0]:.0f} (PV ${r['Apv']:.0f}) ; B DCF today ${r['B0']:.0f} ; scenario value ${r['val']:.0f} ({100*(r['val']/PRICE-1):+.0f}%)")
    for N in (3,5):
        a,b=r[N]; print(f"   {N}y: A ${a:.0f} ({100*((a/PRICE)**(1/N)-1):+.1f}%/yr)  B ${b:.0f} ({100*((b/PRICE)**(1/N)-1):+.1f}%/yr)  avg ${(a+b)/2:.0f} ({100*(((a+b)/2/PRICE)**(1/N)-1):+.1f}%/yr)")
W=sum(S[k]['w']*res[k]['val'] for k in S); bear,bull=res['Bear']['val'],res['Bull']['val']
print(f"\nWEIGHTED ${W:.2f} vs ${PRICE} = {100*(W/PRICE-1):+.1f}% ; bear ${bear:.0f} ({100*(bear/PRICE-1):+.0f}%) bull ${bull:.0f} ; asym {(bull-PRICE)/(PRICE-bear):.2f}:1 ; bear < price? {bear<PRICE}")
for N in (3,5):
    wt=sum(S[k]['w']*(res[k][N][0]+res[k][N][1])/2 for k in S); wa=sum(S[k]['w']*res[k][N][0] for k in S)
    print(f"weighted {N}y target avg(A,B) ${wt:.0f} ({100*((wt/PRICE)**(1/N)-1):+.1f}%/yr) ; A only ${wa:.0f} ({100*((wa/PRICE)**(1/N)-1):+.1f}%/yr)")
print("\n== Sensitivities ==")
WA=sum(S[k]['w']*res[k]['Apv'] for k in S); WB=sum(S[k]['w']*res[k]['B0'] for k in S)
print("Method A only (PV) weighted %.0f (%+.0f%%) [bear %.0f base %.0f bull %.0f] ; Method B only %.0f (%+.0f%%) [bear %.0f base %.0f bull %.0f]"%(WA,100*(WA/PRICE-1),res['Bear']['Apv'],res['Base']['Apv'],res['Bull']['Apv'],WB,100*(WB/PRICE-1),res['Bear']['B0'],res['Base']['B0'],res['Bull']['B0']))
for r_ in (.08,.07):
    rr={k:run(S[k],r=r_) for k in S}; Wr=sum(S[k]['w']*rr[k]['val'] for k in S)
    print("discount %.0f%%: weighted %.0f (%+.0f%%) base B %.0f"%(100*r_,Wr,100*(Wr/PRICE-1),rr['Base']['B0']))
# spec-literal multiples on post-SBC basis: own 5y FY-end P/FCF (pre-SBC): low 29.88 median 33.78
k=FCF_TTM/FCF0; lit={'Bear':29.88*k,'Base':33.78*k,'Bull':MCAP/FCF0}
rl={n:run(S[n],M=lit[n]) for n in S}; Wl=sum(S[n]['w']*rl[n]['val'] for n in S)
print("spec-literal multiples %s -> weighted %.0f (%+.0f%%) bear %.0f base %.0f bull %.0f asym %.2f"%({a:round(b,1) for a,b in lit.items()},Wl,100*(Wl/PRICE-1),rl['Bear']['val'],rl['Base']['val'],rl['Bull']['val'],(rl['Bull']['val']-PRICE)/(PRICE-rl['Bear']['val'])))
# No de-rating: all exit at today's multiple
cur=MCAP/FCF0; rc={n:run(S[n],M=cur) for n in S}; Wc=sum(S[n]['w']*rc[n]['val'] for n in S)
print("all exit at today's %.1fx: weighted %.0f (%+.0f%%) [bear %.0f base %.0f bull %.0f]"%(cur,Wc,100*(Wc/PRICE-1),rc['Bear']['val'],rc['Base']['val'],rc['Bull']['val']))
# weights
for w in ((.30,.50,.20),(.20,.50,.30)):
    x=w[0]*bear+w[1]*res['Base']['val']+w[2]*bull; print("weights",w,"-> %.0f (%+.0f%%)"%(x,100*(x/PRICE-1)))
# base reaching price: what base growth (constant, 10y) + 35.2x gives value = price?
print("\nBase scenario Method B grid (TG 3%): r 9/8/7% ->",", ".join("%.0f"%run(S['Base'],r=x)['B0'] for x in (.09,.08,.07)))
# Implied discount rate: IRR at today's price with base cash flows (B0 = price)
lo,hi=.03,.12
for _ in range(100):
    m=(lo+hi)/2
    v=run(S['Base'],r=m)['B0']
    if v>PRICE: lo=m
    else: hi=m
print("Base-case 10y DCF implied IRR (discount rate at which B = price): %.2f%%"%(100*m))
# Pass price: weighted >= +15% AND asymmetry >= 2:1 (scenario values held fixed)
p1=W/1.15; p2=(bull+2*bear)/3
print("\nPASS PRICE: weighted>=+15%% -> P <= %.0f ; 2:1 -> P <= %.0f ; both -> %.0f (%.0f%% below %.2f)"%(p1,p2,min(p1,p2),100*(1-min(p1,p2)/PRICE),PRICE))
# A-only version
WAo=WA; p1a=WAo/1.15; p2a=(res['Bull']['Apv']+2*res['Bear']['Apv'])/3
print("A-only pass price: +15%% -> %.0f ; 2:1 -> %.0f"%(p1a,p2a))
# lab verdict + hold band
print("Hold band: -20%% <= W/P-1 <= +15%% ; W/P-1 = %.1f%%"%(100*(W/PRICE-1)))
