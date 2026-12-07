"""X178 probe 9: on an AdaptiveIPTW fit the inverse-weight calibration refuses with the redirection (decisions 2026-11-30). Run from the audit folder with PYTHONPATH=."""
import warnings, dataclasses; warnings.simplefilter("ignore")
from harness import compositions, learners
base = compositions.by_name(["point-ate-crossfit"])[0]
comp = dataclasses.replace(base, method="adaptive_iptw")
res = compositions.fit(comp, learners.learner_set("L0"), n=1500)
print(type(res).__name__, res.fitted_method if hasattr(res,'fitted_method') else '')
nm = res.diagnostics.nuisance_models()
print(nm.summary())
try:
    print(nm.weight_calibration_frame())
except Exception as e: print("wcf", repr(e))
from cleverly.validation import inverse_weight_calibration
try: print(inverse_weight_calibration(res))
except Exception as e: print("iwc", repr(e)[:300])
print(res.diagnostics.capability("learners"))
