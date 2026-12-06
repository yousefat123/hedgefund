"""Visa (V) financials. Inputs from filings (see research/2026-12-06-v.md Sources). $M unless noted. FY ends Sep 30."""
fy = {
 "FY23": dict(rev=32653, oi=21000, ni=17273, dil=2085, ocf=20755, capex=1059, sbc=765),
 "FY24": dict(rev=35926, oi=23595, ni=19743, dil=2029, ocf=19950, capex=1257, sbc=850, pretax=23916, tax=4173,
              eq=39137, debt=20836, cash=11975, inv=5745, da=1034),
 "FY25": dict(rev=40000, oi=23994, ni=20058, dil=1966, ocf=23059, capex=1482, sbc=897, pretax=24194, tax=4136,
              eq=37909, debt=25171, cash=17164, inv=2832, da=1220),
 "FY26": dict(rev=45903, oi=28110, ni=23504, dil=1907, ocf=23728, capex=1671, sbc=928, tax_rate=0.163,
              eq=36111, debt=22071, cash=12938, inv=1239, da=1403, int_exp=758),
}
for k,v in fy.items():
    v["fcf"]=v["ocf"]-v["capex"]; v["fcf_m"]=v["fcf"]/v["rev"]; v["om"]=v["oi"]/v["rev"]
    v["sbc_pct"]=v["sbc"]/v["rev"]; v["fcf_sbc"]=v["fcf"]-v["sbc"]; v["fcf_ps"]=v["fcf"]/v["dil"]; v["fcf_sbc_ps"]=v["fcf_sbc"]/v["dil"]
    if "eq" in v:
        v["ic"]=v["eq"]+v["debt"]-v["cash"]-v["inv"]
        tr = v["tax_rate"] if "tax_rate" in v else v["tax"]/v["pretax"]
        v["tr"]=tr; v["nopat"]=v["oi"]*(1-tr); v["roic"]=v["nopat"]/v["ic"]
for k,v in fy.items():
    print(k,{a:round(b,4) if isinstance(b,float) else b for a,b in v.items()})
print("rev growth", {k:round(fy[k]["rev"]/fy[p]["rev"]-1,4) for p,k in [("FY23","FY24"),("FY24","FY25"),("FY25","FY26")]})
cagr=lambda a,b,n:(b/a)**(1/n)-1
print("Rev CAGR FY23-26 %.4f"%cagr(fy["FY23"]["rev"],fy["FY26"]["rev"],3))
print("FCF CAGR %.4f ; FCF/sh CAGR %.4f ; FCF-after-SBC/sh CAGR %.4f"%(cagr(fy["FY23"]["fcf"],fy["FY26"]["fcf"],3),cagr(fy["FY23"]["fcf_ps"],fy["FY26"]["fcf_ps"],3),cagr(fy["FY23"]["fcf_sbc_ps"],fy["FY26"]["fcf_sbc_ps"],3)))
print("Share CAGR FY23-26 %.4f"%cagr(fy["FY23"]["dil"],fy["FY26"]["dil"],3))
print("ROIC FY24/25/26 %.3f %.3f %.3f ; trend FY24->26 %.1f pts"%(fy["FY24"]["roic"],fy["FY25"]["roic"],fy["FY26"]["roic"],100*(fy["FY26"]["roic"]-fy["FY24"]["roic"])))
# ROIC sensitivity at non-GAAP tax 17.9%
n=fy["FY26"]; print("ROIC FY26 @17.9%% tax: %.3f"%(n["oi"]*(1-.179)/n["ic"]))
# avg IC
print("ROIC FY26 on avg IC: %.3f"%(n["nopat"]/((n["ic"]+fy["FY25"]["ic"])/2)))
# OCF/NI 3yr
o=sum(fy[k]["ocf"] for k in ["FY24","FY25","FY26"]); ni=sum(fy[k]["ni"] for k in ["FY24","FY25","FY26"])
print("3yr OCF %d NI %d ratio %.3f"%(o,ni,o/ni))
# Quarters (FY26): Q1 10-Q Dec25; Q2 = 6M-Q1; Q3 = 9M-6M; Q4 = FY-9M
Q = {
 "Q1 (Oct-Dec25)": dict(rev=10901, oi=6737, ni=5853, ocf=6780, capex=378, sbc=231),
 "Q2 (Jan-Mar26)": dict(rev=11230, oi=7234, ni=6021, ocf=9788-6780, capex=761-378, sbc=506-231),
 "Q3 (Apr-Jun26)": dict(rev=11633, oi=6877, ni=5628, ocf=16342-9788, capex=1178-761, sbc=728-506),
 "Q4 (Jul-Sep26)": dict(rev=12139, oi=7262, ni=6002, ocf=23728-16342, capex=1671-1178, sbc=928-728),
}
py = {"Q1":9510,"Q2":9594,"Q3":10172,"Q4":None}
for (k,v),p in zip(Q.items(),["Q1","Q2","Q3","Q4"]):
    v["fcf"]=v["ocf"]-v["capex"]
    g = (v["rev"]/py[p]-1) if py[p] else None
    print(k,"rev",v["rev"],"yoy",None if g is None else round(100*g,1),"OM %.1f%%"%(100*v["oi"]/v["rev"]),"FCF",v["fcf"],"FCFm %.1f%%"%(100*v["fcf"]/v["rev"]),"SBC",v["sbc"],"SBC%% %.2f"%(100*v["sbc"]/v["rev"]),"NI",v["ni"])
for key in ["rev","oi","ni","ocf","capex","sbc"]:
    s=sum(v[key] for v in Q.values()); print("sum Q",key,s,"vs FY26",fy["FY26"][key])
# Q4 FY25 revenue = FY25 - 9M FY25
q4py=40000-29276; print("Q4 FY25 rev",q4py,"Q4 FY26 yoy %.1f%%"%(100*(12139/q4py-1)))
# Balance sheet / leverage
ebitda=n["oi"]+n["da"]; nd=n["debt"]-n["cash"]-n["inv"]
print("EBITDA",ebitda,"net debt",nd,"ND/EBITDA %.2f"%(nd/ebitda),"coverage %.1fx"%(n["oi"]/n["int_exp"]))
print("Net debt pro-forma BioCatch $2.4B:",nd+2400,"x %.2f"%((nd+2400)/ebitda))
# Debt maturities next 24 months (Y1 2750 + Y2 1416) vs cash + 2yr FCF
mat24=2750+1416; print("maturities 24m",mat24,"cash+2yrFCF",n["cash"]+n["inv"]+2*n["fcf"])
# Market data (close 2026-12-04 = 430.97)
px=430.97; sh=6002/3.19  # Q4 diluted weighted shares (M)
mc=px*sh; ev=mc+nd
print("Q4 diluted shares %.1fM  mcap %.0f EV %.0f"%(sh,mc,ev))
print("EV/FCF %.1f ; after SBC %.1f ; FCF yield %.2f%% ; after SBC %.2f%%"%(ev/n["fcf"],ev/n["fcf_sbc"],100*n["fcf"]/mc,100*n["fcf_sbc"]/mc))
print("Trailing P/E GAAP %.1f ; EPS 12.32"%(px/12.32), " non-GAAP P/E %.1f (13.27)"%(px/13.27))
for g in [0.12,0.13]: print("FY27 non-GAAP EPS @%.0f%% = %.2f ; fwd P/E %.1f"%(100*g,13.27*(1+g),px/(13.27*(1+g))))
print("Piper FY27 adj EPS 15.13 -> fwd P/E %.1f"%(px/15.13))
print("Commitments 2939 / mcap %.2f%% ; +BioCatch 2400 -> %.2f%%"%(100*2939/mc,100*(2939+2400)/mc))
print("EV/Sales %.1f"%(ev/n["rev"]))
# NI-based cross-check
print("NI/FCF %.3f"%(n["ni"]/n["fcf"]))
print("Own-history P/FCF-after-SBC at FY-ends: FY25 %.1f (px 341.38) ; FY26 %.1f (px 359.33) ; now %.1f"%(341.38/fy["FY25"]["fcf_sbc_ps"],359.33/fy["FY26"]["fcf_sbc_ps"],px/(n["fcf_sbc"]/sh)))
print("Litigation: FY26 provision 1764, payments 3901; FY24-26 avg provision %.0f"%((462+2562+1764)/3))
