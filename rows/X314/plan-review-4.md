**Implement.**

X314 rev 4 at plans main `a14e890b1a025dad4701b4d794641209ff368f21` against `338ca65724ea`. Library `fc4b3f216c0`. **0 blockers, 0 majors, 0 minors.**

This static repeat covers the [rev 3 findings and remediation](plan-review-3.md), the three changed documents and the affected interfaces. The verdict concerns those fixes only. The separate outside review hold remains in force. No studies, tests or data access.

| Claim | Verdict |
| --- | --- |
| 1. A valid early return contributes a finite objective before aggregation | Resolved. In `fluctuation/iterative.py:156-166,1455-1466` the initial NaN survives the zero-design and zero-mass exits. `fluctuation/mechanism.py:461-493,730-737` passes it through on the free path. Solver scope now requires evaluation on the returned vector with actual solve weights for each affected component before the sums at `mechanism.py:869-887` and `estimators/targeting.py:2417-2419,3096-3112`. The two equally weighted observations each contribute log(.5), while zero mass contributes zero. The mixed-arm and observation checks expose both omission and NaN propagation. |
| 1. Unchanged paths and evidence | Resolved. Plan section 3, solver scope and bound analysis agree on preserving current finite free objectives and carries. Both clipped returns at `mechanism.py:752-769,779-810` still require endpoint evaluation. The planned tests check aggregate traces and stopping, and the audit includes newly finite comparisons. |
| 2. L reproduces the numeric bound contract | Resolved. Plan section 5 excludes L from automatic bounds. `tests/studies/drtmle_one_wrong.py:67,447` and `drtmle_sparse_support_laws.py:158-170` agree on (.01, .99). The numerical audit requirement reaches the post-calibration clip at `drtmle_sparse_support_readings.py:52-60,98`. When adding the fixed S pair, pass its numeric limits there too. The current L-only dispatch covers the existing pilot settings. |

## Findings

None. Both prior findings are closed at the plan level.
