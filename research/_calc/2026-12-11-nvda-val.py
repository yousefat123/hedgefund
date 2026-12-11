# NVDA valuation: reverse DCF + scenario lab. $M unless noted. Opinion inputs flagged in report.
import numpy as np
from scipy.optimize import brentq
SH=24186.0   # Q3 FY27 diluted shares (M), held flat (SBC expensed; FCF treated as distributable)
NETCASH=29089+24423-32371   # cash + marketable DEBT securities - debt = 21,141 (marketable equity 44,219 and non-marketable 65,528 NOT counted)
R=0.09; TG=0.03
P_VER=132.82; P_UNV=125.57; P_LOCAL=150.49
TTM_FCF=148725; TTM_SBC=7675; TTM_FCFAS=TTM_FCF-TTM_SBC
Q3ANN=(43777-2088)*4
MID=62405
def dcf(f0,g,n=10,r=R,tg=TG):
    v=sum(f0*(1+g)**t/(1+r)**t for t in range(1,n+1))
    tv=f0*(1+g)**n*(1+tg)/(r-tg)/(1+r)**n
    return v+tv
def implied(f0,price):
    target=price*SH-NETCASH
    return brentq(lambda g:dcf(f0,g)-target,-0.5,1.5)
print('== Reverse DCF (10y, 9pct, tg 3pct, net cash %d)'%NETCASH)
for p in (P_VER,P_UNV,P_LOCAL):
    print('price',p,'mcap $B %.0f'%(p*SH/1000))
    for lbl,f0 in [('TTM FCF (SBC added back) %d'%TTM_FCF,TTM_FCF),('TTM FCF after SBC %d (preferred)'%TTM_FCFAS,TTM_FCFAS),('Q3 annualised FCFAS %d'%Q3ANN,Q3ANN),('L12 mid-cycle avg FCFAS FY23-FY26+TTM %d'%MID,MID)]:
        print('   ',lbl,'-> implied g %.1f%%'%(100*implied(f0,p)))
# history
print('History: FCF/sh CAGR FY23-26 196%%, FCFAS/sh 338%%, revenue CAGR 100%%; revenue TTM YoY 93%%')
print('V3 test (TTM FCFAS base): implied %.1f%% vs >20%% AND >1.5x 196%%=294%% -> not fired'%(100*implied(TTM_FCFAS,P_VER)))
print('V3 test (L12 mid-cycle base): implied %.1f%% -> >20%% yes but 1.5x hist (hist 3yr FCF CAGR 196%%) no -> not fired'%(100*implied(MID,P_VER)))
# also on L12 base vs mid-cycle-history CAGR? n/a
# --- P/E checks
print('\n== Forward P/E check')
fy28=16.61; ntm=14.46; fy29=21.58
for p in (P_LOCAL,P_VER,P_UNV):
    print('price',p,'P/E FY28 16.61: %.1fx'%(p/fy28),' NTM 14.46: %.1fx'%(p/ntm),' FY29 21.58: %.1fx'%(p/fy29),' trailing GAAP EPS 9.31: %.1fx'%(p/9.31),' 9M non-GAAP(incl SBC) 6.77 annualised 9.03: %.1fx'%(p/9.03))
# FY27 EPS rough (my arithmetic): 9M non-GAAP-incl-SBC 6.77 + Q4 guide
q4rev=130000; q4om=(ttm_om:=0.66)  # Q4 opex guide 10.7B non-GAAP, GM 71.5% -> OI = 130000*.715-10700
q4oi=130000*0.715-10700; q4ni=(q4oi+250)*(1-0.17); q4eps=q4ni/24186
print('Q4 FY27 implied (guide midpoints: rev 130.0B, GM 71.5%%, opex 10.7B, tax 17%%, other inc ~0.25B(9M non-GAAP other inc 1,010/3)): OI %.0f, EPS ~%.2f'%(q4oi,q4eps))
fy27=6.77+q4eps
print('Implied FY27 non-GAAP(incl SBC) EPS ~ %.2f ; P/E at %.2f -> %.1fx ; at %.2f -> %.1fx'%(fy27,P_VER,P_VER/fy27,P_LOCAL,P_LOCAL/fy27))
print('FY28 consensus EPS 16.61 needs +%.0f%% vs implied FY27'%(100*(16.61/fy27-1)))

# --- Scenarios
REV27=293681+130000
def path(rev0,gs): 
    r=[];x=rev0
    for g in gs: x*=1+g; r.append(x)
    return np.array(r)   # FY28..FY37
def margins(m0,m5,m10=None):
    ms=[]
    for t in range(1,11):
        if t<=5: ms.append(m0+(m5-m0)*(t-1)/4)
        else: ms.append(m5)
    return np.array(ms)
S={
 'Bear':dict(w=.25,g=[-.10,-.20,.05,.05,.04,.03,.03,.03,.03,.03],m0=.30,m5=.26,mult=12,mult5=11,cashhit=25000,
             story='AI-capex digestion + AI-lab funding stress (OpenAI ~$50B annualised, flat vs Sept per WSJ 12-03, secondary) + export loss; GM to 62-65%; $25B cash guarantee payout (my number, ~21% of $118B max)'),
 'Base':dict(w=.50,g=[.50,.18,.10,.06,.04,.04,.03,.03,.03,.03],m0=.36,m5=.33,mult=18,mult5=17,cashhit=0,
             story='FY28 rev ~$636B (12% below $725B aggregator consensus), then fade; FCF-after-SBC margin 36%->33% as GM guided 71-72% (Q4) and competition/custom silicon'),
 'Bull':dict(w=.25,g=[.71,.27,.15,.10,.07,.05,.04,.04,.03,.03],m0=.39,m5=.37,mult=22,mult5=20,cashhit=0,
             story='Consensus delivered (FY28 $725B, FY29 $920B), ~96% of FY30 ~$1.06T; margin holds ~37-39%; multiple near current EV/FCF-AS ~22.6x'),
}
def run(S,price=P_VER,verbose=True,shift=None):
    out={}
    for k,s in S.items():
        rev=path(REV27,s['g']); m=margins(s['m0'],s['m5']); f=rev*m   # FCFAS FY28..FY37
        if s['cashhit']: pass
        # A: year-3 (FY30 = index2) and year-5 (FY32 = index4)
        a3=f[2]/SH*s['mult']; a5=f[4]/SH*s['mult5']
        hit=s['cashhit']
        # B: DCF at year n of flows beyond n (+TV on FY37 flow)
        def dcf_at(n):
            v=0
            for t in range(n+1,11):
                v+=f[t-1]/(1+R)**(t-n)
            tv=f[9]*(1+TG)/(R-TG)/(1+R)**(10-n)
            return v+tv
        b0=dcf_at(0)+NETCASH-hit/(1+R)**2
        b3=dcf_at(3); b5=dcf_at(5)   # note: FCF of FY31.. for year-3 value (flows after FY30)
        a0=a3/(1+R)**3+NETCASH/1.0-hit/(1+R)**2
        # a3,a5 are ex cash (cash is distributed via flat shares assumption already in FCF)
        A0ps = (a3*SH/(1+R)**3 + NETCASH - hit/(1+R)**2)/SH
        B0ps = b0/SH
        val=(A0ps+B0ps)/2
        t3=((a3)+(b3/SH))/2; t5=((a5)+(b5/SH))/2
        out[k]=dict(w=s['w'],rev=rev,f=f,A0=A0ps,B0=B0ps,val=val,A3=a3,B3=b3/SH,A5=a5,B5=b5/SH,T3=t3,T5=t5,
                    r3=(t3/price)**(1/3)-1,r5=(t5/price)**(1/5)-1)
    return out
def report(out,price,label):
    w=sum(o['w']*o['val'] for o in out.values())
    bear,base,bull=out['Bear']['val'],out['Base']['val'],out['Bull']['val']
    asym=(bull-price)/(price-bear) if price>bear else float('inf')
    print('\n--- %s | price %.2f'%(label,price))
    for k,o in out.items():
        print('%s w=%.0f%% | rev FY28 %.0fB FY30 %.0fB FY32 %.0fB | FCFAS FY30 %.0fB FY32 %.0fB (%.2f /sh FY30) | A0 %.0f B0 %.0f -> value %.0f (%+.0f%%)'%(k,100*o['w'],o['rev'][0]/1000,o['rev'][2]/1000,o['rev'][4]/1000,o['f'][2]/1000,o['f'][4]/1000,o['f'][2]/SH,o['A0'],o['B0'],o['val'],100*(o['val']/price-1)))
        print('     yr3: A %.0f B %.0f avg %.0f (%+.1f%%/yr) | yr5: A %.0f B %.0f avg %.0f (%+.1f%%/yr)'%(o['A3'],o['B3'],o['T3'],100*o['r3'],o['A5'],o['B5'],o['T5'],100*o['r5']))
    print('WEIGHTED %.1f vs price %.2f = %+.1f%% | asymmetry (bull-p)/(p-bear) = %.2f:1 | bear above price? %s'%(w,price,100*(w/price-1),asym,bear>price))
    return w,asym
for p in (P_VER,P_UNV):
    out=run(S,p); w,a=report(out,p,'central 25/50/25')
# Weights sensitivity
out=run(S,P_VER)
for ws in [(.35,.45,.20),(.30,.50,.20),(.20,.50,.30),(.40,.40,.20)]:
    w=sum(x*out[k]['val'] for x,k in zip(ws,['Bear','Base','Bull']))
    print('weights',ws,'-> %.0f (%+.0f%% vs %.2f; %+.0f%% vs %.2f)'%(w,100*(w/P_VER-1),P_VER,100*(w/P_UNV-1),P_UNV))
# Sensitivities: bear multiple 15x ; base mult 15x/20x ; base margin 33% flat; L12 mid-cycle floor
import copy
def variant(f):
    S2=copy.deepcopy(S); f(S2); o=run(S2,P_VER); return o
for lbl,fn in [('bear mult 15x/14x',lambda s:s['Bear'].update(mult=15,mult5=14)),
               ('base mult 15x/14x',lambda s:s['Base'].update(mult=15,mult5=14)),
               ('base mult 22x/20x',lambda s:s['Base'].update(mult=22,mult5=20)),
               ('base FY28 +71% (consensus) then same fade',lambda s:s['Base'].update(g=[.71,.27,.10,.06,.04,.04,.03,.03,.03,.03])),
               ('bear no guarantee payout',lambda s:s['Bear'].update(cashhit=0)),
               ('bull mult 26x',lambda s:s['Bull'].update(mult=26,mult5=24))]:
    o=variant(fn); w=sum(x['w']*x['val'] for x in o.values()); b=o['Bear']['val']; u=o['Bull']['val']
    print('SENS %-45s bear %.0f base %.0f bull %.0f weighted %.0f (%+.0f%%) asym %.2f:1'%(lbl,b,o['Base']['val'],u,w,100*(w/P_VER-1),(u-P_VER)/(P_VER-b)))
# L12 mid-cycle reference (not a probability scenario): avg FCFAS 62.4B grown 3%, 15x, + net cash
mid_ref=(MID*15+NETCASH)/SH
print('\nL12 mid-cycle reference: FCFAS %d x 15 + net cash = %.0f/sh (%.0f%% vs %.2f). Not weighted: window includes FY23 pre-AI trough on a 13x smaller revenue base.'%(MID,mid_ref,100*(mid_ref/P_VER-1),P_VER))
# Pass price for asymmetry 2:1 and +15%
bear,base,bull=[out[k]['val'] for k in ['Bear','Base','Bull']]
wv=.25*bear+.5*base+.25*bull
print('Pass price weighted>=+15%%: <= %.0f ; asym 2:1: (bull-p)=2(p-bear) -> p=(bull+2*bear)/3 = %.0f'%(wv/1.15,(bull+2*bear)/3))
# Break-even prices: price at which asymmetry 2:1
# P&L on position
sh=52; cost=178.70
for p in (P_VER,P_UNV,P_LOCAL):
    print('P&L at %.2f: value %.2f cost %.2f pnl %.2f (%.1f%%)'%(p,sh*p,sh*cost,sh*(p-cost),100*(p/cost-1)))
print('Break-even to cost needs +%.0f%% from %.2f'%(100*(cost/P_VER-1),P_VER))
