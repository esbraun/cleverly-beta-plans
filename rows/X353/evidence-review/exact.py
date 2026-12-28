from math import sqrt,log,exp
import numpy as np
from scipy.stats import binom,betabinom,poisson
h=lambda m:1-.025**(1/m) if m else 1.; z=1.959964
# B1: 25k sites of 20 (hazard d, intraclass correlation rho) + 475k single patients with hazard 0
print("B1: P(no event), hidden error, reach with one cut, reach with cluster cuts")
for k,d in ((1,.10),(10,.01)):
    big,small=25*k,475*k; N=20*big+small
    err=20*big*d/N; m=big+small
    one=max(h(m), z*sqrt(h(m)*(1-h(m))*(400*big+small))/N)
    cut=max(one,h(big)*20*big/N)
    for rho in (1,.5,.2,.1,.05,0):
        if rho==1: p0=(1-d)**big
        elif rho==0: p0=(1-d)**(20*big)
        else:
            s=1/rho-1; p0=betabinom.pmf(0,20,d*s,(1-d)*s)**big
        print(k,d,"icc",rho,"P0 %.4f err %.4f one %.4f cluster cut %.4f"%(p0,err,one,cut))
# largest miss over the hazard of the big sites, by icc
print("B1: worst P(no event) over d at which the error passes the reach")
for rho in (1,.5,.2,.1,.05):
    best=(0,0);bc=(0,0)
    big,small=25,475;N=975;one=z*sqrt(h(500)*(1-h(500))*(400*big+small))/N;cut=max(one,h(big)*500/N)
    for d in np.linspace(.005,.9,400):
        s=1/rho-1 if rho<1 else 0
        p0=(1-d)**big if rho==1 else betabinom.pmf(0,20,d*s,(1-d)*s)**big
        e=500*d/N
        if e>one*(1+1e-9):best=max(best,(p0,d))
        if e>cut*(1+1e-9):bc=max(bc,(p0,d))
    print(rho,"one cut %.4f at %.3f"%best,"cluster cut %.4f at %.3f"%bc)
# M1
print("M1")
rng=np.random.default_rng(5);D=400000
def static(N,groups,D=D):
    # groups: (rows, chance, hazard); returns miss prob today, one limit, cuts by weight
    T=np.column_stack([rng.binomial(r,g,D) for r,g,d in groups]);Y=np.column_stack([rng.binomial(T[:,j],groups[j][2]) for j in range(len(groups))])
    ok=Y.sum(1)==0;T=T[ok];err=sum(r*d for r,g,d in groups)/N
    w=np.array([1/g for _,g,_ in groups]);M=np.array([r for r,_,_ in groups])/N;o=np.argsort(-w)
    H=np.vectorize(h)
    cumT=np.cumsum(T[:,o],1);cumM=np.cumsum(M[o]);cumC=np.cumsum(T[:,o]*w[o],1)/N
    r=(H(cumT)*np.maximum(cumM,cumC));m=T.sum(1);hh=H(m);p=np.minimum(hh,.5)
    v0=z*np.sqrt(hh*(1-hh)*(T*w**2).sum(1))/N; v1=z*np.sqrt(p*(1-p)*(T*w**2).sum(1))/N
    kish=(T*w).sum(1)**2/np.maximum((T*w**2).sum(1),1e-9)
    f=lambda R:(err>R).sum()/D
    return dict(P0=ok.mean(),err=err,today=f(v0),onecut=f(np.maximum(v1,r[:,-1])),rule=f(np.maximum(v1,r.max(1))),shortfall=float(np.median((err/np.maximum(v1,r.max(1)))[err>np.maximum(v1,r.max(1))])) if (err>np.maximum(v1,r.max(1))).any() else 0,kish20=(kish>=20).mean())
print("report law",static(8000,[(80,.003,.8),(7920,.05,.006)]))
print("same, treated high-risk x4",static(8000,[(80,.012,.8),(7920,.05,.006)]))
print("static swapped at one node",static(2000,[(1000,.004,.4),(1000,.3,0.)]))
# M2 opposing order
print("M2")
a=(9800,.01,.001,0.);b=(200,.02,.2,.4);N=1e4
def pol(order,groups,N,D=D):
    T=np.column_stack([rng.binomial(r,g,D) for r,g,q,d in groups]);Y=np.column_stack([rng.binomial(T[:,j],groups[j][3]) for j in range(len(groups))])
    ok=Y.sum(1)==0;T=T[ok];err=sum(r*q*d for r,g,q,d in groups)/N
    w=np.array([q/g for _,g,q,_ in groups]);M=np.array([r*q for r,g,q,_ in groups])/N;key=dict(right=w,inverse=np.array([1/x[1] for x in groups]),one=np.ones(len(groups)))[order]
    m=T.sum(1);H=np.vectorize(h);p=np.minimum(H(m),.5);R=z*np.sqrt(p*(1-p)*(T*w**2).sum(1))/N
    for c in np.unique(key):
        s=key>=c;R=np.maximum(R,H(T[:,s].sum(1))*np.maximum(M[s].sum(),(T[:,s]*w[s]).sum(1)/N))
    return "P0 %.4f err %.5f miss %.4f (given no event %.3f)"%(ok.mean(),err,(err>R).sum()/D,(err>R).mean())
laws=dict(report=((9800,.01,.001,0.),(200,.02,.2,.4)),unequal=((1000,.004,.3,.3),(1000,.06,.003,.002)),swapped=((1000,.3,.6,0.),(1000,.004,.15,.4)),opposing=((1000,.02,.003,0.),(1000,.03,.4,.08)),opposing2=((1000,.05,.02,0.),(1000,.1,.6,.03)),opp3=((1800,.03,.003,0.),(200,.05,.5,.25)),opp4=((1950,.03,.02,0.),(50,.06,.6,.6)))
for k,g in laws.items():
    for o in ("right","inverse","one"): print(k,o,pol(o,g,sum(x[0] for x in g)))
# m1
print("m1",np.sum((np.array([1,0])+np.array([1,0]))**2),np.sum((np.array([1,0])+np.ones(2)/sqrt(2))**2))
