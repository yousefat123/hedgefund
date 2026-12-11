import numpy as np
from scipy.optimize import brentq
price=349.02; sh_d=3541.0; sh_c=3952.758; netcash=35924.0; r=0.09; tg=0.03
rev0=103570.0; fcf_ttm=3303.0; fcf_fy25=6220.0; sbc_ttm=4300.0
mc=price*sh_d; ev=mc-netcash
print('mcap',mc,'EV',ev)
def dcf_ev(f0,g,n=10,r=r,tg=tg):
    f=f0; pv=0
    for t in range(1,n+1):
        f*=1+g; pv+=f/(1+r)**t
    tv=f*(1+tg)/(r-tg); return pv+tv/(1+r)**n
for nm,f0 in [('TTM FCF',fcf_ttm),('FY25 FCF',fcf_fy25)]:
    for share,lab in [(sh_d,'diluted 3541'),(sh_c,'cover 3953')]:
        evt=price*share-netcash
        g=brentq(lambda g:dcf_ev(f0,g)-evt,-0.5,3)
        print(nm,lab,'implied 10y FCF growth',round(g*100,1),'%')
print('FCF after SBC TTM = -997 -> reverse DCF n/a (L11 revenue test used as well)')
hist_fcf=0.1948; hist_fcfps=0.1875; hist_rev=-0.0101
g_ttm=brentq(lambda g:dcf_ev(fcf_ttm,g)-ev,-0.5,3)
print('V3: implied',g_ttm,'>1.5x hist FCF CAGR',1.5*hist_fcf,'and >20%:',g_ttm>1.5*hist_fcf and g_ttm>0.2)
print('implied/hist',g_ttm/hist_fcf)
# What-must-be-true: price-justifying revenue x margin (year-10 owner FCF), rev CAGR g over 10y, margin m (after SBC) at Y10
# EV needed -> required Y10 owner FCF if FCF grows ... simple: terminal value approach
need_y10=None
def val_path(rev_g1,rev_g2,m5,shares,n=10,m0=(fcf_ttm-sbc_ttm)/rev0,detail=False):
    rev=rev0; pv=0; flows=[]
    revs=[]
    for t in range(1,n+1):
        rev*= 1+(rev_g1 if t<=5 else rev_g2)
        m=m0+(m5-m0)*min(t,5)/5
        f=rev*m; flows.append(f); revs.append(rev)
    return np.array(revs),np.array(flows)
def dcf_from(flows,t0,r=r,tg=tg):
    # value at time t0 of flows after t0 (incl terminal)
    n=len(flows); pv=0
    for t in range(t0+1,n+1): pv+=flows[t-1]/(1+r)**(t-t0)
    tv=flows[-1]*(1+tg)/(r-tg); pv+=tv/(1+r)**(n-t0); return pv
scen={
 'Bear':dict(w=.25,g1=.02,g2=.02,m5=.02,mult=20,shares=sh_d,lit_mult=49.6),
 'Base':dict(w=.50,g1=.08,g2=.06,m5=.07,mult=30,shares=sh_d,lit_mult=212.5),
 'Bull':dict(w=.25,g1=.22,g2=.12,m5=.15,mult=40,shares=sh_c,lit_mult=363.3),
}
out={}
print('\nOwner-FCF (after SBC) basis; start margin',(fcf_ttm-sbc_ttm)/rev0)
for k,s in scen.items():
    revs,fl=val_path(s['g1'],s['g2'],s['m5'],s['shares'])
    res={}
    res['rev3'],res['rev5'],res['rev10']=revs[2],revs[4],revs[9]
    res['f3'],res['f5'],res['f10']=fl[2],fl[4],fl[9]
    # Method B: DCF today & at Y3, Y5 (add current net cash, held flat)
    B0=(dcf_from(fl,0)+netcash)/s['shares']
    B3=(dcf_from(fl,3)+netcash)/s['shares']
    B5=(dcf_from(fl,5)+netcash)/s['shares']
    # Method A normalized: owner FCF at yr t x multiple + net cash, /shares
    A3=(fl[2]*s['mult']+netcash)/s['shares']; A5=(fl[4]*s['mult']+netcash)/s['shares']
    A0=A3/(1+r)**3
    # literal-spec A (5-yr own EV/FCF range: low/median/current), shown only
    L3=(fl[2]*s['lit_mult']+netcash)/s['shares']; L5=(fl[4]*s['lit_mult']+netcash)/s['shares']
    # Method C reference EV/Sales: own 5yr low 4.6 / median 13.06 / current 11.6 (agg) on Y3/Y5 rev, reference only
    cm={'Bear':4.60,'Base':13.06,'Bull':11.59}[k]
    C3=(revs[2]*cm+netcash)/s['shares']; C5=(revs[4]*cm+netcash)/s['shares']
    val0=(A0+B0)/2; v3=(A3+B3)/2; v5=(A5+B5)/2
    out[k]=dict(val0=val0,v3=v3,v5=v5,A0=A0,B0=B0,A3=A3,A5=A5,B3=B3,B5=B5,L3=L3,L5=L5,C3=C3,C5=C5,L0=(L3/(1+r)**3+B0)/2)
    print(f"\n{k} w={s['w']} g1={s['g1']} g2={s['g2']} m5={s['m5']} mult={s['mult']} sh={s['shares']:.0f}")
    print(f"  rev Y3/Y5/Y10 {res['rev3']:.0f}/{res['rev5']:.0f}/{res['rev10']:.0f}  ownerFCF Y3/Y5/Y10 {res['f3']:.0f}/{res['f5']:.0f}/{res['f10']:.0f}")
    print(f"  A(norm mult) today {A0:.0f} Y3 {A3:.0f} Y5 {A5:.0f} | B(DCF) today {B0:.0f} Y3 {B3:.0f} Y5 {B5:.0f}")
    print(f"  scenario value today (avg A,B) {val0:.0f}; Y3 {v3:.0f} ({(v3/price)**(1/3)-1:.1%}/yr); Y5 {v5:.0f} ({(v5/price)**(1/5)-1:.1%}/yr)")
    print(f"  literal-spec A: Y3 {L3:.0f} Y5 {L5:.0f}; C EV/Sales ref: Y3 {C3:.0f} Y5 {C5:.0f}")
w={k:scen[k]['w'] for k in scen}
wv=sum(w[k]*out[k]['val0'] for k in w)
w3=sum(w[k]*out[k]['v3'] for k in w); w5=sum(w[k]*out[k]['v5'] for k in w)
print('\nWEIGHTED today',wv,'vs price',price,wv/price-1,'| Y3',w3,'Y5',w5)
wl=sum(w[k]*out[k]['L0'] for k in w); print('Literal-spec A variant weighted today',wl,wl/price-1)
wB=sum(w[k]*out[k]['B0'] for k in w); print('DCF-only weighted',wB,wB/price-1)
bull,bear=out['Bull']['val0'],out['Bear']['val0']
print('asymmetry (bull-price)/(price-bear)',(bull-price)/(price-bear),'bull',bull,'bear',bear)
print('asymmetry literal',(out['Bull']['L0']-price)/(price-out['Bear']['L0']))
print('asym DCF-only',(out['Bull']['B0']-price)/(price-out['Bear']['B0']))
# Price-justifying path (what must be true): solve bull-like margin m5 s.t. DCF-only value=price at several rev CAGRs
print('\nWhat must be true (DCF, 9%/3%, owner-FCF margin at Y5 held, rev CAGR g1 Y1-5, g2 Y6-10):')
for g1,g2 in [(.15,.10),(.20,.12),(.25,.15),(.30,.15)]:
    f=lambda m: (dcf_from(val_path(g1,g2,m,sh_d)[1],0)+netcash)/sh_d-price
    try:
        m=brentq(f,0.0,0.9); revs,_=val_path(g1,g2,m,sh_d)
        print(f"  g1={g1:.0%} g2={g2:.0%} -> owner FCF margin needed {m:.1%}; Y10 rev {revs[9]/1000:.0f}B; Y10 owner FCF {revs[9]*m/1000:.0f}B")
    except Exception as e: print(g1,g2,'no solve',e)
# SBC sensitivity: if SBC ignored (FCF before SBC) reverse DCF done above on TTM FCF 3303
# Sensitivity: weights
for wb,wm,wu in [(.4,.4,.2),(.25,.5,.25),(.15,.5,.35),(.1,.4,.5)]:
    print('weights',wb,wm,wu,'->',wb*out['Bear']['val0']+wm*out['Base']['val0']+wu*out['Bull']['val0'])
# Lab verdict
print('lab verdict: weighted vs price',wv/price-1)
# P&L and tax
sh=70; cost=193.37
print('\nPOSITION')
for p in [400.00,349.02]:
    val=sh*p; gain=sh*(p-cost); tax=0.25*gain
    print(f"price {p}: value {val:,.0f} cost {sh*cost:,.1f} unrealized {gain:,.0f} ({p/cost-1:.1%}) tax25% {tax:,.0f} net proceeds {val-tax:,.0f} tax as % of value {tax/val:.1%}")
p=price; V=sh*p; C=sh*cost; t=.25
# break-even: sell now -> B; vs hold A; both liquidated at year n, 25% on gains at the end.
def after_tax_hold(rA,n): 
    X=V*(1+rA)**n; return X-t*max(X-C,0)
def after_tax_switch(rB,n):
    B0_=V-t*(V-C); X=B0_*(1+rB)**n; return X-t*max(X-B0_,0)
print('\nBreak-even B return (p.a.) to match holding TSLA at return rA, horizon n (switch at 349.02, tax 25% nominal USD gain; ILS/CPI adjustments ignored)')
for n in (3,5):
    for rA in (-0.10,-0.05,0.0,0.05,0.09,0.12):
        rB=brentq(lambda x:after_tax_switch(x,n)-after_tax_hold(rA,n),-0.9,1.0)
        print(f"  n={n} rA={rA:+.0%} -> rB needed {rB:+.2%} (excess {rB-rA:+.2%})")
# weighted-value implied return of A
print('implied annual return to weighted Y3/Y5:',(w3/price)**(1/3)-1,(w5/price)**(1/5)-1)
# Price at which a full exit is tax-free: <= cost 193.37 ; drop needed
print('drop to cost basis',cost/price-1)
# TSLA price where weighted value = price? Not needed. Position share-of-tax-if-trim: trim 50% tax
print('trim 50%: shares 35 tax',0.25*35*(price-cost),'proceeds',35*price)

# --- Reference reading C (EV/Sales vs own 5y range; aggregator multiples, reference only) ---
Cw=sum(w[k]*(out[k]['C3']/(1+r)**3) for k in w)
print('\nC reference weighted today (Y3 EV/Sales value discounted 3y @9%):',Cw,Cw/price-1,
      [round(out[k]['C3']/(1+r)**3) for k in ('Bear','Base','Bull')])
print('C asym',(out['Bull']['C3']/(1+r)**3-price)/(price-out['Bear']['C3']/(1+r)**3))
print('Y3 C undiscounted weighted',sum(w[k]*out[k]['C3'] for k in w),'Y5',sum(w[k]*out[k]['C5'] for k in w))
for k in ('Bear','Base','Bull'):
    print(k,'literal A today',round(out[k]['L0']))
