import numpy as np
from dataclasses import replace
from repair import trial, fit, original
from tests.unit.test_correlated_contrast_interval import _record
from cleverly.estimators.serialize import dumps, loads
from cleverly.sensitivity._tilt_targeting import tilt_slope


def check(vals, gamma, start, scale=1., rev=False):
    w = np.ones(101)*scale
    w[-1] = 0.
    y = np.full(101, np.nan)
    y[:len(vals)] = vals
    y[-1] = 0.
    if rev:
        w, y = w[::-1], y[::-1]
    arm = _record(np.ones(101, int), y, 0., w=w)
    g = np.tile([.6, .4], (101, 1))
    pi = np.full_like(g, .01)
    t = np.full(2, gamma)
    k = tilt_slope(np.full_like(g, start), pi, t)
    nat = replace(arm, chances=(g,), response=pi, tilt=t, kappa=k)
    return np.sqrt(original(arm, nat, .05, (-1., 1.)))


for vals, gamma, start in [([], 2, .99), ([1, 1], 2, .99), ([1, 1], 2, .5),
                           ([0, 0], -2, .01), ([1, 0], 2, .99), ([1], 0, .99)]:
    v = check(vals, gamma, start)
    np.testing.assert_allclose(v, check(vals, gamma, start, 37., True), atol=1e-12)
    print(vals, gamma, start, v)
for kw in [dict(repeats=3), dict(cv_evaluation=True)]:
    from cleverly.exceptions import CapabilityError
    try:
        f = fit(cross_fit=True, n_folds=3, **kw)
    except CapabilityError as exc:
        assert "cv_evaluation=False" in str(exc) and "cv_evaluation" in kw
        print("fold report refused X53")
        continue
    t = trial(f, [2.])
    for copy in (loads(dumps(f)), fit(cross_fit=True, n_folds=3, **kw)):
        np.testing.assert_allclose(t.std_err, trial(copy, [2.]).std_err, atol=1e-12)
    print(kw, t.to_string(index=False))
from cleverly.estimators import TMLE
from unittest.mock import patch

base_fit = TMLE.fit
for kind in ("cluster", "weights", "reverse"):
    def modify(self, data, **args):
        if kind == "reverse":
            data = data.iloc[::-1].reset_index(drop=True)
        else:
            data[kind] = (np.arange(len(data))//4 if kind == "cluster"
                          else np.where(np.arange(len(data))%13, 1., 0.))
            args["id" if kind == "cluster" else kind] = kind
        return base_fit(self, data, **args)

    with patch.object(TMLE, "fit", modify):
        f = fit()
    print(kind, trial(f, [2.]).to_string(index=False))
