"""F1: a categorical modified policy's record must hold Q(level, W) and the response chance at that level.

The same learners in a static fit give the right columns. Exit 1 while the finding stands.
"""
import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE
from cleverly.interventions import ModifiedPolicy, Static

warnings.filterwarnings("ignore")
bad = 0
for levels in (2, 3):
    for missing in (False, True):
        r = np.random.default_rng(levels)
        n = 4000
        w = r.normal(size=n)
        a = r.choice(levels, n)
        y = r.binomial(1, 1 / (1 + np.exp(-(-0.5 + 0.3 * w + a)))).astype(float)
        f = pd.DataFrame({"W": w, "A": a, "Y": y})
        role = {}
        extra = {}
        if missing:
            f["D"] = r.binomial(1, 1 / (1 + np.exp(-(1.5 + 0.3 * w - 0.6 * a))))
            f.loc[f.D == 0, "Y"] = np.nan
            role = {"delta": "D"}
            extra = {"missingness_learner": LogisticRegression(C=1e6)}
        top = levels - 1

        def fit(**kw):
            lr = LogisticRegression(C=1e6)
            return TMLE(outcome_learner=lr, treatment_learner=lr, cross_fit=False, simultaneous=False,
                        random_state=0, estimands=None, **extra, **kw).fit(
                f, outcome="Y", treatment="A", covariates=["W"], **role).single()

        def difference(result):
            return next(e for e in result.estimates.values() if e.components)

        policies = [ModifiedPolicy("stay", apply=lambda a, h: a, policy_kind="known"),
                    ModifiedPolicy("up", apply=lambda a, h: np.minimum(np.asarray(a, float) + 1, top), policy_kind="known")]
        e = difference(fit(policies=policies))
        good = difference(fit(interventions=[Static(j) for j in range(levels)])).components[0]._record
        for name, mean in zip(("up", "stay"), e.components):
            rec = mean._record
            use = rec.chances[0] > 0
            q = np.abs(np.asarray(rec.predictions[0]) - np.asarray(good.predictions[0]))[use].max()
            c = np.abs(rec.orders[0][0] / good.orders[0][0] - 1)[use].max()
            bad += q > 1e-8 or c > 1e-8
            print(f"levels {levels} missing {missing} {name}: prediction off by {q:.3f}, order chance off by {c:.1%}")
        print(f"   {e.name}: added/curve variance {e._added / e.variance:.1f}, ci {np.round(e.ci, 4)}")
sys.exit(bool(bad))
