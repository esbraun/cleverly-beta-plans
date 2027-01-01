"""Run with the reviewed library and its tests on PYTHONPATH."""
from dataclasses import replace
import inspect
import warnings
from unittest.mock import patch

import numpy as np
import pytest
from scipy.stats import norm

import cleverly
from cleverly.inference import _hidden, influence, results
from cleverly.inference.multiplier import median_bands, simultaneous_bands
from cleverly.inference.results import median_covariance
from tests.unit import test_hidden_flag as flag
from tests.unit import test_hidden_variance_refits as refits
from tests.unit.test_policy_ratio_interval import _paf

print(cleverly.__file__)
z = norm.isf(.025)
u = (5 / 11 / z)**2
f = u * (1 - np.sqrt(.025))**2
print("empty, followed", u, f)
for numerator in (2.5, .3125, .875, 1, 52):
    print(numerator, u + max(0, f - numerator / 121))


def fit_check():
    fit = _paf(True, 3)
    names = ["par", "paf"]
    draws = fit._draws_of(names, "covariance()")
    raw = median_covariance(draws, names, cluster=fit.data.cluster)
    joint = fit.covariance(names)
    band = median_bands(draws, {k: fit[k] for k in names}, band_scale="identity",
                        n_replicates=500, random_state=27163)
    direct = simultaneous_bands({k: fit[k] for k in names}, band_scale="identity",
                                n_replicates=500, random_state=27163)
    for i, k in enumerate(names):
        item = fit[k]
        m = item.leverage.multiplier
        b = item._split_base / m
        c = np.median([d[k].variance + d[k]._added + (d[k].psi-item.psi)**2 for d in draws])
        lo, hi = band.bands[k]
        width_var = ((hi-lo)/2/band.critical_value)**2
        lower, upper = direct.bands[k]
        np.testing.assert_allclose((upper-lower)/2/direct.critical_value, item.std_error, rtol=1e-11)
        print(k, "m B C V single raw joint band", m, b, c, item.variance,
              fit.covariance([k])[0, 0], raw[i, i], joint[i, i], width_var)
        assert item.variance == fit.covariance([k])[0, 0]
        np.testing.assert_allclose([c+(m-1)*b, raw[i, i]*m, width_var],
                                   [item.variance, joint[i, i], item.variance], rtol=1e-11)


fit_check()
from tests.unit import test_adaptive_iptw_repeats as repeats


def reduced(form):
    with pytest.MonkeyPatch.context() as mp:
        refits.test_reduced_keys(mp, form)


checks = {"new": flag.test_adaptive_weighted_credit, "prefix": flag.test_adaptive_prefixes}
for form in ("one_step", "targeted"):
    checks[form] = lambda form=form: reduced(form)
for mode in ("stochastic", "strata", "weight", "scaled", "cluster", "constant", "none"):
    checks[mode] = lambda mode=mode: refits.test_policy_replay(mode)
for rep in (1, 5):
    checks[str(rep)] = lambda rep=rep: repeats.test_shared_follower_difference(rep)

credit = "np.sum((weights * residual) ** 2)"
faults = {
    "control": (credit, credit),
    "omit": (credit, "np.sum(residual**2)"),
    "linear": (credit, "np.sum(weights * residual**2)"),
    "pooled": (credit, "np.sum(weights * residual)**2"),
    "sum policies": (" - zero.load", " + zero.load"),
    "swap": ("pop = one.population", "one, zero = zero, one\n    pop = one.population"),
    "owners": ("((one, 1), (zero, -1))", "((zero, 1), (one, -1))"),
    "unfloored": ("max(0.0, (reach / total / z) ** 2 - credit)", "(reach / total / z) ** 2 - credit"),
}
source = inspect.getsource(_hidden.adaptive_variance)
for label, (old, new) in faults.items():
    assert source.count(old) == 1
    scope = vars(_hidden).copy()
    exec(source.replace(old, new), scope)
    fn = scope["adaptive_variance"]
    failures = []
    with patch.object(_hidden, "adaptive_variance", fn), patch.object(influence, "adaptive_variance", fn):
        for name, check in checks.items():
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    check()
            except AssertionError:
                if label == "control":
                    raise
                failures.append(name)
    print(label, "failed", failures)


original = results._difference_of_means


def reversed_pair(*args):
    item = original(*args)
    if item._adaptive_pair is None:
        return item
    return replace(item, _adaptive_pair=item._adaptive_pair[::-1])


with patch.object(results, "_difference_of_means", reversed_pair):
    for rep in (1, 5):
        try:
            repeats.test_shared_follower_difference(rep)
        except AssertionError as error:
            import traceback
            print("reversed stored pair failed", rep, traceback.extract_tb(error.__traceback__)[-1].lineno)
        else:
            print("reversed stored pair passed", rep)
