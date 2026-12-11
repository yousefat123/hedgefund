# Police re-run, UBER 2026-12-11. Inputs from Q3-26 release (finviz mirror of 8-K Ex-99.1, retrieved 2026-12-10 stored copy)
# and Q4/FY25 release (dfcfw PDF mirror of 8-K Ex-99.1). $M.
from scipy.optimize import brentq
P=61.57; dil=2050.324
ocf_9m26=7852; capex_9m26=239; fcf_q425=2808
fcf_9m26=ocf_9m26-capex_9m26; ttm_fcf=fcf_9m26+fcf_q425
sbc_ttm=451+1614
print('9M26 FCF',fcf_9m26,'TTM FCF',ttm_fcf,'SBC TTM',sbc_ttm,'after SBC',ttm_fcf-sbc_ttm)
# insurance float and deferred tax in OCF
ins_ttm=2660-2079+1253; dt_ttm=-4779-(-4492)+889
print('TTM accrued insurance reserves in OCF',ins_ttm,' TTM deferred tax add-back',dt_ttm)
ins_fy=[2819,2660]; print('FY24/FY25 insurance build',ins_fy,'share of FY25 FCF',2660/9763)
# ex-float OCF growth 9M
print('9M OCF ex float 25->26',7216-2079,ocf_9m26-1253,(ocf_9m26-1253)/(7216-2079)-1)
norm=ttm_fcf-sbc_ttm-ins_ttm; norm2=norm-dt_ttm
print('FCF after SBC ex float',norm,' also ex deferred-tax',norm2)
debt=15787; cash=9558+510; nd=debt-cash; ndps=nd/dil
r=.09;gT=.03
def dcf(f0,path):
    f=f0;pv=0
    for k,g in enumerate(path):
        f*=1+g; pv+=f/(1+r)**(k+1)
    return pv+f*(1+gT)/(r-gT)/(1+r)**10
for lbl,b in [('research after-SBC',ttm_fcf-sbc_ttm),('ex float',norm),('ex float ex DT',norm2),('core NOPAT',7034*0.79)]:
    f0=b/dil
    g=brentq(lambda g: dcf(f0,[g]*10)-ndps-P,-.3,.5)
    print(f'{lbl}: base {b:.0f} = {f0:.3f}/sh, P/FCF {P/f0:.1f}x, yield {f0/P:.2%}, implied g {g:.2%}')
# pro forma DH+ezCater: ~$13.5B debt-funded outlay (research figure; DH 75.5% x 14.8B + 2.3B)
dh=14800*0.755+2300; print('DH+ez outlay',dh,'per sh',dh/dil)
for lbl,b in [('ex float, DH zero-FCF in, debt funded',norm)]:
    f0=b/dil; g=brentq(lambda g: dcf(f0,[g]*10)-(nd+dh)/dil-P,-.3,.5); print(lbl,'implied g',f'{g:.2%}')
# research scenarios re-run with ex-float base and DH drag
S={'bear':[-.03]*5+[0]*5,'base':[.11]*3+[.09]*2+[.07]*5,'bull':[.16]*3+[.14]*2+[.10]*5}
w={'bear':.25,'base':.5,'bull':.25}
def scen(base,extra_nd,mult):
    f0=base/dil; nps=(nd+extra_nd)/dil; out={}
    for s,p in S.items():
        f=f0;fl=[]
        for g in p: f*=1+g; fl.append(f)
        B=dcf(f0,p)-nps; A=(fl[2]*mult[s]-nps)/(1+r)**3
        out[s]=(A+B)/2
    wv=sum(w[s]*out[s] for s in S); asym=(out['bull']-P)/(P-out['bear'])
    return out,wv,asym
for lbl,base,ex in [('research',8356,0),('research + DH drag',8356,dh),('ex float',norm,0),('ex float + DH drag',norm,dh)]:
    m={'bear':10,'base':14,'bull':P/(base/dil)}
    o,wv,a=scen(base,ex,m)
    print(f'{lbl}: bear {o["bear"]:.2f} base {o["base"]:.2f} bull {o["bull"]:.2f} weighted {wv:.2f} ({wv/P-1:+.1%}) asym {a:.2f}')
# Police bear: Mobility US AV disintermediation. Growth halves (base path /2) and multiple 10x on ex-float base, DH drag
f0=norm/dil
for lbl,path,mult in [('growth halves',[x/2 for x in S['base']],12),('police bear',[-.05]*3+[-.02]*2+[0.02]*5,9)]:
    f=f0;fl=[]
    for g in path: f*=1+g; fl.append(f)
    nps=(nd+dh)/dil
    A=(fl[2]*mult-nps)/(1+r)**3; B=dcf(f0,path)-nps
    print(lbl,'A',round(A,2),'B',round(B,2),'avg',round((A+B)/2,2),f'{(A+B)/2/P-1:+.1%}')
print('cost',68.9,'P/L %',P/68.9-1)
# price at which ex-float + DH-drag asymmetry reaches 2:1 (bull multiple = current P/FCF, so it moves with price)
def asym_at(p):
    global P
    old=P; P=p; m={'bear':10,'base':14,'bull':p/(norm/dil)}; o,wv,a=scen(norm,dh,m); P=old; return a,wv,o
for p in [60,55,50,48,46,45,44]:
    a,wv,o=asym_at(p); print(p,'asym',round(a,2),'wtd',round(wv,2),'bull',round(o['bull'],2),'bear',round(o['bear'],2))
# composite re-score (Police reading): P2 guidance -1; P3 ex-float: EVFCF +1, yield +1, rDCF +2, wtd 0
P1=30; P2=(1+1+2-1)/4*50; P3=(1+1+2+0)/4*50; P4=37.5; P5=12.5
print('P2',P2,'P3',P3,'composite',0.25*P1+0.2*P2+0.25*P3+0.15*P4+0.15*P5)
print('research composite with only guidance -1:',0.25*30+0.2*P2+0.25*75+0.15*37.5+0.15*12.5)
print('EV/FCF ex float',(P*dil+nd)/norm)
