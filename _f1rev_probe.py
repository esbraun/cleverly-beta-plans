"""F1 implementation-review probes (monkeypatch only; no source edit)."""

from __future__ import annotations

import sys
import warnings

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f1")

import numpy as np  # noqa: E402

import cleverly  # noqa: E402

assert "cleverly-tmle-beta-f1" in cleverly.__file__, cleverly.__file__

from cleverly.longitudinal import sequential  # noqa: E402
from tests import discrete_law_longitudinal_multivalue as law  # noqa: E402
from tests import discrete_law_longitudinal_policy as policy  # noqa: E402
from tests.unit import test_influence_gateaux_longitudinal_policy as gat  # noqa: E402
from tests.unit import test_pooled_longitudinal_policy_targeting as pooled  # noqa: E402

warnings.simplefilter("ignore")
which = sys.argv[1]

if which == "baseline":
    print("deviation all plans", gat.deviation(gat.fit_plans(), tuple(policy.PLANS)))

elif which == "design_drops_earlier_policy_arm":
    original = sequential.outcome_design

    def mutated(data, plan, time, arm=None):
        out = original(data, plan, time, arm)
        if plan.has_policy and time == 2 and plan.is_policy_node(1):
            k = len(data.treatment_levels[0]) - 1
            hist = data.covariate_history(time).shape[1]
            out = np.delete(out, np.s_[hist : hist + k], axis=1)
        return out

    sequential.outcome_design = mutated
    labels = ("low", "mix", "policy_then_rule")
    print("deviation", gat.deviation(gat.fit_plans(labels), labels))

elif which == "fold_carries_observed_arm":
    original = sequential._fit_node_regression

    def mutated(*args, **kwargs):
        reg = original(*args, **kwargs)
        if reg.initial_marginal is None:
            return reg
        import dataclasses

        return dataclasses.replace(reg, initial_marginal=reg.initial)

    sequential._fit_node_regression = mutated
    result = pooled._fit()
    longhand = pooled._longhand_stitch(result)
    worst = max(
        float(np.max(np.abs(step.initial_by_arm - longhand[step.time])))
        for step in result.fits["mix"].steps
    )
    print("stitch gap vs longhand", worst)

elif which == "crossfit_vs_truth":
    # Large-sample cross-fitted policy fit with saturated learners vs truth (sanity).
    from tests import discrete_law_longitudinal as binary_law
    from tests import longitudinal_policies as policies
    from cleverly.longitudinal import LTMLE

    frame = law.sample(law.PROBS, 40000, 3)
    res = LTMLE(
        policies.regimens(("low", "mix", "taper")),
        outcome_learner=binary_law.CellMeans(),
        pseudo_learner=binary_law.CellMeans(),
        treatment_learner=law.CellProbabilities(),
        n_folds=5,
        random_state=0,
        reference="low",
        simultaneous=False,
    ).fit(frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]])
    for name in ("ey_regimen[mix]", "ey_regimen[taper]"):
        se = float(np.std(res.influence_curves[name]) / np.sqrt(len(frame)))
        print(name, res.psi(name), policy.TRUTH[name], (res.psi(name) - policy.TRUTH[name]) / se)
