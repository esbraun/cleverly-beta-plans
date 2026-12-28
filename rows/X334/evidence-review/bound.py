"""Blocker 2: how far the largest hidden error can pass the plan's reach. m followers with full weights w_1 >= ... >= w_m, all with outcome 0.
True bound: max of sum w p over risks p with prod(1 - p) >= .025. Reach: max over prefixes of (1 - .025^(1/j)) sum_{i<=j} w_i.
Worst profile: 1/q(j) is about j/C + 1/2, so with the reach at 1 the weights are 1/C each and one of 1/C + 1/2; the ratio tends to 1.22."""
import numpy as np
C=-np.log(.025)
def sup(w): # water-filling: 1 - p = lam / w where w > lam, with sum log(w / lam) = C
    w=np.sort(w)[::-1];k=np.arange(1,len(w)+1);lam=np.exp((np.cumsum(np.log(w))-C)/k);u=np.max(np.where(w>=lam,k,0));return (w[:u]-lam[u-1]).sum()
def reach(w): w=np.sort(w)[::-1];j=np.arange(1,len(w)+1);return np.max((1-.025**(1/j))*np.cumsum(w))
j=np.arange(1,101.);g=1/(1+np.exp(-np.random.default_rng(0).normal(size=400)))
P={"equal":np.ones(100),"1/i (the report)":1/j,"i^-.5":j**-.5,"exp(-i/10)":np.exp(-j/10),"half 1, half .5":np.r_[np.ones(50),np.full(50,.5)],"1/g, g uniform .05 to .95":1/np.linspace(.05,.95,100),"tilt x2, normal score":(2*g/(2*g+1-g)-g)/g}
for m in(5,20,100,10000): P[f"worst, m {m}"]=np.r_[1/C+.5,np.full(m-1,1/C)]
for k,w in P.items(): print("%-28s %.4f"%(k,sup(w)/reach(w)))
rng=np.random.default_rng(1);print("largest of 100,000 random profiles %.4f"%max(sup(w)/reach(w) for w in (np.exp(rng.normal(0,rng.uniform(0,3),rng.integers(1,60))) for _ in range(100000))))
