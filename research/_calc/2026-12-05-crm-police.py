# Police independent re-run, CRM, 2026-12-05. Inputs from 8-K 2026-12-02, Q4 FY26 release 2026-02-25, 10-Q Q3 FY27.
P_OLD, P = 182.88, 180.23      # 12-03 close (research); 12-04 close (marketscreener, aggregator)
SH = 807.0                      # Q4 FY27 diluted guide (8-K)
# --- verification arithmetic
ocf9, capex9, ocf9p, capex9p = 9604, 484, 9532, 453
fcf9, fcf9p = ocf9-capex9, ocf9p-capex9p
q4fy26_fcf = 5464-141
ttm_fcf = fcf9 + q4fy26_fcf
sbc_ttm = 2753 + (3509-2426)
print("9M FCF %d vs PY %d -> %+.2f%%" % (fcf9, fcf9p, 100*(fcf9/fcf9p-1)))
print("Q3 FCF %d ; TTM FCF %d ; TTM SBC %d ; TTM FCF-SBC %d" % (1634-168, ttm_fcf, sbc_ttm, ttm_fcf-sbc_ttm))
fy27_fcf = 14402*1.045; q4_need = fy27_fcf - fcf9
print("FY27 FCF guide mid %.0f -> implied Q4 FCF %.0f vs Q4 FY26 %d (%+.1f%%)" % (fy27_fcf, q4_need, q4fy26_fcf, 100*(q4_need/q4fy26_fcf-1)))
# leverage pro forma
debt, cash, ebitda = 39500, 7326, 13200
pend = 6000+2700+1900   # Braze (equity value) + Cresta + Listen Labs, 10-Q subsequent events/pending
nd = debt-cash
print("Net debt %d, ND/EBITDA %.2fx ; + pending/subsequent M&A %d -> %.2fx ; cash left if unfunded by debt %d" % (nd, nd/ebitda, pend, (nd+pend)/ebitda, cash-pend))
ebit, int_run = 9204, 467*4
print("Coverage run-rate %.1fx ; if +$%dM debt @5%% -> %.1fx" % (ebit/int_run, pend, ebit/(int_run+pend*0.05)))
print("M&A cash FY26 (research) 9.3B + 9M FY27 6.2B + post-Q3 10.6B = %.1fB vs TTM FCF-SBC %.1fB" % (9.3+6.2+10.6, (ttm_fcf-sbc_ttm)/1000))

# --- reverse DCF
def dcf(b, g, r=0.09, tg=0.03, n=10):
    pv=0; f=b
    for t in range(1,n+1):
        f*=1+g; pv+=f/(1+r)**t
    return pv + f*(1+tg)/(r-tg)/(1+r)**n
def solve(b, price, r=0.09, tg=0.03):
    lo,hi=-0.3,0.6
    for _ in range(200):
        m=(lo+hi)/2
        if dcf(b,m,r,tg)>price: hi=m
        else: lo=m
    return m
for lab,b in (("as filed",ttm_fcf),("after SBC",ttm_fcf-sbc_ttm)):
    for p in (P_OLD,P):
        print("reverse DCF %-9s @%.2f: %.2f%%" % (lab,p,100*solve(b/SH,p)))
# with pending M&A treated as debt-like claim on equity (no acquired FCF credited)
adj = P + pend/SH
print("reverse DCF after SBC, price + pending M&A per share (%.2f): %.2f%%" % (pend/SH, 100*solve((ttm_fcf-sbc_ttm)/SH, adj)))

# --- scenario lab (replica of research structure)
REV0=46325.0; FCF0=14402*1.045; M0=(FCF0-0.09*REV0)/REV0
S = {"Bear":dict(w=.25,g=[.03,.01,0,-.02,-.03,-.03,-.02,0,0,0],me=.18,mr=5,mult=8.,tg=.01),
     "Base":dict(w=.5,g=[.09,.085,.08,.075,.07,.065,.06,.055,.05,.045],me=.245,mr=3,mult=14.,tg=.03),
     "Bull":dict(w=.25,g=[.11,.11,.105,.10,.095,.09,.085,.08,.075,.07],me=.28,mr=5,mult=18.,tg=.03)}
def val(s, r=0.09, adj_ps=0.0, gscale=1.0, mult=None):
    rev=REV0; f=[]
    for i,g in enumerate(s["g"],1):
        rev*=1+g*gscale; k=min(i,s["mr"])/s["mr"]; m=M0+(s["me"]-M0)*k; f.append(rev*m/SH)
    mu = mult if mult else s["mult"]
    A=sum(f[t-1]/(1+r)**t for t in range(1,4))+f[2]*mu/(1+r)**3
    B=sum(f[t-1]/(1+r)**t for t in range(1,11))+f[9]*(1+s["tg"])/(r-s["tg"])/(1+r)**10
    return (A+B)/2 - adj_ps, A-adj_ps, B-adj_ps
def run(label, price=P, **kw):
    base_kw = {k:v for k,v in kw.items() if k not in ("base_only",)}
    out={}
    for n,s in S.items():
        if kw.get("base_only") and n!="Base":
            kk={k:v for k,v in base_kw.items() if k in ("r","adj_ps")}
            out[n]=val(s,**kk)
        else:
            out[n]=val(s,**base_kw)
    W=sum(S[n]["w"]*out[n][0] for n in S)
    be,bu=out["Bear"][0],out["Bull"][0]
    asym=(bu-price)/(price-be)
    print("%-58s bear %7.2f base %7.2f bull %7.2f | W %7.2f (%+5.1f%%) asym %.2f:1" % (label,be,out["Base"][0],bu,W,100*(W/price-1),asym))
    return W,be
print("\nSCENARIOS")
run("research replica @182.88", price=P_OLD)
run("research replica @180.23")
run("A only check @180.23")
run("pending M&A $10.6B deducted (no acquired FCF credited)", adj_ps=pend/SH)
run("base growth halved (base only)", gscale=0.5, base_only=True)
run("base exit multiple 12x", mult=12., base_only=True)
run("base exit 10x", mult=10., base_only=True)
run("r=10%", r=0.10)
run("r=10% + M&A deducted", r=0.10, adj_ps=pend/SH)
run("r=10% + M&A deducted + base growth halved", r=0.10, adj_ps=pend/SH, gscale=0.5, base_only=True)
# Method A only (no generous 17x-implied terminal)
def runA(label, price=P, r=0.09, adj=0.0):
    o={n:val(s,r=r,adj_ps=adj)[1] for n,s in S.items()}
    W=sum(S[n]["w"]*o[n] for n in S); asym=(o["Bull"]-price)/(price-o["Bear"])
    print("%-58s bear %7.2f base %7.2f bull %7.2f | W %7.2f (%+5.1f%%) asym %.2f:1" % (label,o["Bear"],o["Base"],o["Bull"],W,100*(W/price-1),asym))
runA("Method A only @180.23")
runA("Method A only, M&A deducted", adj=pend/SH)
runA("Method A only, r=10%, M&A deducted", r=0.10, adj=pend/SH)

# --- composite rescoring
def comp(p1,p2,p3,p4,p5): return 0.25*p1+0.2*p2+0.25*p3+0.15*p4+0.15*p5
pil=lambda xs: sum(xs)/len(xs)*50
base=dict(p1=[0,1,0,1,2],p2=[0,1,2,0],p3=[2,2,2,2],p4=[-1,0,2,-1],p5=[1,0,1,1,1])
def C(**ch):
    d={k:list(v) for k,v in base.items()}
    for k,(i,v) in ch.items():
        pk=k.split("_")[0]; d[pk][i]=v
    return comp(*(pil(d[k]) for k in ("p1","p2","p3","p4","p5")))
print("\nCOMPOSITE")
print("research as scored: %.2f" % C())
print("SBC-consistent (FCF margin after SBC +1, EV/FCF-after-SBC 16.9x +1): %.2f" % C(p1_a=(4,1), p3_a=(1,1)))
print("guidance -1 only: %.2f" % C(p2_a=(3,-1)))
print("SBC-consistent + guidance -1: %.2f" % C(p1_a=(4,1), p3_a=(1,1), p2_a=(3,-1)))
print("SBC-consistent + guidance -1 + pro-forma coverage -1: %.2f" % C(p1_a=(4,1), p3_a=(1,1), p2_a=(3,-1), p4_a=(1,-1)))
print("EV after SBC & pro forma EV: EV/FCF-SBC = %.1fx" % ((P*SH+nd+pend)/(ttm_fcf-sbc_ttm)))

print("\nORGANIC-ONLY TEST (strip ~2 pts acquired growth from base & bull, M&A deducted once)")
import copy
S2=copy.deepcopy(S)
for n in ("Base","Bull"):
    S2[n]["g"]=[g-0.02 for g in S2[n]["g"]]
def run2(label, price=P, r=0.09, adj=0.0):
    o={n:val(s,r=r,adj_ps=adj) for n,s in S2.items()}
    W=sum(S2[n]["w"]*o[n][0] for n in S2); be,bu=o["Bear"][0],o["Bull"][0]
    WA=sum(S2[n]["w"]*o[n][1] for n in S2)
    print("%-45s bear %.2f base %.2f bull %.2f | W %.2f (%+.1f%%) asym %.2f:1 | A-only W %.2f (%+.1f%%)" % (label,be,o["Base"][0],bu,W,100*(W/price-1),(bu-price)/(price-be),WA,100*(WA/price-1)))
run2("organic, r=9%")
run2("organic, r=9%, pending M&A deducted", adj=pend/SH)
run2("organic, r=10%, pending M&A deducted", r=0.10, adj=pend/SH)
