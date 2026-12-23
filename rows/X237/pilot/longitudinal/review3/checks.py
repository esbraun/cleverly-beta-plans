"""(1) Share of the variance that node 1 holds for a rare outcome whose whole index is the visit-2 covariate, the most favourable case for cell 34. (2) d/K at d/(4E) = .02 for the row-limit-free laws below.
(3) What the ratio reading can see for cell 20, 2 columns against a twin of 1, on 100 clusters. (5) the weighted logistic test."""
import numpy as np
from scipy.stats import norm
z, w = np.polynomial.hermite_e.hermegauss(200); w = w / w.sum(); ex = lambda x: 1 / (1 + np.exp(-x))
for b, s in ((-5, 2.5), (-5, 1.), (-6, 2.5)):
    q = ex(b + s * z); m = w @ q; v2 = w @ (q * (1 - q)); v1 = w @ (q - m)**2; print(f"(1) index {b}+{s}z: risk {m:.3f}, node 1 share of the two fair visits' variance {2*v1/(2*v1+4*v2):.3f}")
def k(p, s): p, s = np.array(p), np.array(s); v = p*(1-p); return .02*4*min(s@p, s@(1-p))/((s@v)**2/(s@v**2))
for name, p, s in (("5% at risk .95, others .001", (.95, .001), (.05, .95)), ("10% at .97, 2% at .5, others .004", (.97, .5, .004), (.1, .02, .88)), ("20% at .98, 1% at .5, others .002", (.98, .5, .002), (.2, .01, .79))):
    d = k(p, s); e = .02*4*min(np.dot(p, s), 1-np.dot(p, s)); print(f"(2) {name}: at d/(4E) = .02, d/m {e:.4f}{' (row limit binds)' if e>.02 else ''}, d/K {d*min(1,.02/e):.3f}")
R = 40000; se = np.sqrt(2/(2*R)); print(f"(3) standard error of the ratio {se:.4f}; loss per column on 100 clusters by the formula .01, so the true ratio is about .99; P(reads past) at .99 {norm.cdf((.98-3.26*se-.99)/se):.1e}; if every column lost double (.98) {norm.cdf((.98-3.26*se-.98)/se):.4f}; the ratio read past half the time {.98-3.26*se:.3f}, a loss of {(1-(.98-3.26*se))/.01:.1f} times the formula")
# (5) The logistic test of section 5 with weights that follow the risk: its formula against d/K, at the stratum law of event_units.py (weight 5, risk .6 on 5%), d = 10, n = 4,000.
r = np.random.default_rng(238); s = r.random(4000) < .05; W = np.column_stack([np.ones(4000), r.binomial(1, .5, 4000), s, r.normal(size=(4000, 9))]); p = np.where(s, .6, .01); wt = np.where(s, 5., 1.); v = p*(1-p)
h = np.einsum("ij,jk,ik->i", W, np.linalg.inv((W*(wt*v)[:, None]).T @ W), W)*wt*v
print(f"(5) sum v h / sum v {(v*h).sum()/v.sum():.3f}, sum w v h / sum w v {(wt*v*h).sum()/(wt*v).sum():.3f} (12 columns with the intercept); event_units.txt loses .044 at this law")
