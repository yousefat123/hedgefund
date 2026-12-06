# FA composite for QCOM. Two variants: PRIMARY = FCF-based metrics after SBC (L: SBC treated as cost, as valuation does); LITERAL = framework FCF (OCF-capex).
def avg(xs):
    xs=[x for x in xs if x is not None]; return sum(xs)/len(xs)*50
P1p=[1,-1,-1,1,0]      # ROIC 19.9%; trend -6.5pt; GM -2.7pt; OM 20.1%; FCF-SBC margin 12.1%
P1l=[1,-1,-1,1,1]      # FCF margin 20.1%
P2 =[0,-2,-2,-1]       # rev CAGR 6.4%; TTM yoy -2.6%; FCF/sh CAGR -2.7% (SBC-burdened -9.5% also -2); guidance below consensus (judgement)
P3p=[None,0,0,-1,0]    # fwd P/E vs 5y median NULL; EV/FCF-SBC 34.9x; yield 3.0%; rDCF 12.3% vs hist; weighted -7%
P3l=[None,1,1,-1,0]    # EV/FCF 20.9x; yield 5.0%
P4 =[1,1,2,-1]         # ND/EBITDA 0.72; cov 12.6x; OCF/NI 1.27; commitments 11.3% of mcap
P5 =[1,0,-1,0,1]       # shares -1.6%/yr; SBC 8.0%; top cust 22%; moat moderate; governance minor
W=dict(P1=.25,P2=.20,P3=.25,P4=.15,P5=.15)
for name,(p1,p3) in {"PRIMARY (SBC-burdened)":(P1p,P3p),"LITERAL (framework FCF)":(P1l,P3l)}.items():
    sc=dict(P1=avg(p1),P2=avg(P2),P3=avg(p3),P4=avg(P4),P5=avg(P5))
    comp=sum(W[k]*sc[k] for k in W)
    print(name,{k:round(v,1) for k,v in sc.items()},"composite %.2f -> %d"%(comp,round(comp)))
print("commitments/mcap: %.1f%%"%((18600+1117)/(161.97*1073)*100))
print("debt maturities next 24m (FY27 2000 + FY28 962 + CP 499) =",2000+962+499,"vs cash 7681 + 2y FCF(after SBC) ",2*5199)
# P/E variants at 161.97
P=161.97
print("P/E non-GAAP FY26 EPS 10.54: %.1fx ; GAAP ex $5.32 tax benefit (12.70-5.32=7.38): %.1fx ; fwd (SA fwd 16.83 => EPS %.2f)"%(P/10.54,P/(12.70-5.32),P/16.83))
print("EV/Sales FY26: %.2fx ; mcap 1073 sh: %.0f ; Amazon warrant max dilution 25/1073 = %.1f%%"%((P*1073+7431)/43120,P*1073,25/1073*100))
print("ADV $ (last 5 closes x vol, M): ",[round(c*v/1e6) for c,v in [(170.73,22507380),(170.67,10257196),(166.60,9269280),(169.03,8632438),(161.97,11150457)]])
print("Apple+Samsung implied: x 22%% = %.1fB, y 20%% = %.1fB of FY26 rev 43.12B"%(.22*43.12,.20*43.12))
print("Drawdown from 52w high 259.92: %.1f%%"%((P/259.92-1)*100))
