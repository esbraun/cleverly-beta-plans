# One-sided 99% Clopper-Pearson pass probabilities for B2C (R=3200, ceiling 0.075), and the joint
# probability of its two gates on the same fits (m=2 rows nested in m=4, bivariate simulation).
import numpy as np
from scipy.stats import beta, binom
def up(k,R): return np.where(k==R,1.0,beta.ppf(0.99,k+1,R-k))
def p_upper(R,c,p):
    k=np.arange(R+1); return binom.pmf(k,R,p)[up(k,R)<=c].sum()
R=3200; k=np.arange(R+1); kmax=k[up(k,R)<=.075].max(); print("largest passing k",kmax, kmax/R)
for p in (0.0467,0.0487,0.05,0.055,0.06,0.0613,0.065):
    print(f"B2C R=3200 at {p}: {p_upper(R,.075,p):.5f}")
# joint: draw per-replicate indicators with rates p2 (m=2), p4 (m=4), overlap chosen as worst case (independent) and nested-ish
rng=np.random.default_rng(1)
for p2,p4 in ((0.05,0.05),(0.0487,0.0467),(0.06,0.06)):
    a=rng.binomial(R,p2,200000)<=kmax; b=rng.binomial(R,p4,200000)<=kmax
    print(f"joint (independent) at {p2},{p4}: {np.mean(a&b):.5f}")
