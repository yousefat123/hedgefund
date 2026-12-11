import numpy as np
price=166.38; dil=440.3; netcash=4037; rate=0.09; tg=0.03
rev0=17061; fcfm0=1080/17061
def dcf(fcfs, nc=netcash):
    pv=sum(f/(1+rate)**(i+1) for i,f in enumerate(fcfs))
    tv=fcfs[-1]*(1+tg)/(rate-tg)/(1+rate)**len(fcfs)
    return (pv+tv+nc)/dil
# reverse DCF: constant 10y growth on base FCF
def rdcf(base):
    lo,hi=-0.2,0.6
    for _ in range(200):
        g=(lo+hi)/2
        v=dcf([base*(1+g)**(i+1) for i in range(10)])
        lo,hi=(g,hi) if v<price else (lo,g)
    return g
print("Reverse DCF implied 10y FCF growth: post-SBC base 1080:",round(rdcf(1080)*100,1),"% ; as-reported base 2203:",round(rdcf(2203)*100,1),"% ; FY25 reported 1826:",round(rdcf(1826)*100,1),"%; FY25 postSBC 775:",round(rdcf(775)*100,1))
hist_fcfsh=0.100; hist_rev=0.260; hist_rev_org=0.244; hist_postsbc=(775/261)**0.5-1
print("hist: FCF/sh CAGR 10.0%, rev CAGR 26.0% (24.4 org), post-SBC FCF CAGR FY23-25",round(hist_postsbc*100,1))
# scenarios
S={
 'bear':dict(g=[.10,.09,.08,.07,.06,.055,.05,.045,.04,.035],m=[.060,.060,.060,.060,.060,.060,.060,.060,.060,.060],mult3=20,mult5=18,w=.25),
 'base':dict(g=[.20,.17,.15,.13,.11,.10,.09,.08,.07,.06],m=[.072,.082,.092,.10,.108,.114,.12,.124,.128,.13],mult3=30,mult5=28,w=.50),
 'bull':dict(g=[.24,.21,.18,.15,.13,.11,.10,.09,.08,.07],m=[.078,.095,.11,.125,.135,.145,.15,.16,.165,.17],mult3=None,mult5=None,w=.25),
}
# current forward multiple: EV / base-yr1 FCF (bull multiple holds near current)
ev=price*dil-netcash
base_f1=rev0*(1+S['base']['g'][0])*S['base']['m'][0]
cur_fwd=ev/base_f1
print("EV",round(ev),"base yr1 FCF postSBC",round(base_f1),"current fwd EV/FCF(post-SBC)",round(cur_fwd,1))
S['bull']['mult3']=round(cur_fwd); S['bull']['mult5']=round(cur_fwd*0.85)
out={}
for k,s in S.items():
    rev=rev0; f=[]; revs=[]
    for g,m in zip(s['g'],s['m']):
        rev*=1+g; revs.append(rev); f.append(rev*m)
    # leg B
    B=dcf(f)
    # leg A: PV(FCF1-3)+PV(EV3)+net cash
    def legA(yr,mult):
        pvf=sum(f[i]/(1+rate)**(i+1) for i in range(yr))
        ev_t=f[yr-1]*mult
        return (pvf+ev_t/(1+rate)**yr+netcash)/dil, (ev_t+netcash+sum(f[:yr]))/dil
    A3,T3A=legA(3,s['mult3']); A5,T5A=legA(5,s['mult5'])
    # B target at yr: value of remaining DCF at that year + net cash + cum FCF
    def tgtB(yr):
        rem=f[yr:]
        pv=sum(x/(1+rate)**(i+1) for i,x in enumerate(rem)); tv=rem[-1]*(1+tg)/(rate-tg)/(1+rate)**len(rem)
        return (pv+tv+netcash+sum(f[:yr]))/dil
    val=(A3+B)/2
    out[k]=dict(A=A3,B=B,val=val,w=s['w'],T3A=T3A,T5A=T5A,T3B=tgtB(3),T5B=tgtB(5))
    print(k,"rev yr3",round(revs[2]),"yr5",round(revs[4]),"FCF yr1/3/5/10",[round(f[i]) for i in (0,2,4,9)],"mult3/5",s['mult3'],s['mult5'],
          "| A(yr3 exit, PV today) %.1f B(DCF) %.1f scenario %.1f"%(A3,B,val))
wv=sum(o['val']*o['w'] for o in out.values())
print("Weighted",round(wv,1),"vs price",price,"->",round((wv/price-1)*100,1),"%")
bear,bull=out['bear']['val'],out['bull']['val']
print("bear above price?",bear>price,"; asymmetry",round((bull-price)/(price-bear),2) if price>bear else "n/a")
print("Legs: bear A %.1f B %.1f ; any bear leg > price? %s"%(out['bear']['A'],out['bear']['B'],out['bear']['A']>price or out['bear']['B']>price))
print("Targets (value/share at date, from today's price, annualised):")
for k,o in out.items():
    for lab,v,yr in (("A3",o['T3A'],3),("B3",o['T3B'],3),("A5",o['T5A'],5),("B5",o['T5B'],5)):
        print(" ",k,lab,round(v,1),"ann %.1f%%"%(((v/price)**(1/yr)-1)*100))
    print("  avg3 %.1f ann %.1f%% | avg5 %.1f ann %.1f%%"%((o['T3A']+o['T3B'])/2,(((o['T3A']+o['T3B'])/2/price)**(1/3)-1)*100,(o['T5A']+o['T5B'])/2,(((o['T5A']+o['T5B'])/2/price)**(1/5)-1)*100))
# sensitivity: weights 
for wts in [(.35,.5,.15),(.25,.5,.25)]:
    print("weights",wts,round(sum(w*out[k]['val'] for w,k in zip(wts,('bear','base','bull'))),1))
# pass price: weighted>=+15% and asymmetry>=2 (values fixed)
import itertools
def metr(p):
    w=wv/p-1; a=(bull-p)/(p-bear) if p>bear else 99
    return w,a
best=None
for p in np.arange(40,200,0.25):
    w,a=metr(p)
    if w>=0.15 and a>=2: best=p
print("Max price meeting +15% & 2:1:",best, "(vs price %.2f, %.1f%% away)"%(price,(best/price-1)*100 if best else 0))
# Reverse-DCF w/ pre-SBC reported: sensitivity of base DCF to discount rate 8%
