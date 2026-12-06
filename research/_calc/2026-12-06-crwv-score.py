import csv,statistics as st
P1=[-2,-1,-2,-2,-2]           # ROIC, ROIC trend, GM vs 3y avg, op margin, FCF margin
P2=[2,2,-2,1]                 # rev CAGR, TTM yoy, FCF/share (neg base), guidance
P3=[-2,-2,-2,-1]              # fwd P/E (pre-profit), EV/FCF, FCF yield, weighted scenario vs price (-10.9%); reverse DCF n/a pre-profit
P4=[-2,-2,-2]                 # ND/EBITDA, coverage, OBS/mcap; OCF/NI null (NI negative -> ratio not meaningful)
P5=[-2,0,-1,0,-2]             # dilution, SBC%, top customer, moat, governance
sc=lambda x:50*sum(x)/len(x)
p=[sc(x) for x in (P1,P2,P3,P4,P5)]
w=[.25,.20,.25,.15,.15]
print([round(x,1) for x in p]); c=sum(a*b for a,b in zip(p,w)); print("composite",c,round(c))
# P&L and compliance
rows=list(csv.DictReader(open('portfolio/holdings.csv')))
tot=0; crwv=0
for r in rows:
    if r['sellable']!='yes': continue
    if r['value_usd']: 
        v=float(r['value_usd'])
    elif r['shares'] and r['last_price']: v=float(r['shares'])*float(r['last_price'])
    else: continue
    # ILS-denominated funds already have value_usd per file header
    tot+=v
sh=122;cost=84.72;px=47.94
mv=sh*px;cb=sh*cost
print("MV",mv,"cost",cb,"unrealized",mv-cb,100*(px/cost-1),"%")
print("sellable total (approx, last prices in file, mixed dates) $",round(tot),"CRWV weight %",100*mv/tot,"weight at cost basis %",100*cb/tot)
print("break-even needs +%",100*(cost/px-1))
# liquidity: ADDV last 20 sessions from price file
import collections
d=[l.strip().split(',') for l in open('data/prices/CRWV.csv')][1:]
d=d[-20:]
print("ADDV 20d $M",st.mean(float(x[4])*float(x[5]) for x in d)/1e6, "dates",d[0][0],d[-1][0])
