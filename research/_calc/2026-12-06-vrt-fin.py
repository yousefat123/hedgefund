# VRT financials. All inputs from filings/releases (see report). $M.
q = { # Q4'25, Q1'26, Q2'26, Q3'26
 'rev':[2880.0,2649.5,3274.3,4312.8], 'cogs':[1758.6,1649.8,2039.4,2669.4],
 'op':[579.9,440.1,637.9,983.8], 'ni':[445.6,390.1,497.8,764.5],
 'ocf':[1004.9,766.8,1099.8,794.0], 'capex':[93.3,112.6,173.3,139.1],
 'sw':[1.7,1.4,1.2,2.7], 'sbc':[7.2,17.0,13.8,19.7]}
prior_rev=[2346.4,2036.0,2638.1,2675.8]
fy={'FY22':dict(rev=5691.5,cogs=4075.4,op=223.4,ni=76.6,ocf=-152.8,capex=100.0,sw=None,sbc=None),
    'FY23':dict(rev=6863.2,cogs=4462.7,op=872.2,ni=460.2,ocf=900.5,capex=127.9,sw=6.7,sbc=25.0,sh=386.23),
    'FY24':dict(rev=8011.8,cogs=5077.6,op=1367.4,ni=495.8,ocf=1319.3,capex=167.0,sw=17.1,sbc=34.6,sh=386.33),
    'FY25':dict(rev=10229.9,cogs=6514.7,op=1829.7,ni=1332.8,ocf=2113.8,capex=220.0,sw=6.4,sbc=45.9,sh=390.65)}
S=lambda k:sum(q[k])
ttm={k:S(k) for k in q}
print('TTM',{k:round(v,1) for k,v in ttm.items()})
print('TTM rev growth %.1f%%'%((ttm['rev']/sum(prior_rev)-1)*100))
for i,l in enumerate(['Q4-25','Q1-26','Q2-26','Q3-26']):
    fcf=q['ocf'][i]-q['capex'][i]-q['sw'][i]
    print(l,'GM %.1f OM %.1f FCF %.1f FCFm %.1f SBC%% %.2f'%((1-q['cogs'][i]/q['rev'][i])*100,q['op'][i]/q['rev'][i]*100,fcf,fcf/q['rev'][i]*100,q['sbc'][i]/q['rev'][i]*100))
print('Q YoY: Q4 %.1f Q1 %.1f Q2 %.1f Q3 %.1f'%tuple((a/b-1)*100 for a,b in zip(q['rev'],prior_rev)))
fcf_ttm=ttm['ocf']-ttm['capex']-ttm['sw']
print('TTM GM %.2f OM %.2f FCF %.1f margin %.1f; after SBC %.1f (%.1f%%)'%((1-ttm['cogs']/ttm['rev'])*100,ttm['op']/ttm['rev']*100,fcf_ttm,fcf_ttm/ttm['rev']*100,fcf_ttm-ttm['sbc'],(fcf_ttm-ttm['sbc'])/ttm['rev']*100))
# working capital normalization
wc_9m26=540.5; wc_fy25=339.3; wc_9m25=-166.7
wc_q4=wc_fy25-wc_9m25; wc_ttm=wc_q4+wc_9m26
fcf_norm=fcf_ttm-wc_ttm
print('WC Q4-25 %.1f, TTM WC %.1f -> normalized TTM FCF (ex all WC) %.1f margin %.1f%%; after SBC %.1f'%(wc_q4,wc_ttm,fcf_norm,fcf_norm/ttm['rev']*100,fcf_norm-ttm['sbc']))
for k,v in fy.items():
    fcf=v['ocf']-v['capex']-(v['sw'] or 0)
    v['fcf']=fcf
    print(k,'rev %.1f GM %.1f OM %.1f FCF %.1f m %.1f NI %.1f'%(v['rev'],(1-v['cogs']/v['rev'])*100,v['op']/v['rev']*100,fcf,fcf/v['rev']*100,v['ni']),'SBC%%',None if not v['sbc'] else round(v['sbc']/v['rev']*100,2))
print('FY22 FCF (OCF-capex, sw n/a) =',fy['FY22']['ocf']-fy['FY22']['capex'])
cagr=lambda a,b,n:(b/a)**(1/n)-1
print('Rev CAGR FY22-25 %.1f%%; FY23-25 %.1f%%'%(cagr(fy['FY22']['rev'],fy['FY25']['rev'],3)*100,cagr(fy['FY23']['rev'],fy['FY25']['rev'],2)*100))
f23=fy['FY23']['fcf']/fy['FY23']['sh'];f25=fy['FY25']['fcf']/fy['FY25']['sh']
print('FCF/sh FY23 %.2f FY25 %.2f 2yr CAGR %.1f%%'%(f23,f25,cagr(f23,f25,2)*100))
# mid-cycle (FY22-FY25, 4 yrs; 5yr not obtained)
oms=[fy[k]['op']/fy[k]['rev'] for k in ['FY22','FY23','FY24','FY25']]
fms=[(fy['FY22']['ocf']-fy['FY22']['capex'])/fy['FY22']['rev']]+[fy[k]['fcf']/fy[k]['rev'] for k in ['FY23','FY24','FY25']]
print('Mid-cycle op margin avg FY22-25 %.1f%%, FCF margin avg %.1f%%'%(sum(oms)/4*100,sum(fms)/4*100), [round(x*100,1) for x in oms],[round(x*100,1) for x in fms])
gm3=sum(1-fy[k]['cogs']/fy[k]['rev'] for k in ['FY23','FY24','FY25'])/3
print('GM 3yr avg %.2f, TTM GM %.2f, delta %.2f pts'%(gm3*100,(1-ttm['cogs']/ttm['rev'])*100,((1-ttm['cogs']/ttm['rev'])-gm3)*100))
# EBITDA
dep=97.1-70.9+106.7; am=211.5-149.4+224.7
ebitda=ttm['op']+dep+am
print('TTM dep %.1f amort %.1f EBITDA(GAAP op + D&A) %.1f'%(dep,am,ebitda))
# balance sheet 9/30/26
cash=3512.9;sti=198.8;debt=2928.5
nc=cash+sti-debt; uig=1450.0
print('Net cash 9/30: %.1f; pro forma after UIG $1.45B: %.1f; PF ND/EBITDA %.2fx'%(nc,nc-uig,-(nc-uig)/ebitda))
# interest
net_int=16.7+(-4.4)+17.4+6.4
gross_coupon=2100*0 + 600*.0485+500*.0565+500*.058+500*.0595+850*.04125
print('TTM net interest %.1f; coverage (net) %.1fx; annual coupon on notes ~%.1f -> coverage %.1fx'%(net_int,ttm['op']/net_int,gross_coupon,ttm['op']/gross_coupon))
# OCF/NI 3yr
ocf3=sum(fy[k]['ocf'] for k in ['FY23','FY24','FY25']);ni3=sum(fy[k]['ni'] for k in ['FY23','FY24','FY25'])
print('3yr OCF %.1f NI %.1f ratio %.2f'%(ocf3,ni3,ocf3/ni3))
# ROIC
tax_ttm=(409.1-291.5+400.7)/(1741.9-1178.7+2053.1)
nopat=ttm['op']*(1-tax_ttm)
ic_930=5502.0+debt-(cash+sti); ic_pf=ic_930+uig
ic_1225=3941.3+2913.0-(1728.4+99.5); ic_1224=2434.3+2907.2-1227.6
print('tax %.1f%% NOPAT %.1f IC 9/30 %.1f PF %.1f ROIC TTM %.1f%% (PF %.1f%%)'%(tax_ttm*100,nopat,ic_930,ic_pf,nopat/ic_930*100,nopat/ic_pf*100))
mid_om=sum(oms)/4
print('mid-cycle ROIC (4yr avg OM on TTM sales, 21%% tax) PF IC: %.1f%%'%(ttm['rev']*mid_om*0.79/ic_pf*100))
print('ROIC FY24 %.1f%% (tax 35.2%%) FY25 %.1f%% (23.5%%)'%(1367.4*(1-.352)/ic_1224*100,1829.7*(1-.235)/ic_1225*100))
# share count
print('diluted share chg FY23->Q3-26 per yr %.2f%%; FY23->FY25 %.2f%%'%(((392.7/386.23)**(1/2.75)-1)*100,((390.65/386.23)**.5-1)*100))
# market data
px=191.54; sh=392.7; mc=px*sh
ev=mc-(nc-uig); ev2=ev+239.6+29.1
print('mcap %.0f EV(PF) %.0f EV incl recorded earnouts %.0f'%(mc,ev,ev2))
print('EV/Sales TTM %.2f, EV/FCF reported %.1f, normalized %.1f, EV/EBITDA %.1f'%(ev/ttm['rev'],ev/fcf_ttm,ev/fcf_norm,ev/ebitda))
print('FCF yld reported %.2f%% normalized %.2f%% norm after SBC %.2f%% FY25 %.2f%%'%(fcf_ttm/mc*100,fcf_norm/mc*100,(fcf_norm-ttm['sbc'])/mc*100,fy['FY25']['fcf']/mc*100))
print('P/E TTM GAAP: NI TTM %.1f EPS-ish %.2f -> %.1fx'%(ttm['ni'],ttm['ni']/sh,px/(ttm['ni']/sh)))
print('Fwd P/E on 2027E cons 9.91: %.1fx; on FY26 guide 7.15: %.1fx; vs 5y avg 27x (aggregator avg): %.0f%%'%(px/9.91,px/7.15,(px/9.91/27-1)*100))
print('Off-BS: guarantees 415.2 + UIG earnout max 1150 =%.1f -> %.2f%% of mcap (purchase obligations NOT located)'%(415.2+1150,(415.2+1150)/mc*100))
print('Off high: 376.23 -> %.1f%%'%((px/376.23-1)*100))
