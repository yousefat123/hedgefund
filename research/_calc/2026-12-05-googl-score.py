"""GOOGL FA scoring + FY22 FCF/share CAGR, 2026-12-05. Inputs: filed ($M). FY22 OCF/capex from 10-K FY2024 (verified 2026-12-05);
FY22 diluted shares derived = NI 59,972 / diluted EPS 4.56 (bounds from EPS rounding shown)."""
fcf22 = 91495 - 31485
sh22_lo, sh22_hi = 59972/4.565, 59972/4.555
sh22 = 59972/4.56
fcf25, sh25 = 73266, 12230
fcf_t, sh_t = 19747, 12368
for nm, sh in (("mid", sh22), ("lo", sh22_lo), ("hi", sh22_hi)):
    print("FY22 FCF/sh (%s, sh %.0f) %.3f ; CAGR FY22-25 %.2f%% ; FY22->TTM(3.75y) %.2f%%" % (nm, sh, fcf22/sh, 100*(((fcf25/sh25)/(fcf22/sh))**(1/3)-1), 100*(((fcf_t/sh_t)/(fcf22/sh))**(1/3.75)-1)))
print("FY22 FCF", fcf22, "FCFm %.1f%%" % (100*fcf22/282836))
# 3-yr cum OCF/NI FY22-25 not needed; V7 FY23-25 = 391758/306083
print("V7 FY23-25 %.3f ; rolling FY24+FY25+9M26 0.962 ; both >0.5" % (391758/306083))
# pillars
P1=[1,-2,1,2,-1]; P2=[1,1,None,None]; P3=[None,-2,-2,-2,-1]; P4=[2,2,2,0]; P5=[1,0,1,1,0]
import sys
def pil(x):
    v=[a for a in x if a is not None]; return 50*sum(v)/len(v)
def comp(P2s, P3s=P3, P4s=P4):
    p=[pil(P1),pil(P2s),pil(P3s),pil(P4s),pil(P5)]
    return p, .25*p[0]+.20*p[1]+.25*p[2]+.15*p[3]+.15*p[4]
# FCF/sh CAGR FY22-25 score: 
import math
cagr = 100*(((fcf25/sh25)/(fcf22/sh22))**(1/3)-1)
s = 2 if cagr>=20 else 1 if cagr>=10 else 0 if cagr>=3 else -1 if cagr>=0 else -2
print("FCF/sh CAGR FY22-25 %.2f%% -> score %d" % (cagr, s))
P2a=[1,1,s,None]
p,c=comp(P2a); print("BASE pillars",[round(x,1) for x in p],"composite %.2f"%c)
# sensitivities
P4b=[2,2,0,0]; p,c=comp(P2a,P3,P4b); print("OCF/NI rolling 0.96 (score 0):",[round(x,1) for x in p],"%.2f"%c)
P1n=[1,-2,1,2,1]; p,c=comp(P2a,P3,P4); print("FCF margin normalised (FY25 18.2% -> +1):",[round(x,1) for x in p],"%.2f"%c)
P3n=[None,-2,-2,-2,-1]; 
P3r=[None,-2,-2,-1,-1]; p,c=comp(P2a,P3r); print("DCF vs revenue history (-1):",[round(x,1) for x in p],"%.2f"%c)
P3x=[None,-1,-1,-1,0]; p,c=comp(P2a,P3x); print("Generous valuation (EV/FCF FY25 47x=-1, FCF yld FY25 2.08%=-1, DCF -1, scen 0):",[round(x,1) for x in p],"%.2f"%c)
# generous all-in
P1g=[1,-2,1,2,1]; p=[pil(P1g),pil(P2a),pil(P3x),pil(P4),pil(P5)]; print("all generous", [round(x,1) for x in p], "%.2f"%(.25*p[0]+.2*p[1]+.25*p[2]+.15*p[3]+.15*p[4]))
# EV/FCF at FY25 base, price 285.39
