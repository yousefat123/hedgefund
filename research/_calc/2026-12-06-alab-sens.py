# ALAB sensitivity: weighted value under alternative discount rate / exit multiples / milder bear. Same model as alab-val.py.
import numpy as np
P=201.43; SH=187.0; CASH=1378.243; rev26=2025.66
def run(growth,opm,mult,r):
    rev=[];x=rev26
    for g in growth: x*=1+g; rev.append(x)
    rev=np.array(rev); fcf=rev*np.array(opm)*0.8*np.array([0.75]*3+[0.85]*7)
    A=(fcf[2]/SH*mult+(CASH+fcf[:3].sum())/SH)/(1+r)**3
    B=(sum(fcf[t-1]/(1+r)**t for t in range(1,11))+fcf[9]*1.03/(r-0.03)/(1+r)**10+CASH)/SH
    return (A+B)/2
def fade(path,n=10):
    path=list(path)
    while len(path)<n:
        last=path[-1]; path.append(last+(0.03-last)*0.3 if len(path)<n-1 else max(0.03,last*0.7))
    return path[:n]
bg=[0.28,0.0,-0.12]+[0.03]*7; bo=[0.27,0.22]+[0.20]*8
mg=[0.28,0.12,0.05]+[0.03]*7   # milder bear: no revenue decline, slower growth, 24% op margin
mo=[0.30,0.26]+[0.24]*8
ba=fade([0.58,0.31,0.19,0.14,0.10,0.08,0.06,0.05,0.04,0.03]); bao=[0.33]*10
bu=[0.78,0.47,0.32,0.23,0.16,0.12,0.09,0.06,0.04,0.03]; buo=[0.36,0.38]+[0.40]*8
for lab,r,bm,bam,bum,bearset in [('r10 main',0.10,15,28,40,'harsh'),('r9',0.09,15,28,40,'harsh'),('r10 milder bear 20x',0.10,20,28,40,'mild'),
    ('r9 milder bear 20x, base 32x, bull 45x',0.09,20,32,45,'mild'),('r10 harsh bear, base 35x',0.10,15,35,45,'harsh')]:
    be=run(bg,bo,bm,r) if bearset=='harsh' else run(mg,mo,bm,r)
    bs=run(ba,bao,bam,r); bl=run(bu,buo,bum,r)
    W=.25*be+.5*bs+.25*bl
    print('%-42s bear %.0f base %.0f bull %.0f | weighted %.0f (%.0f%%) | asym %.2f:1'%(lab,be,bs,bl,W,100*(W/P-1),(bl-P)/(P-be) if P>be else 99))
# what does price require? bull-only value at 9% with 45x
print('bull alone at r=9%%, 45x: %.0f'%run(bu,buo,45,0.09))
