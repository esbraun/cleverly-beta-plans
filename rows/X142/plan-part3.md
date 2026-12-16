# X142 part 3 plan: the point memory budget for continuous treatments

Rev 3, 2026-12-16. Plan review 1 found it NOT READY (3 majors, 7 minors, 4 nits), and rev 2
took every finding. Plan review 2 found rev 2 NOT READY (4 majors, 3 minors, 3 nits), and rev 3
took every finding. Plan review 3 found rev 3 NOT READY (2 majors, 3 minors), and rev 4 took
every finding. Plan review 4 found rev 4 READY WITH NITS (1 minor, 3 nits), and rev 4.1 takes
them. Owner: X142.

The source is X136's handover (`audit-evidence-X136.md`). B3 (cleverly-tmle #1172) refuses
`max_memory_bytes` on a point fit of a continuous treatment, and the default memory check skips
such a fit, because "its density table and density-ratio stacks are not modelled". Part 2
(#1187) and 9y (#1189) changed how the table and stacks are built, but not their sizes.

This is a guard change only: no estimate moves.

## 1. The gap and the pilot

`TMLE._point_memory_scope` (`tmle.py` near 5416) returns a refusal subject for every point fit
of a continuous treatment, except a continuous-dose MSM alone. For those fits:

- `max_memory_bytes=` is refused;
- the default available-memory check does not run;
- only the binned density's own `_refuse_unaffordable` runs, which counts the hazard table
  alone against the available memory.

The pilot is in `part3-pilot/`: `table_sizes.py` and `peak_binned.py`, with outputs `pilot0.out`
and `pilot1.out`, plus the reviews' `bound.py`, `phases.py`, `bound2.py` and `bound3.py` and `bound4.py` (rev 2's to
rev 4's models on traced cells), and `cls.py` (the classifier route's peak, call by call). It ran X136 B4's cell: a
continuous `A`, two `Shift` policies, 3 folds, `LogisticRegression(max_iter=200)` and
`n_jobs=1`, on main 49e97c4d (the classifier route on the 9y branch). Peaks are traced and given
in designs of `8 n p` bytes.

| route | n x p | peak | what dominates |
| --- | --- | --- | --- |
| binned density, `density_bins=10` | 20k x 100 | 15.48 | each fold's hazard table, 11.25 designs (13.3k rows, 25 hazards, 180k x 125) |
| binned density, `density_bins=10` | 50k x 100 | 14.05 | the table, 10.96 designs (24 hazards) |
| classifier ratio (the default) | 20k x 100 | 4.28 (3.57 on 9y) | one branch's stacked design |

At p = 100 the table is about 0.73 of the peak. At small p it is not.

Review 1 compared the traced peak with a table-only model, `1.35 x (table or stack + vectors)`,
which is the rev 1 model. The ratios were:

- density at 20k x 100: 0.92;
- density at 20k x 5: **1.93**;
- density at 100k x 5: 0.97;
- classifier on 9y at 20k x 5, x 20 and x 100: 1.15, 1.05 and 1.09.

The rev 1 model misses three terms:

- **The density's knot reading.** `density.integrated()` (`density.py:2215`, `_knots_by_block`,
  `_log_exp_integral`) holds about 30 temporaries of `min(n B, 500k)` doubles.
- **What the fitted density keeps.** It holds about `3 n B` doubles (probabilities, knot values,
  secants and links, `density.py:1082-1089`) per draw, and these stay live through the outcome
  phase.
- **The classifier's real stack and per-record vectors.** Rev 1 counted the stack wrong; see
  section 2.

## 2. The change

1. **Counts.** `PointCounts` gains three fields. A new `_memory.mechanism_terms(...)` helper
   computes them from `TMLE._point_memory_prediction` with every drawn split, so the guard and
   the fit read the same grid. The helper draws no random number, raises no warning and fits no
   learner: the grid is `_grid` / `bin_edges` on the observed doses.
   - `mechanism`: the bytes the treatment mechanism's largest single fold fit holds, over
     every draw's folds, with the `fit_mask` applied as `fit_on` applies it
     (`density.py:2121`).
     - **Density route.** The largest fold's hazard table, from the `_density_checks` grid and
       `_table_size`. On the dense route this is `records x columns x 8`. On the sparse route
       (`_sparse_route`, a liblinear learner) it is the CSR's data, indices and indptr. Add the
       per-record vectors `fit_on` holds (`density.py:2124-2140`): target, source, weight and
       units, and groups with clusters, at `8 records` each. Add the transients of the build:
       the `w[rows]` gather that `fit_on` passes into `_long_expansion` (`8 r p`,
       `density.py:2124`) and one fill block's covariate gather,
       `8 p min(records, _fill_records(p, width))` (`density.py:1552-1554`), not the
       `_FILL_ELEMENTS` constant, which would over-predict small narrow fits (review 4 read
       0.58 at 20k x 5 with the constant).
     - **Classifier route.** `PolicySet.evaluate_by_classifier` (`policy.py:4715`) fits one
       `classifier_ratio` per branch, one after another, and each fit stacks the observed dose
       and that one branch. Its stack is `2 r (t + p) 8` bytes, where `t` is 1 plus the dose's
       atom columns plus every policy-step column (bounding the retained ones,
       `density_ratio.py:218-226`). Add three per-record vectors `3 x 2r x 8` (target, weight,
       unit), and the stacking block `8 min(r p, 2^22)`: `_stacked_design` gathers
       `h[keep[start:stop]]` (`density_ratio.py:300`) one block of up to `_STACK_ELEMENTS`
       entries at a time, so at 20k rows the whole `r x p` gather is one block (review 3 traced
       the build at 2.43 designs, against 1.77 at its return). Add the policy-step arrays
       `fit_on` builds (`density_ratio.py:217-226`): the `parts` after their `column_stack` and
       the step blocks `columns`, `8 x 2r (t + S)`, referenced through `fit_learner`, with `S`
       the step columns; and the `_retained_steps` vstack transient, `8 x 2r (S + t)`, during
       its call (review 4: the missing 0.35 designs at 20k x 5, where the cell read 1.03).
   - `kept_ratio`: the classifier route's `ratio_at`, `n x count^2` doubles per draw
     (`policy.py:4686`), kept in the `PolicySet` through the outcome phase. It is 0 on the
     density route.
   - `reading`: the knot reading of `density.integrated()`, which runs once in the parent over
     all `n` rows of the assembled density after the fold loop (`density.py:2214-2216`):
     `30 x 8 x min(n B, 500k)`. It is not multiplied by the fold jobs. It is 0 on the
     classifier route. When `n B > 500k`, `_knots_by_block` holds the per-block parts and
     their stacked copy at once (`density.py:876-894`), so the reading phase is written
     `reading + 2 kept_density` (it never binds today, since the table dominates whenever
     `p + B > 16`, but the bound is stated rather than assumed).
   - `kept_density`: what one draw's fitted density keeps through the later phases, `3 x 8 n B`
     on the density route, and 0 on the classifier route.
   - `mechanism_jobs`: the density's concurrent fold fits. Both this and the guard's `k` come
     from one shared helper (`_concurrent_folds` and `fold_jobs` agree on `min(jobs, F)`, and
     the helper settles `resolve_n_jobs` against `effective_n_jobs` in one place).
2. **Prediction.** `predict` gains a mechanism phase. For a fit with `R` draws, the earlier
   draws' kept densities are live while draw `R` fits its mechanism:

   `mechanism_phase = max(mechanism_jobs x mechanism, reading + 2 kept_density) +
   (R - 1) (kept_density + kept_ratio) + shared + workers + vec`.
   - The phase does not count `held` or the MSM arrays. The missingness design is built after
     the density (`_nuisance.py:3205-3230`) and the MSM arrays are filled in the outcome loop,
     so leaving them out is accurate, not optimistic.
   - `R x (kept_density + kept_ratio)` (every draw's) joins the nuisance and band phases,
     because it is live there.
   - A bootstrap replicate refits the mechanism and then the outcome, one after the other, and
     keeps its own density and ratio while its outcome runs. With `kept = kept_density +
     kept_ratio`, its phase carries the outer fit's `R x kept` plus, for each of the `running`
     replicates, `design + max(k gather + kept, mechanism_jobs x mechanism, reading +
     2 kept_density + kept_ratio)`. The jackknife and replicate refits carry the outer `R x kept`
     plus, per running refit, `design + max(gather + kept, mechanism, reading + 2 kept_density +
     kept_ratio)`. One helper writes the mechanism term `max(jobs x mechanism, reading +
     2 kept_density + kept_ratio)` for every phase, so one mutation covers them all.
   - For a binary or discrete treatment every new term is 0, so the existing predictions are
     unchanged (pinned by the golden values) unless `MARGIN` moves.
3. **Scope.** `_point_memory_scope` stops refusing a continuous treatment, with three
   exceptions that keep the refusal:
   - a fit whose policies are data-dependent, a tuned value or a `FittedPolicy`, read from the
     declaration alone with `declares_data_dependent(self.policies)`
     (`_tuned_policies.py:127`). They are resolved after the check, in `_fit_nuisances`
     (`tmle.py:7697-7699`, `resolve_point_policies`), but the tuners' fits, a `FittedPolicy`'s
     call of the user's fit on each fold's frame copy and the per-fold maps (`by_fold`,
     `policy.py:4673-4685`) are not modelled. `declares_tuned` alone would miss a
     `FittedPolicy`, and `_tuned_policies(data, folds)` would fit the tuners. The comment near
     `tmle.py:5413`, which says tuned caps fit "during the preflight", is corrected;
   - a vector treatment, for its per-component densities, retained evaluations and
     `PredictionMemory`;
   - a mixed dose with `dose_atoms` on the density route, fitted by `fit_mixed_density`
     (`_nuisance.py:3000`), whose atom model and continuous part this plan does not count. On
     the classifier route `dose_atoms` never calls it (`_nuisance.py:2966-2985`). Its atom
     columns are already in `t`, so that route is checked. The guard branches on the resolved
     route (`self._route`), not the raw `ratio=`, so a default `None` is read as the route it
     resolves to.
   The refusal sentence names these three.
   - **MSM-only fits.** A continuous-dose MSM with no policy also fits the density. It gets the
     same mechanism terms, and `_msm_sentence` (`_memory.py:612`, which says the table "is not
     counted") is rewritten.
   - **Reporting.** `_phase` and `_described` (`_memory.py:520-541`) name the new phase, and the
     preview (`tmle.py:2895`) reports it.
4. **The density's own check stays.** It covers nested and refit density fits and reads the
   available memory. The docstrings of `_refuse_unaffordable` and `max_memory_bytes` say how the
   two checks divide the work.
5. **Learners.** A Super Learner's inner folds gather `x[train]` (`super_learner.py:569`), which
   is nearly a second table or stack. The `LEARNERS` sentence already says that a learner's own
   memory is not counted. On the continuous routes the docs say outright that the default
   library's inner folds can add about one table, and one default-learner record shows the size
   of that gap. The record is reported, not checked, as the existing default-learner record is.
6. **Docs.** The "Memory" section of `point-treatment-tmle.md` gains:
   - the mechanism phase and the kept-density term;
   - the three refusals that remain;
   - the Super Learner sentence;
   - the evidence.

   The `TMLE.max_memory_bytes` docstring, the scope docstring and the `_memory` module
   docstring change to match.

## 3. Calibration and measurements

New calibration cells run through X136 A4's harness
(`external-review/library-audit-2026-12-06/evidence/X136/A4-calibration/`), with a
`point_mtp_route.py` beside its `point_route.py`. Every cell uses:

- L0 learners, two `Shift` policies and a continuous dose;
- the resident set (`n_jobs = 1`) or the proportional set (`n_jobs > 1`) peak above the
  prepared data.

| cell | route | n x p | folds | jobs |
| --- | --- | --- | --- | --- |
| C-d30, C-d100, C-d300 | density, `density_bins=10` | 30k, 100k, 300k x 100 | 3 | 1 |
| C-d30-p5, C-d100-p5 | density, `density_bins=10` | 30k, 100k x 5 | 3 | 1 |
| C-d30-p20 | density, `density_bins=10` | 30k x 20 | 3 | 1 |
| C-d100-j3 | density, `density_bins=10` | 100k x 100 | 3 | 3 (processes) |
| C-d30-dflt | density, default bins | 30k x 100 | 10 | 1 |
| C-c30, C-c100, C-c300 | classifier | 30k, 100k, 300k x 100 | 10 | 1 |
| C-c30-p5, C-c30-p20 | classifier | 30k x 5, x 20 | 10 | 1 |
| C-c100-j4 | classifier | 100k x 100 | 10 | 4 (processes) |
| C-dboot | density, `n_bootstrap=2` | 30k x 100 | 3 | 2 |
| C-msm | continuous-dose MSM alone, density | 30k x 100 | 3 | 1 |
| C-SL (reported, not checked) | density, default library, `density_bins=10` | 5k x 5 | 3 | 1 |

Default bins at 100k with 10 folds refine to about 168 hazards, a table of about 16 GB, which
`_refuse_unaffordable` refuses on this machine. That is why the default-bins cell runs at 30k,
where the table is about 2.4 GB.

C-SL is small on purpose. The default library (a 300-tree forest, histogram boosting and a
cross-validated saga logistic regression) runs on every inner fold of every outer fold, which
would take hours at 30k. At 5k x 5 it still shows the inner folds' gathers against the table.

The records join `records.json`. Four new traced cells join `CELLS`, the bound test's cells:
density and classifier, each at 20k x 100 and 20k x 5. `generate.py` regenerates `MARGIN` and
`FACTOR`.

Acceptance:

- every checked record lies at or under its margined prediction;
- `FACTOR` is at most 2.5 (it is 2.0 now), and `MARGIN` does not rise above 1.35 to cover the
  new cells. If it would, the model is missing a term, and the plan comes back for review;
- the existing records' ratios are unchanged.

**The classifier's extra peak (reviews 2 and 3, major D).** Rev 3 put rev 2's 1.02 on the
classifier route down to learner working memory. Review 3 showed that was wrong: with L0 the
cell still read 1.02, and the peak sits inside `_stacked_design`, whose history gather block
(`8 min(r p, 2^22)`) the model did not count. A fit of L0 on the stack adds 0.10 of it, and
`fit_learner` 0.15 designs. Section 2.1 now counts the block. The calibration and traced cells
use L0, as the guard's contract leaves a learner's own memory uncounted (`LEARNERS`).

The term pilot runs every traced cell with L0 against the rev 4 model before any
implementation. If any reads above 1.0, it finds the missing term, and the plan returns for
review. It also reads each cell with `LogisticRegression(max_iter=200)` and records the gap that
learner adds, which the docs state beside the Super Learner sentence.

The cells run on the cloud machine (15 GB, 4 cores) in this thread's foreground. The largest is
C-d300: about 11 x 240 MB of table plus the kept density. The run is about 75 minutes, so no
runner brief is needed. A pilot of the new terms on the four traced cells runs first, and the
full set runs only if the pilot reads under 1.0 against the new model.

## 4. Alternatives considered

- **Model the table as `hazard_design_bytes(n, K, p)`.** This is wrong when the grid refines
  (10 core bins became 24 or 25 hazards), so the plan reads the exact grid.
- **Raise `MARGIN` to absorb the missing terms.** Review 1 measured 1.93 against the table-only
  model at p = 5. A margin that covers that would inflate every binary prediction and push
  `FACTOR` past 2.5. The terms are counted instead.
- **Fold in vectors and mixed doses now.** Each has its own structure (per-component tables
  with retained evaluations, or an atom model beside the continuous part) and would need its
  own counts and cells. X143-C12d now reads 2.2 designs at 100k, under the 8 GB line. Both stay
  refused, and the refusal says so.
- **Drop the density's own check.** That would leave nested and refit fits unchecked.

## 5. Tests

`tests/unit/test_point_memory_guard.py`:

- **Golden predictions**, each with `jobs > 1` in its counts, so a dropped `k` shows:
  - a density cell, and a density cell with two draws (`repeats = 2`);
  - a classifier cell with `dose_atoms`;
  - a sparse-route density cell;
  - an index-only density cell;
  - a classifier cell with policy steps;
  - an MSM-only cell.
- **Exact bytes.** The mechanism term equals the bytes of the table the density actually builds
  (wrap `_long_expansion`) for the largest fold over two draws. The grid refines, `fit_mask`
  drops rows, and the sparse and index-only learners are covered. It also equals the stack each
  branch's `_stacked_design` builds.
- **Refusal and pass.** A continuous fit with `max_memory_bytes` below its prediction refuses
  before any learner (a spy on `fit_learner`), and one above it runs.
- **Remaining refusals.** A tuned-cap policy, a `FittedPolicy`, a vector and `dose_atoms` on the
  density route still refuse the budget, and the scope check fits no tuner and calls no
  policy fit (spies on both). A default `ratio=None` that resolves to each route is read as
  that route.
  This rewrites `test_a_continuous_treatment_refuses_the_budget_and_skips_the_check`.
- **The preview** names the mechanism phase.

Mutations, each of which must break a golden value or a bound:

- the table counted on all `n` rows, or on the first draw only;
- `mechanism_jobs` dropped;
- `hazard_design_bytes` in place of the exact grid;
- the classifier's factor 2 dropped;
- the per-record vectors dropped;
- the knot-reading term dropped, or counted on the test fold's rows (the p = 5 traced cell must
  fail);
- the earlier draws' kept densities dropped from the mechanism phase (the `repeats = 2` golden
  value must move);
- the stacking block dropped (the 20k x 100 classifier traced cell, which reads 1.02 without it,
  is the witness);
- the `w[rows]` gather, the fill block's gather, `kept_ratio`, or the step arrays dropped (each
  breaks a golden value; the step arrays also the 20k x 5 classifier traced cell);
- the shared mechanism helper bypassed in the bootstrap phase (the bootstrap golden value must
  move);
- `kept_density` dropped from the nuisance phase.

`test_the_traced_peak_lies_in_the_bound` gains the four traced cells.

## 6. Studies and docs

No study moves: the guard changes no estimate and draws no random number. `docs_impact` runs
before the PR. The docs are listed in section 2, items 5 and 6.

## 7. Order

Part 3 waits for #1189 (9y), because the classifier's stack must be measured on code that
builds one stacked copy. After that come the term pilot on the traced cells, the
implementation, the calibration run, the regenerated constants, the implementation review and
the PR. 9z follows, and it depends on X95.
