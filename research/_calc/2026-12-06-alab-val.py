# ALAB valuation. Price = 2026-12-04 close 201.43. $M. Owner FCF = OCF - capex - SBC (SBC treated as a cost, per L-obs 12-05/12-06).
import numpy as np
P=201.43; SH=187.0; CASH=1378.243; NCPS=CASH/SH
TTM_FCF=344.690; TTM_FCFS=107.822; FY25_FCFS=121.729; FY25_FCF=281.762
def dcf(base,g,r,tg=0.03,n=10,fade=None):
    f=base; pv=0
    for t in range(1,n+1):
        f*=1+g; pv+=f/(1+r)**t
    tv=f*(1+tg)/(r-tg)/(1+r)**n
    return pv+tv
def implied(base,r,target_ev):
    lo,hi=-0.5,3.0
    for _ in range(200):
        mid=(lo+hi)/2
        if dcf(base,mid,r)<target_ev: lo=mid
        else: hi=mid
    return mid
EV=P*SH-CASH
print('mcap %.0f EV %.0f'%(P*SH,EV))
print('--- Reverse DCF: constant 10-yr growth implied by price (EV basis) ---')
norm_base=0.255*0.8*0.85*(1285.66+740)   # model-normalised base: TTM op margin x (1-20% tax) x 0.85 conv x FY26E rev(9M actual + Q4 guide mid)
for name,b in [('TTM FCF pre-SBC 344.7',TTM_FCF),('TTM owner FCF (after SBC) 107.8',TTM_FCFS),('FY25 owner FCF 121.7',FY25_FCFS),('FY25 FCF pre-SBC 281.8',FY25_FCF),('MODEL-normalised FY26E owner FCF %.0f'%norm_base,norm_base)]:
    print(name,' r=10%%: %.1f%%   r=9%%: %.1f%%'%(100*implied(b,0.10,EV),100*implied(b,0.09,EV)))
print('3-yr hist: revenue CAGR FY23->FY25 171.3% (2 intervals); FCF/share base negative in FY23 -> L11 uses revenue CAGR')
print('V3 test: 1.5x171.3=257%; implied << that and >20%? -> see above; NOT fired in literal terms')

# ---- Scenarios ----
r=0.10
rev26=1285.66+740.0   # 9M actual + Q4 guide midpoint (guidance)
def run(name,growth,opm,mult,w):
    # growth: list of 10 yearly rev growth (FY27..FY36); opm: list 10 GAAP op margins
    rev=[];x=rev26
    for g in growth: x*=1+g; rev.append(x)
    rev=np.array(rev); opm=np.array(opm)
    conv=np.array([0.75]*3+[0.85]*7)
    fcf=rev*opm*0.80*conv   # owner FCF (SBC already inside GAAP op margin), 20% tax (Q4 GAAP tax guide ~20%)
    # Method A at T: FCF/share_T x mult + cash accrued
    def A(T):
        return fcf[T-1]/SH*mult + (CASH+fcf[:T].sum())/SH
    def B(T):  # value at year T of remaining DCF + cash
        pv=sum(fcf[t-1]/(1+r)**(t-T) for t in range(T+1,11))
        tv=fcf[9]*1.03/(r-0.03)/(1+r)**(10-T)
        return (pv+tv+CASH+fcf[:T].sum())/SH
    A0=A(3)/(1+r)**3; B0=B(0) if False else (sum(fcf[t-1]/(1+r)**t for t in range(1,11))+fcf[9]*1.03/(r-0.03)/(1+r)**10+CASH)/SH
    val0=(A0+B0)/2
    t3=(A(3)+B(3))/2; t5=(A(5)+B(5))/2
    print('\n==',name,'w=%.2f exit mult %dx owner FCF'%(w,mult))
    print(' rev $B:',np.round(rev/1000,2))
    print(' FY29 rev %.2fB, op margin %.0f%%, owner FCF FY29 %.0f, FY31 %.0f'%(rev[2]/1000,opm[2]*100,fcf[2],fcf[4]))
    print(' A today %.1f  B today %.1f  scenario value %.1f (%.0f%% vs price)'%(A0,B0,val0,100*(val0/P-1)))
    print(' Targets: A y3 %.0f y5 %.0f | B y3 %.0f y5 %.0f | avg y3 %.0f y5 %.0f'%(A(3),A(5),B(3),B(5),t3,t5))
    print(' implied CAGR from price: avg y3 %.1f%%  y5 %.1f%% | A y3 %.1f%% A y5 %.1f%% | B y3 %.1f%% B y5 %.1f%%'%(100*((t3/P)**(1/3)-1),100*((t5/P)**(1/5)-1),100*((A(3)/P)**(1/3)-1),100*((A(5)/P)**.2-1),100*((B(3)/P)**(1/3)-1),100*((B(5)/P)**.2-1)))
    return dict(val=val0,A0=A0,B0=B0,t3=t3,t5=t5,w=w,A3=A(3),A5=A(5),B3=B(3),B5=B(5))
def fade(path,tail_to=0.03,n=10):
    path=list(path)
    while len(path)<n:
        last=path[-1]; path.append(last+(tail_to-last)*0.3 if len(path)<n-1 else max(tail_to,last*0.7))
    return path[:n]
# Bear: customer A (53% of Q3 rev) dual-sources/shifts scale-up to Ethernet; UALink opportunity gone; inventory build ($201M) unwinds;
# FY27 +28% (below the Q4-26 annualised run-rate of $2.96B), FY28 flat, FY29 -12%, then 3%->; GM ~66%, GAAP op margin 20%
bear=run('BEAR',[0.28,0.0,-0.12,0.03,0.03,0.03,0.03,0.03,0.03,0.03],[0.27,0.22,0.20,0.20,0.20,0.20,0.20,0.20,0.20,0.20],15,0.25)
# Base: FY27 +58% (~$3.2B), FY28 +31% (~$4.2B; consensus aggregator $4.39B pre-Marvell comment), FY29 +19%, FY30 +14%, FY31 +10%, fade to 3%
base=run('BASE',fade([0.58,0.31,0.19,0.14,0.10,0.08,0.06,0.05,0.04,0.03]),[0.33]*10,28,0.50)
# Bull: FY27 +78%, FY28 +47%, FY29 +32%, FY30 +23%, FY31 +16%; GAAP op margin expands to 40% (opex ~30% of revenue LT target, GM 70% -> op 40%)
bull=run('BULL',[0.78,0.47,0.32,0.23,0.16,0.12,0.09,0.06,0.04,0.03],[0.36,0.38,0.40,0.40,0.40,0.40,0.40,0.40,0.40,0.40],40,0.25)
S=[bear,base,bull]
W=sum(s['w']*s['val'] for s in S)
print('\nWEIGHTED value today %.1f vs price %.2f = %.1f%%'%(W,P,100*(W/P-1)))
print('Weighted A-only %.1f ; B-only %.1f'%(sum(s['w']*s['A0'] for s in S),sum(s['w']*s['B0'] for s in S)))
print('Weighted y3 target %.0f (%.1f%%/yr) ; y5 target %.0f (%.1f%%/yr)'%(sum(s['w']*s['t3'] for s in S),100*((sum(s['w']*s['t3'] for s in S)/P)**(1/3)-1),sum(s['w']*s['t5'] for s in S),100*((sum(s['w']*s['t5'] for s in S)/P)**.2-1)))
asym=(bull['val']-P)/(P-bear['val']) if P>bear['val'] else float('inf')
print('Bear value %.1f vs price %.2f -> bear %s price'%(bear['val'],P,'ABOVE' if bear['val']>P else 'below'))
print('ASYMMETRY today-value (bull-P)/(P-bear) = %.2f:1'%asym)
a3=(bull['t3']-P)/(P-bear['t3']) if P>bear['t3'] else float('inf'); 
print('Asymmetry on y3 targets %.2f:1 ; y5 targets %.2f'%(a3,(bull['t5']-P)/(P-bear['t5']) if P>bear['t5'] else float('inf')))
# pass price: weighted>=+15% and asym>=2
bv,bs,bu=bear['val'],base['val'],bull['val']
p_w=W/1.15; p_a=(bu+2*bv)/3
print('Pass price: weighted>=+15%% -> <= %.0f ; asym>=2:1 -> <= %.0f ; binding = %.0f'%(p_w,p_a,min(p_w,p_a)))
# base-case IRR from price: price at which base 3y return = 10%/yr
print('Price for 10%%/yr on base y3 target: %.0f ; on weighted y3 target %.0f'%(base['t3']/1.1**3,sum(s['w']*s['t3'] for s in S)/1.1**3))
# sensitivities
print('\nSensitivity: discount 9% on the weighted value')
