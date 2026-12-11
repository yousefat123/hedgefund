"""META FA score 2026-12-11. Sub-scores per frameworks/fa-metric-spec.md. Inputs from 2026-12-11-meta-fin.py / -val.py. None = null."""
import itertools
def pillar(xs):
    v=[x for x in xs if x is not None]; return 50*sum(v)/len(v), len(v), sum(1 for x in xs if x is None)
def comp(fcfm, fcfy, gov, ev_fcf=-2):
    P1=[+1,-1,0,+2,fcfm]            # ROIC 22.2% (+1); trend 30.8->22.2 = -8.6pts (-1); GM -0.44 vs 3y avg (0); op margin 32.9% (+2); FCF margin
    P2=[+1,+2,-1,None]              # rev CAGR 22.1% (+1); TTM +27.5% (+2); FCF/sh CAGR +1.7% (-1); guidance vs consensus null (consensus unsourced)
    P3=[None,ev_fcf,fcfy,-2,-1]     # fwd P/E vs 5y median null; EV/FCF; FCF yield; reverse DCF 21.0% vs 1.7% hist (>1.5x: -2); weighted -21% (-1)
    P4=[+1,+2,+2,-2]                # ND/EBITDA 0.01x (+1); int cover 71.5x FY25 (+2); OCF/NI 1.72 (+2); off-B/S 23.9% of mcap (-2)
    P5=[+1,-1,+1,+1,gov]            # shares -1.05%/yr (+1); SBC 11.2% (-1); no customer>=10% (+1 lower bound); moat strong (+1); governance
    ps=[pillar(p) for p in (P1,P2,P3,P4,P5)]; w=[.25,.20,.25,.15,.15]
    c=sum(wi*p[0] for wi,p in zip(w,ps)); return c,ps
rows=[("PRIMARY: FCF after SBC (margin -1, yield -2), governance=probe -2",-1,-2,-2),
      ("Governance reading B: dual-class 0 (after-SBC FCF)",-1,-2,0),
      ("Spec-literal reported FCF (margin 0, yield -1), governance probe -2",0,-1,-2),
      ("Spec-literal reported FCF, governance dual-class 0",0,-1,0)]
for lab,fm,fy,g in rows:
    c,ps=comp(fm,fy,g); print("%-72s composite %.1f -> %d | P1 %.1f P2 %.1f P3 %.1f P4 %.1f P5 %.1f | nulls %d"%(lab,c,round(c),*[p[0] for p in ps],sum(p[2] for p in ps)))
