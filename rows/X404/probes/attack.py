from check import *
from unit import unit
from cleverly.estimators.serialize import dumps, loads

a = fit()
def engine(**opts):
    return LTMLE({"never": 0, "always": 1}, restricted_horizons=(2,),
                 **(OPTS | dict(random_state=40491987, n_folds=5) | opts))

def trial(label, fn):
    try:
        print(label, fn(), flush=True)
    except Exception as exc:
        print(label, type(exc).__name__, str(exc)[:100], flush=True)

def run(b):
    x = b.estimates[key]
    return show(x), show(b.rmtl("always", 2, versus="never")), x.plugin_std_error

trial("roundtrip", lambda: run(loads(dumps(a))))
trial("refit", lambda: run(engine().refit(a.data)))
trial("repeat", lambda: run(fit(repeats=3)))
trial("same", lambda: show(a.rmst("always", 2, versus="always")))
trial("multi", lambda: show(a.rmst("always", 3, versus="never")))
for label, opts in [
    ("clusters", dict(cluster=np.arange(a.n)//2)),
    ("zeros", dict(weights=np.where(np.arange(a.n)%5, 1.25, 0.))),
]:
    trial(label, lambda: run(engine().fit(replace(a.data, **opts))))

def constant():
    f = make_longitudinal_survival(n=140, seed=40491988)[0].copy()
    for col in COLS["outcome"]:
        f[col] = 0.
    f = f.fillna(0.)
    return run(engine().fit(f, **(COLS | dict(censoring=None))))
trial("constant", constant)

names = ["risk_regimen[never @ t=1]", "risk_regimen[always @ t=1]"]
for d in [1., 1+1e-10, 1+1e-7, 7., 1e-140, 1e140, 1e-180, 1e180]:
    def test():
        z, ci = unit(a, d)
        assert np.allclose(ci/d, z.plugin_interval)
        x = a._linear(dict(zip(names, (d, -d))), name=key, scale="difference",
                      support_kind="restricted_mean_difference", own_target=True)
        return show(x, 1/d), x.variance, np.round(ci/d, 7).tolist()
    trial(d, test)
    if d in (1, 7):
        trial("callback", lambda: show(a.contrast(lambda p: d*(p[0]-p[1]), names,
                                                  gradient=lambda p: np.array([d, -d])), 1/d))

from cleverly.longitudinal.estimator import _refit_bound, _fitted_replay_matches
trial("replay", lambda: _fitted_replay_matches(
    a, a.repeats[0], _refit_bound(a, a.repeats[0], a.config.g_bounds)))
trial("limit", lambda: run(fit(g_bounds=(.2, .8))))
