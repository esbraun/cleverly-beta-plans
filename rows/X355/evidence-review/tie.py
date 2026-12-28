"""How often the signed terms of a fitted tilt cancel exactly, on counts only.
Multinomial counts, marginal treatment learner, integer odds; B1's law, and a law with weaker group contrast."""
import numpy as np
rng=np.random.default_rng(0)
d=np.array([1,3,2])
for n in (100,300,1000,2000,10000):
    R=200000
    n0=rng.binomial(n,.5,R); c1=rng.binomial(n0,.5); m=n-n0
    a=rng.multinomial(1,[.1,.1,.8],0) if 0 else None
    x0=rng.binomial(m,.1); x1=rng.binomial(m-x0,.1/.9); x2=m-x0-x1
    S0=(n0-c1)+3*c1; S=S0+x0+3*x1+2*x2
    print(n,"exact ties",np.mean(n*S0==n0*S),"(also needs level 2 used:",np.mean(x2>0),")")
