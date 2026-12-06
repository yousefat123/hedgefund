"""AMZN financials, 2026-12-06. $M. Sources: FY2025 10-K / annual report (EY opinion 2026-02-05), Q4'25 release,
Q3'26 10-Q (filed 2026-10-30) and Q3'26 release (2026-10-29). Retrieved 2026-12-05/06."""
PRICE = 254.52  # close 2026-12-04 (quiverquant OHLCV; close cross-checked vs stockanalysis)
fy = {
 "FY23": dict(rev=574785, cogs=304739, oi=36852, int=3182, ni=30425, ocf=84946, capex=52729, proc=4596, sbc=24023, dil=10492),
 "FY24": dict(rev=637959, cogs=326288, oi=68593, int=2406, ni=59248, ocf=115877, capex=82999, proc=5341, sbc=22011, dil=10721),
 "FY25": dict(rev=716924, cogs=356414, oi=79975, int=2274, ni=77670, ocf=139514, capex=131819, proc=3499, sbc=19467, dil=10827),
}
for k, v in fy.items():
    v["fcf"] = v["ocf"] - (v["capex"] - v["proc"])
    v["gm"] = 1 - v["cogs"] / v["rev"]; v["om"] = v["oi"] / v["rev"]
    v["fcfm"] = v["fcf"] / v["rev"]; v["sbcp"] = v["sbc"] / v["rev"]; v["fcfps"] = v["fcf"] / v["dil"]
    v["fcf_sbc"] = v["fcf"] - v["sbc"]
    print(k, {a: round(b, 4) if isinstance(b, float) else b for a, b in v.items()})
# 9M and TTM (10-Q): 9M26 / 9M25
m9 = dict(rev=584069, rev25=503538, cogs=277814, cogs25=246455, oi=79389, oi25=54998, ni=113587, ni25=56478,
          ocf=113841, ocf25=85055, capex=175670, capex25=92297, proc=3482, proc25=2446, sbc=15476, sbc25=15070,
          da=59882, da25=46285, int=3805, int25=1595, oth=68359, oth25=14052)
ttm = dict(rev=797455, oi=104366, ni=134779, ocf=168300, netcapex=210657, fcf=-42357)
ttm["cogs"] = fy["FY25"]["cogs"] + m9["cogs"] - m9["cogs25"]
ttm["gm"] = 1 - ttm["cogs"] / ttm["rev"]
ttm["om"] = ttm["oi"] / ttm["rev"]; ttm["fcfm"] = ttm["fcf"] / ttm["rev"]
ttm["sbc"] = fy["FY25"]["sbc"] + m9["sbc"] - m9["sbc25"]; ttm["sbcp"] = ttm["sbc"] / ttm["rev"]
ttm["da"] = 65756 + m9["da"] - m9["da25"]; ttm["int"] = fy["FY25"]["int"] + m9["int"] - m9["int25"]
ttm["oth"] = 15229 + m9["oth"] - m9["oth25"]
ttm["ebitda"] = ttm["oi"] + ttm["da"]
print("\nTTM", {a: round(b, 4) if isinstance(b, float) else b for a, b in ttm.items()})
print("check FCF TTM", ttm["ocf"] - ttm["netcapex"], "| FCF after SBC", ttm["fcf"] - ttm["sbc"])
gm_avg = sum(v["gm"] for v in fy.values()) / 3
print("GM 3-yr avg FY23-25 %.4f ; TTM %.4f ; delta pts %.2f" % (gm_avg, ttm["gm"], 100 * (ttm["gm"] - gm_avg)))
print("Rev CAGR FY23->FY25 (2 intervals) %.4f" % ((fy["FY25"]["rev"] / fy["FY23"]["rev"]) ** .5 - 1))
print("Rev TTM yoy %.4f (797455/691330)" % (797455 / 691330 - 1))
print("FCF/share FY23 %.3f FY25 %.3f CAGR %.4f ; TTM FCF/share %.3f" % (fy["FY23"]["fcfps"], fy["FY25"]["fcfps"], (fy["FY25"]["fcfps"] / fy["FY23"]["fcfps"]) ** .5 - 1, ttm["fcf"] / 10929))
print("Diluted shares CAGR FY23->FY25 %.4f ; Q3'26 vs Q3'25 %.4f" % ((10827 / 10492) ** .5 - 1, 10929 / 10845 - 1))
# Cash conversion
ocf3 = sum(v["ocf"] for v in fy.values()); ni3 = sum(v["ni"] for v in fy.values())
print("3-yr OCF %d NI %d ratio %.3f (V7 floor 0.5)" % (ocf3, ni3, ocf3 / ni3))
# Balance sheet 2026-09-30
cash_ms = 114226; debt = 173125 + 6827; netdebt = debt - cash_ms
print("\nNet debt (debt %d - cash&MS %d) = %d ; /EBITDA TTM %.2fx (EBITDA %d; D&A includes lease-asset amort -> overstated)" % (debt, cash_ms, netdebt, netdebt / ttm["ebitda"], ttm["ebitda"]))
print("Interest coverage TTM %.1fx ; Q3'26 run-rate %.1fx (28076 / 1691)" % (ttm["oi"] / ttm["int"], 28076 / 1691))
# V2 debt maturities: current portion LTD 6,827 (<24m maturities not fully read) vs cash 114,226
# ROIC
T = 0.205  # FY25 effective tax rate = 19087/(79975-2274+15229)
print("FY25 ETR %.4f" % (19087 / (79975 - 2274 + 15229)))
nopat = ttm["oi"] * (1 - T)
ic25 = 411065 + 65648 + 2748 + 87339 - (86810 + 36219)
ic26 = 613601 + 173125 + 6827 + 98824 - cash_ms
inv26 = 298800   # equity, warrant & convertible debt investments (MD&A, 2026-09-30)
inv25 = 14800 + 45800 + 1400  # Anthropic pref + notes FV + other private (16.2B total private - 14.8)  [Dec 2025; marketable-equity excl.]
print("IC FY25 %d ; IC Sep26 %d ; ex-investments: FY25 %d, Sep26 %d" % (ic25, ic26, ic25 - inv25, ic26 - inv26))
roic_adj = nopat / (((ic25 - inv25) + (ic26 - inv26)) / 2); roic_raw = nopat / ((ic25 + ic26) / 2)
print("NOPAT %d ; ROIC ex-investments %.3f ; ROIC raw (investments in IC) %.3f" % (nopat, roic_adj, roic_raw))
# Off-balance-sheet
obs = 164922 + 159640 + 94759; obs2 = obs + 18994
mcap = PRICE * 10811
print("\nOff-BS: leases not commenced + PPE purchase oblig + other unconditional = %d ; +other commitments %d ; mcap(basic 10,811M) %.0f -> %.1f%% / %.1f%%" % (obs, obs2, mcap, 100 * obs / mcap, 100 * obs2 / mcap))
print("RPO 578,000; Anthropic >100,000 and OpenAI >100,000 expansions -> each >= %.1f%% of RPO" % (100 * 100000 / 578000))
# Multiples
dil = 10929; mc_dil = PRICE * dil
print("\nmcap diluted(Q3 wtd) %.0f ; GAAP P/E TTM %.1f ; core EPS (OI-int)*(1-.21)/dil = %.2f -> core P/E %.1f" % (mc_dil, PRICE / 12.37, (ttm["oi"] - ttm["int"]) * .79 / dil, PRICE / ((ttm["oi"] - ttm["int"]) * .79 / dil)))
print("TTM other income %d = %.0f%% of pre-tax-ish ; NI TTM %d" % (ttm["oth"], 100 * ttm["oth"] / (ttm["oi"] - ttm["int"] + ttm["oth"]), ttm["ni"]))
ev = mc_dil + netdebt
print("EV (stakes left in) %.0f ; EV/Sales %.2f ; EV/FCF TTM n/m (FCF<0) ; FY25 EV/FCF %.0f ; FCF yield TTM %.2f%% ; FY25 %.2f%%" % (ev, ev / ttm["rev"], ev / fy["FY25"]["fcf"], 100 * ttm["fcf"] / mc_dil, 100 * fy["FY25"]["fcf"] / mc_dil))
# 9M cash-capex split and guidance
print("Capex guide ~$220B ; 9M gross cash capex 172.2B -> implied Q4 %.1fB" % (220 - 172.2))
print("Q4 guide: sales 240-247B; FY26E sales = %.1f-%.1fB mid %.1f ; aggregator consensus FY26 rev 829.23B" % ((584069 + 240000) / 1e3, (584069 + 247000) / 1e3, (584069 + 243500) / 1e3))
print("9M stats: other income 68,359 of pre-tax 147,560 = %.0f%% ; discrete tax 15.2B" % (100 * 68359 / 147560))
