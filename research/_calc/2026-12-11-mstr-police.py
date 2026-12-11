# Police re-run, MSTR 2026-12-11. Inputs re-pulled from EDGAR 10-Q Q3-26 and weekly 8-Ks (see report).
btc=853_000; px=64.33; conv=6_710.659
pref_filed=14_109.839
# STRC buybacks after 9/30 (10-Q MD&A Oct1-25; 8-Ks 11-02,11-09,11-16,11-23,11-30,12-07)
strc_bb_sh=[7_050_335,2_092_035,1_887_464,2_282_510,2_183_747,2_316_243,3_033_157]
strc_bb=sum(strc_bb_sh); strc_now=90_964_532-strc_bb
pref_pf=pref_filed-strc_bb*100/1e6
print("STRC retired sh",strc_bb,"STRC left sh",strc_now,"pref pro forma $M",round(pref_pf,1))
# burden: dividends on stated $100 (STRF liq pref 103.57 but dividend on $100 stated)
div={'STRF':12_839_689*100*.10,'STRC':strc_now*100*.12,'STRE':879.083e6*.10,'STRK':14_020_744*100*.08,'STRD':14_024_221*100*.10}
pdiv=sum(div.values())/1e6; cint=17.3*2
print({k:round(v/1e6,1) for k,v in div.items()},"pref div",round(pdiv,1),"+conv int",cint,"burden",round(pdiv+cint,1))
usd=3_700+813.5
print("USD assets 9/30 5.80B -> 12/06",usd, "change",usd-5_800)
# shares
cover=402_714_357+19_640_250
atm=[1_178_552,2_051_348,2_087_040,1_925_676,254_144,4_371_371]
sh=(cover+sum(atm))/1e6
print("shares M",round(sh,2),"research 430.7 diff",round(sh-430.7,2))
# V4 3-yr
pre=(15_004_100+1_964_025)*10/1e6
yrs=(2026+298/365)-(2024+31/365)
print("shares 2024-02-01 split-adj",pre,"CAGR",round(((cover/1e6)/pre)**(1/yrs)-1,4),"yrs",round(yrs,2))
def nav(bp,pref,usdc): return (btc*bp/1e6-conv-pref+(usd if usdc else 0))/sh
print("\nNAV grid (per share) / premium of $64.33")
for bp in (47_100,47_500,50_790):
  for lab,pref in (("filed",pref_filed),("pf",pref_pf)):
    for u in (False,True):
      n=nav(bp,pref,u); print(f"BTC {bp} pref {lab:5s} usd {u!s:5s} NAV ${n:6.2f} prem {px/n-1:+.1%}")
for bp in (47_500,50_790):
  bv=btc*bp/1e6; mc=sh*px
  for lab,pref in (("filed",pref_filed),("pf",pref_pf)):
    print(f"BTC {bp} {lab}: mcap {mc:,.0f} EV/BTC {(mc+conv+pref-usd)/bv:.3f} mcap/BTC {mc/bv:.3f}")
# leverage: d NAV / d BTC at 47.5k pf+usd
n0=nav(47_500,pref_pf,True); n1=nav(47_500*1.1,pref_pf,True); print("NAV beta to +10% BTC:",round(n1/n0-1,3))
print("runway: USD/burden yrs",round(usd/(pdiv+cint),2),"; USD outflow 9/30-12/06 annualized $M",round((5_800-usd)/(67/365)),"-> months",round(usd/((5_800-usd)/(67/365))*12,1))
# Police scenarios, 18-month horizon, price = mNAV*BTCval - conv - pref + usd, burden funded by ATM at that price
def val(bp,m,months=18,burden=pdiv+cint,pref=pref_pf):
    s=sh; u=usd
    # burden over horizon paid from USD first (reserve), so no dilution until USD < 12 months burden
    need=burden*months/12
    use=min(need,max(u-burden,0)); u-=use; rem=need-use
    eq=m*btc*bp/1e6-conv-pref+u
    if rem>0 and eq>0: s+=rem/(eq/s)
    eq=m*btc*bp/1e6-conv-pref+u-0  # equity
    return max(eq,0)/s
print("\nPolice 18-month scenarios")
for lab,bp,m in (("tail BTC 30k mNAV .85",30_000,.85),("bear BTC 38.8k mNAV .90",38_800,.90),("flat BTC 47.5k mNAV 1.0",47_500,1.0),("base BTC 60k mNAV 1.05",60_000,1.05),("bull BTC 80k mNAV 1.2",80_000,1.2)):
    v=val(bp,m); print(f"{lab}: ${v:.2f} ({v/px-1:+.1%})  IBIT-equivalent BTC move {bp/47_500-1:+.1%}")
