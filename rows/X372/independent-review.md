# X372: independent review of the build

2027-01-01. Build `bb6c9ac6` (from cleverly-tmle `ab7b9df6`) against plan rev 1 and its [review](independent-plan-review.md).

**Verdict: clear. 0 blockers, 0 majors, 1 minor, repaired by the reviewer in `4dcbdcbc`.** That commit waits for an independent reading.

| check | result |
| --- | --- |
| the rule | `walk_curve` does what plan section 2 says: the raw screen first, then the bound at the current state, equality included, and a failed verdict for a value that is not finite. It reads both tests again at the reported state |
| against my own implementation | 48 fits over 8 kinds of data, two seeds and three settings (default, `iterate="best"`, declared rule). Estimate, standard error, steps, verdict and final score are bit-identical, and the bound agrees. The 16 under the declared rule equal main ([build_check.py](independent-plan-review/build_check.py)) |
| walks without a working model | the loop takes the same branch as before, by reading. `coding_bound` stays `None` |
| mutations | four fail the new tests: the bound ignored, the leverage left out, zero-weight rows counted, the verdict not read again after the best step. Removing the raw screen passes, as it should: the bound is never below the raw score, so the verdict is the same |
| the minors of the plan review | all taken. T1 holds the default-`alpha` witness with events |
| tests and lists | one existing mutation follows the code it edits to its new function, with the same assertion. No threshold, seed, gate or label moved |
| studies | no rerun. The four notes and ledger rows say what was checked |
| docs | read against the code. The derivation is right and the limits are stated. The build with `-W`, the docs check, ruff, mypy and the static tier (12,505 tests) pass |

**m1. The warning gave a false cause.** It said that the walk stopped "because" the bound exceeds the tolerance. The walk stops at its step cap or when no step helps. It now reads "with a coefficient score bound of B > tol, although the coded relative score is R". Nothing else changed.

**X413's mapping.** The line of the build report is applied in the PR that adds this review: a walk whose `coding_bound` exceeds the report's tolerance is `not_solved`.
