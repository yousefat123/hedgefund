"""MSFT financials, 2026-12-11. $M. Sources: FY2026 annual report/10-K (Deloitte opinions 2026-07-29), earnings releases
FY26 Q2/Q3/Q4 and FY27 Q1 (2026-10-28), 10-Q Q1 FY27 (period 2026-09-30, signed 2026-10-28). Retrieved 2026-12-10/11."""
PRICE = 457.89   # close 2026-12-09 (quiverquant OHLCV; 12-08 close 476.88 cross-checked vs stockanalysis; 12-09 close consistent with -4.0% day per stockanalysis news)
fy = {  # FY ends 06-30
 "FY24": dict(rev=245122, gp=171008, oi=109433, ni=88136, ocf=118548, capex=44477, sbc=10734, dil=7469, int=2935),
 "FY25": dict(rev=281724, gp=193893, oi=128528, ni=101832, ocf=136162, capex=64551, sbc=11974, dil=7465, int=2385),
 "FY26": dict(rev=331839, gp=225465, oi=155237, ni=133749, ocf=182935, capex=115948, sbc=12405, dil=7453, int=3051),
}
q = {  # quarters (FY26 Q1..Q4, FY27 Q1)
 "Q1FY26": dict(rev=77673, gp=53630, oi=37961, ni=27747, ocf=45057, capex=19394, sbc=2983, dil=7466, int=698),
 "Q3FY26": dict(rev=82886, oi=38398, ni=31778, ocf=46679, capex=30876),
 "Q4FY26": dict(rev=90007, oi=40603, ni=35766, ocf=55441, capex=35802),
 "Q1FY27": dict(rev=92279, gp=62559, oi=45915, ni=36629, ocf=58000, capex=39367, sbc=3134, dil=7446, int=870),
}
# Q2 FY26 derived = FY26 - Q1 - Q3 - Q4 (all filed); cross-check OCF 35,758 and capex 29,876 from the Q2 release
q["Q2FY26"] = {k: fy["FY26"][k] - q["Q1FY26"][k] - q["Q3FY26"][k] - q["Q4FY26"][k] for k in ("rev", "oi", "ni", "ocf", "capex")}
print("Q2FY26 derived", q["Q2FY26"], "| release OCF 35,758 capex 29,876 -> ok" if (q["Q2FY26"]["ocf"], q["Q2FY26"]["capex"]) == (35758, 29876) else "MISMATCH")
for k, v in fy.items():
    v["fcf"] = v["ocf"] - v["capex"]; v["gm"] = v["gp"] / v["rev"]; v["om"] = v["oi"] / v["rev"]; v["fcfm"] = v["fcf"] / v["rev"]
    v["sbcp"] = v["sbc"] / v["rev"]; v["fcf_sbc"] = v["fcf"] - v["sbc"]; v["fcfps"] = v["fcf"] / v["dil"]
    print(k, {a: round(b, 4) if isinstance(b, float) else b for a, b in v.items()})
for k, v in q.items():
    v["fcf"] = v["ocf"] - v["capex"]; v["om"] = v["oi"] / v["rev"]; v["fcfm"] = v["fcf"] / v["rev"]
    print(k, {a: round(b, 4) if isinstance(b, float) else b for a, b in v.items()})
T = {}
for k in ("rev", "gp", "oi", "ni", "ocf", "capex", "sbc", "int"):
    T[k] = fy["FY26"][k] + q["Q1FY27"][k] - q["Q1FY26"][k]
T["fcf"] = T["ocf"] - T["capex"]
T["gm"] = T["gp"] / T["rev"]; T["om"] = T["oi"] / T["rev"]; T["fcfm"] = T["fcf"] / T["rev"]; T["sbcp"] = T["sbc"] / T["rev"]; T["fcf_sbc"] = T["fcf"] - T["sbc"]
print("TTM Sep-26", {a: round(b, 4) if isinstance(b, float) else b for a, b in T.items()})
# non-GAAP (ex-OpenAI) TTM NI and EPS: FY26 128,786 / 17.28 ; Q1FY27 36,422 / 4.89 ; Q1FY26 30,833 / 4.13
ng_ni = 128786 + 36422 - 30833; ng_eps = 17.28 + 4.89 - 4.13; gaap_eps = 17.95 + 4.92 - 3.72
print("TTM non-GAAP NI %d EPS %.2f | GAAP NI %d EPS %.2f | OpenAI + Anthropic etc. gap NI %d" % (ng_ni, ng_eps, T["ni"], gaap_eps, T["ni"] - ng_ni))
print("P/E GAAP %.1f | non-GAAP(ex-OpenAI) %.1f | ex-Anthropic Q4 gain (EPS 0.27 per release, discrete items) %.1f | fwd (FY27E 20.08 agg) %.1f" % (PRICE / gaap_eps, PRICE / ng_eps, PRICE / (ng_eps - 0.27), PRICE / 20.08))
# growth
print("Rev CAGR FY24->FY26 (2 intervals) %.4f ; FY26 yoy %.4f ; Q1FY27 yoy %.4f" % ((331839 / 245122) ** .5 - 1, 331839 / 281724 - 1, 92279 / 77673 - 1))
print("FCF/sh FY24 %.2f FY25 %.2f FY26 %.2f ; CAGR %.4f" % (fy["FY24"]["fcfps"], fy["FY25"]["fcfps"], fy["FY26"]["fcfps"], (fy["FY26"]["fcfps"] / fy["FY24"]["fcfps"]) ** .5 - 1))
print("Dil shares CAGR FY24->FY26 %.4f ; Q1FY27 vs Q1FY26 %.4f" % ((7453 / 7469) ** .5 - 1, 7446 / 7466 - 1))
gm_avg = sum(v["gm"] for v in fy.values()) / 3
print("GM 3-yr avg %.4f TTM %.4f delta pts %.2f" % (gm_avg, T["gm"], 100 * (T["gm"] - gm_avg)))
ocf3 = sum(v["ocf"] for v in fy.values()); ni3 = sum(v["ni"] for v in fy.values())
print("3-yr OCF %d NI %d ratio %.3f (V7 floor 0.5)" % (ocf3, ni3, ocf3 / ni3))
# balance sheet 2026-09-30
cash = 64509; debt = 35481; fl = 70973; eqinv = 37808; eq = 470509
nd = debt - cash; nd_fl = debt + fl - cash
print("Net debt (borrowings) %d ; incl finance leases %d ; /EBIT TTM %.2fx (EBITDA >= EBIT, D&A TTM not read)" % (nd, nd_fl, nd_fl / T["oi"]))
print("Interest coverage TTM %.1fx" % (T["oi"] / T["int"]))
# ROIC (IC = equity + debt + finance leases - cash&STI - equity investments), avg Jun-26 & Sep-26; tax 19% FY26 ETR (Q1 20%)
ic_jun = 442387 + 40294 + 66594 - 76843 - 36348; ic_sep = eq + debt + fl - cash - eqinv
nopat = T["oi"] * (1 - .19)
print("IC Jun26 %d Sep26 %d avg %.0f ; NOPAT %.0f ; ROIC %.3f ; ex-leases IC avg %.0f ROIC %.3f" % (ic_jun, ic_sep, (ic_jun + ic_sep) / 2, nopat, nopat / ((ic_jun + ic_sep) / 2),
      ((ic_jun - 66594) + (ic_sep - fl)) / 2, nopat / (((ic_jun - 66594) + (ic_sep - fl)) / 2)))
ic25 = 343479 + 43151 - 94565 - 15405  # Jun-25 ex-leases (finance leases Jun-25 not read)
nopat25 = fy["FY25"]["oi"] * (1 - .18)
print("FY25 ROIC ex-leases on ending IC %.3f ; TTM ex-leases on ending Sep-26 IC %.3f (window only ~1.25 yrs; 3-yr trend null)" % (nopat25 / ic25, nopat / (ic_sep - fl)))
# market
sh = 7446; mcap = PRICE * sh
ev = mcap + debt + fl - cash
print("\nmcap (diluted 7,446M) %.0f ; EV (debt+fin leases-cash) %.0f ; EV/FCF TTM %.1f ; EV/FCF after SBC %.1f ; FCF yield %.2f%% ; after SBC %.2f%% ; EV/Sales %.2f" % (mcap, ev, ev / T["fcf"], ev / T["fcf_sbc"], 100 * T["fcf"] / mcap, 100 * T["fcf_sbc"] / mcap, ev / T["rev"]))
print("FY26 FCF yield %.2f%% ; FY26 after SBC %.2f%%" % (100 * fy["FY26"]["fcf"] / mcap, 100 * fy["FY26"]["fcf_sbc"] / mcap))
print("Q1FY27 FCF 18,633 less finance-lease additions 7,400 (call) = %d" % (18633 - 7400))
# off-balance-sheet
leases = 364600; prop = 34600; neo = 70900
print("Off-BS: leases not commenced %d + property commitments (Jun-26) %d = %d -> %.1f%% mcap ; + neocloud 70.9B (agg of counterparty filings; overlap unknown) -> %.1f%%" % (leases, prop, leases + prop, 100 * (leases + prop) / mcap, 100 * (leases + prop + neo) / mcap))
print("OpenAI rev Q1FY27 10.0B = %.1f%% of rev ; FY26 24.1B = %.1f%%" % (100 * 10000 / 92279, 100 * 24100 / 331839))
print("IRS NOPA 28.9B = %.2f%% mcap" % (100 * 28900 / mcap))
print("Share count 'basic' dividend 0.98/qtr -> yield %.2f%%" % (100 * 0.98 * 4 / PRICE))
