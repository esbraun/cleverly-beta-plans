"""Scope witnesses, one fixed dataset. No simulation or registered rerun."""
import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE

rng = np.random.default_rng(712)
x = rng.normal(size=(1000, 2))
a = rng.binomial(1, 1 / (1 + np.exp(-.3*x[:, 0])))
y = rng.binomial(1, 1 / (1 + np.exp(-.4*x[:, 1]-.3*a)))
data = pd.DataFrame(x, columns=["x0", "x1"]).assign(A=a, Y=y)
study = CausalStudy(data, design=PointTreatment(
    outcome="Y", treatment="A", adjustment=("x0", "x1"))).identify(ATE(reference=0))

for options in [dict(n_folds=5, repeats=3), dict(n_folds=5, repeats=2),
                dict(n_folds=5, repeats=7), dict(n_folds=2, repeats=3),
                dict(n_folds=10), dict(n_folds=2), dict(cross_fit=False),
                dict(cross_fit=False, screen_treatment=True, min_retain=1),
                dict(cross_fit=False, n_bootstrap=3), dict(cross_fit=False, n_bootstrap=20),
                dict(n_folds=5, repeats=3, g_bounds=(.35, .65))]:
    within = options in [dict(n_folds=5, repeats=3), dict(n_folds=10), dict(cross_fit=False)]
    print(options, "expect", "supported" if within else "scope warning, experimental or refusal for unmeasured choice")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            settings = dict(g_bounds=(.01, .99) if "cross_fit" in options else (.025, .975))
            settings.update(options)
            res = study.estimate(outcome_learner=LogisticRegression(C=np.inf),
                                 treatment_learner=LogisticRegression(C=np.inf),
                                 random_state=712, n_jobs=1, **settings)
            e = res["ate"]
            print("observed", e.support, e.ci)
            if "n_bootstrap" in options:
                print("bootstrap", e.bootstrap.support, e.bootstrap.ci)
                print(res.summary())
        except Exception as exc:
            print(type(exc).__name__, str(exc))
        print("warnings", sorted(set(str(z.message) for z in caught if z.category != FutureWarning)))
