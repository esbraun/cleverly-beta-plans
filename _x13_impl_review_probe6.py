import warnings
warnings.simplefilter("ignore")
import numpy as np
import cleverly
assert "beta-x13" in cleverly.__file__
from cleverly.interventions import ModifiedPolicy, Shift, Stochastic
from cleverly.longitudinal import LTMLE, DynamicRegimen, Regimen
from tests.discrete_law_point_survival import CellMeans, CellProbabilities, survival_law
law = survival_law()
q = Stochastic(lambda f: np.tile([0.25, 0.5, 0.25], (len(f), 1)), "q", density_kind="known")
up = ModifiedPolicy("up", apply=lambda a, h: np.minimum(np.asarray(a, float) + 1, 2), policy_kind="known")
rule = lambda f: np.ones(len(f), dtype=int)
cases = {
    "dyn3 rules": DynamicRegimen("r", (rule, rule, rule), rule_kind="known"),
    "dyn1 rule": DynamicRegimen("r", (rule,), rule_kind="known"),
    "policy x3": (q, q, q),
    "mtp+natural": DynamicRegimen("m", (up, Shift(0.0, cap=None), Shift(0.0, cap=None))),
    "Regimen 111": Regimen("s", (1, 1, 1)),
    "two-node repeat on K=3": (1, 1),
    "dyn static repeat": DynamicRegimen("d", (1, 1, 1)),
}
for tag, plan in cases.items():
    try:
        r = LTMLE({"x": plan} if not isinstance(plan, (DynamicRegimen, Regimen)) else [plan], n_folds=1, outcome_learner=CellMeans(), treatment_learner=CellProbabilities(), censoring_learner=CellMeans()).fit(law.frame(), **law.fit_columns())
        print(tag, "FIT", list(r.estimates)[:1], r.config.regimens if hasattr(r.config, "regimens") else "")
    except Exception as e:
        print(tag, "RAISED", type(e).__name__, str(e)[:160])
