"""NU valuation 2026-12-11. Bank method: residual income (RI), CoE 12.5% (spec default for banks), g 3%. No FCF DCF.
Price 12.23 = close 2026-12-10 (stocktitan, single source; MarketBeat shows 12-08 close 12.01 and 12-09 intraday 12.985 (+8.1%), consistent).
Shares: 4,907.352M = FY25 weighted diluted (20-F, filed). Latest-quarter share count unknown. FX: all in USD; BRL path embedded in NI (opinion).
t0 = 2026-12-31. BV0 = 9/30/26 equity 14,345 (deepcell aggregator; = YE25 filed 11,321.6 + 9M26 NI 3,024.1 = 14,345.7, so it ties) + Q4'26 NI (consensus-implied).
FY26 NI = consensus EPS 0.84 (marketbeat, aggregator) x 4,907.4 = 4,122; Q4 implied = 4,122 - 3,024 = 1,098.
Distributions = NI - change in BV (clean surplus; BV growth path is an assumption). NI is after SBC (IFRS). Everything below the inputs is OPINION."""
import json
P=12.23; SH0=4907.352; COE=0.125; GT=0.03; FADE=0.5
NI26=0.84*SH0; BV0=14345.0+(NI26-3024.1)
print(f"FY26 NI cons-implied {NI26:,.0f}; BV0 {BV0:,.0f}; mcap {P*SH0:,.0f}; P/B(9/30) {P*SH0/14345:.2f}; P/B(t0) {P*SH0/BV0:.2f}")
def build(g_ni,g_bv,ni0=NI26,bv0=BV0):
    ni=[];bv=[bv0];n=ni0
    for g in g_ni: n*=1+g; ni.append(n)
    for g in g_bv: bv.append(bv[-1]*(1+g))
    return ni,bv
def ri(ni,bv,coe=COE,start=0,fade=FADE,g=GT):
    pv=0
    for k in range(start+1,11):
        r=ni[k-1]-coe*bv[k-1]; pv+=r/(1+coe)**(k-start)
    roe10=ni[9]/bv[9]; rT=coe+fade*(roe10-coe)
    TV=(rT-coe)*bv[10]/(coe-g)
    return bv[start]+pv+TV/(1+coe)**(10-start),roe10,rT
SC={
 'bear':dict(w=.25,g_ni=[-.10,-.11,.15,.12,.10,.08,.07,.06,.05,.04],g_bv=[.05,.03,.08,.08,.07,.06,.05,.04,.04,.03],pe=8.0,creep=.015,
   desc="FY27 NI -10% (Brazil slowdown the central bank models for 2027, cost of credit up, BRL -15% once, tax rate to ~24%), FY28 -11% (90+ NPL to ~9%, ROE ~20%), FY29 +15%, then +12/10/8/7/6/5/4%; exit P/E 8x (Gordon at ~18% ROE, 12.5% CoE); creep 1.5%/yr"),
 'base':dict(w=.50,g_ni=[.18,.17,.14,.12,.10,.09,.08,.06,.05,.04],g_bv=[.18,.16,.14,.12,.10,.09,.08,.06,.05,.04],pe=11.0,creep=.005,
   desc="FY27 NI +18% USD (FXN ~+22% less ~4 pts from tax rate 19% -> ~23%, BRL flat), FY28 +17%, FY29 +14%, then +12/10/9/8/6/5/4%; exit P/E 11x (opinion; 5-yr median unknown); creep 0.5%/yr (3-yr history 1.0%/yr basic, buybacks offset part)"),
 'bull':dict(w=.25,g_ni=[.28,.24,.20,.16,.13,.11,.09,.07,.06,.05],g_bv=[.22,.20,.18,.15,.12,.10,.08,.07,.06,.05],pe=14.56,creep=.0,
   desc="FY27 NI +28% (credit portfolio +30% FXN, Mexico at ~70-100% of Brazil's size, efficiency 19%), FY28 +24%, FY29 +20%, then +16/13/11/9/7/6/5%; exit P/E 14.6x (= current 12.23/0.84 fwd, literal 'bull = near current'); creep 0%"),
}
out={}
for name,s in SC.items():
    ni,bv=build(s['g_ni'],s['g_bv'])
    eq0,roe10,rT=ri(ni,bv)
    sh=lambda t:SH0*(1+s['creep'])**t
    r=dict(w=s['w'],ni=[round(x) for x in ni],roe10=roe10,rT=rT,B_today=eq0/SH0)
    roes=[ni[i]/bv[i] for i in range(10)]
    r['roe_path']=[round(x,3) for x in roes]
    for N in (3,5):
        eps=ni[N-1]/sh(N); r[f'eps{N}']=eps; r[f'A{N}']=eps*s['pe']
        eqN,_,_=ri(ni,bv,start=N); r[f'B{N}']=eqN/sh(N)
    r['A_today']=r['A3']/(1+COE)**3
    r['val']=(r['A_today']+r['B_today'])/2
    r['val3']=(r['A3']+r['B3'])/2; r['val5']=(r['A5']+r['B5'])/2
    out[name]=r
    print(f"\n[{name.upper()}] w={s['w']:.0%} {s['desc']}\n  NI FY27-36 {r['ni']}\n  ROE path {r['roe_path']}\n  ROE y10 {roe10:.1%} -> terminal {rT:.1%}")
    print(f"  EPS y3 {r['eps3']:.3f} y5 {r['eps5']:.3f} | A y3 {r['A3']:.2f} y5 {r['A5']:.2f} today-eq {r['A_today']:.2f} | B today {r['B_today']:.2f} y3 {r['B3']:.2f} y5 {r['B5']:.2f}")
    print(f"  VALUE {r['val']:.2f} ({r['val']/P-1:+.0%}); avg(A,B) y3 {r['val3']:.2f} ({(r['val3']/P)**(1/3)-1:+.1%}/yr) y5 {r['val5']:.2f} ({(r['val5']/P)**(1/5)-1:+.1%}/yr)")
    for N in (3,5):
        for m in 'AB':
            print(f"    {name} {m} y{N}: {r[f'{m}{N}']:.2f} ann {(r[f'{m}{N}']/P)**(1/N)-1:+.1%}")
W=sum(out[k]['w']*out[k]['val'] for k in out)
bear,bull=out['bear']['val'],out['bull']['val']
asym=(bull-P)/(P-bear) if P>bear else float('inf')
print(f"\nWEIGHTED {W:.2f} vs {P} = {W/P-1:+.1%}; asym (bull-P)/(P-bear) = {(bull-P):.2f}/{(P-bear):.2f} = {asym:.2f}:1")
for k,l in (('val3','y3'),('val5','y5')):
    w=sum(out[x]['w']*out[x][k] for x in out); n=3 if k=='val3' else 5
    print(f"weighted {l} {w:.2f} ({(w/P)**(1/n)-1:+.1%}/yr)")
# legs separately
for m,lab in (('A_today','Leg A (today-eq)'),('B_today','Leg B (RI)')):
    w=sum(out[x]['w']*out[x][m] for x in out); print(lab,'weighted',round(w,2),f"{w/P-1:+.1%}")
# reverse tests
print("\n--- reverse tests ---")
pb=P*SH0/14345
for coe in (.125,.105,.09): print(f"perpetual ROE implied by P/B {pb:.2f} at CoE {coe:.1%}, g 3%: {GT+pb*(coe-GT):.1%}")
def val_const(gni,coe=COE):
    gbv=[max(.03,0.85*gni*(1-i/12)) for i in range(10)]   # BV grows ~0.85x NI growth, fading to ~15% of it
    ni,bv=build([gni]*10,gbv); return ri(ni,bv,coe=coe)[0]/SH0
def solve(coe):
    lo,hi=-.2,.8
    for _ in range(80):
        m=(lo+hi)/2
        if val_const(m,coe)>P: hi=m
        else: lo=m
    return m
for coe in (.125,.09): print(f"implied constant 10-yr NI growth from FY26 NI {NI26:,.0f} at CoE {coe:.1%}: {solve(coe):.1%}")
# FCF-style reverse DCF (reference only; spec replaces DCF for banks): FY25 FCF 3,159.7, 9% disc, 3% terminal
def dcf(g,base,r=.09,gt=.03):
    v=0;f=base
    for t in range(1,11): f*=1+g; v+=f/(1+r)**t
    return v+f*(1+gt)/(r-gt)/(1+r)**10
for base,lab in ((3159.695,'FY25 FCF (OCF-capex)'),):
    lo,hi=-.2,.8
    for _ in range(80):
        m=(lo+hi)/2
        if dcf(m,base)>P*SH0: hi=m
        else: lo=m
    print(f"reference FCF reverse DCF (9%/3%) on {lab}: implied growth {m:.1%} vs FCF CAGR FY23-25 70.3%, revenue CAGR 40.2%")
# sensitivities
print("\n--- sensitivities (weighted value) ---")
def weighted(coe=COE,fxhit=0.0,pe_shift=0.0):
    tot=0
    for name,s in SC.items():
        ni,bv=build(s['g_ni'],s['g_bv']); ni=[x*(1-fxhit) for x in ni]
        eq0,_,_=ri(ni,bv,coe=coe); B=eq0/SH0
        eps3=ni[2]/(SH0*(1+s['creep'])**3); A=eps3*(s['pe']+pe_shift)/(1+coe)**3
        tot+=s['w']*(A+B)/2
    return tot
for coe in (.125,.105,.09): w=weighted(coe); print(f"CoE {coe:.1%}: weighted {w:.2f} ({w/P-1:+.0%})")
for fx in (.0,.10,.15): w=weighted(fxhit=fx); print(f"permanent NI haircut for BRL {fx:.0%} on all scenarios: {w:.2f} ({w/P-1:+.0%})")
# CoE 9% asymmetry
def scen(coe):
    r={}
    for name,s in SC.items():
        ni,bv=build(s['g_ni'],s['g_bv']); eq0,_,_=ri(ni,bv,coe=coe); B=eq0/SH0
        A=ni[2]/(SH0*(1+s['creep'])**3)*s['pe']/(1+coe)**3; r[name]=(A+B)/2
    return r
for coe in (.105,.09):
    r=scen(coe); a=(r['bull']-P)/(P-r['bear']) if P>r['bear'] else float('inf'); print(f"CoE {coe:.1%}: bear/base/bull {r['bear']:.2f}/{r['base']:.2f}/{r['bull']:.2f}; asym {a:.2f}:1")
json.dump(out,open('/home/claude/hedgefund/research/_calc/2026-12-11-nu-val.json','w'),indent=1)
