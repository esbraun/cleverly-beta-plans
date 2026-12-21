Verdict — merge after fixes

Blocker 0 · Major 0 · Minor 0 · Nit 0

X199 stage 1, plan rev 2. Repeat review of Major 1 in `code-review.md` and the remediation diff `885493dc1b7..d2ea7d44900` on `audit/x199`. The fix is complete.

## Verified, no finding

* The equal-weight control still accepts the inclusive floor. Perturbing one of ten weights strictly reduces that arm’s Kish count, so the binary information is below five. Rounding the table counts restores a nominal 10 per arm while preserving the unequal original weights. This isolates the exact decision from the direction of floating-point rounding.
* I called `test_recoded_kish_floor_distinguishes_a_tie_from_roundoff` with the Windows virtual environment. It passed. In the same process I replaced `_exact_information` with a wrapper passing `dataclasses.replace(table, groups=None)` to the original. The test then failed at the added assertion in `tests/unit/test_structural_nested_mean.py:2637`.
* The shared test edit is necessary because the public refusal alone can pass on counts rounded downward. It retains both preflight checks and strengthens coverage without changing any threshold, tolerance, exemption, production code or study.

## Findings

None.
