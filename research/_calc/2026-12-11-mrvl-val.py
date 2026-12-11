# MRVL valuation: reverse DCF + scenarios. $M unless noted. Discount 9%, terminal 3%, 10y.
from scipy.optimize import brentq
import numpy as np
SH=922.3; ND=1042.7+701.9   # net debt + Celestial contingent consideration (FV, debt-like)
R=0.09; TG=0.03
def dcf(f0,g,gfade=False,n=10):
    v=0;f=f0
    for t in range(1,n+1):
        f*=1+g; v+=f/(1+R)**t
    tv=f*(1+TG)/(R-TG)/(1+R)**n
    return v+tv
def implied(price,f0):
    tgt=price*SH+ND
    return brentq(lambda g:dcf(f0,g)-tgt,-0.5,2.0)
for P in (153.88,145.17,140.54):
    for lab,f0 in (("TTM FCF-after-SBC 839.1",839.1),("FY26 FCF-after-SBC 805.6",805.6),("TTM FCF pre-SBC 1815.3",1815.3)):
        print(f"P={P} base={lab}: implied 10y FCF growth = {implied(P,f0)*100:.1f}%")
# V3 history: FCF/share CAGR 3y post-SBC 14.2%, pre-SBC 8.1%; rev CAGR 11.4%
print("V3 test: implied vs 1.5x hist(14.2%)=",1.5*14.2,"; vs 1.5x pre-SBC hist (8.1%)=",1.5*8.1)
# forward-base reference only: FY28E base FCF-after-SBC (22B * 14% margin) 
for f0 in (22000*0.14,):
    print("Reference (not framework base) FY28E FCFaSBC",f0,"implied 9y growth from there approx (10y calc) %",round(implied(153.88,f0)*100,1))

# ---- scenarios (standalone), year-3 = FY30E (Jan 2030), year-5 = FY32E
FY27=12212.3
sc={
 'bear':dict(w=.25,g=[0.47,0.10,0.05,0.03,0.03],m3=0.14,m5=0.14,mult=16,acc=-0.10),   # FY28 17.96B (below 22B guide)
 'base':dict(w=.50,g=[0.80,0.30,0.20,0.15,0.10],m3=0.20,m5=0.22,mult=24,acc=0.05),    # FY28 22.0B = guide
 'bull':dict(w=.25,g=[0.97,0.40,0.30,0.20,0.15],m3=0.26,m5=0.28,mult=30,acc=0.167),   # FY28 24.0B
}
STRIKE=206.58; WARR=58.97
P=153.88; FEE=3200/SH  # regulatory termination fee per share
PCLOSE=0.75
def warrant_adj(v):  # treasury-method dilution on 59M warrants if in the money (assume vested)
    return v if v<=STRIKE else v*SH/(SH+WARR*(1-STRIKE/v))  # approx: iterate below
def per_share(eq):
    v=eq/SH
    for _ in range(50):
        d=WARR*max(0,1-STRIKE/v) if v>STRIKE else 0
        v=eq/(SH+d)
    return v
out={}
for name,s in sc.items():
    rev=[FY27]
    for g in s['g']: rev.append(rev[-1]*(1+g))
    # rev idx: 0=FY27,1=FY28,2=FY29,3=FY30,4=FY31,5=FY32
    mar=lambda i: 0.08+(s['m3']-0.08)*min(i,3)/3 if i<=3 else s['m3']+(s['m5']-s['m3'])*(i-3)/2
    fcf=[rev[i]*mar(i) for i in range(6)]
    res={}
    for yr,idx in ((3,3),(5,5)):
        cum=sum(fcf[1:idx+1])   # retained after-SBC FCF (no buyback credit; conservative)
        ev=fcf[idx]*s['mult']
        eq=ev-ND+cum
        vA=per_share(eq)
        res[f'A{yr}']=vA
    # method B: 10-y DCF from FY28 (yr1). yrs1-3 = FY28-30 explicit; yrs4-10 revenue growth fades linearly from FY30 growth to 3%, margin flat at m5 (FIXED: fade revenue, not FCF)
    f=fcf[1:4]; pv=sum(f[i]/(1+R)**(i+1) for i in range(3))
    g3=rev[3]/rev[2]-1; r_=rev[3]; gs=np.linspace(g3,TG,8)[1:]
    for t,g in enumerate(gs,start=4):
        r_*=1+g; fl=r_*s['m5']; pv+=fl/(1+R)**t
    tv=fl*(1+TG)/(R-TG)/(1+R)**10
    eqB=pv+tv-ND
    res['B0']=per_share(eqB)
    res['B3']=res['B0']*(1+R)**3; res['B5']=res['B0']*(1+R)**5
    res['rev']=[round(x) for x in rev]; res['fcf']=[round(x) for x in fcf]
    out[name]=res
    print(name,"rev",res['rev'],"fcf_aSBC",res['fcf'])
    print("   A3 %.0f A5 %.0f | B(now) %.0f B3 %.0f B5 %.0f"%(res['A3'],res['A5'],res['B0'],res['B3'],res['B5']))
# deal overlay: closed: value*(1+acc); fail: value - FEE ; weights PCLOSE
def overlay(v,acc,pc=PCLOSE): return pc*v*(1+acc)+(1-pc)*(v-FEE)
print("\nStandalone (no overlay) and with merger overlay (P(close)=75%)")
tab={}
for name,s in sc.items():
    r=out[name]
    now_std=(r['B0'])  # method B is the 'today' value; method A is year-3 value discounted to today
    A_now=r['A3']/(1+R)**3
    std_now=(A_now+r['B0'])/2
    std3=(r['A3']+r['B3'])/2; std5=(r['A5']+r['B5'])/2
    ov=lambda v: overlay(v,s['acc'])
    tab[name]=dict(A_now=A_now,B_now=r['B0'],std_now=std_now,now=ov(std_now),y3=ov(std3),y5=ov(std5),
        A3=ov(r['A3']),B3=ov(r['B3']),A5=ov(r['A5']),B5=ov(r['B5']),std3=std3,std5=std5)
    t=tab[name]
    print(f"{name}: today A(disc) {A_now:.0f} B {r['B0']:.0f} avg {std_now:.0f} -> w/ overlay {t['now']:.0f} | y3 A {t['A3']:.0f} B {t['B3']:.0f} avg {t['y3']:.0f} | y5 A {t['A5']:.0f} B {t['B5']:.0f} avg {t['y5']:.0f}")
for P_ in (153.88,145.17):
    wv=sum(sc[n]['w']*tab[n]['now'] for n in sc); wstd=sum(sc[n]['w']*tab[n]['std_now'] for n in sc)
    asym=(tab['bull']['now']-P_)/(P_-tab['bear']['now'])
    print(f"P={P_}: weighted (overlay) {wv:.1f} ({(wv/P_-1)*100:+.0f}%) ; standalone {wstd:.1f} ({(wstd/P_-1)*100:+.0f}%) ; asym {asym:.2f}:1")
    for n in sc: print("   ",n,"value",round(tab[n]['now']),"vs price",f"{(tab[n]['now']/P_-1)*100:+.0f}%",
        "IRR3 %.1f%% IRR5 %.1f%%"%(((tab[n]['y3']/P_)**(1/3)-1)*100,((tab[n]['y5']/P_)**(1/5)-1)*100))
# weighted 3y/5y
w3=sum(sc[n]['w']*tab[n]['y3'] for n in sc); w5=sum(sc[n]['w']*tab[n]['y5'] for n in sc)
print("weighted y3 %.0f (IRR %.1f%%), y5 %.0f (IRR %.1f%%)"%(w3,((w3/153.88)**(1/3)-1)*100,w5,((w5/153.88)**(1/5)-1)*100))
# pass price: price at which weighted>=+15% and asym>=2 (bear/bull fixed)
bear,bull=tab['bear']['now'],tab['bull']['now']; wv=sum(sc[n]['w']*tab[n]['now'] for n in sc)
p_asym=(bull+2*bear)/3   # (bull-P)/(P-bear)=2 -> P=(bull+2bear)/3
p_val=wv/1.15
print("pass price: asym>=2 -> %.1f ; weighted>=+15%% -> %.1f ; binding %.1f"%(p_asym,p_val,min(p_asym,p_val)))
# sensitivity: bull-case exit multiple, deal accretion zero, P(close) 
for pc in (0.5,0.75,1.0):
    w=sum(sc[n]['w']*overlay(tab[n]['std_now'],sc[n]['acc'],pc) for n in sc); print("P(close)",pc,"weighted",round(w,1))
w0=sum(sc[n]['w']*overlay(tab[n]['std_now'],0.0) for n in sc); print("zero accretion all scen weighted",round(w0,1))
# equal-prob weights check & bear flag
print("Bear value vs price: bear",round(bear),"price",153.88,"-> bear below price:",bear<153.88)
# current multiples for context
print("Run-rate Q4 guide: NG EPS mid 1.47 x4 =",1.47*4,"P/E",round(153.88/(1.47*4),1),"; SBC-burdened EPS/qtr =",round(1.47-290*0.89/922,2),"-> P/E",round(153.88/((1.47-290*0.89/922)*4),1))
