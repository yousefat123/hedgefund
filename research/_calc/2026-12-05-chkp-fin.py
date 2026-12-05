"""CHKP financials, run 2026-12-05. All inputs in $M unless noted. Sources: 20-F FY2025 (SEC, filed 2026-03-31),
20-F FY2024 (FY2022-23), 6-K Q4'25 (2026-02-12), 6-Ks Q1/Q2/Q3 2026 (press-release PDFs), price = QuiverQuant history (Nasdaq close 2026-12-04, retrieved 2026-12-05)."""
import statistics as st

# ---- Fiscal years (20-F) ----
FY = {  # rev, cogs, opinc, ni, cfo, capex, sbc, dil_sh(M weighted), buyback
 2022: dict(rev=2329.9, cogs=None, op=884.3, ni=796.9, cfo=1098.5, capex=22.1, sbc=131.4, sh=126.338989, bb=1299.9),
 2023: dict(rev=2414.7, cogs=282.6, op=899.1, ni=840.3, cfo=1037.9, capex=18.6, sbc=145.3, sh=118.347749, bb=1287.6),
 2024: dict(rev=2565.0, cogs=319.3, op=876.0, ni=845.7, cfo=1052.4, capex=24.2, sbc=149.7, sh=113.406896, bb=1299.9),
 2025: dict(rev=2725.4, cogs=361.8, op=831.1, ni=1056.9, cfo=1199.4, capex=26.6, sbc=205.6, sh=109.913789, bb=1400.0),
}
EQ = {2022: 2929.3, 2023: 2821.0, 2024: 2789.4, 2025: 2882.1}   # total shareholders' equity
DEBT = {2022: 0, 2023: 0, 2024: 0, 2025: 1972.1}                 # convertible notes, net carrying
FIN_INC = {2023: 76.5, 2024: 96.1, 2025: 114.0}
# ---- Quarters (6-K press releases; Q4'25 from 6-K 2026-02-12) ----
Q = {  # rev, cogs, op, cfo, capex, sbc
 "Q4'25": dict(rev=744.9, cogs=98.0, op=232.9, cfo=None, capex=None, sbc=None),
 "Q1'26": dict(rev=668.4, cogs=97.7, op=185.1, cfo=445.3, capex=9.4, sbc=59.8, ni=191.6, sh=106.1),
 "Q2'26": dict(rev=673.6, cogs=99.5, op=185.1, cfo=169.6, capex=7.1, sbc=55.9, ni=193.8, sh=103.5),
 "Q3'26": dict(rev=669.8, cogs=98.1, op=177.2, cfo=264.3, capex=6.4, sbc=54.8, ni=185.2, sh=101.9),
}
# 9M'26 and 9M'25 (Q3'26 6-K)
M9 = dict(rev=2011.8, cogs=295.3, op=547.4, cfo=881.0, capex=22.9, cap_sw=3.6, sbc=170.5, ni=570.6, fin=123.8)
M9_25 = dict(rev=1980.5, cogs=263.8, op=598.2, cfo=923.8, capex=19.4, sbc=149.2, fin=84.5)
Q4_25 = dict(rev=744.9, cogs=98.0, op=232.9)
Q4_24 = dict(rev=703.7)

# ---- TTM (Q4'25 + 9M'26) ----
ttm_rev = Q4_25["rev"] + M9["rev"]
ttm_rev_prior = Q4_24["rev"] + M9_25["rev"]
ttm_cogs = Q4_25["cogs"] + M9["cogs"]
ttm_op = Q4_25["op"] + M9["op"]
# Q4'25 CFO: 6-K says 310.4 (FY 1,234.2); 20-F says FY 1,199.4 -> Q4 implied 1199.4-923.8 = 275.6. Use the lower (20-F) as primary.
q4_cfo_6k, q4_cfo_20f = 310.4, FY[2025]["cfo"] - M9_25["cfo"]
q4_capex = FY[2025]["capex"] - M9_25["capex"]
q4_sbc = FY[2025]["sbc"] - M9_25["sbc"]
q4_fin = FIN_INC[2025] - M9_25["fin"]
ttm_cfo = M9["cfo"] + q4_cfo_20f
ttm_cfo_6k = M9["cfo"] + q4_cfo_6k
ttm_capex = M9["capex"] + q4_capex
ttm_fcf = ttm_cfo - ttm_capex
ttm_fcf_6k = ttm_cfo_6k - ttm_capex
ttm_sbc = M9["sbc"] + q4_sbc
ttm_fin = M9["fin"] + q4_fin
TAX = 0.15  # NOPAT / after-tax-interest convention; 9M'26 effective rate = 100.6/671.2
print("Q4'25 CFO: 6-K %.1f vs 20-F-implied %.1f (gap %.1f); Q4 capex %.1f, SBC %.1f, fin inc %.1f" % (q4_cfo_6k, q4_cfo_20f, q4_cfo_6k - q4_cfo_20f, q4_capex, q4_sbc, q4_fin))
print("9M'26 eff tax rate %.1f%%" % (100 * 100.6 / 671.2))
print("\nTTM (Q4'25+9M'26): rev %.1f (prior TTM %.1f, YoY %.2f%%)" % (ttm_rev, ttm_rev_prior, 100 * (ttm_rev / ttm_rev_prior - 1)))
print("TTM GAAP op inc %.1f = %.2f%% margin; ex-$80M Israeli R&D grant (9M'26) %.2f%%" % (ttm_op, 100 * ttm_op / ttm_rev, 100 * (ttm_op - 80) / ttm_rev))
print("TTM gross margin %.2f%%" % (100 * (1 - ttm_cogs / ttm_rev)))
print("TTM CFO %.1f (20-F basis) / %.1f (6-K basis); capex %.1f; FCF %.1f (%.1f%%) / %.1f (%.1f%%)" % (
    ttm_cfo, ttm_cfo_6k, ttm_capex, ttm_fcf, 100 * ttm_fcf / ttm_rev, ttm_fcf_6k, 100 * ttm_fcf_6k / ttm_rev))
print("TTM SBC %.1f = %.2f%% of rev; FCF less SBC %.1f (%.1f%% margin)" % (ttm_sbc, 100 * ttm_sbc / ttm_rev, ttm_fcf - ttm_sbc, 100 * (ttm_fcf - ttm_sbc) / ttm_rev))
print("TTM financial income %.1f; after-tax %.1f ; unlevered FCF (FCF - AT interest) %.1f (%.1f%%)" % (ttm_fin, ttm_fin * (1 - TAX), ttm_fcf - ttm_fin * (1 - TAX), 100 * (ttm_fcf - ttm_fin * (1 - TAX)) / ttm_rev))

# ---- fiscal years table ----
print("\nFY table")
for y in (2022, 2023, 2024, 2025):
    d = FY[y]
    gm = None if d["cogs"] is None else 100 * (1 - d["cogs"] / d["rev"])
    fcf = d["cfo"] - d["capex"]
    gr = None if y == 2022 else 100 * (d["rev"] / FY[y - 1]["rev"] - 1)
    print("FY%d rev %.1f gr %s GM %s opm %.1f%% FCF %.1f (%.1f%%) FCF/sh %.2f SBC %.1f (%.1f%%) NI %.1f OCF/NI %.2f" % (
        y, d["rev"], "n/a" if gr is None else "%.1f%%" % gr, "n/a" if gm is None else "%.2f%%" % gm, 100 * d["op"] / d["rev"],
        fcf, 100 * fcf / d["rev"], fcf / d["sh"], d["sbc"], 100 * d["sbc"] / d["rev"], d["ni"], d["cfo"] / d["ni"]))
# quarters
print("\nQuarters")
for k, d in Q.items():
    gm = 100 * (1 - d["cogs"] / d["rev"]); 
    fcf = None if d["cfo"] is None else d["cfo"] - d["capex"]
    print("%s rev %.1f opm %.1f%% GM %.1f%% FCF %s SBC%% %s" % (k, d["rev"], 100 * d["op"] / d["rev"], gm,
          "n/a(see note)" if fcf is None else "%.1f (%.1f%%)" % (fcf, 100 * fcf / d["rev"]), "n/a" if d["sbc"] is None else "%.1f%%" % (100 * d["sbc"] / d["rev"])))
print("Q YoY: Q1 +%.1f%% (637.8) Q2 +%.1f%% (665.2) Q3 %.1f%% (677.5) ; Q4'25 +%.1f%%" % (100 * (668.4 / 637.8 - 1), 100 * (673.6 / 665.2 - 1), 100 * (669.8 / 677.5 - 1), 100 * (744.9 / 703.7 - 1)))
print("Q4'26 guide 720-770: midpoint %.1f vs Q4'25 744.9 = %.1f%%" % (745, 100 * (745 / 744.9 - 1)))
fy26_g = (2732 + 2782) / 2
print("FY26 guide midpoint %.0f = %.2f%% growth vs FY25" % (fy26_g, 100 * (fy26_g / 2725.4 - 1)))

# ---- growth ----
rev_cagr = (FY[2025]["rev"] / FY[2022]["rev"]) ** (1 / 3) - 1
f22 = (FY[2022]["cfo"] - FY[2022]["capex"]) / FY[2022]["sh"]
f25 = (FY[2025]["cfo"] - FY[2025]["capex"]) / FY[2025]["sh"]
fcfps_cagr = (f25 / f22) ** (1 / 3) - 1
sh_cagr = (FY[2025]["sh"] / FY[2022]["sh"]) ** (1 / 3) - 1
print("\nRev CAGR FY22-25 %.2f%% ; FCF/share CAGR FY22-25 %.2f%% (FCF/sh %.2f -> %.2f) ; diluted wtd share CAGR %.2f%%" % (100 * rev_cagr, 100 * fcfps_cagr, f22, f25, 100 * sh_cagr))
print("FCF (company-defined, 9M26) 854.5 ; guide FY26 adj FCF 1,136-1,166")
print("Year-end shares outstanding: 2023 112.906, 2024 108.369, 2025 105.596 ; Q3'26 diluted wtd 101.9")

# ---- ROIC (NOPAT / (equity + debt), cash NOT netted; net-of-cash capital is negative/near zero) ----
print("\nROIC (15%% tax convention), capital = equity + convert (gross)")
cap_ttm = 2638.1 + 1976.3
roic = {}
for y in (2022, 2023, 2024, 2025):
    c = EQ[y] + DEBT[y]
    roic[y] = FY[y]["op"] * (1 - TAX) / c
    print("FY%d NOPAT %.1f / capital %.1f = %.1f%%" % (y, FY[y]["op"] * (1 - TAX), c, 100 * roic[y]))
roic_ttm = ttm_op * (1 - TAX) / cap_ttm
print("TTM NOPAT %.1f / capital %.1f = %.1f%%  (trend vs FY2023: %+.1f pts)" % (ttm_op * (1 - TAX), cap_ttm, 100 * roic_ttm, 100 * (roic_ttm - roic[2023])))
# alt: exclude convert-funded cash (capital = equity only)
roic_alt = ttm_op * (1 - TAX) / 2638.1
print("ALT (equity only, i.e. ex-convert proceeds): TTM %.1f%% ; FY2023 %.1f%% -> trend %+.1f pts" % (100 * roic_alt, 100 * roic[2023], 100 * (roic_alt - roic[2023])))
nc_cap = 2638.1 + 1976.3 - 4122.9
print("Net-of-cash invested capital (Q3'26) = %.1f -> ROIC undefined/unbounded" % nc_cap)

# ---- OCF/NI 3-yr cumulative ----
cfo3 = sum(FY[y]["cfo"] for y in (2023, 2024, 2025)); ni3 = sum(FY[y]["ni"] for y in (2023, 2024, 2025))
print("\n3-yr cum CFO %.1f / NI %.1f = %.3f ; with 6-K FY25 CFO 1234.2: %.3f ; rolling TTM-ish (FY24+FY25+TTM): n/a" % (cfo3, ni3, cfo3 / ni3, (cfo3 - 1199.4 + 1234.2) / ni3))
# ---- Mcap / EV / multiples ----
PRICE, SH = 181.75, 101.9
mcap = PRICE * SH
net_cash = 4122.9 - 2000.0   # cash+securities+ST deposits less convert PRINCIPAL
ev = mcap - net_cash
print("\nPrice %.2f (close 2026-12-04) x diluted wtd Q3'26 %.1fM = mcap %.0f ; net cash (principal basis) %.1f ; EV %.0f" % (PRICE, SH, mcap, net_cash, ev))
for lab, f in (("20-F basis", ttm_fcf), ("6-K basis", ttm_fcf_6k)):
    print("FCF yield (%s) %.2f%% ; EV/FCF %.1fx" % (lab, 100 * f / mcap, ev / f))
unl = ttm_fcf - ttm_fin * (1 - TAX)
print("EV / unlevered FCF %.1fx ; unlevered yield on EV %.2f%% ; (FCF-SBC)/mcap %.2f%%" % (ev / unl, 100 * unl / ev, 100 * (ttm_fcf - ttm_sbc) / mcap))
print("EV/Sales TTM %.2fx ; P/E GAAP TTM (NI TTM %.1f incl FY25 tax benefit) ; Fwd P/E on FY26 guide mid 10.31 = %.1fx ; on FY27 cons 11.28 (stockanalysis Oct-26, stale) = %.1fx" % (
    ev / ttm_rev, FY[2025]["ni"] - 752.4 + 570.6, PRICE / 10.31, PRICE / 11.28))
print("Non-GAAP op margin Q3 37.4%; SBC-burdened FCF yield above")
# price sensitivity
for p in (162.77, 168.57, 176.28, 181.75):
    m = p * SH
    print("price %.2f: mcap %.0f EV %.0f EV/unlevFCF %.1fx FCF yld %.2f%%" % (p, m, m - net_cash, (m - net_cash) / unl, 100 * ttm_fcf / m))

# ---- ADDV (QuiverQuant OHLCV, Nov 2 - Dec 4 2026) ----
rows = [(181.75,2387553),(176.28,2267489),(162.77,1282716),(165.22,1195455),(169.06,1590114),(168.57,868859),(159.34,1841946),(159.25,1293314),(154.88,1411104),(155.50,1492423),(154.03,2022502),(148.39,1531978),(147.74,898608),(147.18,732082),(147.49,948383),(146.58,768725),(144.57,740446),(143.96,1126451),(144.17,1116195),(148.18,1589414),(147.41,1624785),(142.28,1765947),(141.50,2786211)]
dv = [p * v / 1e6 for p, v in rows]
print("\nADDV (23 sessions): mean $%.0fM, median $%.0fM, min $%.0fM  (gate core >= $50M)" % (st.mean(dv), st.median(dv), min(dv)))
print("Dec 4 gain %.1f%%, Dec 3 gain %.1f%%, 2-day %.1f%%; vs Nov 27 close 168.57: %+.1f%%" % (100 * (181.75 / 176.28 - 1), 100 * (176.28 / 162.77 - 1), 100 * (181.75 / 162.77 - 1), 100 * (181.75 / 168.57 - 1)))
print("Post-earnings: Oct 30 close unknown; Nov 2 close 141.50 -> Dec 4 181.75 = %+.1f%%" % (100 * (181.75 / 141.5 - 1)))
print("Convert: $2.0B 0%% due 2030-12-15, conv px 243.65 (%.0f%% above price), cap 334.43" % (100 * (243.65 / PRICE - 1)))
print("Buyback avg px Q3'26 $132 (mgmt); 2025 avg $207 (20-F, 6.85M sh $1.4B)")
