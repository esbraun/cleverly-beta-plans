"""Stratified recruitment, prediction at known population prevalence."""

import warnings
from unittest.mock import patch
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeRegressor
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
from alt import make
from cleverly._model_scope import _row_support

p = 1 / 2_000_000
# Drug spend per person. One subgroup is eligible for a $2M therapy.
# Controls and other patients incur small routine medication costs.
g = np.repeat([0, 1], [2000, 40])
a = np.arange(len(g)) % 2
y = 5 + (np.arange(len(g)) // 2 % 10) * 0.1
rare = (g == 1) & (a == 1)


def design(label, time, h):
    t = np.full(len(h), float(label == "always"))
    z = h.G.to_numpy(float) - p
    v = h.V.to_numpy(float)
    return (
        np.c_[np.ones(len(h)), t, z, t * z, v, t * v, z * v, t * z * v][:, cols] * units
    )


names = np.array(("b", "a", "g", "ag", "v", "av", "gv", "agv"))
rng = np.random.default_rng(741702)
for j in range(7):
    cols = np.arange(8) if not j else rng.permutation(8)
    units = np.ones(8) if j < 4 else np.array([1, 2, -5, 0.25, 0.1, 3, -2, 4])[cols]
    rows = np.arange(len(g)) if not j else rng.permutation(len(g))
    for claims in [0] if j else [0, 1, 2]:
        cost = y.copy()
        cost[rare] = 5.0
        cost[np.flatnonzero(rare)[:claims]] += 2_000_000
        data = (
            pd.DataFrame(
                dict(
                    A=a,
                    G=g,
                    Y=cost,
                    V=np.r_[np.linspace(-1, 1, 1000), np.linspace(-1, 1, 20)].repeat(2),
                )
            )
            .iloc[rows]
            .reset_index(drop=True)
        )
        for cut in (1e-9, 1e-6):
            f = _row_support if cut == 1e-9 else make(cut)
            X = np.stack([design(l, 1, data) for l in ("always", "never")], axis=1)
            o = np.ones(X.shape[:2])
            groups, mask, bad = f(X, o[:, 0], o, o)
            k = list(cols).index(1)
            assert not bad.any()
            loaded = mask[data.G == 1, 0, k].sum()
            with (
                patch("cleverly._model_scope._row_support", f),
                warnings.catch_warnings(record=True) as alerts,
            ):
                warnings.simplefilter("always")
                r = LTMLE(
                    {"always": 1, "never": 0},
                    n_folds=1,
                    random_state=0,
                    outcome_learner=DecisionTreeRegressor(max_depth=2, random_state=0),
                    treatment_learner=LogisticRegression(),
                    q_bounds=(-1.0, 2_000_010.0),
                    msm=MSM(
                        design=design,
                        terms=tuple(names[cols]),
                        design_kind="known",
                        link="identity",
                    ),
                ).fit(data, treatment=["A"], baseline=["G", "V"], outcome="Y")
                e = r.estimates["msm_regimen[a]"]
                print(
                    j,
                    claims,
                    cut,
                    "rare read",
                    loaded,
                    "blocks",
                    len(np.unique(groups)),
                    e.inference,
                    e.psi * units[k],
                    sorted(np.array(e.ci) * units[k]) if e.supplies_inference else None,
                    e.variance * units[k] ** 2,
                    [w.category.__name__ for w in alerts],
                )
                if not claims:
                    assert loaded == (40 if cut == 1e-9 else 0)
                    assert e.inference == (
                        "constant_node_plugin" if cut == 1e-9 else "influence_curve"
                    )
                    if e.supplies_inference:
                        assert max(np.array(e.ci) * units[k]) < 0.049999775
