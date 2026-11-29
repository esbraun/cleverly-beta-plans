import numpy as np
from scipy.stats import norm
law = np.array([0]*9+[1]*6+[2]*6+[3]*6)
iie = 4  # S: theta11 theta10 theta00 ide iie ...
c = 0.572
s1, s2, s3 = np.sqrt(c/4000), np.sqrt(c/16000), np.sqrt(c/12000)
zF = norm.ppf(1-0.005/27); z1 = norm.ppf(0.995)
rng = np.random.default_rng(7)
def err(n):
    return np.sqrt(.5)*rng.normal(size=(n,4))[:,law] + np.sqrt(.5)*rng.normal(size=(n,27))
def run(ratio, n=200_000):
    t = np.ones(27); t[iie] = ratio
    one = s1*err(n); more = s3*err(n)
    x1 = t+one; x2 = t+(one+3*more)/4
    d1 = np.abs(x1-1)
    conf1 = (d1 > zF*s1).any(1)
    zone = (d1 > z1*s1) & (d1 <= zF*s1)
    fl = np.zeros((n,4),bool)
    for k in range(4): fl[:,k] = zone[:,law==k].any(1)
    conf2 = ((np.abs(x2-1) > zF*s2) & fl[:,law]).any(1)
    trig = fl.any(1)
    return 1-(conf1|conf2).mean(), trig.mean()
print("zF", zF, zF*s1, z1*s1, zF*s2)
for r in (1.0,.97,.96,.95): print(r, run(r))
