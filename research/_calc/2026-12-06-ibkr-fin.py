"""IBKR financials 2026-12-06. All $M unless noted. Sources: 8-K earnings releases (4Q25 2026-01-20, 1Q26, 2Q26, 3Q26 2026-10-15),
10-Q 3Q26 (filed ~2026-11), 10-K FY2025 (filed 2026-02-27), 8-K 4Q23 release (FY2023/FY2022). Retrieved 2026-12-06 (cached copies)."""
import csv, statistics as st
# quarters: (rev, pretax, NI_total, NI_common, EPS_dil, NII, comm, nonint_exp)
Q = {"Q4'25": (1643,1300,1201,284,0.63,966,582,343), "Q1'26": (1669,1288,1171,267,0.59,904,613,381),
     "Q2'26": (1896,1456,1338,312,0.69,1057,673,440), "Q3'26": (1914,1496,1348,314,0.69,1154,602,418)}
PQ = {"Q4'25": (1387,1040), "Q1'26": (1427,1055), "Q2'26": (1480,1104), "Q3'26": (1655,1312)}  # prior-year rev, pretax
NINE26 = dict(rev=5479, pretax=4240, ni=3857, nic=893, eps=1.98, ocf=10685, capex=88, sbc=96)
NINE25 = dict(rev=4562, pretax=3471, ni=3156, nic=700, eps=1.58, ocf=14202, capex=45, sbc=90)
# tie-out: Q1..Q3'26 sum == 9M26
for i,k in enumerate(['rev','pretax','ni','nic']):
    s = sum(Q[q][i] for q in ["Q1'26","Q2'26","Q3'26"]); assert s == NINE26[k], (k,s)
print("Tie-out Q1-Q3'26 vs 9M26: OK")
FY = {2022:(3067,1998,1842,380,3.75/4,101.299609*4), 2023:(4340,3069,2812,600,1.42,423.387508), 2024:(5185,3695,3407,755,1.73,436.011752), 2025:(6205,4771,4357,984,2.22,443.859546)}
OCF = {2023:4544, 2024:8724, 2025:15811}; CAPEX={2023:49,2024:49,2025:67}; SBC={2023:100,2024:112,2025:118}
PEQ = {2022:2848,2023:3584,2024:4280,2025:5363,'Q3_26':6215}; TEQ={2022:11615,2023:14067,2024:16597,2025:20472,'Q3_26':23251}
print("\n== Quarters ==")
for q,v in Q.items():
    print(f"{q}: rev {v[0]} ({v[0]/PQ[q][0]-1:+.1%} YoY) pretax {v[1]} margin {v[1]/v[0]:.1%} (PY {PQ[q][1]/PQ[q][0]:.1%}) NII {v[5]} comm {v[6]} NIcommon {v[3]} EPS {v[4]}")
# TTM
ttm = lambda k, fy: FY[2025][k] - {0:NINE25['rev'],1:NINE25['pretax'],2:NINE25['ni'],3:NINE25['nic']}[k] + {0:NINE26['rev'],1:NINE26['pretax'],2:NINE26['ni'],3:NINE26['nic']}[k]
T = {k: ttm(k,2025) for k in range(4)}
EPS_TTM = 2.22 - 1.58 + 1.98; EPSADJ_TTM = 2.19 - 1.55 + 1.96
prev_ttm_rev = 1387 + NINE25['rev']
print(f"\nTTM (Q4'25..Q3'26): rev {T[0]} (prior TTM {prev_ttm_rev}, {T[0]/prev_ttm_rev-1:+.1%}); pretax {T[1]} margin {T[1]/T[0]:.1%}; NI total {T[2]}; NI common {T[3]}; GAAP EPS {EPS_TTM:.2f}; adj EPS {EPSADJ_TTM:.2f}")
OCF_TTM = 15811 - NINE25['ocf'] + NINE26['ocf']; CAPEX_TTM = 67 - 45 + 88; SBC_TTM = 118 - 90 + 96
print(f"TTM OCF {OCF_TTM} capex {CAPEX_TTM} literal FCF {OCF_TTM-CAPEX_TTM} = {(OCF_TTM-CAPEX_TTM)/T[0]:.0%} of rev (NOT meaningful: customer cash flows); SBC {SBC_TTM} = {SBC_TTM/T[0]:.2%} of rev; SBC/pretax {SBC_TTM/T[1]:.1%}")
print("\n== Fiscal years ==")
for y,v in FY.items():
    s = f"FY{y}: rev {v[0]} pretax {v[1]} margin {v[1]/v[0]:.1%} NI {v[2]} NIcommon {v[3]} EPS {v[4]:.3f} dilshares {v[5]:.1f}M"
    if y in OCF: s += f" OCF {OCF[y]} capex {CAPEX[y]} litFCF {OCF[y]-CAPEX[y]} SBC {SBC[y]} ({SBC[y]/v[0]:.1%})"
    print(s)
cagr = lambda a,b,n: (b/a)**(1/n)-1
print(f"\nRev CAGR FY22-25 {cagr(3067,6205,3):.1%}; EPS CAGR FY22-25 {cagr(3.75/4,2.22,3):.1%}; NIcommon CAGR {cagr(380,984,3):.1%}; pretax CAGR {cagr(1998,4771,3):.1%}")
print(f"Diluted Class A share CAGR FY22-25 {cagr(FY[2022][5],FY[2025][5],3):.2%}/yr (mechanical: Holdings exchanges into Class A)")
print(f"IBG LLC interests: Dec25 1,696.35M -> Sep26 1,701.41M = {1701.410397/1696.350241-1:+.2%} in 9M (annualized {(1701.410397/1696.350241)**(4/3)-1:+.2%}); IBG Inc share 26.3% -> 26.6%")
# V7
cumOCF = sum(OCF.values()); cumNI = sum(FY[y][2] for y in (2023,2024,2025)); cumNIc = sum(FY[y][3] for y in (2023,2024,2025))
print(f"\nV7: 3y OCF {cumOCF} / 3y NI(total) {cumNI} = {cumOCF/cumNI:.2f}; / NI common {cumNIc} = {cumOCF/cumNIc:.1f}")
# ROE
print("\n== ROE ==")
for y in (2023,2024,2025):
    print(f"FY{y} ROE parent-basis {FY[y][3]/((PEQ[y-1]+PEQ[y])/2):.1%}; total-equity basis {FY[y][2]/((TEQ[y-1]+TEQ[y])/2):.1%}")
roe_p = NINE26['nic']/0.75/((PEQ[2025]+PEQ['Q3_26'])/2); roe_t = NINE26['ni']/0.75/((TEQ[2025]+TEQ['Q3_26'])/2)
print(f"9M26 annualized ROE parent {roe_p:.1%}; total-equity {roe_t:.1%}  (TTM proxy: Sep-25 equity not pulled)")
print(f"Book/share Class A: {6215/453.1:.2f}; per LLC interest (total equity/1,701.4M): {23251/1701.410397:.2f}")
# liquidity
rows = list(csv.DictReader(open('/home/claude/hedgefund/data/prices/IBKR.csv')))[-20:]
adv = st.mean(float(r['close'])*float(r['volume']) for r in rows)
print(f"\n20d ADV (to {rows[-1]['date']}): ${adv/1e6:.0f}M")
P=78.23
print(f"Price {P} (2026-11-27 close). Class A mcap (453.10M cover 2026-11-03): ${P*453.1/1000:.1f}B; fully-exchanged (1,701.4M interests): ${P*1701.410397/1000:.1f}B; P/B {P/(6215/453.1):.2f}x; trailing P/E {P/EPS_TTM:.1f}; adj {P/EPSADJ_TTM:.1f}; fwd P/E on 2027E 3.31 {P/3.31:.1f}; on 2026E 2.70 {P/2.70:.1f}; div yield {0.60/P:.2%}")
# FY-end trailing P/E (aggregator) vs now
pe = [25.32,19.59,14.79,25.48,29.11]; print(f"Aggregator FY-end trailing P/E FY21-25 {pe} median {st.median(pe)} range {min(pe)}-{max(pe)}; now {P/EPS_TTM:.1f} = {P/EPS_TTM/st.median(pe)-1:+.0%} vs median")
# Rate sensitivity
usd25, non25 = 83, 35
for bp in (25,100,150):
    d = (usd25+non25)*bp/25
    print(f"{bp}bp parallel cut: NII -${d}M annualized = {d/(4*1496):.1%} of annualized Q3 pretax; after ~9% tax per LLC interest ${d*0.91/1701.41:.3f}; vs EPS27E 3.31 = {d*0.91/1701.41/3.31:.1%}")
print("Eff tax rate 9M26", f"{383/4240:.1%}")
# Nov-26 metrics vs Q3
print(f"\nNov-26 (Dec 1 release) margin loans 91.8B vs Sep-30 105.2B: {91.8/105.2-1:+.1%}; implied Oct ~{91.8/0.86:.1f}B; credit balances 175.5 vs 186.2: {175.5/186.2-1:+.1%}; client equity 899.5 vs 964.7: {899.5/964.7-1:+.1%}")
print(f"Implied Q4 consensus: 2026E 2.70 - 9M adj 1.96 = {2.70-1.96:.2f} vs Q3 adj 0.67")
