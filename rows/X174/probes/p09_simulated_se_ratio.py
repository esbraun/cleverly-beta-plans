"""X174 p09: the panel simulated_outcome se_ratio p08 read at 10 draws, at 200 draws (tmle 4b50873d)."""
from __future__ import annotations

import time
import warnings

import p08_resume_and_siblings as p08  # noqa: F401  (fit at import)
from cleverly.validation import refute

t = time.time()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    for test in ("simulated_outcome", "plasmode"):
        r = refute(p08.res, estimand=p08.C, tests=(test,), n_replicates=200, random_state=7)[test]
        print(f"{test} 200 draws: passed={r.passed} detail={r.detail[:420]!r}")
print(f"{time.time() - t:.0f} s")
