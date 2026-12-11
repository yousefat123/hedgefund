# ADBE financials. All $M. Sources: FY26 Q4 8-K ex99.1 (filed 2026-12-09), 10-Q Q1/Q2/Q3 FY26, 10-K FY25. retrieved 2026-12-10/11
rev   = {'FY23':19409,'FY24':21505,'FY25':23769,'FY26':26642}
gp    = {'FY23':17055,'FY24':19147,'FY25':21218,'FY26':23687}
opi   = {'FY23':6650,'FY24':6741,'FY25':8706,'FY26':9428}
ni    = {'FY23':5428,'FY24':5560,'FY25':7130,'FY26':7293}
ocf   = {'FY23':7302,'FY24':8056,'FY25':10031,'FY26':7646+2802}   # FY26 = 9M (10-Q) + Q4 (8-K)
capex = {'FY23':360,'FY24':183,'FY25':179,'FY26':180+50}
sbc   = {'FY23':1718,'FY24':1833,'FY25':1942,'FY26':1582+520}     # cash-flow-statement SBC
dil   = {'FY23':459,'FY24':450,'FY25':427,'FY26':399}
equity= {'FY24':14105,'FY25':11623,'FY26':12161}
debt  = {'FY24':5628,'FY25':6210,'FY26':6092}
cash  = {'FY24':7886,'FY25':6595,'FY26':4726+1221}
tax_rate_FY26 = 2100/9393
# quarters FY26: Q1 Q2 Q3 Q4
q_rev=[6398,6618,6760,6866]; q_gp=[5734,5903,5997,None]; q_op=[2418,2238,2354,2418]; q_ni=[1889,1712,1827,1865]
q_ocf=[2958,5123-2958,7646-5123,2802]; q_cx=[37,95-37,180-95,50]; q_sbc=[509,1043-509,1582-1043,520]
print("Q rev",q_rev,"sum",sum(q_rev))
print("Q4 FY25 rev 6194 -> Q4 YoY %.1f%%"%((6866/6194-1)*100), " Q3 YoY %.1f%%"%((6760/5988-1)*100))
for i,(o,c,s) in enumerate(zip(q_ocf,q_cx,q_sbc),1):
    print(f"Q{i} OCF {o} capex {c} FCF {o-c} margin {(o-c)/q_rev[i-1]*100:.1f}%  FCF-SBC {o-c-s} ({(o-c-s)/q_rev[i-1]*100:.1f}%) opm {q_op[i-1]/q_rev[i-1]*100:.1f}%")
print("sum q_ocf",sum(q_ocf),"sum q_op",sum(q_op),"FY op",opi['FY26'])
yrs=['FY23','FY24','FY25','FY26']
for y in yrs:
    fcf=ocf[y]-capex[y]; fa=fcf-sbc[y]
    print(y,f"rev {rev[y]} gm {gp[y]/rev[y]*100:.1f}% opm {opi[y]/rev[y]*100:.1f}% FCF {fcf} ({fcf/rev[y]*100:.1f}%) FCF-SBC {fa} ({fa/rev[y]*100:.1f}%) SBC% {sbc[y]/rev[y]*100:.1f} FCF/sh {fcf/dil[y]:.2f} FCFa/sh {fa/dil[y]:.2f} dil {dil[y]}")
for y,p in zip(yrs[1:],yrs[:-1]): print(y,"rev growth %.1f%%"%((rev[y]/rev[p]-1)*100))
cagr=lambda a,b,n:(b/a)**(1/n)-1
print("rev CAGR FY23-26 %.2f%%"%(cagr(rev['FY23'],rev['FY26'],3)*100))
f=lambda y:ocf[y]-capex[y]
print("FCF/sh CAGR %.1f%%  FCFa/sh CAGR %.1f%%"%(cagr(f('FY23')/dil['FY23'],f('FY26')/dil['FY26'],3)*100, cagr((f('FY23')-sbc['FY23'])/dil['FY23'],(f('FY26')-sbc['FY26'])/dil['FY26'],3)*100))
print("share CAGR %.2f%%"%(cagr(dil['FY23'],dil['FY26'],3)*100))
print("GM 3yr avg FY24-26 %.2f vs FY26 %.2f"%(sum(gp[y]/rev[y] for y in yrs[1:])/3*100, gp['FY26']/rev['FY26']*100))
# ROIC: NOPAT at actual FY26 tax rate and at notional 21%; IC = equity + debt - cash&STI (year-end)
for y in ['FY24','FY25','FY26']:
    ic=equity[y]+debt[y]-cash[y]
    print(y,"IC",ic,"ROIC@21%% %.1f%%"%(opi[y]*0.79/ic*100))
ic26=equity['FY26']+debt['FY26']-cash['FY26']
print("ROIC FY26 at actual tax %.1f%% : %.1f%%"%(tax_rate_FY26*100, opi['FY26']*(1-tax_rate_FY26)/ic26*100))
# cash conversion 3yr cumulative FY24-26
print("OCF/NI FY24-26 %.2f"%(sum(ocf[y] for y in yrs[1:])/sum(ni[y] for y in yrs[1:])))
# EBITDA FY26: op inc + D&A (9M 582 + Q4 228)
da=582+228; ebitda=opi['FY26']+da
nd=debt['FY26']-cash['FY26']
print("EBITDA",ebitda,"net debt",nd,"ND/EBITDA %.3f"%(nd/ebitda),"int cov %.1fx"%(opi['FY26']/260))
# deferred revenue change FY26 (balance sheet): current 7350 vs 6905, LT 102 vs 125
ddr=(7350+102)-(6905+125); print("delta deferred rev",ddr)
fcf26=f('FY26'); fa26=fcf26-sbc['FY26']; print("FCF26",fcf26,"after SBC",fa26,"normalized ex deferred rev",fa26-ddr)
print("debt maturities FY27 1350 + CP 250 =",1600,"vs cash+STI",cash['FY26'])
