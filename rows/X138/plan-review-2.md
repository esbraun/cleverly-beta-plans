# X138 part A, plan review 2

Reviewer 2, 2026-12-07. Plan: `rows/X138/plan.md` revision 2 (claude/x138-plan). Library read
at cleverly-tmle `00cf6a15` (origin/main).

**Verdict: approve with changes.** The cost statement is sound, and revision 2 settles most of
review 1. The three open majors are the wall line (1), the warning in nested fits (2) and the
calibration's validity claims (3). All three are design gaps, not a wrong route. Settle them
before p02 runs, because finding 1 changes what p02 must measure.

## Review 1, finding by finding

| R1 | status |
| --- | --- |
| 1 blocker, unrecorded emission | Resolved in substance: one check in the engine `fit`, after preflight, skipped on a plan-only refusal. A new helper is not needed. `_warnings.warn(..., record=False)` already exists and is in use (refute.py:6537, `_saved_version.py:54`), and `_warnings.py` is already exempt from the source scan. Use it and drop the allowlist entry. |
| 2 `Count` sizes | Resolved for `Count`. Open in `PlanBuilder.absorb`: see finding 4. |
| 3 widths | Resolved in design. Open: "the widest design inflates the low end" is only disclosed, not fixed. See finding 5. |
| 4 gate | Resolved: the overhead is measured and the fallback gate counts fits. The bound must also cover nested fits (finding 2). |
| 5 threads | Partly resolved. The option order is right, but the wall line has no model. See finding 1. |
| 6 calibration | Generator, holdouts, serial runs, pinned commit, labelled margin, point criterion and failure route are resolved. The mutation is still blunt, and the failure route reuses the holdouts. See finding 3. |
| 7 disposition | Resolved (narrowed to X163, X157 and X168). |
| 8 docs, 9 tests, 10 refit fields | Resolved. Finding 4 covers the mechanism behind 10. |

## Findings

1. **Major: the wall line cannot be derived from core-seconds as specified.**
   - At `threads_per_fit=None` and `n_jobs=1`, the forest and `LassoCV`/`LogisticRegressionCV`
     run at `n_jobs=1` (library.py:73). Histogram gradient boosting uses every OpenMP thread,
     and its speedup is not measured.
   - At `n_jobs=k`, `map_parallel` caps each task at `thread_share(k)`, which is
     `OMP_NUM_THREADS // k` when that variable is set, else `available_cpus // k`.
   - At an integer `k`, the forest gets `n_jobs=k` (`_following`), and its speedup at 90k rows
     is unmeasured.
   - The default `SuperLearner` that `resolve_learner` builds is always `n_jobs=1`. Only a
     user-built `SuperLearner(n_jobs=k)` with no library runs candidates in parallel.
   - Wall time also depends on how each engine dispatches its work: which loop
     `Runtime.n_jobs` parallelizes (`_nuisance.run_fold`, the sequential node loops), and that
     LTMLE's nodes run in series. `PlannedFits` does not record any of this.

   The plan must specify:
   - a wall formula built from `available_cpus()`, `OMP_NUM_THREADS`, `get_thread_limit()`,
     `Runtime.n_jobs` and `SuperLearner.n_jobs`, as in parallel.py;
   - each engine's parallel stages, reported beside its widths, with a ceil(tasks / n_jobs)
     critical path;
   - p02 timings of histogram gradient boosting and the forest at 1, 2 and 4 threads at 30k and
     90k rows.

   Failing that, report wall as a declared bound, [core-seconds / usable cores, core-seconds
   at the parallelism the settings guarantee], and say which end the 1 h line reads. Also name
   the settings of each witness. At least one witness should run at `n_jobs=4` or
   `threads_per_fit=4`, because a witness at the defaults tests no parallel term.
2. **Major: the check in `fit` fires inside nested fits.**
   - LTMLE replicates call the public `fit` (estimator.py:10059, 10000). So do refutation
     refits, `rank_exposures` candidates, and IPSI and the LTMLE subclasses through
     `super().fit`.
   - `suppressed()` hides the warning in-process. It does not reach loky workers, where
     the warning prints once per replicate.
   - Every replicate also pays the full planning cost again, although the outer plan already
     multiplies by the replicate count.

   Specify a check that runs only in the outermost fit: a ContextVar carried through
   `map_parallel`, or a flag that replica construction clears. Place it once in the shared
   preflight path, not in each subclass. Test that a bootstrap fit at `n_jobs=2` and a
   refutation each warn once.
3. **Major: calibration validity.**
   - The mutation control is as blunt as before. Lowering the exponent by 0.3 with `c` held
     fixed moves the in-grid witnesses by about 20000^0.3 ≈ 19x. If `c` is refitted, in-grid
     witnesses cannot detect an extrapolation error at all. Mutate by refitting `c` on the grid
     at `a - 0.3`, and judge the mutation at the 90k holdouts.
   - Once the model form is revised after a failure, the holdouts are no longer held out.
     Predeclare the candidate forms now: power law, affine `c0 + c n^a p^b`, and `n log n`.
     Choose among them on the grid alone, or keep a second holdout (for example 60k x 200)
     for a revised form.
   - The model is validated only up to 90k rows and 355 columns. Arm interactions, histories
     and Eric's 1M x several hundred all exceed that. The record and warning must say
     "extrapolated beyond the validated range" there.
   - The ×2 hardware factor is acceptable as a labelled assumption, because this is a cost
     statement, not inference. State whether the range is symmetric (low = point / 3) and why
     the 1 h line reads the high end. That choice makes the warning fire at a point estimate of
     about 20 min.
4. **Major: sizes are lost wherever a `PlannedFits` is recombined.** `PlanBuilder.absorb`
   rebuilds `Count` from rows (blip.py:1813, exposure_ranking.py:1485, survival/engine.py:1363
   and 1415). `planned_refits` combines `PlannedFits` objects, not `Count`s. Either
   `PlannedFitRow` carries the sizes, or `default_core_hours` is summed at that level, and the
   plan must say which. Wall cannot be summed across stages.
5. **Minor: the R1 check is biased toward passing.** Pricing each longitudinal role at its
   widest design raises the low end, which is the quantity the "above 5 h" check reads. Pass
   widths per scope (node or interval), or price the low end at the narrowest width.
6. **Minor:**
   - Predict cost is unpriced. Forest predictions on held-out and counterfactual designs are
     not small in LTMLE. Price it or name it in the record.
   - Planning should run under `suppressed(Warning)`, not only `DataWarning`.
   - The "before any learner" test must be parametrized over engines. Engines whose preflight
     fits (tuned caps, `unpreviewed`) need a statement.
