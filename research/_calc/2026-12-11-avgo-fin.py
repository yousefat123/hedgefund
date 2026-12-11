# AVGO financials, $M. Sources: Q4 FY26 8-K Ex99 (SEC 0001730168-26-000089, retrieved 2026-12-11), Q3 FY26 8-K Ex99 + 10-Q (0001730168-26-000080),
# Q2 FY26 8-K Ex99, FY25 8-K (investors.broadcom.com), FY23 8-K Ex99 (0001730168-23-000093). Q1 FY26 = FY26 - Q2 - Q3 - Q4 (derived, cross-checked to 9M YTD in Q3 8-K).
FY=['FY22','FY23','FY24','FY25','FY26']
rev=dict(zip(FY,[33203,35819,51574,63887,106531]))
gp =dict(zip(FY,[22095,24690,32509,43294,73013]))
oi =dict(zip(FY,[14225,16207,13463,25484,54742]))
ni =dict(zip(FY,[11495,14082,5895,23126,45466]))
ocf=dict(zip(FY,[16736,18085,19962,27537,47239]))
cap=dict(zip(FY,[424,452,548,623,1958]))
sbc=dict(zip(FY,[1533,2171,5741,7568,8328]))   # cash-flow-statement SBC (FY24 IS 5,670)
dil=dict(zip(FY,[4230,4270,4778,4853,4883]))   # GAAP diluted wtd shares; FY22/23 = 423/427 x10 (10:1 split Jul-2024)
debt=dict(zip(FY,[39515,39229,67566,65136,57223]))
cash=dict(zip(FY,[12416,14189,9348,16178,28624]))
eq=dict(zip(FY,[22709,23988,67678,81292,112488]))
intx=dict(zip(FY,[1737,1622,3953,3210,3005]))
ngoi={'FY24':30736,'FY25':41997,'FY26':71400}
print("FY | rev g | GM | OM | FCF | FCFm | FCF-SBC m | SBC% | OCF/NI")
for i,y in enumerate(FY):
    f=ocf[y]-cap[y]; g=(rev[y]/rev[FY[i-1]]-1)*100 if i else float('nan')
    print(f"{y} {rev[y]:>8,} {g:6.1f}% GM {gp[y]/rev[y]*100:5.1f} OM {oi[y]/rev[y]*100:5.1f} FCF {f:>7,} {f/rev[y]*100:5.1f}% FCF-SBC {(f-sbc[y])/rev[y]*100:5.1f}% SBC {sbc[y]/rev[y]*100:4.1f}% OCF/NI {ocf[y]/ni[y]:.2f}")
print("Non-GAAP OM FY24/25/26:",[round(ngoi[y]/rev[y]*100,1) for y in ngoi])
# Quarters FY26
q={'Q2':dict(rev=22187,gp=15415,oi=10788,ni=9310,ocf=10493,cap=231,sbc=2092),
   'Q3':dict(rev=29591,gp=20456,oi=15955,ni=13088,ocf=14197,cap=532,sbc=2019),
   'Q4':dict(rev=35442,gp=23985,oi=19436,ni=15719,ocf=14289,cap=945,sbc=2041)}
q1={k:{'rev':rev,'gp':gp,'oi':oi,'ni':ni,'ocf':ocf,'cap':cap,'sbc':sbc}[k]['FY26']-sum(v[k] for v in q.values()) for k in ['rev','gp','oi','ni','ocf','cap','sbc']}
q={'Q1':q1,**q}
print("\nQ1 FY26 derived:",q1,"| check 9M rev 71,089 =",q1['rev']+22187+29591,"; 9M NI 29,747 =",q1['ni']+9310+13088,"; 9M OCF 32,950 =",q1['ocf']+10493+14197,"; 9M capex 1,013 =",q1['cap']+231+532)
qprev={'Q2':15004,'Q3':15952,'Q4':18015}
for k,v in q.items():
    f=v['ocf']-v['cap']; yo=(v['rev']/qprev[k]-1)*100 if k in qprev else float('nan')
    print(f"{k} FY26 rev {v['rev']:,} yoy {yo:.0f}% GM {v['gp']/v['rev']*100:.1f} OM {v['oi']/v['rev']*100:.1f} FCF {f:,} {f/v['rev']*100:.1f}% SBC% {v['sbc']/v['rev']*100:.1f}")
c=lambda a,b,n:((b/a)**(1/n)-1)*100
print("\nRev CAGR 3y FY23->26 %.1f%% ; TTM(=FY26) YoY %.1f%%"%(c(rev['FY23'],rev['FY26'],3),(rev['FY26']/rev['FY25']-1)*100))
fcf={y:ocf[y]-cap[y] for y in FY}
fps={y:fcf[y]/dil[y] for y in FY}; fsps={y:(fcf[y]-sbc[y])/dil[y] for y in FY}
print("FCF/sh FY23 %.2f FY26 %.2f CAGR %.1f%% ; after-SBC FCF/sh FY23 %.2f FY26 %.2f CAGR %.1f%%"%(fps['FY23'],fps['FY26'],c(fps['FY23'],fps['FY26'],3),fsps['FY23'],fsps['FY26'],c(fsps['FY23'],fsps['FY26'],3)))
print("FCF CAGR 3y %.1f%% ; after-SBC FCF CAGR %.1f%%"%(c(fcf['FY23'],fcf['FY26'],3),c(fcf['FY23']-sbc['FY23'],fcf['FY26']-sbc['FY26'],3)))
print("Diluted share CAGR 3y FY23->26 %.2f%%/yr (includes VMware stock issuance FY24) ; FY24->26 %.2f%%/yr"%(c(dil['FY23'],dil['FY26'],3),c(dil['FY24'],dil['FY26'],2)))
# ROIC
roic={}
for y in FY:
    ic=debt[y]+eq[y]-cash[y]; roic[y]=oi[y]*0.85/ic*100
    print(f"{y} IC {ic:,} NOPAT(15% notional) {oi[y]*0.85:,.0f} ROIC {roic[y]:.1f}%")
print("ROIC trend FY23->FY26 %+.1f pts ; FY24->FY26 %+.1f ; 5y avg %.1f"%(roic['FY26']-roic['FY23'],roic['FY26']-roic['FY24'],sum(roic.values())/5))
gm=[gp[y]/rev[y]*100 for y in ('FY24','FY25','FY26')]
print("GM FY26 %.1f vs 3y avg(FY24-26) %.1f => %+.1f pts ; vs FY23-25 avg %.1f"%(gm[2],sum(gm)/3,gm[2]-sum(gm)/3,sum(gp[y]/rev[y]*100 for y in ('FY23','FY24','FY25'))/3))
# 5-yr (mid-cycle lens)
print("5y avg OM %.1f ; 5y avg FCFm %.1f ; 5y avg FCF-SBC m %.1f ; 5y avg FCF-SBC $ %.0f"%(sum(oi[y]/rev[y] for y in FY)/5*100,sum(fcf[y]/rev[y] for y in FY)/5*100,sum((fcf[y]-sbc[y])/rev[y] for y in FY)/5*100,sum(fcf[y]-sbc[y] for y in FY)/5))
# balance sheet
nd=debt['FY26']-cash['FY26']
print("\nNet debt FY26 %d ; ND/OI(lower bound EBITDA) %.2fx ; interest cover EBIT/int %.1fx"%(nd,nd/oi['FY26'],oi['FY26']/intx['FY26']))
o3=sum(ocf[y] for y in ('FY24','FY25','FY26')); n3=sum(ni[y] for y in ('FY24','FY25','FY26'))
print("3y cum OCF %d NI %d ratio %.2f"%(o3,n3,o3/n3))
P=316.37; SH=4882; mc=P*SH
print("\nPrice %.2f x %d sh = mcap %.0f ; EV %.0f ; EV/FCF TTM %.1fx ; FCF yield %.2f%% ; FCF-SBC yield %.2f%% ; EV/Sales %.1fx ; EV/(FCF-SBC) %.1fx"%(P,SH,mc,mc+nd,(mc+nd)/fcf['FY26'],fcf['FY26']/mc*100,(fcf['FY26']-sbc['FY26'])/mc*100,(mc+nd)/rev['FY26'],(mc+nd)/(fcf['FY26']-sbc['FY26'])))
print("GAAP EPS FY26 9.31 -> P/E %.1f ; non-GAAP 11.72 -> %.1f ; fwd FY27 cons non-GAAP 19.35 (Yahoo 2026-11-21, pre-guide) -> %.1f"%(P/9.31,P/11.72,P/19.35))
print("non-GAAP NI 57,903 vs GAAP 45,466: gap %d = %.1f%% of GAAP; SBC 8,328 + amort ~8.0B + other"%(57903-45466,(57903-45466)/45466*100))
po=126821+3941; rvg=29000+43000
print("Off-BS: purchase obl 126,821 + other 3,941 = %d -> %.1f%% mcap ; + RVG max 72,000 (29B+43B) -> %.1f%% ; mgmt FY27E RVG 50B: %.1f%%"%(po,po/mc*100,(po+rvg)/mc*100,(po+50000)/mc*100))
print("RPO 179.2B (10-Q Q3) vs FY26 rev ; 25%% in 12m = %.1fB"%(179.2*.25))
print("Q4 FCF/non-GAAP NI %.1f%% ; Q4 FCF/GAAP NI %.1f%%"%(13344/19272*100,13344/15719*100))
