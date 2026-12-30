"""Sequential g-computation of "always treat" when the *untreated* people hold one cost.  Its regression has a
main effect of W only, so their outcomes have a nonzero coefficient.  usage: static_gcomp.py COEF_W_IN_A"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, proto
from cleverly.learners import GLM
from cleverly.longitudinal import SequentialGComputation
b = float(sys.argv[1]); z = []
for s in range(500):
    g = np.random.default_rng(s); n = 400; w = g.uniform(size=n); a = g.binomial(1, .5 + b * (w - .5))
    y = np.where(a == 1, g.uniform(9, 11, n), 1000 * g.binomial(1, .01, n))
    if np.ptp(y[a == 0]): continue
    r = SequentialGComputation({"always": 1}, outcome_learner=GLM(family="gaussian"), q_bounds=(-100, 2000), random_state=0).fit(
        pd.DataFrame(dict(A=a, W=w, Y=y)), outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]])
    e = r.estimate; y0, rows = proto.scored(r.data, next(iter(r.fits.values())))
    z.append([bool(proto.constant_levels(r.data, next(iter(r.fits.values())))), rows[a == 0].mean(), abs(e.psi - 10) <= 1.96 * e.plugin_std_error, e.plugin_std_error])
print(b, len(z), "flagged, share of the untreated read, covers, SE:", np.mean(z, 0).round(3))
