import math
px=191.54; sh0=392.7; mc=px*sh0
net_debt_pf=666.8; earn_rec=239.6+29.1   # recorded earnouts (debt-like)
r=0.09; tg=0.03
def dcf_ps(fcf0,g_path,sh=sh0,earn=0.0,r=r):
    """fcf0 base-year FCF; g_path list of 10 annual growths; returns per-share value"""
    f=fcf0;pv=0
    for t,g in enumerate(g_path,1):
        f*=1+g; pv+=f/(1+r)**t
    tv=f*(1+tg)/(r-tg)/(1+r)**10
    eq=pv+tv-net_debt_pf-earn_rec-earn
    return eq/sh
# ---- Reverse DCF (constant 10-yr growth) ----
def implied(fcf0):
    lo,hi=-0.3,0.8
    for _ in range(100):
        mid=(lo+hi)/2
        v=dcf_ps(fcf0,[mid]*10)
        lo,hi=(mid,hi) if v<px else (lo,mid)
    return mid
bases={'normalized TTM ex-WC (after SBC) 2036.0':2036.0,'normalized TTM ex-WC 2093.7':2093.7,'TTM reported 3140.2':3140.2,'TTM reported after SBC 3082.5':3082.5,'FY25 1887.4':1887.4,'FY26 guide mid adj FCF 2700 (incl WC)':2700.0}
print('Reverse DCF @9%/3%, price',px)
for k,v in bases.items(): print('  %-45s implied 10y FCF growth %.1f%%'%(k,implied(v)*100))
# mid-cycle FCF: avg FCF margin FY22-25 9.8% on TTM revenue
mid=0.098*13116.6
print('  mid-cycle FCF (9.8%% x TTM rev = %.0f): implied %.1f%%'%(mid,implied(mid)*100))
ig=implied(2036.0)
print('History: rev CAGR FY22-25 21.6%, FCF/sh 2y CAGR 56.1% (3y undefined: FY22 FCF negative)')
print('V3: implied %.1f%% vs 1.5x rev CAGR %.1f%% and >20%%: %s'%(ig*100,21.6*1.5,'FIRED' if (ig>1.5*0.216 and ig>0.2) else 'not fired'))
print('implied/rev CAGR = %.2f ; implied/FCF-2yr CAGR = %.2f'%(ig/0.216,ig/0.561))
# ---- Scenarios ----
rev26=14650.0
sc={
 'Bear':dict(w=.25,g=[.12,-.05,.05,.04,.04],fm=.11,mult=16,earn=0,fade=.03),
 'Base':dict(w=.50,g=[.34,.18,.12,.09,.07],fm=.155,mult=25,earn=575,fade=.05),
 'Bull':dict(w=.25,g=[.40,.25,.18,.12,.09],fm=.185,mult=30,earn=1150,fade=.07)}
sh_creep=1.005
res={}
for n,s in sc.items():
    rev=rev26;revs=[]
    for g in s['g']: rev*=1+g; revs.append(rev)
    fcf=[x*s['fm'] for x in revs]              # FY27..FY31 FCF after SBC (normalized, ex-WC)
    shs=[sh0*sh_creep**t for t in range(1,6)]
    fps=[f/x for f,x in zip(fcf,shs)]
    # Method A: FCF/share x exit multiple at year 3 (FY29) and year 5 (FY31); fund earnout out of equity
    A3=fps[2]*s['mult']-s['earn']/shs[2]; A5=fps[4]*s['mult']-s['earn']/shs[4]
    # Method B: DCF 10y: scenario growth yrs1-5 (revenue growth, constant margin), yrs 6-10 fade linearly to terminal-ish rate
    fcf0=rev26*s['fm']   # FY26 base on scenario margin (margin step applied from base year)
    # margin transition: FY26 actual normalized margin is 15.5% (TTM norm); scenario margin applies from FY27
    fcf_path=[]
    f=revs[-1]*s['fm']
    gp=list(s['g'])+[s['g'][-1]-(s['g'][-1]-0.03)*(i+1)/5 for i in range(5)]
    # build revenue path 10 yrs
    rv=rev26;fl=[]
    for g in gp: rv*=1+g; fl.append(rv*s['fm'])
    pv=sum(x/(1+r)**t for t,x in enumerate(fl,1))
    tv=fl[-1]*(1+tg)/(r-tg)/(1+r)**10
    B0=(pv+tv-net_debt_pf-earn_rec-s['earn'])/sh0
    # DCF value rolled forward at 9% less nothing (no dividends of note) for yr3/yr5 targets: value(t)=B0*(1.09)^t
    B3=B0*(1+r)**3; B5=B0*(1+r)**5
    res[n]=dict(A3=A3,A5=A5,B0=B0,B3=B3,B5=B5,fps3=fps[2],fps5=fps[4],rev3=revs[2],rev5=revs[4],fcf3=fcf[2])
    print('\n%s w=%.0f%% rev FY27-31 %s ; FCF margin %.1f%% ; exit P/FCF %dx; earnout deducted %d'%(n,s['w']*100,[round(x) for x in revs],s['fm']*100,s['mult'],s['earn']))
    print('  FY29 FCF/sh %.2f FY31 FCF/sh %.2f ; A(yr3) %.0f A(yr5) %.0f ; B DCF today %.0f ; B yr3 %.0f yr5 %.0f'%(fps[2],fps[4],A3,A5,B0,B3,B5))
    # scenario value today = avg(A discounted back, B today) ; A today = A3/(1+r)^3
    A0=A3/(1+r)**3
    res[n]['A0']=A0; res[n]['val0']=(A0+B0)/2
    res[n]['val3']=(A3+B3)/2; res[n]['val5']=(A5+B5)/2
    print('  A today (A3 disc 9%%) %.0f ; scenario value today = avg(A0,B0) = %.0f (%+.0f%% vs price)'%(A0,res[n]['val0'],(res[n]['val0']/px-1)*100))
    for h,k in ((3,'val3'),(5,'val5')):
        print('  yr%d target (avg A,B) %.0f -> annual return %+.1f%%'%(h,res[n][k],((res[n][k]/px)**(1/h)-1)*100))
W=sum(sc[n]['w']*res[n]['val0'] for n in sc)
print('\nWeighted value today (A,B avg): %.0f vs price %.2f = %+.1f%%'%(W,px,(W/px-1)*100))
for k in ('val3','val5'):
    print('Weighted %s %.0f'%(k,sum(sc[n]['w']*res[n][k] for n in sc)))
# method-only weighted
for m in ('A0','B0'):
    print('Weighted method %s: %.0f (%+.1f%%)'%(m,sum(sc[n]['w']*res[n][m] for n in sc),(sum(sc[n]['w']*res[n][m] for n in sc)/px-1)*100))
bull=res['Bull']['val0'];bear=res['Bear']['val0']
print('Asymmetry (bull-price)/(price-bear) = (%.0f-%.2f)/(%.2f-%.0f) = %.2f:1'%(bull,px,px,bear,(bull-px)/(px-bear) if px>bear else float('inf')))
# Using yr-3 targets for asymmetry reference
b3=res['Bull']['val3'];be3=res['Bear']['val3']
print('Asymmetry on yr3 targets: %.2f:1'%((b3-px)/(px-be3) if px>be3 else float('inf')))
# sensitivity: base multiple 20x/30x ; prob 20/50/30 etc
for bm in (20,25,30):
    s=sc['Base'];s['mult']=bm
