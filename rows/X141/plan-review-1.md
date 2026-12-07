# X141 plan rev 1, review 1

Verdict: **amend then implement**

- Plans commit read: `c6b37b3` ("X141 plan rev 1"), the branch head `64f8a21` (whose `plan.md` matches it).
  The step prompt names `9dd8256c`, but that commit only claims the row and holds no `plan.md`.
- Code read at cleverly-tmle `bcf54f01`, taken with `git show bcf54f01:<path>`. **The working tree
  is not clean.** During this review `src/cleverly/estimators/atmle.py` gained about 100
  uncommitted lines (`lars_path_gram`, `thread_limit(1)`, `_gradient`, `_lars_starts`). So
  implementation has started before this review's verdict. No finding below reads those lines.
- Counts: blocker 2, major 7, minor 10, nit 2.
- Scratch files: `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/review1/`
  (`loadbase.py` imports the `bcf54f01` copies of `atmle.py` and `_working_basis.py` from `base/`).

## Verified plan claims

| claim | verdict |
| --- | --- |
| `_RLoss` at `atmle.py:198-330` builds `x`, `m^2` weights, centers and scales, a QR of the `k` unpenalized columns, `y`, `z`, and the lasso on `z'z/N` | verified |
| `ptp` constant screen at `atmle.py:230` | verified, but it is at line 231 (nit 1) |
| `coefficients` at 276, `kkt` at 285, `_slack` at 336, feature-sign at 372 citing Lee et al. 2007, the objective per crossing at 426 | verified |
| `_MAX_SWEEPS` at 466; `_support_solution` gives up at 540; `risk == risk.min()` at 723; KKT tolerance at 725; first `_nuisances_on` at 2268 | right content, wrong lines: 455, 543-548, 728, 732, 2274 (nit 1) |
| `_select` at 2439, `_unit` at 2523, `plan_trial_effect` at `atmle_result.py:922`, `independent_columns` called at `_working_basis.py:447` and `467`, the test at `test_atmle_engine.py:448` | verified |
| `_with_constant` and `bias_columns` give `[1, A, phi_-0, A phi_-0]`; with controls only the bias dictionary is `phi` on the control rows | verified |
| Moment form of `G`, `b`, `s` and the unpenalized coefficients equals the dense form in exact arithmetic (Frisch-Waugh; a shift by `c0` lies in the span of `m`) | verified |
| "Centering at `c0` keeps the subtraction well conditioned", `k` = 1 or 2 | **false for k = 2** (blocker 1) |
| Same pivots from a pivoted QR of `R` as from one of `A`, in exact arithmetic; the per-arm assembly `[[R0, 0], [R1, R1]]` | verified in exact arithmetic. In floating point the choice inside an exact-duplicate tie differs (major 1) |
| The streamed held-out risk keeps `risk == risk.min()` | **not as designed**: a batched gemm breaks exact ties (blocker 2) |
| `lars_path_gram(b, G, n_samples=1)` has the same objective as `c'Gc/2 - b'c + lambda |c|_1` | verified (scikit-learn 1.9.1 installed) |
| Prototype: LARS 2.3 s, 1,516 knots, every polished point within `_slack` | reproduced. Raw points are at most 9.6e9 times `_slack`, not 1e6; the polish took 0.11 s, not 0.01 s (minor 7) |
| Tibshirani (2013) Lemma 1 (unique fit and l1 norm); Efron et al. (2004) Theorem 1 and the ties of Section 5; Demmel et al. Section 2.1 TSQR | locators match `src/{uniq,lars,tsqr}.txt` |
| `_threads.py` documents the save/restore race with ad hoc `threadpool_limits` | verified |
| `utils.memory.available_memory`, `check_max_memory_bytes` | exist. `check_memory_budget` also exists and is the shared guard (minor 3) |
| `RefusalReason.RESOURCE_LIMIT` "if it exists" | it does not exist; the other guards use `INVALID_DECLARATION` (minor 3) |
| `PlannedFits` has no free-text field | false: `notes: tuple[str, ...]` exists (`_planned_fits.py`) |
| Baselines in C2 (10.5 s; over 28 min; over 30 min; 13 GB at 43 s; 8.7 GB a copy) | match X154-F1 and X154-F2 |
| Adaptive IPTW runs no R-loss lasso; no other estimator calls `select_working_model` or `WorkingDictionary` | verified (`git grep`) |
| X141 has a section in `docs/roadmap.md` to mark | **false**: no X141 entry at `bcf54f01` (major 4) |
| Estimand, influence function and remainder unchanged | verified for k = 1, and for k = 2 once blockers 1 and 2 are fixed |

## Findings

### Blocker 1: global centering does not protect the moment form when k = 2 (`force_arm`)

Section 2.1 centers each penalized column at its global weighted mean `c0`. That makes `S_uk`
vanish only for `k = 1`. With `force_arm=True` the bias problem's unpenalized columns are
`[m, m A]`. For a column `A * f` its Schur complement `S_uu - S_uk S_kk^-1 S_ku` is a within-arm
variance. The arm means of `f~` stay large, so the subtraction loses
`(arm-mean offset / within-arm sd)^2` in relative accuracy. The default `WorkingBasis`
standardizes and is safe. A user transformer with offset columns, which the plan itself names
(`2026 + noise`), combined with `force_arm` is a supported composition, and it gets a wrong `G`.

Evidence: `python k2_center.py <scratch>`. Rows: n = 4000, a column `2026 + 1e-3 N(0,1)`, and
`psi = [1, A, phi, A phi]`. The reference is long double with an exact two-pass residual.

```
k=1: dense (bcf54f01) entrywise rel err: max 6.7e-10 ; moments, global c0: max 1.0e-14
k=2: dense (bcf54f01) entrywise rel err: max 4.0e-10 ; moments, global c0: max 2.8e-04 (diag of A*year)
k=2 with per-arm centering: diag rel err <= 1.3e-15
```

Remediation:

- Center each penalized column on the span of the unpenalized columns. That is the global
  weighted mean for `k = 1`. For `k = 2` it is the per-arm `m^2`-weighted means, which lie in the
  span of `[m, mA]` and so are removed exactly by the projection.
- Apply the same rule in the per-arm bias moment assembly.
- Extend test 3 to `k = 2`, using an `A * (2026 + 1e-3 noise)` column, with a mutation that uses
  global centering and fails.

### Blocker 2: the streamed risk `(rows, q_nz) @ (q_nz, 100)` breaks the `lambda.min` tie convention

The current code computes each penalty's risk with its own `basis_held @ coef` and a sum. So
identical coefficient vectors give bit-identical risks, and the first index wins. In a batched
gemm, output columns with identical inputs can round differently. Identical vectors are common:
at the top of the grid every fold solution is zero in the penalized part, but the intercept is
nonzero and the same at each penalty. The fixture `fold-indicator` holds such a tie at all 100
penalties.

A spurious 1-ulp difference then moves `index` off the largest tied penalty. The full problem is
then solved at a smaller penalty, and in the null-bias case that can add a column. This changes
the selection beyond rounding.

Evidence: random `X`, 100 identical coefficient columns,
`risk = ((r[:,None] - X @ C)**2).sum(0)`. Result: "identical coefficient columns giving unequal
risks: 3 of 200" (inline `python -c` run under `OPENBLAS_NUM_THREADS=1`).

Remediation:

- Compute the risk once per distinct coefficient vector. Deduplicate the columns before the
  product, or use one gemv per penalty with a fixed reduction order. Then identical solutions get
  identical risks across blocks too.
- Add a witness: a fixture whose top penalties tie with a nonzero intercept, plus a mutation
  (batched gemm without deduplication) that test 8's exact penalty-index check catches.
- State this tie rule in section 2.1.

### Major 1: TSQR pivots break exact-duplicate ties differently, so test 7 and C1's rule are mis-specified

For exactly duplicated columns the dense QR and the R-factor QR keep different members of the
tie. Evidence: `python tsqr_ties.py <scratch>` gave "kept sets equal: 272 differ: 28". The
examples have symmetric differences such as `[8, 19]` with equal sizes, so the spans match and
the names differ. The dense code's own choice is also rounding-determined, because the gemm in
`q @ (q.T @ scaled)` rounds per column.

Test 7 ("same kept set" with exact duplicates) will fail, or pass only by luck. C1's "identical
selections" can fail on names with no change to the estimate. A rank-saturated dictionary
(`q_raw > n_sel`) is also decided by the order of the last pivots. The captured X154-F2 effect
basis is 800 x 800 at full rank, so this regime occurs.

Remediation: either drop exact duplicates deterministically before the QR (keep the first,
detected from streamed column hashes or the R columns), or define the contract as "same rank,
same span, same kept set outside exact-duplicate groups". Write test 7 and C1's selection
comparison to match.

### Major 2: the memory acceptance compares the wrong quantities, and the peak model is inconsistent

- C2's "measured peak RSS between 0.8 and 1.5 times the guard's estimate" for "any cell" compares
  whole-process RSS (interpreter, data, learners) with an estimate of the dictionary stage. At
  n = 600, p = 10 the stage is under 1 MB against roughly 200 MB of RSS, so the gate fails for
  the wrong reason.
- The repo's convention (`check_memory_budget`, `utils/memory.py:237`) counts what the stage
  adds above the arrays already held.
- Section 3 says each fold's moments come by subtraction "computed in the same pass". That means
  `K` fold moment matrices are held at once (`K q_b^2`), yet the peak model lists "one fold's
  moments".
- At n = 10,000, p = 100, `q_b` is about 11,100 and one `q_b^2` matrix is about 0.99 GB. Six
  moment matrices, the Gram, the LARS copy, LARS's `L` buffer and the bias R put the
  "peak under 6 GB" cell at risk.

Remediation:

- Measure the stage increment: tracemalloc peak inside selection, or high-water RSS minus RSS at
  a stage marker. Apply the 0.8-1.5 band only where the stage dominates, and record whole-process
  RSS separately, as the review procedure asks.
- Say whether all `K` fold moments are held or the rows are streamed `K + 1` times, and write
  every held buffer into `a`, `b`, `c` and `d` before any run.

### Major 3: test 9 pins end-to-end values from `bcf54f01` at 1e-8 absolute

The values come from learners such as lbfgs logistic regression, which change by more than 1e-8
across the floating numpy, scipy and scikit-learn versions CI runs. CLAUDE.md requires tests to
tolerate rounding from library versions.

Remediation: compute the reference live in the test. Run the dense `bcf54f01` selection
(test 8's written-out reference) on the same nuisances, for example through
`monkeypatch.setattr(atmle, "select_working_model", reference)` as
`test_a_public_fit_is_unchanged_when_the_reference_selects` already does. Compare at 1e-8.

### Major 4: the docs list is incomplete

Missing from section 7:

- `docs/user-guide/run-time-and-memory.md` ("Two kinds of fit check their memory", plus the
  table of guarded fits).
- `docs/user-guide/settings.md:158` (which fits read `max_memory_bytes`).
- `docs/technical-reference/scope-and-refusals.md` (the new refusal).
- The `memory_budget_refusal` condition text (`methods.py:1445`), which lists the guarded fits
  in every other engine's refusal.
- The evidence table in `docs/technical-reference/adaptive-tmle.md` (around line 577), which
  needs a row for `tests/unit/test_atmle_streamed.py`, and that page's solver paragraph at
  131-140.

`docs/roadmap.md` has no X141 section to edit. Remediation: add these pages and drop the roadmap
claim, or name where the delivery is recorded instead.

### Major 5: C1 on the first 200 replications does not earn "study moved: none" for the committed artifacts

- `adaptive_tmle_trial` has 2,800 replicates over 17 scenarios. `adaptive_tmle_selective` has
  2,400 (manifests).
- Zero mismatches in 200 per cell bound the mismatch rate only below about 3/200 per cell
  (rule of three). A rounding-driven selection flip in the unseen replicates would leave
  committed artifacts that the new code no longer reproduces.
- The acceptance also mixes two outcomes: "investigated" and "regenerate on a tie flip".

Remediation: run C1 on all replications (cost from the run logs: about 110 and 370 CPU-hours
per side), or state the bound explicitly. In the bound version, write down beforehand the
verdict statistics (coverage, bias, failure bound) and show that the upper mismatch rate times
the largest per-replicate change cannot move any gated verdict. Fix one rule beforehand: any
mismatch means the study is regenerated.

### Major 6: the C2 ladder misses the review procedure's n dimension

The procedure asks for 100k, 300k and 1M subjects where safe, plus a small control, and a pilot
to set repetitions. Streamed at p = 20 (`q_b` about 620), 300k and 1M rows are safe, and they
exercise the n-linear passes, the streamed risk and the KKT. The plan has no cell above 100k and
no pilot.

Remediation: add p = 20 cells at 100k, 300k and 1M with thresholds declared now, and a noise
pilot before the paired n = 600 runs. The 1M x 500 refusal stays.

### Major 7: the 1k x 20 threshold conflicts with the plan's own prototype, and no fallback covers a C2 miss

A `form="cv"` fit runs 5 selections, each with 2 models and `K + 1 = 6` LARS paths: 60 paths.
At the prototype's 2.3 s per effect path (reproduced: "lars 2.34 s knots 1516"), that is about
138 s before the wider bias paths, against "under 2 min", which is X154-F2's bar. The rollback
covers only C1.

Remediation: before running, predict the cell from per-path timings of both models. Say what
happens if the cell misses, for example LARS only where feature-sign stalls, or a warm start from
the previous penalty first and LARS second. Keep F2 open until the cell passes.

### Minor findings

1. **Test 1 tolerance.** "1e-12 relative" must be norm-relative. Evidence: `python tol1.py`
   gave "max entrywise rel diff 2.5e-11; max norm-rel diff 1.8e-15" on random problems.
   Entrywise, a correct implementation fails the test.
2. **Guard widths.** The all-row basis fit is not an upper bound on the per-selection widths. A
   covariate with exactly `CONTINUOUS_LEVELS` = 9 values on all rows can have 8 on the selection
   rows, giving 7 indicators instead of 6 columns; knots also go through `np.unique`. The
   selection rows (`assignment != v`) are known before any learner. Remediation:
   - Fit the basis on each selection's rows in the guard and pass the fitted basis on to
     `_select`, so nothing is fitted twice.
   - Use the pre-screen widths, the same in `plan_trial_effect` so that
     `planned_fits().peak_bytes` equals the guard's figure.
   - Size the frozen `working_models` path from its dictionaries.
   - Say how the budget reaches `_fit_kept` and `fit_adaptive_tmle`.
3. **Refusal shape.** Use `check_memory_budget` (`MethodConfigurationError`,
   `INVALID_DECLARATION`, "above the arrays already held", a `factor`), and append the computed
   `interactions=False` alternative, instead of a new code or new wording.
4. **LARS details.**
   - `lars_path_gram`'s default `max_iter=500`; the prototype needed 1,516 knots.
   - Grid points beyond an early-stopped path need a start (the previous solution).
   - A fold's `alpha_max` below `grid[0]` means zero coefficients.
   - `copy_Gram` and the `max_features^2` `L` buffer go into the peak model.
   - The fallback of 100,000 pure-Python coordinate-descent sweeps at q of 11k is effectively a
     hang; state the cap.
5. **Test design.**
   - Test 10's mutation needs a fixture where the `q_b^2` term dominates the tracemalloc peak.
   - Test 3 must fix the noise scale so that the no-centering mutation fails: at sd 1 the loss
     is about 4e-10, which is near the 1e-10 bar.
   - Test 5's q > n comparison against "the current solver" cannot run, because the current
     solver does not finish. Use an independent reference.
   - Test 5's 1e-8 coefficient tolerance needs well-conditioned fixtures.
6. **Behaviour the moment form must keep.**
   - The `ValueError` for collinear unpenalized columns, which must be checked from `S_kk`
     (exact zeros for binary `A`).
   - The grid ratio rule, which reads the problem's row count and full width (`n >= p`), not
     `N`.
   - The `lambda = 0` `lstsq` branch, which gives zero because `b = 0` there.
7. **Prototype figures.** Raw interpolated points reach 9.6e9 times `_slack`, not 1e6, and the
   polish takes 0.11 s (`lars_try_base.py` output: "ratio to slack ... 9617052472.69",
   "polish fs 0.11"). Correct section 2.2.
8. **Fold subtraction.** `S_all - S_held` cancels for a column whose mass sits in the held fold.
   Add a witness (mass ratio 1e6). Alternatively, form training moments as the sum of the other
   folds' moments when the `K q^2` memory is held anyway (see major 2).
9. **Tests to name.** Name the tests whose contracts end:
   - in `test_atmle_selection_equivalence.py`: `xu` copied once, slices counted, no column copy
     while the folds run, bit for bit;
   - the refusal-table entries `test_atmle_refusals.py:381` and `test_method_engine_options.py`.
   Section 6's "KINDS" is not where those tables live.
10. **X154-F2 work statement.** X154-F2 asks that the solver work be stated before the fit. Put
    the widths, the lasso problem count (selections x 2 x (K + 1) x 100 penalties) and the peak
    in `PlannedFits.notes` and `peak_bytes`.

### Nits

1. Line offsets of 5-7 lines in several citations (table above).
2. The step context names `9dd8256c` as the plan commit; the plan is in `c6b37b3`.

## Checks with no finding

- Theory for the unpenalized coefficients and the scale formula (k = 1).
- The constant-column screen as per-fold min and max (min and max decompose over a partition).
- The KKT check on original columns.
- Thread limiting through `thread_limit`.
- Plots and assessment operations: they read only the fit's selections and estimates.
- No analysis choice traded for time.

## Open questions

1. **Default dictionary at wide p.** Agree: no default change in this row. The `p^4` memory and
   `n p^4` time claims follow from `q_b ~ p^2`.
2. **Where the solver work is stated.** Use `peak_bytes` plus the existing `notes` field (minor
   10).
3. **Block size.** 32 MiB is fine. The registered studies (n = 4000, p up to 3) fit in one
   block.

## Guard placement

- The refusal can fire before any learner. The selection rows and the basis are available
  before `_nuisances_on` (`atmle.py:2274`), and `plan_trial_effect` has `checked.split`.
- Fitting the basis per selection is cheap: `WorkingBasis.fit` is O(n p log n).
- Running the TSQR screen before the guard is not cheap and would defeat the guard, so use
  pre-screen widths as the upper bound (minor 2).

## Remediation (plan rev 2)

| finding | adopted / rejected | section changed | note |
| --- | --- | --- | --- |
| B1 | adopted | 2.1, test 2 | each problem centers on the span of its own unpenalized columns: own weighted means for k = 1, per-arm means for k = 2; scale from per-arm moments by the parallel-axis sum |
| B2 | adopted | 2.1, test 4 | risk per distinct coefficient vector, one matrix-vector product per block in fixed order; tie fixture with a batched-product mutation |
| M1 | adopted | 1, 2.3, tests 7-8, C1 | exact duplicates dropped first (digest plus exact confirm), first member kept; contract: same rank, span and kept set outside duplicate groups |
| M2 | adopted | 2.1, 3, C2 | fold moments are no longer subtracted: each problem streams its own rows (one problem's buffers held at a time, which also removes minor 8); peak model lists every buffer; memory acceptance on the stage increment, band only where the stage dominates |
| M3 | adopted | test 9 | live dense reference through monkeypatch, nothing pinned |
| M4 | adopted | 7 | pages added; roadmap claim dropped (no X141 section) |
| M5 | adopted, full form | 5 C1 | C1 is a full regeneration run of both studies with an in-process dense-reference check of every selection; any mismatch regenerates the study from that run |
| M6 | adopted | 5 C2 | p = 20 cells at 100k, 300k, 1M with thresholds; noise pilot |
| M7 | adopted | 2.2, 5 | lazy LARS (only after feature-sign stalls), Cholesky solves; the 1k x 20 bar is X154-F2's 2-minute overhead bar; miss path declared; F2 stays open until it passes |
| minor 1 | adopted | 4 | norm-relative tolerances |
| minor 2 | adopted | 1, 3, test 10 | basis fitted per selection in the guard and passed on; pre-screen widths; frozen models sized from their dictionaries; budget keyword path stated |
| minor 3 | adopted | 1 | `check_memory_budget` with an appended alternative |
| minor 4 | adopted | 2.2, 3 | `max_iter`, starts past an early stop, zero above `alpha_max`, LARS buffers in the peak model, fallback sweep cap |
| minor 5 | adopted | tests 2, 5, 10 | dominant-term fixture, fixed noise scale, independent q > n reference, conditioning bound |
| minor 6 | adopted | 2.1 | collinear-unpenalized error from `S_kk`, grid ratio from row and column counts, `lambda = 0` branch |
| minor 7 | adopted | 2.2 | prototype figures corrected (raw points to 9.6e9 x slack), and branch measurements added |
| minor 8 | moot | 2.1 | no fold subtraction any more |
| minor 9 | adopted | tests 8, shared tests | removed and changed tests named |
| minor 10 | adopted | 1, 3 | widths, lasso work and peak in `notes` and `peak_bytes` |
| nits | adopted | | line citations corrected |
