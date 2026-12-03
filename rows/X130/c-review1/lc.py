import numpy as np
from scipy.special import expit
def draw(n, rng, regime=None):
    W1=rng.normal(size=n); W2=rng.binomial(1,.5,n)
    Lp=np.zeros(n); Ap=np.zeros(n); alive=np.ones(n,bool); Ls=[];As=[];gs=[];cs=[]
    for t in range(3):
        L=0.4*Lp+0.5*Ap+0.3*W1+rng.normal(size=n)
        g=expit(-0.3+0.6*L+0.4*Lp+0.8*Ap-0.3*W2)
        A=rng.binomial(1,g) if regime is None else np.full(n,regime)
        c=expit(2.5-0.4*L+0.3*A)
        C=rng.binomial(1,c) if regime is None else np.ones(n,int)
        Ls.append(L);As.append(A);gs.append(g);cs.append(c)
        alive_before=alive.copy()
        alive=alive&(C==1)
        Lp,Ap=L,A
    Y=0.5*W1+0.4*W2+sum(0.4*l+0.5*a for l,a in zip(Ls,As))+rng.normal(size=n)
    return W1,W2,Ls,As,gs,cs,alive,Y
rng=np.random.default_rng(1)
for reg,v in (("always",1),("never",0)):
    *_,Y=draw(4_000_000,rng,v); print(reg,"mean",Y.mean().round(4),"P|Y|>12",(np.abs(Y)>12).mean())
# followers
n=1000; rng=np.random.default_rng(2)
fa=[];fn=[];cen=[];ming=[]
for r in range(200):
    W1,W2,Ls,As,gs,cs,alive,Y=draw(n,rng)
    # follow always: A1..At=1 and uncensored through t-1 ... compute uncensored through node 3 and A all 1
    rngC=None
    fa.append(np.prod([As[t]==1 for t in range(3)],axis=0)[alive].sum())
    fn.append(np.prod([As[t]==0 for t in range(3)],axis=0)[alive].sum())
    cen.append(n-alive.sum())
    ming.append(min(np.prod(gs,axis=0).min(), np.prod([1-g for g in gs],axis=0).min()))
print("followers always/never at end (uncensored): mean",np.mean(fa),np.mean(fn),"min",min(fa),min(fn))
print("censored by end mean",np.mean(cen))
print("median of min cumulative g",np.median(ming))
*_,Y=draw(2_000_000,np.random.default_rng(5)); print("observed P|Y|>12",(np.abs(Y)>12).mean(), "sd",Y.std())
