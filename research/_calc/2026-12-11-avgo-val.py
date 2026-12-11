# AVGO reverse DCF + scenarios + FA score. $M unless noted. Price = last VERIFIED close 2026-12-09 (316.37). See report for sources.
import math
P=316.37; SH=4882.0; MC=P*SH; R=0.09; TG=0.03
FCF_TTM=45281; SBC_TTM=8328; FCFS=FCF_TTM-SBC_TTM; FCFS5=20043   # 5y avg FCF after SBC (FY22-26)
def pv(base,g,n=10):
    s=0; f=base
    for t in range(1,n+1):
        f*=1+g; s+=f/(1+R)**t
    return s+f*(1+TG)/(R-TG)/(1+R)**n
def solve(base,target):
    lo,hi=-0.2,1.0
    for _ in range(200):
        m=(lo+hi)/2
        if pv(base,m)<target: lo=m
        else: hi=m
    return m
print("=== REVERSE DCF (9%% disc, 10y, 3%% terminal; levered FCF -> equity, mcap %.0f) ==="%MC)
for nm,b in (("TTM FCF (SBC added back)",FCF_TTM),("TTM FCF after SBC (preferred)",FCFS),("5y-avg FCF after SBC (L12 mid-cycle lens)",FCFS5)):
    print(f"{nm:45s} base {b:>7,.0f} -> implied 10y growth {solve(b,MC)*100:5.1f}%")
for p2 in (322.66,):
    print("   at 322.66 (unverified 12-10 sidebar): after-SBC implied %.1f%%"%(solve(FCFS,p2*SH)*100))
hist_fcf=36.9; hist_fcfs=33.7; hist_rev=43.8
g=solve(FCFS,MC)*100; g_raw=solve(FCF_TTM,MC)*100
print("3y hist: FCF CAGR %.1f%%, after-SBC %.1f%%, revenue %.1f%% -> implied/hist (after SBC) %.2f ; (raw) %.2f"%(hist_fcf,hist_fcfs,hist_rev,g/hist_fcfs,g_raw/hist_fcf))
print("V3 test: implied >1.5x hist AND >20%%?  after-SBC: %s ; mid-cycle lens: implied %.1f%% vs 1.5x hist %.1f%%"%(g>1.5*hist_fcfs and g>20, solve(FCFS5,MC)*100,1.5*hist_fcfs))

print("\n=== SCENARIOS (FCF after SBC; flat share count %d since SBC is expensed as cash cost; no dividends in price return) ==="%SH)
S={
 'Bear':dict(w=.25,rev27=168,g=[-.05,-.05,.05,.05],g2=[.04,.04,.03,.03,.03],m=[.27,.25,.24,.24,.24],m2=.24,x3=14,x5=13,loss=15000),
 'Base':dict(w=.50,rev27=177,g=[.38,.22,.12,.09],g2=[.08,.07,.06,.05,.04],m=[.325,.315,.305,.30,.30],m2=.30,x3=22,x5=19,loss=0),
 'Bull':dict(w=.25,rev27=185,g=[.60,.28,.16,.11],g2=[.10,.09,.08,.06,.05],m=[.34,.34,.33,.33,.32],m2=.32,x3=26,x5=22,loss=0)}
res={}
for k,s in S.items():
    rev=[s['rev27']*1000]
    for gg in s['g']: rev.append(rev[-1]*(1+gg))
    fc=[r*m for r,m in zip(rev,s['m'])]
    rr=rev[:]; 
    for gg in s['g2']: rr.append(rr[-1]*(1+gg)); fc.append(rr[-1]*s['m2'])
    # method A
    sh=SH
    A3=fc[2]/sh*s['x3']-s['loss']/sh; A5=fc[4]/sh*s['x5']-s['loss']/sh
    A0=A3/(1+R)**3
    # method B: DCF today; loss at t=3
    B0=sum(f/(1+R)**(i+1) for i,f in enumerate(fc))+fc[-1]*(1+TG)/(R-TG)/(1+R)**10
    B0=B0/sh - s['loss']/sh/(1+R)**3
    def Bt(t): # value at year t of flows after t
        v=sum(fc[i]/(1+R)**(i+1-t) for i in range(t,10))+fc[-1]*(1+TG)/(R-TG)/(1+R)**(10-t)
        return v/sh-s['loss']/sh*(1 if t<3 else 0)
    B3,B5=Bt(3),Bt(5)
    val=(A0+B0)/2
    res[k]=dict(w=s['w'],A0=A0,B0=B0,val=val,A3=A3,A5=A5,B3=B3,B5=B5,rev=rev,fc=fc)
    print(f"\n{k}: rev FY27-31 {[round(r/1000) for r in rev]}B ; FCF-SBC FY27-31 {[round(f/1000,1) for f in fc[:5]]}B ; FY29 FCF-SBC/sh {fc[2]/sh:.2f} ; FY31 {fc[4]/sh:.2f}")
    print(f"  A (x{s['x3']} FY29 / x{s['x5']} FY31): yr3 ${A3:.0f}, yr5 ${A5:.0f}, A today (yr3 disc 9%) ${A0:.0f}")
    print(f"  B (10y DCF): today ${B0:.0f}; value at yr3 ${B3:.0f}, yr5 ${B5:.0f}")
    print(f"  scenario value (avg A,B) ${val:.0f} ({(val/P-1)*100:+.0f}% vs price) ; yr3 target avg(A3,B3) ${(A3+B3)/2:.0f} -> {(((A3+B3)/2/P)**(1/3)-1)*100:+.1f}%/yr ; yr5 avg(A5,B5) ${(A5+B5)/2:.0f} -> {(((A5+B5)/2/P)**(1/5)-1)*100:+.1f}%/yr")
W=sum(r['w']*r['val'] for r in res.values())
print(f"\nWEIGHTED value ${W:.0f} vs price {P} = {(W/P-1)*100:+.1f}%")
bear,bull=res['Bear']['val'],res['Bull']['val']
print("Bear leg above price? %s (bear $%.0f vs price %.2f)"%(bear>P,bear,P))
asym=(bull-P)/(P-bear) if P>bear else float('inf')
print(f"Asymmetry (bull-P)/(P-bear) = {asym:.2f}:1")
# sensitivities
for wb,wm,wu in ((.35,.45,.20),(.30,.50,.20),(.20,.50,.30)):
    Wx=wb*bear+wm*res['Base']['val']+wu*bull
    print(f"  weights {wb:.2f}/{wm:.2f}/{wu:.2f}: weighted ${Wx:.0f} ({(Wx/P-1)*100:+.0f}%)")
# bear w/o guarantee loss
print("  bear A/B without $15B guarantee loss: add $%.1f/sh"%(15000/SH))
# pass price: price where weighted >= +15% (BUY gate) and asymmetry >=2:1 given scenario values
# weighted +15%: P <= W/1.15 ; asymmetry>=2: (bull-P)>=2(P-bear) -> P<=(bull+2*bear)/3
p15=W/1.15; p2=(bull+2*bear)/3
print(f"Pass price: weighted>=+15% => P<= ${p15:.0f}; asym>=2:1 => P<= ${p2:.0f}; binding ${min(p15,p2):.0f} ({(min(p15,p2)/P-1)*100:+.0f}% vs {P})")
# year-1 (FY27) multiples on my base: price / FCF-SBC
b=res['Base']; print("Base FY27E FCF-SBC $%.1fB -> P/(FCF-SBC) %.1fx ; FY28E %.1fx ; FY27E FCF/sh %.2f"%(b['fc'][0]/1000,MC/b['fc'][0],MC/b['fc'][1],b['fc'][0]/SH))
# GAAP-ish forward EPS cross-check: cons non-GAAP 19.35 minus SBC/sh (after tax 16%) minus amort/sh
print("Cons FY27 non-GAAP EPS 19.35; less SBC ~9.5B*(1-.16)/4.93B = %.2f ; less amort ~8.0B*(1-.16)/4.93B = %.2f -> 'full-cost' EPS ~ %.2f -> P/E %.1f"%(9500*.84/4930,8000*.84/4930,19.35-9500*.84/4930-8000*.84/4930,P/(19.35-9500*.84/4930-8000*.84/4930)))

print("\n=== FA SCORE ===")
def pil(x): v=[a for a in x if a is not None]; return sum(v)/len(v)*50
def comp(P1,P2,P3,P4,P5): return .25*pil(P1)+.20*pil(P2)+.25*pil(P3)+.15*pil(P4)+.15*pil(P5)
# P1: ROIC 33.0 (+2); trend +4.9 (+1); GM +2.1 (+1); OM 51.4 (+2); FCF m 42.5 (+2)
P1=[2,1,1,2,2]
# P2: rev CAGR 43.8 (+2); TTM 66.7 (+2); FCF/sh CAGR 31.0 (+2); guide raised above cons (+2)
P2=[2,2,2,2]
# P3: fwd PE vs 5y median NULL; EV/FCF 34.7x (0: 25-35); FCF yield 2.93% (0: 2.5-4); rDCF implied/hist ; weighted vs price
rd=g/hist_fcfs
rdscore=2 if rd<.5 else 1 if rd<1-0.0001 and abs(g-hist_fcfs)>3 else 0 if abs(g-hist_fcfs)<=3 else -1 if rd<=1.5 else -2
wscore=2 if W/P-1>=.30 else 1 if W/P-1>=.10 else 0 if W/P-1>=-.10 else -1 if W/P-1>=-.30 else -2
P3=[None,0,0,rdscore,wscore]
print("rDCF implied %.1f vs hist %.1f (ratio %.2f) -> %+d ; weighted %+.0f%% -> %+d"%(g,hist_fcfs,rd,rdscore,(W/P-1)*100,wscore))
# P4: ND/EBITDA 0.52x (+1); cover 18.2x (+1); OCF/NI 1.27 (+2); off-BS incl guarantees 13.1% (-1)
P4=[1,1,2,-1]; P4alt=[1,1,2,0]
# P5: dilution 4.57%/yr 3y (-2); SBC 7.8% (0); top customer 50% distributor (-2); moat strong (+1); governance probe (-2) / minor (+1)
P5=[-2,0,-2,1,-2]; P5b=[-2,0,-2,1,1]; P5c=[-1,0,-2,1,-2]
pl=[pil(x) for x in (P1,P2,P3,P4,P5)]
print("pillars P1..P5:",[round(x,1) for x in pl])
C=comp(P1,P2,P3,P4,P5); print("COMPOSITE (probe=-2, dilution literal) = %.1f -> %d"%(C,round(C)))
print("alt: governance minor(+1): %.1f ; dilution ex-VMware -1: %.1f ; both: %.1f ; off-BS 0: %.1f"%(comp(P1,P2,P3,P4,P5b),comp(P1,P2,P3,P4,P5c),comp(P1,P2,P3,P4,[-1,0,-2,1,1]),comp(P1,P2,P3,P4alt,P5)))
# if weighted valuation were scored with Police-like bear weights etc: show P3 swing
for ws in (-2,-1,0,1): 
    P3x=[None,0,0,rdscore,ws]; print("   if weighted-vs-price scored %+d: composite %.1f"%(ws,comp(P1,P2,P3x,P4,P5)))
nulls=sum(1 for x in P3 if x is None); print("nulls:",nulls,"(fwd P/E vs own 5y median)")
