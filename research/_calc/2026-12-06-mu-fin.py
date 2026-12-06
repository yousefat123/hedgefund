# MU financials. $M. Sources: 10-K FY2026 (SEC, mu-20260903), Q4 FY26 PR (SA 20670174), Q2 FY26 8-K PR, stockanalysis (cross-check, FY22-23).
rev={'FY22':30758,'FY23':15540,'FY24':25111,'FY25':37378,'FY26':133188}
gp={'FY22':13898,'FY23':415,'FY24':5613,'FY25':14873,'FY26':107504}
oi={'FY22':9709,'FY23':-3574,'FY24':1304,'FY25':9770,'FY26':99340}
ni={'FY22':8687,'FY23':-5833,'FY24':778,'FY25':8539,'FY26':84969}
ocf={'FY22':15181,'FY23':1559,'FY24':8507,'FY25':17525,'FY26':89675}
capex={'FY22':12067,'FY23':7676,'FY24':8386,'FY25':15857,'FY26':30712}
sbc={'FY22':514,'FY23':596,'FY24':833,'FY25':972,'FY26':1333}
dil={'FY24':1118,'FY25':1125,'FY26':1143}   # 10-K diluted wtd shares
debt={'FY22':7576,'FY23':13999,'FY24':14078,'FY25':14577,'FY26':5179}
eq={'FY22':49907,'FY23':44120,'FY24':45131,'FY25':54165,'FY26':138378}
cash={'FY22':8262+1069+1869,'FY23':8577+1017+1062,'FY24':7041+1065+1236,'FY25':9642+665+1823,'FY26':38364+5070+31319}
Y=list(rev)
print("FY: rev | growth | GM | OM | FCF(OCF-capex) | FCFm | FCF-SBC m | NI | OCF/NI")
for i,y in enumerate(Y):
    f=ocf[y]-capex[y]; g=(rev[y]/rev[Y[i-1]]-1)*100 if i else float('nan')
    print(f"{y}: {rev[y]:>8,} {g:7.1f}% GM {gp[y]/rev[y]*100:5.1f}% OM {oi[y]/rev[y]*100:6.1f}% FCF {f:>8,} {f/rev[y]*100:6.1f}% FCF-SBC {(f-sbc[y])/rev[y]*100:6.1f}% SBC {sbc[y]/rev[y]*100:.2f}% OCF/NI {ocf[y]/ni[y]:.2f}")
# Quarterly (GAAP): Q1 Nov25, Q2 Feb26, Q3 May26, Q4 Sep26
q={'Q1 FY26':dict(rev=13643,gp=7646,oi=6136,ni=5240,ocf=8411,capex=5389,inc=878),
   'Q2 FY26':dict(rev=23860,gp=17755,oi=16135,ni=13785,ocf=11903,capex=6387,inc=1378),
   'Q3 FY26':dict(rev=41456,gp=35056,oi=33318,ni=28243,ocf=25388,capex=None,inc=None),
   'Q4 FY26':dict(rev=54229,gp=47047,oi=43751,ni=37701,ocf=43973,capex=11110,inc=None)}
# Q3 capex gross: FY26 30712 - Q1 5389 - Q2 6387 - Q4 11110
q['Q3 FY26']['capex']=30712-5389-6387-11110
print("\nCheck sum of Q revenue =",sum(v['rev'] for v in q.values()),"vs FY26",rev['FY26'], "| sum OCF",sum(v['ocf'] for v in q.values()),"vs",ocf['FY26'])
prev=None; qprev={'Q4 FY25':11315}
rv=[qprev['Q4 FY25']]+[v['rev'] for v in q.values()]
for i,(k,v) in enumerate(q.items()):
    print(f"{k}: rev {v['rev']:,} QoQ {(rv[i+1]/rv[i]-1)*100:5.1f}% GM {v['gp']/v['rev']*100:5.1f}% OM {v['oi']/v['rev']*100:5.1f}% OCF {v['ocf']:,} capex(gross) {v['capex']:,} FCF {v['ocf']-v['capex']:,} FCFm {(v['ocf']-v['capex'])/v['rev']*100:5.1f}%")
print("Q4 FY26 YoY rev growth %.0f%% (Q4 FY25 11,315)"%((54229/11315-1)*100))
print("TTM = FY26 (FY ended 2026-09-03; no later 10-Q yet): rev 133,188; FCF %d (%.1f%%); company 'adjusted FCF' 62,308 (net of 3,316 gov incentives)"%(ocf['FY26']-capex['FY26'],(ocf['FY26']-capex['FY26'])/rev['FY26']*100))
# CAGRs
c=lambda a,b,n:((b/a)**(1/n)-1)*100
print("\nRev CAGR 3y FY23->FY26 %.1f%% ; 4y FY22->FY26 %.1f%% ; FY22-25 3y %.1f%%"%(c(rev['FY23'],rev['FY26'],3),c(rev['FY22'],rev['FY26'],4),c(rev['FY22'],rev['FY25'],3)))
print("Diluted share CAGR FY24->FY26 %.2f%%/yr (2y); basic outstanding FY23 1098 -> FY26 1131 3y %.2f%%/yr"%(c(dil['FY24'],dil['FY26'],2),c(1098,1131,3)))
fps={y:(ocf[y]-capex[y]) for y in Y}
print("FCF/share FY23 negative base ->",fps['FY23'],"(score -2 per spec); FY22->FY26 FCF/sh CAGR 4y ~%.0f%% (n/a for 3y)"%c(fps['FY22']/1094,fps['FY26']/1131,4))
# 5y mid-cycle (L12)
print("\n--- MID-CYCLE (FY22-FY26 5y) ---")
for nm,d in (('GM',gp),('OM',oi)):
    m=[d[y]/rev[y]*100 for y in Y]; print(nm,"5y simple avg %.1f%% ; ex-FY26 4y avg %.1f%% ; peak FY26 %.1f%%"%(sum(m)/5,sum(m[:4])/4,m[-1]))
fm=[(ocf[y]-capex[y])/rev[y]*100 for y in Y]; fs=[(ocf[y]-capex[y]-sbc[y])/rev[y]*100 for y in Y]
print("FCF margin 5y simple avg %.1f%% ; cumulative-weighted %.1f%% ; ex-FY26 4y avg %.1f%%, cumulative-weighted %.1f%%"%(sum(fm)/5,sum(ocf[y]-capex[y] for y in Y)/sum(rev.values())*100,sum(fm[:4])/4,sum(ocf[y]-capex[y] for y in Y[:4])/sum(rev[y] for y in Y[:4])*100))
print("5y avg FCF $ %.0f ; 5y avg FCF after SBC %.0f ; 5y avg revenue %.0f"%(sum(ocf[y]-capex[y] for y in Y)/5,sum(ocf[y]-capex[y]-sbc[y] for y in Y)/5,sum(rev.values())/5))
print("GM vs 3-yr avg (FY24-26): FY26 80.7 vs avg %.1f ; 3y avg of FY23-25 %.1f"%(sum(gp[y]/rev[y] for y in ('FY24','FY25','FY26'))/3*100, sum(gp[y]/rev[y] for y in ('FY23','FY24','FY25'))/3*100))
# ROIC notional 15% tax
print("\nROIC = EBIT*(1-15% notional; untaxed if loss) / (debt+equity-cash&investments, year-end)")
roic={}
for y in Y:
    ic=debt[y]+eq[y]-cash[y]; nop=oi[y]*(0.85 if oi[y]>0 else 1); roic[y]=nop/ic*100
    print(f"{y}: IC {ic:,} NOPAT {nop:,.0f} ROIC {roic[y]:.1f}%")
print("ROIC 5y avg %.1f%% ; ex-FY26 %.1f%% ; cumulative NOPAT/cumulative IC %.1f%%"%(sum(roic.values())/5,sum(list(roic.values())[:4])/4,sum(oi[y]*(0.85 if oi[y]>0 else 1) for y in Y)/sum(debt[y]+eq[y]-cash[y] for y in Y)*100))
print("ROIC trend 3y (FY23->FY26): %.1f -> %.1f pts change %+.0f ; aggregator ROIC (stockanalysis): FY22 19.4 FY23 -7.4 FY24 1.7 FY25 15.8 FY26 106.8"%(roic['FY23'],roic['FY26'],roic['FY26']-roic['FY23']))
# balance sheet
tot_debt=5179; cashinv=73480
print("\nNet cash (PR: cash+mkt inv+restricted 73,480 - debt 5,179) =",cashinv-tot_debt,"; less customer contract liabilities noncurrent 12,895 =",cashinv-tot_debt-12895)
print("Net debt/EBITDA: net cash. EBITDA FY26 = OI %d + D&A 9,503 = %d"%(oi['FY26'],oi['FY26']+9503))
print("Interest coverage FY26 EBIT/interest expense 106 = %.0fx (interest expense net of capitalized 383)"%(99340/106))
print("3y cumulative OCF/NI FY24-26: %.2f ; FY23-26(4y) %.2f"%(sum(ocf[y] for y in ('FY24','FY25','FY26'))/sum(ni[y] for y in ('FY24','FY25','FY26')),sum(ocf[y] for y in ('FY23','FY24','FY25','FY26'))/sum(ni[y] for y in ('FY23','FY24','FY25','FY26'))))
print("Cum 3y OCF %d vs NI %d"%(sum(ocf[y] for y in ('FY24','FY25','FY26')),sum(ni[y] for y in ('FY24','FY25','FY26'))))
print("Off-BS: noncancelable purchase obligations 10,800 / mcap")
SH=1147; P=727.08; mc=P*SH
print("Diluted sh 1,147 (Q4 FY26 GAAP) x 727.08 = mcap %.0f ; 10.8B/mcap %.2f%% ; 10.8+finance lease 2,775 -> %.2f%%"%(mc,10800/mc*100,(10800+2775)/mc*100))
print("SBC %% rev FY26 %.2f%% (CF stmt 1,333)  ; capex gross FY26 %.1f%% of rev ; capex FY27 guide ~25B in 1H"%(sbc['FY26']/rev['FY26']*100,capex['FY26']/rev['FY26']*100))
print("GAAP non-op: other non-operating net -647 FY26; interest income 1,084")
print("\nNote: FY26 FCF/NI = %.2f ; receivables +25.2B absorbed OCF; customer deposits 12,747 sit in financing (excluded from FCF)"%((ocf['FY26']-capex['FY26'])/ni['FY26']))
