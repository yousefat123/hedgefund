"""META financials, 2026-12-11. All inputs filed ($M unless noted): Q4'25/FY25 release (2026-01-28), FY23 release (2024-01),
Q1/Q2/Q3'26 releases, Q3'26 10-Q (period 2026-09-30), FY25 10-K Note 13 (interest). Retrieved 2026-12-10/11."""
FY = {  # FY23, FY24, FY25
 'rev':[134902,164501,200966],'cogs':[25959,30161,36175],'opinc':[46751,69380,83276],'ni':[39098,62360,60458],
 'ocf':[71113,91328,115800],'ppe':[27266,37256,69691],'fl':[1058,1969,2524],'fcf':[43010,52103,43585],
 'sbc':[14027,16690,20427],'da':[11178,15498,18616],'dsh':[2629,2614,2574],'tax':[8330,8303,25474],'int_oth':[677,1283,2656],
 'intexp':[446,715,1165]}
Q = {  # Q4'25, Q1'26, Q2'26, Q3'26
 'rev':[59893,56311,60801,64601],'opinc':[24745,22872,18775,12988],'ni':[22768,26773,15848,9860],
 'ocf':[36214,32226,31862,32786],'ppe':[21383,18997,30116,33942],'fl':[754,843,962,964],
 'sbc':[5890,6032,7658,7363],'da':[5411,5999,6356,7154],'fcf':[14077,12386,784,-2120]}
for i in range(4): assert abs(Q['ocf'][i]-Q['ppe'][i]-Q['fl'][i]-Q['fcf'][i])<=2,(i)
for i in range(1,3): assert abs(FY["ocf"][i]-FY["ppe"][i]-FY["fl"][i]-FY["fcf"][i])<=2,(i)
print("FY23 bridge: 71113-27266-1058 =",71113-27266-1058,"vs reported FCF 43010 (diff 221 = proceeds from P&E sales, in Meta definition)")
ttm=lambda k: sum(Q[k])
R=ttm('rev'); print("TTM rev",R,"TTM op",ttm('opinc'),"TTM NI",ttm('ni'),"TTM OCF",ttm('ocf'),"TTM FCF",ttm('fcf'),"TTM SBC",ttm('sbc'),"TTM D&A",ttm('da'))
# check vs 9M
print("9M check FCF",sum(Q['fcf'][1:]),"(filed 11,049)  9M OCF",sum(Q['ocf'][1:]),"(96,873)")
R_prev=48385+141073; print("TTM Sep-25 rev",R_prev,"TTM YoY %.1f%%"%(100*(R/R_prev-1)))
fcf_ttm=ttm('fcf'); sbc=ttm('sbc'); print("TTM FCF margin %.1f%%  FCF after SBC %d (%.1f%%)"%(100*fcf_ttm/R,fcf_ttm-sbc,100*(fcf_ttm-sbc)/R))
print("SBC%% rev: FY23 %.1f FY24 %.1f FY25 %.1f TTM %.1f"%tuple(100*s/r for s,r in zip(FY['sbc']+[sbc],FY['rev']+[R])))
print("FCF margin FY: ",["%.1f"%(100*f/r) for f,r in zip(FY['fcf'],FY['rev'])])
print("FCF after SBC FY:",[f-s for f,s in zip(FY['fcf'],FY['sbc'])])
print("Op margin FY:",["%.1f"%(100*o/r) for o,r in zip(FY['opinc'],FY['rev'])],"TTM %.1f"%(100*ttm('opinc')/R))
gm=[100*(1-c/r) for c,r in zip(FY['cogs'],FY['rev'])]; cogs_ttm=36175+34917-25269
print("GM FY",["%.2f"%g for g in gm],"avg %.2f"%(sum(gm)/3),"TTM %.2f"%(100*(1-cogs_ttm/R)),"diff %.2f"%(100*(1-cogs_ttm/R)-sum(gm)/3))
print("Rev CAGR FY23-25 %.1f%%"%(100*((FY['rev'][2]/FY['rev'][0])**.5-1)))
fps=[f/s for f,s in zip(FY['fcf'],FY['dsh'])]; print("FCF/sh",["%.2f"%x for x in fps],"CAGR FY23-25 %.1f%%"%(100*((fps[2]/fps[0])**.5-1)))
print("FCF CAGR FY23-25 %.1f%%"%(100*((43585/43010)**.5-1)))
print("diluted sh CAGR FY23-25 %.2f%%/yr"%(100*((2574/2629)**.5-1)))
print("OCF/NI FY23-25 %.2f"%(sum(FY['ocf'])/sum(FY['ni'])), "cum OCF",sum(FY['ocf']),"cum NI",sum(FY['ni']))
# TTM EPS
eps_gaap=23.49+20.44-14.62; print("TTM GAAP EPS %.2f"%eps_gaap)
core_cs=eps_gaap-3.13+3.57; print("TTM core EPS (company-given Q1 tax benefit -3.13, Q3 charge +3.57) %.2f"%core_cs)
q2pre=(2400+1180)/2566; print("Q2 legal+severance pre-tax/sh %.2f (not tax-effected; upper bound add-back) -> %.2f"%(q2pre,core_cs+q2pre))
# one-offs in op income
oneoff=9890+2400; print("TTM op inc ex legal 12,290: %d margin %.1f%%; ex legal+severance: %d (%.1f%%)"%(ttm('opinc')+oneoff,100*(ttm('opinc')+oneoff)/R,ttm('opinc')+oneoff+1180,100*(ttm('opinc')+oneoff+1180)/R))
# Balance sheet / ROIC
bs={'FY23':dict(eq=153168,debt=18385,lease=1623+17226,cash=65403),'FY24':dict(eq=182637,debt=28826,lease=1942+18292,cash=77815),
    'FY25':dict(eq=217243,debt=58744,lease=2213+22940,cash=81592),'Q3_26':dict(eq=272386,debt=80922+2747,lease=2522+28651,cash=82449)}
tax={'FY23':8330/(46751+677),'FY24':8303/(69380+1283),'FY25':(25474-15930)/(83276+2656)}
pretax_ttm=24745+609+53509; tax['TTM']=(2586+1028+8030)/pretax_ttm
opi={'FY23':46751,'FY24':69380,'FY25':83276,'Q3_26':ttm('opinc')}
tk={'FY23':'FY23','FY24':'FY24','FY25':'FY25','Q3_26':'TTM'}
for k,v in bs.items():
    ic=v['eq']+v['debt']+v['lease']-v['cash']; n=opi[k]*(1-tax[tk[k]]); print("%s IC %d NOPAT %d tax %.1f%% ROIC(end IC) %.1f%%"%(k,ic,n,100*tax[tk[k]],100*n/ic))
ic25=217243+58744+25153-81592; icq3=272386+83669+31173-82449
print("TTM ROIC on avg(FY25,Q3'26) IC %.1f%%"%(100*opi['Q3_26']*(1-tax['TTM'])/((ic25+icq3)/2)))
ebitda=ttm('opinc')+ttm('da'); nd=83669-82449
print("EBITDA TTM",ebitda,"net debt (ex leases)",nd,"ND/EBITDA %.3f"%(nd/ebitda),"incl op leases %.2f"%((nd+31173)/ebitda))
print("Interest cover FY25 %.1fx (EBIT 83,276 / int exp 1,165); FY24 %.0fx"%(83276/1165,69380/715))
# off-balance sheet
lnc=355730; rvg=41493; fund=3703; comm=454520; mc=651.17*2573
for lab,x in (("leases not commenced+RVG+VIE funding",lnc+rvg+fund),("excl RVG",lnc+fund),("incl non-cancelable commitments too",lnc+rvg+fund+comm)):
    print("%s: %.0fB = %.1f%% of mcap %.0fB"%(lab,x/1e3,100*x/mc,mc/1e3))
# pre-profit check & forward FCF
capex9=83055+2769; print("9M26 capex incl FL",capex9,"; guide FY 135-145k => Q4 implied",135000-capex9,145000-capex9)
for q4ocf in (30000,35000,40000):
    print("Q4 OCF %d -> Q4 FCF %d..%d ; FY26 FCF %d..%d"%(q4ocf,q4ocf-(145000-capex9),q4ocf-(135000-capex9),11049+q4ocf-(145000-capex9),11049+q4ocf-(135000-capex9)))
print("TTM FCF if Q4'26 FCF = -15B: %d"%(Q['fcf'][1]+Q['fcf'][2]+Q['fcf'][3]-15000))
