# BMNR NAV + scenarios. Inputs sourced in report. No estimated nulls: BTC priced only via press total residual (shown), not used in NAV.
eth=6_101_827; px_eth=1451.0           # PR 2026-12-07, holdings as of 2026-12-06 (Coinbase mark)
cash=359e6; beast=180e6; orbs=55e6; other=51e6   # PR 2026-12-07 (cash+mkt sec; moonshots)
pref_liq=350e6; liab=33.7e6            # 10-K FY26 (aggregator copy); liabilities at 2026-08-31
sh=626_451_021                         # 10-K cover 2026-11-04 (stale vs Dec)
price=12.27                            # close 2026-12-04 (The Block 12-07); 12-08 intraday ~11
total_pr=9.5e9
ethv=eth*px_eth
btc_resid=total_pr-ethv-cash-beast-orbs-other
print("ETH value",ethv/1e9,"PR total 9.5B residual (BTC+rounding)",btc_resid/1e6)
def nav(ethp,shares=sh,btc=0):
    gross=eth*ethp+cash+beast+orbs+other+btc
    return (gross-pref_liq-liab)/shares, gross
n,g=nav(px_eth)
print("gross assets",g/1e9,"NAV/sh",n,"mNAV(price/NAV)",price/n,"prem/disc",price/n-1)
for s in (sh,650e6,680e6):
    print("shares",s/1e6,"NAV",nav(px_eth,s)[0],"prem",price/nav(px_eth,s)[0]-1)
for e in (1200,1451,1713,2500,4000,5000):
    print("ETH",e,"NAV/sh",round(nav(e)[0],2),"price/NAV",round(price/nav(e)[0],2))
print("ETH/share",eth/sh, "breakeven ETH for NAV=price", ((price*sh+pref_liq+liab)-(cash+beast+orbs+other))/eth)
# price implied: ETH cost basis 19.948B vs mark
print("cost basis avg",19948.2e6/5_901_837)
# P&L
shs=163; cost=38.95
print("cost",shs*cost,"value",shs*price,"unreal",shs*(price-cost),(price/cost-1))
print("value @11",shs*11,(11/cost-1))
# scenarios: yr-3 ETH price, mNAV multiple, annual net leakage (staking rev - opex - pref div), extra dilution/yr
leak=100e6; dil=0.02
sc={'bear':(700,0.70,0.04),'base':(2500,0.90,0.02),'bull':(5000,1.10,0.01)}
w={'bear':.25,'base':.50,'bull':.25}; r=0.10
tot=0;res={}
for k,(e3,m,d) in sc.items():
    out={}
    for yrs in (3,5):
        # ETH path: linear-geometric to e3 at yr3; yr5 extend same CAGR
        cagr=(e3/px_eth)**(1/3)-1
        post={'bear':0.0,'base':0.15,'bull':0.15}[k]
        ep=e3 if yrs==3 else e3*(1+post)**2   # yr4-5 growth: bear 0%, base/bull 15%/yr (assumption)
        sh_t=sh*(1+d)**yrs
        gross=eth*ep+cash+beast+orbs+other-leak*yrs
        navps=(gross-pref_liq-liab)/sh_t
        val=max(navps*m,0)
        out[yrs]=(ep,navps,val,(val/price)**(1/yrs)-1)
    pv=out[3][2]/(1+r)**3
    res[k]=(out,pv)
    tot+=w[k]*pv
    print(k,"ETH3 %.0f ETH5 %.0f"%(out[3][0],out[5][0]),"NAV3 %.2f val3 %.2f ann %.1f%%"%(out[3][1],out[3][2],out[3][3]*100),"NAV5 %.2f val5 %.2f ann %.1f%%"%(out[5][1],out[5][2],out[5][3]*100),"PV today %.2f (%.0f%%)"%(pv,(pv/price-1)*100))
print("weighted PV",tot,(tot/price-1)*100)
w3=sum(w[k]*res[k][0][3][2] for k in w); w5=sum(w[k]*res[k][0][5][2] for k in w)
print("weighted 3y val",w3,"5y",w5)
bull=res['bull'][1];bear=res['bear'][1]
print("asym",(bull-price)/(price-bear))
# alt: undiscounted horizon multiples at today's mNAV, no leakage, ETH flat (sanity)
print("ETH flat NAV today at 0.9 mNAV",n*0.9)
# 14-month runway
print("runway months",359/(305.1/12))
# SBC % rev, ratios
print("SBC/rev",59.0/124.8,"op margin ex-FV",(124.8-376.9)/124.8)
print("OCF/NI 3yr",(-305.1-4.1-0)/(-6310+348.6-3.29))
print("share CAGR FY23->FY26: 2M ->613.3M")
print((613.3/2.0)**(1/3)-1)
