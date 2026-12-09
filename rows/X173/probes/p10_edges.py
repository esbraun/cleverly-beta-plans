"""X173 p10: review-1 confirmations (no study).

(a) Reassignment registry rows scope replicates to exactly {400} (_interpretation.py:2394), so
    R = 800 resolves to no row although TR 4101-4102 says R >= 400. Checked on the resolver with
    the fit scope of a covered fit, no refit.
(b) ``EquivalenceBands(coverage="ab")`` is accepted and crashes only after the refits.
"""

import json
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
warnings.simplefilter("ignore")
import cleverly.validation as cv  # noqa: E402
from cleverly.validation import _interpretation as I  # noqa: E402
import importlib  # noqa: E402

R = importlib.import_module("cleverly.validation.refute")
from _law import fit, frame  # noqa: E402

rows = []
# (a) resolver on a reassignment-shaped scope
# Gaussian TMLE ATE at n = 1000 with 2 covariates (0.002 per row), registered folds = 5 cross-fitting.
# A cross-fitted gaussian fit needs q_bounds; the registered reassignment arms fit this way.
from cleverly import CrossFitting, TMLEMethod  # noqa: E402

r = fit(frame(1000, 173_995_001, bounded=True), cross_fit=True, seed=1, q_bounds=(-5.0, 5.0),
        method=TMLEMethod(cross_fitting=CrossFitting(n_folds=5)))
scope = I.fit_configuration(r, "ate")
rin = fit(frame(1000, 173_995_002), cross_fit=False, seed=1)
scope_in = I.fit_configuration(rin, "ate")
rows.append({"case": "scope-builder", "found": scope is not None, "scope": repr(scope)[:400]})
if scope is not None:
    for label, sc in (("cf-bounded", scope), ("in-sample", scope_in)):
        for rule in ("bias_band", "se_ratio_band", "coverage_band"):
            for reps in (399, 400, 401, 800):
                res = R._resolve("reassignment", rule, sc, reps)
                rows.append({"case": f"reassign-{label}-{rule}-R{reps}", "rung": res.rung,
                             "licensed": res.licensed, "plain": res.plain or ""})
# (b) string coverage band
try:
    rep = cv.refute(rin, tests=("simulated_outcome",), n_replicates=10,
                    outcome_bands=cv.EquivalenceBands(coverage="ab", minimum_draws=10), random_state=3)
    rows.append({"case": "coverage-string", "ran": True, "rung": rep.tests[0].rung})
except Exception as e:  # noqa: BLE001
    rows.append({"case": "coverage-string", "ran": False, "error": type(e).__name__, "message": str(e)[:300]})
print(json.dumps(rows, indent=1))
(HERE.parent / "results" / "p10_edges.json").write_text(json.dumps(rows, indent=1))
