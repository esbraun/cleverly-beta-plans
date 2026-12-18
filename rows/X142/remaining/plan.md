# X142 remaining scope: comparison plan (rev 1, 2026-12-18)

Owner: X142's thread. Baseline: cleverly-tmle main f1be1d38. Assessment: `assessment.md` (same
folder). The plan follows the scaling review procedure
(`external-review/scaling-assessment-2026-11-14/review-procedure.md`). Parts F, G and H are
exact. Part I waits on Eric's card (2026-12-18, table-free logistic hazard learner) and is only
outlined here. Each part is its own cleverly-tmle PR, merged in the order F, G, H (I last). The
parts touch different files.

Machine for every measurement: the cloud container (4 cores, 15 GB), `OMP_NUM_THREADS` as stated
per cell, and no other CPU work while timing. Memory is read as process RSS (the X145 harness)
for whole fits, and as tracemalloc peak for the kernel probes (`probe1.py`). Fixed before runs:
the fixtures, the cells, the tolerances and the thresholds below.

## Part F: `DoseSecondOrder` feature buffer

**Entry point.** The classifier ratio route of a point or longitudinal modified-treatment-policy
fit with a continuous dose. `ratio_library` adds `DoseSecondOrder` at C = 1 and C = 100 to the
default library (`learners/library.py:116-240`). Users also call it directly.

**Bottleneck.** `_features` collects the parts in a list and `np.hstack`s them (the
`3p + 2`-column features held twice), then the pipeline's `StandardScaler` (copy=True) makes a
third copy. Measured peak 9.0 designs of the input, at 20k x 50 and at 20k x 100.

**Change.**
- `_features` writes every part into one preallocated `(n, width)` float64 array, in the same
  column order.
- The scaler step uses `StandardScaler(copy=False)`, so it standardizes that array in place. At
  predict time the same applies to the features built for prediction.
- `fit` and `predict_proba` keep their signatures. `model_` stays a `Pipeline` with the same
  steps, so a saved result reads the same.

**What stays expensive.** The solver's own working arrays (lbfgs gradient, the
`X @ coef` products) and the `3p`-wide features themselves: about 3 designs of the input.

**Analysis preserved.** The arithmetic is the same: the same columns, the same order, the same
mean and scale, the same solver input. Expected result: bit-identical. Tolerance: coefficients
and `predict_proba` equal under `np.array_equal`. If any cell differs, the PR states where the
differences are and bounds them at rtol 1e-12.

**Witnesses.**
- Fixtures at 2k x 5, with one dose and with two doses (the `a_j a_k` products); atom columns
  present and absent (the `owned` exclusion); sample weights given and not given.
- A deliberate-mutation check: dropping the `a_j^2 h` block must change the fitted coefficients
  (it proves the witness reads those columns).
- One classifier-ratio MTP fit at 5k x 20 through the public route. Its estimates and its
  Super Learner weights must match the baseline exactly.

**Cells and thresholds.**
- The kernel at 20k x 100 and at 100k x 100 (the stacked rows of a 50k ratio fit): peak at most
  4.5 designs (from 9.0). Fit time must be no worse than 1.1x the baseline, with 5 alternating
  paired runs each, as the median ratio.
- The public route: a point MTP fit on the classifier ratio route at 100k x 100 (L0, two
  `Shift`s, the 9y cell `M-100` of `../9y-measurements/`). Whole-fit peak above the frame must
  be at or under the baseline. Estimates must be identical.

**Affected studies.** None if the results are bit-identical. Otherwise the classifier ratio
studies whose libraries include `DoseSecondOrder` replay at the stated tolerance, and they
regenerate only if a registered number moves.

## Part G: the density coverage test (`learners()` density checks)

**Entry point.** `coverage_test` in `validation/_density_checks.py`, which
`learners()` calls on the density PITs (`_learner_assessment.py:2319`,
`_learner_longitudinal.py:1300`).

**Bottlenecks.**
- (G1) `default_points` standardizes a copy of `x` and takes a full thin SVD of it: `U` is
  `n x p`, so 2 designs or more for the first right singular vector alone.
- (G2) Each null draw forms `1{u < alpha}` (`n x A`, `A = len(ALPHAS)`) and multiplies it
  through `Q` block by block: `O(n c A)` a draw, with 199 draws. `Q` is `n x c`, with
  `c = 4p + 1` for the spline basis: 4 designs.
- Measured peaks: 9.2 designs at 40k x 100 (spline, `c = 401`) and 14.1 at 20k x 50. Time at
  40k x 100 is 3.5 s for 19 draws.

**Change.**
- G1: the first principal component from the `p x p` Gram of the standardized columns,
  accumulated over row blocks of `BLOCK_ROWS` (`np.linalg.eigh`). Its sign is fixed by one rule:
  the loading largest in absolute value is positive. The scores are then computed block by
  block, with no full standardized copy.
  - The sign of LAPACK's SVD is arbitrary today. With a fixed sign, the order of the 10th and
    90th percentile points can swap relative to the baseline on some inputs. That moves only
    the order of the three local tests, not their set, and not the global test.
  - The PR states this, and the replay below checks it.
- G2: the global statistic without the fitted values.
  - The projection's columns are orthonormal: the blocks' `Q` times the merge weights times
    `u_keep`. So the sum over rows of `(fitted - alpha_k)^2` is
    `||z_k||^2 - 2 alpha_k (1' Q_full) z_k + n alpha_k^2`, with `1' Q_full` computed once at build
    time.
  - This drops `block_fitted`, a second pass over `Q`, from every draw. The profile at
    100k x 100 (19 draws) puts it at 0.67 s against 0.51 s for `block_coefficients`.
  - The local solve takes `z` as today.
  - The summation order changes, so statistics agree to rounding (rtol 1e-10), not bit for bit.
  - The RNG consumption is unchanged: one `rng.random(n)` a draw and one tie-break draw.
- `Q` stays in memory. Rebuilding the spline basis per draw costs about 2 s a draw at
  100k x 100 (the profile's `spline_design`), 199 times, so it is not proposed.
- Measured split at 100k x 100 with 19 draws: setup 6 s (QR 3.4, spline transform 2.0, SVD 0.6)
  and 0.06 s a draw. That is about 18 s for the default 199 draws. By `n c^2` and `n c` scaling,
  1M x 500 costs about 14 min of QR and 10 min of draws, and `Q` alone is 16 GB. That is the
  declared spline basis's own cost: after G1 and G2 the test holds `Q` and the input, about 5
  designs.

**What stays expensive.** `Q` (4 designs on the spline basis), the `n c^2` QR and the `n c` work
per draw.

**Witnesses.**
- G1:
  - The selected rows equal the baseline's as a set, on 20 seeded fixtures: n in {50, 2,000,
    20,000}, p in {1, 3, 30}, with ties and with constant columns.
  - Scores agree with the baseline's up to one global sign, at rtol 1e-10.
  - A fixture with a duplicated column and a fixture with p = 1.
- G2:
  - Observed and null statistics, and the global and local p-values, equal the baseline's at
    rtol 1e-12, on the same fixtures, for all three basis kinds (spline, linear, pc), with the
    sequential stop on and off.
  - A deliberate-mutation check: dropping the `n alpha_k^2` term or the cross term must fail.
  - A rank-deficient basis (a duplicated column, so `keep` drops one): the closed form still
    equals the fitted-value sum.
- Replay of the two study modules that call `coverage_test`
  (`tests/studies/_learner_assessment_dose_cells.py` and `_learner_assessment_longitudinal_cells.py`)
  on their smallest committed cells, main against the head: global p-values equal at rtol 1e-10
  and identical rejection decisions.

**Cells and thresholds.**
- Kernel cells: 40k x 100 and 100k x 100 at 199 draws, and 20k x 50.
  - Peak at most 6.5 designs at 40k x 100 (from 9.2) and at most 8 at 20k x 50 (from 14.1).
  - Time per draw at least 1.6x faster at 100k x 100, as the median of 5 paired alternating
    runs.
  - No cell slower than 1.1x.
- Public cell: `result.diagnostics.learners()` density checks on a continuous-dose point fit at
  100k x 100 (L0). Peak above the fit at or under the baseline, and the check's wall time no
  slower.
- Extrapolation: the 1M x 500 cost from `n c` scaling of the 100k cells, recorded and not run.

**Affected studies.** None regenerated if the replay holds. A registered number that moves
reopens the plan with its witness, and the study does not regenerate on this PR.

## Part H: longitudinal memory guard p x B term

**Entry point.** `longitudinal/_memory_guard.py`, families `ltmle_continuous`,
`sdr_continuous` and their `_index` variants.

**Bottleneck.** No `p x B` term. Calibrated width is 4 to 17, so a wide fit is an extrapolation
(labelled as one). The density's own refusal stops a table that would not fit.

**Change.**
- Calibration cells at widths 30, 60 and 100, with B in {20, 40, 93} and T = 2, at n = 20k
  (tracemalloc, the guard's existing method: `generate.glm_allowance_fit`, refit and pinned by
  its test module).
- Add the term `WB` (width x bins) to those families and refit the coefficients.
- Extend the calibrated width bound to 100.

**Witnesses.**
- On every calibration cell, the prediction is at or above the measured peak and at most
  `FACTOR` times it.
- The existing cells keep their bounds.
- Width 101 still reads as outside the range.

**Affected studies.** None (the guard decides refusals only; no registered number moves).

## Part I (outline, on Eric's card)

If Eric chooses a table-free learner: a library `PooledHazardLogistic`, fitted by Newton/IRLS
from per-unit sums.
- The Hessian blocks are `X' diag(sum_b w_ib) X`, `X' W` and `diag(sum_i w_ib)`. The score
  needs only `n x K` arrays.
- An optional ridge penalty, matching `LogisticRegression`'s objective.
- `_long_expansion` is skipped when the density's learner is this class.
- Its equivalence witness is `LogisticRegression(penalty=None or l2, C)` fitted on the explicit
  table, at small n: coefficients at rtol 1e-6, which is the solver tolerance.
- It gets its own validation study cell (a property study, not an equivalence one), and the
  table guard counts `O(n (p + K))` for it.

The full plan follows the card in a revision of this file.

## Review

An Opus medium plan review of this file, then the implementations. Each part goes through
implementation review before its PR.
