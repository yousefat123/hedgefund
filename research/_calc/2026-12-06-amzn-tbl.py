"""Quarterly table helpers (derived from filed FY/9M/Q3 figures; no estimates)."""
q4_25 = dict(rev=213386, oi=24977, ni=21192, cogs=356414 - 246455, ocf=139514 - 85055, capex=131819 - 92297, proc=3499 - 2446, sbc=4397)
h1_26 = dict(rev=181519 + 200606, oi=23852 + 27461, ni=30255 + 62647, cogs=277814 - 94573, ocf=113841 - 42422, capex=175670 - 77259, proc=3482 - 1381, sbc=4032 + 6038)
q3_26 = dict(rev=201944, oi=28076, ni=20685, cogs=94573, ocf=42422, capex=77259, proc=1381, sbc=5406)
for n, d in (("Q4'25", q4_25), ("Q1+Q2'26", h1_26), ("Q3'26", q3_26)):
    fcf = d["ocf"] - (d["capex"] - d["proc"])
    print("%-9s rev %7d OI %6d (%.1f%%) GM %.1f%% OCF %6d capex %6d FCF %7d (%.1f%%) SBC %.2f%% NI %6d" % (
        n, d["rev"], d["oi"], 100 * d["oi"] / d["rev"], 100 * (1 - d["cogs"] / d["rev"]), d["ocf"], d["capex"], fcf, 100 * fcf / d["rev"], 100 * d["sbc"] / d["rev"], d["ni"]))
for n, r, oi, s in (("Q4'25", 213386, 24977, 4397), ("Q1'26", 181519, 23852, 4032), ("Q2'26", 200606, 27461, 6038), ("Q3'26", 201944, 28076, 5406)):
    print(n, "OM %.1f%% SBC %.2f%%" % (100 * oi / r, 100 * s / r))
print("rev yoy Q3'26 %.1f%% ; AWS Q3 yoy %.1f%% ; AWS OM Q3'26 %.1f%% vs Q3'25 %.1f%%" % (100 * (201944 / 180169 - 1), 100 * (45984 / 33006 - 1), 100 * 17773 / 45984, 100 * 11434 / 33006))
print("Q4'26 guide implied rev growth: %.1f%%..%.1f%% on 213,386" % (100 * (240000 / 213386 - 1), 100 * (247000 / 213386 - 1)))
print("convert: 13,000 x 2.9306/1000 = %.1f M shares = %.2f%% of 10,811M" % (13000 * 2.9306 / 1000, 100 * 13000 * 2.9306 / 1000 / 10811))
print("runway literal V8: cash 114,226 / TTM burn 42,357 = %.1f years" % (114226 / 42357))
print("V2 limb3: cash 114,226 + 2xTTM FCF (-84,714) = %.0f ; + 2xFY25 FCF = %.0f ; maturities P+I Rem+Y1+Y2 = %d" % (114226 - 2 * 42357, 114226 + 2 * 11194, 1413 + 16566 + 19567))
print("liquidity: cash+MS 114,226 + CP 30,000 undrawn + revolvers 20,000 (replaced Oct-26 by 5,000 + 15,000) ; 9M debt proceeds 135.8B")
print("ADV 12-04: 37,754,870 x 254.52 = $%.1fB" % (37754870 * 254.52 / 1e9))
print("Anthropic stake share of mcap: pre-tax 421,703/2,781,649 = %.1f%% ; 10-Q carrying 238,700 = %.1f%%" % (100 * 421703 / 2781649, 100 * 238700 / 2781649))
print("Core NI TTM %.0f vs GAAP 134,779 -> non-operating share %.1f%%" % ((104366 - 4484) * .79, 100 * (1 - (104366 - 4484) * .79 / 134779)))
