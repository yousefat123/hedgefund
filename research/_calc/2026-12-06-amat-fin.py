# AMAT financials. $M unless noted. Sources in report (8-K 2026-11-12 EX-99.1; 10-K FY25; 10-Q Q3 FY26; FY22 8-K).
FY={ # rev, GP, opinc(GAAP), NI, OCF, capex, SBC, dil shares, int exp
 'FY21':dict(rev=23063,gp=None,oi=6889,ni=5888,ocf=5442,cx=668,sbc=346,sh=919,ie=None),
 'FY22':dict(rev=25785,gp=None,oi=7788,ni=6525,ocf=5399,cx=787,sbc=413,sh=877,ie=None),
 'FY23':dict(rev=26517,gp=12384,oi=7654,ni=6856,ocf=8700,cx=1106,sbc=490,sh=845,ie=238),
 'FY24':dict(rev=27176,gp=12897,oi=7867,ni=7177,ocf=8677,cx=1190,sbc=577,sh=834,ie=247),
 'FY25':dict(rev=28368,gp=13808,oi=8289,ni=6998,ocf=7958,cx=2260,sbc=668,sh=808,ie=269),
 'FY26':dict(rev=34446,gp=None,oi=11087,ni=10088,ocf=8868,cx=2672,sbc=719,sh=799,ie=274),
}
FY['FY26']['gp']=round(34446*0.500) # release states GAAP GM 50.0%; Q-sum GP = 11,968 (9mo,10-Q)+5,251(Q4 SA) = 17,219 -> 50.0%
FY['FY26']['gp']=11968+5251
GM22,GM21=0.465,0.473
print("FY | rev | growth | GM | OpM | FCF | FCF% | FCF-SBC% | SBC% | FCF/sh | FCF-SBC/sh")
prev=None
for k,v in FY.items():
    fcf=v['ocf']-v['cx']; v['fcf']=fcf
    gm=(v['gp']/v['rev']) if v['gp'] else (GM21 if k=='FY21' else GM22)
    v['gm']=gm; v['om']=v['oi']/v['rev']; v['fm']=fcf/v['rev']; v['fsm']=(fcf-v['sbc'])/v['rev']
    g=(v['rev']/prev-1) if prev else float('nan'); prev=v['rev']
    print(f"{k} {v['rev']:>6} {g*100:6.1f}% GM {gm*100:5.1f}% OpM {v['om']*100:5.1f}% FCF {fcf:>6} {v['fm']*100:5.1f}% {v['fsm']*100:5.1f}% SBC {v['sbc']/v['rev']*100:4.1f}% FCF/sh {fcf/v['sh']:.2f} FCFSBC/sh {(fcf-v['sbc'])/v['sh']:.2f}")
five=['FY22','FY23','FY24','FY25','FY26']
avg=lambda key:sum(FY[k][key] for k in five)/5
print("\n5y (FY22-26) avg: GM %.1f%%, OpM %.1f%%, FCF%% %.1f%%, FCF-SBC%% %.1f%%"%(avg('gm')*100,avg('om')*100,avg('fm')*100,avg('fsm')*100))
print("peak: FY26 OpM %.1f%%, Q4 FY26 GAAP OpM 35.1%%"%(FY['FY26']['om']*100))
print("3y rev CAGR FY23->26: %.2f%%; 5y FY21->26: %.2f%%"%(((34446/26517)**(1/3)-1)*100,((34446/23063)**(1/5)-1)*100))
f26,f23=FY['FY26'],FY['FY23']
print("FCF/sh CAGR FY23->26: %.2f%%; FCF-SBC/sh: %.2f%%"%((((f26['fcf']/799)/(f23['fcf']/845))**(1/3)-1)*100,(((f26['fcf']-719)/799/((f23['fcf']-490)/845))**(1/3)-1)*100))
print("share CAGR 3y (845->799): %.2f%%"%(((799/845)**(1/3)-1)*100))
print("TTM rev growth: %.1f%%"%((34446/28368-1)*100))
# balance sheet 2026-10-25
cash=7239;sti=2100;lti=4756;debt=1299+5233
ci=cash+sti+lti; nc=ci-debt
ebitda=11087+571
print("\ncash+inv %d debt %d net cash %d; EBITDA %d; int cov %.1fx"%(ci,debt,nc,ebitda,11087/274))
ocf3=8677+7958+8868; ni3=7177+6998+10088
print("3y OCF/NI FY24-26: %d/%d = %.2f ; (ex strategic-inv gains: FY26 NI GAAP 10,088 vs non-GAAP 10,301)"%(ocf3,ni3,ocf3/ni3))
# ROIC FY26
pretax=11087-274+724; tax=1449; tr=tax/pretax
nopat=11087*(1-tr)
ic_end=26106+debt-ci; ic_beg=20415+6555-12900
gic_end=26106+debt; gic_beg=20415+6555
print("pretax %d tax rate %.1f%% NOPAT %.0f"%(pretax,tr*100,nopat))
print("ROIC net-of-cash avg IC %.0f -> %.1f%% ; gross IC (eq+debt) avg %.0f -> %.1f%%"%((ic_end+ic_beg)/2,nopat/((ic_end+ic_beg)/2)*100,(gic_end+gic_beg)/2,nopat/((gic_end+gic_beg)/2)*100))
# WC-normalised FCF
print("FY26 FCF 6196; FCF-SBC 5477; WC change -1936 -> FCF ex-WC %d; FCF-SBC ex-WC %d"%(6196+1936,5477+1936))
# commitments
obs=10600+565; px=322.04; sh=798; mc=px*sh
print("mcap %.0f; EV %.0f; purchase oblig+leases %d = %.1f%% of mcap"%(mc,mc+debt-ci,obs,obs/mc*100))
print("FCF yield TTM %.2f%% ; after SBC %.2f%% ; EV/FCF %.1fx ; after SBC %.1fx"%(6196/mc*100,5477/mc*100,(mc+debt-ci)/6196,(mc+debt-ci)/5477))
# TTM quarterly table
Q={'Q1 FY26 (Jan 25)':(7012,3435,None,1686,646,207),'Q2 FY26 (Apr 26)':(7910,3947,None,845,635,169),'Q3 FY26 (Jul 26)':(9115,4586,3075,3037,707,169),'Q4 FY26 (Oct 25)':(10409,5251,3658,3300,684,174)}
for k,(r,gp,oi,ocf,cx,sbc) in Q.items():
    print(f"{k}: rev {r} GM {gp/r*100:.1f}% OpM {(oi/r*100 if oi else float('nan')):.1f}% FCF {ocf-cx} ({(ocf-cx)/r*100:.1f}%) SBC {sbc/r*100:.1f}%")
prior={'Q1 FY25':7166,'Q2 FY25':7100,'Q3 FY25':7302,'Q4 FY25':6800}
for (k,(r,*_)),(pk,pr) in zip(Q.items(),prior.items()): print(k,"YoY %.1f%%"%((r/pr-1)*100))
print("Q1+Q2 FY26 GAAP op inc derived = 7,429-3,075 = %d (OpM %.1f%%)"%(7429-3075,(7429-3075)/(7012+7910)*100))
