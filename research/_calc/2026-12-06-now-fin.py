# NOW financials. All $M, per-share split-adjusted (5-for-1 effective 2025-12-17). Inputs from filings (see report).
price = 84.46          # 2026-12-04 close (marketscreener, aggregator, single source)
dil_sh = 1043.0        # Q3'26 diluted wtd avg shares (M), 8-K 2026-10-28
basic_out = 1037.917   # 10-Q balance sheet 2026-09-30
# quarterly
q = {
 "Q4'25": dict(rev=3568, gp=2734, op=443, ocf=2238, capex=238, sbc=494, ni=401),
 "Q1'26": dict(rev=3770, gp=2830, op=503, ocf=1670, capex=141, sbc=547, ni=469),
 "Q2'26": dict(rev=3987, gp=2818, op=162, ocf=587,  capex=114, sbc=652, ni=298),
 "Q3'26": dict(rev=4106, gp=2895, op=385, ocf=839,  capex=91,  sbc=630, ni=277),
}
fy = {
 2022: dict(rev=7245, gp=None, op=355, ocf=2723, capex=550, sbc=1401, ni=325, sh=203.535*5),
 2023: dict(rev=8971, gp=7050, op=762, ocf=3398, capex=694, sbc=1604, ni=1731, sh=205.591*5),
 2024: dict(rev=10984, gp=8697, op=1364, ocf=4267, capex=852, sbc=1746, ni=1425, sh=1042.113),
 2025: dict(rev=13278, gp=10295, op=1824, ocf=5444, capex=868, sbc=1955, ni=1748, sh=1046.691),
}
ttm = {k: sum(v[k] for v in q.values()) for k in ["rev","gp","op","ocf","capex","sbc","ni"]}
ttm["fcf"] = ttm["ocf"]-ttm["capex"]
print("TTM", ttm)
for n,v in q.items():
    print(n, "rev",v["rev"],"GM %.1f%%"%(100*v["gp"]/v["rev"]),"OpM %.1f%%"%(100*v["op"]/v["rev"]),
          "FCF",v["ocf"]-v["capex"],"FCFm %.1f%%"%(100*(v["ocf"]-v["capex"])/v["rev"]),"SBC%% %.1f"%(100*v["sbc"]/v["rev"]))
# prior-year quarters for growth: 9M25 rev 9710 (8-K), Q4'24 2957
ttm_prev = 9710+2957
print("TTM rev growth %.1f%%" % (100*(ttm["rev"]/ttm_prev-1)), "prev TTM", ttm_prev)
print("Q3 yoy 20.5%% (filed); 9M yoy %.1f%%"%(100*(11863/9710-1)))
print("TTM GM %.1f%% OpM %.1f%% FCFm %.1f%% SBC%% %.1f%% FCF-SBC %d (%.1f%%)" % (
  100*ttm["gp"]/ttm["rev"],100*ttm["op"]/ttm["rev"],100*ttm["fcf"]/ttm["rev"],100*ttm["sbc"]/ttm["rev"],
  ttm["fcf"]-ttm["sbc"],100*(ttm["fcf"]-ttm["sbc"])/ttm["rev"]))
for y,v in fy.items():
    fcf=v["ocf"]-v["capex"]
    print(y,"rev",v["rev"],"GM",None if v["gp"] is None else round(100*v["gp"]/v["rev"],1),"OpM %.1f"%(100*v["op"]/v["rev"]),
          "FCF",fcf,"FCFm %.1f"%(100*fcf/v["rev"]),"SBC%% %.1f"%(100*v["sbc"]/v["rev"]),"FCF/sh %.3f"%(fcf/v["sh"]),"FCF-SBC/sh %.3f"%((fcf-v["sbc"])/v["sh"]))
gm3 = [100*fy[y]["gp"]/fy[y]["rev"] for y in (2023,2024,2025)]
print("3yr avg GM %.2f, TTM GM delta %.2f pts"%(sum(gm3)/3, 100*ttm["gp"]/ttm["rev"]-sum(gm3)/3))
print("Rev CAGR FY22-25 %.1f%%"%(100*((13278/7245)**(1/3)-1)))
f22=(2723-550)/fy[2022]["sh"]; f25=(5444-868)/fy[2025]["sh"]
print("FCF/sh CAGR FY22-25 %.1f%%"%(100*((f25/f22)**(1/3)-1)))
s22=(2723-550-1401)/fy[2022]["sh"]; s25=(5444-868-1955)/fy[2025]["sh"]
print("FCF-SBC/sh CAGR FY22-25 %.1f%%"%(100*((s25/s22)**(1/3)-1)))
print("Share CAGR FY22-25 %.2f%%/yr"%(100*((fy[2025]['sh']/fy[2022]['sh'])**(1/3)-1)))
# OCF/NI 3yr cumulative FY23-25
print("OCF/NI FY23-25 %.2f"%((3398+4267+5444)/(1731+1425+1748)), " V7 threshold 0.5")
# balance sheet 2026-09-30
cash_inv = 2393+2214+2354; debt=2086+5438; eq=13096
net_debt = debt-cash_inv
mcap = price*dil_sh
ev = mcap+net_debt
print("cash&inv",cash_inv,"debt",debt,"net debt",net_debt,"mcap %.0f EV %.0f"%(mcap,ev))
# D&A TTM: Q3'26 amort 198; 9M amort 494, dep 465; 9M25 amort 79, dep 365; FY25 D&A 738
da_9m26=494+465; da_q4_25=738-(79+365); da_ttm=da_9m26+da_q4_25
ebitda=ttm["op"]+da_ttm
print("D&A TTM",da_ttm,"EBITDA",ebitda,"ND/EBITDA %.2f"%(net_debt/ebitda))
int_ttm=153+(23-18)
print("Interest exp TTM",int_ttm,"coverage %.1fx"%(ttm["op"]/int_ttm),"| Q3 run-rate x4 = %d -> %.1fx"%(81*4,ttm["op"]/(81*4)))
# EV multiples
print("EV/FCF reported %.1fx; after SBC %.1fx; FCF yield reported %.2f%%; after SBC %.2f%%"%(
  ev/ttm["fcf"], ev/(ttm["fcf"]-ttm["sbc"]), 100*ttm["fcf"]/mcap, 100*(ttm["fcf"]-ttm["sbc"])/mcap))
fy25f=5444-868
print("FY25 basis: EV/FCF %.1fx; after SBC %.1fx; yield after SBC %.2f%%"%(ev/fy25f, ev/(fy25f-1955), 100*(fy25f-1955)/mcap))
print("EV/Sales TTM %.2fx"%(ev/ttm["rev"]))
# off-BS commitments
offbs = 262+432+606+737+2800+1600+355
print("Off-BS commitments",offbs,"= %.1f%% of mcap"%(100*offbs/mcap))
# ROIC (gross IC = equity+debt) and net-of-cash IC
t=0.25
nopat_ttm=ttm["op"]*(1-t)
ic = {"Dec24":9609+1489,"Dec25":12964+1491,"Sep26":13096+7524}
icn= {"Dec25":12964+1491-10055,"Sep26":13096+7524-cash_inv}
print("NOPAT TTM %.0f"%nopat_ttm)
print("ROIC TTM gross-IC avg(Dec25,Sep26) %.1f%%; end-IC %.1f%%"%(100*nopat_ttm/((ic['Dec25']+ic['Sep26'])/2),100*nopat_ttm/ic['Sep26']))
print("ROIC TTM net-of-cash IC avg %.1f%%; end %.1f%%"%(100*nopat_ttm/((icn['Dec25']+icn['Sep26'])/2),100*nopat_ttm/icn['Sep26']))
print("ROIC FY25 gross avg(Dec24,Dec25) %.1f%%"%(100*1824*(1-t)/((ic['Dec24']+ic['Dec25'])/2)))
# FY26E guidance-derived (guidance, not filed): rev = 9M + Q4 sub guide mid + services ~118
rev26=11863+4250+118
ocf26=0.37*rev26; capex26=346+ (0.4*238)  # rough; flagged
print("FY26E rev ~%d; guided GAAP OCF 37%% ~%d; capex unknown for Q4 (not guided) -> not used in scoring"%(rev26,ocf26))
