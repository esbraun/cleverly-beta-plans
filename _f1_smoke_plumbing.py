import numpy as np
import cleverly
from cleverly.interventions import Stochastic
from cleverly.longitudinal import DynamicRegimen, LongitudinalData
from cleverly.longitudinal.regimen import resolve_plans, resolve_regimens, describe_plan
from tests import discrete_law_longitudinal_multivalue as law

assert "beta-f1" in cleverly.__file__, cleverly.__file__
data = LongitudinalData.from_frame(
    law.frame(), outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]]
)
print(data.treatment_levels)


def q1(h):
    return np.tile([0.25, 0.25, 0.5], (len(h), 1))


def q2(h):
    print(list(h.columns), h["A1"].iloc[:3].tolist())
    return np.where(
        (h["A1"] == "high").to_numpy()[:, None], [[0.5, 0.25, 0.25]], [[0.25, 0.5, 0.25]]
    )


mix = DynamicRegimen(
    "mix", (Stochastic(q1, "q1", density_kind="known"), Stochastic(q2, "q2", density_kind="known"))
)
regs = resolve_regimens({"low": "low", "mix": mix}, 2)
plans = resolve_plans(regs, data)
for plan in plans:
    print(plan.label, describe_plan(plan.regimen), plan.has_policy, plan.point_mass_nodes)
p = plans[1]
num = p.cumulative_numerator(data)
print(num[:5])
m = p.masks(data)
print(m.following(2).sum(), data.n)
onehot = DynamicRegimen(
    "oh", (Stochastic(lambda h: np.tile([0, 1.0, 0], (len(h), 1)), "oh", density_kind="known"), "low")
)
(pp,) = resolve_plans(resolve_regimens({"oh": onehot}, 2), data)
print(pp.has_policy, pp.point_mass_nodes, np.unique(pp.values[:, 0]))
