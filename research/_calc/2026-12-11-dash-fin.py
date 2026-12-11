# DASH financials & score inputs. Sources: Q3-26 8-K Ex99.1 (2026-10-29), Q4-25 PR (2026-02-18), FY24 PR (2025-02-11), 10-K FY25. $M.
price=166.38  # close 2026-12-10 (quiverquant, retrieved 2026-12-11)
dil=440.3     # Q3-26 weighted diluted shares (M), 8-K
mcap=price*dil
# quarterly (Q4'25,Q1'26,Q2'26,Q3'26)
rev_q=[3955,4036,4454,4616]; gp_q=[1911,1944,2223,2311]; ni_q=[213,184,200,466]; ebitda_q=[780,754,914,1060]
ocf_q=[421,594,944,994]; fcf_q=[254,420,742,787]
ttm_rev=sum(rev_q); ttm_gp=sum(gp_q); ttm_ni=sum(ni_q); ttm_ebitda=sum(ebitda_q); ttm_ocf=sum(ocf_q); ttm_fcf=sum(fcf_q)
print("TTM rev",ttm_rev,"GP",ttm_gp,round(ttm_gp/ttm_rev*100,1),"NI",ttm_ni,"adjEBITDA",ttm_ebitda,round(ttm_ebitda/ttm_rev*100,1),"OCF",ttm_ocf,"FCF",ttm_fcf,"(company TTM FCF 2203)")
ttm_opinc=723+749-576
sbc_ttm=1051+847-775
print("TTM op inc",ttm_opinc,round(ttm_opinc/ttm_rev*100,2),"SBC TTM",sbc_ttm,round(sbc_ttm/ttm_rev*100,2))
fcf=2203; fcf_sbc=fcf-sbc_ttm
print("FCF margin",round(fcf/ttm_rev*100,1),"FCF after SBC",fcf_sbc,round(fcf_sbc/ttm_rev*100,1))
# prior TTM revenue & organic growth
prev=2873+3032+3284+3446
roo_ttm=347+1110
print("TTM rev growth",round((ttm_rev/prev-1)*100,1),"organic",round(((ttm_rev-roo_ttm)/prev-1)*100,1))
# fiscal CAGRs (FY23->FY25, 2 yrs; FY22 revenue not retrieved)
r23,r24,r25=8635,10722,13717
print("Rev CAGR FY23-25",round(((r25/r23)**0.5-1)*100,1),"organic (ex Q4'25 Deliveroo 347)",round((((r25-347)/r23)**0.5-1)*100,1))
fcf23,fcf25=1349,1826
sh23,sh25=392.9,439.686
print("FCF/sh CAGR FY23-25",round((((fcf25/sh25)/(fcf23/sh23))**0.5-1)*100,1))
print("FCF after SBC FY23",1349-1088,"FY25",1826-1051)
# share count
print("Share CAGR basic FY23 wtd 392.9 -> Q3-26 basic 434.4 over 2.75y",round(((434.4/392.9)**(1/2.75)-1)*100,2))
# GM
gm24=(1129+1195+1283+1372)/10722; gm25=6686/13717; gmt=ttm_gp/ttm_rev
print("GM FY24",round(gm24*100,1),"FY25",round(gm25*100,1),"TTM",round(gmt*100,1),"vs 2y avg",round((gmt-(gm24+gm25)/2)*100,1))
# balance sheet
cash=5053;sti=929;lti=805;conv=2750
netcash=cash+sti+lti-conv
print("mcap",round(mcap),"net cash",netcash,"EV",round(mcap-netcash))
ev=mcap-netcash
print("EV/FCF rep",round(ev/fcf,1),"EV/FCF postSBC",round(ev/fcf_sbc,1),"FCF yld rep",round(fcf/mcap*100,2),"post-SBC",round(fcf_sbc/mcap*100,2),"EV/Sales",round(ev/ttm_rev,2),"P/E TTM GAAP",round(price/(ttm_ni/dil),1))
# ROIC
def ic(eq,debt,lease,cashinv): return eq+debt+lease-cashinv
ic_ttm=ic(10717,2728,570,cash+sti+lti); nop_ttm=ttm_opinc*0.79
ic25=ic(10033,2724,566,4378+1128+837); nop25=723*0.79
ic24=ic(7803,0,536,4019+1322+835); nop24=-38*0.79
print("ROIC TTM",round(nop_ttm/ic_ttm*100,1),"FY25",round(nop25/ic25*100,1),"FY24",round(nop24/ic24*100,1),"IC",ic_ttm,ic25,ic24)
# OCF/NI 3yr
print("OCF/NI FY23-25",round((1673+2132+2431)/(-558+123+935),1))
# commitments
print("commit/mcap",round(5300/mcap*100,1),"incl Instacart cash >=12750",round((5300+12750)/mcap*100,1))
print("Instacart: $17B / mcap",round(17000/mcap*100,1),"% ; Q3 CART FCF 307 x4 =",307*4,"EV/FCF ~",round(17000/(307*4),1))
print("ADV $M approx (Dec1-10 avg vol)",round(sum([4086496,5880486,3149961,2742738,4970828,6721045,3280438,4225963])/8*price/1e6))
