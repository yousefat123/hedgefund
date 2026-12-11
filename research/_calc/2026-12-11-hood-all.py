"""HOOD FA 2026-12-11. All inputs from filings/releases (retrieved 2026-12-10/11); price = Quiver Quant close 2026-12-09 $74.35 (aggregator, single source).
Paths are OPINION. SBC treated as a cost (NI-based owner earnings, nothing added back)."""
import json
P=74.35
SH=911.0   # Q3'26 diluted weighted shares (M), 8-K 2026-10-27
mcap=P*SH
# quarterly ($M)
Q={'Q4_25':dict(rev=1283,opex=633,pretax=661,ni=605,eps=.66,ocf=-937,capex=13,sbc=76),
   'Q1_26':dict(rev=1067,opex=656,pretax=411,ni=346,eps=.38,ocf=2038,capex=18,sbc=92),
   'Q2_26':dict(rev=1308,opex=734,pretax=709,ni=573,eps=.62,ocf=3983-2038-1225,capex=None,sbc=277-92-80),
   'Q3_26':dict(rev=1424,opex=739,pretax=625,ni=476,eps=.51,ocf=1225,capex=None,sbc=80)}
rev9=3799; ni9=1395; ni9a=1379; opex9=2129; pre9=1745; ocf9=3983; capex9=31+32; sbc9=277
revTTM=rev9+1283; niTTM=ni9+605; preTTM=pre9+661; opTTM=(rev9-opex9)+(1283-633)
ocfTTM=ocf9-937; capexTTM=capex9+13; fcfTTM=ocfTTM-capexTTM; sbcTTM=sbc9+76
epsTTM=.66+1.51
prior_ttm=1014+3190
out={}
out['rev_ttm']=revTTM; out['rev_ttm_yoy']=revTTM/prior_ttm-1
out['q_yoy']={'Q4_25':1283/1014-1,'Q1_26':1067/927-1,'Q2_26':1308/(3190-927-1274)-1,'Q3_26':1424/1274-1}
out['op_margin_ttm']=opTTM/revTTM; out['pretax_margin_ttm']=preTTM/revTTM
out['ni_ttm']=niTTM; out['ocf_ttm']=ocfTTM; out['fcf_reported_ttm']=fcfTTM; out['fcf_margin_reported']=fcfTTM/revTTM
out['sbc_ttm']=sbcTTM; out['sbc_pct']=sbcTTM/revTTM
# normalized owner earnings: TTM pretax x (1-23.8% Q3 ETR); SBC already expensed; D&A(72 9M) ~ capex(63 9M) so no adj
FCFN=preTTM*(1-0.238); out['fcf_norm']=FCFN; out['fcf_norm_margin']=FCFN/revTTM
# FY
rev={'22':1358,'23':1865,'24':2951,'25':4473}; ni={'22':-1028,'23':-541,'24':1411,'25':1883}
ocf={'22':-852,'23':1181,'24':-157,'25':1638}; cap={'22':28+29,'23':2+19,'24':13+37,'25':15+39}
fcf={k:ocf[k]-cap[k] for k in rev}; out['fcf_fy']=fcf
out['rev_cagr_3y']=(rev['25']/rev['22'])**(1/3)-1
out['ocf_ni_3y']=(1181-157+1638)/(-541+1411+1883)
sh={'22':879,'23':891,'24':906,'25':919}
out['share_cagr_3y']=(919/879)**(1/3)-1
out['fcfps_fy22']=fcf['22']/879
out['fcf_2y_cagr_ps']=((fcf['25']/919)/(fcf['23']/891))**.5-1
# ROE / ROTCE
eq0=9151; eq1=10078; tang0=9151-385-168; tang1=10078-515-231
roe=ni9a*4/3/((eq0+eq1)/2); rotce=ni9a*4/3/((tang0+tang1)/2)
out['roe_9m_ann']=roe; out['rotce_9m_ann']=rotce
out['roe_fy25']=1883/((7972+9151)/2)
out['roe_ttm_on_avg']=(ni9a+605)/((eq0+eq1)/2)
out['pe_ttm']=P/epsTTM
# EV
debt=2660; cash=5829; ev=mcap+debt-cash
out.update(mcap=mcap,ev=ev,net_cash=cash-debt,ev_fcf_norm=ev/FCFN,ev_fcf_rep=ev/fcfTTM,
  fcf_yield_norm=FCFN/mcap,fcf_yield_rep=fcfTTM/mcap,ev_sales=ev/revTTM,ptbv=mcap/tang1,pb=mcap/eq1)
out['int_cov']=(625+10)/10
# FY-end trailing P/E anchors
out['pe_fy24_gaap']=37.26/1.56; out['pe_fy24_core']=37.26/(1.56-0.47); out['pe_fy25']=113.10/2.05
# DCF
def dcf(first_flows, g_after, r, gt=0.03):
    f=list(first_flows)
    for g in g_after: f.append(f[-1]*(1+g))
    assert len(f)==10
    pv=sum(x/(1+r)**(i+1) for i,x in enumerate(f))
    tv=f[-1]*(1+gt)/(r-gt); pv+=tv/(1+r)**10
    return pv,f
def val_at(f,r,k,gt=0.03):  # value at end of year k of flows k+1..10 + TV
    pv=sum(f[i]/(1+r)**(i+1-k) for i in range(k,10)); tv=f[-1]*(1+gt)/(r-gt); pv+=tv/(1+r)**(10-k); return pv
def rev_dcf(base,r):
    lo,hi=-0.2,1.0
    for _ in range(100):
        g=(lo+hi)/2; pv=sum(base*(1+g)**(i+1)/(1+r)**(i+1) for i in range(10))+base*(1+g)**10*1.03/(r-.03)/(1+r)**10
        if pv>mcap: hi=g
        else: lo=g
    return g
out['implied_g']={}
for r in (.09,.10,.125):
    for nm,b in (('norm',FCFN),('reported',fcfTTM),('NI_gaap',niTTM)):
        out['implied_g'][f'{nm}_{r}']=rev_dcf(b,r)
# implied perpetual ROTCE (steady state P/TBV = (ROE-g)/(CoE-g))
out['impl_rotce']={str(c):0.03+(mcap/tang1)*(c-0.03) for c in (.09,.125)}
# Scenarios
rev0=revTTM; tax=0.238
SC={'bear':dict(g=[.03,.04,.05],m=.38,tail=[.04,.04,.03,.03,.03,.03,.03]),
    'base':dict(g=[.18,.16,.14],m=.46,tail=[.12,.10,.08,.07,.06,.05,.04]),
    'bull':dict(g=[.28,.25,.22],m=.48,tail=[.15,.12,.10,.08,.07,.06,.05])}
def run(MULT,r=.09,tag=''):
    res={}
    for s,d in SC.items():
        R=[rev0]; 
        for g in d['g']: R.append(R[-1]*(1+g))
        eps=[R[i]*d['m']*(1-tax)/SH for i in (1,2,3)]   # 2027,28,29
        e=eps[:]
        for g in d['tail']: e.append(e[-1]*(1+g))
        flows=[x*SH for x in e]
        pvB,f=dcf(flows[:3],d['tail'],r)
        # flows list f is from flows[:3] extended by tail growth (same as e*SH)
        perB=pvB/SH
        mult=MULT[s]
        e3,e5=e[2],e[4]
        A=e3*mult/(1+r)**3
        res[s]=dict(eps=[round(x,2) for x in (e[0],e[1],e[2],e[4])],A=A,B=perB,val=(A+perB)/2,
            t3A=e3*mult,t5A=e5*mult,t3B=val_at(f,r,3)/SH,t5B=val_at(f,r,5)/SH)
    w={'bear':.25,'base':.5,'bull':.25}
    wv=sum(w[s]*res[s]['val'] for s in w)
    asym=(res['bull']['val']-P)/(P-res['bear']['val']) if P>res['bear']['val'] else None
    return res,wv,asym
LIT={'bear':out['pe_fy24_core'],'base':(out['pe_fy24_core']+out['pe_fy25'])/2,'bull':None}
cur=out['pe_ttm']; LIT['bull']=cur if cur>=LIT['base'] else LIT['base']  # lesson 12-11: deviate only if literal bull < base
out['LIT_mult']=LIT; out['bull_literal_cur']=cur
JUD={'bear':12.2,'base':22.0,'bull':30.0}
out['scen']={}
for nm,M in (('literal',LIT),('judgment',JUD)):
    for r in (.09,.10,.125):
        res,wv,asym=run(M,r)
        out['scen'][f'{nm}_{r}']=dict(res=res,w=wv,vs=wv/P-1,asym=asym)
# consensus sensitivity (aggregator EPS 3.42 / 4.30 -> year3 ~5.0 at +16%)
for r in (.09,):
    e=[3.42,4.30,4.30*1.16]; 
    out['cons_flat']={'A_at_22x':e[2]*22/(1+r)**3,'A_at_lit_base':e[2]*LIT['base']/(1+r)**3}
# 3-yr / 5-yr annual returns
def ann(v,n): return (v/P)**(1/n)-1
out['ann_fn']='(v/P)^(1/n)-1'
# ADV
rows=[(74.35,24344506),(69.38,16746876),(69.09,19124550),(69.06,19482711),(73.20,31652521),(75.42,17122498),(73.83,25067076),(69.31,18178909),(67.92,10431600),(65.65,14631999),(67.37,20513106),(62.17,28325120)]
out['adv_12d']=sum(p*v for p,v in rows)/len(rows)
out['rate_sens_100bp_pct_pretax']=366/preTTM
json.dump(out,open('/home/claude/hedgefund/research/_calc/2026-12-11-hood-all.json','w'),indent=1,default=float)
def pr(k,v): print(k,json.dumps(v,default=lambda x: round(x,4)))
for k,v in out.items():
    if k!='scen': pr(k,v)
for k,v in out['scen'].items():
    print(k,'w',round(v['w'],2),'vs',round(v['vs']*100,1),'asym',None if v['asym'] is None else round(v['asym'],2))
    for s in v['res']: print('  ',s,{a:(round(b,2) if not isinstance(b,list) else b) for a,b in v['res'][s].items()})
