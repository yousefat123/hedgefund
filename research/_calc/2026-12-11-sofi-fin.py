"""SOFI financials 2026-12-11. $M unless noted. Sources (all retrieved 2026-12-09..11 via cached copies):
 10-K FY2025 (filed 2026-02-17; sec.gov 000181887426000013) -> FY2023/24/25 income stmt, cash flow, shares, equity
 8-K Q3'26 release (000181887426000065), 10-Q Q3'26 (000181887426000070), 8-K Q1'26 (000181887426000020),
 8-K Q4'25 release (businesswire 2026-01-30). Quarter values marked (d) are DERIVED by subtraction from filed 9M/FY totals."""
import json
cagr=lambda a,b,n:(b/a)**(1/n)-1
# ---- fiscal years (10-K FY2025)
FY={2023:dict(rev=2122.789,ni=-300.742,pretax=-301.158,ocf=-7227.139,capex=111.409,sbc=271.216,dilsh=945.024,shout=975.862,eq=5234.612,intexp=789.327),
    2024:dict(rev=2674.859,ni=498.665,pretax=233.345,ocf=-1119.807,capex=154.265,sbc=246.152,dilsh=1101.390,shout=1095.358,eq=6525.134,intexp=1091.336),
    2025:dict(rev=3613.354,ni=481.320,pretax=525.857,ocf=-3742.458,capex=242.444,sbc=262.058,dilsh=1251.767,shout=1270.569,eq=10489.495,intexp=1156.243)}
# ---- 9M (10-Q Q3'26)
M26=dict(rev=3704.143,ni=564.312,pretax=721.693,ocf=-9217.592,capex=265.581,sbc=219.761,intexp=1074.052,prov=37.388)
M25=dict(rev=2588.303,ni=307.771,pretax=340.525,ocf=-2751.280,capex=176.047,sbc=193.481,intexp=846.101,prov=24.912)
# ---- quarters: (rev, ni, pretax)
Q={"Q4'24":(734.125,332.473,None),"Q1'25":(771.759,71.116,79.782),"Q3'25":(961.600,139.392,148.551),
   "Q4'25":(1025.051,173.549,FY[2025]['pretax']-M25['pretax']),"Q1'26":(1100.368,166.731,199.552),"Q2'26":(1218.676,156.592,M26['pretax']-199.552-317.832),
   "Q3'26":(1385.099,240.989,317.832)}
q2_25_rev=M25['rev']-771.759-961.600; q2_25_ni=M25['ni']-71.116-139.392
Q["Q2'25"]=(q2_25_rev,q2_25_ni,None)
assert abs(1100.368+1218.676+1385.099-M26['rev'])<0.01 and abs(166.731+156.592+240.989-M26['ni'])<0.01
print("tie-out Q1-Q3'26 vs 9M26 OK")
yoy={"Q4'25":("Q4'24"),"Q1'26":"Q1'25","Q2'26":"Q2'25","Q3'26":"Q3'25"}
print("\n== Last 4 quarters ==")
DER={"Q4'25":"(d)","Q2'26":"(d)"}
for q,p in yoy.items():
    r,n,pt=Q[q]; print(f"{q}: rev {r:,.1f} ({r/Q[p][0]-1:+.1%} YoY; PY {Q[p][0]:,.1f}) NI {n:,.1f} (PY {Q[p][1]:,.1f}) pretax {pt:,.1f} pretax margin {pt/r:.1%} {DER.get(q,'')}")
print("Q2'25 (d): rev %.1f NI %.1f ; Q4'25 OCF (d) %.1f"%(q2_25_rev,q2_25_ni,FY[2025]['ocf']-M25['ocf']))
# ---- TTM
T={k:FY[2025][k]-M25[k]+M26[k] for k in('rev','ni','pretax','ocf','capex','sbc','intexp')}
PT_rev=Q["Q4'24"][0]+M25['rev']
print(f"\nTTM (Q4'25-Q3'26): rev {T['rev']:,.1f} (prior TTM {PT_rev:,.1f}, {T['rev']/PT_rev-1:+.1%}); NI {T['ni']:,.1f}; pretax {T['pretax']:,.1f} ({T['pretax']/T['rev']:.1%}); int exp {T['intexp']:,.1f}")
print(f"TTM OCF {T['ocf']:,.1f}; capex {T['capex']:,.1f}; literal FCF {T['ocf']-T['capex']:,.1f} = {(T['ocf']-T['capex'])/T['rev']:.0%} of rev; SBC (CF stmt) {T['sbc']:,.1f} = {T['sbc']/T['rev']:.1%} of rev, {T['sbc']/T['pretax']:.0%} of pretax, {T['sbc']/T['ni']:.0%} of NI")
print("\n== Fiscal years ==")
for y,v in FY.items():
    print(f"FY{y}: rev {v['rev']:,.1f} NI {v['ni']:,.1f} pretax {v['pretax']:,.1f} OCF {v['ocf']:,.1f} capex {v['capex']:,.1f} litFCF {v['ocf']-v['capex']:,.1f} ({(v['ocf']-v['capex'])/v['rev']:.0%}) SBC {v['sbc']:,.1f} ({v['sbc']/v['rev']:.1%}) dil sh {v['dilsh']:,.1f}")
print(f"Rev growth FY24 {FY[2024]['rev']/FY[2023]['rev']-1:+.1%}, FY25 {FY[2025]['rev']/FY[2024]['rev']-1:+.1%}; 2-yr CAGR FY23-25 {cagr(FY[2023]['rev'],FY[2025]['rev'],2):.1%} (3-yr CAGR needs FY2022: NOT pulled -> null)")
# ---- V7
cumO=sum(FY[y]['ocf'] for y in FY); cumN=sum(FY[y]['ni'] for y in FY)
print(f"\nV7: 3y cum OCF {cumO:,.1f} vs cum NI {cumN:,.1f} -> OCF/NI {cumO/cumN:.1f}x (negative OCF while NI positive => FIRES). TTM OCF/NI {T['ocf']/T['ni']:.1f}")
# ---- dilution
sh0=FY[2023]['shout']; sh1=1296.617325  # 9/30/26 cover/10-Q
yrs=2.75
print(f"\nShares out 12/31/23 {sh0:.1f}M -> 9/30/26 {sh1:.1f}M: {cagr(sh0,sh1,yrs):.2%}/yr over {yrs}y; ex the 57.75M Dec25/Jan26 offering {cagr(sh0,sh1-57.75466,yrs):.2%}/yr")
print(f"12/31/23->12/31/25 {cagr(sh0,FY[2025]['shout'],2):.2%}/yr; 9/30/25 1204.57 -> 9/30/26 {sh1/1204.570-1:+.1%}; wtd diluted FY24->FY25 {FY[2025]['dilsh']/FY[2024]['dilsh']-1:+.1%}")
# ---- returns
eq={"Q3'25":8779.963,"Q3'26":11295.137}; tbv={"Q3'25":7186.754,"Q4'25":8908.116,"Q1'26":9244.417,"Q3'26":9704.959}
roe=T['ni']/((eq["Q3'25"]+eq["Q3'26"])/2); rotce=T['ni']/((tbv["Q3'25"]+tbv["Q3'26"])/2)
print(f"\nTTM ROE {roe:.2%} (avg equity {(eq["Q3'25"]+eq["Q3'26"])/2:,.0f}); TTM ROTCE {rotce:.2%} (avg TBV {(tbv["Q3'25"]+tbv["Q3'26"])/2:,.0f}); company-stated Q3'26 ROTCE ~10%; CoE 12.5% -> spread {rotce-0.125:+.1%}")
print(f"FY2025 ROE (avg equity FY24/25) {FY[2025]['ni']/((FY[2024]['eq']+FY[2025]['eq'])/2):.2%}; FY2024 {FY[2024]['ni']/((FY[2023]['eq']+FY[2024]['eq'])/2):.2%}; FY2023 negative (NI<0)")
# ---- coverage
ebit=T['pretax']+T['intexp']; print(f"Interest coverage TTM (pretax+int)/int = {ebit/T['intexp']:.2f}x (all interest incl. deposits; not meaningful for a deposit-funded bank); 9M26 {(M26['pretax']+M26['intexp'])/M26['intexp']:.2f}x")
# ---- market
P=13.33; shout=1296.617; dil=1357.811
print(f"\nPrice 13.33 (2026-12-09 close, quiverquant). mcap basic {P*shout/1000:.1f}B; diluted {P*dil/1000:.1f}B")
print(f"P/TBV {P/7.48:.2f}x (TBV/sh 7.48 at 9/30/26); P/B {P/(11295.137/shout):.2f}x; trailing P/E (NI TTM/dil sh) {P/(T['ni']/dil):.1f}x; FY26 guide EPS 0.61 -> {P/0.61:.1f}x; FY27 guide/consensus 0.90 -> {P/0.90:.1f}x")
print(f"OBS: loans sold w/ repurchase obligations $17.1B vs mcap {17100/(P*shout):.0%}; accrued liability $13.7M = {13.7/(P*shout):.2%}")
print(f"Position: 500 sh x 13.33 = ${500*13.33:,.0f}; cost 500x14.10 = ${500*14.10:,.0f}; unrealised P&L ${500*(13.33-14.10):,.0f} ({13.33/14.10-1:+.1%})")
print(f"vs holdings.csv last 13.07 (11-25): {13.33/13.07-1:+.1%}")
json.dump(dict(T=T,roe=roe,rotce=rotce,cumO=cumO,cumN=cumN,cov=ebit/T['intexp'],dil_cagr=cagr(sh0,sh1,yrs)),open('/home/claude/hedgefund/research/_calc/2026-12-11-sofi-fin.json','w'))
