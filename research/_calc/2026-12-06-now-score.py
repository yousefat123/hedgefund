"""NOW FA score per frameworks/fa-metric-spec.md. Sub-scores assigned from thresholds using inputs in 2026-12-06-now-fin.py / -val.py."""
# ROIC history (gross IC = equity + debt; NOPAT = GAAP op income x (1-25%))
eq={2022:5032,2023:7628,2024:9609,2025:12964,"S26":13096}; debt={2022:1486,2023:1488,2024:1489,2025:1491,"S26":7524}
ic={k:eq[k]+debt[k] for k in eq}
op={2023:762,2024:1364,2025:1824,"TTM":1493}
r23=op[2023]*.75/((ic[2022]+ic[2023])/2); r24=op[2024]*.75/((ic[2023]+ic[2024])/2); r25=op[2025]*.75/((ic[2024]+ic[2025])/2)
rT=op["TTM"]*.75/((ic[2025]+ic["S26"])/2)
print("ROIC FY23 %.1f%% FY24 %.1f%% FY25 %.1f%% TTM %.1f%%; TTM-FY23 %.1f pts; TTM-FY25 %.1f pts"%(100*r23,100*r24,100*r25,100*rT,100*(rT-r23),100*(rT-r25)))
P={}
P["P1"]=dict(ROIC=-1,ROIC_trend=0,GM_vs_3yr=-2,OpM=-1,FCFm_afterSBC=+1)
P["P2"]=dict(RevCAGR=+1,RevTTM=+1,FCFps_CAGR=+2,Guidance=0)
P["P3"]=dict(FwdPE=None,EV_FCF_afterSBC=-1,FCF_yield_afterSBC=0,RevDCF=+1,ScenarioVsPrice=+2)
P["P4"]=dict(ND_EBITDA=+1,IntCov=0,OCF_NI=+2,OffBS=0)
P["P5"]=dict(ShareChg=-1,SBC=-2,CustConc=0,Moat=+1,Gov=-2)
W=dict(P1=.25,P2=.20,P3=.25,P4=.15,P5=.15)
def comp(P):
    sc={}
    for k,d in P.items():
        v=[x for x in d.values() if x is not None]; sc[k]=50*sum(v)/len(v)
    return sc, sum(W[k]*sc[k] for k in sc)
sc,c=comp(P); print({k:round(v,1) for k,v in sc.items()}, "composite %.1f -> %d"%(c,round(c)))
def band(c): return "Buy" if c>=65 else "Buy on weakness" if c>=45 else "Watchlist" if c>=30 else "Pass" if c>=0 else "Avoid"
print("band",band(round(c)))
# variants
import copy
v1=copy.deepcopy(P); v1["P1"]["FCFm_afterSBC"]=+2; v1["P3"]["EV_FCF_afterSBC"]=+1; v1["P3"]["FCF_yield_afterSBC"]=+1; v1["P3"]["RevDCF"]=+2
s,c1=comp(v1); print("Variant A, SBC added back (as-filed FCF metrics, non-consistent): composite %.1f %s"%(c1,band(round(c1))))
v2=copy.deepcopy(P); v2["P5"]["Gov"]=+1
s,c2=comp(v2); print("Variant B, governance = minor issue (+1) instead of probe (-2): %.1f %s"%(c2,band(round(c2))))
v3=copy.deepcopy(P); v3["P1"]["ROIC"]=0; v3["P5"]["Moat"]=0
s,c3=comp(v3); print("Variant C, net-of-cash ROIC 12.4%% (0) and moat moderate (0): %.1f %s"%(c3,band(round(c3))))
v4=copy.deepcopy(P); v4["P1"]["FCFm_afterSBC"]=+2; v4["P3"]["EV_FCF_afterSBC"]=+1; v4["P3"]["FCF_yield_afterSBC"]=+1; v4["P3"]["RevDCF"]=+2; v4["P5"]["Gov"]=+1; v4["P1"]["ROIC"]=0
s,c4=comp(v4); print("Variant D, all generous combined: %.1f %s"%(c4,band(round(c4))))
v5=copy.deepcopy(P); v5["P3"]["ScenarioVsPrice"]=+1  # if discount rate 10%: +22% => +1
s,c5=comp(v5); print("Variant E, scenario value +22%% at 10%% discount (+1): %.1f %s"%(c5,band(round(c5))))
