# price at which V3 clears (implied 10y FCF growth <= 1.5x hist 14.2% = 21.3%) using post-SBC TTM base 839.1
SH=922.3; ND=1042.7+701.9; R=.09; TG=.03
def dcf(f0,g):
    v=0;f=f0
    for t in range(1,11): f*=1+g; v+=f/(1+R)**t
    return v+f*(1+TG)/(R-TG)/(1+R)**10
for g in (0.213,0.20):
    print(g, round((dcf(839.1,g)-ND)/SH,1))
