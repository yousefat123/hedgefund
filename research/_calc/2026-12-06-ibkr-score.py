"""IBKR FA score 2026-12-06 per frameworks/fa-metric-spec.md. None = null (never proxied). Inputs from -fin.py / -val.py."""
def band(x):
    return "Buy" if x>=65 else "Buy on weakness" if x>=45 else "Watchlist" if x>=30 else "Pass" if x>=0 else "Avoid"
def pillar(d): v=[x for x in d.values() if x is not None]; return 50*sum(v)/len(v), len(d)-len(v)
def run(P3_reverse=-1, P3_scen=-2, P5_share=-2, P4_extra=None, label=""):
    P1 = {"ROE/ROTCE (9M26 ann. 20.6% parent; ROTCE not separately verified)": 2, "ROE trend (FY23 18.7% -> 20.6%, +1.9 pts)": 0,
          "Gross margin vs 3y avg": None, "Operating (pretax) margin TTM 77.8%": 2, "FCF margin": None}
    P2 = {"Rev CAGR FY22-25 26.5%": 2, "Rev TTM YoY +19.7%": 1, "FCF/share CAGR": None, "Guidance vs consensus (no formal guidance)": None}
    P3 = {"Fwd P/E vs own 5y median (no fwd history)": None, "EV/FCF": None, "FCF yield": None, "Reverse test implied vs history": P3_reverse, "Weighted scenario vs price": P3_scen}
    P4 = {"Net debt/EBITDA (net cash; no CET1 for a broker)": 2, "Interest coverage (no corporate debt)": 2, "OCF/NI 3y 2.75": 2, "Off-BS commitments/mcap (unquantified)": None}
    P5 = {"Share count 3y CAGR (Class A +3.08%/yr)": P5_share, "SBC % rev 1.74%": 2, "Customer concentration (not verified)": None, "Moat": 1, "Governance (dual-class/Up-C)": 0}
    Ps = [P1,P2,P3,P4,P5]; W = [.25,.20,.25,.15,.15]
    sc = [pillar(p) for p in Ps]; comp = sum(w*s[0] for w,s in zip(W,sc)); nulls = sum(s[1] for s in sc)
    print(f"[{label}] P1 {sc[0][0]:.1f} P2 {sc[1][0]:.1f} P3 {sc[2][0]:.1f} P4 {sc[3][0]:.1f} P5 {sc[4][0]:.1f} -> composite {comp:.1f} = {round(comp)} band {band(round(comp))}; nulls {nulls} of {sum(len(p) for p in Ps)}")
    return Ps
Ps = run(label="PRIMARY ke 12.5%")
print("Nulls: " + "; ".join(k for p in Ps for k,v in p.items() if v is None))
run(P3_reverse=0, P3_scen=0, label="ke 9% sensitivity (implied ROE 20.7% ~ history; weighted -9%)")
run(P5_share=0, label="share count on total LLC interests (+0.4%/yr annualized, 9M only)")
run(P3_reverse=0, P3_scen=0, P5_share=0, label="both favorable")
