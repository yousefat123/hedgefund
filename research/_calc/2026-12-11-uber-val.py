# UBER reverse DCF + scenarios. Base = TTM FCF after SBC (8,356), per diluted share 4.0755. r=9%, g_T=3%, 10 yrs.
import numpy as np
from scipy.optimize import brentq
P=61.57; dil=2050.324; nd=5719; fcf_s=8356; fcf_raw=10421
f0=fcf_s/dil; ndps=nd/dil; r=.09; gT=.03
def dcf(path,f0=f0,t0=0,r=r):
    # path: list of 10 annual growth rates; value at time t0 of flows from year t0+1..10 + TV (per share, before net debt)
    f=f0; fl=[]
    for g in path: f*=1+g; fl.append(f)
    pv=sum(fl[k]/(1+r)**(k+1-t0) for k in range(t0,10))
    tv=fl[9]*(1+gT)/(r-gT)/(1+r)**(10-t0)
    return pv+tv, fl
def eqv(path,t0=0): v,_=dcf(path,t0=t0); return v-ndps
# reverse DCF
for lbl,base,adj in [('after-SBC FCF, no investment credit',f0,0),('raw FCF',fcf_raw/dil,0),('after-SBC, credit investments 11.47B at carrying',f0,(7975+3498)/dil)]:
    fn=lambda g: dcf([g]*10,f0=base)[0]-ndps-adj-P
    print('Implied 10y FCF growth',lbl,round(brentq(fn,-.2,.5)*100,2),'%')
# scenarios: growth paths yr1-10 of FCF/share after SBC
S={'bear':[-.03]*5+[0]*5,'base':[.11]*3+[.09]*2+[.07]*5,'bull':[.16]*3+[.14]*2+[.10]*5}
mult={'bear':10.0,'base':14.0,'bull':P/f0}  # P/FCF-after-SBC exit multiples; assumptions (5y range unverified); bull = current 15.1x
w={'bear':.25,'base':.5,'bull':.25}
res={}
for s,p in S.items():
    v,fl=dcf(p)
    B0=v-ndps
    # A: yr3, yr5 FCF/sh x multiple (net debt/sh held flat), discounted? targets = value at horizon
    A3=fl[2]*mult[s]-ndps; A5=fl[4]*mult[s]-ndps
    B3=eqv(p,3); B5=eqv(p,5)
    # scenario value today: A = year-3 target discounted at 9% (no interim dist) ; B = DCF today
    A0=A3/(1+r)**3
    val=(A0+B0)/2
    # horizon targets: avg of A and B
    T3=(A3+B3)/2; T5=(A5+B5)/2
    res[s]=dict(A0=A0,B0=B0,val=val,A3=A3,B3=B3,T3=T3,A5=A5,B5=B5,T5=T5,fcf3=fl[2],fcf5=fl[4])
    print(s,{k:round(x,2) for k,x in res[s].items()},'3y IRR',round((T3/P)**(1/3)-1,3),'5y IRR',round((T5/P)**(1/5)-1,3))
wv=sum(w[s]*res[s]['val'] for s in S); print('weighted',round(wv,2),'vs',P,round(wv/P-1,3))
for s in S: print(s,'value vs price',round(res[s]['val']/P-1,3),'(bear leg check A,B vs price: ',round(res[s]['A0'],1),round(res[s]['B0'],1),')')
asym=(res['bull']['val']-P)/(P-res['bear']['val']); print('asymmetry',round(asym,2))
for h in ('T3','T5'):
    print('weighted',h,round(sum(w[s]*res[s][h] for s in S),2))
# sensitivity: bear with DH overpay (-$3/sh) and base multiple 12x
print('base w/ 12x exit',round(((dcf(S['base'])[1][2]*12-ndps)/(1+r)**3+res['base']['B0'])/2,2))
# what price clears 2:1 asymmetry & +15%
print('price where asym>=2 (bull,bear fixed):',round((res['bull']['val']+2*res['bear']['val'])/3,2))
# current multiples
print('P/FCF/sh after SBC',P/f0,' core P/E 22.7; screen fwd P/E 15.1 = non-GAAP, ex-SBC (aggregator)')
