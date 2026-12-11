"""NU financials 2026-12-11. Inputs from 20-F FY2025 (filed 2026-04-08; USD thousands) and 6-K Q2/Q3'26 (managerial, USD M). IFRS."""
import json
fy={'FY23':dict(rev=8028.976,pbt=1539.078,ni=1030.530,ocf=1266.189,ppe=20.243,intang=156.760,sbc=212.551,ecl=2487.648,shb=4738.841,shd=4857.579,eps_d=0.2121),
    'FY24':dict(rev=11517.075,pbt=2795.198,ni=1972.112,ocf=2399.044,ppe=5.418,intang=169.572,sbc=272.382,ecl=3469.044,shb=4792.081,shd=4888.918,eps_d=0.4034),
    'FY25':dict(rev=15774.741,pbt=3868.419,ni=2871.672,ocf=3500.464,ppe=7.215,intang=333.554,sbc=271.845,ecl=4701.058,shb=4832.944,shd=4907.352,eps_d=0.5846)}
o={}
for k,v in fy.items():
    fcf=v['ocf']-v['ppe']-v['intang']
    o[k]=dict(fcf=fcf,fcf_m=fcf/v['rev'],pbt_m=v['pbt']/v['rev'],ni_m=v['ni']/v['rev'],sbc_pct=v['sbc']/v['rev'],fcf_ps=fcf/v['shb'],ocf_ni=v['ocf']/v['ni'])
    print(k,{a:round(b,4) for a,b in o[k].items()})
cagr=lambda a,b,n:(b/a)**(1/n)-1
print('rev CAGR FY23-25 (2 intervals)',cagr(8028.976,15774.741,2))
print('NI CAGR',cagr(1030.53,2871.672,2),'FCF/sh CAGR',cagr(o['FY23']['fcf_ps'],o['FY25']['fcf_ps'],2),'FCF CAGR',cagr(o['FY23']['fcf'],o['FY25']['fcf'],2))
print('basic sh CAGR',cagr(4738.841,4832.944,2),'diluted',cagr(4857.579,4907.352,2))
print('YE25 outstanding',3833.072934+1022.600698)
cum_ocf=sum(v['ocf'] for v in fy.values());cum_ni=sum(v['ni'] for v in fy.values())
print('3yr OCF',cum_ocf,'NI',cum_ni,'ratio',cum_ocf/cum_ni)
print('FY25 ROE on avg equity',2871.672/((7647.076+11321.562)/2))
q={'Q4_25':894.8,'Q1_26':871.4,'Q2_26':1061.1,'Q3_26':1091.6}
ttm=sum(q.values());print('TTM NI (managerial=IFRS where both given)',ttm,'9M26',871.4+1061.1+1091.6)
print('equity cross-check YE25 + 9M NI',11321.562+871.4+1061.1+1091.6,'vs 14345 (aggregator)')
print('Q3 rev USD yoy',6258.5/4317.2-1,'NI yoy',1091.6/782.7-1,'FXN 37%/31% -> implied BRL/FX tailwind rev',1.4496/1.37-1,'NI',1.3947/1.31-1)
print('9M26 managerial rev',5315.5+5875.7+6258.5)
print('Q3 cost of credit / rev',1788.7/6258.5,'cost of credit yoy',1788.7/1035.8-1,'opex yoy',845.8/577.2-1)
print('write-offs FY25 cards+loans',1852.246+1399.958,'FY24 cards',1374.040,'FY23 cards',935.283,'(loans FY24/23 cut off)')
print('FY25 writeoffs / YE25 credit portfolio 32.7bn',(1852.246+1399.958)/32700)
print('coverage check allowance YE25 cards+loans',3528.001+1493.995)
print('interest coverage Q3 IFRS PBT basis',(1350.3+1473.8)/1473.8,'managerial EBT basis',(1743.4+1473.8)/1473.8)
print('tax: IFRS ETR Q3',258.7/1350.3,'managerial',651.9/1743.4)
print('shares: price 12.23 x 4907.352M =',12.23*4907.352/1000,'bn; P/B vs 14,345',12.23*4907.352/14345)
print('P/E trailing TTM NI/dil',12.23/(ttm/4907.352),'fwd 0.84',12.23/0.84,'FCF yield FY25',fy and o['FY25']['fcf']/(12.23*4907.352),'P/FCF',12.23*4907.352/o['FY25']['fcf'])
json.dump(o,open('/home/claude/hedgefund/research/_calc/2026-12-11-nu-fin.json','w'),indent=1)
