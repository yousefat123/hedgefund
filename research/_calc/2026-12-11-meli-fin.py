# MELI financials; all inputs from filings ($M). Sources in report.
FY={2022:dict(rev=10537,oi=1034,ni=482,ocf=2940,capex=454,loans=1701,sh=51.335621),
    2023:dict(rev=15107,cogs=7517,prov=1050,oi=2207,ni=987,ocf=5140,capex=509,loans=2047,adjfcf=1439,ltrp=167,sh=51.006860),
    2024:dict(rev=20777,cogs=11200,prov=1858,oi=2631,ni=1911,ocf=7918,capex=860,loans=4688,adjfcf=1215,ltrp=261,sh=50.697428),
    2025:dict(rev=28893,cogs=16035,prov=3091,oi=3201,ni=1997,ocf=12116,capex=1343,loans=6659,adjfcf=1481,ltrp=303,sh=50.697320)}
M9_26=dict(rev=29764,gp=12405,prov=3862,oi=1970,ni=1331,ocf=8687,capex=1215,loans=6212,adjfcf=443,ltrp=235,int=185)
M9_25=dict(rev=20134,gp=9074,prov=2108,oi=2312,ni=1438,ocf=6907,capex=916,loans=4586,adjfcf=718,ltrp=252)
Q3_26=dict(rev=10750,gp=4384,prov=1342,oi=676,ni=448,ltrp=70); Q3_25=dict(rev=7409,gp=3209,prov=815,oi=724,ni=421,ltrp=64)
Q2_26=dict(rev=None,oi=683,ni=466)  # rev only '$10.2B' rounded -> exact unknown
Q1_26=dict(oi=1970-683-676,ni=1331-466-448)
Q4_25=dict(rev=28893-20134,oi=3201-2312,ni=1997-1438,adjfcf=1481-718)
print("Q4'25 derived",Q4_25,"Q1'26 derived",Q1_26,"Q1+Q2'26 rev derived",29764-10750)
T={}
for k in ['rev','oi','ni','ocf','capex','loans','adjfcf','ltrp']:
    T[k]=FY[2025][k]-M9_25[k]+M9_26[k]
T['gp']=(28893-16035)-9074+12405
print("TTM",T)
print("TTM margins: GM %.1f OM %.1f NI %.1f"%(T['gp']/T['rev']*100,T['oi']/T['rev']*100,T['ni']/T['rev']*100))
rep=T['ocf']-T['capex']; exc=rep-T['loans']
print("FCF reported (OCF-capex) TTM",rep,"%.1f%%"%(rep/T['rev']*100))
print("FCF ex-credit-growth (OCF-capex-dLoans) TTM",exc,"%.1f%%"%(exc/T['rev']*100))
print("FCF company-adjusted TTM",T['adjfcf'],"%.1f%%"%(T['adjfcf']/T['rev']*100))
aft=T['adjfcf']-T['ltrp']; print("adj FCF after LTRP accrual",aft,"%.1f%%"%(aft/T['rev']*100))
for y in (2023,2024,2025):
    f=FY[y]; gm=(f['rev']-f['cogs'])/f['rev']
    print(y,"GM %.1f OM %.1f rep FCF %d (%.1f%%) exCredit %d adj %d LTRP%% %.2f"%(gm*100,f['oi']/f['rev']*100,f['ocf']-f['capex'],(f['ocf']-f['capex'])/f['rev']*100,f['ocf']-f['capex']-f['loans'],f['adjfcf'],f['ltrp']/f['rev']*100))
gm3=sum((FY[y]['rev']-FY[y]['cogs'])/FY[y]['rev'] for y in (2023,2024,2025))/3
print("3y avg GM %.1f ; TTM GM diff %.1f pts"%(gm3*100,T['gp']/T['rev']*100-gm3*100))
print("Rev CAGR FY22-25 %.1f%%"%(((28893/10537)**(1/3)-1)*100),"9M YoY %.1f%%"%((29764/20134-1)*100),"Q3 YoY %.1f%%"%((10750/7409-1)*100))
print("exCredit FCF CAGR FY22-25 %.1f%%"%((((12116-1343-6659)/(2940-454-1701))**(1/3)-1)*100), "adjFCF FY23-25 2y CAGR %.1f%%"%(((1481/1439)**.5-1)*100))
print("Share CAGR FY22-25 %.2f%%"%(((50.69732/51.335621)**(1/3)-1)*100))
print("V7: 3y cum OCF",sum(FY[y]['ocf'] for y in (2023,2024,2025)),"NI",sum(FY[y]['ni'] for y in (2023,2024,2025)),"ratio %.2f"%(sum(FY[y]['ocf'] for y in (2023,2024,2025))/sum(FY[y]['ni'] for y in (2023,2024,2025))))
print("Provision %% rev: FY23 %.1f FY24 %.1f FY25 %.1f 9M26 %.1f 9M25 %.1f Q3'26 %.1f"%(1050/15107*100,1858/20777*100,3091/28893*100,3862/29764*100,2108/20134*100,1342/10750*100))
# balance sheet
price=1462.01; sh=50.696802; mc=price*sh
cash=4162; st=3213; lt=1456; debt=13190; eq=8200
nd=debt-cash-st-lt
print("mktcap $M %.0f ; net debt (debt-cash-ST-LT inv) %d ; gross debt/TTM EBIT %.2f ; ND/EBIT %.2f"%(mc,nd,debt/T['oi'],nd/T['oi']))
nopat=T['oi']*(1-.255); ic=eq+debt-cash-st-lt
print("ROIC TTM %.1f%% (NOPAT %.0f / IC %.0f); ROE %.1f%% ; ROTCE %.1f%%"%(nopat/ic*100,nopat,ic,T['ni']/eq*100,T['ni']/(eq-172-11)*100))
print("EBIT/int 9M %.1f"%(1970/185))
print("TTM EPS %.2f P/E %.1f"%(T['ni']/sh,price/(T['ni']/sh)))
print("EV %.0f EV/Sales %.2f EV/adjFCF %.1f EV/exCredit %.1f EV/rep %.1f"%(mc+nd,(mc+nd)/T['rev'],(mc+nd)/T['adjfcf'],(mc+nd)/exc,(mc+nd)/rep))
print("FCF yield adj %.2f%% afterLTRP %.2f%% exCredit %.2f%% reported %.2f%%"%(T['adjfcf']/mc*100,aft/mc*100,exc/mc*100,rep/mc*100))
print("LTRP%% rev TTM %.2f"%(T['ltrp']/T['rev']*100))
off=1695+263+2116+441
print("commitments %d =%.1f%% mcap ; +buyer prot %.1f%% ; +card lines %.1f%%"%(off,off/mc*100,(off+9182)/mc*100,(off+9182+14892)/mc*100))
print("credit: gross loans 17884 vs 12508 (+%.0f%% YTD); allowance 4844 = %.1f%% of gross (Dec25 %.1f%%); past due %.1f%% (Dec25 %.1f%%); 9M write-offs 2180; NIMAL 19.7 vs 22.0"%((17884/12508-1)*100,4844/17884*100,3143/12508*100,5135/17884*100,3295/12508*100))
print("Debt: current 6909 vs cash+ST %d; +2y adj FCF %d"%(cash+st,cash+st+2*T['adjfcf']))
print("Q3 DCM margin 13.8 vs 18.8; 9M OM 6.6 vs 11.5; 9M NI/rev %.1f%%"%(1331/29764*100))
