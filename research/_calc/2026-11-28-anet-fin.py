"""ANET financial table + ratios. Inputs are filed figures ($M) from 8-K ex99.1 / 10-Q / 10-K, retrieved 2026-11-28.
FY2022 diluted shares are the pre-split figure x4 (4-for-1 split Dec 2024); check: FY2023 317.135 x4 = 1268.54 vs restated 1268.538.
"""
FY = {
    "2022": dict(rev=4381.310, gp=2675.696, oi=1527.106, ni=1352.446, ocf=492.813, capex=44.644, sbc=230.934, sh=316.459 * 4, eq=4885.820),
    "2023": dict(rev=5860.168, gp=3630.281, oi=2257.249, ni=2087.321, ocf=2034.014, capex=34.434, sbc=296.756, sh=1268.538, eq=7219.059, tax=334.705, pbt=2422.026),
    "2024": dict(rev=7003.146, gp=4491.303, oi=2944.616, ni=2852.054, ocf=3708.235, capex=32.032, sbc=355.364, sh=1281.077, eq=9994.807, tax=412.980, pbt=3265.034),
    "2025": dict(rev=9005.7, gp=5768.7, oi=3856.1, ni=3511.4, ocf=4371.9, capex=119.5, sbc=439.2, sh=1275.7, eq=12370.5, tax=738.3, pbt=4249.7),
}
for y, d in FY.items():
    d["fcf"] = d["ocf"] - d["capex"]
    print(y, "GM %.1f OM %.1f FCFm %.1f FCF/sh %.3f fcf %.1f" % (100 * d["gp"] / d["rev"], 100 * d["oi"] / d["rev"], 100 * d["fcf"] / d["rev"], d["fcf"] / d["sh"], d["fcf"]))

Q = {
    "Q4_25": dict(rev=2487.8, gp=1563.8, oi=1032.9, ni=955.8, ocf=4371.9 - 3110.0, capex=119.5 - 82.5, sbc=133.1, pyrev=1930.4),
    "Q1_26": dict(rev=2311.3 + 397.7, gp=1676.8, oi=1157.8, ni=1022.9, ocf=1693.5, capex=54.5, sbc=120.9, pyrev=1692.5 + 312.3),
    "Q2_26": dict(rev=3035.7, gp=1910.3, oi=1378.0, ni=1212.9, ocf=2776.5 - 1693.5, capex=84.2 - 54.5, sbc=241.3 - 120.9, pyrev=2204.8),
    "Q3_26": dict(rev=3657.6, gp=2325.7, oi=1642.4, ni=1560.4, ocf=3977.4 - 2776.5, capex=184.9 - 84.2, sbc=138.1, pyrev=2308.3),
}
for k, q in Q.items():
    q["fcf"] = q["ocf"] - q["capex"]
    print(k, "rev %.1f g %.1f%% GM %.1f OM %.1f NI %.1f ocf %.1f capex %.1f fcf %.1f fcfm %.1f sbc%% %.1f" % (
        q["rev"], 100 * (q["rev"] / q["pyrev"] - 1), 100 * q["gp"] / q["rev"], 100 * q["oi"] / q["rev"], q["ni"], q["ocf"], q["capex"], q["fcf"], 100 * q["fcf"] / q["rev"], 100 * q["sbc"] / q["rev"]))
m9 = ["Q1_26", "Q2_26", "Q3_26"]
print("9M check rev", sum(Q[k]["rev"] for k in m9), "vs 9402.3; oi", sum(Q[k]["oi"] for k in m9), "vs 4178.2; ni", sum(Q[k]["ni"] for k in m9), "vs 3796.2; sbc", sum(Q[k]["sbc"] for k in m9), "vs 379.4")
ttm = {k: sum(Q[q][k] for q in Q) for k in ["rev", "gp", "oi", "ni", "ocf", "capex", "sbc", "fcf"]}
print("TTM", {k: round(v, 1) for k, v in ttm.items()})
ttm_prior = 1930.4 + 6517.9
print("TTM rev yoy %.1f%% (prior TTM %.1f)" % (100 * (ttm["rev"] / ttm_prior - 1), ttm_prior))
print("TTM GM %.2f OM %.2f FCFm %.2f NIm %.2f SBC%% %.2f" % (100 * ttm["gp"] / ttm["rev"], 100 * ttm["oi"] / ttm["rev"], 100 * ttm["fcf"] / ttm["rev"], 100 * ttm["ni"] / ttm["rev"], 100 * ttm["sbc"] / ttm["rev"]))
avg_gm = sum(FY[y]["gp"] / FY[y]["rev"] for y in ["2023", "2024", "2025"]) / 3
print("GM 3yr avg FY23-25 %.2f ; TTM minus avg %.2f pts" % (100 * avg_gm, 100 * (ttm["gp"] / ttm["rev"] - avg_gm)))


def cagr(a, b, n):
    return (b / a) ** (1 / n) - 1


print("rev CAGR FY22-25 %.1f%%  FY23-25 %.1f%%" % (100 * cagr(4381.310, 9005.7, 3), 100 * cagr(5860.168, 9005.7, 2)))
f22 = FY["2022"]["fcf"] / FY["2022"]["sh"]
f23 = FY["2023"]["fcf"] / FY["2023"]["sh"]
f25 = FY["2025"]["fcf"] / FY["2025"]["sh"]
print("FCF/sh CAGR FY22-25 %.1f%% (base %.3f) ; FY23-25 %.1f%%" % (100 * cagr(f22, f25, 3), f22, 100 * cagr(f23, f25, 2)))
print("FCF CAGR FY22-25 %.1f%%  FY23-25 %.1f%%" % (100 * cagr(FY["2022"]["fcf"], FY["2025"]["fcf"], 3), 100 * cagr(FY["2023"]["fcf"], FY["2025"]["fcf"], 2)))
print("sh CAGR FY22-25 %.2f%%  FY23-25 %.2f%%" % (100 * cagr(FY["2022"]["sh"], FY["2025"]["sh"], 3), 100 * cagr(FY["2023"]["sh"], FY["2025"]["sh"], 2)))
print("Q3 diluted YoY %.2f%%" % (100 * (1278.2 / 1276.6 - 1)))
o = sum(FY[y]["ocf"] for y in ["2023", "2024", "2025"])
n = sum(FY[y]["ni"] for y in ["2023", "2024", "2025"])
print("OCF/NI FY23-25", o, n, o / n)
print("OCF/NI TTM", ttm["ocf"] / ttm["ni"])
ttm_tax = (738.3 + 895.0 - 556.7) / (4249.7 + 4691.2 - 3112.3)
print("TTM eff tax %.1f%%" % (100 * ttm_tax))
eqnow = 16446.7
nopat = ttm["oi"] * (1 - ttm_tax)
print("NOPAT TTM", nopat, "ROIC eq+debt %.1f%%" % (100 * nopat / eqnow))
for y in ["2023", "2024", "2025"]:
    d = FY[y]
    t = d["tax"] / d["pbt"]
    print(y, "ROIC %.1f%% tax %.1f%%" % (100 * d["oi"] * (1 - t) / d["eq"], 100 * t))
cash = 2288.1 + 12070.9
print("cash+MS", cash, "IC net of cash", eqnow - cash, "ROIC net-of-cash IC %.0f%%" % (100 * nopat / (eqnow - cash)))
print("OM FY22-25", [round(100 * FY[y]["oi"] / FY[y]["rev"], 1) for y in FY], "avg %.1f" % (100 * sum(FY[y]["oi"] / FY[y]["rev"] for y in FY) / 4))
fm = [FY[y]["fcf"] / FY[y]["rev"] for y in FY]
print("FCFm FY22-25", [round(100 * x, 1) for x in fm], "avg %.1f" % (100 * sum(fm) / 4))
px = 174.73
dil = 1278.2
basic = 1263.402335
mc = px * dil
ev = mc - cash
print("mktcap dil %.0f basic %.0f EV %.0f" % (mc, px * basic, ev))
print("EV/Sales TTM %.1f EV/FCF TTM %.1f EV/FCF FY25 %.1f FCF yld TTM %.2f%% FY25 %.2f%%" % (ev / ttm["rev"], ev / ttm["fcf"], ev / FY["2025"]["fcf"], 100 * ttm["fcf"] / mc, 100 * FY["2025"]["fcf"] / mc))
eps_ttm = 2.75 + 2.98 - 2.00
print("TTM GAAP EPS", eps_ttm, "P/E %.1f" % (px / eps_ttm))
print("Q3 EPS ex strategic gain (134.5 pre-tax, 18.5%% tax) %.3f vs 1.22" % ((1560.4 - 134.5 * (1 - 0.185)) / 1278.2))
oth = 393.6 + 513.0 - 289.1
print("other income TTM", oth, "after-tax", oth * (1 - ttm_tax), "FCF ex after-tax other income", ttm["fcf"] - oth * (1 - ttm_tax), "margin %.1f%%" % (100 * (ttm["fcf"] - oth * (1 - ttm_tax)) / ttm["rev"]))
print("purchase commit/mcap 11.4B: %.2f%% ; 6.8B: %.2f%%" % (100 * 11400 / mc, 100 * 6800 / mc))
print("implied fwd EPS from aggregator fwd PE 28.9:", px / 28.9)
wc = -440.9 - 962.8 - 604.2 + 19.9 + 1467.1 - 159.9 + 191.2
print("NWC 9M26 net", wc, "; noncash adj", 70.3 + 379.4 + 369.3 - 148.2, "; NI+adj+NWC =", 3796.2 + 70.3 + 379.4 + 369.3 - 148.2 + wc, "vs OCF 3977.4")
print("DR chg FY25 (BS)", 5372.4 - (1727.3 + 1064.1), "; DR 9M26 / OCF 9M26 %.1f%%" % (100 * 1467.1 / 3977.4))
print("Inventory chg Sep26 vs Dec25 %.1f%%" % (100 * (3209.8 / 2247.1 - 1)))
print("FCF TTM", ttm["fcf"], "FY25", FY["2025"]["fcf"], "TTM less SBC", ttm["fcf"] - ttm["sbc"], "FY25 less SBC", FY["2025"]["fcf"] - 439.2)
