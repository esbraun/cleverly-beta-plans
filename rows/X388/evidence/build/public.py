"""Public parent, stratum, fold and JK1 examples, in each worktree."""

from pathlib import Path
import hashlib
import warnings
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.msm import MSM
from cleverly.exceptions import DataError
from tests.unit import test_projection_fold_rank as t, test_replicate_projection_fits as rep

tree = Path.cwd().name
r = np.random.default_rng(388)
z, w = r.normal(size=(2, 1200))
a = r.binomial(1, 0.5, len(z))
y = r.binomial(1, 1 / (1 + np.exp(-(0.3 * w + 0.2 * z + a * (0.5 + 0.4 * z)))))
for kind in ("difference", "logit"):
    model = (
        t.contrast()
        if kind == "difference"
        else dict(msm=MSM.linear(modifiers=("V",), link="logit"))
    )

    def learner():
        return make_pipeline(StandardScaler(), LogisticRegression())

    for m, s in [(0, 1), (310, 0.5), (1950, 10), (2015, 3)]:
        frame = pd.DataFrame(dict(Y=y, A=a, V=m + s * z, W=w))
        with warnings.catch_warnings(record=True) as caught:
            try:
                result = (
                    TMLE(
                        random_state=3,
                        simultaneous=False,
                        cross_fit=False,
                        outcome_learner=learner(),
                        treatment_learner=learner(),
                        **model,
                    )
                    .fit(frame, outcome="Y", treatment="A", covariates=["V", "W"])
                    .single()
                )
            except DataError as exc:
                assert tree == "base" and m and "collinear" in str(exc)
                print(kind, m, type(exc).__name__)
                continue
        e = list(result.estimates.values())[-1]
        assert not caught and e.support.label == "experimental"
        print(kind, m, e.name, s * np.r_[e.psi, e.ci], e.support.label, "warnings", len(caught))

i = np.arange(t.N) % 2
d = t.frame([0, 1, 2, 3]).assign(S=i)
x = t.fit(
    d.assign(V=100 + 20 * i + (1 + 0.4 * i) * d.V),
    columns={"strata": "S"},
    cross_fit=False,
    n_bootstrap=60,
    **t.msm(additive=True),
).single()
name = list(x.estimates)[-1]
print(
    "stratum",
    x.bootstrap.n_failed,
    x.bootstrap.n_unidentified,
    x.estimates[name].bootstrap.ci,
    x.contrast(lambda v: v[0], [name]).bootstrap.ci,
)
v = 5e3 * np.random.default_rng(0).normal(size=t.N)
v[t.FOLDS[0]] *= 10
x = t.fit(t.frame([0]).assign(V=v), targeting_scheme="fold", **t.msm(additive=True)).single()
print("fold evaluated", bool(x.cv_targeting.fold_evaluated), list(x.estimates.values())[-1].psi)
frame, design = rep.design(
    rep.units().assign(V=315 + np.random.default_rng(388).normal(size=400)), "JK1"
)
x = rep.point(frame, design, **t.msm(additive=True), estimands=["msm"], replicate_variance="refit")
e = rep.named(x, "V")
values = e.replicate.covariance.values
print(
    "JK1",
    e.psi,
    e.ci,
    e.replicate.failed_replicates,
    values.dtype,
    values.shape,
    hashlib.sha256(values.tobytes()).hexdigest(),
)
