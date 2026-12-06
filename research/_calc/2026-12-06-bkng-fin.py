"""BKNG financials: quarters, TTM, fiscal years, ratios. All inputs filed (USD M), post-split per-share (25:1, effective 2026-04-02).
Sources: 10-K FY2025 (filed 2026-02-18), 10-K FY2023 XBRL R-pages, Q2'26 release, 10-Q Q3'26 (filed 2026-11-03), Q3'26 8-K release (2026-11-03).
Quarters Q4'25 are DERIVED = FY2025 - 9M 2025 (filed numbers)."""
SPLIT=25
# fiscal years
FY={2022:dict(rev=17090,oi=5102,ni=3058,ocf=6554,capex=368,sbc=404,da=451,dil=40.052*SPLIT),
    2023:dict(rev=21365,oi=5835,ni=4289,ocf=7344,capex=345,sbc=530,da=504,dil=36.530*SPLIT,tax=1192,int=897),
    2024:dict(rev=23739,oi=7555,ni=5882,ocf=8323,capex=429,sbc=599,da=591,dil=34.1*SPLIT,tax=1410,int=1295),
    2025:dict(rev=26917,oi=8825,ni=5404,ocf=9409,capex=322,sbc=617,da=623,dil=32.6*SPLIT,tax=1428,int=1617)}
for y,d in FY.items():
    d['fcf']=d['ocf']-d['capex']; d['fcfsbc']=d['fcf']-d['sbc']; d['fcfps']=d['fcf']/d['dil']
    print(y,"rev",d['rev'],"opm %.1f%%"%(100*d['oi']/d['rev']),"FCF",d['fcf'],"FCFm %.1f%%"%(100*d['fcf']/d['rev']),"SBC%% %.2f"%(100*d['sbc']/d['rev']),"FCF/sh %.2f"%d['fcfps'],"dil sh %.0f"%d['dil'])
print("Rev CAGR FY22-25 %.2f%%"%(100*((FY[2025]['rev']/FY[2022]['rev'])**(1/3)-1)))
print("FCF CAGR FY22-25 %.2f%%"%(100*((FY[2025]['fcf']/FY[2022]['fcf'])**(1/3)-1)))
print("FCF/sh CAGR FY22-25 %.2f%%"%(100*((FY[2025]['fcfps']/FY[2022]['fcfps'])**(1/3)-1)))
print("Diluted share CAGR FY22-25 %.2f%%/yr"%(100*((FY[2025]['dil']/FY[2022]['dil'])**(1/3)-1)))
cumocf=sum(FY[y]['ocf'] for y in (2023,2024,2025)); cumni=sum(FY[y]['ni'] for y in (2023,2024,2025))
print("3yr OCF/NI (FY23-25) %.2f  (OCF %d, NI %d)"%(cumocf/cumni,cumocf,cumni))
# 9M and quarters (filed)
q={ 'Q1_25':dict(rev=4762,oi=1062,ni=333,ocf=3283,capex=121,sbc=142),
    'Q2_25':dict(rev=6798,oi=2250,ni=895,ocf=3201,capex=64,sbc=154),
    'Q3_25':dict(rev=9008,oi=3483,ni=2748,ocf=1435,capex=64,sbc=150),
    'Q1_26':dict(rev=5532,oi=1271,ni=1083,ocf=3215,capex=107,sbc=141),
    'Q2_26':dict(rev=7352,oi=2500,ni=1950,ocf=3719,capex=76,sbc=140),
    'Q3_26':dict(rev=8893,oi=3418,ni=2717,ocf=1137,capex=68,sbc=146)}
# 9M25 totals filed: rev 20568 oi 6795 ni 3976 ocf 7919 capex 249 sbc(CF) 450
n9_25=dict(rev=20568,oi=6795,ni=3976,ocf=7919,capex=249,sbc=450,da=472,int=1368)
q['Q4_25']={k:FY[2025][k]-n9_25[k] for k in ('rev','oi','ni','ocf','capex','sbc')}
q['Q4_24']=dict(rev=5471)
print("\nQ4'25 derived:",q['Q4_25'])
order=['Q4_25','Q1_26','Q2_26','Q3_26']
prior={'Q4_25':q['Q4_24']['rev'],'Q1_26':q['Q1_25']['rev'],'Q2_26':q['Q2_25']['rev'],'Q3_26':q['Q3_25']['rev']}
tot={k:0 for k in ('rev','oi','ni','ocf','capex','sbc')}
for k in order:
    d=q[k]; d['fcf']=d['ocf']-d['capex']
    print(k,"rev",d['rev'],"yoy %.1f%%"%(100*(d['rev']/prior[k]-1)),"opm %.1f%%"%(100*d['oi']/d['rev']),"NI",d['ni'],"OCF",d['ocf'],"FCF",d['fcf'],"FCFm %.1f%%"%(100*d['fcf']/d['rev']),"SBC",d['sbc'])
    for kk in tot: tot[kk]+=d[kk]
tot['fcf']=tot['ocf']-tot['capex']
print("\nTTM (Q4'25..Q3'26):",tot)
print("check vs 9M26 filed: OCF %d vs 8071; rev %d vs 21777"%(sum(q[k]['ocf'] for k in order[1:]),sum(q[k]['rev'] for k in order[1:])))
TTM_REV=tot['rev']; TTM_ADJREV=TTM_REV+900
prior_ttm=q['Q4_24']['rev']+n9_25['rev']
print("TTM GAAP rev growth %.2f%% ; adjusted (ex $900M FTC) %.2f%% ; prior TTM %d"%(100*(TTM_REV/prior_ttm-1),100*(TTM_ADJREV/prior_ttm-1),prior_ttm))
print("TTM opm GAAP %.2f%% ; ex-FTC $1.0B (rev -900, G&A -100) %.2f%%"%(100*tot['oi']/TTM_REV,100*(tot['oi']+1000)/TTM_ADJREV))
print("TTM FCF %d, FCF margin %.2f%% (on GAAP rev), %.2f%% on adj rev; FCF after SBC %d"%(tot['fcf'],100*tot['fcf']/TTM_REV,100*tot['fcf']/TTM_ADJREV,tot['fcf']-tot['sbc']))
# Balance sheet / EV
cash=15814; debt=1987+18074; netdebt=debt-cash
price=150.49; sh_basic=743.701257; sh_dil=sh_basic+(753-750); mcap=price*sh_dil
print("\nNet debt %d (debt %d, cash %d)"%(netdebt,debt,cash)); print("Shares used (cover 2026-10-26 basic 743.70 + Q3 diluted-basic 3) %.1fM, mcap %.0f"%(sh_dil,mcap))
da_ttm=623-472+443; ebitda=tot['oi']+da_ttm
print("TTM D&A %d, GAAP EBITDA %d (ex FTC %d); ND/EBITDA %.2fx (ex FTC %.2fx)"%(da_ttm,ebitda,ebitda+1000,netdebt/ebitda,netdebt/(ebitda+1000)))
int_ttm=1617-1368+864; print("TTM interest expense %d; coverage %.2fx"%(int_ttm,tot['oi']/int_ttm))
# normalisation
FTC=1000
fcf_norm=tot['fcf']-FTC  # unpaid FTC accrual sits in OCF as +1,000 working-capital timing; recurring FCF excludes it
fcf_norm_sbc=fcf_norm-tot['sbc']
print("\nNormalised FCF (TTM - $1.0B unpaid FTC accrual) %d ; after SBC %d"%(fcf_norm,fcf_norm_sbc))
ev=mcap+netdebt
print("EV %.0f ; EV/FCF reported %.1fx ; EV/FCF normalised after SBC %.1fx ; EV/Sales(GAAP TTM) %.2fx; EV/adj rev %.2fx"%(ev,ev/tot['fcf'],ev/fcf_norm_sbc,ev/TTM_REV,ev/TTM_ADJREV))
print("FCF yield: reported %.2f%% ; reported after SBC %.2f%% ; normalised after SBC %.2f%%"%(100*tot['fcf']/mcap,100*(tot['fcf']-tot['sbc'])/mcap,100*fcf_norm_sbc/mcap))
print("TTM FCF / NI ex-FTC: %.2f ; normalised FCF / NI ex-FTC: %.2f"%(tot['fcf']/(tot['ni']+FTC),fcf_norm/(tot['ni']+FTC)))
print("TTM SBC %% rev: GAAP %.2f%%, adj %.2f%%"%(100*tot['sbc']/TTM_REV,100*tot['sbc']/TTM_ADJREV))
# ROIC
taxrate_ttm=(1632-993+ (1428-993))/1  # placeholder not used
etr=FY[2025]['tax']/(FY[2025]['ni']+FY[2025]['tax'])
print("\nFY25 effective tax rate %.1f%%"%(100*etr))
ic={2023:1961+12223-2744, 2024:1745+14853-4020, 2025:1880+16856-5578, 'TTM':debt-10407}
etr23=1192/(4289+1192); etr24=1410/(5882+1410)
nopat={2023:5835*(1-etr23),2024:7555*(1-etr24),2025:8825*(1-etr),'TTM':tot['oi']*(1-etr)}
for k in ic: print("ROIC %s: NOPAT %.0f / IC(debt+equity) %d = %.1f%%"%(k,nopat[k],ic[k],100*nopat[k]/ic[k]))
print("IC net of ALL cash TTM = %d (negative -> ROIC not meaningful; any positive-IC definition >> 25%%)"%(ic['TTM']-cash))
# off-balance-sheet
obs=1200+973; print("\nOff-BS: purchase obligations 1,200 + LCs/guarantees 973 = %d ; %.2f%% of mcap; incl leases 743: %.2f%%"%(obs,100*obs/mcap,100*(obs+743)/mcap))
print("Share count: Dec-25 ~797M (10-Q implied) -> Oct-26 743.7M = %.1f%%"%(100*(743.7/797-1)))
