"""X333 diagnostic: one fold without the feature, every other fold with it in both arms.

Run from cleverly-tmle at 0c2e4d0b: python <this file>. Uses the fold patch of singular_fold.py.
"""
from singular_fold import *
from cleverly.learners.crossfit import random_partition

for name in ("difference", "log_ratio", "identity", "log"):
    for seed in (0, 1):
        r = np.random.default_rng(seed)
        n = 300
        w, a = r.normal(size=n), r.binomial(1, 0.5, n)
        v = np.zeros(n)
        for k, (_, test) in enumerate(random_partition(n, 5, seed=seed)):
            for arm in (0, 1):
                if k:
                    v[r.choice(test[a[test] == arm], 2, False)] = 1
        y = 5 + 0.5 * w + a * (1 + v) + 0.5 * v + r.normal(size=n)
        for lo, hi in ((0, 1), (1, 0), (37.2, 41.9), (-1.1, 2.3)):
            f = pd.DataFrame(dict(Y=y, A=a, V=lo + (hi - lo) * v, W=w))
            res = fit(f, "fold", seed, g=DummyClassifier(), **axis(name))
            e = list(res.estimates.values())[-1]
            print(name, seed, (lo, hi), "fold values left out" if not res.cv_targeting.fold_estimates else "KEPT",
                  f"{e.psi * (hi - lo):.8f} {e.plugin_std_error * abs(hi - lo):.8f}", flush=True)
