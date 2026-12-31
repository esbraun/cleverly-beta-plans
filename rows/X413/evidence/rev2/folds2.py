"""Fold rule of rev 2 on split allocation: rows of an arm per fold k of n_v; the allocation check of X391 beside the count of 10. Linear outcome, separate update per fold and arm."""
import numpy as np
def rule(k,n):
    k,n=np.asarray(k,float),np.asarray(n,float); bad=False
    for a in (k,n-k):
        g=(a/n).mean(); bad|=a.min()<10 or ((a-1)/n**2).sum()<.8649*g*g*(1/a).sum()
    return bool(bad)
def cover(k,n,R=40000):
    r=np.random.default_rng(9); V=len(k); est=np.zeros(R); ss=np.zeros(R)
    for kv,nv in zip(k,n):
        for a in (kv,nv-kv):
            est+=r.normal(size=R)/np.sqrt(a)/V; ss+=r.chisquare(a-1,size=R)*(4.0)/nv**2/V**2   # known chance 1/2: weight 2, curve variance over the fold's rows
    return float((abs(est)<=1.96*np.sqrt(ss)).mean())
for nm,k,n in (("10/90",[10]*5+[90]*5,[100]*10),("20/80",[20]*5+[80]*5,[100]*10),("30/70",[30]*5+[70]*5,[100]*10),("40/60",[40]*5+[60]*5,[100]*10),("8/72",[8]*5+[72]*5,[80]*10),("10 of 20",[10]*10,[20]*10),("12 of 24",[12]*5,[24]*5),("50/50",[50]*10,[100]*10)):
    print(nm,"rule fires",rule(k,n),"covers",round(cover(k,n),3))
r=np.random.default_rng(3); print("random folds of 100 at chance .5: fires",np.mean([rule(np.clip(r.binomial(100,.5,10),1,99),[100]*10) for _ in range(2000)]),"; 40 rows:",np.mean([rule(np.clip(r.binomial(40,.5,5),1,39),[40]*5) for _ in range(2000)]),"; 60 rows at .3:",np.mean([rule(np.clip(r.binomial(60,.3,5),1,59),[60]*5) for _ in range(2000)]))
