## X185 · Point TMLE interval support

Start with `tests/unit/test_outcome_tail.py`. Two populations can produce exactly the same observed outcomes and have effects of opposite sign. With true ATE +0.25, the fixed rare-cost sample has no treated shock and an interval from −0.757 to −0.740. The Gaussian control covers the truth. None of these observed samples can establish safe tails.

For ordinary point TMLE arm outcomes with a binary treatment, continuous-outcome intervals without declared bounds now carry experimental support and an explicit warning. The binary and bounded cases state their population assumptions. Read the condition alongside the estimate, even with warnings suppressed. The estimates, intervals, inference status and numerical methods are unchanged. This change makes no claim of improved coverage.

## Evidence and regeneration

The canonical continuous fit used a bounded Beta law without declared bounds. The asymmetric-wald-intervals study measures skew adjustment under its own laws. Neither establishes performance for unseen shocks. No registered results need regeneration. The configuration recorder retains the original matches. Public replication records retain outcome conditions, while the registered property writer transcribes numerical fields. Existing study measurements, verdicts, seeds, thresholds, controls and exemptions are unchanged.

The 69 affected keys cite the following evidence across point, interval and band operations.


band-t-reference, canonical-cvtmle, canonical-stratified-incremental-msm, canonical-stratified-tmle, canonical-tmle, case-control-known-prevalence, cde-tmle, clustered-few-cluster-tmle, clustered-in-sample-tmle, clustered-tmle, clustered-unequal-cvtmle, composite-missing-drtmle, default-simultaneous-bands, fold-evaluated-cvtmle, fold-evaluated-strata, fold-targeted-cvtmle, full-refit-bootstrap-and-derived-contrasts, known-mechanism-sample-weights, known-score-att, known-treatment-mechanism, learned-weighted-tmle, mar-attributable-tmle, mar-natural-course-tmle, mar-tmle, option-outcome-by-arm, option-stopping-point, option-treatment-adjustment, repeated-crossfit-tmle, replicate-weight-tmle, stacked-mar-arm-indexed-cvtmle, stacked-mar-natural-course-cvtmle, two-phase-tmle, weighted-tmle

## Shared checks

The option, arm-specific outcome, support-key and support-label tests distinguish a licensed configuration from the interval returned to the user. They retain the numerical controls, row identity and independent reasons. Binary fixtures isolate supported multiplier bands. The zipper and E-value tests preserve their numerical and mutation checks while requiring each applicable condition once. Tutorial callbacks check revised readings alongside their original fit and figure checks.

## Local verification

Fixed-sample regressions failed on the original labels and passed after the change. Targeted checks include the support grid, replay, retargeting, assessment, plots, simulation, E-values, provenance and the capability sweep.

The population-impact notebook exposed a timing issue in the output comparison. A warning split identical printed text at different positions. The checker now moves stderr aside before it merges adjacent text chunks. Tests retain display boundaries, stream content and order within each stream. The prose ledger drops a resolved paragraph-length finding.

All 11 changed notebooks reproduced through the kernel checker. The 50 figures retained identical RGB pixels. The 102 targeted fast tutorial checks and nine applicable slow checks passed. TWINS and the external-data pilot have no matching slow test. Ruff, format, mypy, prose, nox docs, and 4,316 integration tests passed.

## Test portability

The warning is pinned in the public exports. Natural-course frames and band controls check the exact applicable conditions. The repeated-fit diagnostic check still catches nonfinite numbers without mistaking the start of “inference” for infinity.

Reassignment files now hash in the recorded case-sensitive order on both platforms. The tamper test uses a directory junction if Windows denies a symlink. The band fixture writes the exact LF bytes it hashes, and source scanners compare portable paths. Importing longitudinal designs no longer loads the Unix peak-memory module until a pilot needs it. Only the worker-kill test requires fork. It passes on Linux. A separate test forces the serial fallback and checks the caller process, thread and result order on both systems.

Docs-waiver: docs/user-guide/refutation.md: The reassignment test still uses the same inputs, defaults and verdicts. The ordering change concerns the filenames used to verify saved validation records.

## Numerical checks and memory

The Windows run also exposed allocation peaks and platform-specific reference calculations. The R-loss assembly releases the original matrix before forming the Schur correction. The deep survival path multiplies into an independent gather. The old allocation sequence failed four existing memory checks and the new sequence passed with unchanged bounds. Comparisons with the original functions matched bit for bit in 90 assemblies and paths, 15 selections and 36 conditional-risk calls. The registered fits and results do not move.

The test for adaptive IPTW compares each solver with matching array strides and reconstructs the propensities. A 60-digit Decimal calculation replaces the platform-dependent long-double reference, checked against 80 digits. The fold tie mutation moves the minimum by exactly one representable step. The hazard test checks each cause against the normalized logits, a zero no-event probability and an exact equal-logit control. The original adverse controls remain.

Docs-waiver: docs/technical-reference/adaptive-tmle.md: Earlier matrix release preserves the R-loss calculation, packed fold moments and memory bounds.
Docs-waiver: docs/technical-reference/continuous-time-survival.md: Reusing the gathered tail copy preserves the deep-pair recurrence, ordinary quotient and block memory budget.
Docs-waiver: docs/user-guide/survival-exact-times.md: The temporary product uses less space inside a block. Group sizes, caching and memory checks are unchanged.
Docs-waiver: docs/user-guide/trial-with-external-data.md: Earlier matrix release leaves the candidate terms, memory checks and worker limits unchanged.

## Final local gate

The first Windows run exposed stale support expectations and portability failures. On the repaired head, the full local fast suite passed with 81,692 passed, 2,827 skipped and 11 expected failures (`python -m pytest -v -n auto --dist loadgroup` with four workers). The four numerical modules passed all 281 tests on Windows and Linux. The portability selection passed 107 on Windows with the fork-only skip and all 108 on Linux. The docs build and impact check passed, including the five page-specific waivers above.

## Linux worker memory check

CI exposed a process-pool race in the adaptive TMLE memory test. Importing the library after a lightweight first task could trigger worker retirement. Both workers now load the estimator at startup. The test charges each worker’s higher startup or fit peak, checks growth separately and fails on a lost process. The memory limits and production code are unchanged. The 18 tests in the module passed on Linux 3.11 and 3.13. A forced retirement reproduced the earlier failure, and the missing-worker and undersized-budget controls failed as required.
