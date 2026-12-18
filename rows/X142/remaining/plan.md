# X142 remaining scope: comparison plan (rev 3.1, 2026-12-18)

Owner: X142's thread. Baseline: cleverly-tmle main f1be1d38. Assessment: `assessment.md` (same
folder). The plan follows the scaling review procedure
(`external-review/scaling-assessment-2026-11-14/review-procedure.md`). Parts F, G and H are
exact except G1, which changes the local tests' points (its own PR). Part I waits on Eric's card
(2026-12-18, table-free logistic hazard learner) and is only outlined here. Each part is its own
cleverly-tmle PR, merged in the order F, G2, G1, H (I last). The parts touch different files.
Plan review 1 (Opus, NOT READY, 11 findings) is answered in rev 2, and review 2 (NOT READY, two
majors and four minors in the plan text) in rev 3. Review 3 (READY) left three nits, taken in
rev 3.1. Review 1's probes are in
`review-1-probes/`.

Common to every part:
- Mode: stated per part (equivalent, changed analysis, or guard-only).
- Timing: a 3-run pilot per kernel cell fixes the noise before the acceptance runs; acceptance
  is 5 paired runs in alternating order, with all 5 ratios, the median, minimum and maximum
  reported. A small-data control at 10k x 20 must not be slower than 1.1x or 50 ms, whichever
  is larger.
- Rollback: each PR is one revert; no data format, saved artifact or public signature changes.
- n ladder: the kernel cells run at 20k, 100k and 300k where memory allows; 1M x 100 where the
  baseline fits in 15 GB, recorded as source-bound otherwise.

Machine for every measurement: the cloud container (4 cores, 15 GB), `OMP_NUM_THREADS` as stated
per cell, and no other CPU work while timing. Memory is read as process RSS (the X145 harness)
for whole fits, and as tracemalloc peak for the kernel probes (`probe1.py`). Fixed before runs:
the fixtures, the cells, the tolerances and the thresholds below.

## Part F: `DoseSecondOrder` feature buffer

**Entry point.** The classifier ratio route of a point or longitudinal modified-treatment-policy
fit with a continuous dose. `ratio_library` adds `DoseSecondOrder` at C = 1 and C = 100 to the
default library (`learners/library.py:116-240`). Users also call it directly.

Mode: equivalent (bit-identical).

**Bottleneck.** The peak is 9.0 designs of the input, measured at 20k x 50 and at 20k x 100. It
is three copies of the `3p + 2`-column features:
- the `np.hstack` output (F-ordered; C-ordered only for a dose-only design);
- the scaler's copy;
- `LogisticRegression`'s C-order copy of the scaled F-ordered features.

**Change.**
- `_features` writes every part into one preallocated buffer. Its memory order is the layout
  `np.hstack` gives for the same parts built on the first `min(n, 2)` rows (a two-row probe),
  not a hand-coded rule. Review 2 found C-order for p = 2 with one covariate, for designs whose
  `h` columns are all owned, and for an x whose only columns are doses; F-order otherwise. Each part uses the same
  elementwise expression as today (`(a_j ** 2) * h`, never `a_j * (a_j * h)`).
- The scaler step uses `StandardScaler(copy=False)`. `model_` therefore standardizes in place any
  array passed to `model_.transform` or `model_.predict_proba`. No library caller uses `model_`
  directly (review 1 checked), and the docstring says so. The scaler takes no sample weight, so
  weights do not interact with the change.
- `fit` and `predict_proba` keep their signatures, and `model_` stays the same `Pipeline`.

**What stays expensive.** The features themselves (3 designs), plus either the scaler-fit
temporary or the solver's C-order copy (3 designs). Going lower needs a scaler that is not
bit-identical, which would be a separate comparison.

**Analysis preserved.** The arithmetic is the same: the same columns, the same order, the same
mean and scale, the same solver input. Expected result: bit-identical. Tolerance: coefficients
and `predict_proba` equal under `np.array_equal`. If any cell differs, the PR states where the
differences are and bounds them at rtol 1e-12.

**Witnesses.**
- An oracle: the old `np.hstack` builder, kept in the test. The new features must equal it
  exactly, with the same contiguity.
- Inputs: C-ordered, F-ordered and DataFrame; a dose-only design; p = 2 with one dose and one
  covariate; every `h` column owned; a dose-only x with two doses and no other columns; the dose
  as the last column; n = 1; one dose and two doses
  (the `a_j a_k` products); atom columns present and absent (the `owned` exclusion); sample
  weights given and not given.
- Coefficients and `predict_proba` must be `np.array_equal` to the baseline (review 1 measured
  equality with an F-order buffer at 20k x 100, weighted, with one dose and with two).
- One classifier-ratio MTP fit at 5k x 20 through the public route. Its estimates and its
  Super Learner weights must match the baseline exactly.

**Cells and thresholds.**
- The kernel at 20k x 100, 100k x 100 and 300k x 100: peak at most 6.5 designs (from 9.0;
  review 1 measured 6.37). Fit time no worse than 1.1x as the median paired ratio.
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

**Bottlenecks** (review 1 measured them):
- The peak at 20k x 50 (14.1 designs) and at 40k x 100 (9.2) is `projection()`'s blocked QR: the
  8192-row block and `np.linalg.qr`'s copies on top of the preallocated `Q`. That is fixed-size
  and shrinks relative to the design as n grows: 6.2 designs at 100k x 100.
- From about 100k rows the peak is `Q` (`n x c`, `c = 4p + 1` on the spline basis, 4.2 designs)
  plus `default_points`' full thin SVD of a standardized copy of `x` (4.0 more), so 8.25 designs
  at 100k x 100.
- Time: setup (QR, spline transform, one SVD) and then, per null draw, `Q' 1{u < alpha}` and the
  fitted values `Q z`, two passes over `Q`.

**G2 (mode: equivalent to rounding).** The global statistic without the fitted values.
- The projection's columns are orthonormal: `Q_full` is the blocks' `q`, times the merge weights,
  times `u_keep`. Review 1 measured `||Q_full' Q_full - I||` at about 2e-15 for a single block,
  for several blocks and for a rank-deficient basis, and confirmed that `coefficients()` returns
  `Q_full' E`.
- At build time, compute `w = Q_full' 1` and `r = ||1 - Q_full w||^2`. Compute `r` directly, not
  as `n - ||w||^2`.
- Per draw, `S_k = ||z_k - alpha_k w||^2 + alpha_k^2 r`. This avoids the cancellation of the
  expanded form, whose relative error review 1 measured at 2e-8 at 300k. This form measured
  2e-13 to 1.2e-11.
- The `Q z` pass leaves every draw (0.67 of 1.18 s in the 19-draw profile at 100k x 100).
- The local solve still takes `z`. RNG consumption is unchanged: one `rng.random(n)` a draw and
  one tie-break draw.

**G1 (mode: changes the local tests' points; its own PR after G2).** The default points come from
the first principal component of the standardized columns' `p x p` Gram, accumulated over row
blocks (`numpy.linalg.eigh`). The scores are then computed block by block, with no standardized
copy and no `n x p` `U`.
- Sign rule: the loading largest in absolute value is positive. Loadings within
  `1e-9 * max|loading|` of the largest count as tied, and the earliest such column decides.
- Point rule: for each quantile, the rows whose distance to it is within `1e-9 * max|score|` of
  the smallest distance are tied, and the lowest row index wins.
- Docs: the `default_points` docstring states both rules. G1's docs-impact list includes it and
  `learner-assessment-dose.md:278-284`, whose registered local values may move.
- Why it changes results: on 35 of 160 review fixtures the baseline's SVD selected a different
  row set from any eigh computation. The median of an even n is a midpoint, so the nearest row is
  decided by rounding, and the SVD's sign swaps the 10th and 90th points. The local p-values are
  public and registered: `learners()` writes `local_pvalue_{1,2,3}`
  (`_learner_assessment.py:2326`), and the study `learner_assessment_dose_supplement` registers
  them (`docs/technical-reference/method-evidence/learner-assessment-dose.md:278-284`).
- That study replays on G1's branch. If a registered local number moves, the study regenerates
  in G1's PR under the usual study rules (design review, a runner).
- Alternatives considered: `scipy.linalg.eigh(subset_by_index=[p-1, p-1])` (the same result,
  used if faster); randomized SVD (not deterministic enough for a registered point); an SVD of a
  blocked QR's `R` (it saves `U` but keeps the same sign ambiguity, so it changes results just
  the same and costs a QR more).

**What stays expensive.** `Q` (4 designs on the spline basis), the `n c^2` QR and the `n c` work
per draw.

**Witnesses.**
- G2:
  - Observed and null statistics, and the global and local p-values, equal the baseline at
    rtol 1e-10. This covers 20 seeded fixtures (n in {50, 2,000, 20,000}, p in {1, 3, 30},
    19 draws), all three basis kinds, the sequential stop on and off, and a rank-deficient basis.
    The baseline statistic is kept as a frozen function in the test, as
    `tests/unit/test_density_projection.py` keeps the old `coverage_test`.
  - The n = 300,000 fixtures run in the comparison evidence (a diagnostic), not in the fast
    suite.
  - A user basis with no intercept (`r` nonzero, about 3e4 in review 1's probe). Dropping the
    `alpha^2 r` term must fail; so must dropping `alpha w`.
  - Replay of the two study modules that call `coverage_test`
    (`tests/studies/_learner_assessment_dose_cells.py`, `_learner_assessment_longitudinal_cells.py`)
    and of `learner_assessment_dose_supplement` on their smallest committed cells, main against
    the head: global and local p-values at rtol 1e-10, with identical decisions.
- G1:
  - An oracle in the test applies the sign and point rules by brute force (full SVD, sign fixed,
    nearest rows), with the same tolerances. The new points must equal it as rows.
  - Fixtures: an exact-midpoint median (even n with a tie); p = 1; a duplicated column; constant
    columns.
  - Equal top eigenvalues (an arbitrary PC) are checked separately: the points must be three rows
    of `x`, deterministic across two runs. Those fixtures are excluded from the score witness.
  - Otherwise the scores agree with the full SVD's up to one sign at rtol 1e-10.

**Cells and thresholds.**
- Kernel cells, 199 draws: 20k x 50 and 40k x 100 (no regression: peak at or under baseline);
  100k x 100 and 300k x 100 (peak at most 6.5 designs after G1, from 8.25); 1M x 100 if the
  baseline fits (about 6.4 GB by review 1's estimate), else recorded source-bound.
- Time per draw at least 1.6x faster at 100k x 100 (G2), as the median paired ratio. No cell
  slower than 1.1x.
- Public cell: `result.diagnostics.learners()` density checks on a continuous-dose point fit at
  100k x 100 (L0). Peak above the fit at or under the baseline, and wall time no slower.
- Extrapolation to 1M x 500 by `n c^2` and `n c` scaling, recorded and not run.

**Affected studies.**
- G2: none if the replay holds. A registered number that moves reopens the plan.
- G1: `learner_assessment_dose_supplement` (its local p-values), as above.

## Part H: longitudinal memory guard p x B term

Mode: guard-only. It changes refusal and preview decisions, and no estimate.

**Entry point.** `longitudinal/_memory_guard.py`, families `ltmle_continuous`,
`sdr_continuous` and their `_index` variants. The `_classifier` variants have no table and stay
as they are.

**Bottleneck.** No term in width x bins. The fitted box (`FITTED`) has width 4 to 17. The learner
allowances' ranges are `LEARNER_RANGE` width 5 to 43 (the default library) and `GLM_RANGE` 5 to
17. A wide fit reads as an extrapolation, and the density's own refusal stops a table that would
not fit.

**Change.** This follows the `separable/` pattern of X137 part 3
(`tests/diagnostics/x106_j2d_memory/generate.py:161-185`).
- Rerun these families' part D cells (plans `rows/X106/D/evidence/2026-11-25-j2d-recal/`
  `grid.py`, `fit.py`) on current main, adding width cells at 30, 60 and 100 with B in
  {20, 40, 93}, T = 2, n = 20k.
- Add width 60, B = 40 at T = 4, paired with the same cell at T = 2. The term is `TpB` if the
  T = 4 cell's width-driven rise is more than 1.5x the T = 2 cell's, else `pB`. The rise is the
  peak at width 60 less the peak at width 17 at the same T and B, so a width-17, B = 40, T = 4
  cell runs too. This rule is fixed before the refit.
- Keep the records in a new subdirectory, read by `generate.constants()` the way `separable/` is,
  with these families added to `RETRACED`.
- Rerun `extbox.py` in the plans repository over every family's records, and copy its output in
  (`extbox.out` is a byte-for-byte copy). That regenerates `FITTED` and `EXTENSIONS`; the
  time-to-event censoring correction in `generate.py`'s docstring is kept.
- Regenerate the "Memory" tables of `docs/technical-reference/longitudinal-tmle.md` and its
  accuracy phrases. The new `RETRACED` families leave `accuracy_readings` from `part_d/fit.out`.
- Add default-library and GLM allowance cells at widths 60 and 100. They run at n within the
  current ranges (default library 500 to 10,000; GLM 2,000 to 20,000), with B in {40, 93}. They
  are measured by RSS rise as well as traced peak. The default-library cells must also meet
  `LEARNER_RESIDENT_FLOOR`; the GLM cells meet `GLM_FACTOR` only. Refit them with
  `generate.allowance_fit` and `glm_allowance_fit`, and move `LEARNER_RANGE` and `GLM_RANGE`
  width to 100 only if the refit holds its factor.
- Memory safety: the largest cell's node table is about 2.9 GB (20k x 93 bins x 193 columns).
  Every cell is recorded as completed, refused or guarded.

**Witnesses.**
- Every calibration cell is predicted at or above its measured peak and at most `FACTOR` times it
  (`LEARNER_FACTOR` and `GLM_FACTOR` for the allowances).
- The existing part D cells keep their bounds.
- Width 101 still reads as outside the range.
- The tests that pin the constants and refusals (`tests/unit/test_longitudinal_memory_guard.py`,
  `..._pooled.py`) are updated by regeneration only, and the PR lists them as shared-test edits.

**Affected studies.** None (the guard decides refusals only; no registered number moves).

## Part I (outline, on Eric's card)

If Eric chooses a table-free learner: a library `PooledHazardLogistic`, fitted by Newton/IRLS
from per-unit sums.
- The Hessian blocks are `X' diag(sum_b w_ib) X`, `X' W` and `diag(sum_i w_ib)`. The score
  needs only `n x K` arrays.
- An optional ridge penalty, matching `LogisticRegression`'s objective.
- `_long_expansion` is skipped when the density's learner is this class.
- Its equivalence witness is `LogisticRegression(penalty=None or l2, C, tol=1e-10)` fitted on
  the explicit table at small n, with coefficients at rtol 1e-6. The penalty spelling follows the
  library's `ALPHA_PENALTY`. The intercept and the bin indicators are not penalized; the plan
  says so if the reference penalizes them.
- The one-hot design is covered first. The index-only design (bin as a numeric column) has a
  different block structure, and whether it is covered is decided in the full plan.
- It gets its own validation study cell (a property study, not an equivalence one), and the
  table guard counts `O(n (p + K))` for it.

The full plan follows the card in a revision of this file.

## Review

An Opus medium plan review of this file, then the implementations. Each part goes through
implementation review before its PR.
