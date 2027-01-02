# X138 — Price part of the default learner library

`planned_fits()`, the learner checks and long-fit warnings now identify the work they can price. Both forests and regression lasso missed the calibration tolerance on a test design. A forest can take most of the time, so X163-F10 remains open.

The tests check the accepted coefficients against frozen predictions, the three exclusions, thread extrapolation and the lasso boundary. No estimate or inference rule changes. Whole-fit timing checks follow on Google once the build has a commit.

## Release note

- `planned_fits()` and `result.diagnostics.learners()` now estimate time for boosting and for lasso classification with enough events per column. The estimate omits the forest, which can take most of the run. A long fit can still start without a `CostWarning`.

Docs-waiver: docs/user-guide/refutation.md: Refutation repeats a fitted analysis without a fresh learner-time warning. Its tests and counts are unchanged. The learner checks and their cost statement are covered in methods-learners.md.
