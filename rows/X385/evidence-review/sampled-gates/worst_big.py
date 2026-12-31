import os,sys; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),*os.environ.get('REPLAY','').split(':')]
import numpy as np, worst as W
rng=np.random.default_rng(3); f=[];gap=[]
for t in range(20):
    n=1000;k=13; e=rng.standard_t(5,n); se=np.exp(rng.normal(0,.2,n))*(1+.3*abs(e))
    r,fx=W.ratio(e,se,k,-1); f.append(fx)
    r,_=W.ratio(e,se,k,1); keep=np.ones(n,bool);keep[r]=0; a=se[keep].mean()/e[keep].std(ddof=1)
    # pairwise swap search from the found set
    R=list(r);better=0
    for i in range(k):
        for j in np.where(keep)[0]:
            q=keep.copy();q[R[i]]=1;q[j]=0
            better=max(better,se[q].mean()/e[q].std(ddof=1)/a-1)
    gap.append(better)
print('least ratio at a fixed point',sum(f),'of 20; best single swap gain for the largest',max(gap))
