"""META valuation 2026-12-11. Price = close 2026-12-09 $651.17 (quiverquant, retrieved 2026-12-10; 12-10 close unverified).
Filed inputs: see 2026-12-11-meta-fin.py. Scenario assumptions are OPINION. $M unless noted."""
PRICE=651.17; SH=2573.0; R,TG=0.09,0.03
NETDEBT=83669-82449            # 10-Q 2026-09-30: debt 80,922+2,747 current less cash+MS 82,449 (ex leases)
LEGAL_ACCR=11577+8304          # accrued legal liabilities (current+non-current) 10-Q 2026-09-30 = debt-like cash outflow
MCAP=PRICE*SH; EV=MCAP+NETDEBT; print("mcap %.0f EV %.0f (net debt %d; legal accruals %d treated debt-like separately)"%(MCAP,EV,NETDEBT,LEGAL_ACCR))
def dcf_const(f0,g,n=10,r=R,tg=TG):
    pv=0;f=f0
    for t in range(1,n+1): f*=1+g; pv+=f/(1+r)**t
    return pv+f*(1+tg)/(r-tg)/(1+r)**n
def solve(fn,target,lo=-0.5,hi=1.5):
    for _ in range(200):
        m=(lo+hi)/2
        if fn(m)<target: lo=m
        else: hi=m
    return m
print("\n--- Reverse DCF (9%, TG 3%, 10 yr). Target = EV + legal accruals (debt-like) ---")
T=EV+LEGAL_ACCR
bases={"TTM FCF reported 25,127":25127,"FY2025 FCF reported 43,585":43585,"FY2025 FCF after SBC 23,158":23158,"FY2024 FCF 52,103 (pre-ramp peak)":52103,"FY2023-25 avg FCF 46,233":(43010+52103+43585)/3,
 "TTM FCF after SBC -1,816":-1816}
for k,v in bases.items():
    if v<=0: print("%-42s not usable (<=0): L11 substitution"%k); continue
    print("%-42s implied 10-yr FCF growth %5.1f%%   (EV only, no legal: %5.1f%%)"%(k,100*solve(lambda g:dcf_const(v,g),T),100*solve(lambda g:dcf_const(v,g),EV)))
print("History: FCF CAGR FY23-25 0.7%/yr; FCF/sh 1.7%; revenue CAGR FY23-25 22.1%; 1.5x = 33.2%")
# L11-style: implied revenue growth with terminal FCF-after-SBC margin, rev0 = FY26E 256,212 (9M 181,712 + Q4 guide mid 74,500)
REV0=181712+74500
def dcf_rev(g,m_start,mT,n=10):
    pv=0;rev=REV0
    for t in range(1,n+1):
        rev*=1+g; m=m_start+(mT-m_start)*min(t-1,4)/4; pv+=rev*m/(1+R)**t
    return pv+rev*mT*(1+TG)/(R-TG)/(1+R)**n
print("\n--- Implied 10-yr revenue growth: FCF margin AFTER SBC ramps from -3% (FY27) to terminal by FY31 (L11-style) ---")
for mT in (0.10,0.13,0.15,0.20,0.25):
    try: g=solve(lambda g:dcf_rev(g,-0.03,mT),T,-0.1,0.8)
    except Exception: g=float('nan')
    print("terminal FCF-after-SBC margin %4.1f%% -> implied revenue CAGR %5.1f%%"%(100*mT,100*g))

# ---------------- Scenarios (OPINION) ----------------
SC={
 "Bear":dict(w=.25,g=[.14,.09,.07,.06,.05],g10=.03,m=[.00,.06,.11,.14,.16],mT=.22,sbc=[.11,.11,.105,.10,.10],sbcT=.10,leg=.015,
             opm29=.24,opm31=.25,intr=8000,tax=.17,sh29=2660,sh31=2670,pe=14,legal_inc=25000),
 "Base":dict(w=.50,g=[.19,.15,.12,.10,.09],g10=.04,m=[.04,.12,.18,.21,.22],mT=.30,sbc=[.105,.10,.095,.09,.09],sbcT=.09,leg=.005,
             opm29=.31,opm31=.32,intr=6000,tax=.16,sh29=2650,sh31=2650,pe=19,legal_inc=5000),
 "Bull":dict(w=.25,g=[.24,.19,.16,.13,.11],g10=.05,m=[.08,.17,.23,.26,.27],mT=.36,sbc=[.10,.09,.085,.08,.08],sbcT=.08,leg=.003,
             opm29=.37,opm31=.39,intr=5000,tax=.15,sh29=2630,sh31=2620,pe=22,legal_inc=0),
}
PREF_DIV=812.5  # 6.5% x $12.5B preferred, deducted from earnings to common (8-K 2026-10-29)
def build(p):
    gr=list(p["g"]); nf=10-len(gr)
    for i in range(1,nf+1): gr.append(p["g"][-1]+(p["g10"]-p["g"][-1])*i/nf)
    rev=[];cur=REV0
    for g in gr: cur*=1+g; rev.append(cur)
    m=list(p["m"])+[p["m"][-1]+(p["mT"]-p["m"][-1])*i/nf for i in range(1,nf+1)]
    s=list(p["sbc"])+[p["sbc"][-1]+(p["sbcT"]-p["sbc"][-1])*i/nf for i in range(1,nf+1)]
    fcf=[r*(mm-ss-p["leg"]) for r,mm,ss in zip(rev,m,s)]
    return gr,rev,m,s,fcf
def dcf_val(fcf,r=R):
    pv=sum(f/(1+r)**(t+1) for t,f in enumerate(fcf)); tv=fcf[-1]*(1+TG)/(r-TG)/(1+r)**10; return pv+tv
def ev_at(fcf,n,r=R):   # EV at end of year n of the remaining flows
    rest=fcf[n:]; pv=sum(f/(1+r)**(t+1) for t,f in enumerate(rest)); tv=fcf[-1]*(1+TG)/(r-TG)/(1+r)**len(rest); return pv+tv
res={}
print("\n--- Scenarios ---")
for k,p in SC.items():
    gr,rev,m,s,fcf=build(p)
    ev=dcf_val(fcf); eq=ev-NETDEBT-LEGAL_ACCR-p["legal_inc"]; B=eq/SH
    # method A: year-3 (FY2029) and year-5 (FY2031) EPS x trailing P/E
    def eps(yr,opm,sh): 
        r=rev[yr-1]; ebit=r*opm; return ((ebit-p["intr"])*(1-p["tax"])-PREF_DIV)/sh
    e29=eps(3,p["opm29"],p["sh29"]); e31=eps(5,p["opm31"],p["sh31"])
    A3=e29*p["pe"]; A5=e31*p["pe"]
    # B targets: equity at year n = EV_n - (net debt0 + legal - cumulative FCF after SBC) - legal_inc ; dividends ignored (disclosed)
    def Bn(n):
        nd=NETDEBT+LEGAL_ACCR+p["legal_inc"]-sum(fcf[:n]); return (ev_at(fcf,n)-nd)/(SH+ (65 if n else 0))
    B3,B5=Bn(3),Bn(5)
    val=(A3/(1.09**3)+B)/2  # today's value = avg(A discounted 3y at 9%, B DCF)  <- see note
    # spec: scenario value = average of methods. A is a year-3 value: discount to today at 9% (stated).
    res[k]=dict(w=p["w"],A_today=A3/1.09**3,B=B,val=val,A3=A3,A5=A5,B3=B3,B5=B5,e29=e29,e31=e31,rev29=rev[2],rev31=rev[4],fcf29=fcf[2],fcf31=fcf[4],fcf26_27=fcf[0])
    print("%s: rev 2027 %.0f 2029 %.0f 2031 %.0f | FCF-after-SBC 2027 %.0f 2029 %.0f 2031 %.0f 2036 %.0f (margin 2036 %.1f%%)"%(k,rev[0],rev[2],rev[4],fcf[0],fcf[2],fcf[4],fcf[9],100*fcf[9]/rev[9]))
    print("   EPS 2029 %.2f x%dx = %.0f (3y) ; EPS 2031 %.2f = %.0f (5y) | A today (disc) %.0f | B DCF %.0f | B 3y %.0f B 5y %.0f | scenario value %.0f"%(e29,p["pe"],A3,e31,A5,A3/1.09**3,B,B3,B5,val))
wv=sum(r["w"]*r["val"] for r in res.values()); print("\nWEIGHTED VALUE %.0f vs price %.2f -> %+.1f%%"%(wv,PRICE,100*(wv/PRICE-1)))
bear,bull=res["Bear"]["val"],res["Bull"]["val"]
print("Bear %.0f %s price | Bull %.0f"%(bear,"ABOVE" if bear>PRICE else "below",bull))
print("Asymmetry (bull-price)/(price-bear) = %.2f:1"%((bull-PRICE)/(PRICE-bear)) if bear<PRICE else "bear>=price: n/a")
print("Methods separately: A-only weighted %.0f ; B-only weighted %.0f"%(sum(r["w"]*r["A_today"] for r in res.values()),sum(r["w"]*r["B"] for r in res.values())))
print("\n--- Targets (3y = end FY2029, 5y = end FY2031), annualised return vs 651.17, ex dividends ---")
for k,r in res.items():
    for lab,x,n in (("A 3y",r["A3"],3),("B 3y",r["B3"],3),("A 5y",r["A5"],5),("B 5y",r["B5"],5)):
        print("%s %s: %6.0f  (%+.1f%%/yr)"%(k,lab,x,100*((x/PRICE)**(1/n)-1)))
    avg3=(r["A3"]+r["B3"])/2; avg5=(r["A5"]+r["B5"])/2
    print("%s avg(A,B): 3y %.0f (%+.1f%%/yr), 5y %.0f (%+.1f%%/yr)"%(k,avg3,100*((avg3/PRICE)**(1/3)-1),avg5,100*((avg5/PRICE)**(1/5)-1)))
w3=sum(r["w"]*(r["A3"]+r["B3"])/2 for r in res.values()); w5=sum(r["w"]*(r["A5"]+r["B5"])/2 for r in res.values())
print("Prob-weighted 3y %.0f (%+.1f%%/yr), 5y %.0f (%+.1f%%/yr)"%(w3,100*((w3/PRICE)**(1/3)-1),w5,100*((w5/PRICE)**(1/5)-1)))
# sensitivities
print("\n--- Sensitivities ---")
for k in ("Bear","Base","Bull"):
    p=SC[k]; gr,rev,m,s,fcf=build(p)
    ev=dcf_val(fcf); 
    print(k,"B DCF @8%% %.0f @9%% %.0f @10%% %.0f ; SBC ignored (add back) @9%% %.0f"%(
        (dcf_val(fcf,.08)-NETDEBT-LEGAL_ACCR-p["legal_inc"])/SH,(ev-NETDEBT-LEGAL_ACCR-p["legal_inc"])/SH,(dcf_val(fcf,.10)-NETDEBT-LEGAL_ACCR-p["legal_inc"])/SH,
        (dcf_val([r*(mm-p["leg"]) for r,mm in zip(rev,m)])-NETDEBT-LEGAL_ACCR-p["legal_inc"])/SH))
# pro forma financing: +12.5B pref cash(+claim), +28.7B fwd equity cash, +65M shares
print("Pro forma Oct-Nov-26 raise: equity+cash %.1fB for +65M sh = $%.0f/sh (vs price %.0f): value-neutral at market; bonds ($15B + EUR 9B) net-debt neutral"%(41.2,41200/65,PRICE))
# P&L vs cost
sh=14; cost=655.5
print("\nP&L: cost basis %.2f x 14 = %.2f ; market (12-09 %.2f) = %.2f ; unrealised %.2f (%+.1f%%) ; tax at 25%% on gain (if positive) = %.2f"%(cost,cost*sh,PRICE,PRICE*sh,(PRICE-cost)*sh,100*(PRICE/cost-1),max(0,(PRICE-cost)*sh*.25)))
print("Position value %.0f"%(PRICE*sh))
# multiples
print("\nMultiples @%.2f: GAAP TTM EPS 29.31 -> %.1fx ; core 29.75 -> %.1fx ; EV/FCF reported %.1fx ; EV/(FCF after SBC) n/m ; FCF yield reported %.2f%% ; EV/Sales TTM %.1fx"%(PRICE,PRICE/29.31,PRICE/29.75,EV/25127,100*25127/MCAP,EV/241606))
print("EV/FCF FY25 %.1fx ; FCF yield FY25 %.2f%%; FY25 after SBC yield %.2f%%"%(EV/43585,100*43585/MCAP,100*23158/MCAP))
