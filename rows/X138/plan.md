# X138 plan, part A: state the default learner library's cost before the fit runs

Status: draft for plan review 1 (2026-12-07). Part B (the kernel chokepoints in
[scope.md](scope.md): Super Learner gathers, `GLM` rank detection, the L1 path) is assessed after
part A merges and gets its own plan.

## Problem

Plan section 4 of the library audit ("Usability of defaults") rates every route's default
configuration by its R1 wall time (100k rows x 100 covariates, 4 cores). Over 4 h is "unusable",
and an unusable default is a major finding unless the library states its cost before the fit
runs, from `planned_fits`, and names a cheaper option.

Every longitudinal default measured so far is unusable, and nothing states the cost:

| route | default learners at R1 | with CatBoost at R1 | source |
| --- | --- | --- | --- |
| LTMLE always vs never, 5 nodes | timed out at 5 h | 22 min | [X163-F10](../../external-review/library-audit-2026-12-06/findings/X163-F10.md) |
| IPSI, three tilts | timed out at 5 h | 56 min | `audit-evidence-X157.md` (plans #1449) |
| discrete survival, 20 intervals | timed out at 5 h | 61 min | `audit-evidence-X168.md` (plans #1471) |

X159 (EP and projection) and X179 runner A report the same.

The point ATE at R1 with defaults was never run end to end. [p01](probes/p01-results.md) puts it
at about 27 h on one core (an extrapolation): 2 slots x 10 folds x 6 fits of each candidate, with
a 650 s forest per fit.

The cause is one candidate. The default library ([`library.py`](https://github.com/esbraun/cleverly-tmle/blob/main/src/cleverly/learners/library.py)
`default_library`) holds:
- histogram gradient boosting (200 iterations);
- a 300-tree random forest (`min_samples_leaf=10`, `n_jobs=1`);
- a lasso (`LogisticRegressionCV` with saga, 8 penalties and 5 folds, or `LassoCV`).

The default Super Learner has 5 inner folds plus a refit, so each candidate fits 6 times per
nuisance fit. In p01 the forest takes:
- 82% to 99% of a nuisance fit's time;
- time that grows about as n^1.3;
- as a regressor, 3.3 times the classifier's time at a third of the width, because scikit-learn's
  regressor considers every column at each split (`max_features=1.0`).

## What part A does

1. **A cost estimate in `planned_fits`.**
   - `Count` (`src/cleverly/_planned_fits.py`) gains the training rows of each candidate fit, by
     candidate label and task. `_count_super_learner` knows both: `y.size` for each inner fold
     and the refit, and `task`. Every one of the 71 call sites goes through `_count_into`, so
     none of them changes.
   - A new module, `cleverly/learners/_cost.py`, holds a calibrated model for the default
     library's own members only: seconds = c x rows^a x width^b on one core, per (member, task).
     The library makes no claim about a learner the user passes (Eric 11-29: the user brings
     their own learner).
   - `PlannedFits` gains `default_seconds`, a `(low, high)` range in seconds or `None`. It sums
     the model over the default-library candidate fits, at the widest design the fit builds:
     - point and mediation fits: the encoded adjustment width;
     - longitudinal fits: the widest history design;
     - survival fits: the stacked design width.

     Using the widest design makes the high end an upper estimate. The range is the model's
     calibration spread widened to cover a 2x hardware spread.
   - `summary()` prints the range in hours with "default library, one core". `to_frame()` gains
     no column, because the estimate is per call, not per row.
2. **A statement before the fit.**
   - `IdentifiedEffect.estimate` (study.py) already holds `_counted_fits`. When any nuisance slot
     resolves to the default library and n x width is above a gate (about 2 x 10^6 cells, where
     the plan step stays under a second), it computes the plan and reads `default_seconds`.
   - When the high end passes 1 h, it emits a new `CostWarning(UserWarning)` before the first
     learner. The warning gives:
     - the planned default-library candidate fits;
     - the estimated range in hours;
     - which candidate dominates;
     - the cheaper options: pass a gradient-boosting learner such as
       `HistGradientBoostingClassifier()`, CatBoost or LightGBM as each learner, and use
       `planned_fits` to price a choice.

     Fewer folds is named as a user choice, not a fix.
   - The warning is not recorded on the result (not a `FitWarning`), so no study artifact or
     saved result changes.
   - A direct estimator (`LTMLE(...).fit`) gets the same check through one helper that each
     engine's `fit` calls with its own `_planned_fits` (every engine has one: `grep -rn "def _planned_fit"
     src/cleverly`), gated the same way.
3. **Docs.**
   - `docs/user-guide/run-time-and-memory.md` gains a section on the default library's cost. It
     gives p01's per-fit times, the R1 witnesses above, the warning, and how to read
     `default_seconds`.
   - The longitudinal and survival guides link to it.
   - `scope-and-refusals.md` needs nothing, because the change is a warning, not a refusal.

The default library itself does not change in part A: no member, setting or fold count. That
choice is Eric's (decision card in the thread). If he picks a cheaper default, it becomes part A2,
with the studies it moves listed and regenerated.

## Calibration (before implementation)

`rows/X138/probes/p02_calibrate.py` times each (member, task) on a grid of rows {5k, 10k, 30k}
and widths {30, 100, 355}, one core, 2 repeats. It runs in this thread's cloud session in under
2 h. It fits log seconds = log c + a log rows + b log width per (member, task) and records
(c, a, b) and the largest residual. The constants go into `_cost.py` with the pin and the probe
path. The range is:
- low: exp(fit - max residual) / 2;
- high: exp(fit + max residual) x 2.

For the lasso the model is read at its realized settings (8 penalties, 5 folds), which the
library fixes.

## Checks

- **Unit:**
  - `Count` row sums equal rows x fits on a hand-built ensemble: 2 classes and 1 nested
    ensemble.
  - `default_seconds` is `None` with an explicit learner in every slot, and set when one slot is
    default.
  - The warning fires above the gate on a fake cost model, and is silent below it and with
    explicit learners.
  - It fires before the first learner fit: a learner that records its fit time, against the
    warning's time.
- **Prediction witness, the acceptance test of the cost model:** three default fits, run once in
  a probe and committed as a record:
  - point ATE at 20k x 30;
  - LTMLE at 10k x 20 with 3 nodes;
  - survival at 10k x 20 with 5 intervals.

  Each measured wall time must lie inside the predicted range. A mutation control, the forest's
  exponent set to 1.0, must put at least one witness outside its range.
- **R1 statement:** `planned_fits` on X163's route at 100k x 100 (no fit) states a range whose
  low end is above 5 h, consistent with the timed-out cell. The same holds on X168's survival
  route and X157's IPSI route.
- **Targeted tests:** the new test module, `tests/unit/test_planned_fits*.py` and the docs prose
  test, per the project rule.

## Affected studies and invariants

No result changes: the estimate, the folds, the seeds and the learner calls are untouched. The
warning runs before the fit, from a computation the study already exposes. Study moved: none.
`planned_fits` stays exact: the new field is a separate estimate, labelled as one.

## Disposition

Part A closes X163-F10 and its witnesses (X157, X159, X168, X179) under plan section 4: a stated
cost before running, with a cheaper option named, turns each into information for Eric. The
TRACKER fix-table entry 9f closes when part A merges.
