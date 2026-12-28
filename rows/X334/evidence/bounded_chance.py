"""Two parts of S whose treatment chances both lie under the bound of the mechanism. "Treat all" against "treat all except in S", 6,000 rows,
cell means as the outcome model. Weights and curves read the bounded chance. The node weights are ordered by the bounded chance alone
(tied), or by both the bounded chance and the chance before the bound (free). Q leaves the third set of cuts in or out. Fits with an empty
treated cell keep the mean .5 there, as the pilots do."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np
from multiprocessing import get_context
from cand import candidates
from hidden_variance import group_reach,Z
n=6000
LAWS=[(b,s,g,r) for b in(.025,.05) for s,g in(((.10,.02),(.04,.004)),((.20,.05),(.02,.002)),((.10,.05),(.04,.01))) for r in((.3,.05),(.3,.3),(.05,.3))]
def one(k):
    b,(sa,sb),(ga,gb),(ra,rb)=LAWS[k];rng=np.random.default_rng([334,12,k]);p=np.array([1-sa-sb,sa,sb]);g=np.array([.5,ga,gb]);q1=np.array([.2,ra,rb]);q0=np.array([.2,.1,.1]);tr=(p*(q1-q0))[1:].sum();O=[]
    gb_=np.maximum(g,b);h=1-gb_
    for _ in range(3000):
        S=rng.choice(3,n,p=p);A=rng.random(n)<g[S];Y=(rng.random(n)<np.where(A,q1[S],q0[S])).astype(float);m=np.array([[Y[(S==s)&(A==a)].mean() if ((S==s)&(A==a)).any() else .5 for s in range(3)] for a in(0,1)])
        ps=np.bincount(S,minlength=3)/n;psi=(ps*(m[1]-m[0]))[1:].sum();U=S>0;Q=m[A.astype(int),S];w=np.where(U,np.where(A,1/gb_[S],-1/h[S]),0);pl=np.where(U,m[1][S]-m[0][S],0)-psi;D=w*(Y-Q)+pl;v=D.var()/n;x=D-D.mean();s2=(x**2).sum();acc=(x**3).sum()/(6*s2**1.5);nu=2/max((x**4).sum()/s2**2-1/n,1e-12);row=[]
        for free in(gb_,g):
            for third in(1,0):
                ad=0
                for lev,G,F in((True,gb_,free),(False,h,1-free)):
                    at=U&(A==lev);R=group_reach(U.astype(float),G[S],np.where(at,Y,np.nan),n,Q=m[int(lev)][S] if third else None,free=F[S]);ad+=max(0,(R/Z)**2-(np.where(at,w*(Y-Q),0)**2).sum()/n**2)
                lo,hi=candidates(psi,np.sqrt(v+ad),.5,.1,.5,.1,0,acc,nu)["skew_t"];row.append(lo<=tr<=hi)
        lo,hi=candidates(psi,np.sqrt(v),.5,.1,.5,.1,0,acc,nu)["skew_t"];O.append([lo<=tr<=hi]+row)
    return LAWS[k],np.mean(O,0).round(3)
if __name__=="__main__":
    print("bound, shares, chances, treated risks | nothing added | tied order, all sets; without set 3 | free order, all sets; without set 3")
    with get_context("spawn").Pool(4) as p:
        for l,o in p.imap(one,range(len(LAWS))): print(l,o)
