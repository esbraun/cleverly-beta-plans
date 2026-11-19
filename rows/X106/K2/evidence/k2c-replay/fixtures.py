"""Fixture measurements for the K2c-2 tolerances (plan step 3: fixtures and pilot, the larger).

The binary, weighted and three-class fixtures of tests/unit/test_l1_glmstar.py, default grids:
the largest probability change and gradient change at each solution, glmstar arm against the
built-in solver, measured as replay.py measures a study path. Writes fixtures.json beside this file.
"""
import json, runpy, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, ".")
replay = runpy.run_path(str(HERE / "replay.py"), run_name="fixtures")
from tests.unit import test_l1_glmstar as T  # noqa: E402
from cleverly.learners import _l1_logistic as L  # noqa: E402
out = {}
for name, data in (("binary", lambda: T._binary()), ("weighted", lambda: T._binary(weighted=True)), ("three_class", T._three_class)):
    x, a, w = data()
    grid = L.default_penalty_grid(x, a, w)
    fast = L.penalty_path(x, a, w, grid, solver="glmstar")
    slow = L.penalty_path(x, a, w, grid)
    entry = replay["_measure"](fast, slow, x, a, w, None)
    out[name] = {k: entry[k] for k in ("prob_gap", "grad_gap", "flips", "flip_margin", "min_margin")}
(HERE / "fixtures.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
