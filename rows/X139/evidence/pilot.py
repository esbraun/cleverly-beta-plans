"""X139 plan 4.0 pilot: the largest candidate-vs-reference differences behind each test tolerance.

Run from a cleverly-tmle checkout of the candidate:
    python /path/to/pilot.py > pilot.txt
It imports the fixtures of tests/unit/test_cox_blocks.py and reports, per case, the largest
difference of the information (relative to its largest entry), and of a fit's hazards, coefficients
and baseline jumps (relative), between the production code and the one-array reference.
"""

from __future__ import annotations

import sys
import warnings

import numpy as np
import pytest

sys.path.insert(0, ".")
from tests.unit import test_cox_blocks as t  # noqa: E402
from cleverly.survival import CoxHazard, cox  # noqa: E402


def rel(got: np.ndarray, want: np.ndarray) -> float:
    finite = np.isfinite(want)
    scale = np.maximum(np.abs(want[finite]), 1e-300)
    return float(np.max(np.abs(got[finite] - want[finite]) / scale, initial=0.0))


print("information: max |new - ref| / max(1, max |ref|), score bitwise, per block size")
for case in t.SETS:
    X, sets = t.SETS[case]()
    for terms in ("treatment", "main", "interaction"):
        Z = cox._design(X, terms)
        beta = np.random.default_rng(1).normal(scale=0.2, size=Z.shape[1])
        want = t._reference_parts(beta, Z, sets)
        worst, bitwise = 0.0, True
        for block in (1, 3 * 8 * 11, 10**9):
            with pytest.MonkeyPatch.context() as patch:
                patch.setattr(cox, "_BLOCK_BYTES", block)
                got = cox._loglik_parts(beta, Z, sets)
            scale = max(1.0, float(np.max(np.abs(want[2]))))
            worst = max(worst, float(np.max(np.abs(got[2] - want[2]))) / scale)
            bitwise &= got[1].tobytes() == want[1].tobytes() and got[0] == want[0]
        print(f"  {case:22s} {terms:11s} info {worst:.2e}  loglik+score bitwise {bitwise}")

for label, block in (("production blocks", None), ("one-row blocks", 1)):
    print(f"fit: relative differences against the reference fit ({label})")
    for case in t.CASES:
        model, (X, time, event, *rest) = t.CASES[case]()
        entry = rest[0] if rest else None
        with pytest.MonkeyPatch.context() as patch, warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if block is not None:
                patch.setattr(cox, "_BLOCK_BYTES", block)
            ref, _ = t._fit(CoxHazard(model.terms, model.penalty), X, time, event, patch,
                            t._reference_parts, entry)
            new, _ = t._fit(model, X, time, event, patch, entry=entry)
            hz = rel(t._hazards(new, X), t._hazards(ref, X))
        coef = rel(new.coef_, ref.coef_)
        jumps = rel(new.baseline_jumps_, ref.baseline_jumps_)
        print(f"  {case:16s} hazards {hz:.2e}  coef {coef:.2e}  jumps {jumps:.2e}")
