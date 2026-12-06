# ASML financials. EUR millions unless noted. Sources: Q3 2026 6-K EX-99.3 summary US GAAP statements + Q3 IR presentation (retrieved 2026-12-05/06),
# FY2025 20-F (SEC acc. 0001628280-26-011378), FY2023 20-F, Q4 2024 US GAAP statements, Q4 2022 6-K EX-99.3, Q4 2022 IR presentation.
import json
# quarterly: sales, GP, EBIT, NI, OCF, capex(PP&E+intang), FCF (company definition)
Q = {
 "Q3'25":(7516.0,3880.3,2468.4,2124.5,559.1,315.4,243.7),
 "Q4'25":(9718.1,5068.0,3431.0,2840.0,11410.0,470.0,10940.0),
 "Q1'26":(8767.0,4645.0,3158.0,2757.0,-2186.0,422.0,-2608.0),
 "Q2'26":(9326.5,5035.4,3456.1,2917.6,1703.0,386.0,1317.0),
 "Q3'26":(11662.0,6699.8,5172.8,4960.4,11797.6,447.2,11350.4),
}
print("Quarterly (EUR m): sales GM% OM% FCF")
for k,v in Q.items(): print(f"  {k}: sales {v[0]:9,.1f} GM {v[1]/v[0]*100:5.1f}% OM {v[2]/v[0]*100:5.1f}% NI {v[3]:8,.1f} OCF {v[4]:9,.1f} FCF {v[6]:9,.1f}")
# TTM = Q4'25..Q3'26 ; also cross-check TTM = FY25 + 9M26 - 9M25
ttm=[sum(Q[k][i] for k in ["Q4'25","Q1'26","Q2'26","Q3'26"]) for i in range(7)]
FY25=(32667.3,17258.0,11301.4,9609.4,12658.5,1573.6+57.6,11027.3)
M926=(29755.4,16380.3,11786.8,10634.7,11315.0,1115.1+140.4,10059.5)
M925=(22949.2,12189.5,7870.5,6769.8,1248.2,1125.7+35.1,87.4)
chk=[FY25[0]+M926[0]-M925[0], FY25[1]+M926[1]-M925[1], FY25[2]+M926[2]-M925[2], FY25[3]+M926[3]-M925[3], FY25[4]+M926[4]-M925[4]]
print("\nTTM (Q4'25-Q3'26): sales %.1f GP %.1f EBIT %.1f NI %.1f OCF %.1f capex %.1f FCF %.1f"%tuple(ttm))
print("TTM cross-check via FY25+9M26-9M25: sales %.1f GP %.1f EBIT %.1f NI %.1f OCF %.1f"%tuple(chk))
sales,gp,ebit,ni,ocf,capex,fcf=ttm
print("TTM GM %.1f%%  OM %.1f%%  NI margin %.1f%%  reported FCF margin %.1f%%"%(gp/sales*100,ebit/sales*100,ni/sales*100,fcf/sales*100))
prior_ttm_sales=9262.8+22949.2   # Q4'24 (Q4'24 US GAAP stmts) + 9M'25
print("TTM sales YoY: %.1f%%  (prior TTM %.1f)"%((sales/prior_ttm_sales-1)*100,prior_ttm_sales))
print("Q3'26 YoY sales %.1f%%"%((11662.0/7516.0-1)*100))
# Core NI ex Mistral gain (509.7 pre-tax; tax treatment unknown -> remove gross, conservative)
ni_core=ni-509.7
print("TTM NI %.1f ; ex Mistral gain 509.7 = %.1f"%(ni,ni_core))
sbc_ttm=202.3-146.7+162.8
print("TTM SBC %.1f = %.2f%% of sales"%(sbc_ttm,sbc_ttm/sales*100))
# deposits: non-current contract liabilities
cl={"2025-09-28":3572.3,"2025-12-31":3366.3,"2026-03-29":3585.7,"2026-06-28":3570.3,"2026-09-27":9300.6}
print("Non-current contract liab jump Q3'26: %.1f ; 9M26: %.1f"%(cl["2026-09-27"]-cl["2026-06-28"],cl["2026-09-27"]-cl["2025-12-31"]))
print("TTM FCF less Q3 non-current CL jump: %.1f (floor of normalisation; current CL / receivables not isolated)"%(fcf-(9300.6-3570.3)))
print("AR Dec25 3,023.0 -> Sep26 9,252.8 (+%.1f): Q3 sales back-end loaded, receivable not yet collected"%(9252.8-3023.0))

# Fiscal years: sales, GP, EBIT, NI, OCF, capex, SBC, diluted shares
FY={
 2021:(18611.0,9809.0,6750.1,5883.0,10847.0,940.0,117.5,410.4),
 2022:(21173.0,10700.0,6500.7,5624.0,8486.8,1319.0,68.9,398.0),
 2023:(27558.5,14136.1,9042.3,7839.0,5443.4,2155.6+40.6,134.8,394.1),
 2024:(28262.9,14492.0,9022.6,7571.6,11166.2,2067.2+15.9,172.6,393.6),
 2025:(32667.3,17258.0,11301.4,9609.4,12658.5,1573.6+57.6,202.3,388.9),
}
print("\nFiscal years: sales GM OM FCF FCFm FCF/sh SBC%")
F={}
for y,v in FY.items():
    f=v[4]-v[5]; F[y]=f
    print(f"  FY{y}: sales {v[0]:9,.1f} GM {v[1]/v[0]*100:5.1f}% OM {v[2]/v[0]*100:5.1f}% NI {v[3]:8,.1f} FCF {f:8,.1f} FCFm {f/v[0]*100:5.1f}% FCF/sh {f/v[7]:6.2f} SBC {v[6]/v[0]*100:4.2f}%")
ys=list(FY)
mid_om=sum(FY[y][2]/FY[y][0] for y in ys)/5
mid_gm=sum(FY[y][1]/FY[y][0] for y in ys)/5
cum_fcf=sum(F.values()); cum_sales=sum(FY[y][0] for y in ys); cum_ni=sum(FY[y][3] for y in ys)
print("\nMID-CYCLE (FY2021-25 incl. 2021 peak, 2022-23 trough): avg OM %.1f%%, avg GM %.1f%%, cum FCF margin %.1f%%, cum FCF/NI %.2f, avg nominal FCF %.0f"%(mid_om*100,mid_gm*100,cum_fcf/cum_sales*100,cum_fcf/cum_ni,cum_fcf/5))
print("OM range FY21-25: min %.1f max %.1f"%(min(FY[y][2]/FY[y][0] for y in ys)*100,max(FY[y][2]/FY[y][0] for y in ys)*100))
gm3=sum(FY[y][1]/FY[y][0] for y in (2023,2024,2025))/3
print("GM 3-yr avg FY23-25 %.1f%% vs TTM %.1f%% => %+.1f pts ; vs 5-yr mid %.1f => %+.1f"%(gm3*100,gp/sales*100,(gp/sales-gm3)*100,mid_gm*100,(gp/sales-mid_gm)*100))
cagr=lambda a,b,n:(b/a)**(1/n)-1
print("Revenue CAGR FY22->FY25 (3y): %.1f%%"%(cagr(FY[2022][0],FY[2025][0],3)*100))
f22=F[2022]/FY[2022][7]; f25=F[2025]/FY[2025][7]
print("FCF/share FY22 %.2f -> FY25 %.2f : CAGR %.1f%%"%(f22,f25,cagr(f22,f25,3)*100))
print("Diluted share CAGR FY22->FY25: %.2f%%/yr ; Q3'26 diluted 383.5 vs FY25 388.9"%(cagr(398.0,388.9,3)*100))
# V7: 3-yr cumulative OCF / NI (FY23-25)
ocf3=sum(FY[y][4] for y in (2023,2024,2025)); ni3=sum(FY[y][3] for y in (2023,2024,2025))
print("V7 3-yr OCF/NI FY23-25: %.0f/%.0f = %.2f ; 50%% line not close"%(ocf3,ni3,ocf3/ni3))
# 9M26 cross: OCF 9M26 / NI 9M26
print("9M26 OCF/NI %.2f (deposit-inflated)"%(11315.0/10634.7))
# ROIC: NOPAT / (equity + long-term debt). Equity/LTD: FY22 8810.8/3514.2 ; FY25 19612.2/2709.0 ; Q3'26 22063.9/1963.0. Tax: FY22 15.0%, FY25 17.7%, TTM ~17% (guided)
r22=6500.7*(1-0.150)/(8810.8+3514.2); r25=11301.4*(1-0.177)/(19612.2+2709.0); rttm=ebit*(1-0.17)/(22063.9+1963.0)
print("\nROIC (NOPAT/(equity+LT debt)): FY22 %.1f%%  FY25 %.1f%%  TTM %.1f%% ; trend FY22->FY25 %+.1f pts"%(r22*100,r25*100,rttm*100,(r25-r22)*100))
# ex-cash variant for reference (equity+all debt - cash&STI); FY25 debt = 1681.9+2709.0; FY22 LTD only (current portion not shown)
ic25x=19612.2+1681.9+2709.0-13321.9; ic22x=8810.8+3514.2-(7268.3+107.7)
print("ROIC ex-cash (reference): FY22 %.0f%% FY25 %.0f%% (invested capital tiny because net cash + customer deposits)"%(6500.7*0.85/ic22x*100,11301.4*(1-.177)/ic25x*100))
# interest coverage FY25: EBIT / interest expense 118.3
print("Interest coverage FY25: %.1fx (interest expense 118.3, 20-F note)"%(11301.4/118.3))
# net cash
cash=8030.9+4704.2
print("\nCash+STI Q3'26 %.1f ; LT debt 1,963.0 ; ST debt/CP Q3'26 NOT DISCLOSED in summary stmts."%cash)
print(" net cash ex-ST-debt: %.1f ; conservative (also deduct Dec-25 ST borrowings 1,681.9 as ceiling): %.1f ; deposit-adjusted (also deduct Q3 NC CL jump 5,730): %.1f"%(cash-1963.0,cash-1963.0-1681.9,cash-1963.0-1681.9-5730.3))
print("Dec-25 audited: cash+STI 13,321.9 - debt (1,681.9+2,709.0=4,390.9) = %.1f net cash"%(13321.9-4390.9))
ebitda_proxy=None
print("EBITDA: D&A not retrieved -> use EBIT TTM %.0f as floor (net cash anyway; ratio immaterial)"%ebit)
# commitments
print("Purchase obligations 12.7B at 2025-12-31 (20-F, 9.6B <1y). Share of mcap computed in val script.")
# China & concentration
print("China 29.1%% of FY25 net sales (36.1%% FY24); ~20%% guided FY26. Largest customer 23.9%% FY25 (16.6%% FY24); top-2 38.0%%.")
json.dump({"ttm":dict(zip(["sales","gp","ebit","ni","ocf","capex","fcf"],ttm)),"mid_om":mid_om,"mid_gm":mid_gm,"mid_fcfm":cum_fcf/cum_sales},open("/tmp/claude-0/-home-claude-hedgefund/8e489b38-9b98-540b-a5ca-244eb3a83d27/scratchpad/asml_fin.json","w"))
