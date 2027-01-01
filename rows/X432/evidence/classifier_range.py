"""The classifier route of a shift policy, with and without rows of weight 0. Prints gaps in SE.

`trimmed`: the 2% of rows with the smallest and the largest doses get weight 0, against deleting them.
`far`: 70 added rows of weight 0 with doses in [-9, 14]; `copies`: 70 added copies.
The last columns repeat each with the observed range read from rows of positive weight."""
import inspect
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.interventions import policy as P
from cleverly.longitudinal import LTMLE
from sklearn.linear_model import LinearRegression

warnings.simplefilter("ignore")
lr = LogisticRegression(C=np.inf, solver="newton-cholesky", max_iter=200, tol=1e-12)
shipped = P._policy_steps
src = inspect.getsource(shipped)
old = "seen = rows[off_atom[rows]]"
assert src.count(old) == 1
POSITIVE = {}
P.POSITIVE = POSITIVE
space = dict(vars(P))
exec("from __future__ import annotations\n" + src.replace(old, "seen = rows[off_atom[rows] & POSITIVE['rows'][rows]]"), space)
repaired = space["_policy_steps"]


def draw(seed, n=600):
    r = np.random.default_rng([990421, seed])
    w = r.normal(size=n)
    a = 2.5 + 0.5 * w + r.normal(size=n)
    b = 2 + 0.3 * a + r.normal(size=n)
    y = r.binomial(1, 1 / (1 + np.exp(0.8 - 0.3 * a - 0.3 * w)))
    return pd.DataFrame(dict(Y=y, A=a, B=b, W=w, wt=1.05 + 0.3 * (np.arange(n) % 3)))


def fit(d, panel):
    POSITIVE["rows"] = d.wt.to_numpy() > 0
    kw = dict(outcome_learner=lr, treatment_learner=lr, random_state=3, simultaneous=False)
    if panel:
        import cleverly.longitudinal.sequential as S
        S._policy_steps = P._policy_steps
        return LTMLE({"n": Shift(0.0, cap=None), "u": Shift(0.3, cap=None)}, reference="n", n_folds=1,
                     pseudo_learner=LinearRegression(), **kw).fit(d, outcome="Y", treatment=["A", "B"], baseline=["W"],
                     time_varying=[[], []], continuous_treatment=["A", "B"], weights="wt")
    return TMLE(policies=[Shift(0.3, cap=None), Shift(-0.2, cap=None)], cross_fit=False, **kw).fit(
        d, outcome="Y", treatment="A", covariates=["W"], treatment_kind="continuous", weights="wt").single()


def gap(x, y, panel):
    u, v = fit(x, panel), fit(y, panel)
    return max(abs(p.psi - q.psi) / p.std_error for p, q in zip(u.estimates.values(), v.estimates.values()))


for panel in (False, True):
    for seed in range(4):
        d = draw(seed)
        r = np.random.default_rng(seed)
        e = d.iloc[:70].assign(wt=0.0)
        far = e.assign(A=r.uniform(-9, 14, 70), B=r.uniform(-9, 14, 70))
        lo, hi = d.A.quantile([0.02, 0.98])
        cut = d.assign(wt=d.wt.where(d.A.between(lo, hi), 0.0))
        cases = dict(copies=(d, pd.concat([d, e], ignore_index=True)), far=(d, pd.concat([d, far], ignore_index=True)),
                     trimmed=(cut[cut.wt > 0].reset_index(drop=True), cut))
        row = []
        for f in (shipped, repaired):
            P._policy_steps = f
            row.append({k: "%.1e" % gap(*v, panel) for k, v in cases.items()})
        print("LTMLE" if panel else "TMLE", seed, "shipped", row[0], "repaired", row[1], flush=True)
