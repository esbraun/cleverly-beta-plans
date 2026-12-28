"""The added variance of a contrast that is a mean over repeated splits, as a learned rule's is. Each of 5 splits compares "treat all" with
"treat all except in S_m", where S_m is S without a random share of its cells. Known mechanism, cell means as the outcome model. The truth is
the mean of the splits' own contrasts. Rules on the averaged curve: none = nothing added; roots = (mean of the splits' sqrt(T_m))^2, the
rule; first = the first split's T alone. Printed: laws under .93, under .92, lowest; the SE factor. Arguments: laws, draws, seed."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from multiprocessing import get_context
from cand import candidates
from hidden_variance import group_reach,Z
def one(a):
    s,R,seed=a;rng=np.random.default_rng([seed,s,14]);n=int(rng.choice([1000,3000,6000]));K=6;ps=rng.choice([.005,.01,.03],K);p=np.r_[1-ps.sum(),ps];g=np.r_[.5,rng.choice([.05,.1,.3,.6],K)];q=10**rng.uniform(-2.3,-.1,(2,K+1));keep=rng.choice([.4,.7,.9]);O=[];F=[]
    for _ in range(R):
        S=rng.choice(K+1,n,p=p);A=(rng.random(n)<g[S]).astype(int);Y=(rng.random(n)<q[A,S]).astype(float);C=np.array([np.bincount(S[A==b],minlength=K+1) for b in(0,1)]);E=np.array([np.bincount(S[A==b],Y[A==b],minlength=K+1) for b in(0,1)]);m=np.divide(E,C,out=np.full(E.shape,.5),where=C>0);h=np.where(A==1,g[S],1-g[S]);D=0;tr=0;T=[]
        for j in range(5):
            on=np.r_[False,rng.random(K)<keep]
            if not on.any(): on[1]=True
            U=on[S];tr+=(p*(q[1]-q[0]))[on].sum()/5;w=np.where(U,(2*A-1)/h,0);D=D+(w*(Y-m[A,S])+np.where(U,m[1][S]-m[0][S],0))/5;t=0
            for b in(0,1): at=U&(A==b);t+=max(0.,(group_reach(U.astype(float),g[S] if b else 1-g[S],np.where(at,Y,np.nan),n,Q=m[b][S])/Z)**2-(np.where(at,w*(Y-m[A,S]),0)**2).sum()/n**2)
            T.append(t)
        psi=D.mean();x=D-psi;s2=(x**2).sum();v=s2/n/n
        if not v>0: continue
        acc=(x**3).sum()/(6*s2**1.5);nu=2/max((x**4).sum()/s2**2-1/n,1e-12);ad=(0,np.sqrt(T).mean()**2,T[0]);O.append([(lambda i:i[0]<=tr<=i[1])(candidates(psi,np.sqrt(v+t),.5,.1,.5,.1,0,acc,nu)["skew_t"]) for t in ad]);F.append([np.sqrt(1+t/v) for t in ad])
    return [s,n,len(O)/R,*np.mean(O,0),*np.mean(F,0)]
if __name__=="__main__":
    L,R,seed=map(int,sys.argv[1:4]);N=["none","roots","first"]
    with get_context("spawn").Pool(4) as p: T=pd.DataFrame(p.map(one,[(s,R,seed) for s in range(L)],chunksize=2),columns=["law","n","ok",*N,*["f_"+x for x in N]])
    print(len(T),"laws");[print("%-6s %d, %d, %.3f | SE factor %.2f, %.2f"%(x,(T[x]<.93).sum(),(T[x]<.92).sum(),T[x].min(),T["f_"+x].median(),T["f_"+x].quantile(.95))) for x in N]
