"""AMZN FA composite per fa-metric-spec v1. None = null (excluded from pillar average, counted for V6)."""
def pillar(xs):
    v = [x for x in xs if x is not None]
    return 50 * sum(v) / len(v), len(xs) - len(v)
S = dict(
 P1=[1, None, 1, 0, -2],        # ROIC 19.3% (ex-investments) +1 | trend null | GM +2.67pts +1 | OM 13.1% 0 | FCF mgn -5.3% -2
 P2=[0, 1, -2, 0],              # rev CAGR FY23-25 11.7% 0 | TTM yoy 15.4% +1 | FCF/sh CAGR -45.7% -2 | guidance in line/maintained 0
 P3=[None, -2, -2, 0, 0],       # fwd PE null | EV/FCF FCF<=0 -2 | FCF yield -1.5% -2 | rev-DCF implied 14.2% vs 11.7% (+2.5pt) 0 | weighted -8.4% 0
 P4=[1, 2, 2, -1],              # ND/EBITDA 0.36x +1 | cov 23.3x +2 | OCF/NI 2.03 +2 | off-BS 15.2% mcap -1
 P5=[-1, 1, 0, 1, -2],          # dilution 1.6%/yr -1 | SBC 2.49% +1 | RPO concentration >=17% 0 | moat strong +1 | governance literal probe -2
)
W = dict(P1=.25, P2=.20, P3=.25, P4=.15, P5=.15)
def comp(S, label):
    tot, nulls, out = 0, 0, {}
    for k, xs in S.items():
        p, n = pillar(xs); out[k] = round(p, 1); tot += W[k] * p; nulls += n
    print("%-58s %s composite %.1f -> %d  nulls %d" % (label, out, tot, round(tot), nulls))
comp(S, "AS SCORED")
import copy
def var(label, **chg):
    s = copy.deepcopy(S)
    for k, (i, v) in chg.items(): s[k][i] = v
    comp(s, label)
var("governance +1 (PM open decision: probe = minor)", P5=(4, 1))
var("governance 0 (dual-class-like)", P5=(4, 0))
var("moat +2", P5=(3, 2))
var("fwd P/E scored -2 (pre-profit literal)", P3=(0, -2))
var("fwd P/E +0 / ROIC trend 0 (nulls filled neutral)", P3=(0, 0), P1=(1, 0))
var("ROIC raw 13.6% -> 0", P1=(0, 0))
var("weighted-value sub-metric -1 (sensitivity -18% no stakes)", P3=(4, -1))
var("off-BS 0 (excl. unconditional purchase oblig.)", P4=(3, 0))
s = copy.deepcopy(S); s["P5"][4] = 1; s["P3"][4] = 1; s["P1"][0] = 1; s["P2"][3] = 1; s["P4"][3] = 0
comp(s, "BEST-CASE combo (gov +1, scen +1, guid +1, offBS 0)")
s = copy.deepcopy(S); s["P3"][3] = -1; s["P3"][4] = -1; s["P5"][3] = 0; s["P2"][3] = -1
comp(s, "WORST-CASE combo (rDCF -1, scen -1, moat 0, guid -1)")
