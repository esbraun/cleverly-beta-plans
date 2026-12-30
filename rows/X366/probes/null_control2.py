"""Rev 2 null control: in-sample fits, retarget and bootstrap. Same use as null_control.py.

python null_control2.py OUT.json START STOP    (from the root of the checkout to test)
python null_control.py MAIN.json TRIAL.json    (compare)
"""
import json, os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from routes import *
out = {}
def record(key, call):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            v = [float(q) for q in call()]
            out[key] = v if np.isfinite(v).all() else "nan"
        except Exception as x:
            out[key] = f"{type(x).__name__}: {str(x)[:45]}"
one = lambda r: r.single() if hasattr(r, "single") else r
for seed in range(int(sys.argv[2]), int(sys.argv[3])):
    rng = np.random.default_rng(seed); n = 60
    d = frame(np.arange(40), seed=seed).iloc[:n].reset_index(drop=True)
    d["V"] = rng.integers(0, 2, n) * 1.0
    d["wt"] = np.where(rng.uniform(size=n) < (0.2, 0.7, 0.85)[seed % 3], 0.0, rng.uniform(0.5, 2, n))
    for a in ("ate", "att", "atc", "ey_obs"):
        kw = dict(estimands=(a,), random_state=seed, g_bounds=(.05, .95))
        def fit(frame_, **more):
            return one(go(frame_, **(kw | more)))
        record(f"in-sample {seed} {a}", lambda: [q for e in fit(d, cross_fit=False).estimates.values() for q in (e.psi, e.variance)])
        for ts, cv in itertools.product(("pooled", "fold"), (False, True)):
            s = dict(targeting_scheme=ts, cv_evaluation=cv, n_folds=6)
            def again():
                b = fit(d.assign(wt=1.0), **s)
                got = b.estimator.retarget(b.data.with_weights(d["wt"].to_numpy(), estimated=False), b.nuisance, estimands=(a,))[0]
                return [q for e in got.values() for q in (e.psi, e.variance)]
            record(f"retarget {seed} {ts} {cv} {a}", again)
            def boot():
                b = fit(d, n_bootstrap=12, n_jobs=1, **s)
                return [q for k, e in b.estimates.items() for q in (e.psi, e.variance, *np.nan_to_num(b.bootstrap.interval(k).ci, nan=-99.0))]
            record(f"bootstrap {seed} {ts} {cv} {a}", boot)
json.dump(out, open(sys.argv[1], "w"))
