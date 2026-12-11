"""SOFI valuation 2026-12-11. Lender method: residual income (RI) at CoE 12.5% (spec default for banks), no FCF DCF.
t=0 = 2026-12-31. TBV0 = 9/30/26 TBV 9,704.96 + implied Q4'26 NI 276 (guidance FY26 NI ~840 less 9M 564.3) = 9,981.
SBC: NI is AFTER SBC expense (cost counted); TBV roll adds NI + SBC (APIC credit). Today's value = aggregate / current diluted shares (1,357.8M);
future per-share targets divide by shares grown at the scenario creep rate (SBC/RSU issuance). Price = 13.33 close 2026-12-09.
Nothing here is filed fact beyond the inputs listed; paths are OPINION built on mgmt guidance (FY26 NI ~840M, FY27 ~1,280M, 2026-11 release)."""
import json
P=13.33; SH0=1357.811; COE=0.125; GT=0.03; FADE=0.5
TBV0=9704.959+(840-564.312)
SBC0=288.3
def path(first,growths):
    p=[first]
    for g in growths: p.append(p[-1]*(1+g))
    return p
SC={
 'bear':dict(w=.25,ni=path(900,[-.50,.78,.15,.12,.10,.08,.06,.05,.04]),pe=9,creep=.035,
    desc="FY27 NI 900 (-30% vs guide: credit-loss/Level-3 mark pressure), FY28 450 (personal-loan NCO >4%, marks reverse), FY29 800, then +15/12/10/8/6/5/4%; exit P/E 9x; share creep 3.5%/yr"),
 'base':dict(w=.50,ni=path(1280,[.25,.20,.15,.10,.10,.08,.07,.06,.05]),pe=12,creep=.024,
    desc="FY27 NI 1,280 (= mgmt guide), then +25/20/15/10/10/8/7/6/5%; exit P/E 12x; share creep 2.4%/yr (9M26 RSU+ESPP+offering run-rate ex-offering)"),
 'bull':dict(w=.25,ni=path(1350,[.41,.32,.24,.19,.15,.12,.10,.08,.06]),pe=15,creep=.020,
    desc="FY27 NI 1,350, FY28 1,900, FY29 2,500, then +24/19/15/12/10/8/6%; exit P/E 15x (= current fwd P/E on FY27, literal 'bull = current'); creep 2.0%/yr"),
}
def ri(ni,coe=COE,tbv0=TBV0,sbc0=SBC0,sbc_g=.08,start=0,fade=FADE,g=GT,k=None):
    """value of aggregate equity at time 'start' (years from t0), using NI years start+1..10."""
    tbv=tbv0; pvs=0; tb=[tbv0]
    sbc=sbc0
    for t,n in enumerate(ni,1):
        sbc*= (1+sbc_g); tbv_prev=tbv
        if k is None: tbv+= n+sbc      # full retention (headline)
        else:
            gni=max(0,n/(ni[t-2] if t>1 else 840)-1); tbv=tbv*(1+k*gni)   # capital-efficient: excess distributed, clean surplus
        tb.append(tbv)
    # re-run for RI valuation from 'start'
    tbv_s=tb[start]; pv=0
    for k in range(start+1,len(ni)+1):
        r=ni[k-1]-coe*tb[k-1]; pv+=r/(1+coe)**(k-start)
    rotce10=ni[-1]/tb[len(ni)-1]; rT=coe+fade*(rotce10-coe)
    TV=(rT-coe)*tb[len(ni)]/(coe-g)   # RI_11 (ROTCE_T on TBV_10) capitalised at coe-g
    eq=tbv_s+pv+TV/(1+coe)**(len(ni)-start)
    return eq,tb,rotce10,rT
out={}
print(f"TBV0 {TBV0:,.0f}; diluted sh {SH0}; price {P}")
for name,s in SC.items():
    ni=s['ni']; eq0,tb,r10,rT=ri(ni)
    B0=eq0/SH0
    sh=lambda t:SH0*(1+s['creep'])**t
    res=dict(w=s['w'],ni=[round(x) for x in ni],rotce10=r10,rT=rT,B_today=B0)
    # method A: year-N EPS * exit PE, discounted at CoE for 'today' value (opinion: spec silent on discounting A)
    for N in (3,5):
        eps=ni[N-1]/sh(N)  # FY(2026+N) NI / shares at end year N (shares at N)
        pA=eps*s['pe']
        eqN,_,_,_=ri(ni,start=N); pB=eqN/sh(N)
        res[f'eps{N}']=eps; res[f'A{N}']=pA; res[f'B{N}']=pB
    res['A_today']=res['A3']/(1+COE)**3
    res['val']=(res['A_today']+B0)/2
    out[name]=res
    print(f"\n[{name.upper()}] w={s['w']:.0%}  {s['desc']}")
    print("  NI path FY27-36:",res['ni'])
    print(f"  ROTCE yr10 {r10:.1%} -> terminal (50% fade to CoE) {rT:.1%}")
    print(f"  EPS yr3 {res['eps3']:.2f} yr5 {res['eps5']:.2f} | A: yr3 {res['A3']:.2f} yr5 {res['A5']:.2f} (today-eq {res['A_today']:.2f}) | B: today {B0:.2f} yr3 {res['B3']:.2f} yr5 {res['B5']:.2f}")
    print(f"  scenario value (avg A,B) {res['val']:.2f} = {res['val']/P-1:+.0%} vs price")
W=sum(out[k]['w']*out[k]['val'] for k in out)
bear,bull=out['bear']['val'],out['bull']['val']
asym=(bull-P)/(P-bear) if P>bear else float('inf')
print(f"\nWEIGHTED {W:.2f} vs price {P}: {W/P-1:+.1%}; asymmetry (bull {bull:.2f}-P)/(P-bear {bear:.2f}) = {asym:.2f}:1")
for lab,key in (('Bear',"bear"),('Base',"base"),('Bull',"bull")):
    r=out[key]
    for N in (3,5):
        for m in ('A','B'):
            v=r[f'{m}{N}']; print(f"  target {lab} {m} yr{N}: {v:.2f}  annualised from {P}: {(v/P)**(1/N)-1:+.1%}")
for N in (3,5):
    avg={k:(out[k][f'A{N}']+out[k][f'B{N}'])/2 for k in out}
    wt=sum(out[k]['w']*avg[k] for k in out)
    print(f"yr{N} avg(A,B): bear {avg['bear']:.2f} base {avg['base']:.2f} bull {avg['bull']:.2f}; prob-weighted {wt:.2f} ({(wt/P)**(1/N)-1:+.1%}/yr)")
# lab verdict
print("Lab verdict:", "SELL/AVOID" if W/P-1<-.20 else ("BUY" if (W/P-1>=.15 and asym>=2) else "HOLD"))
# sensitivity CoE 9% / 10.5% (base only and weighted)
for coe in (.09,.105):
    Ws=0
    for k,s in SC.items():
        e0,_,_,_=ri(s['ni'],coe=coe); b=e0/SH0; a=out[k]['A3']/(1+coe)**3; Ws+=s['w']*(a+b)/2
        print(f"  CoE {coe:.1%} {k}: B {b:.2f} A_today {a:.2f}")
    print(f"CoE {coe:.1%}: weighted {Ws:.2f} ({Ws/P-1:+.0%})")
# ---- reverse tests
print("\n== Reverse RI tests (price 13.33) ==")
for coe in (.125,.09):
    pb=P/(TBV0/SH0); print(f"CoE {coe:.1%}: P/TBV(t0, diluted) {pb:.2f}x ; steady-state implied perpetual ROTCE = g+(P/B)(CoE-g) = {GT+pb*(coe-GT):.1%}  (vs TTM ROTCE 8.7%, Q3'26 ~10%, CoE {coe:.1%})")
# implied 10-yr constant NI growth from FY26 NI=840, 12.5% CoE, fade 0.5 and (no fade)
def solve(coe,fade):
    lo,hi=-0.2,0.8
    for _ in range(80):
        m=(lo+hi)/2; ni=[840*(1+m)**k for k in range(1,11)]
        v=ri(ni,coe=coe,fade=fade)[0]/SH0
        lo,hi=(m,hi) if v<P else (lo,m)
    return m
for coe in (.125,.09):
    for fade in (.5,1.0):
        print(f"implied constant NI growth FY27-36 (base FY26 NI 840): CoE {coe:.1%}, fade {fade}: {solve(coe,fade):.1%}")
print("History for comparison: revenue 2-yr CAGR FY23-25 30.5% (3-yr null); TTM rev growth +42.3%; NI FY24->FY25 -3.5%; mgmt FY27 NI +52%.")
# ---- sensitivity matrix: CoE x capital policy
print("\n== Sensitivity: weighted value (avg of A and B legs) ==")
def weighted(coe,k):
    Ws=0;bs={}
    for kk,sc in SC.items():
        e0,_,_,_=ri(sc['ni'],coe=coe,k=k); b=e0/SH0; a=out[kk]['A3']/(1+coe)**3; v=(a+b)/2; bs[kk]=v; Ws+=sc['w']*v
    return Ws,bs
for coe in (.125,.105,.09):
    for lab,k in (('retain 100%',None),('efficient k=0.6',0.6)):
        Ws,bs=weighted(coe,k); a=(bs['bull']-P)/(P-bs['bear']) if P>bs['bear'] else float('nan')
        print(f"CoE {coe:.1%} | {lab:15s}: bear {bs['bear']:.2f} base {bs['base']:.2f} bull {bs['bull']:.2f} -> weighted {Ws:.2f} ({Ws/P-1:+.0%}), asym {a:.2f}:1")
json.dump({k:{kk:vv for kk,vv in v.items()} for k,v in out.items()}|dict(weighted=W,asym=asym,price=P),open('/home/claude/hedgefund/research/_calc/2026-12-11-sofi-val.json','w'),indent=1)
