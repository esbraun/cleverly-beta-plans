# X138 plan, part A: state the default learner library's cost before the fit runs

Status: revision 2 (2026-12-07), after [plan review 1](plan-review-1.md) (approve with changes;
every finding folded in below). Part B (the kernel chokepoints in [scope.md](scope.md): Super
Learner gathers, `GLM` rank detection, the L1 path) is assessed after part A merges and gets its
own plan.

## Problem

Plan section 4 of the library audit ("Usability of defaults") classes every route's default
configuration by its R1 wall time (100k rows x 100 covariates, 4 cores). Over 4 h is "unusable",
and an unusable default is a major finding unless the library states its cost before the fit
runs, from `planned_fits`, and names a cheaper option.

Every longitudinal default measured so far is unusable, and nothing states its cost:

| route | default learners at R1 | with CatBoost at R1 | source |
| --- | --- | --- | --- |
| LTMLE always vs never, 5 nodes | timed out at 5 h | 22 min | [X163-F10](../../external-review/library-audit-2026-12-06/findings/X163-F10.md) |
| IPSI, three tilts | timed out at 5 h | 56 min | `audit-evidence-X157.md` (plans #1449) |
| discrete survival, 20 intervals | timed out at 5 h | 61 min | `audit-evidence-X168.md` (plans #1471) |

X159 (EP and projection) and X179 runner A report the same; their routes join the R1 checks below
once their evidence files land. Until then part A's disposition covers the three rows above.
p01 puts the point ATE at R1 with the default library at about 27 core-hours, an extrapolation:
2 slots x 10 folds x 6 fits of each candidate, at about 650 s per forest fit
([p01](probes/p01-results.md)).

The cost comes from one candidate. The default library
([`default_library`](https://github.com/esbraun/cleverly-tmle/blob/main/src/cleverly/learners/library.py))
holds:
- histogram gradient boosting, 200 iterations;
- a 300-tree random forest, `min_samples_leaf=10`;
- a lasso: `LogisticRegressionCV` with saga, 8 penalties and 5 folds, or `LassoCV`.

The default Super Learner uses 5 inner folds plus a refit, so each candidate fits 6 times per
nuisance fit. In p01 the forest takes 82% to 99% of that time, which grows about as n^1.3. The
regression forest also reads every column at each split (scikit-learn's `max_features=1.0`).

Threads matter as much as the library. With the default `threads_per_fit=None` the forest and
the lasso's cross-validation run on one thread (`n_jobs=1` in the library), while gradient
boosting uses every OpenMP thread. An integer `threads_per_fit=k` sets those `n_jobs` to k, with
bitwise-equal results ([`Runtime`](https://github.com/esbraun/cleverly-tmle/blob/main/src/cleverly/methods.py)).
`n_jobs=k` runs k fits at once. On 4 cores the default fit therefore leaves about 3 of them idle
for most of its time. Neither thread setting changes a number.

## What part A does

### 1. A priced count in `planned_fits`

- **Fit sizes.** `Count` (`src/cleverly/_planned_fits.py`) gains `sizes: Counter[(label, task, rows)]`,
  which holds the number of fits of each default-library candidate at each training-row count.
  `add` and `scaled` multiply these counts, never sum the rows, because cost grows as rows^a.
  `_count_super_learner` fills it in two ways:
  - from the realized inner folds when it draws them, giving each fold's own training rows;
  - otherwise from `y.size x (V-1)/V` for each of the V inner fits and `y.size` for the refit.

  A one-vs-rest multiclass ensemble adds one binary ensemble per level, as it is counted now.
  `nominal` counting uses the nominal fold count.
- **Which candidates are priced.** A candidate is priced only when its ensemble
  `_follows_threads()` (library `None` or `DefaultLibrary`) and its name is one of the three
  default members. The classifier density-ratio route adds `UnitGroupedLogisticCV` and
  `DoseSecondOrder` on stacked rows. Those, any user learner, and every survival engine's direct
  writes to `candidates` stay unpriced, and the record says so.
- **Design widths.** Each engine's `_planned_fits` passes `widths: {role: columns}` to
  `PlanBuilder.build`, the width of the design that role's learner reads:
  - the treatment model reads W, and the outcome model reads (A, W) or its arm interactions;
  - a screened learner reads its screen's columns;
  - longitudinal and survival engines give the widest design of each role, and say so in the
    record (their designs widen by node or interval).

  A test checks that every engine reports a width for every role with a priced row.
- **The model.** A new module, `cleverly/learners/_cost.py`, prices one fit:
  core-seconds = c x rows^a x width^b per (member, task), from the calibration below. It prices
  the default library's own members only. The library makes no claim about a learner the user
  passes (Eric 11-29).
- **On the record.** `PlannedFits` gains `default_core_hours`: a `(point, low, high)` estimate,
  or `None` when nothing is priced. `summary()` prints:
  - core-hours, and a wall-time line at the thread settings in force;
  - whether any default-library row was left unpriced, and its fits.

  `to_frame()` gains no column. `refit_plan`, `planned_refits` and `rank_exposures_plan` fill
  the field through the same `Count`, multiplied by their replicate counts.

### 2. A warning before the fit

- **Where.** Each engine's `fit` checks after its preflight, using the data it already prepared
  and the folds it already drew. This is the one place both the study API and a direct estimator
  (`LTMLE(...).fit`) pass through. The plan step runs under `suppressed(DataWarning)` so that
  preparation warnings are not raised twice. A refusal that only the plan step raises skips the
  warning; it never refuses a fit that would run.
- **No size gate.** The check runs whenever a slot resolves to the default library. Its cost is
  `planned_fits`' own cost, measured at R1 on every engine as an acceptance item: under 2 s, and
  under 1% of the same fit with CatBoost. An engine whose plan step misses that bound gets a gate
  that counts its fits, nodes and intervals, not rows x width.
- **When.** It fires when the high end at the settings in force passes 1 h.
- **How.** A new `CostWarning(UserWarning)`, emitted through a new unrecorded helper in
  `_warnings.py`, named as an allowed exception in
  `test_every_package_warning_goes_through_the_recorder`. The warning is therefore not stored on
  the result, and no study artifact or saved result changes.
- **What it says.** The planned priced candidate fits, the core-hours and wall-time ranges, and
  which candidate dominates. It names the cheaper options in this order:
  1. `threads_per_fit` and `n_jobs`, which change no number;
  2. a Super Learner without the forest, built by the user;
  3. a gradient-boosting learner of their choice (CatBoost, LightGBM, scikit-learn's histogram
     boosting).

  It names `planned_fits` as the way to price a choice. Fewer folds is named as a user choice,
  not as a fix.

### 3. Docs

- `docs/user-guide/run-time-and-memory.md`: a section on the default library's cost (p01, the
  R1 witnesses, the warning, `default_core_hours`), linked to its "Use more cores" section.
- `methods-learners.md`: its cost notes point there.
- `longitudinal-estimators.md` and `survival-fitting.md` link to the section.
- `docs/api/exceptions.md`, the object index and the `cleverly.exceptions` export for
  `CostWarning`.
- The `PlannedFits` docstring and its summary snapshots.
- A `docs_map` area for `_cost.py`.
- A note that the lasso's internal cross-validation is priced as part of the member.

`scope-and-refusals.md` needs nothing: the change is a warning, not a refusal.

The default library itself does not change in part A: no member, setting or fold count. That
choice is Eric's (decision card in the thread). A cheaper default would be part A2, with the
studies it moves listed and regenerated.

## Calibration, a run-only brief before implementation

- **Data.** `rows/X138/probes/p02_calibrate.py` builds its designs from the audit harness's
  mixed generator (`harness/data.py`: 70% correlated continuous, 20% binary, 10% categorical),
  encoded as the library encodes them. The outcome comes from the harness's signal: binary for
  classification, continuous for regression.
- **Grid.** It times one fit of each (member, task) on rows {5k, 10k, 30k} and encoded widths
  {30, 100, 355}, 2 repeats (1 at 30k).
- **Settings.** One process at a time, BLAS and OpenMP at one thread, at a pinned cleverly-tmle
  commit, on a 4-core cloud session, one cell after another.
- **Held out.** Acceptance points at 90k rows (R1's training size) and width 100 and 355, one
  repeat each, not used in the fit.
- **Runner.** The run is several hours, mostly the 90k regression forests, so it goes to a
  run-only runner under a brief (`rows/X138/brief-calibrate.md`) that pushes a checkpoint after
  each cell.
- **The fit.** log seconds = log c + a log rows + b log width, per (member, task).
- **Accuracy, declared now.** At every held-out point the model's point estimate must be within
  a factor of 1.5 of the measured time.
- **The range.** Its spread is a declared assumption, not a measurement: the 1.5 factor, times
  2 for other hardware. All calibration ran on one machine. A later laptop run may replace the
  assumption.
- **If a point fails.** The model form is revised, for example with a rows-by-width term, and
  refit on the calibration grid only. The held-out points are then checked again. Widening the
  range to pass is not allowed.

## Checks

- **Unit:**
  - `sizes` multiplies under `add` and `scaled`, and gives the right rows on:
    - a hand-built binary ensemble;
    - a three-class one-vs-rest ensemble;
    - an ensemble with realized folds and one at its nominal folds.
  - `default_core_hours` is `None` with explicit learners in every slot, and set when one slot
    is default.
  - Every engine reports widths.
- **The warning:**
  - With a fake cost model it fires when over the line.
  - It is silent under the line and with explicit learners.
  - It fires before any learner, shown by the `note_learner_fit` counter reading zero when the
    warning is raised.
- **No change.** With the line forced to 0, the estimates, `fit_warnings`, folds and
  `np.random` state are identical to a fit without the check.
- **Wall-time witnesses.** Three default fits, measured once in a probe and committed as a
  record:
  - point ATE at 20k x 30;
  - LTMLE at 10k x 20 with 3 nodes;
  - discrete survival at 10k x 20 with 5 intervals.

  Each must be within a factor of 1.5 of the point estimate at the settings it ran with. The
  same failure rule applies. As a mutation control, the forest's row exponent set 0.3 lower must
  move at least one witness outside the factor.
- **R1 statements.** `planned_fits` (no fit) on the routes of X163, X157 and X168 at 100k x 100
  states a low end above 5 h at their harness settings, consistent with the timed-out cells. The
  same holds on X159's and X179's routes when they land. The plan step's time on each engine
  meets the bound above.
- **Targeted tests.** The new module, `tests/unit/test_planned_fits*.py`,
  `tests/unit/test_fit_warnings.py` and the docs prose test, per the project rule.

## Affected studies and invariants

No result changes: estimates, folds, seeds and learner calls are untouched, and the warning is
not recorded. Study moved: none. `planned_fits` stays exact; the new field is a separate
estimate and is labelled as one.

## Disposition

Part A gives X163-F10 and its witnesses (X157, X168; X159 and X179 once their routes are
checked) a stated cost before running, with cheaper options named. Under plan section 4 each
then becomes information for Eric. TRACKER fix-table entry 9f closes when part A merges.
