"""NICE reverse DCF + scenario lab per frameworks/fa-valuation-methods.md. $M unless per-share.
Price 85.02 (close 2026-12-04, quiverquant row; StockAnalysis 12-05 page consistent). Diluted shares 59.306M (Q3'26 weighted diluted, 6-K 2026-11-04).
Net cash 350.9M (cash 312.3 + ST inv 38.6 at 2026-09-30, no debt, $300M revolver undrawn as of 2026-02-26). SBC treated as a cost (FCF after SBC)."""
PX=85.02; SH=59.306; NC=350.936; R=0.09; TG=0.03
EV=PX*SH-NC
def dcf_ev(f0,g,n=10,r=R,tg=TG):
    pv=0;f=f0
    for t in range(1,n+1):
        f*=1+g; pv+=f/(1+r)**t
    return pv+f*(1+tg)/(r-tg)/(1+r)**n
def solve(f0,ev=EV,tg=TG,r=R):
    lo,hi=-0.3,0.6
    for _ in range(200):
        m=(lo+hi)/2
        if dcf_ev(f0,m,tg=tg,r=r)>ev: hi=m
        else: lo=m
    return m
bases={"TTM FCF as filed 466.9":466.898,
 "TTM FCF after SBC 296.8":296.828,
 "FY26 guide mid 11% x 3,180 = 349.8 as filed":0.11*3180,
 "FY26 guide mid reported, after SBC (349.8-173.0)":0.11*3180-0.0544*3180,
 "FY26 normalized 13% x 3,180 as filed (413.4)":0.13*3180,
 "FY26 normalized after SBC (413.4-173.0=240.4) [PRIMARY]":0.13*3180-0.0544*3180,
 "FY25 FCF after SBC 476.8 (stale, ref)":476.755}
print(f"EV {EV:,.0f}M mcap {PX*SH:,.0f}M price {PX}")
imp={}
for k,v in bases.items():
    imp[k]=solve(v); print(f"  {k:62s} implied 10y FCF growth {imp[k]:.2%}")
prim=imp["FY26 normalized after SBC (413.4-173.0=240.4) [PRIMARY]"]
hist_fps=0.1800; hist_rev=0.1053
print(f"history: FCF/sh CAGR FY22-25 {hist_fps:.1%}, revenue CAGR {hist_rev:.2%}")
print(f"primary implied {prim:.2%}: /FCFps hist = {prim/hist_fps:.2f} ; /rev hist = {prim/hist_rev:.2f}")
print("V3 test (implied>1.5x hist AND >20%):", prim>1.5*hist_fps and prim>0.20)
for r_,tg_ in ((0.10,0.025),(0.085,0.03)):
    print(f"  sens r={r_:.1%} tg={tg_:.1%}: primary base implied {solve(240.4,tg=tg_,r=r_):.2%}")
for p in (PX*0.9,PX*1.1):
    print(f"  price {p:.2f}: implied {solve(240.4,ev=p*SH-NC):.2%}")

# ---------- scenarios ----------
REV0=3180.0; M0=0.13-0.0544   # FY26E FCF-after-SBC margin, normalized
scen={
 "Bear":dict(w=.25,g=[.03,.01,0,-.02,-.03,-.03,-.02,0,0,0],m_end=.05,ramp=3,mult=9.0,tg=.01),
 "Base":dict(w=.50,g=[.075,.075,.075,.07,.07,.065,.06,.055,.05,.045],m_end=.095,ramp=3,mult=15.0,tg=.03),
 "Bull":dict(w=.25,g=[.10,.11,.12,.12,.115,.105,.095,.085,.075,.065],m_end=.13,ramp=5,mult=19.0,tg=.03),
}
res={}
for name,s in scen.items():
    rev=REV0; rows=[]
    for i,g in enumerate(s["g"],1):
        rev*=1+g; m=M0+(s["m_end"]-M0)*min(i,s["ramp"])/s["ramp"]; rows.append((rev,m,rev*m))
    f=[x[2] for x in rows]; fps=[x/SH for x in f]; ncps=NC/SH
    def A(n):
        pv=sum(fps[t-1]/(1+R)**t for t in range(1,n+1)); tgt=fps[n-1]*s["mult"]
        return pv+tgt/(1+R)**n+ncps, tgt+ncps   # present value, year-n target (incl. today's net cash held)
    A3,T3=A(3); A5,T5=A(5)
    pv=sum(fps[t-1]/(1+R)**t for t in range(1,11)); tv=fps[9]*(1+s["tg"])/(R-s["tg"])
    B=pv+tv/(1+R)**10+ncps
    def Bn(n): return sum(fps[t-1]/(1+R)**(t-n) for t in range(n+1,11))+tv/(1+R)**(10-n)+ncps
    B3,B5=Bn(3),Bn(5)
    cum3,cum5=sum(fps[:3]),sum(fps[:5])
    V=(A3+B)/2
    res[name]=dict(w=s["w"],A=A3,B=B,V=V,T3A=T3,T5A=T5,B3=B3,B5=B5,cum3=cum3,cum5=cum5)
    print(f"\n{name} w={s['w']:.0%} mult {s['mult']}x FCF-after-SBC TG {s['tg']:.0%}: rev y3 {rows[2][0]:,.0f} y5 {rows[4][0]:,.0f} | margin y3 {rows[2][1]:.1%} y5 {rows[4][1]:.1%} | FCF y3 {f[2]:.0f} y5 {f[4]:.0f} | FCF/sh y3 {fps[2]:.2f} y5 {fps[4]:.2f}")
    print(f"  A (3y PV + exit + net cash) {A3:.2f} | B (10y DCF + net cash) {B:.2f} | scenario value avg {V:.2f}  ({V/PX-1:+.1%})")
    print(f"  Targets: A y3 {T3:.2f} y5 {T5:.2f} | B y3 {B3:.2f} y5 {B5:.2f} | cum FCF/sh y3 {cum3:.2f} y5 {cum5:.2f}")
    for lab,t,n,c in (("A y3",T3,3,cum3),("A y5",T5,5,cum5),("B y3",B3,3,cum3),("B y5",B5,5,cum5)):
        print(f"    {lab}: price-only {(t/PX)**(1/n)-1:+.1%}/yr ; incl cum FCF (not reinvested) {((t+c)/PX)**(1/n)-1:+.1%}/yr")
W=sum(r["w"]*r["V"] for r in res.values()); WA=sum(r["w"]*r["A"] for r in res.values()); WB=sum(r["w"]*r["B"] for r in res.values())
print(f"\nWeighted (A+B avg) {W:.2f} ({W/PX-1:+.1%}); A only {WA:.2f} ({WA/PX-1:+.1%}); B only {WB:.2f} ({WB/PX-1:+.1%})")
bear,bull=res["Bear"]["V"],res["Bull"]["V"]
print(f"Asymmetry (A+B): ({bull:.2f}-{PX})/({PX}-{bear:.2f}) = {(bull-PX)/(PX-bear):.2f}:1 ; bear DCF leg {res['Bear']['B']:.2f} vs price {PX} -> above price? {res['Bear']['B']>PX}")
print(f"Asymmetry A only: {(res['Bull']['A']-PX)/(PX-res['Bear']['A']):.2f}:1 ; B only: {(res['Bull']['B']-PX)/(PX-res['Bear']['B']):.2f}:1")
# pass price: weighted value / 1.15 for BUY bar; and price where asymmetry=2:1
print(f"Price at which weighted value = +15%: {W/1.15:.2f}; = +30%: {W/1.30:.2f}")
ps=[p/10 for p in range(300,1500)]
for p in ps:
    if (bull-p)/(p-bear)>=2 and p>bear: best=p
print("Max price with asymmetry>=2:1 (A+B):",best)
# probability-weighted sensitivity: weights 35/50/15
W2=.35*res['Bear']['V']+.5*res['Base']['V']+.15*res['Bull']['V']; print(f"weights 35/50/15: {W2:.2f} ({W2/PX-1:+.1%})")
# discount 10% / TG 2.5% base only
# peers
print("\nMultiples NICE: EV/Sales TTM %.2f ; EV/FCF TTM %.1f ; EV/FCF after SBC %.1f ; EV/FCF fwd-normalized after SBC %.1f ; fwd-normalized FCF yield after SBC %.1f%%" % (EV/3128.147, EV/466.898, EV/296.828, EV/240.4, 240.4/(PX*SH)*100))

# ---------- sensitivity: stress-base (margin flat at normalized 7.56%, growth 6%->3%, multiple 13x) ----------
def run(g,m_end,ramp,mult,tg,w_r=R):
    rev=REV0; fps=[]
    for i,gg in enumerate(g,1):
        rev*=1+gg; m=M0+(m_end-M0)*min(i,ramp)/ramp; fps.append(rev*m/SH)
    ncps=NC/SH
    A3=sum(fps[t-1]/(1+w_r)**t for t in range(1,4))+fps[2]*mult/(1+w_r)**3+ncps
    tv=fps[9]*(1+tg)/(w_r-tg); B=sum(fps[t-1]/(1+w_r)**t for t in range(1,11))+tv/(1+w_r)**10+ncps
    return A3,B,(A3+B)/2
print("\nSENSITIVITY")
st=run([.06,.055,.05,.045,.04,.04,.035,.035,.03,.03],M0,1,13.0,.03)
print("Stress-base (margin flat %.2f%%, growth 6%%->3%%, 13x): A %.2f B %.2f avg %.2f (%+.1f%%)"%(100*M0,*st,100*(st[2]/PX-1)))
sb=scen["Base"]; r10=run(sb["g"],sb["m_end"],sb["ramp"],sb["mult"],sb["tg"],w_r=0.10)
print("Base at 10%% discount: A %.2f B %.2f avg %.2f"%r10)
# weighted with stress-base replacing base
Wst=.25*res['Bear']['V']+.5*st[2]+.25*res['Bull']['V']; print("Weighted with stress-base as base: %.2f (%+.1f%%); asym unchanged %.2f:1"%(Wst,100*(Wst/PX-1),(bull-PX)/(PX-bear)))
# 3y/5y expected-value targets (A and B), probability weighted
for lab in ("T3A","T5A","B3","B5"):
    v=sum(res[k]["w"]*res[k][lab] for k in res); n=3 if lab in("T3A","B3") else 5
    print(f"prob-weighted {lab}: {v:.2f}  -> {(v/PX)**(1/n)-1:+.1%}/yr price-only")
