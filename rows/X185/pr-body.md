## X185 · Point TMLE interval support

Start with `tests/unit/test_outcome_tail.py`. Two populations can produce exactly the same observed outcomes and have effects of opposite sign. With true ATE +0.25, the fixed rare-cost sample has no treated shock and an interval from −0.757 to −0.740. The Gaussian control covers the truth. None of these observed samples can establish safe tails.

For ordinary point TMLE arm outcomes with a binary treatment, intervals without declared continuous bounds now carry experimental support and an explicit warning. The binary and bounded cases state their population assumptions. Read the condition alongside the estimate, even with warnings suppressed. The estimates, intervals, inference status and numerical methods are unchanged. This change makes no claim of improved coverage.

## Evidence and regeneration

The canonical continuous fit used a bounded Beta law without declared bounds. The asymmetric-wald-intervals study measures skew adjustment under its own laws. Neither establishes performance for unseen shocks. No registered results need regeneration. The configuration recorder retains the original matches. Public replication records retain outcome conditions, while the registered property writer transcribes numerical fields. Existing study measurements, verdicts, seeds, thresholds, controls and exemptions are unchanged.

The 69 affected keys cite the following evidence across point, interval and band operations.


band-t-reference, canonical-cvtmle, canonical-stratified-incremental-msm, canonical-stratified-tmle, canonical-tmle, case-control-known-prevalence, cde-tmle, clustered-few-cluster-tmle, clustered-in-sample-tmle, clustered-tmle, clustered-unequal-cvtmle, composite-missing-drtmle, default-simultaneous-bands, fold-evaluated-cvtmle, fold-evaluated-strata, fold-targeted-cvtmle, full-refit-bootstrap-and-derived-contrasts, known-mechanism-sample-weights, known-score-att, known-treatment-mechanism, learned-weighted-tmle, mar-attributable-tmle, mar-natural-course-tmle, mar-tmle, option-outcome-by-arm, option-stopping-point, option-treatment-adjustment, repeated-crossfit-tmle, replicate-weight-tmle, stacked-mar-arm-indexed-cvtmle, stacked-mar-natural-course-cvtmle, two-phase-tmle, weighted-tmle

## Shared checks

The option, arm-specific outcome, support-key and support-label tests distinguish a licensed configuration from the interval returned to the user. They retain the numerical controls, row identity and independent reasons. Binary fixtures isolate supported multiplier bands. The zipper and E-value tests preserve their numerical and mutation checks while requiring each applicable condition once. Tutorial callbacks check revised readings alongside their original fit and figure checks.

## Local verification

Fixed-sample regressions failed on the original labels and passed after the change. Targeted checks include the support grid, replay, retargeting, assessment, plots, simulation, E-values, provenance and the capability sweep.

The population-impact notebook exposed a timing issue in the output comparison. A warning split identical printed text at different positions. The checker now moves stderr aside before it merges adjacent text chunks. Tests retain display boundaries, stream content and order within each stream. The prose ledger drops a resolved paragraph-length finding.

All 11 changed notebooks reproduced through the kernel checker. The 50 figures retained identical RGB pixels. The 102 targeted fast tutorial checks and nine applicable slow checks passed. TWINS and the external-data pilot have no matching slow test. Ruff, format, mypy, prose, nox docs, docs impact without waivers, and 4,316 integration tests passed.
