"""GOOGL financials, re-run 2026-12-05 at price 285.39 (2026-12-04 close, MarketScreener). Filed inputs unchanged from 2026-11-28 script; Q3 revenue/OCF/capex spot-checked vs press coverage."""
import math

# ---- quarterly (Q4 FY25, Q1, Q2, Q3 FY26) ----
q = ["Q4'25", "Q1'26", "Q2'26", "Q3'26"]
rev = [113828, 109896, 119796, 127577]
rev_py = [96469, 90234, 96428, 102346]  # Q4'24, Q1'25, Q2'25, Q3'25
cogs = [45766, 41271, 45943, 51419]
opinc = [35934, 39696, 40770, 40576]
ni = [34455, 62578, 112193, 26468]
ocf = [52402, 45790, 39069, 42290]
capex = [27851, 35674, 44924, 51355]
sbc = [7071, 6751, 7957, 8630]
eq_gain = [2302, 36915, 99031, -8664]   # gain (loss) on equity securities, net
dil = [12228, 12238, 12309, 12368]

# ---- fiscal years ----
fy = ["FY2022", "FY2023", "FY2024", "FY2025"]
frev = [282836, 307394, 350018, 402836]
fcogs = [126203, 133332, 146306, 162535]
fop = [74842, 84293, 112390, 129039]
fni = [59972, 73795, 100118, 132170]
focf = [None, 101746, 125299, 164713]
fcapex = [None, 32251, 52535, 91447]
fsbc = [None, 22460, 22785, 24953]  # CF-statement SBC (FY25 from Q4 release)
fdil = [None, 12722, 12447, 12230]
fetr = [None, None, 0.164, 0.168]

def pct(a, b): return 100 * a / b

print("== TTM ==")
T = lambda x: sum(x)
rev_t, rev_py_t = T(rev), T(rev_py)
print("rev TTM", rev_t, "prior", rev_py_t, "growth %.1f%%" % (100 * (rev_t / rev_py_t - 1)))
gm_t = 1 - T(cogs) / rev_t
op_t = T(opinc)
print("gross margin TTM %.1f%%  op inc TTM %d  op margin %.1f%%" % (100 * gm_t, op_t, pct(op_t, rev_t)))
print("NI TTM (GAAP)", T(ni), " equity gains TTM", T(eq_gain))
ocf_t, capex_t = T(ocf), T(capex)
fcf_q = [o - c for o, c in zip(ocf, capex)]
fcf_t = ocf_t - capex_t
print("OCF TTM", ocf_t, "capex TTM", capex_t, "FCF TTM", fcf_t, "FCF margin %.1f%%" % pct(fcf_t, rev_t), "quarterly FCF", fcf_q)
print("OCF margin TTM %.1f%%, capex/rev TTM %.1f%%" % (pct(ocf_t, rev_t), pct(capex_t, rev_t)))
sbc_t = T(sbc)
print("SBC TTM", sbc_t, "%% rev %.2f" % pct(sbc_t, rev_t))
for i in range(4):
    print(q[i], "rev g %.1f%%" % (100 * (rev[i] / rev_py[i] - 1)), "GM %.1f%%" % (100 * (1 - cogs[i] / rev[i])),
          "OM %.1f%%" % pct(opinc[i], rev[i]), "FCFm %.1f%%" % pct(fcf_q[i], rev[i]), "SBC%% %.1f" % pct(sbc[i], rev[i]),
          "OCFm %.1f%%" % pct(ocf[i], rev[i]), "capex/rev %.1f%%" % pct(capex[i], rev[i]))

print("\n== Fiscal years ==")
for i in range(4):
    gm = 100 * (1 - fcogs[i] / frev[i]); om = pct(fop[i], frev[i])
    g = (100 * (frev[i] / frev[i - 1] - 1)) if i else float('nan')
    s = "%s rev %d g %.1f%% GM %.1f%% OM %.1f%%" % (fy[i], frev[i], g, gm, om)
    if focf[i]:
        fcf = focf[i] - fcapex[i]
        s += " OCF %d capex %d FCF %d FCFm %.1f%% SBC%% %.2f dil %d FCF/sh %.3f NI/OCF %.2f" % (
            focf[i], fcapex[i], fcf, pct(fcf, frev[i]), pct(fsbc[i], frev[i]), fdil[i], fcf / fdil[i], focf[i] / fni[i])
    print(s)
gm_avg = sum(100 * (1 - fcogs[i] / frev[i]) for i in (1, 2, 3)) / 3
print("3-yr avg GM FY23-25 %.2f ; TTM GM %.2f ; diff %.2f pts" % (gm_avg, 100 * gm_t, 100 * gm_t - gm_avg))
print("Rev CAGR FY22-25 %.2f%%" % (100 * ((frev[3] / frev[0]) ** (1 / 3) - 1)), " FY23-25 %.2f%%" % (100 * ((frev[3] / frev[1]) ** .5 - 1)))
fcf23, fcf24, fcf25 = [focf[i] - fcapex[i] for i in (1, 2, 3)]
fps23, fps25 = fcf23 / fdil[1], fcf25 / fdil[3]
print("FCF/sh FY23 %.3f FY25 %.3f CAGR FY23-25 %.2f%%" % (fps23, fps25, 100 * ((fps25 / fps23) ** .5 - 1)))
fps_t = fcf_t / dil[3]
yrs = 2.75  # Dec-2023 to Sep-2026
print("FCF/sh TTM %.3f ; CAGR FY23->TTM (%.2f y) %.2f%%" % (fps_t, yrs, 100 * ((fps_t / fps23) ** (1 / yrs) - 1)))
print("Share CAGR FY23->FY25 %.2f%%/yr ; FY23->Q3'26 (2.75y) %.2f%%/yr ; Q3'26 vs Q3'25 (12203) %.2f%%" % (
    100 * ((fdil[3] / fdil[1]) ** .5 - 1), 100 * ((dil[3] / fdil[1]) ** (1 / yrs) - 1), 100 * (12368 / 12203 - 1)))
print("OCF/NI FY23-25: %.3f" % (sum(focf[1:]) / sum(fni[1:])))
print("OCF/NI FY24+FY25+9M26: %.3f" % ((focf[2] + focf[3] + 127149) / (fni[2] + fni[3] + 201239)))
print("V7 3-yr cum OCF %d NI %d" % (sum(focf[1:]), sum(fni[1:])))

print("\n== ROIC (NOPAT / (equity+debt), ending IC) ==")
etr9m = 0.190  # 9M26 provision/pretax, computed from 10-Q by fetch
ic = {"FY23": 283379 + 11870, "FY24": 325084 + 10883, "FY25": 415265 + 46547, "Q3'26": 677549 + 125102}
nopat24 = fop[2] * (1 - 0.164); nopat25 = fop[3] * (1 - 0.168); nopat_t = op_t * (1 - etr9m)
print("IC", ic)
print("ROIC FY24 %.1f%% FY25 %.1f%% TTM %.1f%% (ETR 19.0%%)" % (pct(nopat24, ic["FY24"]), pct(nopat25, ic["FY25"]), pct(nopat_t, ic["Q3'26"])))
print("ROIC TTM on avg(IC FY25, Q3'26) %.1f%%" % pct(nopat_t, (ic["FY25"] + ic["Q3'26"]) / 2))
print("NOPAT TTM", nopat_t)

print("\n== Balance sheet 2026-09-30 ==")
cash_ms, debt, mkt_eq, nonmkt = 265098, 125102, 90384, 135230
cash_debtsec = cash_ms - mkt_eq
print("cash+MS %d ; of which marketable equity %d ; cash & debt securities %d" % (cash_ms, mkt_eq, cash_debtsec))
print("net cash incl. equity %d ; net cash excl. marketable equity %d" % (cash_ms - debt, cash_debtsec - debt))
print("interest cover Q3'26 EBIT/int expense %.1fx" % (40576 / 967))
shares_out = 5888 + 828 + 5578
print("shares out 9/30 %d ; diluted Q3 12368" % shares_out)
price = 285.39
mcap = price * 12368
print("mcap (diluted 12,368M) $%.1fB ; basic out %.1fB" % (mcap / 1000, price * shares_out / 1000))
tax_stake = 0.219  # Q3'26: $1.9B tax / $8.7B loss (release footnote) -> computed 21.9%
print("stakes carrying %d ; after 21.9%% tax %.0f" % (mkt_eq + nonmkt, (mkt_eq + nonmkt) * (1 - tax_stake)))
ev_a = mcap - (cash_debtsec - debt)
ev_b = ev_a - (mkt_eq + nonmkt) * (1 - tax_stake) + 19000
print("EV (mcap - net cash ex mkt equity) %.0f ; EV_ops (also less after-tax stakes, plus preferred 19,000) %.0f" % (ev_a, ev_b))
print("EV/FCF TTM %.1fx ; EV_ops/FCF TTM %.1fx ; EV/FCF FY25 %.1fx" % (ev_a / fcf_t, ev_b / fcf_t, ev_a / (fcf25)))
print("FCF yield TTM on mcap %.2f%% ; FY25 FCF yield %.2f%%" % (pct(fcf_t, mcap), pct(fcf25, mcap)))
print("EV/Sales TTM %.1fx" % (ev_a / rev_t))
core_eps = op_t * (1 - etr9m) / dil[3]
print("core EPS TTM (op inc x (1-19%%) / 12,368 sh; ex ALL non-operating) %.2f ; P/E on core %.1fx" % (core_eps, price / core_eps))
print("GAAP TTM NI/ dil %.2f ; GAAP P/E %.1fx" % (T(ni) / dil[3], price / (T(ni) / dil[3])))
print("aggregator fwd P/E 18.0 -> implied fwd EPS %.2f" % (price / 18.0))

print("\n== Off-balance-sheet (10-K FY2025, 2025-12-31) ==")
obs = 149100 + 5800 + 52700 + 9900
print("purchase commitments 149.1B + DC leases not commenced 58.5B + PPA 9.9B = %.1fB ; / mcap %.1f%%" % (obs / 1000, pct(obs, mcap)))
print("RPO 567.7B (revenue-side backlog) / mcap %.1f%%" % pct(567700, mcap))

print("\n== FY26 implied by guidance ==")
capex_fy26 = 200000  # midpoint 195-205B
print("9M26 FCF %d ; Q4 capex implied by midpoint %d" % (sum(fcf_q[1:]), capex_fy26 - sum(capex[1:])))
print("Q4'26 FCF if Q4 OCF equals Q3 (42,290): %d" % (42290 - (capex_fy26 - sum(capex[1:]))))
print("price vs 52w high 408.61: %.1f%% ; vs Berkshire placement $351.81 (Class A): %.1f%%" % (100 * (price / 408.61 - 1), 100 * (price / 351.81 - 1)))
