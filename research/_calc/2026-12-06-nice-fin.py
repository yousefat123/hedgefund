"""NICE financials, TTM, ROIC, ratios. $K unless noted. Sources: 20-F FY2025 (filed 2026-02-26), 6-K Q4'25 (2026-02-19), Q2'26 (2026-08-05), Q3'26 (2026-11-04), 6-K Q4'23 (2024-02-22)."""
# --- quarterly (GAAP) ---
Q = {  # rev, gp, opinc, ni, ocf, capex, capsw, fcf
 "Q4'25": dict(rev=786496, gp=513853, op=176223, ni=150554, ocf=179656, cpx=3416, csw=20262, fcf=155978, cloud=608334),
 "Q2'26": dict(rev=782293, gp=501009, op=104000, ni=83227, ocf=122657, cpx=7838, csw=21703, fcf=93116, cloud=609049),
 "Q3'26": dict(rev=790741, gp=493205, op=120597, ni=95075, ocf=97728, cpx=7295, csw=21419, fcf=69014, cloud=622669),
}
H1 = dict(rev=1550910, gp=995808, op=230750, ni=130041, ocf=301903, cpx=17214, csw=42783, fcf=241906, cloud=1212414)
Q["Q1'26"] = {k: H1[k]-Q["Q2'26"][k] for k in H1}
assert Q["Q1'26"]["ocf"]-Q["Q1'26"]["cpx"]-Q["Q1'26"]["csw"] == Q["Q1'26"]["fcf"]
NM = dict(rev=2341651, gp=1489013, op=351347, ni=225116, ocf=399631, fcf=310920, cloud=1835083)
for k in ("rev","gp","op","ni","ocf","fcf"):
    assert abs(sum(Q[q][k] for q in ("Q1'26","Q2'26","Q3'26"))-NM[k])<=2, k
order=["Q4'25","Q1'26","Q2'26","Q3'26"]
print("QUARTERS")
for q in order:
    d=Q[q]; print(f"{q}: rev {d['rev']:,} GM {d['gp']/d['rev']:.1%} OM {d['op']/d['rev']:.1%} FCF {d['fcf']:,} ({d['fcf']/d['rev']:.1%})")
# prior-year quarter revenue for YoY
rev_py={"Q4'25":721600,"Q1'26":1426904-726712,"Q2'26":726712,"Q3'26":731999}
for q in order: print(f"  {q} rev YoY {Q[q]['rev']/rev_py[q]-1:.1%}")
ttm={k:sum(Q[q][k] for q in order) for k in ("rev","gp","op","ni","ocf","cpx","csw","fcf","cloud")}
print("TTM(Q4'25..Q3'26):",ttm)
print(f"TTM GM {ttm['gp']/ttm['rev']:.1%} OM {ttm['op']/ttm['rev']:.1%} FCF margin {ttm['fcf']/ttm['rev']:.1%}")
rev_prior_ttm=721600+2158903
print(f"TTM revenue YoY {ttm['rev']/rev_prior_ttm-1:.1%}  (prior TTM {rev_prior_ttm:,})")
# --- fiscal years ---
FY={2022:dict(rev=2181294,op=335173,ni=265945,ocf=479715,fcf=397825,dil=66465,eq=3055423,debt=664674,cash=1571539),
    2023:dict(rev=2377508,gp=1609335,op=435227,ni=338301,ocf=561430,fcf=477251,dil=66265,eq=3354500,debt=666310,cash=1407839,sbc=176658,tax=119399),
    2024:dict(rev=2735272,gp=1825748,op=545954,ni=442588,ocf=832641,fcf=732874,dil=65506,eq=3603163,debt=458791,cash=1621708,sbc=182067,tax=162238),
    2025:dict(rev=2945399,gp=1956145,op=645758,ni=612101,ocf=716549,fcf=622801,dil=63323,eq=3876528,debt=0,cash=417398,sbc=146046,tax=91916)}
assert 561430-29205-54974==477251 and 832641-34962-64805==732874 and 716549-18920-74828==622801
print("\nFY")
for y in (2023,2024,2025):
    d=FY[y]; print(y,f"rev {d['rev']:,} g {d['rev']/FY[y-1]['rev']-1:.1%} GM {d['gp']/d['rev']:.1%} OM {d['op']/d['rev']:.1%} FCF {d['fcf']:,} ({d['fcf']/d['rev']:.1%}) SBC% {d['sbc']/d['rev']:.1%}")
gm_avg=sum(FY[y]['gp']/FY[y]['rev'] for y in (2023,2024,2025))/3
print(f"GM 3y avg {gm_avg:.2%}; TTM GM {ttm['gp']/ttm['rev']:.2%}; delta {100*(ttm['gp']/ttm['rev']-gm_avg):.2f} pts")
rev_cagr=(FY[2025]['rev']/FY[2022]['rev'])**(1/3)-1
fps={y:FY[y]['fcf']/FY[y]['dil'] for y in FY}
fps_cagr=(fps[2025]/fps[2022])**(1/3)-1
fcf_cagr=(FY[2025]['fcf']/FY[2022]['fcf'])**(1/3)-1
sh_cagr=(FY[2025]['dil']/FY[2022]['dil'])**(1/3)-1
print(f"Rev CAGR FY22-25 {rev_cagr:.2%}; FCF CAGR {fcf_cagr:.2%}; FCF/sh {fps[2022]:.2f}->{fps[2025]:.2f} CAGR {fps_cagr:.2%}; diluted share CAGR {sh_cagr:.2%}")
# --- tax / ROIC ---
tax=sum(FY[y]['tax'] for y in (2023,2024,2025)); ni=sum(FY[y]['ni'] for y in (2023,2024,2025))
etr=tax/(ni+tax); print(f"3y filed ETR {etr:.1%} (FY25 13.1% settlement-flattered; 9M26 {148038/373154:.1%})")
ic=lambda y: FY[y]['eq']+FY[y]['debt']-FY[y]['cash']
IC={y:ic(y) for y in FY}
IC_q3=3846294-350936  # equity - (cash 312,307 + STI 38,629), no debt, 2026-09-30
IC_q3=3846294-(312307+38629)
def roic(op,a,b): return op*(1-etr)/((a+b)/2)
r23=roic(FY[2023]['op'],IC[2022],IC[2023]); r24=roic(FY[2024]['op'],IC[2023],IC[2024]); r25=roic(FY[2025]['op'],IC[2024],IC[2025])
rttm=roic(ttm['op'],IC[2025],IC_q3)
print("IC",IC,"Q3'26",IC_q3)
print(f"ROIC FY23 {r23:.1%} FY24 {r24:.1%} FY25 {r25:.1%} TTM {rttm:.1%}; trend FY23->TTM {100*(rttm-r23):.1f} pts")
# --- OCF/NI 3y, SBC, balance, commitments ---
ocf3=sum(FY[y]['ocf'] for y in (2023,2024,2025)); print(f"OCF/NI FY23-25: {ocf3/ni:.2f} (OCF {ocf3:,} NI {ni:,}); V7 threshold 0.5")
sbc_ttm=146046-116481+140505
print(f"TTM SBC (FY25 CF 146,046 - 9M25 CF 116,481 + 9M26 CF 140,505) = {sbc_ttm:,} = {sbc_ttm/ttm['rev']:.2%} of TTM revenue")
fcf_sbc=ttm['fcf']-sbc_ttm; print(f"TTM FCF {ttm['fcf']:,}; after SBC {fcf_sbc:,} ({fcf_sbc/ttm['rev']:.1%}); FY25 after SBC {FY[2025]['fcf']-FY[2025]['sbc']:,}")
SH=59.306; PX=85.02; NETCASH=350936
mc=SH*PX*1000; ev=mc-NETCASH
print(f"mcap (diluted {SH}M x {PX}) = {mc/1e3:,.0f}M ; EV {ev/1e3:,.0f}M ; net cash 350.9M")
print(f"EV/FCF TTM {ev/ttm['fcf']:.1f}x ; after SBC {ev/fcf_sbc:.1f}x ; FCF yield {ttm['fcf']/mc:.1%} ; after SBC {fcf_sbc/mc:.1%}")
print(f"Off-BS: purchase obligations 342,548 + guarantees 2,595 = {345143:,} = {345143/mc:.1%} of mcap")
print(f"P/E TTM GAAP: EPS {2.41+3.77:.2f} -> {PX/(2.41+3.77):.1f}x ; TTM non-GAAP EPS {3.24+8.18:.2f} -> {PX/(3.24+8.18):.1f}x ; FY26 guide mid non-GAAP 11.22 -> {PX/11.22:.1f}x")
ebitda_ttm=ttm['op']+ (62374*0)  # D&A TTM unknown -> not used
print("Net debt/EBITDA: no debt, net cash -> +2 (EBITDA not needed)")
sbc_ps=sbc_ttm/SH/1000; amort_ps=(106374+ (0))/SH/1000
print(f"SBC per share TTM {sbc_ps:.2f}; 9M26 amortization of acquired intangibles per share {106374/SH/1000:.2f}")
# FY26 guidance-implied FCF
for m in (0.10,0.12,0.13,0.14): print(f"FY26 FCF at {m:.0%} of 3,180M = {m*3180:.0f}M ; implied Q4 FCF = {m*3180-310.92:.0f}M (Q4'25 {155.978:.0f}M)")
