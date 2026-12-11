# MSTR held review 2026-12-11. All inputs sourced in the report. Opinion assumptions labeled.
import math
# ---- inputs
btc = 853_000            # BTC, 8-K Item 7.01 as of 2026-12-06 (secondary copies: cryptonomist, cryptotimes)
btc_px_ref = 50_790      # CoinGecko via cryptotimes, 2026-12-09 18:00 UTC (latest verified; 12-10/11 not verified)
px = 64.33               # MSTR close 2026-12-10 (massive.com prev close, retrieved 2026-12-11 16:17Z)
px_intra = 61.74         # 2026-12-11 11:02 ET intraday (massive.com, delayed)
conv = 6_710.7           # $M principal, 10-Q 9/30/26 (1010+1500+800+2000+603.659+800)
pref_filed = 14_109.839  # $M liquidation pref 9/30/26 (10-Q)
usd_assets = 3_700+813.5 # $M USD reserve + USD cash at 2026-12-06 (8-K)
shA, shB = 402.714357, 19.640250   # M shares at 2026-10-25 (10-Q cover)
atm_known = 2.087040+1.925676+4.371371   # M shares sold weeks to 11-15, 11-22, 12-06 (8-Ks, partly secondary)
sh = shA+shB+atm_known
print("shares M (lower bound)", round(sh,2), "base 10-Q", round(shA+shB,2))
# post-quarter STRC buybacks: derived STRC notional $8.18B at 11-01 (sec-api, derived) less known later buys
strc_930=9_096.453
strc_nov1=8_180.0
later=(2.282510+2.316243+3.033157)*100  # $M notional, 8-Ks Nov 16 / Nov 30 / Dec 7 weeks
pref_pf = pref_filed-(strc_930-strc_nov1)-later
print("pref pro forma", round(pref_pf,0), "later buys $M", round(later,1))
def nav(btcpx, pref, usd=False):
    v = btc*btcpx/1e6 - conv - pref + (usd_assets if usd else 0)
    return v
for label,pref in (("filed 9/30",pref_filed),("pro forma",pref_pf)):
  for usd in (False,True):
    for bp in (47_000,50_790,55_000):
      n=nav(bp,pref,usd); ps=n*1e6/ (sh*1e6)
      print(f"NAV {label:10s} usd={usd!s:5s} BTC {bp}: ${n:,.0f}M  ${ps:,.2f}/sh  price {px} prem {px/ps-1:+.1%}")
btcv = btc*btc_px_ref/1e6
mcap = sh*px
for label,pref in (("filed",pref_filed),("pro forma",pref_pf)):
    ev = mcap+conv+pref-usd_assets
    print(label,"mcap",round(mcap),"EV",round(ev),"BTC val",round(btcv),"mNAV (EV/BTC)",round(ev/btcv,3),"mcap/BTC",round(mcap/btcv,3))
print("BTC/share sats", round(btc/ (sh*1e6)*1e8))
# burden
pf = {'STRF':(1329.807,.10),'STRC':(9096.453,.12),'STRE':(879.083,.10),'STRK':(1402.074,.08),'STRD':(1402.422,.10)}
pdiv = sum(a*r for a,r in pf.values()); print("pref div $M/yr @9/30", round(pdiv,1))
cn = {'2028':(1010,.00625),'2029':(1500,0),'2030A':(800,.00625),'2030B':(2000,0),'2031':(603.659,.00875),'2032':(800,.0225)}
ci = sum(a*r for a,r in cn.values()); print("conv interest $M/yr", round(ci,1), "total", round(pdiv+ci,1))
print("reserve months at $1.51B/yr:", round(3700/1510*12,1), " at 1.60B:", round(3700/1600*12,1))
# puts within 24 months of 2026-12-11 (to 2028-12-11)
puts = {'2028 (put 2027-09-15)':1010,'2030B (2028-03-01)':2000,'2029 (2028-06-01)':1500,'2030A (2028-09-15)':800,'2031 (2028-09-15)':603.659}
print("puts <=24m", sum(puts.values()), "vs USD assets", usd_assets)
# P&L
cost=22*91.99; v=22*px; vi=22*px_intra
print("cost",round(cost,2),"val",round(v,2),"pnl",round(v-cost,2),round((v/cost-1)*100,1),"intraday",round(vi-cost,2),round((vi/cost-1)*100,1))
print("pos weight vs BTC-per-share: Dec price vs 11-27 close 81.62:", round(px/81.62-1,3))
# ---- scenarios (opinion assumptions)
DIV=1_600.0  # $M/yr preferred+interest burden funded by new common at the then price (BTC held flat)
def run(btc_y3, btc_y5, m, pref=pref_filed, r=0.10, usdA=usd_assets):
    out={}
    for yrs,bp in ((3,btc_y3),(5,btc_y5)):
        s=sh; usd=usdA
        # each year issue common to fund burden; price proxy = equity value per share at that year's BTC (linear path)
        for y in range(1,yrs+1):
            pxy = 50_790*(bp/50_790)**(y/yrs)
            eq = m*(btc*pxy/1e6) - conv - pref + usd   # EV=m*BTC value; equity = EV - claims + USD
            ps = max(eq,0)/s
            s += DIV/max(ps,1.0) if ps>1 else 0
        eq = m*(btc*bp/1e6) - conv - pref + usd
        ps=max(eq,0)/s
        out[yrs]=(ps,s)
    return out
sc = {'Bear':(30_000,30_000,0.90,.25),'Base':(75_000,100_000,1.10,.50),'Bull':(140_000,200_000,1.30,.25)}
val={}
for k,(b3,b5,m,w) in sc.items():
    o=run(b3,b5,m)
    v0=o[3][0]/1.10**3
    # reference C: re-rate only at today's BTC, no dilution
    c = max(m*(btc*btc_px_ref/1e6)-conv-pref_filed+usd_assets,0)/sh
    val[k]=(v0,w)
    print(f"{k}: yr3 ${o[3][0]:.2f} (sh {o[3][1]:.0f}M) yr5 ${o[5][0]:.2f} (sh {o[5][1]:.0f}M); A today ${v0:.2f}; C re-rate only ${c:.2f}; 3y ret {(o[3][0]/px)**(1/3)-1:+.1%}/yr 5y {(o[5][0]/px)**(1/5)-1:+.1%}/yr")
W=sum(v*w for v,w in val.values()); print("weighted", round(W,2), f"{W/px-1:+.1%}")
asym=(val['Bull'][0]-px)/(px-val['Bear'][0]); print("asym", round(asym,2))
# implied BTC yr-3 price at base mNAV 1.10 and 1.0 for price today (method A)
def solve(m):
    lo,hi=10_000,400_000
    for _ in range(80):
        mid=(lo+hi)/2
        if run(mid,mid,m)[3][0]/1.1**3<px: lo=mid
        else: hi=mid
    return mid
for m in (1.0,1.10):
    b=solve(m); print("implied yr3 BTC at mNAV",m, round(b), f"CAGR {(b/50_790)**(1/3)-1:+.1%}")
# sensitivity: base with 1.0 mNAV; bear with equity floor
