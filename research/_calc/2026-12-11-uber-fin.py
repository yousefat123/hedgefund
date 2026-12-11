# UBER financials, scoring inputs, reverse DCF, scenarios. $M unless noted. Sources in research/2026-12-11-uber.md
import numpy as np
P=61.57  # 2026-12-09 close (12-10 unverified)
# quarters: Q4-25,Q1-26,Q2-26,Q3-26
rev=[14366,13203,14191,14766]; opi=[1774,1923,1890,1447]; fcf=[2808,2286,2792,2535]
ebitda=[2487,2481,2819,2963]; ni=[296,263,2394,512]
sbc_q4=451; sbc_9m=1614
rev_prior=[11959,11533,12651,13467]
ttm_rev=sum(rev); ttm_prior=sum(rev_prior); ttm_op=sum(opi); ttm_fcf=sum(fcf); ttm_ebitda=sum(ebitda); ttm_ni=sum(ni)
ttm_sbc=sbc_q4+sbc_9m
print('TTM rev',ttm_rev,'growth',ttm_rev/ttm_prior-1,'FY25 growth',52017/43978-1)
print('TTM op',ttm_op,ttm_op/ttm_rev,'FCF',ttm_fcf,ttm_fcf/ttm_rev,'SBC',ttm_sbc,ttm_sbc/ttm_rev)
fcf_s=ttm_fcf-ttm_sbc; print('FCF after SBC',fcf_s,fcf_s/ttm_rev)
print('check 9M FCF',sum(fcf[1:]),'GAAP NI TTM',ttm_ni,'adjEBITDA TTM',ttm_ebitda,'after SBC',ttm_ebitda-ttm_sbc)
# FY
fy={'FY23':dict(rev=37281,op=1110,ni=1887,ocf=3585,fcf=3362,sbc=1935,sh=2091.782,gb=137865,eb=4052,cor=22457),
    'FY24':dict(rev=43978,op=2799,ni=9856,ocf=7137,fcf=6895,sbc=1796,sh=2150.508,gb=162773,eb=6484,cor=26651),
    'FY25':dict(rev=52017,op=5565,ni=10053,ocf=10099,fcf=9763,sbc=1826,sh=2119.689,gb=193454,eb=8730,cor=31338)}
gms=[]
for k,v in fy.items():
    gm=1-v['cor']/v['rev']; gms.append(gm)
    print(k,'GM(exD&A)',round(gm*100,2),'op m',round(v['op']/v['rev']*100,1),'FCF m',round(v['fcf']/v['rev']*100,1),'FCF-SBC',v['fcf']-v['sbc'],'SBC%',round(v['sbc']/v['rev']*100,2))
print('GM FY25 vs avg3 (pts)',(gms[2]-np.mean(gms))*100)
print('rev CAGR FY23-25 (2yr)',(52017/37281)**0.5-1)
f23=(3362-1935)/2091.782; f25=(9763-1826)/2119.689
print('FCF-SBC/sh FY23',f23,'FY25',f25,'CAGR 2y',(f25/f23)**0.5-1, ' raw FCF/sh CAGR',((9763/2119.689)/(3362/2091.782))**0.5-1)
# Net cash/debt 2026-09-30
debt=15787; cash=9558+510; nd=debt-cash; print('net debt',nd,'ND/EBITDA',nd/ttm_ebitda,'post-SBC',nd/(ttm_ebitda-ttm_sbc))
# ROIC
t=0.79
def ic(eq,d,c): return eq+d-c
ic_tt=ic(28575,debt,cash); print('ROIC TTM',ttm_op*t/ic_tt,'IC',ic_tt)
for nm,op,eq,d,c in [('FY23',1110,12028,9459,4680+727),('FY24',2799,22383,8347,5893+1084),('FY25',5565,27918,10521,7105+528)]:
    print(nm,'ROIC',op*t/ic(eq,d,c))
inv=7975+3498
print('ROIC ex investments TTM',ttm_op*t/(ic_tt-inv))
# interest coverage 9M
print('int cov 9M',5260/387)
# OCF/NI 3yr
print('OCF/NI',(3585+7137+10099)/(1887+9856+10053))
# shares
dil=2050.324; print('diluted share chg FY23->Q3-26 CAGR',(2050.324/2091.782)**(1/2.75)-1,' basic YoY',2038.364/2084.180-1)
mcap=P*dil; print('mcap diluted $M',mcap,'basic out 2041.898 ->',P*2041.898)
ev=mcap+nd; print('EV',ev,'EV/FCF raw',ev/ttm_fcf,'EV/FCF postSBC',ev/fcf_s,'FCF yield raw',ttm_fcf/mcap,'postSBC',fcf_s/mcap)
print('P/FCFsh post-SBC',mcap/fcf_s,'FCF-SBC/sh',fcf_s/dil)
# core earnings: NOPAT / diluted
nopat=ttm_op*t; print('core NOPAT',nopat,'core EPS',nopat/dil,'P/E core',P/(nopat/dil))
print('TTM GAAP NI',ttm_ni,'EPS',ttm_ni/dil,'P/E',P/(ttm_ni/dil))
reval=-1600-338; print('TTM reval pre-tax approx (Q4-25 -1600 rounded per PR footnote; 9M26 -338)',reval)
# off-BS
dh_rem=14800*(1-0.245); print('DH remaining ~',dh_rem)
obs_prim=(1100+2100)/mcap; obs_alt=(1100+2100+dh_rem+2300)/mcap; print('OBS prim',obs_prim,'alt',obs_alt)
print('pro forma ND/EBITDA postSBC if DH+ezCater debt funded',(nd+dh_rem+2300)/(ttm_ebitda-ttm_sbc))
# price stats
print('P&L: cost 68.90 x90 =',68.9*90,'value',P*90,'pl',(P-68.9)*90,(P/68.9-1))
