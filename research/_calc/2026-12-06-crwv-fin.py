# CRWV financials, scoring inputs, vetoes. All inputs from filings (see research/2026-12-06-crwv.md sources). $M unless noted.
import math
Q = {  # quarter: rev, cor, opinc, netloss, int_net, ocf, capex, sbc, adj_ebitda
 "Q4'25":(1572,509,-89,-452,388,1559,4060,157,898),
 "Q1'26":(2078,716,-144,-740,536,2984,7695,153,1157),   # Q1 derived = 6M (Q2 release) - Q2
 "Q2'26":(2575,879,-49,-626,640,679,6422,165,1510),
 "Q3'26":(3661,1183,207,-709,846,1975,9441,160,2256)}
FY = {2023:(229,69,-14,-594,28,1833,2943,15,None,192),
      2024:(1915,493,324,-863,361,2749,8702,31,1219,218),
      2025:(5131,1453,-46,-1167,1229,3058,10309,630,3093,436)}
print("== quarters ==")
for k,(r,c,o,n,i,ocf,cx,s,e) in Q.items():
    print(k,f"rev {r} GM(exD&A) {100*(1-c/r):.1f}% opm {100*o/r:.1f}% FCF {ocf-cx} ({100*(ocf-cx)/r:.0f}%) SBC% {100*s/r:.1f}")
ttm = [sum(Q[k][j] for k in Q) for j in range(9)]
rev,cor,opi,nl,intr,ocf,cx,sbc,ebitda = ttm
fcf = ocf-cx
print("TTM rev",rev,"cor",cor,"opinc",opi,"NL",nl,"int",intr,"OCF",ocf,"capex",cx,"FCF",fcf,"SBC",sbc,"adjEBITDA",ebitda)
print(f"TTM GM {100*(1-cor/rev):.1f}% opm {100*opi/rev:.2f}% FCFm {100*fcf/rev:.0f}% SBC% {100*sbc/rev:.1f}% EBITDAm {100*ebitda/rev:.0f}%")
ttm_prev = 5131-1572+747  # TTM at Q3'25 = FY25 - Q4'25 + Q4'24
print("TTM rev yoy %",100*(rev/ttm_prev-1), "prev TTM",ttm_prev, "Q3 yoy", 100*(3661/1365-1))
print("3FY rev CAGR (FY23->FY25, 2 intervals) %",100*((5131/229)**0.5-1))
print("FY GM exD&A:",{y:round(100*(1-v[1]/v[0]),1) for y,v in FY.items()}, "avg",sum(100*(1-v[1]/v[0]) for v in FY.values())/3)
print("TTM GM minus 3yr avg:", 100*(1-cor/rev)-sum(100*(1-v[1]/v[0]) for v in FY.values())/3)
print("3yr cum OCF",sum(v[5] for v in FY.values()),"3yr cum NI",sum(v[3] for v in FY.values()), "3yr cum capex",sum(v[6] for v in FY.values()))
print("FY FCF",{y:v[5]-v[6] for y,v in FY.items()})
# FCF/share
for y,v in FY.items(): print(y,"FCF/share",(v[5]-v[6])/v[9])
# balance sheet 9/30/26
debt=46873; cash=4122; ms=62; eq=4025
nd=debt-cash-ms
print("net debt (ex restricted cash)",nd,"ND/adjEBITDA TTM",nd/ebitda,"ND/(adjEBITDA-SBC)",nd/(ebitda-sbc))
print("interest coverage EBIT/net interest TTM",opi/intr, "adj op inc TTM cov", (21+128+379-0)/intr)
# ROIC proxy (pre-tax EBIT / (debt+equity-cash)); no NOPAT: valuation allowance, loss-making
ic = {2024:(7926-414-1361),2025:(21373+3335-3127),"TTM":(debt+eq-cash-ms)}
print("IC",ic)
print("ROIC proxy FY24",324/ic[2024]*100,"FY25",-46/ic[2025]*100,"TTM",opi/ic["TTM"]*100)
# shares / mcap
sh = 465.847732+90.277992
px = 47.94
mcap = sh*px
print("shares M",sh,"mcap $M",mcap*1,"-> $B",mcap/1000)
ev = mcap+nd
print("EV $B",ev/1000,"EV/TTM rev",ev/rev,"EV/TTM adjEBITDA",ev/ebitda,"EV/FY26 rev guide mid",ev/13150)
# dilution
print("diluted wtd shares FY23->FY25 CAGR %",100*((436/192)**0.5-1),"Q3'25->Q3'26 wtd",100*(559/498-1))
print("S/O 31Jan26",419.028081+106.660052,"->30Oct26",sh,"chg %",100*(sh/(419.028081+106.660052)-1))
# off-balance sheet
obs = 47400+2100+4000
print("OBS commitments $M",obs,"/mcap %",100*obs/mcap, "(leases only)",100*47400/mcap)
# debt maturities
mat = {"rem2026":2433,"2027":10974,"2028":5479,"2029":4727,"2030":4247,"thereafter":19645}
print("maturities total",sum(mat.values()),"next ~24m (rem2026+2027)",mat["rem2026"]+mat["2027"])
print("cash+2yrs FCF:", cash+ms+2*fcf)
# runway
burn_m = -fcf/12
print("monthly FCF burn",burn_m,"runway months unrestricted cash",(cash+ms)/burn_m,"cash+undrawn 5653",(cash+ms+5653)/burn_m)
# GAAP profit check
print("9M26 NL",-2075,"TTM NL",nl,"TTM FCF",fcf)
# customer conc
print("Cust: Q3'26 B 30% A 24%; 9M A 33% B 26%; FY25 Microsoft ~67%")
