# TSLA financials & score inputs. $M unless noted. Sources: Q3-26 10-Q, FY25 10-K (filings); stockanalysis quarterly CF (cross-check, ties to filings 9M).
rev={'FY23':96773,'FY24':97690,'FY25':94827}
gp ={'FY23':17660,'FY24':17450,'FY25':17094}
oi ={'FY23':8891,'FY24':7076,'FY25':4355}
ni ={'FY23':14997,'FY24':7091,'FY25':3794}
ocf={'FY23':13256,'FY24':14923,'FY25':14747}
cap={'FY23':8899,'FY24':11342,'FY25':8527}
sbc={'FY23':1812,'FY24':1999,'FY25':2825}
dil={'FY23':3485,'FY24':3498,'FY25':3528}
# 9M and Q3
r9=78669; r9p=69926; gp9=14965; gp9p=12085; oi9=2057; oi9p=2946; ni9=2378; ni9p=2954
ocf9=14897; ocf9p=10934; cap9=13014; cap9p=6134; sbc9=3346; sbc9p=1871
q3=dict(rev=28046,gp=5494,oi=718,ni=787)
q3p=dict(rev=28095,gp=5054,oi=1624,ni=1373)
# Q4'25 derived = FY25 - 9M25
q4=dict(rev=rev['FY25']-r9p,gp=gp['FY25']-gp9p,oi=oi['FY25']-oi9p,ni=ni['FY25']-ni9p,ocf=ocf['FY25']-ocf9p,cap=cap['FY25']-cap9p,sbc=sbc['FY25']-sbc9p)
print('Q4-25 derived',q4)
# Q1,Q2 2026 from aggregator CF/IS (tie to 9M)
q1=dict(rev=22387,gp=4720,oi=941,ni=477,ocf=3937,cap=2493,sbc=1030)
q2=dict(rev=28236,gp=4751,oi=398,ni=1114,ocf=4697,cap=5789,sbc=1151)
q3['ocf']=ocf9-q1['ocf']-q2['ocf']; q3['cap']=cap9-q1['cap']-q2['cap']; q3['sbc']=sbc9-q1['sbc']-q2['sbc']
print('tie rev',q1['rev']+q2['rev']+q3['rev'],r9,'gp',q1['gp']+q2['gp']+q3['gp'],gp9,'oi',q1['oi']+q2['oi']+q3['oi'],oi9,'ni',q1['ni']+q2['ni']+q3['ni'],ni9)
qs=[('Q4-25',q4),('Q1-26',q1),('Q2-26',q2),('Q3-26',q3)]
print('\nQuarter rev gm% opm% FCF FCFm% SBC')
for n,q in qs:
    f=q['ocf']-q['cap']
    print(n,q['rev'],round(q['gp']/q['rev']*100,1),round(q['oi']/q['rev']*100,1),f,round(f/q['rev']*100,1),q['sbc'])
ttm={k:sum(q[k] for _,q in qs) for k in ['rev','gp','oi','ni','ocf','cap','sbc']}
ttm['fcf']=ttm['ocf']-ttm['cap']
print('TTM',ttm)
print('TTM GM',ttm['gp']/ttm['rev'],'OPM',ttm['oi']/ttm['rev'],'FCFm',ttm['fcf']/ttm['rev'],'SBC%',ttm['sbc']/ttm['rev'],'FCF-SBC',ttm['fcf']-ttm['sbc'],(ttm['fcf']-ttm['sbc'])/ttm['rev'])
# prior TTM rev
q4_24=25707; pttm=q4_24+r9p
print('TTM rev YoY',ttm['rev']/pttm-1,'9M YoY',r9/r9p-1,'Q3 YoY',q3['rev']/q3p['rev']-1)
print('\nFY table')
for y in rev:
    f=ocf[y]-cap[y]
    print(y,rev[y],'GM',round(gp[y]/rev[y]*100,2),'OPM',round(oi[y]/rev[y]*100,2),'FCF',f,'FCFm',round(f/rev[y]*100,2),'SBC%',round(sbc[y]/rev[y]*100,2),'FCF-SBC',f-sbc[y])
gm_avg=sum(gp[y]/rev[y] for y in rev)/3
print('3y avg GM',gm_avg,'TTM GM - avg (pts)',(ttm['gp']/ttm['rev']-gm_avg)*100)
cagr=lambda a,b,n:(b/a)**(1/n)-1
print('Rev CAGR FY23-25 (2 intervals)',cagr(rev['FY23'],rev['FY25'],2))
f23=ocf['FY23']-cap['FY23'];f25=ocf['FY25']-cap['FY25']
print('FCF CAGR',cagr(f23,f25,2),'FCF/sh CAGR',cagr(f23/dil['FY23'],f25/dil['FY25'],2))
print('FCF-SBC CAGR',cagr(f23-sbc['FY23'],f25-sbc['FY25'],2),'per sh',cagr((f23-sbc['FY23'])/dil['FY23'],(f25-sbc['FY25'])/dil['FY25'],2))
print('Diluted sh CAGR FY23->FY25',cagr(dil['FY23'],dil['FY25'],2),'FY23->TTM Q3-26 (2.75y)',cagr(dil['FY23'],3541,2.75))
print('cover shares Jan23-26 3752.43 -> Oct15-26 3952.76: ',3952.758/3752.432-1)
# balance sheet
cash=17853; sti=27594; debt=1387+8136
netcash=cash+sti-debt
print('net cash',netcash)
# ROIC
tax=1423/5278
print('FY25 eff tax',tax)
eq={'FY23':62634,'FY25':82137,'TTM':89289}
cs={'FY23':16398+12696,'FY25':16513+27546,'TTM':cash+sti}   # FY23 STI = aggregator (cash ties to 10-K note)
oi_={'FY23':oi['FY23'],'FY25':oi['FY25'],'TTM':ttm['oi']}
for k in eq:
    ic=eq[k]-cs[k]
    print(k,'IC ex-debt',ic,'pretax ROIC',oi_[k]/ic,'aftertax@27%',oi_[k]*(1-tax)/ic)
ic_full=89289+546+debt-cash-sti
print('TTM IC incl debt & NCI',ic_full,'pretax',ttm['oi']/ic_full,'after-tax',ttm['oi']*(1-tax)/ic_full)
ic25=82137+670+8376-16513-27546
print('FY25 IC incl debt',ic25,'pretax',oi['FY25']/ic25)
# coverage
int_ttm=338-253+263
print('interest TTM',int_ttm,'coverage',ttm['oi']/int_ttm)
# EBITDA (D&A TTM aggregator 6,704)
ebitda=ttm['oi']+6704
print('EBITDA TTM (D&A agg)',ebitda,'netcash>0')
# V7
print('3y OCF',sum(ocf.values()),'3y NI',sum(ni.values()),'ratio',sum(ocf.values())/sum(ni.values()))
# off-BS
price=349.02; sh_d=3541; sh_c=3952.758
mc_d=price*sh_d; mc_c=price*sh_c
print('mcap diluted',mc_d,'cover',mc_c)
print('RVG 4420 /mcap',4420/mc_d, ' incl LC 1620:',(4420+1620)/mc_d)
ev=mc_d-netcash
print('EV',ev,'EV/FCF TTM',ev/ttm['fcf'],'EV/FCF FY25',ev/f25,'EV/Sales',ev/ttm['rev'],'FCF yield',ttm['fcf']/mc_d,'FCF yield after SBC',(ttm['fcf']-ttm['sbc'])/mc_d)
print('P/E GAAP TTM EPS 0.91 ->',price/0.91,' fwd (cons FY26 EPS 1.73, agg 2026-11-24) ->',price/1.73)
print('SpaceX stake 2865 / mcap',2865/mc_d)
print('related rev SpaceX 9M 626 / 9M rev',626/r9)
