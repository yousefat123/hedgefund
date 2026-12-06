# ASML valuation: reverse DCF (mid-cycle FCF, L12) + bear/base/bull. ALL IN EUR (m) then converted to USD at the end. Never mix EUR FCF with USD mcap.
import sys
PX_USD=1323.35            # close 2026-12-04 (StockAnalysis + QuiverQuant, retrieved 2026-12-05/06)
FX=float(sys.argv[1]) if len(sys.argv)>1 else 1.0801   # USD per EUR, Banque de France 2026-12-04 (single source; sensitivity run at 1.10, 1.13)
SH=383.5                  # Q3'26 weighted diluted shares (m); period-end count lower after ~2.8m Q3 buyback (not disclosed in summary stmts)
PX=PX_USD/FX
MCAP=PX*SH
NC=9090.2                 # conservative net cash EUR m (cash+STI 12,735.1 - LT debt 1,963.0 - Dec-25 ST borrowings 1,681.9 as ceiling)
EV=MCAP-NC
R=0.09; TG=0.03; DIV=7.52  # 4 x 1.88 EUR interim dividend/yr
TAX=0.17; OTHER=400.0      # NI = EBIT*(1-tax) + 400 (equity-method profit ~0.3B + net interest ~0.1B)
print(f"FX {FX}  price ${PX_USD} = EUR {PX:,.1f}  mcap EUR {MCAP/1e3:,.1f}B (USD {PX_USD*SH/1e3:,.1f}B)  net cash {NC:,.0f}  EV EUR {EV/1e3:,.1f}B")

def dcf(f0,g,n=10,r=R,tg=TG):
    v=0;f=f0
    for t in range(1,n+1):
        f*=1+g; v+=f/(1+r)**t
    return v+f*(1+tg)/(r-tg)/(1+r)**n
def implied(f0,target):
    lo,hi=-0.5,1.0
    for _ in range(200):
        mid=(lo+hi)/2
        if dcf(f0,mid)<target: lo=mid
        else: hi=mid
    return mid

TTM_SALES=39473.6; MID_FCFM=0.315; SBC_TTM=218.4
bases={
 "TTM reported FCF 20,999 (deposit-inflated)":20999.4,
 "TTM FCF less Q3 NC contract-liab jump (15,269)":15269.1,
 "FY2025 reported FCF 11,027":11027.3,
 "5-yr avg nominal FCF FY21-25 (8,086)":8086.0,
 "MID-CYCLE: 31.5% x TTM sales, after SBC (PRIMARY)":MID_FCFM*TTM_SALES-SBC_TTM,
 "MID-CYCLE pre-SBC (31.5% x TTM sales)":MID_FCFM*TTM_SALES,
 "31.5% x FY26E guided sales 44,500, after SBC":MID_FCFM*44500-SBC_TTM,
}
print("\nReverse DCF (EV target, 9%, tg 3%, 10y constant growth)")
imp={}
for k,v in bases.items():
    g=implied(v,EV); imp[k]=g
    print(f"  {k:58s} base {v:8,.0f}  implied g {g*100:5.1f}%  FCF/EV {v/EV*100:4.1f}%  FCF/mcap {v/MCAP*100:4.2f}%  EV/FCF {EV/v:5.1f}x")
prim=bases["MID-CYCLE: 31.5% x TTM sales, after SBC (PRIMARY)"]
print("History: FCF/share CAGR FY22-25 16.3% ; revenue CAGR FY22-25 15.6%")
g=imp["MID-CYCLE: 31.5% x TTM sales, after SBC (PRIMARY)"]
print("PRIMARY implied g %.1f%% = %.2fx FCF/sh hist, %.2fx rev hist ; V3 test (>1.5x hist AND >20%%): %s"%(g*100,g/0.163,g/0.156,"FIRES" if (g>1.5*0.163 and g>0.20) else "not fired"))
print("Purchase obligations 12,700 / mcap = %.2f%%"%(12700/MCAP*100))
print("EV/Sales TTM %.1fx ; P/E TTM core (NI ex Mistral 12,965 / 385 sh) = %.1fx ; P/E on FY26E EPS 41.4 (consensus, aggregator) %.1fx ; on FY27E EPS 56.2 (consensus, aggregator) %.1fx"%(EV/TTM_SALES,PX/(12965.3/385.0),PX/41.4,PX/56.2))

# ---------- scenarios ----------
S={
 'Bear':dict(w=.25,sales=[44000,38000,40000,43000,46000],om=[.36,.30,.29,.30,.31],mult=18,sh=-0.015),
 'Base':dict(w=.50,sales=[54000,60000,63000,66000,69000],om=[.41,.395,.38,.375,.37],mult=25,sh=-0.015),
 'Bull':dict(w=.25,sales=[58000,68000,76000,82000,88000],om=[.43,.44,.45,.45,.45],mult=30,sh=-0.015),
}
def run(S,verbose=True,mult_override=None):
    res={}
    for n,s in S.items():
        ebit=[a*b for a,b in zip(s['sales'],s['om'])]
        ni=[e*(1-TAX)+OTHER for e in ebit]
        fcf=[e*(1-TAX)+0.005*a for e,a in zip(ebit,s['sales'])]   # FCF ~ NOPAT + 0.5% of sales other income; SBC already inside EBIT
        shs=[SH*(1+s['sh'])**t for t in range(1,6)]
        eps=[a/b for a,b in zip(ni,shs)]
        mult=s['mult'] if mult_override is None else mult_override[n]
        A={y:eps[y-1]*mult for y in (3,5)}
        A0=A[3]/(1+R)**3+sum(DIV/(1+R)**t for t in (1,2,3))
        f=fcf[:]; gl=f[4]/f[3]-1
        for t in range(5,10):
            gg=gl+(TG-gl)*(t-4)/6; f.append(f[-1]*(1+gg))
        pv=sum(f[t]/(1+R)**(t+1) for t in range(10)); tv=f[9]*(1+TG)/(R-TG)/(1+R)**10
        B0=(pv+tv+NC)/SH
        def Bat(yr):
            p=sum(f[t]/(1+R)**(t+1-yr) for t in range(yr,10)); tt=f[9]*(1+TG)/(R-TG)/(1+R)**(10-yr)
            return (p+tt+NC)/shs[yr-1]
        B={3:Bat(3),5:Bat(5)}
        val=(A0+B0)/2
        d=dict(w=s['w'],A0=A0,B0=B0,val=val,A3=A[3],A5=A[5],B3=B[3],B5=B[5],eps3=eps[2],eps5=eps[4],fcf3=fcf[2],eps=eps,mult=mult)
        for yr in (3,5):
            tgt=(A[yr]+B[yr])/2; d[f't{yr}']=tgt
        res[n]=d
        if verbose:
            print(f"\n{n} (w={s['w']:.0%}) EUR: sales FY27-31 "+"/".join(f"{x/1e3:.1f}" for x in s['sales'])+f" B ; op margin "+"/".join(f"{x*100:.1f}" for x in s['om'])+"%")
            print(f"   EPS FY27-31: "+"/".join(f"{x:.1f}" for x in eps)+f" ; FCF FY27-31 B: "+"/".join(f"{x/1e3:.1f}" for x in fcf)+f" ; exit {mult}x trailing P/E on yr-3/yr-5 EPS")
            print(f"   A (exit multiple) yr3 EUR {A[3]:,.0f} yr5 EUR {A[5]:,.0f}; A discounted today (incl PV div) EUR {A0:,.0f}")
            print(f"   B (DCF 10y, fade to 3%): today EUR {B0:,.0f}; yr3 {B[3]:,.0f}; yr5 {B[5]:,.0f}")
            print(f"   Scenario value today avg(A,B) EUR {val:,.0f} = USD {val*FX:,.0f} ({(val*FX/PX_USD-1)*100:+.0f}% vs price) ; A leg USD {A0*FX:,.0f}, B leg USD {B0*FX:,.0f}")
            for yr in (3,5):
                tgt=d[f't{yr}']; px=(tgt/PX)**(1/yr)-1; tr=((tgt+DIV*yr)/PX)**(1/yr)-1
                print(f"   yr{yr} target avg(A,B) EUR {tgt:,.0f} = USD {tgt*FX:,.0f}: price CAGR {px*100:+.1f}%, total-return CAGR (+EUR {DIV}/yr div, undiscounted) {tr*100:+.1f}%")
            if n=='Bear':
                print(f"   >>> BEAR LEG CHECK vs price: A USD {A0*FX:,.0f}, B USD {B0*FX:,.0f}, price USD {PX_USD}: "+("BEAR DCF LEG ABOVE PRICE - FLAG" if B0*FX>PX_USD else "both legs below price (genuine bear)"))
    return res
res=run(S)
W=sum(r['w']*r['val'] for r in res.values())*FX
print(f"\nWEIGHTED value today USD {W:,.0f} vs price {PX_USD} -> {(W/PX_USD-1)*100:+.1f}%")
print("  A-only weighted USD %.0f ; B-only weighted USD %.0f"%(sum(r['w']*r['A0'] for r in res.values())*FX,sum(r['w']*r['B0'] for r in res.values())*FX))
bear=res['Bear']['val']*FX; bull=res['Bull']['val']*FX; base=res['Base']['val']*FX
asym=(bull-PX_USD)/(PX_USD-bear)
print(f"Asymmetry = (bull {bull:,.0f} - {PX_USD})/({PX_USD} - bear {bear:,.0f}) = {asym:.2f}:1")
for yr in (3,5):
    Wt=sum(r['w']*r[f't{yr}'] for r in res.values())*FX
    a=(res['Bull'][f't{yr}']*FX-PX_USD)/(PX_USD-res['Bear'][f't{yr}']*FX)
    print(f"Weighted yr{yr} target USD {Wt:,.0f} ({((Wt/PX_USD)**(1/yr)-1)*100:+.1f}%/yr price); asym on yr{yr} targets {a:.2f}:1")
# pass price for lab BUY: weighted >= +15% AND asym >= 2:1
p15=W/1.15
pasym=(bull+2*bear)/3
print(f"PASS PRICE (lab BUY): weighted/1.15 = USD {p15:,.0f}; asym>=2 needs price <= (bull+2*bear)/3 = USD {pasym:,.0f}; binding = USD {min(p15,pasym):,.0f} ({(min(p15,pasym)/PX_USD-1)*100:+.0f}% vs close)")
print("Lab verdict:", "BUY" if (W/PX_USD-1>=0.15 and asym>=2) else ("HOLD (asymmetry short)" if W/PX_USD-1>=0.15 else ("SELL/AVOID" if W/PX_USD-1<-0.20 else "HOLD")))

if FX==1.0801:
    print("\n=== SENSITIVITIES (weighted value USD, FX 1.0801) ===")
    for lab,mo in {"exit mults 20/30/35":{'Bear':20,'Base':30,'Bull':35},"exit mults 22/28/32":{'Bear':22,'Base':28,'Bull':32},"exit mults 18/25/30 (base)":None}.items():
        r=run(S,False,mo); w=sum(x['w']*x['val'] for x in r.values())*FX
        b=r['Bear']['val']*FX; u=r['Bull']['val']*FX
        print(f"  {lab:28s}: weighted {w:,.0f} ({(w/PX_USD-1)*100:+.0f}%), bear {b:,.0f}, base {r['Base']['val']*FX:,.0f}, bull {u:,.0f}, asym {(u-PX_USD)/(PX_USD-b):.2f}:1")
    import copy
    S2=copy.deepcopy(S); S2['Base']['om']=[.41,.38,.35,.34,.333]
    r=run(S2,False); w=sum(x['w']*x['val'] for x in r.values())*FX
    print(f"  Base margin glides to mid-cycle 33.3% (FY29 35%): base {r['Base']['val']*FX:,.0f}; weighted {w:,.0f} ({(w/PX_USD-1)*100:+.0f}%)")
    S3=copy.deepcopy(S); S3['Base']['sales']=[57200,64000,68000,71000,74000]; S3['Base']['om']=[.43,.42,.41,.40,.40]
    r=run(S3,False); w=sum(x['w']*x['val'] for x in r.values())*FX
    print(f"  Base = consensus-like (FY27 sales 57.2B, OM 43%->40%): base {r['Base']['val']*FX:,.0f}; weighted {w:,.0f} ({(w/PX_USD-1)*100:+.0f}%)")
    S4=copy.deepcopy(S); S4['Bear']['w']=.20; S4['Base']['w']=.50; S4['Bull']['w']=.30
    r=run(S4,False); w=sum(x['w']*x['val'] for x in r.values())*FX
    print(f"  Weights 20/50/30: weighted {w:,.0f} ({(w/PX_USD-1)*100:+.0f}%)")
    # market-implied: what year-3 EPS needed at 25x for value=price (A leg)
    need=(PX-sum(DIV/(1+R)**t for t in (1,2,3)))*(1+R)**3/25
    print(f"  Break-even (A leg, 25x exit): FY29 EPS needed EUR {need:.1f} vs base FY29 EPS EUR {res['Base']['eps3']:.1f}, consensus FY27E ~56 (aggregator)")
    print(f"  Break-even at 30x exit: EUR {(PX-sum(DIV/(1+R)**t for t in (1,2,3)))*(1+R)**3/30:.1f}")
