"""APP FA calc 2026-12-11. All inputs from filings/8-K (see research/2026-12-11-app.md)."""
import numpy as np
from scipy.optimize import brentq

# ---- quarterly facts ($M) ----
rev = {"Q4'25":1657.9,"Q1'26":5950.95-2184.815-1923.7-0, "Q2'26":1923.7,"Q3'26":2184.815}
# Q1'26 = 9M - Q2 - Q3
rev["Q1'26"] = 5950.950-1923.7-2184.815
opi = {"Q4'25":1275.2,"Q1'26":4643.178-1494.3-1708.968,"Q2'26":1494.3,"Q3'26":1708.968}
cogs= {"Q4'25":183.5,"Q1'26":429.4-225.8,"Q2'26":225.8,"Q3'26":240.765}
sbc = {"Q4'25":80.5,"Q1'26":169.3-85.8,"Q2'26":85.8,"Q3'26":84.165}
ocf = {"Q4'25":1313.7,"Q1'26":3589.275-869.0-1429.0,"Q2'26":869.0,"Q3'26":1429.0}
fcf = {"Q4'25":1309.2,"Q1'26":None,"Q2'26":863.3,"Q3'26":1418.0}  # Q1 FCF/capex not retrieved
for k in rev: print(k, "rev %.1f opm %.1f%% gm %.1f%% sbc%% %.1f"%(rev[k],opi[k]/rev[k]*100,(1-cogs[k]/rev[k])*100,sbc[k]/rev[k]*100))
ttm_rev=sum(rev.values()); ttm_op=sum(opi.values()); ttm_cogs=sum(cogs.values()); ttm_sbc=sum(sbc.values()); ttm_ocf=sum(ocf.values())
# FCF TTM: company-reported FCF for 3 qtrs + Q1 OCF (Q1 capex/lease unknown, <~10M)
ttm_fcf=fcf["Q4'25"]+ocf["Q1'26"]+fcf["Q2'26"]+fcf["Q3'26"]
print("TTM rev %.1f op %.1f (%.1f%%) GM %.1f%% SBC %.1f (%.2f%%) OCF %.1f FCF~%.1f (%.1f%%)"%(ttm_rev,ttm_op,ttm_op/ttm_rev*100,(1-ttm_cogs/ttm_rev)*100,ttm_sbc,ttm_sbc/ttm_rev*100,ttm_ocf,ttm_fcf,ttm_fcf/ttm_rev*100))
prior_ttm = 999.5+(2417.7-1258.8)+1258.8+1405.045
print("TTM rev growth %.1f%%"%((ttm_rev/prior_ttm-1)*100))
eps_ttm=3.24+(7.32-3.76)+3.76+4.30; print("TTM GAAP EPS",eps_ttm)
# fiscal years
FY={"2023":dict(rev=1841.762,op=772.411,ocf=1061.510,fcf=1037.094,ni=356.711,sbc=342.551,sh=362.589,cogs=356.613),
    "2024":dict(rev=3224.058,op=1910.956,ocf=2099.011,fcf=2073.360,ni=1579.776,sbc=357.431,sh=347.808,cogs=520.613),
    "2025":dict(rev=5480.717,op=4151.914,ocf=3971.094,fcf=3951.952,ni=3333.751,sbc=207.958,sh=341.970,cogs=665.140)}
for y,d in FY.items(): print(y,"opm %.1f gm %.1f fcfm %.1f sbc%% %.1f fcf/sh %.3f"%(d['op']/d['rev']*100,(1-d['cogs']/d['rev'])*100,d['fcf']/d['rev']*100,d['sbc']/d['rev']*100,d['fcf']/d['sh']))
gm_avg=np.mean([(1-d['cogs']/d['rev'])*100 for d in FY.values()]); print("GM 3y avg %.1f"%gm_avg)
print("Rev CAGR FY23-25 (2y) %.1f%%"%(((5480.717/1841.762)**0.5-1)*100))
print("FCF/sh CAGR FY23-25 (2y) %.1f%%"%((((3951.952/341.970)/(1037.094/362.589))**0.5-1)*100))
print("Share CAGR FY23->Q3'26 (2.75y) %.2f%%"%(((334.8/362.589)**(1/2.75)-1)*100), " FY23->FY25 %.2f%%"%(((341.970/362.589)**0.5-1)*100))
print("OCF/NI 3y %.2f"%(sum(d['ocf'] for d in FY.values())/sum(d['ni'] for d in FY.values())))
# ROIC
t=769.815/(3911.053+769.815); nopat=ttm_op*(1-t); ic=3298.702+3516.136-3173.731
print("tax9M %.3f NOPAT %.0f IC(ex-cash) %.0f ROIC %.0f%%; incl-cash IC %.0f ROIC %.0f%%"%(t,nopat,ic,nopat/ic*100,3298.702+3516.136,nopat/(3298.702+3516.136)*100))
ic24=1089.818+3508.983-697.030; n24=1910.956*(1-0.014); n24s=1910.956*0.79
print("FY24 ROIC eff-tax %.0f%% stat-21%% %.0f%% ; FY25 ROIC %.0f%%"%(n24/ic24*100,n24s/ic24*100,4151.914*(1-0.131)/(2134.671+3512.987-2487.096)*100))
# market
px=437.00; sh=334.8; mcap=px*sh/1000; debt=3550.0; cash=3173.731; nd=(debt-cash)/1000
ev=mcap+nd; ebitda_ttm=1398.7+5013.0
print("mcap %.1fB EV %.1fB netdebt %.3fB ND/EBITDA %.2f EV/FCF %.1f FCFy %.2f%% FCF-SBC y %.2f%% P/E ttm %.1f EV/Sales %.1f int cov 9M %.1f"%(mcap,ev,nd,nd*1000/ebitda_ttm,ev*1000/ttm_fcf,ttm_fcf/mcap/10,(ttm_fcf-ttm_sbc)/mcap/10,px/eps_ttm,ev*1000/ttm_rev,4643.178/153.381))
print("fwd P/E (aggregator, yfinance implied fwd EPS %.2f from 399.21/19.1) at 437 -> %.1f"%(399.21/19.1,437/(399.21/19.1)))
print("commitments 702.8/mcap %.2f%%"%(702.8/ (mcap*1000)*100))
print("off high: 437 vs 738.01 -> %.1f%%"%((437/738.01-1)*100))

# ---- reverse DCF ----
def dcf(f0,g,r=0.09,tg=0.03,n=10):
    pv=0;f=f0
    for i in range(1,n+1):
        f*=1+g; pv+=f/(1+r)**i
    tv=f*(1+tg)/(r-tg); return pv+tv/(1+r)**n
eq_target=px*sh+ (debt-cash)   # EV in $M; DCF of FCF (after interest) treated as equity -> compare to mcap
for name,base in [("FCF pre-SBC",ttm_fcf),("FCF after SBC",ttm_fcf-ttm_sbc),("Run-rate: Q4 guide EBITDA 2010 x4 x72.5% less SBC",2010*4*0.725-ttm_sbc)]:
    g=brentq(lambda g: dcf(base,g)-px*sh,-0.2,0.8)
    print("Reverse DCF %-48s base %.0f implied 10y FCF growth %.1f%%"%(name,base,g*100))
# also at pass prices later
# ---- scenarios ----
rev26=5950.950+2380.0   # 9M filed + Q4 guide midpoint (management guidance)
def scen(name,gs,margin,mult,shr_chg,fade_to=0.03):
    # revenue path 2027-2031 explicit, fade to 3% by yr10
    g=list(gs)
    while len(g)<10: g.append(g[-1]+(fade_to-g[-1])/(10-len(g)+0) if False else g[-1]-(g[-1]-fade_to)/(10-len(g)))
    r=rev26; revs=[]
    for x in g: r*=1+x; revs.append(r)
    f=[x*margin for x in revs]            # owner FCF (after SBC)
    shares=[sh*(1+shr_chg)**(i+1) for i in range(10)]
    # A: year-n FCF/share x multiple
    A={n:f[n-1]/shares[n-1]*mult for n in (3,5)}
    # B: DCF at t (value of flows after t incl terminal), per share
    def dcf_at(t):
        pv=sum(f[i]/(1+0.09)**(i+1-t) for i in range(t,10)); tv=f[9]*1.03/(0.06)/(1.09)**(10-t); return pv+tv
    B={0:(dcf_at(0)-(debt-cash))/sh,3:dcf_at(3)/shares[2],5:dcf_at(5)/shares[4]}
    A0={n:A[n]/(1.09**n) for n in A}
    return dict(name=name,rev29=revs[2],f29=f[2],fps29=f[2]/shares[2],A=A,B=B,A0=A0,revs=revs,g=g)
S={"Bear":scen("Bear",[0.05,-0.05,0.00,0.03,0.03],0.45,15,-0.02),
   "Base":scen("Base",[0.28,0.20,0.15,0.12,0.10],0.56,22,-0.02),
   "Bull":scen("Bull",[0.38,0.28,0.22,0.18,0.15],0.62,30,-0.015)}
W={"Bear":.25,"Base":.50,"Bull":.25}
tot0=tot3=tot5=0
print("\nScenario table (FY26E rev base %.0f = 9M filed + Q4 guide mid)"%rev26)
for k,s in S.items():
    v0=(s['B'][0]+s['A0'][3])/2; v3=(s['B'][3]+s['A'][3])/2; v5=(s['B'][5]+s['A'][5])/2
    s.update(v0=v0,v3=v3,v5=v5)
    print("%-4s rev29 %.0f owner FCF29 %.0f FCF/sh29 %.2f | A y3 %.0f y5 %.0f | B today %.0f y3 %.0f y5 %.0f | value today(avg B, A disc) %.0f | y3 avg %.0f (%.1f%%/yr) y5 avg %.0f (%.1f%%/yr)"%(k,s['rev29'],s['f29'],s['fps29'],s['A'][3],s['A'][5],s['B'][0],s['B'][3],s['B'][5],v0,v3,((v3/px)**(1/3)-1)*100,v5,((v5/px)**(1/5)-1)*100))
    tot0+=W[k]*v0; tot3+=W[k]*v3; tot5+=W[k]*v5
print("Weighted today %.0f vs %.2f = %+.1f%% ; y3 %.0f ; y5 %.0f"%(tot0,px,(tot0/px-1)*100,tot3,tot5))
bear,bull=S['Bear']['v0'],S['Bull']['v0']
print("Asymmetry (bull-px)/(px-bear) = %.2f:1 ; bear leg above price? %s"%((bull-px)/(px-bear),bear>px))
# sensitivity: P(bear)=40
for wb,wm,wu in [(.4,.4,.2),(.25,.5,.25)]:
    w=wb*S['Bear']['v0']+wm*S['Base']['v0']+wu*S['Bull']['v0']; print("weights %.2f/%.2f/%.2f -> %.0f (%+.1f%%)"%(wb,wm,wu,w,(w/px-1)*100))
# pass price for 2:1 and weighted >=+15%
import scipy.optimize as so
f2=lambda p:(bull-p)/(p-bear)-2.0; p2=so.brentq(f2,bear+1,bull-1); print("price for 2:1 asymmetry: %.0f ; for weighted>=+15%%: %.0f"%(p2,tot0/1.15))
# FCF-margin/ multiple-only sensitivity of base: today value
