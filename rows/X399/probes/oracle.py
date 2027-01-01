from unittest.mock import patch
from repair import trial, fit, _hidden
from cleverly.sensitivity.missingness import missingness_tilt

# Conditional witness. Two successes in two responses under Bernoulli(.18).
def mean(p, r):
    return r*p + (1-r)*p*7.38905609893065/(1-p+p*7.38905609893065)


ref = mean(.05, .9)
obs = .9*ref + .1*mean(.18, .01)
truth = dict(par=obs-ref, paf=1-ref/obs)
reach = _hidden._reach


def known(order, mass, y, alpha, value=None, **kw):
    import numpy as np
    seen = y[np.isfinite(y)]
    if kw.get("exact") and value != 0 and (seen == 1).sum() >= 2:
        old = _hidden.hazard_bound
        with patch.object(_hidden, "hazard_bound",
                          lambda n, a: .82 if n == 2 else old(n, a)):
            return reach(order, mass, y, alpha, value, **kw)
    return reach(order, mass, y, alpha, value, **kw)


f = fit()
with patch.object(_hidden, "withhold_tilt", return_value=False):
    slope = missingness_tilt(f, [2.]).to_frame()
with patch.object(_hidden, "_reach", known):
    oracle = trial(f, [2.])
for name, table in zip(("slope", "known", "max"), (slope, oracle, trial(f, [2.]))):
    for row in table.itertuples():
        t = truth[row.estimand]
        print(name, row.estimand, *(round(x, 7) for x in
              (t, row.psi, row.std_err, row.ci_lower, row.ci_upper)),
              row.ci_lower <= t <= row.ci_upper)
# Independent check of propagating the true movement through the whole ratio.
at_one = .9*ref + .1
print("true moves", at_one-obs, ref/obs-ref/at_one)
