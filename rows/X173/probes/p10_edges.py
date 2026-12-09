"""X173 p10: review-1 confirmations (no study).

(a) Reassignment registry rows scope replicates to exactly {400} (_interpretation.py:2394), so
    R = 800 resolves to no row although TR 4101-4102 says R >= 400. Checked on the resolver with
    the fit scope of a covered fit, no refit.
(b) ``EquivalenceBands(coverage="ab")`` is accepted and crashes only after the refits.
"""

import json
import sys
import warnings
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
warnings.simplefilter("ignore")
import cleverly.validation as cv  # noqa: E402
from cleverly.validation import _interpretation as I  # noqa: E402
from cleverly.validation import refute as R  # noqa: E402
from _law import fit, frame  # noqa: E402

rows = []
# (a) resolver on a reassignment-shaped scope
r = fit(frame(1000, 173_995_001), cross_fit=True, seed=1)
scope = R._fit_scope(r) if hasattr(R, "_fit_scope") else None
rows.append({"case": "scope-builder", "found": scope is not None})
if scope is not None:
    for reps in (399, 400, 401, 800):
        res = I.resolve("reassignment", "bias_band", replace(scope, replicates=reps))
        rows.append({"case": f"reassign-resolve-R{reps}", "licensed": res.licensed, "plain": (res.plain or "")[:200]})
# (b) string coverage band
try:
    rep = cv.refute(r, tests=("simulated_outcome",), n_replicates=10,
                    outcome_bands=cv.EquivalenceBands(coverage="ab", minimum_draws=10), random_state=3)
    rows.append({"case": "coverage-string", "ran": True, "rung": rep.tests[0].rung})
except Exception as e:  # noqa: BLE001
    rows.append({"case": "coverage-string", "ran": False, "error": type(e).__name__, "message": str(e)[:300]})
print(json.dumps(rows, indent=1))
(HERE.parent / "results" / "p10_edges.json").write_text(json.dumps(rows, indent=1))
