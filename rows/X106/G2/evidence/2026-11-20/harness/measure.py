"""One call in this process, for X106 G2 measurement. Prints one JSON line.

Usage: python measure.py CELL. Cells: P (plasmode R=10 at 100k, direct), PF (same through
result.diagnostics.refute), P10 (direct at 10k), PREV (default refute at 100k, with the
candidate's planned_refits timed first in the same process; candidate only)."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import hashlib, json, struct, sys, time, warnings
warnings.simplefilter("ignore")
CELL = sys.argv[1]
n = {"P": 100_000, "PF": 100_000, "P10": 10_000, "PREV": 100_000}[CELL]
sys.path.insert(0, os.environ["G2_TESTS_REPO"])
import cleverly
from cleverly.validation import refute
from tests.unit.test_longitudinal_generated_outcomes import _fit, _panel
out = {"cell": CELL, "n": n, "cleverly": cleverly.__file__}
result = _fit(_panel(n=n, seed=0))
estimand = next(name for name in result if name.startswith("ate"))
if CELL == "PREV":
    from cleverly.validation import planned_refits
    t = time.perf_counter()
    plan = planned_refits(result, estimand=estimand, random_state=7)
    out["t_preview"] = time.perf_counter() - t
    out["planned_refits"] = plan.total_refits
    t = time.perf_counter()
    report = refute(result, estimand=estimand, random_state=7)
    out["t_refute"] = time.perf_counter() - t
else:
    kwargs = dict(estimand=estimand, tests=("plasmode",), n_replicates=10, random_state=7)
    t = time.perf_counter()
    report = result.diagnostics.refute(**kwargs) if CELL == "PF" else refute(result, **kwargs)
    out["t_refute"] = time.perf_counter() - t
h = hashlib.sha256()
for test in report.tests:
    h.update(test.name.encode())
    for v in test.values:
        h.update(struct.pack("<d", v))
out["values_sha"] = h.hexdigest()
print(json.dumps(out), flush=True)
