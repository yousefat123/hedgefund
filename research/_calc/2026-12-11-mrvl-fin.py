# MRVL financials. Inputs from filings (see research/2026-12-11-mrvl.md sources). $M.
PRICE=153.88  # close 2026-12-09 (quiverquant)
fy={ 'FY23':dict(rev=5919.6,op=238.0,ni=-163.5,ocf=1288.8,capex=206.2,sbc=552.4,dil=851.4),
     'FY24':dict(rev=5507.7,gp=2293.6,op=-567.7,ni=-933.4,ocf=1370.5,capex=336.3,sbc=609.8,dil=861.3),
     'FY25':dict(rev=5767.3,gp=2382.2,op=-720.3,ni=-885.0,ocf=1681.2,capex=284.6,sbc=597.4,dil=865.5),
     'FY26':dict(rev=8194.6,gp=4180.7,op=1322.9,ni=2670.1,ocf=1750.5,capex=354.1,sbc=590.8,dil=869.7)}
# quarters: Q4FY26, Q1FY27, Q2FY27, Q3FY27 (Q1 OCF/capex = 6M - Q2)
q={'Q4FY26':dict(rev=2218.7,gp=1147.9,op=404.4,ni=396.1,ocf=373.7,capex=114.3,sbc=143.0,int=50.8,tax=-14.5,pbt=381.6,ngp=1308.8,ngopex=517.0),
   'Q1FY27':dict(rev=2417.8,gp=1260.8,op=339.4,ni=34.5,ocf=1244.3-605.5,capex=282.4-126.7,sbc=207.6,int=52.8,tax=48.8,pbt=83.3,ngp=1423.8,ngopex=576.9),
   'Q2FY27':dict(rev=2739.3,gp=1455.6,op=459.7,ni=308.0,ocf=605.5,capex=126.7,sbc=326.2,int=61.6,tax=70.3,pbt=378.3,ngp=1614.0,ngopex=610.8),
   'Q3FY27':dict(rev=3155.2,gp=1667.3,op=643.9,ni=693.1,ocf=775.5,capex=181.5,sbc=299.4,int=62.4,tax=103.7,pbt=796.8,ngp=1843.0,ngopex=659.7)}
T=lambda k:sum(v[k] for v in q.values())
ttm={k:T(k) for k in ['rev','gp','op','ni','ocf','capex','sbc','int','tax','pbt','ngp','ngopex']}
ttm['fcf']=ttm['ocf']-ttm['capex']; ttm['fcf_sbc']=ttm['fcf']-ttm['sbc']
print("TTM",{k:round(v,1) for k,v in ttm.items()})
for k,v in q.items(): print(k,'rev',v['rev'],'GM%',round(v['gp']/v['rev']*100,1),'opm%',round(v['op']/v['rev']*100,1),'fcf',round(v['ocf']-v['capex'],1),'fcfm%',round((v['ocf']-v['capex'])/v['rev']*100,1),'sbc%',round(v['sbc']/v['rev']*100,1))
for k,v in fy.items():
    f=v['ocf']-v['capex']; print(k,'rev',v['rev'],'GM%',round(v.get('gp',0)/v['rev']*100,1),'opm%',round(v['op']/v['rev']*100,1),'fcf',round(f,1),'fcfm%',round(f/v['rev']*100,1),'fcf-sbc',round(f-v['sbc'],1),'sbc%',round(v['sbc']/v['rev']*100,1))
prev_ttm_rev=1817.4+5975.9
print("TTM rev growth %",round((ttm['rev']/prev_ttm_rev-1)*100,1))
print("rev CAGR FY23-26 %",round(((8194.6/5919.6)**(1/3)-1)*100,1))
print("FY27E rev (9M actual + Q4 guide mid)",8312.3+3900, "growth %",round(((8312.3+3900)/8194.6-1)*100,1))
print("TTM GM% GAAP",round(ttm['gp']/ttm['rev']*100,2),"nonGAAP",round(ttm['ngp']/ttm['rev']*100,2))
gm=[fy[k]['gp']/fy[k]['rev']*100 for k in ['FY24','FY25','FY26']]; print("GAAP GM 3y avg",round(sum(gm)/3,2),"diff",round(ttm['gp']/ttm['rev']*100-sum(gm)/3,2))
print("nonGAAP GM FY25 61.0 FY26 59.5 (FY24 not sourced) 2y avg",60.25,"diff",round(ttm['ngp']/ttm['rev']*100-60.25,2))
print("TTM op margin GAAP %",round(ttm['op']/ttm['rev']*100,1),"nonGAAP %",round((ttm['ngp']-ttm['ngopex'])/ttm['rev']*100,1))
print("FCF margin %",round(ttm['fcf']/ttm['rev']*100,1),"after SBC %",round(ttm['fcf_sbc']/ttm['rev']*100,1),"SBC % rev",round(ttm['sbc']/ttm['rev']*100,1))
# FCF/share CAGR FY23->FY26
f23=fy['FY23']['ocf']-fy['FY23']['capex']; f26=fy['FY26']['ocf']-fy['FY26']['capex']
a=(f26/869.7)/(f23/851.4); b=((f26-590.8)/869.7)/((f23-552.4)/851.4)
print("FCF/sh CAGR pre-SBC %",round((a**(1/3)-1)*100,1),"post-SBC %",round((b**(1/3)-1)*100,1))
# ROIC
tax_rate=ttm['tax']/ttm['pbt']; nopat=ttm['op']*(1-tax_rate)
ic_oct=19065.2+4964.7-3922.0; ic_jan=14308.4+(499.8+3970.8)-2638.8
print("eff tax",round(tax_rate*100,1),"NOPAT",round(nopat,1),"IC Oct",round(ic_oct,1),"IC Jan",round(ic_jan,1),"ROIC avgIC %",round(nopat/((ic_oct+ic_jan)/2)*100,1),"endIC %",round(nopat/ic_oct*100,1))
ic24=14831.4+4165.9-950.8; ic25=13427.0+4063.8-948.3
print("ROIC FY24 (endIC, no tax shield) %",round(-567.7/ic24*100,1),"FY26 %",round(1322.9*(1-376.5/3046.6)/ic_jan*100,1))
# balance
net_debt=4964.7-3922.0; print("net debt",round(net_debt,1),"face debt 4999.9 -> ",round(4999.9-3922.0,1))
da9=308.0+93.4; ebitda_lo=ttm['op']+da9; print("EBITDA (EBIT + D&A cf line, excl acquired-intangible amort) ",round(ebitda_lo,1),"ND/EBITDA",round(net_debt/ebitda_lo,2))
print("interest cov",round(ttm['op']/ttm['int'],1))
ocf3=sum(fy[k]['ocf'] for k in ['FY24','FY25','FY26']); ni3=sum(fy[k]['ni'] for k in ['FY24','FY25','FY26'])
print("3y OCF",ocf3,"NI",round(ni3,1),"ratio",round(ocf3/ni3,2))
# shares / mcap
dil=922.3; basic=878.2
print("mcap diluted",round(PRICE*dil/1000,1),"B ; basic",round(PRICE*basic/1000,1),"B")
mc=PRICE*dil; ev=mc+net_debt
print("EV",round(ev/1000,1),"EV/FCF",round(ev/ttm['fcf'],1),"EV/FCF post-SBC",round(ev/ttm['fcf_sbc'],1),"FCF yield %",round(ttm['fcf']/mc*100,2),"post-SBC %",round(ttm['fcf_sbc']/mc*100,2))
print("EV/Sales TTM",round(ev/ttm['rev'],1))
com=12091.2+1106.2+505.2; print("commitments",com,"% mcap",round(com/mc*100,1),"w/ 3.2B fee",round((com+3200)/mc*100,1),"w/ 5.8B",round((com+5800)/mc*100,1))
print("dil share CAGR FY23->Q3FY27 (3.75y) %",round(((922.3/851.4)**(1/3.75)-1)*100,2),"FY23->FY26 %",round(((869.7/851.4)**(1/3)-1)*100,2),"FY24->Q3FY27 (2.75y)",round(((922.3/861.3)**(1/2.75)-1)*100,2))
print("warrant FV/mcap %",round(8100/mc*100,1))
print("pro forma merger: LITE holders 33% FD -> new shares ~",round(dil*0.33/0.67,0),"M ; total ~",round(dil/0.67,0))
print("ADV$ 10-day avg M (shares x close)")
vol=[34094404,53485170,49655507,36056907,29088862,24282489,16860127,18498497]
cl=[144.93,153.67,153.92,161.45,151.91,146.71,146.79,153.88]
print(round(sum(v*c for v,c in zip(vol,cl))/len(vol)/1e6,0))
