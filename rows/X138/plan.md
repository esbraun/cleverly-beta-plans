# X138 plan, part A: state the default learner library's cost before the fit runs

Status: revision 3 (2026-12-07), after [plan review 1](plan-review-1.md) and
[plan review 2](plan-review-2.md) (both approve with changes; every finding folded in below). Part B (the kernel chokepoints in [scope.md](scope.md): Super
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
  `nominal` counting uses the nominal fold count. `PlanBuilder.build` prices each row's sizes
  (below) and stores the result on the `PlannedFitRow` as `core_seconds` (point, or `None`) and
  `unpriced_fits`, so `PlanBuilder.absorb` and `planned_refits`, which combine `PlannedFits`
  objects rather than `Count`s, sum rows that already carry their price.
- **Which candidates are priced.** A candidate is priced only when its ensemble
  `_follows_threads()` (library `None` or `DefaultLibrary`) and its name is one of the three
  default members. The classifier density-ratio route adds `UnitGroupedLogisticCV` and
  `DoseSecondOrder` on stacked rows. Those, any user learner, and every survival engine's direct
  writes to `candidates` stay unpriced, and the record says so.
- **Design widths.** Each engine's `_planned_fits` passes `widths: {role: columns}` to
  `PlanBuilder.build`, the width of the design that role's learner reads:
  - the treatment model reads W, and the outcome model reads (A, W) or its arm interactions;
  - a screened learner reads its screen's columns;
  - longitudinal and survival engines, whose designs widen by node or interval, give the
    narrowest and the widest design of each role. The point estimate prices each row at the
    mean of the two, the low end at the narrowest and the high end at the widest, so neither
    end leans toward the R1 check below.

  A test checks that every engine reports a width for every role with a priced row.
- **The model.** A new module, `cleverly/learners/_cost.py`, prices one fit:
  core-seconds = c x rows^a x width^b per (member, task), from the calibration below. It prices
  the default library's own members only. The library makes no claim about a learner the user
  passes (Eric 11-29).
- **On the record.** `PlannedFits` gains `default_core_hours`: `(point, low, high)`, the sum of
  its rows' `core_seconds` in hours, or `None` when nothing is priced. The range is symmetric
  on the log scale: low = point / 3 and high = point x 3 (the 1.5 calibration factor times the
  declared 2x hardware assumption). Rows priced beyond the calibrated sizes (more than 90k
  training rows or 355 columns) are marked "extrapolated". `summary()` prints:
  - the core-hours range;
  - a wall-time bound: at best core-hours / cores (every core busy) and at worst core-hours (one
    thread), with the note that at `threads_per_fit=None` the forest and the lasso run on one
    thread, so the wall time sits near the worst case. No speedup is claimed between the
    bounds, because none is measured;
  - the default-library fits left unpriced, by candidate, and that forest prediction time is
    not priced.

  `to_frame()` gives each row's `core_seconds`. `refit_plan`, `planned_refits` and
  `rank_exposures_plan` sum the rows they combine.

### 2. A warning before the fit

- **Where.** Each engine's `fit` checks after its preflight, using the data it already prepared
  and the folds it already drew. This is the one place both the study API and a direct estimator
  (`LTMLE(...).fit`) pass through. The plan step runs under `suppressed(Warning)`, so no
  preparation warning is raised twice. A refusal that only the plan step raises skips the
  warning; it never refuses a fit that would run. An engine whose preflight already fits a
  learner (a tuned cap; a row the plan lists as unpreviewed) checks after that fit, and the
  warning says "before the main fits".
- **Only the outermost fit checks.** A `ContextVar` marks a fit in progress. A nested `fit`
  (bootstrap replicates, refits, refutation fits, `rank_exposures` candidates, `super().fit` in
  a subclass) skips the check, because the outer plan already counts its fits.
  `utils.parallel.map_parallel` carries the mark into each task, as it already carries the
  thread limit, so a replicate in a loky worker skips too. Tests: a bootstrap at `n_jobs=2`
  and a refutation each warn once.
- **No size gate.** The check runs whenever a slot resolves to the default library. Its cost is
  `planned_fits`' own cost, measured at R1 on every engine as an acceptance item: under 2 s, and
  under 1% of the same fit with CatBoost. An engine whose plan step misses that bound gets a gate
  that counts its fits, nodes and intervals, not rows x width.
- **When.** It fires when the point estimate's best-case wall time (point core-hours / the
  cores the fit may use) passes 1 h: a fit that would take over an hour even with every core
  busy. The cores are `os.cpu_count()` capped by `threads_per_fit x n_jobs` where those are set.
- **How.** A new `CostWarning(UserWarning)`, emitted with the existing
  `_warnings.warn(..., record=False)` (as `refute.py` and `_saved_version.py` do). It is not
  stored on the result, so no study artifact or saved result changes.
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
- **Grid.** It times one fit of each (member, task) on rows {5k, 10k, 30k} and harness p
  {8, 30, 100} (encoded widths 12, 106, 355), 2 repeats (1 at 30k). It records CPU seconds (process user plus system), the
  quantity the model prices, beside the wall time.
- **Settings.** BLAS and OpenMP at one thread, at a pinned cleverly-tmle commit, on a 4-core
  cloud session: two processes (one per task) side by side, each running its cells one after
  another, so at most 2 of 4 cores are busy.
- **Held out.** Acceptance points at 90k rows (R1's training size) at widths 106 and 355, one
  repeat each, not used in the fit. A reserve point at 60k rows, width 213, is timed in the
  same run and read only if the model form is revised.
- **Runner.** The run is several hours, mostly the 90k regression forests, so it goes to a
  run-only runner under a brief (`rows/X138/brief-calibrate.md`) that pushes a checkpoint after
  each cell.
- **The fit.** Two forms are declared now, per (member, task):
  - (i) log seconds = log c + a log rows + b log width;
  - (ii) form (i) plus a log rows x log width term.

  The form with the smaller leave-one-out error on the grid is chosen before any holdout is
  read.
- **Accuracy, declared now.** At every held-out point the model's point estimate must be within
  a factor of 1.5 of the measured time.
- **The range.** Its spread is a declared assumption, not a measurement: the 1.5 factor, times
  2 for other hardware. All calibration ran on one machine. A later laptop run may replace the
  assumption.
- **If a point fails.** The other declared form is fitted on the grid and judged once on the
  60k reserve set. If that also fails, part A ships the count without a price for that
  (member, task) and says so in the record. Widening the range to pass is not allowed.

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
    warning is raised, parametrized over every engine.
- **No change.** With the line forced to 0, the estimates, `fit_warnings`, folds and
  `np.random` state are identical to a fit without the check.
- **Whole-fit witnesses.** Three default fits, measured once in a probe and committed as a
  record:
  - point ATE at 20k x 30 at the default settings;
  - LTMLE at 10k x 20 with 3 nodes at `threads_per_fit=4`;
  - discrete survival at 10k x 20 with 5 intervals at `n_jobs=4`.

  Each fit's measured CPU seconds, including workers, must be within a factor of 1.5 of the
  point core-seconds. Its wall time must lie inside the stated wall bound. The same failure rule
  applies.
- **Mutation control.** Fix the forest's row exponent 0.3 lower and refit `c` on the grid. The
  mutated model must miss a 90k holdout by more than the factor of 1.5.
- **R1 statements.** `planned_fits` (no fit) on the routes of X163, X157 and X168 at 100k x 100
  states a low end above 5 core-hours, consistent with the timed-out cells. The harness ran every
  library on one thread, so there the wall time is the core time. The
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

## Deviations at implementation (2026-12-09, for implementation review 3)

Each is declared here before the PR, with its reason. None widens the CPU range or lowers a
check.

1. **Re-planning on raw arguments.** The check calls the engine's own `_planned_fits` on the
   `fit` arguments, so the preflight runs twice (once in the plan step, once in the fit), rather
   than reusing the fit's prepared data. It keeps every engine's fit code untouched; the cost is
   inside the plan-step bound (item 7).
2. **One width range per fit, not per role.** No engine passes `widths` by role. Every role is
   priced over the fit's one range: from its narrowest design (the mechanism covariates, or the
   earliest history) to its widest (the outcome design with the treatment and any mediators, or
   the last history with the current node), with the point at the mean width. Acceptable
   because the low and high ends still cover each role's own width; the point can sit above a
   narrow role's cost and below a wide one's.
3. **Nominal inner sizes.** Inner fits are always priced at `rows x (V-1)/V` with V the
   effective (capped) inner fold count, also where the plan step draws folds (a Super Learner
   nested in a library): the realized fold sizes are not read for the price. Fold sizes differ
   by at most one row from nominal, so the price does not move.
4. **A screened learner is priced at the full design width**, not its screen's columns: the
   screen's columns are known only after it is fitted. This overstates, never understates.
5. **`UnitGroupedLogisticCV` is priced as the lasso classifier** it wraps, rather than left
   unpriced, so the classifier density-ratio route states a cost.
6. **The best-case wall rule.** At `threads_per_fit=None` gradient boosting spreads over
   min(cores, OpenMP threads x `n_jobs`), the forest and the lasso over the `n_jobs` fits at
   once; with `threads_per_fit` set every member spreads over the cores. The OpenMP cap was
   added after the point witness ran under `OMP_NUM_THREADS=1`. The warning still fires on the
   point estimate's best-case wall time over 1 h.
7. **Plan step bound.** p06 (100k x 100, 4 cores) times the plan step on all eight checked
   engines: 0.06 to 1.9 s, except `BlipProjection` at 4.5 s (5x node designs and a per-cell
   presence check). It meets the 1% bound (the fit is about 76 core-hours) but not the 2 s
   bound. A gate would not help: the check must fire at exactly these sizes. Recorded as a miss
   of the 2 s bound for that engine, not gated.
8. **The stated wall time spans the CPU range.** The plan's "at best core-hours / cores, at
   worst core-hours" was implemented first at the point estimate. The point witness (p04) used
   1.11x the point CPU on one thread (inside 1.5x) and so ran 12% past a wall bound ending at
   the point: an upper end the model never supported, since it ignores the model's own error.
   The warning now states the wall time from the CPU range's low end, spread member by member
   over the cores each learner may use, to its high end on one thread. `SPREAD`, the 1.5x CPU
   check and the firing rule (the point's best-case wall over 1 h) are unchanged. p04 computed
   its `wall_pass` by the old rule while it ran; p07 (`probes/p07_wall_reread.py`) re-plans
   each witness without fitting and judges p04's measured wall seconds by the new bound, and
   that is the wall verdict recorded. On one thread the upper end is implied by the CPU check,
   so the point witness's wall check adds only its lower end; the LTMLE (`threads_per_fit=4`)
   and survival (`n_jobs=4`) witnesses test the threaded spread.
9. **Dose-response case at R1** uses `density_bins=10`: the default bins need 4.7 GiB, above
   the fixed 4 GiB budget (X95). The cost statement does not depend on the bins.
