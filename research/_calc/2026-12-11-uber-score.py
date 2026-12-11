# UBER FA score. Sub-metric scores (-2..2); pillar = mean(non-null)*50; composite weights .25/.20/.25/.15/.15
import numpy as np, subprocess, sys
def pil(x): x=[v for v in x if v is not None]; return np.mean(x)*50
# --- sensitivity: normalized FCF base (cash taxes, HMRC $1.5B remaining, legal accruals $2.2B) ---
exec(open('/home/claude/hedgefund/research/_calc/2026-12-11-uber-val.py').read().split('# scenarios')[0].replace('print(','(lambda *a,**k:None)('))
from scipy.optimize import brentq
for hc in (0,.2,.3):
    b=f0*(1-hc); g=brentq(lambda g: dcf([g]*10,f0=b)[0]-ndps-P,-.3,.5); print('FCF haircut',hc,'implied g',round(g*100,1))
implied=0.019
# P1: ROIC 16.2 ->+1 ; trend 5.5->16.2 (+10.7) ->+2 ; GM +0.1pt ->0 ; op margin 12.4 ->0 ; FCF margin after SBC 14.8 ->0 (raw 18.4 -> +1)
P1=pil([1,2,0,0,0]); P1raw=pil([1,2,0,0,1])
# P2: rev CAGR 2y 18.1 ->+1 ; TTM 13.9 ->+1 ; FCF/sh CAGR >20 ->+2 ; guidance 'tepid/maintained' ->0 (aggregator)
P2=pil([1,1,2,0])
# P3: fwd PE null; EV/FCF post-SBC 15.8x ->+1 ; yield post-SBC 6.6% ->+2 ; reverse DCF 1.9% << half history ->+2 ; weighted +25.7% ->+1
P3=pil([None,1,2,2,1]); P3raw=pil([None,2,2,2,1])
# P4 primary (excl unclosed M&A): ND/EBITDA .53 ->+1 ; int cov 13.6 ->+1 ; OCF/NI .96 ->0 ; OBS 2.5% ->+1 ; alt OBS 13.2% ->-1
P4=pil([1,1,0,1]); P4alt=pil([1,1,0,-1])
# P5 primary: shares -0.7%/yr +1 ; SBC 3.65% +1 ; conc null ; moat +1 ; gov -2 (probe reading). alt: conc +2 (literal), gov +1 (minor), moat 0
P5=pil([1,1,None,1,-2]); P5alt=pil([1,1,2,1,1]); P5moat0=pil([1,1,None,0,-2])
w=[.25,.20,.25,.15,.15]
def comp(p): return sum(a*b for a,b in zip(w,p))
print('pillars',[round(x,1) for x in (P1,P2,P3,P4,P5)])
print('COMPOSITE primary',round(comp([P1,P2,P3,P4,P5]),1))
print('alt A (governance +1 & conc +2 literal)',round(comp([P1,P2,P3,P4,P5alt]),1))
print('alt B (P4 incl signed M&A)',round(comp([P1,P2,P3,P4alt,P5]),1))
print('alt C (raw FCF, not post-SBC: P1,P3)',round(comp([P1raw,P2,P3raw,P4,P5]),1))
print('alt D (moat 0)',round(comp([P1,P2,P3,P4,P5moat0]),1))
print('worst: P4alt + P5 moat0 + ',round(comp([P1,P2,P3,P4alt,P5moat0]),1))
