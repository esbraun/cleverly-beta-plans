import warnings; warnings.simplefilter("ignore")
import traceback
import numpy as np
import cleverly.sensitivity._simulated_confounding_request as req
from cleverly.sensitivity import ConfounderStrengthGrid, simulated_confounding
from tests.unit import _capability_sweep_support as s
from tests.unit import test_optimal_rule_sensitivity as T
from cleverly import OptimalRuleValue
req._FIT_WIDE_RULES = tuple((n, (lambda r: None) if n in ("optimal_rule","learned_rule_level") else f) for n, f in req._FIT_WIDE_RULES)
G = ConfounderStrengthGrid(treatment=(0.0, 0.2), outcome=(0.0, 0.2))
GZ = ConfounderStrengthGrid(treatment=(0.0,), intermediate=(0.0, 0.2), outcome=(0.0, 0.2))
cases = {
 "strata": (T._study(T.support.law_frame(n=403), strata=("W2",)).identify(OptimalRuleValue()).estimate(outcome_learner=T.support.outcome_learner(), treatment_learner=T.support.treatment_learner(), n_folds=5, cv_evaluation=True, simultaneous=False, random_state=0), G),
 "known": (s.fit_optimal_rule_known_regimes(), G),
 "opt_level": (s.fit_optimal_rule_intermediate(), GZ),
 "lr_level": (s.fit_learned_rule_level(), GZ),
}
for name, (r, grid) in cases.items():
    print("==", name, "repeats", r.n_repeats, "has_ident", r.identified_effect is not None if hasattr(r,'identified_effect') else None)
    for est in r.estimates:
        try:
            out = simulated_confounding(r, estimand=est, grid=grid)
            print("  ", est, "ran", [None if c.estimate is None else round(c.estimate,5) for c in out.cells], [c.failure.message[:80] for c in out.cells if c.failure])
        except Exception as e:
            print("  ", est, "raised", type(e).__name__, str(e)[:250])
