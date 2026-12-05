"""CRM financials. All inputs from filings / earnings releases (see research/2026-12-05-crm.md Sources).
$M unless noted. Fiscal year ends Jan 31."""

# ---- Fiscal years (FY23..FY26) ----
fy = {
    "FY23": dict(rev=31352, gp=None, oi=1030, ni=208, ocf=7111, capex=798, sbc=3279, dil=997),
    "FY24": dict(rev=34857, gp=26316, oi=5011, ni=4136, ocf=10234, capex=736, sbc=2787, dil=984),
    "FY25": dict(rev=37895, gp=29252, oi=7205, ni=6197, ocf=13092, capex=658, sbc=3183, dil=974),
    "FY26": dict(rev=41525, gp=32255, oi=8331, ni=7457, ocf=14996, capex=594, sbc=3509, dil=956),
}
for k, v in fy.items():
    v["fcf"] = v["ocf"] - v["capex"]
    v["fcf_m"] = v["fcf"] / v["rev"]
    v["gm"] = v["gp"] / v["rev"] if v["gp"] else None
    v["om"] = v["oi"] / v["rev"]
    v["sbc_pct"] = v["sbc"] / v["rev"]
    v["fcf_ps"] = v["fcf"] / v["dil"]
    v["fcf_sbc"] = v["fcf"] - v["sbc"]
print("FISCAL YEARS")
for k, v in fy.items():
    print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items()})

# ---- Quarters ----
# Q4 FY26 (Feb-25-2026 release); Q1 FY27 = 6M - Q2; Q2 FY27 (Aug release); Q3 FY27 (Dec-2-2026 8-K); 9M FY27 (Dec-2 8-K)
q = {
    "Q4 FY26 (Nov25-Jan26)": dict(rev=11201, gp=8693, oi=1869, ni=1943, ocf=5464, capex=141, sbc=1083),
    "Q1 FY27 (Feb-Apr26)": dict(rev=22478 - 11345, gp=17259 - 8696, oi=4678 - 2331, ni=5633 - 3526, ocf=7970 - 1269, capex=316 - 171, sbc=1763 - 906),
    "Q2 FY27 (May-Jul26)": dict(rev=11345, gp=8696, oi=2331, ni=3526, ocf=1269, capex=171, sbc=906),
    "Q3 FY27 (Aug-Oct26)": dict(rev=11630, gp=9049, oi=2657, ni=2034, ocf=1634, capex=168, sbc=990),
}
# prior-year quarters for YoY
q_py = {"Q4 FY26": 11201, "Q4 FY25": 9993, "Q1 FY26": 20065 - 10236, "Q2 FY26": 10236, "Q3 FY26": 10259}
print("\nQUARTERS")
for k, v in q.items():
    v["fcf"] = v["ocf"] - v["capex"]
    print(k, "rev", v["rev"], "GM %.1f%%" % (100 * v["gp"] / v["rev"]), "OM %.1f%%" % (100 * v["oi"] / v["rev"]),
          "FCF", v["fcf"], "FCFm %.1f%%" % (100 * v["fcf"] / v["rev"]), "SBC%% %.1f" % (100 * v["sbc"] / v["rev"]))
yoy = {
    "Q4 FY26": 11201 / 9993 - 1,
    "Q1 FY27": q["Q1 FY27 (Feb-Apr26)"]["rev"] / (20065 - 10236) - 1,
    "Q2 FY27": 11345 / 10236 - 1,
    "Q3 FY27": 11630 / 10259 - 1,
}
print("YoY rev", {k: round(100 * v, 1) for k, v in yoy.items()})

# ---- TTM (Q4 FY26 + 9M FY27) ----
ttm = dict(
    rev=11201 + 34108, gp=8693 + 26308, oi=1869 + 7335, ni=1943 + 7667,
    ocf=5464 + 9604, capex=141 + 484, sbc=1083 + 2753, da=1120 + 2876,
)
ttm["fcf"] = ttm["ocf"] - ttm["capex"]
# prior TTM (Q4 FY25 + 9M FY26)
ttm_py_rev = 9993 + 30324
ttm["rev_yoy"] = ttm["rev"] / ttm_py_rev - 1
print("\nTTM", ttm, "prior TTM rev", ttm_py_rev)
print("TTM GM %.2f%% OM %.2f%% FCF m %.2f%% SBC%% %.2f%% FCF-SBC %d (%.1f%% margin)" % (
    100 * ttm["gp"] / ttm["rev"], 100 * ttm["oi"] / ttm["rev"], 100 * ttm["fcf"] / ttm["rev"],
    100 * ttm["sbc"] / ttm["rev"], ttm["fcf"] - ttm["sbc"], 100 * (ttm["fcf"] - ttm["sbc"]) / ttm["rev"]))
# organic: Informatica contributed 470 in Q3; FY27 guide says slightly above 3 pts of growth (management). Not strictly TTM-organic -> shown only as guidance.

# ---- Gross margin vs 3yr avg ----
gm3 = sum(fy[k]["gm"] for k in ("FY24", "FY25", "FY26")) / 3
gm_ttm = ttm["gp"] / ttm["rev"]
print("\nGM 3yr avg (FY24-26) %.2f%%, TTM %.2f%%, diff %.2f pts" % (100 * gm3, 100 * gm_ttm, 100 * (gm_ttm - gm3)))

# ---- Growth ----
cagr_rev = (fy["FY26"]["rev"] / fy["FY23"]["rev"]) ** (1 / 3) - 1
cagr_fcf = (fy["FY26"]["fcf"] / fy["FY23"]["fcf"]) ** (1 / 3) - 1
cagr_fcfps = (fy["FY26"]["fcf_ps"] / fy["FY23"]["fcf_ps"]) ** (1 / 3) - 1
cagr_fcfsbc = (fy["FY26"]["fcf_sbc"] / fy["FY23"]["fcf_sbc"]) ** (1 / 3) - 1 if fy["FY23"]["fcf_sbc"] > 0 else None
print("Rev CAGR FY23-26 %.2f%%, FCF CAGR %.2f%%, FCF/share CAGR %.2f%%, FCF-after-SBC CAGR %s" % (
    100 * cagr_rev, 100 * cagr_fcf, 100 * cagr_fcfps, None if cagr_fcfsbc is None else round(100 * cagr_fcfsbc, 2)))
print("FY23 FCF-SBC", fy["FY23"]["fcf_sbc"], "FY26 FCF-SBC", fy["FY26"]["fcf_sbc"])
print("TTM rev YoY %.2f%%" % (100 * ttm["rev_yoy"]))

# ---- Share count ----
sh = (fy["FY26"]["dil"] / fy["FY23"]["dil"]) ** (1 / 3) - 1
print("Diluted share CAGR FY23->FY26 %.2f%%/yr" % (100 * sh))
print("Diluted 997 (FY23) -> 823 (Q3 FY27 reported) over 3.75y: %.2f%%/yr" % (100 * ((823 / 997) ** (1 / 3.75) - 1)))

# ---- Balance sheet (Oct 31 2026, 8-K / 10-Q) ----
cash, sec, debt_carry, debt_prin = 6624, 702, 39295, 39500
net_debt = debt_carry - (cash + sec)
ebitda = ttm["oi"] + ttm["da"]
print("\nNet debt (carrying) %d ; principal-based %d ; EBITDA (GAAP OI + D&A) %d ; ND/EBITDA %.2fx ; principal-based %.2fx" % (
    net_debt, debt_prin - (cash + sec), ebitda, net_debt / ebitda, (debt_prin - (cash + sec)) / ebitda))
# interest: 9M FY27 1257; Q4 FY26 = FY26 324 - 9M FY26 202 = 122 (derived from two filings)
q4fy26_int = 324 - 202
ttm_int = 1257 + q4fy26_int
print("Q4 FY26 interest (derived) %d ; TTM interest %d ; coverage TTM %.2fx ; Q3 run-rate coverage %.2fx" % (
    q4fy26_int, ttm_int, ttm["oi"] / ttm_int, 2657 / 467))
runrate_int = 467 * 4
print("Run-rate interest %d ; incremental vs TTM %d ; after-tax @21%% %d" % (runrate_int, runrate_int - ttm_int, (runrate_int - ttm_int) * 0.79))

# OCF / NI cumulative FY24-26
ocf3 = sum(fy[k]["ocf"] for k in ("FY24", "FY25", "FY26"))
ni3 = sum(fy[k]["ni"] for k in ("FY24", "FY25", "FY26"))
print("OCF/NI 3yr cum: %.2f (OCF %d / NI %d)" % (ocf3 / ni3, ocf3, ni3), " | V7 threshold 0.50")

# ---- ROIC (NOPAT / invested capital; invested capital = equity + debt - cash - securities). Notional tax 23% (FY27 GAAP tax-rate guide) ----
t = 0.23
ic = {
    "Jan24": 59646 + 9426 - (8472 + 5722),
    "Jan25": 61173 + 8433 - (8848 + 5184),
    "Jan26": 59142 + 14439 - (7327 + 2238),
    "Oct26": 40963 + 39295 - (6624 + 702),
}
strat = {"Jan26": 7591, "Oct26": 12226}
print("\nInvested capital", ic)
nopat = {"FY24": 5011 * (1 - t), "FY25": 7205 * (1 - t), "FY26": 8331 * (1 - t), "TTM": ttm["oi"] * (1 - t)}
print("ROIC FY24 (end IC) %.1f%% FY25 %.1f%% FY26 %.1f%% TTM(end IC) %.1f%%" % (
    100 * nopat["FY24"] / ic["Jan24"], 100 * nopat["FY25"] / ic["Jan25"], 100 * nopat["FY26"] / ic["Jan26"], 100 * nopat["TTM"] / ic["Oct26"]))
avg_ic = (ic["Jan26"] + ic["Oct26"]) / 2
print("ROIC TTM (avg IC Jan26/Oct26) %.1f%%" % (100 * nopat["TTM"] / avg_ic))
ic_ex = {k: ic[k] - strat[k] for k in strat}
print("ROIC TTM ex-strategic investments (avg) %.1f%%" % (100 * nopat["TTM"] / ((ic_ex["Jan26"] + ic_ex["Oct26"]) / 2)))

# ---- Market data & EV ----
price = 182.88  # 2026-12-03 close (Yahoo Finance article 2026-12-04); 2026-12-04 close UNVERIFIED
sh_dil = 807     # Q4 FY27 diluted share guidance (management); cover page 796M basic at 2026-11-27 (10-Q)
sh_basic = 796
for label, s in (("diluted 807 (guide)", 807), ("basic 796 (10-Q cover)", 796), ("diluted 823 (Q3 avg, stale)", 823)):
    mc = price * s
    ev = mc + net_debt
    print("\n%s: mkt cap %.0f ; EV %.0f ; EV/FCF %.1fx ; FCF yield %.2f%% ; (FCF-SBC) yield %.2f%% ; EV/Sales %.2fx ; EV/EBITDA %.1fx" % (
        label, mc, ev, ev / ttm["fcf"], 100 * ttm["fcf"] / mc, 100 * (ttm["fcf"] - ttm["sbc"]) / mc, ev / ttm["rev"], ev / ebitda))
mc = price * sh_dil
print("Off-BS infra commitments (FY26 10-K) 16.7B / mkt cap = %.1f%% ; incl leases 3.6B = %.1f%%" % (100 * 16700 / mc, 100 * 20300 / mc))
anth = 0.42 * 12226
print("Anthropic carrying value (derived 42%% x 12,226) = %.0f ; per share %.2f ; %% of mkt cap %.1f%%" % (anth, anth / sh_dil, 100 * anth / mc))
print("All strategic investments 12,226 per share %.2f ; %% mkt cap %.1f%%" % (12226 / sh_dil, 100 * 12226 / mc))

# P/E views
print("\nNon-GAAP Q4 EPS guide mid 3.40 x4 = %.2f -> P/E %.1fx ; GAAP Q4 guide mid 1.43 x4 = %.2f -> P/E %.1fx" % (
    3.40 * 4, price / (3.40 * 4), 1.43 * 4, price / (1.43 * 4)))
print("FY27 non-GAAP EPS guide 17.32 (incl strategic gains) -> %.1fx ; FY27 GAAP EPS guide 10.64 -> %.1fx" % (price / 17.32, price / 10.64))
print("Gains on strategic inv (pre-tax) 9M FY27 3653 ; TTM = 3653+811 = %d" % (3653 + 811))
# Q4-annualised ex-gain core: 5.72 GAAP

# Screen price vs verified
print("\nScreen price 198.21 (2026-11-27) vs verified 182.88: %.1f%%" % (100 * (182.88 / 198.21 - 1)))
print("Dec 2 close 192.37 -> Dec 3 182.88: %.2f%%" % (100 * (182.88 / 192.37 - 1)))

# Debt maturities next 24m (to Dec 2028): Mar28 3500 + Apr28 1500 + Jul28 1000 ; schedule FY2029 = 6,000
mat24 = 3500 + 1500 + 1000
print("\nMaturities within 24m = %d ; cash+sec %d ; 2yr FCF (TTM x2) %d ; cash+2yrFCF %d" % (mat24, cash + sec, 2 * ttm["fcf"], cash + sec + 2 * ttm["fcf"]))

# weighted avg coupon
notes = [(3500, 4.50), (1500, 3.70), (1000, 1.50), (4250, 4.65), (6000, 4.37), (1500, 1.95), (3750, 4.90), (2750, 5.20),
         (4500, 5.55), (1250, 2.70), (1500, 6.40), (2000, 2.90), (3750, 6.55), (1250, 3.05), (1000, 6.70)]
tot = sum(a for a, _ in notes)
wac = sum(a * r for a, r in notes) / tot
print("Principal sum %d ; weighted avg coupon %.2f%% ; implied annual coupon interest %d" % (tot, wac, tot * wac / 100))
