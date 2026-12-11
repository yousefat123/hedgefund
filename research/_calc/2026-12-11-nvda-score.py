# NVDA FA scoring. Sub-metric scores per frameworks/fa-metric-spec.md. None = null.
def pillar(xs):
    v=[x for x in xs if x is not None]; return 50*sum(v)/len(v), len(xs)-len(v)
def comp(P): return .25*P['P1']+.20*P['P2']+.25*P['P3']+.15*P['P4']+.15*P['P5']
def band(c): return 'Buy' if c>=65 else 'Buy on weakness' if c>=45 else 'Watchlist' if c>=30 else 'Pass' if c>=0 else 'Avoid'
SH=24186; NC=21141
def run(label,price,mid=False,gov=-2,obs=None,wtd_score=None,base_fcf=148725,mid_fcf=67417):
    mcap=price*SH/1000; ev=mcap-NC/1000
    evfcf=ev*1000/(mid_fcf if mid else base_fcf); fy=(mid_fcf if mid else base_fcf)/ (mcap*1000)
    sc_evfcf = 2 if evfcf<15 else 1 if evfcf<25 else 0 if evfcf<35 else -1 if evfcf<50 else -2
    sc_fy = 2 if fy>=.06 else 1 if fy>=.04 else 0 if fy>=.025 else -1 if fy>=.01 else -2
    obsr=(390+28+74+20+6+118)/mcap
    sc_obs = 2 if obsr<.02 else 1 if obsr<.05 else 0 if obsr<.10 else -1 if obsr<.20 else -2
    if obs is not None: sc_obs=obs
    P={}
    P['P1'],n1=pillar([2,2,1,2,2])           # ROIC, ROIC trend, GM vs 3y avg (+2.0pts), OM, FCF margin (mid-cycle lens scores identically)
    P['P2'],n2=pillar([2,2,2,None])          # CAGR rev, TTM yoy, FCF/sh CAGR, guidance vs consensus null
    P['P3'],n3=pillar([None,sc_evfcf,sc_fy,2,wtd_score])  # fwd P/E vs 5y median null
    P['P4'],n4=pillar([2,2,0,sc_obs])        # net cash, int cov (Q3 194x), OCF/NI 3y 0.875, OBS/mcap
    P['P5'],n5=pillar([1,1,0,1,gov])         # share chg, SBC 2.1%, top cust 14%, moat strong, governance
    c=comp(P)
    print('%-52s price %.2f EV/FCF %.1fx FCFy %.2f%% OBS %.1f%% | P1 %.0f P2 %.0f P3 %.1f P4 %.1f P5 %.0f | composite %.1f -> %d (%s) | nulls %d'%(label,price,evfcf,100*fy,100*obsr,P['P1'],P['P2'],P['P3'],P['P4'],P['P5'],c,round(c),band(round(c)),n2+n3))
    return c
def wscore(x): return 2 if x>=.30 else 1 if x>=.10 else 0 if x>=-.10 else -1 if x>=-.30 else -2
w=169.4
run('TTM basis, price 132.82 (verified)',132.82,wtd_score=wscore(w/132.82-1))
run('  gov reading B (+1, hypothetical)',132.82,gov=1,wtd_score=wscore(w/132.82-1))
run('  OBS ex-guarantees (still -1)',132.82,obs=-1,wtd_score=wscore(w/132.82-1))
run('TTM basis, price 125.57 (unverified)',125.57,wtd_score=wscore(w/125.57-1))
run('L12 MID-CYCLE lens, price 132.82 (headline)',132.82,mid=True,wtd_score=wscore(w/132.82-1))
run('L12 MID-CYCLE lens, price 125.57',125.57,mid=True,wtd_score=wscore(w/125.57-1))
run('L12 mid-cycle, 150.49 (11-27 local close)',150.49,mid=True,wtd_score=wscore(169.4/150.49-1))
# ancillary
ev=(132.82*SH/1000)-NC/1000
print('EV $B %.0f ; EV/Sales TTM %.1fx ; EV/(FCF-SBC) %.1fx'%(ev,ev/361.808,ev*1000/141050))
print('Q3 buyback: 99.9M sh at avg ~219.3 -> now %.1f%% below, paper loss $%.1fB'%(100*(132.82/219.3-1),99.9*(219.3-132.82)/1000))
print('Supply commitments 390B / TTM revenue = %.2fx ; 2028 due 203B vs FY28 base rev 636B'%(390/361.8))
print('Max guarantees 118B / TTM FCF = %.2fx ; / net cash+mkt eq 65.4B = %.1fx'%(118/148.725,118/65.36))
