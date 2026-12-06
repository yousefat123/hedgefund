"""MA financials. USD millions. Sources: 10-K FY2025 (filed 2026-02-11), 10-K FY2023 (FY22 comparatives), 10-Q Q3'26, 8-Ks Q2'26 & Q3'26.
Retrieved 2026-12-05/06 (stored copies). Price = NYSE close 2026-12-04 $668.06 (StockAnalysis quote page, single source)."""
PRICE = 668.06
# ---- fiscal years (10-K) ----
FY = {
 2022: dict(rev=22237, op=12264, ni=9930,  cfo=11195, ppe=442, sw=655, sbc=295, dil=971, eps=10.22, debt=14023, cash=7008, inv=400, eq=6356),
 2023: dict(rev=25098, op=14008, ni=11195, cfo=11980, ppe=371, sw=717, sbc=460, dil=946, eps=11.83, debt=1337+14344, cash=8588, inv=592, eq=6975),
 2024: dict(rev=28167, op=15582, ni=12874, cfo=14780, ppe=474, sw=720, sbc=526, dil=927, eps=13.89, debt=750+17476, cash=8442, inv=330, eq=6515),
 2025: dict(rev=32791, op=18897, ni=14968, cfo=17648, ppe=489, sw=726, sbc=597, dil=906, eps=16.52, debt=749+18251, cash=10566, inv=332, eq=7746),
}
TAX25 = 3610/18578
for y,d in FY.items():
    d['fcf']=d['cfo']-d['ppe']-d['sw']; d['opm']=d['op']/d['rev']; d['fcfm']=d['fcf']/d['rev']
    d['fcfps']=d['fcf']/d['dil']; d['sbcpct']=d['sbc']/d['rev']
    d['ic']=d['eq']+d['debt']-d['cash']-d['inv']; d['ebit_ic']=d['op']/d['ic']
    print(y, f"rev {d['rev']} opm {d['opm']:.1%} FCF {d['fcf']} ({d['fcfm']:.1%}) FCF/sh {d['fcfps']:.2f} SBC {d['sbcpct']:.2%} IC {d['ic']} EBIT/IC {d['ebit_ic']:.1%}")
yrs=[2022,2025]
cagr=lambda a,b,n=3:(b/a)**(1/n)-1
print("rev CAGR FY22-25 %.2f%%"%(100*cagr(FY[2022]['rev'],FY[2025]['rev'])))
print("FCF CAGR %.2f%%  FCF/sh CAGR %.2f%%  (after SBC FCF/sh CAGR %.2f%%)"%(100*cagr(FY[2022]['fcf'],FY[2025]['fcf']),100*cagr(FY[2022]['fcfps'],FY[2025]['fcfps']),
      100*cagr((FY[2022]['fcf']-FY[2022]['sbc'])/971,(FY[2025]['fcf']-FY[2025]['sbc'])/906)))
print("diluted share CAGR FY22-25 %.2f%%/yr"%(100*cagr(971,906)))
print("3yr (FY23-25) CFO %d NI %d ratio %.3f"%(sum(FY[y]['cfo'] for y in (2023,2024,2025)),sum(FY[y]['ni'] for y in (2023,2024,2025)),
      sum(FY[y]['cfo'] for y in (2023,2024,2025))/sum(FY[y]['ni'] for y in (2023,2024,2025))))
# ---- 9M ----
M9_26=dict(rev=27482,op=16356,ni=12898,cfo=11859,ppe=667,sw=474,sbc=525,da=934,int=653,eps=14.59,adj_eps=14.94)
M9_25=dict(rev=23985,op=13987,ni=10908,cfo=12646,ppe=377,sw=548,sbc=485,da=846,int=563,eps=12.00,adj_eps=12.25)
ttm=lambda k: FY[2025][k]+M9_26[k]-M9_25[k]
T={k:ttm(k) for k in ('rev','op','ni','cfo','ppe','sw','sbc')}
T['fcf']=T['cfo']-T['ppe']-T['sw']; T['fcf_post']=T['fcf']-T['sbc']
T['da']=1143+M9_26['da']-M9_25['da']; T['ebitda']=T['op']+T['da']; T['int']=722+M9_26['int']-M9_25['int']
T['eps']=16.52+M9_26['eps']-M9_25['eps']; T['adj_eps']=17.01+M9_26['adj_eps']-M9_25['adj_eps']
print("TTM",{k:round(v,2) for k,v in T.items()})
print("TTM opm %.1f%%  FCF m %.1f%% (after SBC %.1f%%)  SBC %.2f%%  9M YoY rev %.1f%%  9M26 CFO/NI %.2f  TTM CFO/NI %.2f"%(
  100*T['op']/T['rev'],100*T['fcf']/T['rev'],100*T['fcf_post']/T['rev'],100*T['sbc']/T['rev'],100*(M9_26['rev']/M9_25['rev']-1),M9_26['cfo']/M9_26['ni'],T['cfo']/T['ni']))
# quarters
Q={'Q4_25':dict(rev=FY[2025]['rev']-M9_25['rev'],op=FY[2025]['op']-M9_25['op'],ni=FY[2025]['ni']-M9_25['ni']),
   'Q1_26':dict(rev=17675-9277,op=10494-5587,ni=8270-4388),'Q2_26':dict(rev=9277,op=5587,ni=4388),'Q3_26':dict(rev=9807,op=5862,ni=4628)}
Q1_25=15383-8133
for k,v in Q.items(): print(k,v,"opm %.1f%%"%(100*v['op']/v['rev']))
print("YoY: Q1 %.1f%% Q2 %.1f%% Q3 %.1f%%"%(100*(Q['Q1_26']['rev']/Q1_25-1),100*(9277/8133-1),100*(9807/8602-1)))
print("Q1'26 incl $202M restructuring; litigation provisions 9M26 156 vs 330")
# balance sheet 2026-09-30
debt=23938; cash=10147; inv=317; eq=6740
nd=debt-cash-inv; print("net debt (ex restricted) %d ; ND/EBITDA %.2fx ; EBIT/int TTM %.1fx ; 9M %.1fx"%(nd,nd/T['ebitda'],T['op']/T['int'],M9_26['op']/M9_26['int']))
tax=3141/16039; nopat=T['op']*(1-tax); ic=eq+debt-cash-inv
print("tax %.1f%% NOPAT %.0f IC %d ROIC %.1f%% ; FY25 ROIC %.1f%%"%(100*tax,nopat,ic,100*nopat/ic,100*FY[2025]['op']*(1-TAX25)/FY[2025]['ic']))
print("EBIT/IC (pre-tax) FY22 %.1f%% FY25 %.1f%% TTM %.1f%% ; rise FY22->FY25 %.1f pts"%(100*FY[2022]['ebit_ic'],100*FY[2025]['ebit_ic'],100*T['op']/ic,100*(FY[2025]['ebit_ic']-FY[2022]['ebit_ic'])))
sh=864.657109+6.519005+1.0   # cover page 2026-10-26 Class A+B + ~1M dilutive awards (10-Q EPS note)
mcap=PRICE*sh; ev=mcap+nd
print("shares %.2fM mcap %.0f EV %.0f"%(sh,mcap,ev))
print("P/E GAAP TTM %.1f ; adj %.1f ; fwd 2026E(20.06) %.1f ; fwd 2027E(23.19) %.1f"%(PRICE/T['eps'],PRICE/T['adj_eps'],PRICE/20.06,PRICE/23.19))
print("EV/FCF TTM %.1f (after SBC %.1f) ; FCF yield %.2f%% (after SBC %.2f%%; FY25 %.2f%%) ; EV/Sales %.1f ; P/FCF post-SBC %.1f"%(ev/T['fcf'],ev/T['fcf_post'],100*T['fcf']/mcap,100*T['fcf_post']/mcap,100*FY[2025]['fcf']/mcap,ev/T['rev'],mcap/T['fcf_post']))
# off balance sheet
commit=2033+958; print("Commitments (sponsor/licence 2,033 + leases 958) %d = %.2f%% of mcap ; net uncollateralized settlement exposure 77,776 = %.1f%% of mcap (contingent guarantee, sensitivity)"%(commit,100*commit/mcap,100*77776/mcap))
print("Capital return 9M26: buybacks 11,893 + div 2,311 = %d vs FCF 9M %d ; debt net issuance 4,978 ; BVNK 1,372 cash"%(11893+2311,M9_26['cfo']-M9_26['ppe']-M9_26['sw']))
print("Q3 diluted shares 876 vs 905: %.1f%% ; 9M26 interchange accrual 156 (637 at YE25)"%(100*(876/905-1)))
