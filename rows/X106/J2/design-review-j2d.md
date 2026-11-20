# X106 J2d design review: the retention guard (plan rev 8)

Stage: plan review before implementation (independent reviewer, 2026-11-19). Reviewed: section
"Rev 8: J2d, the retention guard" of `comparison-plan.md`, against the outline "J2d: retention
guard (G, new), outline" and design review finding 18; X106 `plan.md` 2.1 (mode G, M2, M3, R2,
facade rule) and 3.10; the stage-0 evidence in `evidence/2026-11-19-j2d/`; and cleverly-tmle main
`2e52eb6` in the read-only worktree `/tmp/claude-0/wt_post`. A READY here permits implementing the
proposal. It accepts no memory claim.

## Verdict: REVISE

The frame is right. The check sits at the end of `_preflight`, so fit and preview share it. The
class-attribute scoping is sound, and so are the one keyword across both guards, the error class
and the facade wrap. Every finding-18 item has a section. But the central claim, that
`MARGIN · (repeats · draw + bootstrap + workers)` is an upper bound on the traced peak of every
guarded fit, does not hold inside the stated scope. I measured four counterexamples on the
baseline with the plan's own fixture builders (`grid2_cases.py`, `tfix.py`) and its constants
(`constants.json`). Two of them under-predict by a factor of 4 to 5. Three more problems are
structural: the worker and bootstrap terms, the guard's re-entry in bootstrap replicates, and
default configurations that lie outside the grid. Findings 1 to 6 must be resolved, and the
constants refitted, before the plan is reviewed again. Findings 7 to 14 are "should" or "minor".

Counts: **major 6, should 5, minor 3.**

## How the checks were made

The reviewer's probes used the evidence modules unchanged (`grid2_cases.build_case`, fit2's
`counts` and `constants.json`, margined by 1.25), with threads at 1, one warm-up fit, and each fit
under a fresh `tracemalloc.start()` after `gc.collect()`. Scripts and output are in the reviewer's
scratchpad (`/tmp/claude-0/-home-user/6775bede-638d-5e80-a1dc-518b3a268ed8/scratchpad/j2d/`:
`probe.py`, `top.py`, `cells.py`, `out2.txt`, `out3.txt`). All runs are short and at n ≤ 20,000. No
grid was rerun.

| probe (n) | traced peak | margined prediction | ratio |
| --- | ---: | ---: | ---: |
| LTMLE end of study, T 4, R 4, F 3, P 32 (20k) | 59.3 MiB | 74.8 MiB | 1.26 |
| same, P 64 (20k) | 101.5 MiB | 107.7 MiB | 1.06 |
| same, P 128 (20k) | 185.7 MiB | 173.5 MiB | **0.93** |
| same, R 1, P 128 (20k) | 118.0 MiB | 148.4 MiB | 1.26 |
| hazard deterministic path, T 8, R 1, F 1 (5k) | 27.0 MiB | 33.9 MiB | 1.25 |
| same, T 10 (5k) | 91.8 MiB | 41.9 MiB | **0.46** |
| same, T 12 (5k) | 187.6 MiB | 50.0 MiB | **0.27** |
| same, T 14 (5k) | 257.7 MiB | 58.0 MiB | **0.23** |
| same, T 12 (2k / 10k) | 43.1 / 546.3 MiB | 20.1 / 99.8 MiB | **0.47 / 0.18** |
| same, T 12, R 2, F 3, H 12 (5k) | 194.7 MiB | 66.7 MiB | **0.34** |
| IPSI, T 8, R 4, P 64 (5k) | 54.0 MiB | 72.6 MiB | 1.34 |
| hazard path, T 8, R 4, P 64 (5k) | 55.6 MiB | 74.5 MiB | 1.34 |
| LTMLE / SDR / IPSI / hazard backward, T 4, R 2, **F 10** (20k) | 20.2 / 67.8 / 77.3 / 70.5 MiB | | 1.65 / 1.37 / 1.35 / 1.48 |
| witness-size fixtures, T 3, n 1,000 (eight families) | | | 1.28 to 2.60 |

## Findings

1. **major: wide designs with several regimens are under-predicted. The `p` term has no `R`
   factor.**
   Evidence: the table above. At R = 4 the margined ratio falls from 1.26 (P 32) to 1.06 (P 64)
   to 0.93 (P 128). At R = 1 and P 128 it is 1.26. The mechanism nodes build one counterfactual
   history design per plan beside the observed one (`sequential.py:2046-2053`, `designs = {plan.label:
   data.history_design(time, treatment=plan.values, ...)}`), which is `8 n (R + 1) p` bytes. The
   fit's `8 n · c_p · p` term cannot scale with R. The wide grid (`grid5.py`) ran only at R 1 and 2
   and P ≤ 32, so the LP never saw the interaction.
   Required: add an `R p` count, and test a `T p` count, in every family. Extend the wide grid to
   R = 4, P ∈ {32, 64, 128}, and T = 8 where the fixture allows it, and refit. Use a fixture
   without separation; the GLM refused at T 8, R 4, P 64. If no form covers the cells, state the
   largest calibrated width and treat wider designs as in finding 8.

2. **major: deterministic path fits beyond T = 8 hold an `(n, T, n_cells)` array that grows with
   the distinct observed treatment prefixes, which no count sees.**
   Evidence: `_held_cells` (`hazard.py:2486-2487`) builds `followers` and `keys == arange(n_cells)`
   as `(n, T, n_cells)` boolean arrays. On the plan's fixture at 5k, `n_cells` is 64, 255, 864 and
   1,542 at T 6, 8, 10 and 12 (`cells.py`). At T 12 the two arrays take 88 MiB each, and
   `tracemalloc` puts the peak there (`top.py`). The peak grows faster than linearly in n (T 12:
   43, 188 and 546 MiB at 2k, 5k and 10k), so the linear-in-n form fails, and gets worse with n.
   Up to T 8 the `T` constant (51.8) absorbed the term, which explains why the hazard-path `T`
   coefficient is twice the next family's. Policy path fits run the same `_path_inputs` →
   `_held_cells`, so H17's `path_peak` misses the term too. This is also the T-proportional
   shortfall that `pathcheck.out` shows (ratio 0.46 at T 8, R 1, for every n).
   Required: (a) add a count `n · T · n_cells` (two booleans per value) for every path fit,
   deterministic or policy. `n_cells` is known once `path_slots` returns (`PathSlots.n_cells`),
   which `_preflight` already calls at `estimator.py:6353` but discards. (b) Add T 10 and 12 path
   cells to the grid and refit. (c) Raise this array with the J2c/H17 owner as a memory defect.
   Plan 3.10 says J2 "raises the prediction only for arrays outside the calibrated peak", and
   this is such an array. A per-key `bincount` or `np.add.at` would avoid it, and that is a
   separate E change. (d) Until (a) lands, a path fit with T > 8 is outside calibration
   (finding 8).

3. **major: policy path fits rely on `path_peak` alone, which is calibrated only at U ≥ 16.**
   Evidence: every `PEAKS` row (`tests/unit/test_hazard_multinode.py:985-1009`) has 16 to 128
   paths. `path_peak` has no fixed or per-node term. On the same code path with U = R ≤ 4,
   `pathcheck.out` gives ratios 0.46 to 0.95. A policy that draws at one or two binary nodes beside
   a static arm has U = 2 to 5, a region where nothing shows `MARGIN · path_peak ≥ peak`. Rev 8 adds
   no policy path cell to the grid or to "Coverage". ("A hazard fit with a modified treatment
   policy" is a different path.)
   Required: predict a policy path fit as the maximum of `path_peak(n, T, U, J, p)` and the
   hazard-path family prediction with R := U, plus finding 2's term. Take U from the
   `path_slots` result. Add policy path cells at U ∈ {2, 4, 8, 16} and T ∈ {4, 8} (J 1 and 2) to
   the fitted or checked set. H17's own check and message stay as they are (R2).

4. **major: the default configuration lies outside the grid on three axes.**
   Evidence: (a) Learners. Every cell used GLM or `LogisticRegression` and `LinearRegression`.
   The default learner is the Super Learner of `learners/library.py:32-95` (histogram gradient
   boosting, a 300-tree random forest and an L1 logistic `LogisticRegressionCV`/`LassoCV`). Its
   NumPy allocations, such as the forest's tree arrays at `min_samples_leaf=10`, are traced and
   can exceed every count term at 100k. The plan never says whether the guarded section includes
   learner memory. C1's precedent says outright, "The prediction does not cover a user learner's
   own allocations" (`survival/_memory.py:26`). (b) Folds. The default `n_folds=10`
   (`estimator.py:5085`, `8919`, `9206`) is outside F ∈ {1, 3}. My four F = 10 probes passed at
   1.35 to 1.65, but the F terms are extrapolated. (c) Bins. `density_bins=None` resolves to
   `max(20, ceil(2 n^{1/3}))` (`learners/density.py:98-118`), which is 35 at 5k, 55 at 20k and 93
   at 100k. The MTP grid fixed B ≤ 20 (`grid4.py`), so the default MTP fit sits beyond the `B²`
   calibration at every n of the grid. The plan does not say which B the count uses when the
   argument is `None`.
   Required: state the guarded section precisely in the plan, the docstrings and the technical
   reference. Either the arrays cleverly holds with the calibration learners, excluding learner
   working memory, or measure and model the default library. In either case, record the ratio of
   one default-library cell per family at 5k in the packet so the reader sees the gap. Add F = 10
   cells and default-B MTP cells (B = `default_density_bins(n)` at 5k and 20k) to the fitted set.
   Define B for `density_bins=None` in the counts as the default the fit will use, on the rows it
   fits.

5. **major: the worker and bootstrap terms mis-state the fan-out and drop a phase.**
   Evidence: (a) The fan-out unit is the outer fold. Every parallel map in these fits runs one job
   per fold, with all regimens and cells inside it: `sequential.py:5582-5588`, `sdr.py:534` and
   `:733`, `ipsi.py:580`, and `estimators/_nuisance.py:1275-1304` for every nuisance. Concurrency
   is therefore `min(j, F)`, not `min(j, F·R)`. The overcount by R makes refusals more likely at
   large j (`n_jobs=-1` on a many-core machine with F = 10, R = 4 predicts 40 workers where 10
   run). Plan 2.1 asks the guard to refuse only what could not fit. (b) With
   `n_bootstrap > 0` and j > 1, the formula keeps only the bootstrap term. The main fit's fold
   fan-out runs first, at j workers (`run_bootstrap(..., n_jobs=self.n_jobs)` follows it,
   `estimator.py:7548-7555`). The peak is the larger of the two phases, so with few replicates and
   many folds the formula under-counts. (c) `resolve_n_jobs(-1)` returns `-1`
   (`utils/parallel.py:121-127`). It does not resolve to a CPU count, and joblib's negative values
   (−2 means all but one) need `available_cpus()` or joblib's own count. (d) "The parent at
   `n_jobs > 1` stayed at or below its one-worker figure in every row" is false for SDR:
   368,676,864 B at j = 2 against 341,086,208 B at j = 1 (`workers-100k.jsonl`). Parent RSS read
   above a warm heap is also no bound: the bootstrap parent at j = 4 rose 8 KiB.
   Required: `workers = min(j, F) · w · draw`. The whole call is `MARGIN · (repeats · draw +
   max(workers, bootstrap))`, with `bootstrap = draw` at one worker and
   `min(j, n_bootstrap) · (draw + panel)` at j > 1. Resolve j with joblib's semantics (negative
   values, `available_cpus()`). Replace the parent-RSS argument with the parent's traced peak at
   j = 2 and 4 against its j = 1 traced peak. Re-derive w from the corrected count.

6. **major: the guard runs again inside every bootstrap replicate, after the learners have
   run.**
   Evidence: `_bootstrap_estimates` calls `self._replicate_estimator().fit(data)`
   (`estimator.py:7855`), and `fit` runs `_preflight`, so a guard placed there runs once per
   replicate. With `max_memory_bytes=None` each replicate reads `available_memory()` after the main
   fit's result is resident. At j > 1 the replicates read it inside loky workers while other
   replicates allocate. A replicate can then refuse mid-bootstrap. The call refuses after its
   learners have run, which breaks "refuses before any learner", and the error must then survive
   pickling across the worker boundary (C1's error rebuilds `predicted`/`budget` as `None`). The
   parent's prediction already counted the replicates.
   Required: the bootstrap replicate skips the retention check (a flag set in
   `_replicate_estimator`, as `_record_support` is), while refuter refits through
   `_refit_template` keep it with the stored value. Add a witness: a fit admitted at the start,
   with `available_memory` patched low after the main fit, completes its bootstrap. The listed
   "stored and reused" refuter test stays.

7. **should: the `MARGIN` rests on one cell, and the cited file does not exist.**
   Evidence: "One worker's RSS rose 1.16 times its traced peak (`w100.jsonl` …)". The file is
   `workers-100k.jsonl`, and its LTMLE row gives 211.5 MiB RSS against 183 MiB traced. In the same
   file the other j = 1 rows show RSS below the traced peak: SDR 325 MiB RSS against 399 MiB
   traced, and survival LTMLE 135 against 214. Each RSS was read above a heap that the warm-up
   fits had already grown. All runs held BLAS threads at 1, while users run the default, where
   OpenBLAS keeps per-thread buffers.
   Required: measure peak RSS from a cold process (fixture built, no warm-up fit) for one cell per
   family at 20k and 100k, at threads 1 and at the default. Report RSS / traced. State plainly
   that 1.25 is a judgement over those ratios plus drift, and say what it does not cover (BLAS
   buffers, the learner gap of finding 4).

8. **should: state the calibrated ranges and what happens outside them. "Coverage" is not an
   extrapolation test.**
   Evidence: the fitted ranges are T ≤ 8, R ≤ 4, J ≤ 2, P ≤ 32 (R ≤ 2), F ≤ 3, B ≤ 20 and one
   three-level node. J = 2 on the iterated mean has a single shape (T 4, R 2, H 4) per n, and it
   refused at 2k (`grid-g2.jsonl`). SDR and IPSI support competing risks (`sdr.py:120`), yet have no
   J = 2 cell, and "Coverage" omits them. "Coverage" runs one cell per configuration at 5k and 20k
   at the grid's own sizes, so no axis extends there. Findings 1 and 2 show that the linear form
   breaks just beyond the grid. The plan says nothing about T 12, R 8, J 3, K 6 or P 128.
   Required: list the calibrated range of each count in the plan, the docstrings and the
   technical reference. Decide the rule outside it: either refuse to guard ("outside the
   calibrated range; no check"), or guard with a stated lower-bound wording. Then add axis-extension
   checked cells: T 12 (a fixture that does not separate, since the GLM refused at T 12 on the
   iterated mean), R 8 (note `static()` stops at 4 regimens), J 3, a six-level node, P 128,
   F 10, default B, and SDR and IPSI with two causes. Each cell either passes or narrows the
   stated range.

9. **should: several mutation controls may not fail at the planned fixture size, and the
   fast-suite tests need a warm-up.**
   Evidence: at n = 1,000 and T = 3, the end-of-study iterated mean gave 0.86 MiB traced against
   1.24 MiB margined. Its R S J term is about 0.24 MiB margined, so dropping it leaves 1.00 MiB,
   still above the peak, and the "R S J dropped" control would pass silently. On the survival
   shape (S = 6) the result is 1.15 against 1.17 MiB, a coin flip under drift. The fixed `c0`
   dominates at the witness size. The "count wiring" test is a real value test of each count's
   source, but it is not the M3 control "drops one array and must fail predicted ≥ measured". Under
   xdist, the first fit in a worker also traces first-import allocations.
   Required: for each mutation, choose the fixture (n, T, R, H, J) so that the dropped term is at
   least 40% of the prediction. Write the expected post-mutation ratio in the plan before the
   run. Keep the count-wiring test, but do not count it as an M3 witness. Say that the worker term
   has no traced fast-suite witness (it spans processes), and that its evidence is the packet's
   RSS run. Every tracemalloc witness runs one untraced warm-up fit of the same family first.

10. **should: the two-cause witness fixture refuses at the planned size.**
    The grid's only two-cause iterated-mean cell refused at n = 2,000 (`grid-g2.jsonl`, J 2 with
    and without censoring). Required: name a two-cause fixture that completes at 1,000 to 2,000,
    with the event and competing rates stated, or move the witness to the smallest n that
    completes, and check its `k` there.

11. **should: the counts must equal the fitted counts.**
    Evidence: the plan defines `p` as the width of the widest history design. `fit2.py` fits on
    `p = P + 2T` for every family. The fixture's true width is `P + 2T − 1`. On hazard path fits
    (no time-varying columns) it is `P + T`, and on single-node hazard, `make_point_survival`, it is
    neither. An implementation that computes the true width therefore under-counts the `p` term
    against the constants it uses. R also needs a definition at the preflight: separable plans
    (separate from `plans`), a learned regimen (`learned_plan` gives one plan, while
    `branch_plans` gives four static plans for the followers), a tuned cap in the preview
    (`plans is None`, so use `len(regimens)`), and path slots. The formula's term list also
    disagrees with the constants table: `T B` against `F T B`, `R S (MSM)` missing from the
    formula, and fit2's unused `RTB`/`TB`.
    Required: refit on the counts the guard will compute from the prepared data, and define R, S,
    H, p and B for each route above. Make the formula, the table and `TERMS` name the same
    counts.

12. **minor: numbers in the text that the evidence does not carry.**
    Evidence: the SDR rows and constants come from an earlier fit than the committed `fit2.out`
    and `constants.json`. `c0` reads 0.41 against 0.43 MiB, `F T` 1.2 against 1.24, and `R H J`
    2.24 against 2.25. The 2k row reads 1.323/1.494/2.036 against 1.327/1.508/2.067, the 5k row
    1.389/1.774 against 1.393/1.786, and the 100k row has 30 cells and median 1.355 against 43 cells
    and 1.329. The hazard-path 100k row has 43 cells and median 1.414 against 44 and 1.408. "Checked
    at `repeats = 2`: … 1.23 to 1.70" against `fit2.out` 1.419 to 1.695. "Checked, not fitted …
    (1.22 to 1.80 margined)" against the regimen working model's 1.92 and 1.93. "Over every fitted
    and checked cell … 1.22 … 2.39" holds, but at the witness size the reviewer measured 2.60
    (hazard backward, T 3, R 1, F 1, n 1,000), which is close to `k = 3`. Required: regenerate the
    tables from the final `fit2.out` after the refit, and record the witness fixtures' own
    ratios beside `k`.

13. **minor: interaction with the binned-density guard.**
    `learners/density.py:_refuse_unaffordable` (`:153-200`) refuses an unaffordable hazard design
    mid-fit, against `available_memory()` only, and takes no `max_memory_bytes`. An explicit
    `max_memory_bytes` on an MTP fit therefore does not override every memory refusal the fit can
    meet, and J2d now refuses earlier, with another message, some requests that density refused.
    Required: say so in the docstring ("override in both directions" holds for J2d and H17 only).
    List the outcome change. When the `B²` terms dominate a refusal, the J2d alternative should
    also name `density_bins=`.

14. **minor: preview and message wording.**
    "A refused fit refuses in the preview with the same message" holds except for the budget,
    which `available_memory()` reads afresh. X is deterministic only for a fixed CPU count when
    `n_jobs=-1`. `check_memory_budget`'s text says "above the arrays already held". J2d's
    prediction counts the whole call, including `_prepare`'s copy, which already exists at the
    check, so it over-counts by about one panel. Required: word the J2d refusal and the note so
    they do not claim the prediction excludes held arrays, and say that X depends on the
    resolved worker count.

## Checked, not findings

- Placement: the end of `_preflight` (`estimator.py:6405-6420`) comes after the plans, the
  horizons, the draws (`repeats = len(draws)`) and the per-draw preflights, and before any
  learner. `_planned_fits` calls the same `_preflight(..., preview=True)` (`:6451-6470`).
- Scoping: `SurvivalCTMLE` (`collaborative.py:1713`) and `SurvivalDRTMLE` (`drift.py:1619`) have
  their own `__init__` without `max_memory_bytes`, and the baselines do not take it, so a
  `ClassVar` switch on `LTMLE`, `SDR` and `IPSI` with the two subclasses set off is consistent.
  The `max_memory_bytes` class default `None` on `_SequentialEstimator` (`:5058`) keeps H17's
  fixed limit for them.
- Reuse: `_refit_template` and `_replicate_estimator` are `copy.copy` (`:7734-7762`), so the
  stored value reaches refits and replicates without extra code. Finding 6 is about whether the
  replicate should check at all.
- One keyword: H17's `None` (2 GiB, `CapabilityError`/`API_REDIRECTION`, `hazard.py:2265-2274`)
  and J2d's `None` (`available_memory()`) are stated per guard, and an explicit value replaces
  both. That satisfies design review finding 5 and R2.
- Error class: `LongitudinalMemoryError(MethodConfigurationError)` with `predicted`/`budget`
  follows `ContinuousSurvivalMemoryError` (`survival/_memory.py:65-73`). No resource
  `RefusalReason` exists yet, so `INVALID_DECLARATION` matches `check_memory_budget`.
- Facade: `_spelled_memory_refusal` (`study.py:7026-7063`) is the right precedent. Wrapping
  `_estimate_longitudinal` and the longitudinal branch of `planned_fits` (`study.py:6638-6642`)
  covers both. The engines the facade builds include unguarded classes, and the wrap is harmless
  there.
- `k = 3`: at n = 1,000 and T = 3, the eight witness families the reviewer ran gave margined
  ratios of 1.28 to 2.60 (`out` lines of `probe.py`), so the bound is plausible at the witness
  size once findings 1 to 3 are fixed. The lower side has only 25% headroom at the LP's binding
  cells, which is intended: a drift beyond it means the guard no longer bounds.
- Worker figures: the per-worker numbers in the workers table (60, 54, 266, 268, 351, 114 and
  112 MiB) match `workers-100k.jsonl`.
- The LTMLE, IPSI, single-node hazard, backward-pass and continuous-node rows of the ratio table
  match `fit2.out`.
