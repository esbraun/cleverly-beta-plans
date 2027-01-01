"""Run with the patched source first, then the library tests on PYTHONPATH."""
from check import fit, convert, np, replace, key, OPTS, LTMLE
from cleverly.inference import Transform, interval_reference
from cleverly.inference.results import transform_estimate
from cleverly.estimators.serialize import dumps, loads, save, load
from tempfile import TemporaryDirectory
from pathlib import Path
from cleverly.longitudinal.estimator import _refit_bound, _fitted_replay_matches

def close(x, y):
    np.testing.assert_allclose(x, y, rtol=2e-11, atol=2e-13, equal_nan=True)

def compare(x, y, d, pair=True):
    assert x.interval_scale == y.interval_scale and x.inference == y.inference
    assert x._unit == 1 and y._unit == (d if pair else 1)
    assert (y.components is not None) == pair
    if pair:
        left, right = y.components
        close(y.psi / d, left.psi - right.psi)
        close(y.influence_curve / d, left.influence_curve - right.influence_curve)
        close([left.psi, right.psi], [a.psi for a in x.components])
    close(y.psi/d, x.psi)
    close(y.influence_curve/d, x.influence_curve)
    close(y.variance/d**2, x.variance)
    close(y._added/d**2, x._added)
    close(np.array(y.plugin_interval)/d, x.plugin_interval)
    close(y._plugin_wald_test(.1*d).pvalue, x._plugin_wald_test(.1).pvalue)
    for explicit in (False, True) if pair else (False,):
        def moved(z, scale):
            c = z.components if explicit else None
            p = z.psi if explicit else .1*scale
            r = interval_reference(z, level=.9, psi=p, std_error=.2*scale, components=c)
            return np.array([r.lower, r.upper])/scale
        close(moved(x, 1), moved(y, d))

def check(a, b, d):
    x, y = (r.estimates[key] for r in (a, b))
    compare(x, y, d)
    compare(x, replace(y, name="copy", support=y.support,
                       components=tuple(replace(e) for e in y.components)), d)
    compare(x, loads(dumps(b)).estimates[key], d)
    with TemporaryDirectory() as folder:
        compare(x, load(save(b, Path(folder)/"fit")).estimates[key], d)
    compare(x, b.rmst("always", 2*d, versus="never", name="new"), d)
    compare(a.rmtl("never", 2, versus="always"),
            b.rmtl("never", 2*d, versus="always"), d)
    t = Transform("twice", lambda p: 2*p, lambda p: p/2, lambda p: 2.)
    compare(transform_estimate(x, t), transform_estimate(y, t), d, False)
    for bounds in (a.config.g_bounds, (.3, .7)):
        def replay(r):
            draw = r.repeats[0]
            z = _refit_bound(r, draw, bounds)
            if bounds == r.config.g_bounds:
                assert _fitted_replay_matches(r, draw, z)
            return z.estimates[key]
        compare(replay(a), replay(b), d)
    print("single, copies, roundtrip, on demand, transform, replay", d, flush=True)

a = fit()
for d in (7., 1/7, 1e-17, 1e17):
    check(a, convert(a, d), d)
for repeats in (1, 3):
    def refit(d):
        engine = LTMLE({"never": 0, "always": 1}, restricted_horizons=(2*d,),
                       **(OPTS | dict(random_state=40491987, n_folds=5, repeats=repeats)))
        return engine.refit(replace(a.data, time_grid=(d, 2*d)))
    u, v = refit(1), loads(dumps(refit(7)))
    compare(u.estimates[key], v.estimates[key], 7, repeats == 1)
    for left, right in zip(u.repeats, v.repeats, strict=True):
        compare(left.estimates[key], right.estimates[key], 7)
    print("refit, draws and report", repeats)
