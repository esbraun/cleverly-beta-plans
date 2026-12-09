# X165 findings review 1

2026-12-09, a fresh Opus subagent (review model), pin `7f92b9e2`. It reran every major repro, tried
to refute each finding, deduplicated against the findings folder and read coverage.md. Its probes
that back a verdict are copied as `probes/r01` to `r04`.

| finding | verdict |
| --- | --- |
| F1 | confirmed major/refusal; identification argument checked; standardized eigenvalue confirmed as the culprit (raw A1 diagonal 9e-6 / 3e-8 vs 0.11); a 1x1 block always reads 1; the proposed rescaling fix is not enough (scaled mass 2e-5 / 6e-8 clears 1e-8); MC bias 11 MCSE with coverage 1.00 (logistic) and 0.975 (HGB); blocker arguable on a literal reading (put to Eric); related to X163-F4 (different root cause) |
| F2 | confirmed major/crash: 10, 30, 39 clusters raise, 40 and 60 fit, `simultaneous=False` always fits; not a duplicate of X149-F1 |
| F3 to F7 | confirmed as filed |
| F8 | confirmed; fix batched with X168-F2 (same function, owner X183) |
| new | F9 (minor/refusal): the learned-regimen branch refusal recommends `n_folds=1` |
| smoke alarm (not a finding) | SNMM weak positivity, P(A2 = 1 given A1 = 1) about 0.999, cross-fitted `GLM`, n = 2,000: 156 of 200 fits fail on separation and coverage of `blip[A2:1:A1]` among the 44 that fit is 0.70 (r04). A conditioned, small sample: by plan section 2 an alarm needs a declared study before any verdict; the F1 fix (an identification check) addresses the regime, so the row re-runs r04 after that fix and declares a study only if the alarm survives |

Coverage gaps it listed, and their remediation (coverage.md updated): C6 placeholder (scale
cells, now filled), the tutorials (separable-effects slow tier passed; two-decision-rules has no
slow-tier refit cell, its 9 fast documentation tests pass), `keep_learners` and `max_memory_bytes`
(p08), T6 fold record and degenerate rules (p08), T8 one-node agreement (p08), C3 gaps (p08: zero
and extreme weights, 1,000-level categorical, BP p > n, the F1 pattern at a three-level node). Still
pending on other rows: the X145 fuzzer and X182 cross-check reads (C4, C5).

Remediation is complete with no blocker or major left unaddressed in the audit phase; a repeat
review is not needed for the coverage additions (no new blocker or major), per the review loop.
