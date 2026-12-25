"""B5: how far a corrected MOVER interval can end inside the uncorrected one, by the correlation of the curves."""
import numpy as np
from scipy.special import expit, logit
from cleverly.inference.delta import implied_correlation, mover_ci
def lim(m, v, d):
    p = []
    for a, b in zip(m, v):
        h = 1.959964*np.sqrt(b)/(a*(1-a)); p.append((float(expit(logit(a)-h)), float(expit(logit(a)+h))))
    return mover_ci(m[0], p[0], m[1], p[1], correlation=implied_correlation(d, *v))
v = (.05**2, .1**2); d = sum(v) + 2*.5*.005
print("review's numbers", lim((.12, .12), v, d), lim((.12, .12), (v[0]+.0011, v[1]), d+.0011))
r = np.random.default_rng(1)
for n in (200, 1000, 5000):
    for lo, hi in ((-.9, -.5), (-.5, -.2), (-.2, 0), (0, .95)):
        s = []
        for _ in range(8000):
            m = r.uniform(.1, .9, 2); a, b = (q*(1-q)/n*r.uniform(1, 5) for q in m); c = r.uniform(lo, hi)
            d = a+b-2*c*np.sqrt(a*b); x = r.uniform(0, 1.5)*a
            t, o = lim(m, (a, b), d), lim(m, (a+x, b), d+x); s.append((max(o[0]-t[0], t[1]-o[1])/(t[1]-t[0]), (o[1]-o[0])/(t[1]-t[0])))
        s = np.array(s); print(f"n={n} correlation {lo}..{hi}: one end inside in {np.mean(s[:,0]>1e-9):.3f}, by at most {max(s[:,0].max(),0):.4f} of the length; shortest total length {s[:,1].min():.4f}")
