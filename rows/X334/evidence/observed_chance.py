"""The chance to be observed in the order of the node weights, when outcomes are missing and the chance depends on the treatment. "Treat all"
against "treat all except in S", S in three parts, known mechanisms, cell means as the outcome model. Four orders of the first set:
level = the chance at the group's own level a (the rule); taken = the chance at the treatment that each unit took; out = the chance is left
out for the whole group; out2 = the same, and the cuts over followers by their full weight (set 2) are read at this last node too.
"none" adds nothing. Printed per rule: laws under .93, under .92, lowest coverage; median and 95% point of the mean SE factor over the laws.
Arguments: laws, draws, seed."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from multiprocessing import get_context
from cand import candidates
from hidden_variance import group_reach,Z
def one(a):
    s,R,seed=a;rng=np.random.default_rng([seed,s,13]);n=int(rng.choice([1000,3000,6000]));ps=rng.choice([.01,.03,.08,.2],3);p=np.r_[1-ps.sum(),ps];g=np.r_[.5,rng.choice([.05,.1,.3,.6],3)]
    r=rng.choice([.1,.3,.6,.95],(2,4));q=10**rng.uniform(-2.3,-.1,(2,4));tr=(p*(q[1]-q[0]))[1:].sum();O=[];F=[]
    for _ in range(R):
        S=rng.choice(4,n,p=p);A=(rng.random(n)<g[S]).astype(int);seen=rng.random(n)<r[A,S];Y=(rng.random(n)<q[A,S]).astype(float);m=np.array([[Y[(S==k)&(A==b)&seen].mean() if ((S==k)&(A==b)&seen).any() else .5 for k in range(4)] for b in(0,1)])
        U=S>0;h=np.where(A==1,g[S],1-g[S]);w=np.where(U&seen,(2*A-1)/h/r[A,S],0);D=w*(Y-m[A,S])+np.where(U,m[1][S]-m[0][S],0);psi=np.where(U,m[1][S]-m[0][S],0).mean();x=D-psi;v=(x**2).sum()/n/n
        if not v>0: continue
        s2=(x**2).sum();acc=(x**3).sum()/(6*s2**1.5);nu=2/max((x**4).sum()/s2**2-1/n,1e-12);ad=dict.fromkeys(("none","level","taken","out","out2"),0.)
        for b in(0,1):
            gb=g[S] if b else 1-g[S];at=U&(A==b)&seen;y=np.where(at,Y,np.nan);V=(np.where(at,w*(Y-m[A,S]),0)**2).sum()/n**2;M=U.astype(float);H=np.where(at,1/gb/r[b,S],0);k=dict(mass=M,y=y,n=n,Q=m[b][S])
            for nm,x_ in(("level",group_reach(g=gb*r[b,S],**k)),("taken",group_reach(g=gb*r[A,S],**k)),("out",group_reach(g=gb,**k)),("out2",group_reach(g=gb,H=H,last=m[A,S],**k))): ad[nm]+=max(0.,(x_/Z)**2-V)
        O.append([(lambda i:i[0]<=tr<=i[1])(candidates(psi,np.sqrt(v+t),.5,.1,.5,.1,0,acc,nu)["skew_t"]) for t in ad.values()]);F.append([np.sqrt(1+t/v) for t in ad.values()])
    return [s,n,len(O)/R,*np.mean(O,0),*np.mean(F,0)]
if __name__=="__main__":
    L,R,seed=map(int,sys.argv[1:4]);N=["none","level","taken","out","out2"]
    with get_context("spawn").Pool(4) as p: T=pd.DataFrame(p.map(one,[(s,R,seed) for s in range(L)],chunksize=2),columns=["law","n","ok",*N,*["f_"+x for x in N]])
    print(len(T),"laws");[print("%-6s %d, %d, %.3f | SE factor %.2f, %.2f"%(x,(T[x]<.93).sum(),(T[x]<.92).sum(),T[x].min(),T["f_"+x].median(),T["f_"+x].quantile(.95))) for x in N]
    print(T.sort_values("out2").head(4).round(3).to_string())
