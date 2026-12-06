# X147 findings review 1 (2026-12-06)

A fresh reviewer (review model) reran the blocker and major repros at cleverly-tmle `7fec4e78`,
tried to refute each finding, deduplicated against the earlier external reviews and read
coverage.md. Verdicts and remediation:

| finding | verdict | remediation |
| --- | --- | --- |
| F1 blocker | confirmed; explicit `treatment_adjustment=()` gives the same 0.3715, so the empty treatment model is the cause; not covered by `test_treatment_covariates.py` (constant columns only) | notes added: the summary prints "no covariates"; the fix must map twins across sources (a categorical indicator duplicating another column) |
| F2 major | confirmed; every unit test passes `selection_estimand` explicitly | none needed |
| F3 major | confirmed with changes: primary root cause is `validate.py:722-728` | root cause reordered; 39 real clusters plus NaN rows crossing the 40-cluster floor moved no label, so major stands; `from_arrays` and `LongitudinalTreatment` added (p25) |
| F4 | confirmed with changes: class `api`; the "benchmarking `C` drops both" clause rested on a probe bug | clause removed, class changed |
| F5, F6, F9, F10 | confirmed | F6 notes its overlap with F10 |
| F7 | confirmed with changes: `strata` also splits a string | item 1 rewritten; `treatment_adjustment` refuses a string, so the three roles disagree |
| F8 | confirmed | cross-referenced with F2 |
| F11 | confirmed with changes: line numbers 122 and 354 | fixed |

No earlier report of these root causes (codex deep review, its triage, other rows' findings).

Coverage gaps it listed, all closed in p24-p27: direct-engine agreement; frame mutation on
every backend and route; outcome shift and scale, noise covariate; ratio symmetry; bounded
outcome at its bounds; zero-weight row against a dropped row; NaN cluster ids on the other
containers; option-object names and defaults; matplotlib state; and the extra C3 inputs
(0-row frame, LazyFrame, MultiIndex columns, string outcome, phantom treatment category, junk
extra columns, reserved column name, weights with clusters, a study reused across estimands).
The positivity-label question goes to X182 in the row summary. New items found while closing
them were added to F3, F6 and F7.
