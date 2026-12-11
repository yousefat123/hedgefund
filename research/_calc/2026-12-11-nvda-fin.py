# NVDA financials. Inputs from filings (see report Sources). $M. Fiscal years end late Jan.
FY = {  # rev, gp, oi, ni, ocf, capex, sbc, dil_shares(split-adj), cash_sec, debt, equity
 'FY23': dict(rev=26974, oi=4224,  ni=4368,   ocf=5641,   capex=1833, sbc=2709, sh=25070, cash=13296, debt=10953, eq=22101),
 'FY24': dict(rev=60922, gp=44301, oi=32972, ni=29760,  ocf=28090,  capex=1069, sbc=3549, sh=24940, cash=25984, debt=9709, eq=42978),
 'FY25': dict(rev=130497,gp=97858, oi=81453, ni=72880,  ocf=64089,  capex=3236, sbc=4737, sh=24804, cash=43210, debt=8463, eq=79327),
 'FY26': dict(rev=215938,gp=153463,oi=130387,ni=120067, ocf=102718, capex=6042, sbc=6386, sh=24514, cash=62556, debt=8468, eq=157293),
}
# FY23 diluted shares reported 2,507M pre-split -> x10 = 25,070 (10:1 split 2024-06-07, FY25 release)
Q = { # Q4FY26, Q1FY27, Q2FY27, Q3FY27
 'Q4FY26': dict(rev=68127, gp=51093, oi=44299, ni=42960, ocf=36190, capex=1284, sbc=1633, sh=24432),
 'Q1FY27': dict(rev=81615, oi=53536, ni=58321, ocf=50344, capex=1757, sh=24391),
 'Q2FY27': dict(rev=96221, oi=63734, ni=59688, ocf=24077, capex=2677, sbc=2027, sh=24285),
 'Q3FY27': dict(rev=115844,gp=86676, oi=77520, ni=65287, ocf=48253, capex=4422, sbc=2088, sh=24186),
}
# Q1 FY27 SBC = 6M(3954)-Q2(2027)
Q['Q1FY27']['sbc']=3954-2027
# Q1/Q2 GP from 9M: 9M GP 219976 - Q3 86676 = 133300 for Q1+Q2; Q2 GM 75.0% reported (rounded) -> not split; use sum
gp_q12 = 219976-86676
# TTM = Q4FY26 + 9M FY27
nine = dict(rev=293681, gp=219976, oi=194791, ni=183297, ocf=122675, capex=8856, sbc=6042)
ttm = {k: Q['Q4FY26'][k]+nine[k] for k in nine}
# check 9M = Q1+Q2+Q3
for k in ['rev','oi','ni','ocf','capex','sbc']:
    s = sum(Q[q][k] for q in ['Q1FY27','Q2FY27','Q3FY27'])
    print('9M check',k,s,nine[k],'OK' if abs(s-nine[k])<=2 else 'DIFF')
print('TTM',ttm)
ttm['fcf']=ttm['ocf']-ttm['capex']; ttm['fcf_as']=ttm['fcf']-ttm['sbc']
print('TTM FCF (OCF-capex)',ttm['fcf'],'margin %.1f%%'%(100*ttm['fcf']/ttm['rev']),'after SBC',ttm['fcf_as'],'%.1f%%'%(100*ttm['fcf_as']/ttm['rev']))
print('TTM GM %.1f%% OM %.1f%% SBC%% %.2f%%'%(100*ttm['gp']/ttm['rev'],100*ttm['oi']/ttm['rev'],100*ttm['sbc']/ttm['rev']))
prev_ttm_rev = 39331+147811
print('TTM rev YoY %.1f%%'%(100*(ttm['rev']/prev_ttm_rev-1)))
print('\nFiscal years')
for y,d in FY.items():
    fcf=d['ocf']-d['capex']
    gm = d.get('gp',0)/d['rev']*100 if 'gp' in d else float('nan')
    ic = d['eq']+d['debt']-d['cash']
    print(y,'rev',d['rev'],'OM %.1f%%'%(100*d['oi']/d['rev']),'GM %.1f%%'%gm,'FCF',fcf,'FCFm %.1f%%'%(100*fcf/d['rev']),'FCFAS',fcf-d['sbc'],'SBC%% %.1f'%(100*d['sbc']/d['rev']),'ROIC %.1f%%'%(100*d['oi']*0.85/ic),'OCF/NI %.2f'%(d['ocf']/d['ni']))
# ROIC TTM (EBIT*0.85 / (debt+equity-cash&securities)), Q3 FY27 balance
cash_all = 29089+24423+44219; cash_debtsec = 29089+24423
debt=32371; eq=266666
for lbl,c in [('all cash+mkt equity',cash_all),('cash+debt sec',cash_debtsec),('no cash netted',0)]:
    print('ROIC TTM',lbl,'%.1f%%'%(100*ttm['oi']*0.85/(debt+eq-c)))
# Growth
import math
print('Rev CAGR FY23-FY26 %.1f%%'%(100*((215938/26974)**(1/3)-1)))
f23=5641-1833; f26=102718-6042 + 0
f26=96676 if False else (102718-6042)
print('FCF FY23',f23,'FY26',f26)
print('FCF/sh CAGR FY23-26 %.1f%%'%(100*(((f26/24514)/(f23/25070))**(1/3)-1)))
print('FCFAS/sh CAGR FY23-26 %.1f%%'%(100*((((f26-6386)/24514)/((f23-2709)/25070))**(1/3)-1)))
print('Share chg CAGR FY23-26 %.2f%%/yr'%(100*((24514/25070)**(1/3)-1)),'; Q3FY27 vs Q3FY26 diluted %.2f%%'%(100*(24186/24483-1)))
# 3-yr cumulative OCF/NI FY24-26
o=sum(FY[y]['ocf'] for y in ['FY24','FY25','FY26']); n=sum(FY[y]['ni'] for y in ['FY24','FY25','FY26'])
print('OCF/NI FY24-26 %.3f'%(o/n), o, n)
# TTM-ended-ish 3 yr: FY24,FY25,FY26 is the last 3 audited FYs; also (FY25,FY26,TTM)
o2=FY['FY25']['ocf']+FY['FY26']['ocf']+ttm['ocf']; n2=FY['FY25']['ni']+FY['FY26']['ni']+ttm['ni']
print('OCF/NI FY25,FY26,TTM %.3f (overlaps)'%(o2/n2))
print('TTM OCF/NI %.2f'%(ttm['ocf']/ttm['ni']))
# gain-adjusted NI: 9M equity gains 25,474 pre-tax
print('9M NI ex equity gains (pre-tax 25,474, ~17%% tax): %.0f'%(183297-25474*(1-0.17)))
# GM vs 3yr avg
gms=[FY[y]['gp']/FY[y]['rev'] for y in ['FY24','FY25','FY26']]
avg=sum(gms)/3*100; t=100*ttm['gp']/ttm['rev']
print('GM FY24-26 avg %.2f%% ; TTM %.2f%% ; diff %.2f pts'%(avg,t,t-avg))
# Mid-cycle (L12) window FY23..FY26 + TTM (FY22 not retrieved -> not used)
oms=[FY[y]['oi']/FY[y]['rev'] for y in FY]+[ttm['oi']/ttm['rev']]
fm=[(FY[y]['ocf']-FY[y]['capex'])/FY[y]['rev'] for y in FY]+[ttm['fcf']/ttm['rev']]
fcfs=[FY[y]['ocf']-FY[y]['capex'] for y in FY]+[ttm['fcf']]
fcfas=[FY[y]['ocf']-FY[y]['capex']-FY[y]['sbc'] for y in FY]+[ttm['fcf_as']]
print('Mid-cycle window FY23-FY26+TTM: avg OM %.1f%%, avg FCF margin %.1f%%, avg FCF %.0f, avg FCFAS %.0f (TTM FCFAS %.0f)'%(100*sum(oms)/5,100*sum(fm)/5,sum(fcfs)/5,sum(fcfas)/5,ttm['fcf_as']))
# ROIC trend
ic23=22101+10953-13296; r23=4224*.85/ic23
ic26=157293+8468-62556; r26=130387*.85/ic26
print('ROIC FY23 %.1f%% FY26 %.1f%% (year-end, cash&securities incl. mkt debt only)'%(100*r23,100*r26))
# Working capital
print('AR days Q3 (AR/Q3 rev*91): %.0f ; AR Jan-26 vs Q4 rev*91: %.0f'%(81033/115844*91, 38466/68127*91))
print('Inventory Q3 %d vs Jan %d ; +%.0f%%'%(39724,21403,100*(39724/21403-1)))
print('Q3 FCF (NVDA def) 43,777 = %.1f%% of rev; OCF/NI Q3 %.2f'%(100*43777/115844,48253/65287))
print('Q3 interest cov: EBIT/int = %.0fx'%(77520/399))
# Net cash
print('Net cash (cash+mkt debt sec - debt): %d ; incl mkt equity: %d'%(29089+24423-32371, 29089+24423+44219-32371))
print('Net debt/EBITDA: net cash -> +2')
# Market cap and off-balance-sheet
for p in (132.82,125.57,150.49,178.70):
    mc=p*24186/1000
    obs=(390+28+74+20+6+118)  # $B: supply 390 + cloud 28 + DC leases 74 + equity 20 + capex 6 + max guarantees 118
    print('price',p,'mcap $B %.0f'%mc,'OBS/mcap (all incl 118 guarantees) %.1f%%'%(100*obs/mc),'ex-guarantees %.1f%%'%(100*(obs-118)/mc), 'supply only %.1f%%'%(100*390/mc))
