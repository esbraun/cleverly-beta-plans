# X154 findings review (F1 to F5)

Reviewer: fresh findings reviewer, 2026-12-07. cleverly-tmle `bcf54f01` (clean checkout), plans
branch `claude/project-thread-0lvstd` at `d2259761`. Rows live at the plans repo root
(`rows/X154/`), not under the audit folder; the repro paths `../../rows/...` are right.
Scratch scripts and logs: `/tmp/x154-review/` (`prof.py`, `where_peak.py`, `width_cat.py`,
`psi_width.py`, `solve_loop.py`, `f1/`, `*.log`).

## Issues with the findings, by severity

| severity | count | items |
| --- | --- | --- |
| blocker | 0 | none. No finding is refuted and no severity has to drop |
| major | 1 | F1's mechanism is wrong for its own repro cell. The 10k x 100 cell dies building the dictionary, and the width is driven by one-hot categoricals that p02 leaves out |
| minor | 5 | F2's widths are p02's numeric-coded widths, not the widths in the cell; F2's hot-spot split depends on the regime; F2 says the full path runs "once on all rows" but that run is partial; F3 understates its magnitude and its disposition should be a required part of F2's fix; F5's "siblings" claim is only partly true |
| nit | 2 | stale line numbers: `plan_trial_effect` is at `atmle_result.py:922` (F1 says 918), and `TMLEResult.plot` is at `base.py:1868` (F5 says 1865) |

Missed items: 1 minor finding (the lasso refusal names the engine keyword) and 4 coverage gaps or
errors. See the last section.

## Per finding

| finding | verdict | evidence |
| --- | --- | --- |
| X154-F1 (blocker, memory) | **Confirmed. Blocker stands. Root cause and widths need correcting.** | Rerun of `atmle-n10k-p100-L0.spec.json`: `memory_budget`, peak 13.07 GB, 52 s, commit `bcf54f01`. p02 reproduces its table exactly (5,448 phi and about 10,898 psi columns at p = 100), and the real `WorkingDictionary` gives psi = 2 phi exactly (p = 20: 289/578; p = 40: 979/1,958). **But the cell does not die where the finding says.** A stack monitor (`where_peak.py`, n = 10k, p = 100, harness default `categorical="category"`) shows the RSS rise to 11 GB inside `WorkingDictionary.fit` -> `_with_constant` (`_working_basis.py:432`, `551-554`) -> `WorkingBasis.transform` (`_working_basis.py:150-165`, the list of 1-column blocks, then `np.column_stack`, then the second `column_stack` in `_with_constant`). That is before any `_RLoss` and before any lasso. The reason is that cleverly one-hot encodes the 10 categoricals (5 to 50 levels), so `WorkingBasis` gets **355** input columns, not 100. Its pairwise products alone come to about 62,800 columns, roughly 4 GB per dense copy on 8,000 selection rows, and the build holds about three copies at once. The products include every pair of dummies of the same factor, which is identically zero and is screened out later. p02 passes `categorical="codes"`, so it understates the cell's raw width about 11-fold. With `categorical="codes"` the same 10k x 100 fit does **not** run out of memory: peak 4.97 GB in 7 min, mostly in the effect-model lasso at width 5,449. At R0 (n = 100k) the finding's `_RLoss` argument still holds even for numeric-only data: 8.7 GB per psi copy, held several times over. So the blocker is right at R0/R1 for both encodings, but the 10k repro shows a different mechanism. **Fix the finding text:** (a) name `_working_basis.py:150-165/432/551-554` as the first chokepoint for frames with categoricals, and say the width counts encoded columns, which is quadratic in the number of dummies; (b) correct the p02 table, or add a `category` column to it; (c) the guard has to count encoded columns, and it can be computed from `WorkingBasis.fit` (`len(pairs_)`, knots, levels) before `transform` allocates anything. **Guard check:** there is no width or byte check. `max_memory_bytes` is not in `ATMLE_FIELDS` (`methods.py:2589`), so it is refused as an unread setting. `planned_fits` returns `PlannedFits(fits=75, exact)` with no bytes (verified). The only width-related refusal is the post-hoc KKT `CapabilityError` (`atmle.py:733`), which comes after all the lasso work. `working_basis=WorkingBasis(interactions=False)` is a real cheaper option, and the finding names it. Precedent worth citing for the guard: the Riesz dictionary's 4,096-column refusal (X141 scope). Two exact savings X141 can add: skip same-factor dummy pairs (always zero), and build the columns in blocks |
| X154-F2 (major, time) | **Confirmed. Major is right, with corrections.** | Code claims hold. `_lasso_objective` (`atmle.py:332`) computes a dense `c'Gc` on the full Gram for every crossing step (`atmle.py:426-432`) and once per iteration. `select_working_model` solves the full 100-point path on each of the `learner_folds` (default 5) inner folds. But on all rows it solves only `grid[:index+1]` (`atmle.py:730`), not "the whole path once on all rows". Counts at n = 600, p = 10: 10 selections (5 outer folds x 2 models), 60 paths, 5,026 feature-sign solves, 46,547 objective evaluations, 75 planned fits (exact). **Profile, n = 1,000, p = 20, `category` data (the cell's own data), BLAS 1 thread, 240 s:** still in the first selection (4 paths). 63% of the time is in `_lasso_objective` (808k calls), 21% in `np.linalg.solve`, and 11% is Python in `_feature_sign`. This matches the py-spy split, so the conclusion holds. **But** the cell's dictionary is not 288/580 columns. It is 71 encoded inputs, rank-capped by the pivoted QR at the 800 selection rows (effect width 800). **Numeric-only data** (`codes`, J = 289/577) at the same n and p finishes in **146 s**, with learners under 1 s. That time is 58% `np.linalg.solve`, 21% `_feature_sign` and only 12% `_lasso_objective`. So the time is past the 2-min major line even for numeric covariates, but the hot spot depends on the width. The fix needs both the incremental objective and a faster active-set solve (or the compiled path solver). At n = 10k, p = 100 numeric, the first effect path had not finished after 5 min. **Severity:** major under section 4 (overhead well above max(2 min, 0.5 x learner time); unusable default with no cost statement). By extrapolation, the R0 overhead, once F1's memory is fixed, would also pass the *blocker* line of max(30 min, 5 x R1 learner time). F1 already blocks R0 and the same X141 thread owns both, so I accept major. X141's acceptance test should still measure R0 overhead against the blocker line, not just "faster". Correct the table widths and the "once on all rows" wording |
| X154-F3 (minor, time) | **Confirmed. Magnitude understated. Change the disposition.** | `solve_loop.py`, a 120 x 120 SPD solve. Idle with default OpenBLAS (4 threads): 0.15 ms. 1 thread: 0.08 ms. **Default threads with one other busy single-thread process: 180 ms, about 1,200-fold.** Fit at n = 600, p = 10 with default threads and one busy process: 60 s covered 367 of about 5,000 feature-sign solves, at 59 ms per solve, against 10 s for the whole fit at 1 thread. That projects to about 14 min, about 80x. Missed context: cleverly already runs each *learner* fit single-threaded by default through the cached controller in `cleverly/learners/_threads.py`, so the library's own thread policy exists and simply does not cover the lasso. The fix should reuse that controller (`thread_limit(1)` around the selection), not a fresh `threadpoolctl.threadpool_limits`, which that module measured at 0.7 ms per entry. Disposition: make it a required item of F2's X141 solver fix, with an acceptance check under one busy core, rather than "minors PR, or". Minor is acceptable as long as it ships with F2, because on any ordinary shared or laptop machine F2's timings get about 80x worse |
| X154-F4 (minor, docs) | **Confirmed.** | `methods-learners.md:218-219` says "ordered pair ... 90 fits". `adaptive-iptw.md:155-156` says K(K-1)/2, "45 at the default `n_folds=10`". `_nuisance.py:4099` refits once per unordered pair. p07 rerun: K = 3, 5, 10 gives 6, 15, 55 treatment fits = K + K(K-1)/2. No other doc repeats the error (grep) |
| X154-F5 (minor, api) | **Confirmed. Note the scope.** | `hasattr(AdaptiveTMLEResult, "plot")` is False; for `TMLEResult` it is True (`base.py:1868`). `test_plotting_result_matrix.py` already builds an adaptive fit (`_adaptive`, line 278) for the plot functions, so `forest(result)` is covered. Partial counter-evidence: `MediationResult` and `DoseResponseResult` also have no `plot()`, so the method is not universal across results. `plots.md:23` promises `result.plot()` "on a point-treatment result", and a trial-with-external-data result is close to that but not named. Minor (sibling surface inconsistency) stands. The finding should not claim that every sibling has `plot`; it should name `TMLEResult` as the sibling it matches. Not a duplicate: X180-F1 and F3 are forest crashes on empty results and open figures |

## Dedupe

I grepped `findings/` for atmle, adaptive TMLE, WorkingBasis, `_feature_sign`, `_lasso`,
AdaptiveIPTW, BLAS/thread/spin, "ordered pair", and plot. There is no duplicate root cause.
Related but distinct: X146-F11 (`learner_folds` is the inner fold count of the atmle penalty CV;
docs), X148-F11 (atmle cv df), X180-F1/F3 (plots), and X154-F6 (filed after F1 to F5,
classifier labels as outcome regression; outside this review). F1 and F2 sit inside X141's scope
(chokepoint 1), and README section 7 allows an audit finding with a fix-table entry when a
section 4 threshold is breached at 100k x 100, so filing them is correct.

## Missed items

1. **Missed minor finding (refusal names the wrong keyword).** The lasso's KKT refusal
   (`atmle.py:733-744`) tells a user to "Pass a smaller or less collinear basis=". That is the
   engine's keyword. `AdaptiveTMLEMethod` takes `working_basis=`, and a `basis=` there would be a
   `TypeError`. The refusal also fires only after all the lasso work, so it is no stand-in for
   F1's pre-fit guard. Suggested fix: name `working_basis=WorkingBasis(interactions=False)` on the
   method path.
2. **Coverage error, AIPTW R1 estimate.** coverage.md C6 says R1 is "CatBoost x 15 fits at the
   default 5 folds plus 80 reduced fits". `CrossFitting.n_folds` defaults to 10
   (`methods.py:659`), and the 10k cell's own 135 fits are 55 mechanism + 80 reduced, which is
   the 10-fold count. In the route the reduced learner is the cell's regression learner
   (CatBoost at L1), not a one-column fit. So R1 is about 55 CatBoost fits at 100k x 100 plus
   80 to 150 reduced CatBoost fits, roughly 3.7x the stated mechanism cost. That plausibly lands
   near the 1-hour usable/slow boundary. Correct the text and either run the R1 cell or label the
   figure as an extrapolation. Also: AIPTW `planned_fits` is an "at most" bound 2.3 to 2.4 times
   the counted fits (475 against 205 at K = 10). The docstring says it is an upper bound (reduced
   refits up to `max_iter`), so I did not count it as a finding, but coverage should say so.
3. **Promises listed with no verdict.** A7 (default atmle library "takes minutes at a few
   thousand rows"; the default-library cell is promised in promises.md but no result appears in
   coverage) and I8 (AIPTW default library 30 to 120 s). F2's 146 s at n = 1,000, p = 20 with
   fast learners suggests A7 fails for p >= about 20, so it should be at least a recorded number.
4. **A17 only half checked.** Row-order invariance *with explicit folds* (`split_plan`) is the
   promise, but coverage reports only the drawn-fold permutation (psi moves by 0.028, "expected").
   It should run with a fixed `split_plan` permuted alongside the rows.
5. **A15** (50-pass stopping rule, `ConvergenceWarning`) and **A16** (S x Y stratified folds) are
   listed against p05 and p04 but have no verdict line in coverage.md.
