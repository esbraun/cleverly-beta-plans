# X139 plan: Cox hazard learner and continuous-time survival engines at 1M rows

Rev 3, 2026-12-03 (rev 3 adds PR B, section 11; reviews: `plan-review.md` rev 1, `plan-review-2.md` rev 2, `plan-review-3.md` rev 2.1; remediation in section 10). Base: cleverly-tmle main `628f4134`. Comparison plan under the
[scaling review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md).
Evidence: [survival.md](../../external-review/scaling-review-2026-12-03/survival.md) (C-1 to C-6,
m-2, m-3), [scope.md](scope.md).

Every part here is an **equivalent implementation** (mode of the review procedure): same data,
learners, folds, seeds, grids and targets; only summation order changes where stated. No part
changes an analysis. Analysis changes (coarser grids, sampled fits) stay user choices and are out
of scope.

## 0. Sources

- Breslow (1972) and Cox (1972), the Breslow partial likelihood and its information; the code
  already implements them (`cox.py:1-14`). The rewrite in 3.1 is algebra on the same sums, not a new
  source.
- Andersen, Borgan, Gill and Keiding (1993), section VII.2: the observed information of the Cox
  partial likelihood with left truncation, `I = sum_e d_e [S2_e/S0_e - zbar_e zbar_e^T]` over risk
  sets `{i : entry_i < t_e <= time_i}`. Standard; read from the existing implementation's
  docstrings and `_risk_sets` (`cox.py:110-133`), which define the risk sets this plan keeps.

## 1. Scope

Ships, in two cleverly-tmle PRs (Eric 2026-11-26: natural groups, few PRs):

**PR A, Cox and the nuisance phase (bug first).**

- A1. Exact two-gemm Breslow information in `CoxHazard` (C-2).
- A2. One time-sorted standardised design per fit, blocked running sums, no `(n, b, q)` arrays
  (C-3, Cox side).
- A3. The continuous-survival memory guard rebuilt from the real working set (C-4, the
  wrong-refusal bug), with a wide-p fixture.
- A4. The nuisance phase's independent fits run on `n_jobs` threads with every random draw taken
  first, so results do not depend on `n_jobs` for the learners listed in 3 (C-5, m-1).
- A5. Engine standing copies trimmed where they are pure copies (C-3, engine side:
  `engine.py` `column_stack`, `X[train]` per call).
- A6. The per-column per-unit `np.ptp` loop in `_longitudinal_data.py:268-277` vectorised (m-2).
- A7. `ContinuousLongitudinalTMLE`'s guard gains the terms it misses (a p term and the
  continuation's `(cU, d)` repeat), so a fit that cannot fit is refused with
  `ContinuousSurvivalMemoryError` rather than failing with `ArrayMemoryError` (C-6, guard half;
  a wrong-acceptance bug).

**PR B, continuous-time longitudinal engine (C-6, compute half).** Main-terms continuations
evaluated as broadcast `(c,) + (U,)` vectors instead of the `(cU, d)` repeat; dense `(rows x M)`
node arrays built and consumed a block of rows at a time on the C2 pattern. B starts after A merges
and gets its own design section in a plan revision (rev 2) once A's measurements are in, because
it needs a design pass of the node walk (`longitudinal.py:_pass`) that A does not.

**Assessed, not fixed here: C-1 walk time (quadratic, memory-safe).** Two exact directions exist:
(i) a Cox-factorised evaluation, since `CoxHazard.hazard_factors` (`cox.py:484-511`) already
returns per-row scales and one baseline per time, so a block's cumulative hazards are a rank-one
product, but the targeting step tilts each (unit, time) cell, so the plug-in after a step is not
rank one and the walk's score integrates over t; whether a finite set of per-unit scalars carries
the targeted state needs a derivation; (ii) a compiled fused kernel, which needs a new dependency
and the review procedure's native-code case. This plan records the assessment and recommends a
separate design note (open question Q1); it is not deferred work being dropped, it is a design
that needs theory before code.

**Assessed, unchanged:** m-2's second loop (`longitudinal.py:1123`, a per-visit prefix
product, O(visits) scalar work: about 5 s at 1e6 units x 5 visits); m-3 bootstrap (replicas stay
single-threaded by design, `baseline[index]` per worker is one replicate's data) and truncation
curves (refits are the analysis: each truncation level is a different fit).

**Out of scope:** C-7 and C-8 (discrete-time hazard routes, `SurvivalCTMLE`) belong to X137 and
X140. No new refusal is added.

## 2. Theory

No estimand, influence curve or remainder changes. The claim for every part is numerical
equivalence of the fitted nuisance models and therefore of every downstream result, at rounding.

**A1 identity.** With risks `r_i = exp(z_i^T beta - shift)`, event times `t_e`, ties `d_e`,
`S0_e = sum_{i in R_e} r_i`, `S1_e = sum_{i in R_e} r_i z_i`, `zbar_e = S1_e / S0_e`:

```text
sum_e d_e S2_e / S0_e = sum_i r_i z_i z_i^T * H_i,   H_i = sum_{e : i in R_e} d_e / S0_e
I = Z^T diag(r H) Z  -  Zbar^T diag(d) Zbar
```

Without entry, `i in R_e` iff `t_e <= time_i`: `H` is a prefix sum of `d_e/S0_e` in time order
(position k of the sorted rows is at risk at e iff `start_e <= k`, `start` as `_risk_sets`
defines it, so `H_sorted = cumsum(bincount(start, d/S0, minlength=n+1))[:n]`). With entry, the
risk set also needs `entry_i < t_e`: subtract the same prefix sum read through `entry_start` in
entry order. Ties keep Breslow's `d_e` and the same `start` (searchsorted left), so tied rows are
in every risk set they were in before. Exactly equal in real arithmetic to `_loglik_parts`
(`cox.py:180-215`); only summation order differs. Prototype (this thread, 2026-12-03, single
thread): relative max difference in the information 1.2e-15 to 1.2e-14 over n 2,000 to 20,000,
q 5 to 301, with and without entry and ties; gradient bitwise equal; 60x at (20,000, 101), 108x
at (5,000, 301).

Cost: two gemms, `O(n q^2)` flops in BLAS and `O(n q + M q)` memory, against `O(n q^2)`
elementwise work and `(n, b, q)` temporaries now.

**Where rounding enters.** `A - B` is not a new risk: the base subtracts
`S2_e/S0_e - zbar zbar^T` per event and sums, so its error is already of order `eps * A`
(review finding 4). The new source is `H` under delayed entry, a difference of two running sums of
`d_e/S0_e`; for a row with a short window late in calendar time both are large. Measured in the
review: 4e-11 relative information difference at n 40,000 with calendar-time entry (1e-14 for
early entry). The prefix sums are therefore accumulated with compensated (Neumaier) summation, so
each is within a few ulps of its exact value and the difference's error is bounded by about
`2 eps C(time_i)`, below the base's own error in its differenced tails (`_at_risk` subtracts two
uncompensated running sums of `n` terms). A rounding-negative `H` is clamped to zero (a row's
`H` is a sum of positive terms). Tolerances on entry fixtures come from the pilot in 4.0, not a
fixed 1e-12.

**What the change moves.** Newton stops where the score is below tolerance or the step is below
rounding, not at the exact fixed point. On an ill-conditioned information a different path stops at
another point of a flat valley: the review measured coefficient relative differences of 2.8e-6
(collinear pair, noise 1e-6) and 3.8e-9 (n 20,000), with fitted hazards and baseline jumps within
6e-10. Equivalence is therefore stated on what the stopping rule controls: the score at each
version's final coefficients (both below tolerance), the log partial likelihood (relative
1e-12), the fitted cumulative hazards and baseline jumps on the fitting rows, and downstream psi,
SE and influence curves. Coefficients are compared only on well-conditioned fixtures. Discrete
decisions downstream (the selection's `argmin`, the propensity selection, walk step and halving
counts) can flip on a knife edge; 5.1 measures that on the registered studies before any claim.

## 3. Code

### A1, A2: `src/cleverly/survival/cox.py`

- No re-sorting of the design (rev 1's idea is dropped: it would change `center_`/`scale_` in
  the last bits and the DataFrame indexing path for nothing). `CoxHazard.fit` builds the design
  once; for `terms="interaction"` only (the hstack is the fit's own array) it is standardised in
  place; for "treatment" (a view of `X`) and "main" (possibly `X` itself) `_standardize` makes the
  one copy; a test pins that `X` is unchanged for every `terms` (rev 2 review N6) (`Z - c` then `/= s` in place, bitwise the same
  values as `(Z - c) / s`). `_design`'s signature stays (`tests/studies/continuous_survival_concrete.py:296`
  imports it).
- `_loglik_parts` (`cox.py:180-215`) is replaced by the A1 form, reading rows through the risk
  sets' `order` and `entry_order` index arrays a block at a time:
  - `S1` at the event times by a reverse block scan with the carry folded into the block's last
    row before its cumulative sum, so the additions are those of the base's single running sum
    (bitwise equal to base `S1` for any block size); with entry, the same scan over rows in entry
    order, subtracted as today.
  - `Zbar` formed in place (`S1 /= S0`); `B` accumulated over event blocks of the same byte size,
    so no `(M, q)` temporary beyond `Zbar`.
  - `H` from compensated prefix sums of `d/S0` (2), clamped at zero.
  - `A` accumulated as `syrk(sqrt(r H) * Z_block)` over fixed row blocks (exactly symmetric, half
    the flops; NumPy's `block.T @ block` rank-k update, upper triangle mirrored; review A3/A4: SciPy's
    `dsyrk` wrapper copied each block holding the GIL, so threaded fits barely overlapped).
  - The block size is the constant `_BLOCK_BYTES`, never budget-derived.
- `partial_log_likelihood` builds the standardised design a block of rows at a time
  (`_standardized_eta`), so `select_hazard`'s two likelihood calls per member and fold on the outer
  training rows no longer build `n_train x q` copies (the losses move by an ulp; the selection is
  checked in 4.4 and 5.1). `linear_predictor` stays one product, so `hazard_factors`' scales and
  every predicted hazard are unchanged (rev 2 review N5).
- `select_hazard` (`cox.py:315-410`): member fits on inner folds still receive `X[rows]` (an
  `n x p` copy, freed after the fit); unchanged otherwise.

### A3: `src/cleverly/survival/_memory.py`

- `COX_FIT = 3 * F8` times `train_size * design_width**2` (`_memory.py:64-68, 452-456`) models
  arrays that no longer exist. Replace the nuisance phase with a sum of the arrays the code now
  holds, each term written next to the line that allocates it:
  - per concurrent job: the fold's training copy `F8 n_train (p + 1)`, one inner-fold member copy
    `F8 n_train (p + 1)`, the standardised design `F8 n_train d` (two transiently for
    interaction: the hstack is standardised in place, but `Z.std` makes a temporary), `Zbar`
    `F8 min(M, n_train) d` with `M` the training rows' distinct event times bounded by the event
    count known before fitting, and block temporaries `k * min(_BLOCK_BYTES, F8 n_train d)`;
  - times `min(n_jobs, jobs)` concurrent jobs (A4), plus the existing `TREATMENT_FIT` term (linear
    in p; checked at p 200 for honesty, not because it can refuse early).
- `tests/unit/test_continuous_survival_memory.py:342-353` (wide Cox nuisance test) is rewritten,
  not duplicated: it keeps `peak <= predicted <= 1.25 * peak` on the whole nuisance window
  (`select_hazard` calls included), with two mutation controls (drop the design term: misses the
  peak; restore the quadratic term: exceeds 1.25x). Added cells call `peak_bytes` only (no fit, CI
  budget): the default library at (n 20,000, p 100) and (5,000, 300) is admitted under 13 GiB,
  which base refuses (pinned by computing the base formula in the test as the mutation).
- One measured fixture at wider p (n 2,000, p 60, interaction) inside the CI budget, same
  tightness.

- **Amended after impl reviews A and A2 (2026-12-03).** The test measures what the nuisance window
  adds over the traced inputs (`grown`), not the whole window. `grown <= nuisance_bytes +
  fitted_hazards_bytes` at every cell (p 1, 8, 20, 60, and the default 10 folds with three
  causes); the 25% tightness of the jobs' term is claimed from p 20, where the Cox design
  dominates. Below that the per-row vectors, counted at their largest, take the slack: the term is
  within 2.25x of `grown`, and at p 1 dropping the per-row term misses `grown` (mutation). The
  fitted models' baselines (`fitted_hazards_bytes = 8 V ((J + 1) M + 2 n_train)`) are a new
  term in every phase's fixed memory: each fold's chosen cause and censoring models keep their
  event times and jumps and the walk's source keeps the baseline on the grid. Missing them put the
  walk, final and estimates windows 1 to 13% over their predictions at the default 10 folds with
  2 or 3 causes, on main before X139 as well (impl-review-A2 A2-1); a 10-fold, 3-cause fixture now
  pins it with a mutation control.

### A4: `src/cleverly/survival/engine.py` nuisance phase (`engine.py:1508-1545`)

- Today each outer fold draws its inner labels (`_stratified_folds(..., rng)`) then fits J + 1
  hazard selections and the propensity selection serially (`engine.py:1508-1545`). New order:
  (1) draw every fold's inner labels in the current order (same RNG consumption, same labels);
  (2) build jobs (fold x {cause j, censoring, propensity}) whose payloads carry the fold's position
  and inner labels, never `X[train]`; each job materialises its own training rows and frees them
  when it returns, so at most `min(n_jobs, jobs)` copies exist at once (the guard's `COX_ROWS`
  term per job). One job per model, not per fold, so a fit without cross-fitting (one fold) still
  runs its J + 2 models in parallel (rev 2 review N1);
  (3) run them in threads through `_chunked.for_blocks` (which calls `map_parallel(...,
  require="sharedmem")`), each job in a copied context under its own warning recorder, as the
  walk's blocks run, errors raised in job order; (4) consume results in the original order.
- Each job runs under `thread_limit()`, the package's configured native limit (one thread by
  default: "single-threaded fits, parallel across fits", `learners/_threads.py`), at every
  `n_jobs`, including 1. A fit's BLAS reductions are then the same whatever runs beside it, so the
  existing bitwise `n_jobs` test (`test_continuous_survival_blocks.py::test_threads_change_no_bit`)
  keeps holding. DR15 becomes two rules: the walk leaves BLAS settings alone (the two-BLAS-threads
  test keeps watching only the walk's blocks: the engine calls its own `for_blocks` binding for the
  nuisance jobs, so the test's patch of `_chunked.for_blocks` sees the walk alone), and each
  nuisance fit runs under the package limit, restored after (new witness: a wrapped
  `select_hazard` reads one BLAS thread inside every fit under a caller setting of two, and the
  caller's two after; removing `thread_limit()` fails it). A user fitting one very large model
  raises the limit with `set_thread_limit(None)` (rev 2 review N7, rev 2.1 review M1).
- BLAS setting per arm, stated for every comparison: base ran the nuisance fits at the caller's
  BLAS setting (all cores by default); the candidate runs them at the package limit (one thread).
  5.1 runs both arms with every BLAS pool pinned to one thread (as the studies themselves run,
  OMP=1), so the comparison isolates the code change. K3 and K5 report both the pinned comparison
  and the shipped-defaults comparison, and K1b times a single-threaded `syrk` at 1e6 rows so the
  one-thread cost is measured, not assumed (rev 2.1 review m2).
- Results do not depend on `n_jobs` for `CoxHazard`, `StratifiedNelsonAalen`, the seeded
  propensity candidates, and seeded or clonable scikit-learn learners. A user learner drawing from
  NumPy's global generator without a `random_state`, or one that is not thread-safe, is not covered;
  the `n_jobs` text says so. Default `n_jobs=1` keeps today's behaviour.
- The bootstrap is unchanged: replicas run with `n_jobs = 1` (`engine.py:1043`) and
  `bootstrap_phase` assumes one thread per replicate. `continuous_truncation_curve` refits go
  through the same nuisance function and inherit the threads.

### A5: engine copies

- `engine.py:1415` `column_stack([A, L])`: `X` is built once (unchanged). `X[train]` is one copy
  per running job (A4), counted per job by the guard; a shared per-fold copy would conflict with
  per-model jobs and save at most `(n_jobs - 1)` copies of `n x p`, which the guard already counts
  (rev 2 review N1). `HazardSource.add` (`_chunked.py:1308`) copies are
  transient (survival.md "Checked and fine"); unchanged.

### A6: `src/cleverly/survival/_longitudinal_data.py:268-277`

Per-unit max minus min by `np.maximum.reduceat` and `np.minimum.reduceat` over the unit heads;
the error names the first offending (column, unit) in the same order as the loop.

### A7: `_memory.longitudinal_peak_bytes` (`_memory.py:640-697`)

Add the continuation input `F8 * c * U * covariates` (the repeated design `Xr`) and the
per-node design copies. Pinned as an upper bound of a measured `tracemalloc` peak of a small fit
(n 300, p 2 and p 50; the `(cU, d)` repeat makes p matter), within 1.5x, with a mutation control that
removes the new term and misses the peak; the fixture is checked to fail on base before adoption.
No box-memory-dependent cell. After PR B the terms shrink to the blocked form.

## 4. Tests

4.0 Pilot (before tolerances are fixed): on the 4.2 witnesses and the calendar-entry fixture,
measure base-vs-candidate differences in information, score at the final coefficients, log
likelihood and hazards; set each tolerance at 100x the largest pilot difference, capped at the
values below; for entry fixtures there is no cap (candidate-vs-base differences reach about
3e-11, because both carry rounding), and the entry check is instead against an extended-precision
reference: the candidate's error at most 2x the base construction's, with a mutation that swaps the
compensated sums for plain ones and must fail (rev 2 review N3). Recorded in
`rows/X139/evidence/`. The compensated sums are vectorised (two-sum error terms from the running
sum and its shifted copy, then their running sum: about 3 ms per 1e5 terms), and the same `C(time)`
summation is used with and without entry, so `entry=None` and `entry=0` stay bitwise (N4).

Amended after impl review A2 (2026-12-03): the information tolerance is 1e-13, about 40x the
largest non-calendar pilot difference (2.4e-15), not 100x, since more slack would only hide a real
change. Calendar entry reaches 2.7e-14 because the reference itself loses precision there; the
long-double test, not this tolerance, is the precise check for that case. The fit-level
tolerances follow the 100x rule over both block settings (`evidence/pilot.txt`): hazards 3e-12,
baseline jumps 1e-11, coefficients 3e-11. The score is bitwise across block sizes for every q,
including q = 1, whose event sum is taken in one call because NumPy sums a single column pairwise.

4.1 Exactness of A1 (`tests/unit/test_cox_blocks.py`, rewritten): against the one-array reference
kept in the module (extended to delayed entry through `_at_risk`), for plain, tied, early-entry,
tied entry with entries equal to event times, NaN times, and calendar-time entry, with
`_BLOCK_BYTES` forced to one row, three rows and everything: log likelihood equal, score bitwise
(the carry is folded before the cumulative sum), information relative `1e-13` (entry cases: the
pilot's tolerance), symmetric exactly.

4.2 Witnesses: `log(time)` tracking covariate (late risk-set means more than 5 SDs from zero);
near-collinear pair; calendar-time entry (span 100 and 1,000 times the window, n 4,000 and 20,000
within the CI budget at the smaller one and an evidence-only run at the larger). Assertions on the
score, likelihood and hazards (2); coefficients only on the well-conditioned ones.

4.3 Entry term: a nonzero witness (dropping the entry correction moves the information by more
than 3%) and a mutation of a copy of the production function without it, which must fail;
`entry=None` and `entry=0` give the same fit bitwise (`test_cox_entry.py:101-111`, kept).

4.4 Tests that change, and their replacements:

| test | today | replacement |
| --- | --- | --- |
| `test_cox_blocks.py` byte identity of fits (`:143-166`) | bytes | per-case agreement: hazards and baseline jumps `1e-10`, coefficients `1e-10` except the singular (split arbitrary) and boundary (hazards `1e-7`) cases, same flags and warnings |
| `test_no_block_size_changes_a_byte`, skipped-row and NaN-row mutations | bytes, row blocks of the information | block-size agreement at `1e-13` and a skipped-block mutation of the product loop |
| `test_a_continuous_survival_fit_is_unchanged`, `test_the_hazard_selection_is_unchanged` | bytes | psi and SE `1e-9`, losses `1e-10`, same choice |
| `test_a_large_fit_at_its_maximum_is_converged` | fixture reached the iteration cap | a fixture that still reaches the cap under A1 (n 12,000, seed 1, found by search over n 5,000-20,000 and seeds 1-11; n 5,000 and 8,000 no longer reach it), same mutation |
| `test_the_hard_cases_reach_the_paths_they_name` | boundary, singular and halving fixtures reach their paths | kept; it passes on the draft (rev 2 review N9) |
| `test_cox_entry.py:91-99` select refit equals direct fit bitwise | bytes | kept: both go through the same `fit` |
| `test_continuous_survival_memory.py:342-353` | quadratic term, 1.25x | rewritten as A3 |
| `test_continuous_survival_blocks.py:316-321, 531-533` golden at `1e-10` and exact step counts | golden from an earlier exact rewrite | kept unchanged; it passes on the draft; a failure is read as a finding, not loosened |

4.5 End-to-end equivalence is evidence, not a test: an evidence script under
`rows/X139/evidence/` runs `ContinuousSurvivalTMLE` and `ContinuousLongitudinalTMLE` on the
existing small fixtures at base `628f4134` and the candidate and reports psi, SE, influence curves
and records. The suite's own end-to-end witness is the existing golden (4.4 last row) plus
`test_a_continuous_survival_fit_agrees`.

4.6 `n_jobs` invariance (A4): `n_jobs=1` and `n_jobs=3` give identical psi, influence curves,
records and inner labels (BLAS threads pinned to 1: bitwise); a job's warnings appear once, in job
order; a process backend set with `joblib.parallel_config` does not take the jobs.

4.7 Guard fixtures (A3, A7) as listed in 3, each with its mutation controls.

4.8 A6: the error case names the same column and unit as the loop did; a fixture with constant
columns passes.

## 5. Studies

### 5.1 Study equivalence check (decides whether any study regenerates)

Every registered study that fits `CoxHazard`: `continuous_survival`, `_causes`, `_variance`,
`_functionals`, `_concrete`; `continuous_survival_bootstrap`, `_cross_fitted`, `_screen`;
`refuter_calibration_continuous_survival`; `continuous_time_longitudinal`,
`continuous_time_longitudinal_law`. For each, the first 20 replicates of every cell (fewer where a
replicate is costly: at least 5, declared in the evidence brief before the run) at base and at the
candidate, single-threaded, same seeds. Report per study the largest absolute and relative
difference in psi, SE and the recorded diagnostics, and every flip of a selection, step or halving
count, refusal or lost replicate. Decision rule, fixed now and binary: a study regenerates (per CLAUDE.md) if any
replicate in its slice shows a flip, or a difference `|delta| > 1e-8 * max(|psi|, SE)` in any
estimate (the SE term keeps the rule defined at psi near 0); otherwise it does not. The slice is a
sample of the study's replicates, so a no-flip result bounds the flip rate (at 20 replicates per
cell, a per-replicate flip rate above about 15% per cell would be seen with probability 0.96), it
does not prove its absence. The difference test applies to every estimate the study records
(psi and SE per target, cell and replicate), with the study's own diagnostics compared for flips.
A study whose recorded verdict sits within one replicate's change of its threshold is listed in the
evidence note for the record; the binary rule above still decides (rev 2 review N2, rev 2.1 review
m1). Runs in a
run-only runner thread on the brief this thread writes (project rule); the brief carries the
keepalive and checkpoint-push rules.

### 5.2 Performance acceptance (not a scientific study)

Owner: this thread. Rollback: revert PR A (no saved artifact depends on it). Environment: cloud
session, 4 cores, 16 GB; BLAS threads pinned to 1 for timing cells unless the cell says otherwise;
fresh subprocess per run with flushed stage markers (start, data, end of the nuisance fold loop,
end of fit); `tracemalloc` and RSS high-water both recorded. Evidence under
`rows/X139/evidence/2026-12-xx/`. A pilot of 3 runs on K1's smallest cell and on K3 sets the
repetition count (default 5 paired alternating runs, 3 at cells above 10 minutes). Acceptance reads
the worst paired ratio, not the median. Budget stops are recorded as censored, with the bound.

| cell | public call | budget | acceptance |
| --- | --- | --- | --- |
| K1 | `CoxHazard("main").fit` at (20,000, 101), (5,000, 301), (100,000, 201) | base 30 min/run, candidate 5 min | worst paired time ratio at least 10x; peak traced memory at most half; hazards within the 4.0 pilot tolerance |
| K1b | candidate only: `CoxHazard("main").fit` at (300,000, 501) and (1,000,000, 101) | 30 min, 14 GB | completes; base keeps its source bound (1.5e-8 s x n q^2 per Hessian) |
| K2 | `CoxHazard("treatment").fit` at (100,000, 1); control (1,000, 5) | 1 min | candidate no slower than 1.2x base, floor 5 ms |
| K3 | `ContinuousSurvivalTMLE` default library, n 2,000, p 50, stage "nuisance" | 30 min | nuisance stage at least 3x faster (the pilot measures the propensity selection's share, which A1 does not touch; if that share caps the gain below 3x the threshold is revised before acceptance runs, with the reason recorded) |
| K4 | `peak_bytes` at (20,000, 100) and (5,000, 300), 13 GiB; one measured fit at (20,000, 100), cross-fit off, two-member library | 30 min, 14 GB | admitted; measured peak at or below prediction |
| K5 | nuisance stage at n 10,000, p 50, `n_jobs` 1 vs 4 (both under the package's default limit of one native thread per fit, the shipped behaviour of each) | 30 min | at least 2.5x, identical results |
| K6 | `ContinuousLongitudinalTMLE` guard vs measured peak at small n (A7) | 5 min | upper bound within 1.5x |

Maintained alternatives considered: lifelines `CoxPHFitter`, scikit-survival `CoxPHSurvivalAnalysis`
and statsmodels `PHReg` implement the same Newton fit, but with Efron ties by default, different
delayed-entry and convergence contracts, and no access to the bounded-spread halving and
monotone-likelihood test this learner pins; adopting one would change fits, not speed them. The
fix stays in NumPy/SciPy BLAS; no native code.

**Projected 1e6 x 500 cost after PR A** (extrapolation): about 320 Cox fits x about 6 Newton
iterations x 50-100 s per information (gemm) is 25-55 CPU-h, from 2,700-6,100; the walk's 300-700
CPU-h (C-1) is then the dominant cost, which is why Q1 matters.

## 6. Plots and assessment

No new estimator, engine, target, option or support key. `n_jobs` already exists and now also
covers the nuisance phase; plots, refuters, sensitivity and validation read results that do not
change (beyond rounding). No KINDS or plot-matrix entries change.

## 7. Docs

- `ContinuousSurvivalTMLE` and `ContinuousLongitudinalTMLE` docstrings: the `n_jobs` text (now the
  nuisance fits too) and the memory guard text.
- The continuous survival user-guide page's memory/performance paragraph and
  `docs/technical-reference` page for the continuous engine where they state the guard's scaling.
- `docs/roadmap.md`: no row (X139 is a plans row from the scaling review, not a roadmap item); the
  scaling section of the roadmap, if it lists the Cox Hessian, is updated.
- `docs_impact` run before the PR.

## 8. Order of work

1. PR A: A1+A2 with 4.1-4.4, then A3 with 4.7, then A4-A7. Performance acceptance K1-K6. One PR.
2. Plan rev 2 with PR B's design (node-walk blocking), its review, then PR B.
3. Q1's design note for the walk (C-1), if Eric agrees.

No dependency on other open rows. X136 (point routes) and X137 (longitudinal history) touch other
files; `_memory.py` is shared with no open branch.

## 9. Open questions

- Q1. Walk time C-1: start a design note for a Cox-factorised walk now, or after PR A and B?
  Recommended: after PR A merges, in this row, by Opus high (it is the genuinely difficult design
  in this row); the compiled-kernel route only if the derivation fails.
- Q2. Default `n_jobs` stays 1 (existing contract). Recommended: keep it; the docs say how to use
  more threads.

## 10. Remediation of the rev 1 review

| finding | change in rev 2 |
| --- | --- |
| 1 major, coefficients in flat valleys | equivalence on score, likelihood, hazards (2, 4.2); coefficients only on well-conditioned fixtures |
| 2 major, study claim unshown | 5.1 base-vs-candidate replicate slices of every Cox-based study, decision rule fixed |
| 3 major, byte-pinned tests | 4.4 table of tests that change and their replacements |
| 4 major, entry cancellation in H | compensated prefix sums, clamp, calendar-entry witness, pilot tolerances (2, 3, 4.0, 4.2) |
| 5 major, threading spec | sharedmem, copied context and recorder, thread_limit(1), index payloads, bootstrap unchanged (3 A4) |
| 6 major, guard omissions | blocked likelihood design, in-place Zbar, event-blocked B, full term list with min(block) terms, 1.25x kept with two mutations (3 A3) |
| 7 major, unreadable reference | 4.5 is an evidence script; the suite keeps the existing golden |
| 8 minor, A7 box memory | tracemalloc upper bound at small n, p 2 and 50, mutation, checked to fail on base |
| 9 minor, performance table | budgets, pilot, worst-ratio rule, owner, rollback, 1e6 candidate cell, stage markers, alternatives (5.2) |
| 10 minor, carry and input handling | carry folded before the cumsum (bitwise S1), entry-order scan stated, no re-sort (no DataFrame indexing) |
| 11 minor, scope | m-2 second loop and m-3 assessed unchanged with reasons; 1e6 projection after PR A |
| 12 minor, n_jobs caveat | stated in 3 A4 and the docs |
| 13 nit | syrk with clamp; TREATMENT_FIT rationale; line references |
| 14 nit, early implementation | the draft is on the branch as WIP and is brought in line with rev 2 before the implementation review |

### Remediation of the rev 2 review (`plan-review-2.md`)

| finding | change in rev 2.1 |
| --- | --- |
| N1 major, per-job copies vs shared fold copy | per-job copies (A4), A5 drops the shared copy; one job per model so a one-fold fit still parallelises |
| N2 major, 5.1 rule | binary rule with the SE term; the slice's power stated; near-threshold verdicts read by hand |
| N3 minor, entry tolerance cap | entry checked against an extended-precision reference (candidate <= 2x base) with a plain-cumsum mutation |
| N4 minor, Neumaier speed, entry=0 | vectorised two-sum; same summation with and without entry (bitwise `entry=0` test kept) |
| N5 minor, blocked `linear_predictor` | `linear_predictor` stays one product; only `partial_log_likelihood` is blocked |
| N6 minor, in-place standardisation | in place for interaction only; test that `X` is unchanged |
| N7 nit, BLAS threads | every nuisance job runs under the package's thread limit at every `n_jobs`; K5 both arms at the shipped setting |
| N8 nit | the gradient reads the full `Zbar`; the entry subtraction's second `(M, q)` array is inside the guard's `COX_FIT = 3` (design, `S1`, the entry tail) |
| N9 nit | 4.4 lists the hard-cases test; the n 12,000 fixture's search recorded; K1 hazards follow the pilot |

### Remediation of the rev 2.1 review (`plan-review-3.md`)

| finding | change in rev 2.2 |
| --- | --- |
| M1 major, DR15 test fails | DR15 split into two rules; the walk test watches the walk alone (separate `for_blocks` binding for the nuisance jobs), and a new nuisance witness reads the limit inside every fit; both pass on the branch. Verified again in the implementation review rather than a fourth plan review, since the fix is code and tests already on the branch |
| m1 | near-threshold verdicts recorded, the binary rule decides; the difference test's scope stated |
| m2 | BLAS setting per arm stated; 5.1 pinned to one thread; K3/K5 report pinned and shipped defaults; single-threaded syrk timed at 1e6 |
| m3 | `carry` copied, so two blocks at most (`COX_BLOCKS = 2` holds) |
| nits | stale comment fixed; A4 names `for_blocks`; N3's extended-precision test skips where `longdouble` is double |

## 11. Rev 3: PR B, the continuous-time longitudinal engine

Inputs: [pr-b-exploration.md](pr-b-exploration.md) (data flow, arrays, measurements; refs `L`,
`T`, `N`, `M`, `C` as there) and [design-walk.md](design-walk.md) (Q1 answer). PR A's guard (A7)
already refuses the fits that cannot fit; PR B makes them fit. Same mode as section 0: an
equivalent implementation, only summation and evaluation order change.

### 11.1 What PR B can and cannot change

The fit's cost is about 5 us per (row, grid-time) cell per regime and about 1.65 n M cells
(`design-walk.md` 6). M is the pooled grid of distinct event, visit and horizon times, so on
continuous times M is about 2n and cost is quadratic in n; on day-resolution times M is bounded
(10 years: 3,653) and cost is linear in n. Q1's answer (`design-walk.md` 2.3, 10): no exact
factorised walk exists (the product-limit survival is not finitely separable and the tilt puts the
continuation value into the exponent). PR B therefore makes memory independent of n x M
(streamed blocks), removes the continuation evaluation's `(cU, d)` repeat, and takes the exact
constant-factor reductions; C-1's exponent is documented as the estimator's cost on its grid.

Out (decided 2026-12-03, row thread; Eric told in the thread): the class engine of
`design-walk.md` 2.5 (about 2.5x on discrete designs only, moves results by an ulp, no gain on the
continuous-covariate target); the active grid and a compiled kernel (`design-walk.md` 6.2, 6.4)
stay recorded options. Q1 closes with this section.

### 11.2 Parts

- **B1. Continuation evaluation without the repeat** (`L:1240-1267`, `N:662-685`).
  - Generic path, any learner: rows in blocks of `NODE_CELLS // (U B (d + 1 + B))` rows (at least
    one); each block builds its `(c_blk U, d)` repeat, calls `hazards`, writes its `(J, c_blk,
    U, B)` slice. Same calls on fewer rows: bitwise equal to today for row-wise `predict`
    (sklearn regressors and the shipped members are row-wise).
  - Linear path, the shipped members (`_SoftLogistic`: `StandardScaler` then `LogisticRegression`;
    float members; `_ZeroContinuation`): the logit is `a_i + g_m + e_b` with `a_i = x_i . w_x`
    `(c,)`, `g_m = w_u u_m` `(U,)`, `e_b` `(B,)`, the scaler folded into `w` and the intercept.
    The probability is `expit` of the broadcast `(c_blk, U, B)` sum; `taken` carries across
    causes as today. `_DefaultContinuation`'s selection (N:519) picks one member; the linear
    path asks the selected member for `(w_x, w_u, w_e, b)` through a private method and falls
    back to the generic path when a member does not offer one. Rounding differs from sklearn's
    `predict_proba` (folded scaler, order of the dot product): pinned at 1e-13 relative per cell
    against the generic path, and covered by 11.5's equivalence check.
  - The `u <= entry` zeroing (L:1266) is applied per block.
- **B2. Streamed nodes.** A node's dense inputs (`exits` `(E, c, M)`, `slot_weight`, the
  observed-data lookups of B3) and its continuation `(J, c, U, B)` are built a block of rows at a
  time by the code that builds them today (`_node_base` L:1130-1239 restricted to the block's
  rows; B1 for the continuation). The walk follows C2's `_Walker` (C:570-620): the first
  `resident` blocks are kept, the rest are rebuilt from the fitted models when visited and the
  accepted steps replayed one by one in order (the same operations as the resident path, so
  replayed and resident blocks are bitwise equal; tilts are not merged, `design-walk.md` 2.1's
  composition holds only to 1.2e-15). `resident` comes from the guard's budget (B6).
  - Node cross-row terms (`design-walk.md` 2.6, exploration 3.2): `scheduled_visits` needs two
    `(M,)` bool vectors ORed over all rows before any block's `dV` clip, so node construction
    takes one sweep for them (blocked; only the at-risk and factual reach per block) and then
    builds blocks; `floor_cells` and the bounded flags are integer sums over blocks.
  - `soft_outcome` (T:406) and `start`/`parts` are `(c, ...)` without M and are committed per
    block in block order (C2's `for_blocks`), so blocks run on `n_jobs` threads with results
    independent of `n_jobs`.
- **B3. Score by prefix sums** (`design-walk.md` 2.4, outline step 1): `node_scores` reads per-row
  `lo`, `hi`, the exit's grid position and cause, and the visit term, instead of the `(c, M)`
  `at_risk` and `events` arrays, which are no longer built. The NaN rule is kept: a row with any
  non-finite cell in its integrand, `values` or exits gets a NaN part, so the trial rejection
  (T:643) is unchanged. Precision: the compensator is a forward cumulative sum within the row's
  window started at `lo` (not a difference of two prefix sums over the full grid), so no
  cancellation is introduced.
- **B4. Row windows** (`design-walk.md` 6.1): blocks hold rows sorted by `lo` and are sliced to
  `[min lo, tau]`; cells before a row's entry are exactly zero in exits, weight, direction and
  tilt, so the slice is exact (0 x finite = 0; 0 x e^0 = 0). Rows are sorted once per node; the
  permutation is undone when `parts`, `start` and `soft` are committed.
- **B5. `_prefix` blocked** (L:1097-1128): the `(R, M)` temporaries over row blocks, each reducing
  to `(R_blk,)`; the per-unit running product stays as is (exploration 3.1).
- **B6. Guard** (`M:747`): rebuilt from the streamed working set: per thread, one block of each
  node array (B2), B1's block, `_prefix`'s block, the walk's block temporaries (today's
  `working`); plus resident blocks; plus the `(n, P)`, `(c, P)`, `(c, B, J)` arrays and the
  models. The guard admits the fit when the streamed minimum fits and sets `resident` to the
  blocks that fit in what remains (C2's rule). Counted now: B7's releases make the old
  uncounted retention go away rather than adding terms for it.
- **B7. Retention** (exploration 2.4a): `run` drops the initial pass's node states after the
  covariance (keeping `start`, `parts`, `curve0` only); `_PassResult` drops each node's final
  `state` after `soft_outcome`; a regime's objects are released before the next regime's
  `bases` are built.
- **B8. Docs**: `docs/technical-reference/continuous-time-longitudinal.md` gains a cost section
  (cells about 1.65 n M per regime; M is the number of distinct event, visit and horizon times;
  day-resolution times bound M; the measured per-cell rate), the user guide one sentence and a
  link; `n_jobs` text names the walk's blocks.

Not changed: the nuisance stage (`_fit_cap`, about 1% of time, exploration 4.1), the estimator,
grids, learners, seeds, folds.

### 11.3 Theory

- B1 linear path: for a standardised logistic model, `expit(((x - mu) / s) . w + b) =
  expit(x . (w / s) + (b - mu . w / s))`; one-hot bins and `u` are columns of the same design, so
  the logit separates as `a_i + g_m + e_b` exactly in real arithmetic.
- B2 replay, B4 windows: rows are independent given `v` and the step (exploration 3.1); a block's
  state after T accepted steps is a function of its base rows and the accepted list; zero cells
  stay zero under the tilt.
- B3: the expansion in `design-walk.md` 2.4, checked on every node of a continuous-covariate fit
  (parts within 6.4e-15, same steps and halvings).

### 11.4 Tests

1. B1: generic blocked path bitwise equal to the current `_continuation_input` on CT-law nodes
   (in sample and cross-fit stitched models, a user `continuation_learner`); linear path within
   1e-13 relative of the generic path per cell, for both `_SoftLogistic` members, float and zero
   members, J = 2 (the `taken` chain); mutation: drop the scaler's mean from the folded intercept
   must fail.
2. B2: streamed fits with `resident` = all, half, none: psi, SE, influence curves, steps and
   halvings bitwise equal across the three and across `n_jobs` 1 and 4; `replayed` counts nonzero
   when not all blocks are kept (a witness that the replay ran); mutation: replay skipping the
   last accepted step must fail. `scheduled_visits` fixture with one scheduled and one
   unscheduled time split across blocks (mutation: OR within a block only must fail).
3. B3: parts against the current `node_scores` at 1e-13 relative on captured nodes (with and
   without continuous covariates, delayed entry, a visit exit); same steps and halvings on the
   `test_continuous_longitudinal` fits; the mutation controls of `design-walk.md` 9 step 1 (lo+1,
   hi-1, sign of the exit term, visit value omitted, follow ignored), each with its nonzero
   witness; a forced-overflow trial rejected as before.
4. B4: parts, start, direction bitwise or 1e-15 on nodes k >= 1; mutation: slice at lo+1 fails on
   a row with nonzero exits at lo.
5. B5: `_prefix` bitwise equal for block sizes 1, 7 and all rows.
6. B6: measured traced peak within the existing 1.5x bound at n 300 (p 2 and 50) resident and
   streamed; a streamed fit at a size the old guard refused (n 2,000, p 50) admitted under a 4 GiB
   budget and its peak under the bound; the block-slope test of PR A's kind (peak grows with
   block size at the counted number of blocks; mutation: keep one more block alive fails).
7. B7: a weakref test that the initial pass's states are gone during the targeted pass.

### 11.5 Studies and acceptance

- Equivalence check, plan 5.1's binary rule, on the continuous-time longitudinal studies
  (`continuous_time_longitudinal` and any other study that fits `ContinuousLongitudinalTMLE`;
  the list is fixed in the runner brief before the run): base PR A's merge commit vs PR B. A
  study the rule names is regenerated in PR B. Design review of the check before it runs.
- Performance acceptance (not a scientific study; same harness as 5.2):

| cell | setting | acceptance |
| --- | --- | --- |
| L1 | n 2,000, p 20, CT law | wall time at most 0.8 x base (B1, B3, B4); results within 11.5's rule |
| L2 | n 4,000, p 50, CT law | admitted and completed under a 13 GiB budget (base: refused at 62 GiB predicted) |
| L3 | n 20,000, p 50, CT law with times rounded to a 0.01 grid (M bounded) | completes within 2 h on 4 vCPU, peak at most the guard's prediction |
| L4 | guard vs measured peak, resident and streamed, n 300 and 2,000 | prediction at least the peak and at most 1.5x |

### 11.6 Order

B7, B5, B1 (generic, then linear), B3, B4, B2 with B6, B8; one PR after PR A merges (PR B
builds on main). Each step keeps the targeted tests green; the equivalence runner starts when B2
lands; L1-L4 run on the PR B head.
