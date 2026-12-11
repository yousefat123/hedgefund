import json, math
P=61.61; SH=351.8; MC=P*SH
conv=1130.556; cash=2070.0; afs=932.8
EV=MC+conv-cash-afs
FCF_A=817.0; FCF_B=-1824.5; FCF_FY26=992.628
sbc=274.5; warr=199.3
print('mktcap diluted %.0f basic %.0f ; EV %.0f'%(MC,P*338.919,EV))
print('EV/FCF A TTM %.1f ; FY26 %.1f ; FCF yield A %.2f%% (mcap) ; EV/Sales %.2f ; P/S %.2f'%(EV/FCF_A,EV/FCF_FY26,FCF_A/MC*100,EV/4590,MC/4590))
print('Equity 5750 -> P/B %.2f ; P/B on ex-DTA (6/30 4016.8 +Q1 NI 164.2 ~ 4181 approx NOT used)'%(MC/5750))
# FY27 guide-derived GAAP EPS (floors)
gmv27=65.25e3; rev27=gmv27*0.0849; oi27=0.1475*rev27; oth=0.014*rev27; tax=0.199
ni27=(oi27+oth)*(1-tax); eps27=ni27/355
print('FY27 guide-derived: rev %.0f OI %.0f NI %.0f EPS %.2f  P/E %.1f (tax 19.9%% = Q1 FY27 effective; other inc 1.4%% rev = Q1 ratio; both mine)'%(rev27,oi27,ni27,eps27,P/eps27))
print('Q1 EPS 0.47 x4 = 1.88 -> P/E %.1f ; TTM GAAP EPS reported %.2f ex-release %.2f'%(P/1.88,2013.3/351.8,565.7/351.8))
# reverse DCF on FCF (equity basis)
def dcf(f0,g,r=0.09,tg=0.03,n=10):
    v=0;f=f0
    for t in range(1,n+1):
        f*=1+g; v+=f/(1+r)**t
    return v+f*(1+tg)/(r-tg)/(1+r)**n
netcash=cash+afs-conv
def implied(f0,r=0.09):
    target=MC-netcash
    lo,hi=-0.5,2.0
    for _ in range(200):
        m=(lo+hi)/2
        if dcf(f0,m,r)<target: lo=m
        else: hi=m
    return m
for lab,f in [('FCF A TTM 817',817.0),('FCF A FY26 992.6',FCF_FY26),('A less SBC (542.5)',817.0-sbc),('A less SBC and warrants (343.2)',817.0-sbc-warr)]:
    print('reverse DCF',lab,'implied 10y g 9%%: %.1f%%  12.5%%: %.1f%%'%(implied(f)*100,implied(f,0.125)*100))
# RI reverse: implied perpetual ROE from P/B (Gordon) 
for r in (0.125,0.09):
    pb=MC/5750; roe=0.03+pb*(r-0.03); print('implied perpetual ROE at CoE %.1f%%: %.1f%% (P/B %.2f)'%(r*100,roe*100,pb))
# Scenario engine
GMV26=50.2e3
SC={
 'bear':dict(gmvg=[.25,.12,.08,.06,.05],opm=[.12,.09,.10,.11,.12],creep=.03,pe=12,w=.25),
 'base':dict(gmvg=[.3,.24,.20,.16,.13],opm=[.15,.18,.20,.21,.22],creep=.02,pe=20,w=.50),
 'bull':dict(gmvg=[.34,.30,.26,.22,.18],opm=[.16,.20,.23,.25,.26],creep=.015,pe=None,w=.25),
}
CUR_PE=P/eps27
SC['bull']['pe']=CUR_PE
COE=0.125; TG=0.03; TAX=0.22
def path(s):
    gmv=GMV26; ni=[]; rev=[]
    for i in range(5):
        gmv*=1+s['gmvg'][i]; r=gmv*0.0849; rev.append(r)
        pretax=r*s['opm'][i]+0.014*r
        ni.append(pretax*(1-(tax if i==0 else TAX)))
    g5=ni[4]/ni[3]-1
    for k in range(1,6):                       # FY32..FY36 fade growth to 3%
        g=g5+(TG-g5)*k/5; ni.append(ni[-1]*(1+g))
    return rev,ni
def ri_value(ni,coe,k,t_from=0,BV0=5483.824):
    # value at start of year t_from+1 (t_from years after 6/30/26), BV rolled by retention k
    bv=[BV0]
    for x in ni: bv.append(bv[-1]+k*x)
    pv=0
    for t in range(t_from+1,11):
        ri=ni[t-1]-coe*bv[t-1]; pv+=ri/(1+coe)**(t-t_from)
    roe10=ni[9]/bv[9]; roeT=coe+0.5*(roe10-coe)
    tv=(roeT-coe)*bv[10]*(1)/(coe-TG)   # RI_11 = (roeT-coe)*BV10, grows at g
    tv=(roeT-coe)*bv[10]/(coe-TG)
    pv+=tv/(1+coe)**(10-t_from)
    return bv[t_from]+pv, roe10
res={}
ACC=(1+COE)**0.45
for nm,s in SC.items():
    rev,ni=path(s)
    eps=[ni[i]/(355*(1+s['creep'])**i) for i in range(10)]
    # leg A
    a3=eps[2]*s['pe']/(1+COE)**2.55
    a5=eps[4]*s['pe']
    rb,roe10=ri_value(ni,COE,1.0)
    b_today=rb/SH*ACC
    rbk,_=ri_value(ni,COE,0.6)
    # targets leg B at yr3 / yr5 (value at 6/30/29, 6/30/31)
    v3,_=ri_value(ni,COE,1.0,3); v5,_=ri_value(ni,COE,1.0,5)
    sh3=355*(1+s['creep'])**2; sh5=355*(1+s['creep'])**4
    t3A=eps[2]*s['pe']; t5A=eps[4]*s['pe']; t3B=v3/sh3; t5B=v5/sh5
    val=(a3+b_today)/2
    res[nm]=dict(rev=[round(x) for x in rev],ni=[round(x) for x in ni[:6]],eps=[round(x,2) for x in eps[:6]],pe=s['pe'],legA_today=a3,legB_today=b_today,legB_k06=rbk/SH*ACC,
        value=val,roe10=roe10,t3A=t3A,t5A=t5A,t3B=t3B,t5B=t5B,w=s['w'])
    print(nm,'rev',res[nm]['rev'],'NI',res[nm]['ni'],'EPS',res[nm]['eps'],'exitPE %.1f'%s['pe'])
    print('   A today %.2f  B today %.2f (k=.6 %.2f) value %.2f ROE10 %.1f%%'%(a3,b_today,rbk/SH*ACC,val,roe10*100))
W=sum(r['w']*r['value'] for r in res.values())
asym=(res['bull']['value']-P)/(P-res['bear']['value'])
print('WEIGHTED %.2f vs %.2f = %+.1f%% ; asymmetry %.2f'%(W,P,(W/P-1)*100,asym))
# alt: leg A only, leg B only
for lab,key in (('A only','legA_today'),('B only','legB_today')):
    w=sum(r['w']*r[key] for r in res.values()); print(lab,'%.2f %+.1f%%'%(w,(w/P-1)*100),'asym %.2f'%((res['bull'][key]-P)/(P-res['bear'][key]) if P>res['bear'][key] else float('nan')))
# targets
print('TARGETS (undiscounted, value at FY29 end 2029-06-30 = 2.55y; FY31 end = 4.55y)')
for nm,r in res.items():
    for lab,v,y in (('3y A',r['t3A'],2.55),('3y B',r['t3B'],2.55),('5y A',r['t5A'],4.55),('5y B',r['t5B'],4.55)):
        print(nm,lab,'%.2f ann %+.1f%%'%(v,((v/P)**(1/y)-1)*100))
    print(nm,'avg3 %.2f avg5 %.2f'%((r['t3A']+r['t3B'])/2,(r['t5A']+r['t5B'])/2))
w3=sum(r['w']*(r['t3A']+r['t3B'])/2 for r in res.values()); w5=sum(r['w']*(r['t5A']+r['t5B'])/2 for r in res.values())
print('weighted 3y %.2f (%+.1f%%/yr) 5y %.2f (%+.1f%%/yr)'%(w3,((w3/P)**(1/2.55)-1)*100,w5,((w5/P)**(1/4.55)-1)*100))
# sensitivity: base exit P/E and CoE
def weighted(pe_bear,pe_base,coe,k=1.0):
    out=0;vals={}
    for nm,s in SC.items():
        rev,ni=path(s); eps=[ni[i]/(355*(1+s['creep'])**i) for i in range(10)]
        pe={'bear':pe_bear,'base':pe_base,'bull':CUR_PE}[nm]
        a=eps[2]*pe/(1+coe)**2.55; b=ri_value(ni,coe,k)[0]/SH*(1+coe)**0.45
        vals[nm]=(a+b)/2; out+=s['w']*vals[nm]
    return out,(vals['bull']-P)/(P-vals['bear'])
for coe in (0.125,0.105,0.09):
    for k in (1.0,0.6):
        for pes in ((12,20),(15,25)):
            w,a=weighted(pes[0],pes[1],coe,k)
            print('CoE %.1f%% k=%.1f PE %s -> weighted %.2f (%+.0f%%) asym %.2f'%(coe*100,k,pes,w,(w/P-1)*100,a))
# book floor test
bvps=5750/338.919
print('BVPS 9/30/26 %.2f ; bear %.2f = %.2fx BV'%(bvps,res['bear']['value'],res['bear']['value']/bvps))
# P/S window
pts={'2025-06-30':(None,342.565,3224.412),'2026-06-30':(None,349.731,4261.082),'2026-09-30':(None,351.8,4590.0),'2026-12-10':(P,351.8,4590.0)}
json.dump(res,open('/home/claude/hedgefund/research/_calc/2026-12-11-afrm-val.json','w'),indent=1,default=float)
