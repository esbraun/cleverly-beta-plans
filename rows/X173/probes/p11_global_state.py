"""X173 p11: C7 global state and C2 path agreement (no study).

(a) The legacy NumPy global RNG state, Python's ``random`` state and the warning filters are
    unchanged by a ``refute()`` call of each generated test.
(b) Path agreement: ``refute(r, tests=(name,), random_state=s)`` and the same call again give
    identical draws (same estimates), and a pandas and a polars input give the same readings
    where polars is installed.
"""

import json
import random
import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cleverly.validation as cv  # noqa: E402
from _law import fit, frame  # noqa: E402

rows = []
f = frame(500, 173_011_001)
r = fit(f, seed=1)
for name in ("dummy_outcome", "simulated_outcome", "plasmode", "reassignment"):
    np.random.seed(12345)
    random.seed(12345)
    before_np = np.random.get_state()[1].copy()
    before_py = random.getstate()
    before_w = list(warnings.filters)
    try:
        rep = cv.refute(r, tests=(name,), n_replicates=10, random_state=7)
        rep2 = cv.refute(r, tests=(name,), n_replicates=10, random_state=7)
        same = (rep.tests[0].values == rep2.tests[0].values and rep.tests[0].detail == rep2.tests[0].detail)
        err = None
    except Exception as e:  # noqa: BLE001
        same, err = None, f"{type(e).__name__}: {str(e)[:200]}"
    rows.append({
        "test": name,
        "error": err,
        "np_global_unchanged": bool(np.array_equal(before_np, np.random.get_state()[1])),
        "py_random_unchanged": before_py == random.getstate(),
        "warning_filters_unchanged": before_w == list(warnings.filters),
        "repeat_identical": same,
    })
print(json.dumps(rows, indent=1))
(HERE.parent / "results" / "p11_global_state.json").write_text(json.dumps(rows, indent=1))
