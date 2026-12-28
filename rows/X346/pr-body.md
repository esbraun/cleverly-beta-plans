<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqFEcnQeWMLvMfnRuzgFy235)_

## What this changes

A study now owns its data. Before this change a container held views of the caller's frame, so
ordinary pandas code such as `df.loc[df.A == 1, "Y"] = 0` moved the next estimate of a study
already built from `df` (1.48 became -1.94 in the reproduction), every refit of a kept result and
every refutation, with no warning.

- Every column or array a container reads from the caller is copied, through `column_array` and at
  each read that skips it. `matrix_from_columns` already built a new matrix and does not copy twice.
- `CausalData`, `MediationData`, `LongitudinalData`, `ContinuousSurvivalData` and
  `ContinuousLongitudinalData`, and the records inside them, refuse an ordinary write to their arrays
  (`utils.frames.freeze_arrays`). A learner that writes to its input can no longer change the study's
  covariates.
- The columns a study keeps for `assess_score` and `targeting_curve` are copied for polars and Arrow
  too (`utils.frames.own_frame`). Neither library copies its buffers on request.

Read `src/cleverly/utils/frames.py` first. This is part A of the row. Part B, the learners and
settings a result holds, is a later pull request.

For the release notes: **Fixed:** an in-place edit of the data frame after a study was built changed
its later estimates and refits. **Changed:** writing to an array of a study's data raises `ValueError`.

Row: X346

## Evidence

- Estimates, variances, influence curves, statuses, labels and summaries of all 253 kinds of the
  capability sweep (850 estimates) equal main bit for bit. No study can move, so none is rerun.
- Containers in those 253 kinds with a writable array: 0, against 251 on main.
- `tests/unit/test_data_ownership.py` edits the frame or array after the build, for 15 containers in
  six frame layouts and 18 array routes. It has 134 cases. On main most of those that main can run fail, the
  learner that writes to its input included.
- Traced peak of a point fit at 100,000 rows by 20 covariates: 77.1 MB against 76.3 MB in sample,
  81.7 MB against 80.9 MB cross-fitted.

Not covered: a container built with `dataclasses.replace` or its constructor shares the arrays it was
given, as before. `docs/architecture-invariants.md` now says so.

Shared tests edited: `test_capability_row_sweep.py` gains the writable-array assertion on every kind.
`test_continuous_survival_refute.py` wrote into a container and now asserts the refusal.
`test_history_rows.py`, `test_riesz_persistence.py` and `test_rank_exposures_retention.py` wrote into a
container or compared its array by identity, and now assert the refusal or compare shared memory.
`test_covariate_frame.py` drops its assertion that the covariates are writable.

## Docs

Updated: `docs/user-guide/data-design.md`, `docs/architecture-invariants.md`,
`docs/technical-reference/nuisance-learners.md`.

Docs-waiver: docs/technical-reference/continuous-time-longitudinal.md: no estimate, option or refusal of the fit changes, only who owns the data arrays
Docs-waiver: docs/technical-reference/continuous-time-survival.md: no estimate, option or refusal of the fit changes, only who owns the data arrays
Docs-waiver: docs/technical-reference/inference.md: no variance or interval changes, and the page says nothing of array ownership
Docs-waiver: docs/technical-reference/longitudinal-tmle.md: no estimate or option changes, and the page says nothing of array ownership
Docs-waiver: docs/technical-reference/mediation.md: only the confounder column is now copied, and no result changes
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: no estimate or option changes, and the page says nothing of array ownership
Docs-waiver: docs/technical-reference/replicate-weights.md: the replicate record only becomes read-only, and its values are the same
Docs-waiver: docs/user-guide/estimands.md: the page describes estimands, and none of them changes
Docs-waiver: docs/user-guide/longitudinal-estimators.md: the page describes estimator choices, and none of them changes
Docs-waiver: docs/user-guide/longitudinal-plans.md: the page describes treatment plans, and none of them changes
Docs-waiver: docs/user-guide/longitudinal.md: the data design page owns the copy rule for every design
Docs-waiver: docs/user-guide/mediation.md: the data design page owns the copy rule for every design
Docs-waiver: docs/user-guide/survival-exact-times.md: the data design page owns the copy rule for every design
Docs-waiver: docs/technical-reference/validation-methods.md: exposure ranking gives the same fits and numbers, and only a skipped check moved
Docs-waiver: docs/user-guide/methods-learners.md: only the docstring of an internal helper changed, and learners get the same input
Docs-waiver: docs/user-guide/rank-exposures.md: the ranking gives the same fits and numbers, and only a skipped check moved

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4b54LR9N1RP7sd2XQJ
