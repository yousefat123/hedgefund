"""PYPL financials 2026-12-06. All inputs from filings (USD m) unless noted.
Sources: 10-Q Q3'26 (filed 2026-10-27, sec.gov 000163391726000088); 8-K Q3'26 release (0001633917-26-000086);
Q2'26 release (q4cdn); Q1'26 release (0001633917-26-000065); FY25 10-K (0001633917-26-000024); FY24 10-K (0001633917-25-000019).
Retrieved 2026-12-05/06."""
import math
# ---- fiscal years (10-K) ----
FY = {  # rev, opinc, ni, cfo, capex, sbc, dil_sh, tx_exp, losses, pretax, tax
 2022: dict(rev=27518, oi=3837, ni=2419, cfo=5813, capex=706, sbc=1261, sh=1158),
 2023: dict(rev=29771, oi=5028, ni=4246, cfo=4843, capex=623, sbc=1475, sh=1107, te=14385, loss=1682, pt=5411, tax=1165),
 2024: dict(rev=31797, oi=5325, ni=4147, cfo=7450, capex=683, sbc=1230, sh=1039, te=15697, loss=1442, pt=5329, tax=1182),
 2025: dict(rev=33172, oi=6065, ni=5233, cfo=6416, capex=852, sbc=1002, sh=968, te=15987, loss=1720, pt=6292, tax=1059),
}
print("== Fiscal years ==")
for y, d in FY.items():
    fcf = d['cfo'] - d['capex']; d['fcf'] = fcf
    s = f"FY{y}: rev {d['rev']} opm {100*d['oi']/d['rev']:.1f}% FCF {fcf} ({100*fcf/d['rev']:.1f}%) FCF/sh {fcf/d['sh']:.2f} SBC% {100*d['sbc']/d['rev']:.2f} FCF-SBC {fcf-d['sbc']}"
    if 'te' in d:
        d['tm'] = d['rev'] - d['te'] - d['loss']; s += f" TM$ {d['tm']} ({100*d['tm']/d['rev']:.1f}%)"
    print(s)
cagr = lambda a, b, n: (b / a) ** (1 / n) - 1
print("Rev CAGR FY22-25 %.2f%%" % (100 * cagr(FY[2022]['rev'], FY[2025]['rev'], 3)))
print("FCF CAGR FY22-25 %.2f%%; FCF/sh CAGR %.2f%%" % (100 * cagr(FY[2022]['fcf'], FY[2025]['fcf'], 3),
      100 * cagr(FY[2022]['fcf'] / FY[2022]['sh'], FY[2025]['fcf'] / FY[2025]['sh'], 3)))
print("Diluted share CAGR FY22-25 %.2f%%/yr" % (100 * cagr(FY[2022]['sh'], FY[2025]['sh'], 3)))
cfo3 = sum(FY[y]['cfo'] for y in (2023, 2024, 2025)); ni3 = sum(FY[y]['ni'] for y in (2023, 2024, 2025))
print("3-yr cum CFO %d NI %d ratio %.2f" % (cfo3, ni3, cfo3 / ni3))
tm3 = [100 * FY[y]['tm'] / FY[y]['rev'] for y in (2023, 2024, 2025)]
print("TM% FY23-25", [round(x, 2) for x in tm3], "avg %.2f" % (sum(tm3) / 3))

# ---- quarters (last 4) ----
# Q4'25 = FY25 - 9M25 (9M25 from Q3'26 10-Q comparatives)
N9_25 = dict(rev=24496, te=11735, loss=1330, oi=4554, ni=3796, cfo=4032, capex=658, sbc=792, pt=4665, tax=869)
N9_26 = dict(rev=25619, te=12798, loss=1161, oi=4317, ni=3290, cfo=4709, capex=600, sbc=767, pt=4077, tax=787)
Q = {}
Q["Q4'25"] = dict(rev=8676, oi=1511, ni=1437, cfo=2384, capex=194, sbc=FY[2025]['sbc'] - N9_25['sbc'],
                  te=FY[2025]['te'] - N9_25['te'], loss=FY[2025]['loss'] - N9_25['loss'], sh=939,
                  prior_rev=8366, adj_timing=-95)
Q["Q1'26"] = dict(rev=8353, oi=1488, ni=1113, cfo=1134, capex=231, sbc=259, te=4165, loss=378, sh=920, prior_rev=7791, adj_timing=817)
Q["Q2'26"] = dict(rev=8682, oi=1427, ni=1104, cfo=1983, capex=208, sbc=None, te=None, loss=None, sh=882, prior_rev=8288, adj_timing=57)
Q["Q3'26"] = dict(rev=8584, oi=1402, ni=1073, cfo=1592, capex=161, sbc=233, te=4248, loss=386, sh=858, prior_rev=8417, adj_timing=616)
# derive Q2 te/loss/sbc from 9M less Q1,Q3
Q["Q2'26"]['te'] = N9_26['te'] - Q["Q1'26"]['te'] - Q["Q3'26"]['te']
Q["Q2'26"]['loss'] = N9_26['loss'] - Q["Q1'26"]['loss'] - Q["Q3'26"]['loss']
Q["Q2'26"]['sbc'] = N9_26['sbc'] - Q["Q1'26"]['sbc'] - Q["Q3'26"]['sbc']
# consistency checks vs reported totals
assert sum(Q[k]['cfo'] for k in ("Q1'26", "Q2'26", "Q3'26")) == N9_26['cfo'], "CFO 9M mismatch"
assert sum(Q[k]['capex'] for k in ("Q1'26", "Q2'26", "Q3'26")) == N9_26['capex'], "capex 9M mismatch"
assert sum(Q[k]['oi'] for k in ("Q1'26", "Q2'26", "Q3'26")) == N9_26['oi'], "OI mismatch"
assert sum(Q[k]['rev'] for k in ("Q1'26", "Q2'26", "Q3'26")) == N9_26['rev'], "rev mismatch"
print("\n== Quarters ==")
for k, d in Q.items():
    d['fcf'] = d['cfo'] - d['capex']; d['tm'] = d['rev'] - d['te'] - d['loss']; d['adj'] = d['fcf'] + d['adj_timing']
    print(f"{k}: rev {d['rev']} yoy {100*(d['rev']/d['prior_rev']-1):.1f}% opm {100*d['oi']/d['rev']:.1f}% TM$ {d['tm']} ({100*d['tm']/d['rev']:.1f}%) "
          f"FCF {d['fcf']} ({100*d['fcf']/d['rev']:.1f}%) adjFCF {d['adj']} SBC {d['sbc']} ({100*d['sbc']/d['rev']:.1f}%) dil_sh {d['sh']}")
T = {k: sum(Q[q][k] for q in Q) for k in ('rev', 'oi', 'ni', 'cfo', 'capex', 'sbc', 'te', 'loss', 'tm', 'fcf', 'adj', 'prior_rev')}
print("\n== TTM (Q4'25..Q3'26) ==")
print(T)
print("TTM rev growth %.2f%%  opm %.2f%%  FCF margin %.2f%%  FCF-SBC %d (%.2f%%)  SBC %% rev %.2f%%  TM %% %.2f%%" % (
    100 * (T['rev'] / T['prior_rev'] - 1), 100 * T['oi'] / T['rev'], 100 * T['fcf'] / T['rev'], T['fcf'] - T['sbc'],
    100 * (T['fcf'] - T['sbc']) / T['rev'], 100 * T['sbc'] / T['rev'], 100 * T['tm'] / T['rev']))
print("TTM mgmt-adjusted FCF %d (timing add-back %d)" % (T['adj'], T['adj'] - T['fcf']))
print("TM pct TTM vs FY23-25 avg: %+.2f pts" % (100 * T['tm'] / T['rev'] - sum(tm3) / 3))
# ---- balance sheet / returns (2026-09-30) ----
EQ, LTD, STD = 19483, 10939, 2533
CASH, STI, LTI, STRAT = 7160, 3120, 4785, 1728
debt = LTD + STD; cash_all = CASH + STI + LTI; cash_x = cash_all - STRAT
print("\n== Balance sheet 2026-09-30 ==")
print("debt %d cash+inv(all) %d ex-strategic %d | net cash(all) %d ; net debt(ex-strategic) %d" % (debt, cash_all, cash_x, cash_all - debt, debt - cash_x))
tax_ttm_pt = (N9_26['pt'] + (FY[2025]['pt'] - N9_25['pt'])); tax_ttm = (N9_26['tax'] + (FY[2025]['tax'] - N9_25['tax']))
etr = tax_ttm / tax_ttm_pt
nopat = T['oi'] * (1 - etr)
ic = EQ + debt - cash_x; ic_all = EQ + debt - cash_all
print("TTM ETR %.1f%% NOPAT %.0f ; IC(ex-strat cash) %d ROIC %.1f%% ; IC(all cash) %d ROIC %.1f%%" % (100 * etr, nopat, ic, 100 * nopat / ic, ic_all, 100 * nopat / ic_all))
# FY25 ROIC (year-end balances)
ic25 = 20256 + (9987 + 1596) - (8049 + 2373 + 4330 - 1904)
nop25 = FY[2025]['oi'] * (1 - FY[2025]['tax'] / FY[2025]['pt'])
print("FY25 ROIC %.1f%% (IC %d NOPAT %.0f). FY23/FY24 ROIC: NULL (short-term debt not in retrieved balance sheets)" % (100 * nop25 / ic25, ic25, nop25))
da_ttm = 963 - 729 + 735
ebitda = T['oi'] + da_ttm
print("D&A TTM %d EBITDA TTM %d ; net debt/EBITDA (ex-strat) %.2fx" % (da_ttm, ebitda, (debt - cash_x) / ebitda))
print("Interest coverage 9M26: EBIT 4317 / interest expense 375 = %.1fx (interest income 336)" % (4317 / 375))
# ---- shares / market cap ----
price = 57.51
sh_out, dil_extra = 837, 858 - 849
sh_dil = sh_out + dil_extra
mcap = price * sh_dil
ev = mcap + (debt - cash_x)
print("\n== Market cap (close 2026-12-04 $57.51) ==")
print("shares out 837 + dilution(858-849=9) = %d ; mcap %.0f ; EV %.0f" % (sh_dil, mcap, ev))
for lbl, f in (("GAAP FCF TTM", T['fcf']), ("FY25 GAAP FCF", FY[2025]['fcf']), ("TTM FCF after SBC", T['fcf'] - T['sbc']), ("mgmt adj TTM", T['adj'])):
    print(f"{lbl:20s} {f:7.0f}  FCF yield {100*f/mcap:5.1f}%  EV/FCF {ev/f:5.1f}x")
print("EV/Sales TTM %.2fx ; P/E on FY26 guided non-GAAP 5.60: %.1fx ; GAAP guided 5.07: %.1fx" % (ev / T['rev'], price / 5.60, price / 5.07))
print("TTM GAAP EPS = Q4'25 1.53 + 9M26 3.71 = %.2f -> P/E %.1fx" % (1.53 + 3.71, price / (1.53 + 3.71)))
print("Share count: Q3'26 diluted 858 vs Q3'25 960 = %.1f%% ; shares out 837 vs 920 at 2025-12-31 = %.1f%%" % (100 * (858 / 960 - 1), 100 * (837 / 920 - 1)))
print("Off-BS: op leases undiscounted 934 + indemnified sold loans 3700 = %.0f -> %.1f%% of mcap (leases alone %.1f%%)" % (934 + 3700, 100 * 4634 / mcap, 100 * 934 / mcap))
print("Maturities: remainder-2026 1250 + 2027 1083 = 2333 vs cash(ex-strat) %d" % cash_x)
print("Buyback TTM ~6000 vs GAAP FCF TTM %d -> %.0f%% payout (ex dividends ~0.5bn)" % (T['fcf'], 100 * 6000 / T['fcf']))
