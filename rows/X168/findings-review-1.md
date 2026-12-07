# X168 findings review 1 (2026-12-06)

A fresh subagent on the review model reran each repro, tried to refute each finding, deduped against
the findings folder, the codex triage and the 2026-12-03 scaling review, and read coverage.md.

| item | verdict | remediation |
| --- | --- | --- |
| positivity violation silent and `supported` | duplicate of X163-F4 (same root, `estimator.py:10046-10060`) | "also seen in X168" line on X163-F4, with two review points: the documented overlap plot does show the violation, and sklearn's L2 logistic floors the fitted probability at 0.0119, above the fixed 0.01 bound, so a bound-share check alone would miss the repro |
| string covariate raw `ValueError` | duplicate of X163-F1 (same cast, `frames.py:183` via `data.py:1786`) | also-seen line on X163-F1 |
| X168-F1 H13 refusal names `algorithm=` | confirmed, minor; scope wider: the point study route does the same | finding corrected (`algorithm=` is a `Targeting` field) and widened |
| X168-F2 dataset `dose=` unvalidated | confirmed, minor, owner X183 | none |
| drift correction has no correctness check | coverage major | coverage row now "partial", naming what is pinned elsewhere and what a witness would need (a declared study) |
| categorical of numeric strings marked pass | coverage major | now X163-F1 (also seen) |
| contrast loses its interval beside an arm with no event | new minor (docs) | filed X168-F3 |
| 1% treated warnings, reference swap, late entry, cross-fit row order, plots and matplotlib state, C5 under-claims | coverage minors | p20 run; coverage rows added |

Remediation complete; no blocker or major remains open in this row's own findings. The row's majors
are X163-F4 and X163-F1, owned by the X163 thread.

## Re-review (narrow, same day)

Clean of blockers and majors. Minors remediated: the drift row now carries plan verdicts (pass for the
witness, rerun; n/a with the registered study as owner for repeated sampling, worded to what that study
covers); X168-F3 rewritten as a nit, since the technical reference and roadmap F41 already state the
contrast's status and only the user-guide row omits it; the X163-F1 also-seen line now names the
numeric-string categorical case.

## Review 2 (X168-F5, X168-F6), 2026-12-07

A fresh reviewer (Opus, medium) checked every number against the harness records, the guard
source at 7fec4e78, the docs and the profiles. F5: confirmed major, not blocker. F6: confirmed
major, no duplicate. Corrections applied: F5 states the largest warm fit (not the median), 11 to
15 designs over the three 100k x 100 cells, the C7 source of the pooled chokepoint, exactly n x T
rows with three stacks held at once, the node-wise wall times, and the per-fit call count. F6
compares the peak above the plan-stage baseline (not process RSS) with the prediction, quotes
section 1's guard wording and the user guide's "arrays the fit itself holds", cites `fit_counts`,
labels extrapolations, and names the section 6 owner rule (module owner X163). The reviewer noted
the 20-interval refusals are outside the guard's calibrated range; an 8-interval pooled cell inside
it was added as the witness (2.62 times the prediction).
