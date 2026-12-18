# X142 remaining scope: assessment on cleverly-tmle main f1be1d38 (2026-12-18)

Eric (card 2026-12-18 03:00Z) chose to continue X142 after its audit-fed items (9v, 9y, 9z, 9aa,
9ab, part 3) closed. This file checks each chokepoint of `../scope.md` against current main and
splits exact fixes from analysis choices (scope step 1). Probes: `arith.py`, `probe1.py` here.

## 1. Pooled binned-density hazard table (scope bullet 1; longitudinal.md C6)

Still open. `hazard_design_bytes` on main (`arith.py`):

| n | p | bins | design | GiB |
| --- | --- | --- | --- | --- |
| 100k | 100 | 93 (default) | one-hot | 6.7 |
| 100k | 500 | 93 | one-hot / index | 20.7 / 17.5 |
| 1M | 100 | 200 (default) | one-hot / index | 223.9 / 75.6 |
| 1M | 500 | 200 | one-hot / index | 523.4 / 375.1 |
| 1M | 500 | 20 / 10 | one-hot / index | 40.6 / 20.5 |

No bin count fits a 16 GB machine at 1M x 500, and the default fits nowhere at 1M. The guard
refuses cleanly (X106, part 3, 9z). The table exists because the learner is an arbitrary
classifier on the long records `(x_i, bin)`; no exact change shrinks it for an arbitrary learner.

Exact only for a logistic hazard: the log-likelihood of a logistic regression on the long table
depends on the records through per-unit sums. With `s_i` the record weights of unit `i` (one per
bin up to its own), the Newton step needs `X' diag(sum_b w_ib) X` (n p^2), `X' W` with `W` the
n x K per-unit per-bin weights (n p K), and the bin block (n K). Memory is `O(n (p + K))`: about
5.6 GB at 1M x 500 with K = 200 (the covariates plus one n x K array), no `(p + K)`-wide records.
The fit is the same maximum likelihood as `LogisticRegression` on the table (to solver
tolerance, not bit for bit). It is a library learner for one model, so whether to ship it is a
policy call (nuisance-learner policy, Eric 2026-11-29: ship nuisance code only when an
estimator needs it). Card to Eric 2026-12-18.

Not a fix: lifting the sparse route's int32 limit. `_SPARSE_NNZ_LIMIT` is liblinear's own 32-bit
index (`density.py:1459`); int64 indices would not reach liblinear.

## 2. Longitudinal memory guard, no p x B term (scope bullet 2)

Still open, but safe. `ltmle_continuous` and `sdr_continuous` (`_memory_guard.py:542-600`) have
BB, TB, TBB, FTB and Tp terms and no p x B term; their calibrated width is 4 to 17
(`_memory_guard.py:725-760`). A width-500 fit is reported as outside the calibrated range
("the prediction is an extrapolation"), and the density's own refusal fires before the table is
built. Fix: add the p x B term with calibration cells at widths up to 100 (exact; guard only).

## 3. Per-node `covariates[index]` gathers in dose quadrature (scope bullet 3)

Fixed by 9z Part A (#1193, one gather per fold) and Part E (#1198, covariates once per slot,
read-only chunk). R0 curve overhead 76 s (`../9z-ladder/out/`). Closed.

## 4. Classifier density ratio and `DoseSecondOrder` (scope bullet 4)

The stacked design is built once (9y, #1189). `DoseSecondOrder` still peaks at 9.0 designs of its
input (`probe1.py dso`, 20k x 50 and 20k x 100, tracemalloc): `_features` keeps a list of parts
and `np.hstack`s them (3p + 2 columns, twice), and the pipeline's `StandardScaler` copies again.
At 1M x 500 stacked (1.8M rows) that is about 65 GB. Exact fix: build the features into one
preallocated buffer and standardize in place (expected about 4 designs: the 3p-wide features
plus the solver's working arrays), results equal to rounding.

## 5. `learners()` density coverage test (scope bullet 5)

Partly fixed: the basis and its QR are built in row blocks (`projection`,
`_density_checks.py:484`). Still held: the full `Q` (n x c, c = 4p + 1 for the spline basis,
16 GB at 1M x 500), and `default_points` takes a full SVD of the standardized n x p matrix.
Measured peak 9.2 designs at 40k x 100 and 14.1 at 20k x 50 (`probe1.py cov`). Profile at
100k x 100, 19 draws (`prof.py`): setup 6 s (QR 3.4, spline transform 2.0, SVD 0.6), then
0.06 s a draw, split between `Q' 1{u < alpha}` and the fitted values `Q z`. That is about 18 s
at the default 199 draws. By scaling, 1M x 500 is about 14 min of QR and 10 min of draws, with
`Q` alone 16 GB. Exact fixes: the default points need only the first principal component (a
`p x p` Gram eigenvector), not a full SVD; and the global statistic follows from `z` alone
because the projection's columns are orthonormal, which drops the `Q z` pass from every draw.
`Q` is the declared spline basis's own cost.

## Next

- Card to Eric on item 1 (table-free logistic hazard learner).
- Comparison plan (review procedure: baseline, fixtures, equivalence witnesses, improvement
  threshold, affected studies) for items 2, 4, 5, and item 1 if Eric wants it; then the Opus
  plan review.
