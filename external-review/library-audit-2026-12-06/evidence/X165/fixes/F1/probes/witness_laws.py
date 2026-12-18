"""X165-F1 fix witness: no refusal and no PositivityWarning on the registered study laws (n = 2,000,
cross-fitted GLM, 3 seeds each), the minimum identification ratio per law; and the doc example."""
import sys, warnings
import numpy as np
sys.path.insert(0, ".")
from tests.studies import structural_nested_mean_laws as laws
from cleverly.exceptions import PositivityWarning
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean
for name in ["S2", "S3", "H", "K", "C", "SP", "M", "L", "S2W"]:
    s = laws.setup(name); law = s.law; mins = []; warned = 0
    for seed in range(3):
        f = laws.sample(name, 2000, 500 + seed)
        extra = {"weights": "w"} if s.weighted else {}
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            try:
                r = StructuralNestedMean(s.regimens or None, reference=s.reference or None, blip_features=s.features,
                    outcome_learner=GLM(family="gaussian"), treatment_learner=GLM(), n_folds=5, random_state=seed, simultaneous=False
                ).fit(f, outcome="Y", treatment=law.treatments, baseline=law.baseline, time_varying=law.time_varying,
                      family="gaussian", continuous_treatment=list(law.doses), **extra)
            except Exception as e:
                print(name, seed, "ERROR", type(e).__name__, str(e)[:160]); continue
        warned += any(issubclass(x.category, PositivityWarning) for x in w)
        mins.append(min(float(np.nanmin(x)) for x in r.structural_diagnostics.identification_ratio))
    print(f"{name}: min ratio {min(mins) if mins else float('nan'):.3f}, PositivityWarning in {warned} of 3 fits")
