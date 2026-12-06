"""Police independent re-run, PYPL, 2026-12-06.
Primary inputs re-pulled by Police:
  10-Q Q3'26 (SEC 0001633917-26-000088, filed 2026-10-27): 9M'26 CFO 4,709 / capex 600 / SBC 767; 9M'25 CFO 4,032 / capex 658 / SBC 792;
     HFI loan purchases 12,322 / repayments+sales 11,662; buybacks 9M 4,553 (94M sh @ 47.78); Q3 buyback 27.5M sh (~$1.50B);
     cover page 830,658,298 sh at 2026-10-21; Q3 diluted 858M vs 960M; cash 7,160 + STI 3,120 + LTI 4,785, ex-strategic 13,337;
     debt ST 2,533 + LT 10,939; maturities 2026 rem 1,250 / 2027 1,083 / 2028 1,797; Paidy Y90B ~572 due Feb-2027; CP 200;
     Q3 TPV 487,138 vs 458,088; txn expense rate 0.87% vs 0.89%; txn & credit loss rate 0.08% vs 0.11%; revenue 8,584 vs 8,417;
     "PayPal products" transaction revenue down ~$240M YoY in Q3 (MD&A); interest on customer balances 9M down ~$90M.
  8-K Q3'26 release (2026-10-27): TM$ 3,950 vs 3,871; TM$ ex-interest 3,661 vs 3,550; interest on balances 289 vs 321;
     non-GAAP NI 1,245 vs 1,288; FCF Q3 1,431 vs 1,718; adj FCF Q3 2,047 vs 2,279 (timing 616 vs 561).
  Q4'25 release: FY25 CFO 6,416 / capex 852 / SBC (CF) 1,002 / FCF 5,564 / adj FCF 6,411 / revenue 33,172 / op income 6,065 / NI 5,233.
  Q3'26 call: FY26 adjusted FCF "at least $6.5 billion"; ~$6B buybacks; TM$ ~15.7B (~14.6B ex-interest).
  Price: $57.51 close 2026-12-04 (Yahoo Finance quote page, second source to research's StockAnalysis).
"""
P = 57.51
# ---------------- 1. verification arithmetic ----------------
cfo9, cap9, sbc9 = 4709, 600, 767
cfo9p, cap9p, sbc9p = 4032, 658, 792
cfoFY, capFY, sbcFY = 6416, 852, 1002
q4cfo, q4cap, q4sbc = cfoFY - cfo9p, capFY - cap9p, sbcFY - sbc9p
ttm_fcf = (cfo9 - cap9) + (q4cfo - q4cap)
ttm_sbc = sbc9 + q4sbc
print("Q4'25 CFO %d capex %d SBC %d | TTM FCF %d (research 6,299) | TTM SBC %d (research 977) | FCF-SBC %d" % (q4cfo, q4cap, q4sbc, ttm_fcf, ttm_sbc, ttm_fcf - ttm_sbc))
rev_ttm = 25619 + (33172 - (33172 - 8676))  # 9M'26 + Q4'25 (Q4'25 rev 8,676 = FY25 33,172 - 9M'25 24,496)
print("TTM revenue %d (research 34,295)" % rev_ttm)
cash_x = 7160 + 3120 + 4785 - 1728; debt = 2533 + 10939
print("cash ex-strategic %d (10-Q MD&A 13,337) ; debt %d ; net debt %d" % (cash_x, debt, debt - cash_x))
SH_cover = 830.66; SH = SH_cover + 9.0   # cover page 2026-10-21 + Q3 diluted-basic gap (9M), Police basis
print("Shares: research 846M ; Police %.1fM (cover 10-21 + 9M) -> mcap %.0f vs research 48,653" % (SH, SH * P))
q3bb = 10.2 * 51.43 + 8.4 * 59.44 + 8.9 * 53.48
print("Q3 buyback from monthly table: $%.0fM" % q3bb)

# ---------------- 2. FCF base: TTM vs management's own FY26 floor ----------------
adj9 = 1720 + 1832 + 2047          # 9M'26 adjusted FCF (Q3 verified; 9M = GAAP 4,109 + timing 1,490 ties)
assert abs(adj9 - ((cfo9 - cap9) + 817 + 57 + 616)) < 1
print("\n9M'26 adj FCF %d ; FY26 guide >= 6,500 -> implied Q4'26 adj FCF floor %d vs Q4'25 adj 2,095" % (adj9, 6500 - adj9))
guide_gaap_after_sbc = 6500 - 1395 - 1000   # guide floor less TTM timing add-back less ~SBC
print("Guide-floor-consistent FCF after SBC ~ %d (vs research base 5,322; FY25 after SBC 4,562)" % guide_gaap_after_sbc)

# ---------------- 3. Q3 TM$ quality: how much of growth was lower losses? ----------------
tpv, tpv0 = 487138, 458088
loss, loss0 = tpv * 0.0008, tpv0 * 0.0011
txe, txe0 = tpv * 0.0087, tpv0 * 0.0089
print("\nQ3 txn & credit losses ~%.0f vs ~%.0f -> TM$ tailwind ~%.0f (rates rounded to 0.01pt => +/- ~%.0f each)" % (loss, loss0, loss0 - loss, tpv * 0.00005))
print("Q3 TM$ ex-interest growth reported %d ; ex lower-loss tailwind ~%+.0f (%.1f%%)" % (3661 - 3550, (3661 - 3550) - (loss0 - loss), 100 * ((3661 - 3550) - (loss0 - loss)) / 3550))
print("Implied take rate %.3f%% vs %.3f%%" % (100 * 8584 / tpv, 100 * 8417 / tpv0))

# ---------------- 4. rate sensitivity ----------------
int_ann = 289 * 4; bal = 38424
yld = int_ann / bal
for cut in (0.005, 0.01):
    hit = bal * cut * 0.8 * (1 - 0.18)   # assume 80% of balances reprice; 18% tax
    print("Rates -%.0fbp: interest on balances ~-%.0f pre-tax; ~%.0f after tax = %.1f%% of FCF-after-SBC 5,322" % (cut * 1e4, bal * cut * 0.8, hit, 100 * hit / 5322))
print("Run-rate interest on balances %.0f (yield %.2f%%) = %.0f%% of TM$ 15,700 ; after-tax ~%.0f%% of FCF-after-SBC" % (int_ann, 100 * yld, 100 * int_ann / 15700, 100 * int_ann * 0.82 / 5322))

# ---------------- 5. reverse DCF ----------------
def dcf(f0, g, r=.09, tg=.03, n=10):
    pv, f = 0, f0
    for t in range(1, n + 1):
        f *= 1 + g; pv += f / (1 + r) ** t
    return pv + f * (1 + tg) / (r - tg) / (1 + r) ** n
def solve(f0, ev, r=.09, tg=.03):
    lo, hi = -.5, .8
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if dcf(f0, m, r, tg) < ev else (lo, m)
    return m
EV = SH * P + (debt - cash_x)
print("\nEV (Police shares) %.0f" % EV)
for k, f in (("TTM after SBC 5,322", 5322), ("FY25 after SBC 4,562", 4562), ("guide-floor after SBC %d" % guide_gaap_after_sbc, guide_gaap_after_sbc), ("after SBC & HFI funding 4,442", 4442)):
    print("  %-34s implied g 9%%/TG3: %6.2f%% | 10%%/TG2: %6.2f%%" % (k, 100 * solve(f, EV), 100 * solve(f, EV, .10, .02)))

# ---------------- 6. scenarios ----------------
def scen(rev_g, m_path, M, tg, payout, r=.09, m0_rev=rev_ttm, sh0=SH, cap=.08, nd=debt - cash_x):
    rev, cur = [], m0_rev
    for g in rev_g: cur *= 1 + g; rev.append(cur)
    fcf = [rev[i] * m_path[i] for i in range(10)]
    pv = sum(fcf[t] / (1 + r) ** (t + 1) for t in range(10)) + fcf[9] * (1 + tg) / (r - tg) / (1 + r) ** 10
    B = (pv - nd) / sh0
    shrink = min(payout / M, cap)
    A = fcf[2] / (sh0 * (1 - shrink) ** 3) * M
    return dict(A=A, Apv=A / (1 + r) ** 3, B=B, val=(A / (1 + r) ** 3 + B) / 2, fcf3=fcf[2])
# Police bear ("melting ice cube" + Feb-2027 reset): start at FY25-ish margin; branded decline, interest income falls, reinvestment
bear = scen([-.02, -.02, -.01, 0, 0, 0, .01, .01, .01, .01], [.13, .12, .11, .11, .11, .11, .11, .11, .11, .11], 6.5, 0.0, .70)
# Police base: research's revenue path, but margin starts at avg(TTM,FY25)=14.6% (no TTM peak), flat; no re-rating (exit 9.2x); TG 2.5%
base = scen([.02, .035, .04, .04, .04, .039, .038, .037, .036, .035], [.146] * 10, 9.2, .025, .85)
# Police bull = research bull (accepted as is)
bull = scen([.04, .05, .06, .06, .06, .056, .052, .048, .044, .04], [.17, .18, .185, .19, .19, .19, .19, .19, .19, .19], 13.0, .03, .85)
for n, s in (("Bear", bear), ("Base", base), ("Bull", bull)):
    print("%s: FCF yr3 %.0f | A yr3 $%.2f PV $%.2f | B $%.2f | value $%.2f (%+.0f%%)" % (n, s['fcf3'], s['A'], s['Apv'], s['B'], s['val'], 100 * (s['val'] / P - 1)))
W = .25 * bear['val'] + .5 * base['val'] + .25 * bull['val']
WA = .25 * bear['Apv'] + .5 * base['Apv'] + .25 * bull['Apv']
print("Police weighted (A+B) $%.2f (%+.0f%%) ; Method-A-only $%.2f (%+.0f%%) ; asymmetry (A+B) %.1f:1 ; A-only %.1f:1" % (
    W, 100 * (W / P - 1), WA, 100 * (WA / P - 1), (bull['val'] - P) / (P - bear['val']), (bull['Apv'] - P) / (P - bear['Apv'])))
# empirical/market bear: Feb-2026 trough multiple applied to a flat FY27 (new-CFO reset)
trough_pe = 39.08 / 5.41         # Feb-2026 low close $39.08 on 2026-02-12 (data/prices/PYPL.csv; 2026-02-03 = -20.3% on guide+CEO change) / FY25 GAAP EPS 5.41
for eps, lab in ((5.07, "FY26 GAAP guide flat into FY27"), (5.07 * 1.05, "FY27 GAAP +5% (buyback only)")):
    print("Market bear: %.1fx GAAP P/E x %.2f (%s) = $%.2f (%+.0f%%)" % (trough_pe, eps, lab, trough_pe * eps, 100 * (trough_pe * eps / P - 1)))
bear_px = bear['val']            # model bear (A_pv+B)/2; cross-checked by the market bear above (both ~-33..-36%)
print("Police bear-case price $%.2f (%+.0f%%) ; asymmetry vs research bull 130.40: %.1f:1 ; A-only legs (bull %.2f / bear %.2f): %.1f:1" % (
    bear_px, 100 * (bear_px / P - 1), (130.40 - P) / (P - bear_px), bull['Apv'], bear['Apv'], (bull['Apv'] - P) / (P - bear['Apv'])))
# research bear: Method B > price -> the bear is not a bear
print("Research bear Method B $62.80 > price $57.51: the bear scenario's DCF leg says the stock is undervalued even in the bear.")

# ---------------- 7. literal FA composite ----------------
def pil(xs):
    v = [x for x in xs if x is not None]; return 50 * sum(v) / len(v)
Wt = dict(P1=.25, P2=.20, P3=.25, P4=.15, P5=.15)
def comp(d): return sum(Wt[k] * d[k] for k in Wt)
res = dict(P1=pil([1, None, 0, 0, 1]), P2=pil([0, -1, 0, 1]), P3=pil([2, 2, 2, 2, 2]), P4=pil([1, 1, 2, 0]), P5=pil([2, 1, 1, -1, 1]))
print("\nResearch composite %.2f" % comp(res))
a = dict(res, P3=pil([1, 2, 2, 2, 2])); print("GAAP P/E (SBC as cost, consistent with valuation): %.2f" % comp(a))
b = dict(a, P5=pil([2, 1, 1, -1, -2])); print("+ governance 'probe' (FTC CID Sep-2026, FCA CA98 Mar-2026 open) literal -2: %.2f" % comp(b))
c = dict(b, P2=pil([0, -1, 0, 0])); print("+ guidance 'maintained' (consensus unverified, 2027 not raised): %.2f" % comp(c))

# ---------------- 8. portfolio fit (holdings.csv values, last prices 2026-11-23..27) ----------------
h = {"AMZN_vested": 522 * 254.12, "TSLA": 70 * 400, "funds_core": 21473 + 20514 + 16534, "IBIT": 12413, "BTC": 11688, "MGK": 11555,
     "NVDA": 52 * 150.49, "bonds": 8477 + 5923 + 5730 + 5544, "META": 14 * 609.89, "QQQ": 7828, "ETH": 6748, "SOFI": 500 * 13.07,
     "MSFT": 12 * 489.93, "CRWV": 122 * 42.57, "UBER": 90 * 66.35, "MU": 7 * 646.95, "ETHE": 3255, "BMNR": 163 * 14.42, "MSTR": 22 * 79.96, "CASH": 3007}
tot = sum(h.values())
fin = h["SOFI"] + h["UBER"]
print("\nTotal sellable ~$%.0f ; cash %.1f%% ; 2.5%% starter = $%.0f (> cash %d -> needs a sale -> 25%% tax drag)" % (tot, 100 * h["CASH"] / tot, .025 * tot, h["CASH"]))
print("Fintech&consumer platforms ex-AMZN: %.1f%% ; if AMZN (marketplace) counted there: %.1f%% ; +PYPL 2.5%%: %.1f%%" % (
    100 * fin / tot, 100 * (fin + h["AMZN_vested"]) / tot, 100 * (fin + h["AMZN_vested"]) / tot + 2.5))
