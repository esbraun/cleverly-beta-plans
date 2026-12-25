# X316 visit-five evidence corrections

2026-12-24. [Review](visit-five-review.md) at plans `d30c68e67b59`. Library
`6c0303eb869fa732a01a52062e47d7f30f11d98b` on `codex/x316-risks` changes only
`docs/technical-reference/method-evidence/survival-dr-tmle.md`. The earlier
theorem correction remains in place. Static source and diff inspection only.

The page separates the 200,000-unit draw from its 16,000-unit standardization
(archive `3f90bc5:X91-F-study-review.md:105–119`). The arm risks challenge
targeting. The contrast still checks inference. The paired statistic is the
absolute value of a cell mean after standardization, with no implication for
individual draws or coverage differences (`tests/studies/survival_dr_tmle.py:394–411`
and the nine known rows of `tests/canonical/survival_dr_tmle/paired-difference.csv`).
The page distinguishes the guards, later interval scales, possible binding
errors and the user's responsibility for nuisance checks.

## Public limits after X329

Library `42b6aabcc3b3075e6deeb0a48a461db03fb56e9f` implements the limits
proposed at plans `b15f1f8183cb` on top of `1048d864bf3` (includes X329
#1315). Only the G51 limits in `src/cleverly/_support_rows.py` changed
in production. Keys, qualifiers, attribution, cells and verdicts stand.
The public readings below summarize the text.

**Shared.** Law L-S used two normal baseline covariates, one event type, binary
baseline treatment held over five visits and right censoring. Primary checks
covered both risks and their difference at visit five only, with ten folds
and 6,000 draws at each of n = 1,000, 4,000 and 16,000. Reversing the difference
uses the same evidence. Recorded intervals were symmetric Wald. Rechecking
range-logit levels preserved passing verdicts. MOVER and skew-t had no new
primary runs. No weights, clusters or external comparator. You choose and
validate your learners using the tools in “Choosing and checking learners”
in the user guide. The label cannot guarantee coverage on your law.

**Estimated.** The observational study estimated every nuisance using logistic
models correctly specified before bounding. Primary coverage was 0.9415–0.9525.
The difference calibration check at n = 16,000 gave SE ratio 0.995 and coverage
0.946 over 3,600 draws. Fits that warned at max_iter stayed in the readings
(10.7% at 1,000 and 2.8% at 16,000). Fixed bounds can leave first-order error
even with correct models. No verified bound shows negligible error for these
fits. With any mechanism estimated, guard=() uses ordinary hazard LTMLE evidence.

**Declared.** The randomized study declared assignment at visit one and
retention at visits two through five. The hazard model omitted W2. Arm coverage
was 0.9457–0.9550 and difference coverage 0.9485–0.9560. A binding floor can
leave persistent drift with a wrong hazard. For a matching fully declared fit,
guard=() shares this evidence because both guards target the same bounded
hazard score. Stopping rules differ. Only the corrected fit faced primary checks.
Hazard LTMLE was a paired reference.

The estimated limits retain the in-sample gradient-boosting warning as a
separate descriptive check.

## Verification and review

`tests/unit/test_survival_guard_support.py` now checks the returned limits
on both arms and the difference in the existing estimated and fully declared
cases. This catches a missing public qualification even if the selected row
ID stays right. The two declared guards must report the same limitation on
the paired reference. Estimated fits must disclose stops and unresolved
first-order error. No new fits, exemptions or threshold changes. Include
these assertions in implementation review and the eventual PR description.

Static inspection found no generated page reproducing these limits.
`src/cleverly/_support.py:4616–4630` passes them to the support record.
Ruff check and format check passed on both changed files. No Python, tests,
probes or studies ran here. Check both guard tests when authorized and
review the limits and evidence page together in repeat statistical review.
The [G51 hold](g51-revision.md) remains. No scope decision, label change,
study authorization or rerun follows from these corrections.
