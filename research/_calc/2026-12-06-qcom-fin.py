# QCOM financial table. $M unless noted. Inputs from filings/earnings releases (sources in report).
FY = {  # fiscal year: dict
 2021: dict(rev=33566, cogs=14262, rd=7176, sga=2339, op=9789, ni=9043, sh=1149, ocf=10536, capex=1888, sbc=1663),
 2022: dict(rev=44200, cogs=18635, rd=8194, sga=2570, op=15860, ni=12936, sh=1137, ocf=9096, capex=2262, sbc=2031),
 2023: dict(rev=35820, cogs=15869, rd=8818, sga=2483, op=7788, ni=7232, sh=1126, ocf=11299, capex=1450, sbc=2484),
 2024: dict(rev=38962, cogs=17060, rd=8893, sga=2759, op=10071, ni=10142, sh=1130, ocf=12202, capex=1041, sbc=2648),
 2025: dict(rev=44284, cogs=19738, rd=9042, sga=3110, op=12355, ni=5541, sh=1105, ocf=14012, capex=1192, sbc=2783),
 2026: dict(rev=43120, cogs=20222, rd=10207, sga=3701, op=8658, ni=13628, sh=1073, ocf=11145, capex=2494, sbc=3452),
}
print("FY | rev | yoy | GM | OM | FCF | FCF% | FCF-SBC | %rev | FCF/sh | SBC%rev")
prev=None
for y,d in FY.items():
    fcf=d['ocf']-d['capex']; fs=fcf-d['sbc']
    yoy = f"{(d['rev']/prev-1)*100:6.1f}%" if prev else "   n/a"
    print(y, d['rev'], yoy, f"{(1-d['cogs']/d['rev'])*100:.1f}%", f"{d['op']/d['rev']*100:.1f}%", fcf, f"{fcf/d['rev']*100:.1f}%", fs, f"{fs/d['rev']*100:.1f}%", f"{fcf/d['sh']:.2f}", f"{d['sbc']/d['rev']*100:.1f}%")
    d['fcf']=fcf; prev=d['rev']
# CAGRs (FY23->FY26)
cagr=lambda a,b,n:(b/a)**(1/n)-1
print("Rev CAGR FY23-26: %.2f%%"%(cagr(FY[2023]['rev'],FY[2026]['rev'],3)*100))
print("FCF/sh CAGR FY23-26: %.2f%%"%(cagr(FY[2023]['fcf']/FY[2023]['sh'],FY[2026]['fcf']/FY[2026]['sh'],3)*100))
print("FCF-SBC/sh CAGR FY23-26: %.2f%%"%(cagr((FY[2023]['fcf']-FY[2023]['sbc'])/FY[2023]['sh'],(FY[2026]['fcf']-FY[2026]['sbc'])/FY[2026]['sh'],3)*100))
print("Diluted share CAGR FY23-26: %.2f%%"%(cagr(FY[2023]['sh'],FY[2026]['sh'],3)*100))
gm=lambda y:1-FY[y]['cogs']/FY[y]['rev']
print("GM FY26 %.2f vs avg FY23-25 %.2f ; vs avg FY24-26 %.2f"%(gm(2026)*100, sum(gm(y) for y in (2023,2024,2025))/3*100, sum(gm(y) for y in (2024,2025,2026))/3*100))
print("Op margin avg FY22-26 (mid-cycle, 5y): %.1f%% ; FY21-26 6y: %.1f%%"%(sum(FY[y]['op']/FY[y]['rev'] for y in range(2022,2027))/5*100, sum(FY[y]['op']/FY[y]['rev'] for y in range(2021,2027))/6*100))
print("FCF margin avg FY22-26: %.1f%% ; FCF-SBC margin avg: %.1f%%"%(sum(FY[y]['fcf']/FY[y]['rev'] for y in range(2022,2027))/5*100, sum((FY[y]['fcf']-FY[y]['sbc'])/FY[y]['rev'] for y in range(2022,2027))/5*100))
# Quarterly FY26
Q = {'Q1 (Oct-Dec25)':dict(rev=12252,cogs=5568,op=3366,ocf=4965,capex=549,sbc=888),
     'Q2 (Jan-Mar26)':dict(rev=10599,cogs=4900,op=2309,ocf=7414-4965,capex=1082-549,sbc=1749-888),
     'Q3 (Apr-Jun26)':dict(rev=9947,cogs=4670,op=1626,ocf=8405-7414,capex=1578-1082,sbc=2579-1749),
     'Q4 (Jul-Sep26)':dict(rev=10322,cogs=5084,op=1356,ocf=11145-8405,capex=2494-1578,sbc=3452-2579)}
py={'Q1 (Oct-Dec25)':11669,'Q2 (Jan-Mar26)':10979,'Q3 (Apr-Jun26)':10365,'Q4 (Jul-Sep26)':11270}
print("\nQuarter | rev | yoy | GM | OM | OCF | capex | FCF | FCF% | SBC | FCF-SBC")
for k,d in Q.items():
    f=d['ocf']-d['capex']
    print(k,d['rev'],f"{(d['rev']/py[k]-1)*100:.1f}%",f"{(1-d['cogs']/d['rev'])*100:.1f}%",f"{d['op']/d['rev']*100:.1f}%",d['ocf'],d['capex'],f,f"{f/d['rev']*100:.1f}%",d['sbc'],f-d['sbc'])
print("check sums: rev",sum(d['rev'] for d in Q.values()),"op",sum(d['op'] for d in Q.values()),"ocf",sum(d['ocf'] for d in Q.values()),"capex",sum(d['capex'] for d in Q.values()))
# Segment (FY26 vs FY25)
seg={'Handsets':(24072,27793),'Auto':(6004,3957),'IoT':(7132,6617),'QTL':(5556,5582)}
for k,(a,b) in seg.items(): print(k,a,b,f"{(a/b-1)*100:.1f}%")
print("Non-handset QCT (auto+IoT) FY26",6004+7132,"FY25",3957+6617)
print("Q4 handsets yoy %.1f%% ; Q4 auto yoy %.1f%%"%((5137/6961-1)*100,(1990/1053-1)*100))
# Balance sheet FY26
debt=2492+12620; cash=4636+3045; nd=debt-cash
ebitda=8658+1630
print("\nDebt",debt,"cash+sec",cash,"net debt",nd,"EBITDA",ebitda,"ND/EBITDA %.2f"%(nd/ebitda),"int cov %.1f"%(8658/689))
# ROIC (flat 13% tax assumption = FY26 non-GAAP ETR ~13%; ending invested capital; restricted cash treated as cash)
bs={2023:dict(debt=15398,eq=21581,cash=8450+2874),2024:dict(debt=1364+13270,eq=26274,cash=7849+5451),
    2025:dict(debt=14811,eq=21206,cash=5520+4635+2323),2026:dict(debt=debt,eq=30401,cash=cash)}
roic={}
for y,b in bs.items():
    ic=b['debt']+b['eq']-b['cash']; roic[y]=FY[y]['op']*0.87/ic
    print("ROIC",y,"IC",ic,"%.1f%%"%(roic[y]*100))
avg_ic=((bs[2026]['debt']+bs[2026]['eq']-bs[2026]['cash'])+(bs[2025]['debt']+bs[2025]['eq']-bs[2025]['cash']))/2
print("FY26 ROIC on avg IC %.1f%%"%(FY[2026]['op']*0.87/avg_ic*100))
print("ROIC trend FY23->FY26: %.1f pts"%((roic[2026]-roic[2023])*100))
# OCF/NI 3y, V7
ocf3=sum(FY[y]['ocf'] for y in (2024,2025,2026)); ni3=sum(FY[y]['ni'] for y in (2024,2025,2026))
print("3y OCF",ocf3,"NI",ni3,"ratio %.2f"%(ocf3/ni3))
print("Commitments (purchase obl 18600 + leases 1117)/mcap")
