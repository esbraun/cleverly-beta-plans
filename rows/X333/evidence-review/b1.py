"""B1: how far does a log-ratio projection move with the coding, by targeting scheme and split?"""
import sys
from checklib import *
import cleverly.estimators.targeting as tg
def frame(seed, empty):
    r = np.random.default_rng(seed); F = folds(300, seed); n = 300
    w = r.normal(size=n); a = r.binomial(1, .5, n); v = np.zeros(n)
    for k, t in enumerate(F):
        if k == 0 and empty: continue
        pick = r.choice(t, 6, False); v[pick] = 1; a[pick] = 1; a[pick[0]] = 0
    return pd.DataFrame(dict(Y=5 + a * (1 + 7 * v) + r.normal(size=n), A=a, V=v, W=w)), F
def run(seed, empty, scheme, hi, tol=1e-10):
    f, F = frame(seed, empty); f["V"] *= hi
    m = TMLE(outcome_learner=CodingFree(0, hi), treatment_learner=DummyClassifier(), n_folds=5, random_state=seed,
             simultaneous=False, targeting_scheme=scheme, q_bounds=(0., 20.), tol=tol, **axis("log_ratio"))
    res = m.fit(f, outcome="Y", treatment="A", covariates=["V", "W"]).single(); e = last(res)
    p = res.fluctuations["effect_modification_ratio"].projection
    assert [sorted(t) for _, t in res.nuisance.folds] == [sorted(t) for t in F]
    return e.psi * hi, e.plugin_std_error * hi, p.converged, [r.n_outer for r in p.folds] or p.n_outer
if __name__ == "__main__":
    for empty in (True, False):
        for scheme in ("fold", "pooled"):
            for seed in map(int, sys.argv[1:]):
                base = None
                for hi in (1., 100., 5e4, 3e5):
                    x = run(seed, empty, scheme, hi); base = base or x
                    print("empty" if empty else "full ", scheme, seed, f"{hi:8.0f} {x[0]:.10f} se {x[1]:.8f} diff/se {(x[0]-base[0])/base[1]:+.1e}", x[2:], flush=True)
