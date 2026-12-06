# ALAB financials. $M. Sources: Q3'26 8-K ex99.1 (0001736297-26-000044), Q2'26 8-K ex99.1, FY25 release (2026-02-10),
# FY25 10-K (0001736297-26-000010), FY24 10-K (0001736297-25-000003), Q3'26 10-Q (0001736297-26-000045). Retrieved 2026-12-06.
P=201.43  # 2026-12-04 close (aktiencheck.de + SeekingAlpha page 4:00PM 12/04/26)
fy={'FY23':dict(rev=115.794,gp=79.827,op=-29.497,ni=-26.257,ocf=-12.716,capex=2.761,sbc=10.679),
    'FY24':dict(rev=396.290,gp=302.699,op=-116.066,ni=-83.421,ocf=136.676,capex=34.245,sbc=234.588),
    'FY25':dict(rev=852.525,gp=645.261,op=173.423,ni=219.134,ocf=319.306,capex=37.544,sbc=160.033)}
m9_26=dict(rev=1285.660,gp=945.460,op=330.137,ni=416.342,ocf=341.477,capex=73.363,sbc=195.495)
m9_25=dict(rev=581.942,gp=440.786,op=106.465,ni=174.152,ocf=224.041,capex=18.855,sbc=118.659)
q4_25=dict(rev=270.583,gp=204.475,op=66.958,ni=44.982,sbc=41.374)
q4_25['ocf']=fy['FY25']['ocf']-m9_25['ocf']; q4_25['capex']=fy['FY25']['capex']-m9_25['capex']
q4_24_rev=141.096
h1_26=dict(rev=700.761,op=151.081,ocf=162.276,capex=28.054,sbc=112.905)
q3_26=dict(rev=584.899,gp=422.752,op=179.056,ni=182.944,sbc=82.590,
           ocf=m9_26['ocf']-h1_26['ocf'],capex=m9_26['capex']-h1_26['capex'])
q2_26=dict(rev=392.400,gp=287.567,op=89.248,ni=153.088,sbc=63.992)
q1_26=dict(rev=308.361,gp=235.141,op=61.833,ni=80.310,sbc=h1_26['sbc']-q2_26['sbc'])
ttm={k:q4_25[k]+m9_26[k] for k in ['rev','gp','op','ni','ocf','capex','sbc']}
ttm['fcf']=ttm['ocf']-ttm['capex']; ttm['fcf_sbc']=ttm['fcf']-ttm['sbc']
print('Q4_25 OCF,capex',q4_25['ocf'],q4_25['capex'])
print('Q3_26 OCF,capex,FCF,FCF-SBC',q3_26['ocf'],q3_26['capex'],q3_26['ocf']-q3_26['capex'],q3_26['ocf']-q3_26['capex']-q3_26['sbc'])
for n,q in [('Q4_25',q4_25),('Q1_26',q1_26),('Q2_26',q2_26),('Q3_26',q3_26)]:
    print(n,'rev',q['rev'],'GM %.1f%%'%(100*q['gp']/q['rev']),'OPM %.1f%%'%(100*q['op']/q['rev']),'SBC%% %.1f'%(100*q['sbc']/q['rev']))
prev=dict(Q4_25=141.096,Q1_26=None,Q2_26=None,Q3_26=230.575)
print('Q3 YoY %.1f%%'%(100*(584.899/230.575-1)),'Q4_25 YoY %.1f%%'%(100*(270.583/141.096-1)))
print('TTM',{k:round(v,1) for k,v in ttm.items()})
ttm_prior_rev=q4_24_rev+m9_25['rev']
print('TTM rev YoY %.1f%%'%(100*(ttm['rev']/ttm_prior_rev-1)),'prior TTM',ttm_prior_rev)
print('TTM GM %.1f%% OPM %.1f%% FCF m %.1f%% FCF-SBC m %.1f%% SBC%% %.1f%%'%(100*ttm['gp']/ttm['rev'],100*ttm['op']/ttm['rev'],100*ttm['fcf']/ttm['rev'],100*ttm['fcf_sbc']/ttm['rev'],100*ttm['sbc']/ttm['rev']))
for k,v in fy.items():
    f=v['ocf']-v['capex']
    print(k,'GM %.1f%% OPM %.1f%% FCF %.1f (%.1f%%) FCF-SBC %.1f (%.1f%%) SBC%% %.1f%%'%(100*v['gp']/v['rev'],100*v['op']/v['rev'],f,100*f/v['rev'],f-v['sbc'],100*(f-v['sbc'])/v['rev'],100*v['sbc']/v['rev']))
print('FY growth FY24 %.1f%% FY25 %.1f%%'%(100*(396.290/115.794-1),100*(852.525/396.290-1)))
print('Rev CAGR FY23->FY25 (2 intervals) %.1f%%'%(100*((852.525/115.794)**0.5-1)))
gm_avg=sum(v['gp']/v['rev'] for v in fy.values())/3
print('GM 3yr avg (FY23-25) %.2f%%, TTM %.2f%%, diff %.2f pts'%(100*gm_avg,100*ttm['gp']/ttm['rev'],100*(ttm['gp']/ttm['rev']-gm_avg)))
# balance sheet 9/30/26
cash=209.396+1168.847; eq=1999.468; ic=eq-cash
for t in (0.20,0.12,0.21):
    print('ROIC TTM tax %.0f%%: NOPAT %.1f ; ex-cash IC %.1f -> %.1f%% ; on total equity %.1f%%'%(100*t,ttm['op']*(1-t),ic,100*ttm['op']*(1-t)/ic,100*ttm['op']*(1-t)/eq))
ic25=1363.634-(167.611+1021.205)
print('FY25 ROIC (20%% tax, ex-cash IC %.1f): %.1f%%'%(ic25,100*173.423*0.8/ic25))
# OCF/NI cumulative FY23-25
print('OCF/NI FY23-25: %.2f (OCF %.1f NI %.1f)'%(sum(v['ocf'] for v in fy.values())/sum(v['ni'] for v in fy.values()),sum(v['ocf'] for v in fy.values()),sum(v['ni'] for v in fy.values())))
print('OCF/NI TTM %.2f ; 9M26 %.2f'%(ttm['ocf']/ttm['ni'],m9_26['ocf']/m9_26['ni']))
# shares
print('diluted YoY Q3: %.2f%%; basic YoY Q3 %.2f%%'%(100*(184.077/180.631-1),100*(174.126/167.436-1)))
print('FY25->Q3_26 diluted %.2f%% over 0.75y'%(100*(184.077/179.551-1)))
sh_dil=187.0; sh_basic=174.782
print('mcap basic %.0f, diluted(187M) %.0f ; net cash %.1f'%(P*sh_basic,P*sh_dil,cash))
mc=P*sh_dil; ev=mc-cash
print('EV %.0f'%ev,'EV/FCF TTM %.0f ; EV/(FCF-SBC) %.0f'%(ev/ttm['fcf'],ev/ttm['fcf_sbc']),'FCF yld %.2f%% ; after SBC %.2f%%'%(100*ttm['fcf']/mc,100*ttm['fcf_sbc']/mc))
print('EV/Sales TTM %.1f ; EV/FY26E sales(2025.7) %.1f'%(ev/ttm['rev'],ev/(1285.66+740)))
print('GAAP trailing PE: TTM EPS? 9M26 2.28 + Q4_25 0.25 = %.2f -> %.0fx'%(2.28+0.25,P/(2.28+0.25)))
print('Q4 guide GAAP EPS mid 1.15 x4=4.60 -> %.1fx ; non-GAAP 1.64x4=6.56 -> %.1fx'%(P/4.6,P/6.56))
print('Q3 GAAP tax: 9.083/192.027=%.1f%%'%(100*9.083/192.027))
# FCF/share CAGR
print('FCF FY23 %.1f (neg base)'%(fy['FY23']['ocf']-fy['FY23']['capex']))
# commitments
com=163.595+11.7
print('Commitments %.1f -> %.2f%% of mcap'%(com,100*com/mc))
# contra revenue & gross margin
print('Warrant contra Q3 18.1 = %.1f%% of rev; GM YoY change %.1f pts'%(100*18.1/584.899,100*(0.723-0.762)))
# Cust A
print('Cust A Q3 ~%.0f M (53%%), 9M ~%.0f M (40%%)'%(0.53*584.899,0.40*1285.66))
print('Insider sales 786.7M vs mcap %.1f%%'%(100*786.7/ (P*sh_basic)))
