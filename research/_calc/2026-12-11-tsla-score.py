# FA composite for TSLA. Readings: A = reported FCF, gov -1 ; B(primary) = FCF after SBC, gov -1 ; C = FCF after SBC, gov -2 (probe)
def pill(xs):
    xs=[x for x in xs if x is not None]; return sum(xs)/len(xs)*50
def comp(fcfm,gov):
    p1=pill([-1,-2,1,-1,fcfm])            # ROIC, ROIC trend, GM vs avg, OpM, FCF margin
    p2=pill([-2,0,1,None])                # rev CAGR, TTM YoY, FCF/sh CAGR, guidance(null)
    p3=pill([None,-2,-2,-2,-2])           # fwd PE vs 5y med(null), EV/FCF, FCF yield, rDCF, weighted value
    p4=pill([2,0,2,2])                    # ND/EBITDA, coverage, OCF/NI, offBS
    p5=pill([-1,1,2,0,gov])               # shares, SBC%, concentration, moat, governance
    c=.25*p1+.20*p2+.25*p3+.15*p4+.15*p5
    return [round(x,1) for x in (p1,p2,p3,p4,p5)],round(c,1)
for n,(f,g) in {'A reported FCF, gov-1':(-1,-1),'B primary after-SBC FCF, gov-1':(-2,-1),'C after-SBC, gov-2':(-2,-2)}.items():
    print(n,comp(f,g))
# moat sensitivity (-1 eroding) on primary
p=comp(-2,-1); print('moat -1 sensitivity: P5 shifts -10 -> composite',round(p[1]-0.15*10,1))
# P3 with fwd PE scored -2 (aggregator median) 
print('fwd PE scored -2: P3 stays -100')
