"""A held-out fold without followers, an earlier natural visit, missing and weightless rows."""

from unittest.mock import patch
import numpy as np
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.longitudinal.sequential import scored_rows
from cleverly.longitudinal.estimator import _refit_bound
from cleverly.interventions import FittedPolicy, Shift
from cleverly.learners.crossfit import Folds
from tests.unit import test_cluster_jackknife_fitted as j
from tests.unit.test_constant_level import held

d = j.fitted_frame().copy()
owner = np.arange(len(d)) % 5
d.loc[owner == 0, "A2"] = 1
d.loc[d.A1 == 1, "Y"] = 0.0
d.loc[(d.weight == 0) & (d.A1 == 1), "Y"] = 1.0
d["C1"] = (d.index % 13 != 0).astype(float)
d["C2"] = (d.index % 17 != 0).astype(float)
d.loc[d.C1 == 0, ["A2", "C2"]] = np.nan
d.loc[d.C2 != 1, "Y"] = np.nan
for natural in (True, False):
    node = (
        j.FittedPolicy("same", fit=j._module_step, target="fold_average")
        if natural
        else j.scripted([j.to_arm(i) for i in (0, 1, 2, 0, 2)])[0]
    )
    rule = DynamicRegimen("p", (Shift(0.0, cap=None), node))
    with patch.object(LTMLE, "_folds", return_value=Folds(owner, 5)):
        r = j.fitted_policy_fit(
            [rule],
            columns={
                **j.FITTED_COLUMNS,
                "id": None,
                "weights": "weight",
                "censoring": ["C1", "C2"],
            },
            frame=d,
            censoring_learner=j.LogisticRegression(),
            cluster_variance="influence_curve",
        )
    fit = next(iter(r.fits.values()))
    scored = scored_rows(r.data, fit)
    print(natural, np.bincount(owner[scored], minlength=5), r.estimate.inference)
    assert bool(held(r)) != natural
    assert scored[owner == 0].any() == natural
    assert not scored[(d.C2 != 1) | (d.weight == 0)].any()
    if natural:
        back = j.loads(j.dumps(r))
        assert not held(_refit_bound(back, back.repeats[0], back.config.g_bounds))
print("PASS")
