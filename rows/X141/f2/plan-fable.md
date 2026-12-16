# Plan: an exact homotopy path for the working-model lasso (X154-F2 speed, X141 second PR)

Written 2026-12-16 against `cleverly-tmle` `f152f0ce` and plans `rows/X141/plan.md` rev 9.
Rev 2 (same day) folds in plan review 1 (`plan-review-1.md`: 0 blockers, 4 majors, 8 minors);
rev 3 folds in plan review 2 (`plan-review-2.md`: 0 blockers, 3 majors, 6 minors); rev 4 folds
in plan review 3 (`plan-review-3.md`: 0 blockers, 1 major, 3 minors); rev 5 folds in plan
review 4 (`plan-review-4.md`: 0 blockers, 1 major, 2 minors). Plan review 5: implement (0 blockers,
0 majors; its minor and nits are fixed in place).
Nothing in either repository was changed. Prototypes and the 10,000 profile are in this
folder (`homotopy_prototype.py` is `homotopy3.py`; `homotopy2.py`, which ran the whole fits, is
kept beside it); larger captures stayed in scratch. The implementation adds the prototype's
missing non-finite bail and entering-sign check. All times are on the 4-core cloud box with BLAS on
one thread. Two or three jobs ran at once for most measurements, so absolute times are 15-25%
slow; paired figures share the load.

## 1. Summary

- **n = 1,000, p = 20 is fixed by one change.** Replace the LARS starts and the per-penalty
  warm starts with our own LARS-lasso homotopy on the Gram matrix. It keeps one Cholesky
  factor, visits every knot once, and stores only the 100 grid points. Feature-sign search and
  the Newton fallback stay as the certifier of every grid point. Prototype, whole default fit
  under load: **86 s against 357 s** (the same cell took 290 s on a quiet machine on 2026-12-07).
  Estimate, standard error, all ten chosen penalty indices and selected counts are identical.
- **n = 10,000, p = 20 improves three times but still misses 5 minutes.** Prototype, whole
  fit under load: **1,352 s against 4,101 s**, with the same estimate and standard error in
  every printed digit. I found no exact method that reaches 300 s on one core, and section 5
  says why. About 440 s of the 1,352 s are not the lasso: the dictionary screen (about 48 s a
  selection) and the moments (32-39 s a selection).
- **n >= 100,000 is bounded by streamed passes, not the solver.** Each row is streamed
  12 times per working model for the moments alone. Stage B builds all `K + 1` problems of a
  selection from one streamed pass. I did not prototype stage B; its figures are projections,
  and they meet the 300,000 and 1,000,000 bars only with BLAS threads at their default.
- Decisions for Eric are in section 9: the 10,000 bar, and whether fold paths may run in
  parallel.

## 2. Where the time goes (my profiling)

Probe: the C2 harness cell (`routes_x154.py:atmle`, law "point", L0 learners, default method)
with timers on `_RLoss.path`, `_feature_sign`, `_newton`, `_lars_starts`, `_RLoss.__init__`.
`prof.py` in `f2/` no longer reproduces the cell: with today's `WorkingBasis` it gives widths
121 and 239 and a 4 s fit. `whole.txt` also predates today's `_ActiveCholesky.solve`, so its
68 s of `cho_solve` is gone; the split below is the current one.

### n = 1,000, p = 20 (357 s under load; 290 s quiet)

| quantity | value |
| --- | --- |
| kept widths | `phi` 800, `psi` 800: both capped by the rank screen at the 800 selection rows |
| fold problems | 640 rows, 799 penalized columns, Gram rank 639 |
| grid | 100 penalties down to `1e-4 lambda_max` (800 rows >= 800 columns, so not `1e-2`) |
| paths per fit | 60: 50 fold paths of 100 penalties, 10 final paths (nine of 1 penalty, one of 4) |
| chosen index | 0 in nine of ten selections, 3 in one |
| lasso solves | 5,013, taking 50,598 feature-sign steps; 37% take 0 steps; median 6, 90th centile 26 |
| active set | median 606; saturates at 639 (the rank) from about penalty 83 |
| LARS | runs in 50 of 50 fold paths (triggered at penalty 2-6), 57 s; its `q`-step cap ends near penalty 40, so penalties 41-99 are warm-started only, at 10-37 steps each |
| Newton | 80 calls (77 solves hit the 64-step cap), 66 s |
| time | paths 341 s (feature-sign 211, Newton 66, LARS 57); `_RLoss.__init__` 7.1; held-out loss 0.7 |

Three readings:

1. All the time is in the fold paths, and almost all of it is below the chosen penalty. The
   final path is trivial. This is inherent in "argmin over the whole grid" (section 5).
2. A step costs about 3.5 ms at 600 active columns where the arithmetic needs about 0.3 ms.
   The rest is copies: `gram[:, active]` per gradient, a new `(a, a)` array per entering column,
   and `np.eye(a)` with a contiguous copy per `qr_delete`.
3. Nothing repeats across folds or selections in the solver: every fold has its own Gram. The
   repeats are in the moments: the full problem is built twice per model, and each row is in
   `K - 1` fold problems, with two passes each.

### n = 10,000, p = 20 (first selection, 1,057 s under load; the C2 cell took 4,101 s)

| quantity | value |
| --- | --- |
| kept widths | `phi` 1,445, `psi` 2,857; fold rows 6,400, full rank |
| chosen index | effect 5, 8, 5, 6, 8; bias 0 in all five selections |
| bias fold path | 170-190 s each: LARS 51-73 s, feature-sign 97-116 s, Newton 0-21 s; active set reaches 2,855 |
| effect fold path | 12-14 s each, 7 s of it LARS |
| not the solver | `_RLoss.__init__` 32 s; `WorkingDictionary.fit` about 48 s (pivoted QR 36 s, arm factors 11 s, from a profiled selection); held-out loss 4 s |

## 3. Stage A: the homotopy path (meets the 1,000 bar)

### 3.1 Algorithm

Problem: `min c'Gc/2 - b'c + lam |c|_1` down the grid, as now. State at penalty `lam`: the
active list `A` in entry order, signs `s`, coefficients `c_A`, and `r = b - G c` on the inactive
columns. One step (Efron et al. 2004, section 3.1; `sources-solver.md` section 1):

1. Direction `w = G_AA^{-1} s`, and `v = G_IA w` on the inactive columns `I`.
2. Entering time for `j` in `I`: the smaller non-negative of `(lam - r_j) / (1 - v_j)` and
   `(lam + r_j) / (1 + v_j)`; a denominator at or below `1e-14` gives no time.
3. Leaving time for `i` in `A`: `-c_i / w_i` where `c_i w_i < 0` (the lasso modification).
4. Move by the smallest of the entering time, the leaving time and the distance to the next
   grid penalty: `c_A += d w`, `r_I -= d v`, `lam -= d`.
5. A column that enters takes `s_j = sign(r_j)`; after the next direction solve, `sign(w_j)`
   must equal `s_j`; a mismatch is a bail (the penalty is certified by today's route and the
   homotopy restarts from that point). Review 4 showed that "leave at time 0" instead loops
   until the knot cap. A column
   that leaves is set to exactly zero and gets `r = sign * lam`. Entering times are taken over
   non-negative values only (a time below zero is no time; one at zero enters now). There is no
   general re-entry bar: in exact arithmetic a column that just left gets no entering time on the next
   step, and the rounding case (a just-dropped column re-entering at time 0) is caught by the
   `sign(w_j)` check above, which bails and restarts from a certified point. Any other active column with `c_i = 0` and `s_i w_i < 0` leaves at time 0, and
   may not re-enter at the same penalty (a narrow bar on that column only).

The homotopy runs on the partialled problem `_RLoss` builds (the unpenalized columns already
projected out), so it never sees them. When a grid penalty falls within rounding of a knot,
the fixed-support solve at the grid penalty uses the support after the knot's event; the
certifier accepts either side.

At a grid penalty the candidate is the fixed-support solve `c_A = G_AA^{-1}(b_A - lam s)`, with
`r_I` recomputed from it. That is the same formula as feature-sign search's last step, so the
candidate does not depend on sums accumulated over the knots.

**The homotopy only proposes. Acceptance is unchanged.** Each candidate goes through today's
checks: `_optimality <= _slack`, else `_lasso` (feature-sign search, then `_newton`) from the
candidate, then the path's KKT tolerance and the `inexact` count. If `_lasso` moves the point,
the homotopy restarts from the certified point (support, signs, one refactorization). So a
homotopy defect costs time and never the acceptance rule, exactly as a LARS start does today.

The homotopy stops ("bails") for the current segment on any of: an entering pivot at or below
`1e-12 G_jj` (dependent or tied columns; Tibshirani 2013 covers that case and we do not
implement it), a non-finite number, or a knot count above a fixed cap (proposed `8 q + 100` per
path, a count so the hand-over is the same on every machine). The penalty is then solved as
today from the previous solution, and the homotopy restarts from the result when its active
block passes the pivot rule. There is no bail budget: review 2 found that handing a path to
today's warm-start route turned a homotopy success into a refusal on a binary design, where
that route diverges. Binary designs with duplicated columns may rebuild at every grid point
(slower than today in 5 of 126 fuzz selections, by small amounts); that is accepted. A penalty
of 0 and a one-penalty grid keep today's code.

**Pre-existing defect found by reviews 2 and 3 (X141-F1, X141's own, fixed in this PR).** On a
rank-deficient binary fold, feature-sign grows the active set past the rank. Its singular
active-set solve does not raise, it returns `|x|` of order 1e24, and `_lasso` then starts `_newton`
from that point. Started from the previous certified point, Newton certifies every penalty. The
fix: `_lasso` starts Newton from whichever of feature-sign's input and output has the smaller
optimality residual. Review 4 prototyped it: alone it certifies penalties 94-99 (KKT/slack at
most 0.93, `|x|` about 10). A second part (feature-sign rejecting singular steps) is not taken:
it is not needed for the probe, and it moved fold risks by up to 1.1e-9 on near-duplicate
designs that today's code solves. With no bail budget, every bail goes through this route, so it must be sound. The details are
in `rows/X141/findings/X141-F1.md`.

### 3.2 Linear algebra (where the speed comes from)

- **Factor.** Lower `L` with `G_AA = L L'` in entry order, in a square Fortran-ordered buffer
  padded with the identity, allocated once per path at width `q` (review 1 M1: growing it by
  copies made transient peaks), and factored in place on a rebuild. Before a fallback `L` and
  `GI` are released, and they are allocated again after it. BLAS then reads the buffer in place.
  A view `L[:a, :a]` of a larger buffer is copied by f2py on every call, which was 0.49 ms of
  each 0.6 ms solve in my first prototype.
- **Entering:** one `dtrsv` gives the new row; `u = L^{-1} s` gains one entry in `O(a)`, so the
  direction needs only the back solve.
- **Leaving:** delete row `p`, then Givens rotations of column pairs with `blas.drot` on
  contiguous column slices; `u` takes the same rotations.
- **Products with G:** a buffer `GI` holds `G[I, A]`, rows compacted by swap-with-last, columns
  in slots. `GI[:nI, :a] @ w` is a strided BLAS call without a copy (measured). The work per
  knot is `(q - a) a`, not `q a`, which matters most where `a` is near `q`.
- No scikit-learn call. `_lars_starts`, `_LARS_*`, `_STALLED_STEPS`, `lars_columns` (function,
  parameter and guard term) and the `starts` logic of `_RLoss.path` are deleted.
- `_ActiveCholesky`, `_feature_sign`, `_newton`, `_refine` and `_support_solution` are not
  touched, so the certifier is the code C1 already passed.

### 3.3 Measurements (prototype)

The whole fits ran `homotopy2.py`; `homotopy_prototype.py` (`homotopy3.py`) differs only in
the leaving step's bookkeeping. The implementation reruns the 600 and 1,000 cells as C2 pairs.

| case | today | homotopy | knots | bails | polish steps |
| --- | --- | --- | --- | --- | --- |
| one fold path, q = 799, rank 639 | 8.4 s | 1.14-1.27 s | 1,561 | 0 | 0 |
| one effect fold path, q = 1,444 | 12.4 s | 3.5 s | 1,740 | 0 | 0 |
| one bias fold path, q = 2,856 | 170-190 s | 33.6 s (`homotopy3`), 41.9 s (`homotopy2`) | 4,301 | 0 | 0 |
| stalled problem `cd1.pkl`, q = 337, rank 307 | 0.24 s for its one penalty, through Newton | 0.25-0.31 s for the whole 100-penalty path | 842 | 0 | 1 |
| **whole fit n = 1,000, p = 20** | 357 s | **86.0 s** | 74,686 | 0 | 0 |
| whole fit n = 600, p = 10 | 11.3 s | 5.8 s | | 0 | 1 |
| one selection n = 10,000, p = 20 | 1,057 s | 255 s | | 0 | 0-1 |
| **whole fit n = 10,000, p = 20** | 4,101 s (quiet, 2026-12-07) | **1,352 s** (paths 909 s) | | 0 | 5 |
| study-size paths (n 2,000 / 4,000 / 800; q 20 / 60 / 150) | 41 / 75 / 97 ms | 17 / 31 / 58 ms | 22 / 62 / 150 | 0 | 0 |

- Raw candidates, before any polish, meet the optimality slack with room: worst
  `KKT / slack` 0.007 (q = 799), 0.06 (q = 1,444), 0.10 (q = 2,856).
- Equality with today's solutions on the q = 799 path: supports identical at all 100
  penalties; coefficient gap median `1.9e-13` norm-relative; largest `4.1e-8`, at penalty 90,
  where today's point came from Newton on a rank-deficient block. The fits there agree to
  `2.2e-10`.
- Study-size paths agree to `1e-14` or better with equal supports, but only 21-30 of 100
  points are bit-identical. So C1 is needed (section 7).
- Whole fits: estimate and standard error equal in every printed digit (n = 1,000:
  0.1655067426, 0.0332648227; n = 600: 0.1245348311, 0.0469818476; n = 10,000: 0.1563088237,
  0.0095971546, equal to the 2026-12-07 C2 record); chosen indices and selected counts equal
  in all 10 + 10 model selections at 1,000 and 600; `inexact` 0 everywhere.
- Three degenerate fixtures (exact duplicates and a sum column; one-hot levels with hinges;
  200 binary columns on 60 rows with ten duplicated) ran with 0 bails: a duplicate of an active
  column has `v_j = +-1`, so it gets no entering time.
- Remaining cost of the 1,000 fit's 65 s of paths: leaving 24 s, direction 13 s, entering
  10 s, certification 6 s. The leaving cost is the Python loop of rotations, about 5 microseconds
  each.

Expected after stage A on a quiet machine: **n = 1,000: about 70-85 s (bar 120 s).** n = 600:
about 5 s (bar 1.25 x baseline + 2 s). n = 10,000: about 1,100-1,350 s (bar 300 s, missed).

### 3.4 Memory (plan section 3 model)

Per path: Gram `q^2`, `L` `q^2`, `GI` `q^2`, each allocated once at width `q`: `3 q^2`. A
rebuild factors in place, with at most `1.25 q^2` of temporaries (review 2: about `4.25 q^2` in
all). Before a candidate that misses the slack goes to `_lasso`, `L` and `GI` are released;
the fallback then holds the Gram and its own `3 q^2` (`4 q^2`, and 3-3.8 `q^2` in Newton's last
resort), and its `_ActiveCholesky` is released before the homotopy allocates `L` and `GI` again.
Keeping `L` and `GI` through a fallback would reach `6 q^2`, so the release is required and
test 8 checks it.

The lasso phase stays at part 1's `5 q^2` term. Review 2 measured the prototype, which grows
its buffers by copies, at 4.99 `q^2` with no restart and 6.2 `q^2` with 10 restarts at
q = 2,856; the design above removes both causes. Test 8's memory witness (active set at least
90% of `q`, one forced restart, and one fallback) checks the implementation against `5 q^2`
with test 10's tracemalloc instrument.

- The LARS term (`7 q^2` at `min(q, W)`) and `W` go away. `_lasso_bytes` loses `starting`;
  `searching` stays at `5 q^2` until measured lower. The prediction can only fall.
- Test 10's tightness bound (`prediction <= 1.5 x measured`) is rerun. Review 3 checked that the
  dictionary phase sets its fixture's prediction (by about 2 MiB); the test asserts that, and
  the lasso term is checked by test 8's witness.
- The path array of scikit-learn LARS, the reason for plan review 5's cap, no longer exists.

## 4. Stage B: one streamed pass per selection problem (for n >= 100,000; not prototyped)

Today `select_working_model` builds the full problem twice and each fold problem once, two
passes each: every row is transformed and multiplied 12 times per model. At n = 10,000 that is
32 s per selection (39 s profiled). Scaled by rows it is about 1,600 s per fit at 100,000 and
16,000 s at 1,000,000 on one thread, against bars of 900 s and 9,000 s for the whole overhead.

Change: `_RLoss` moments are built per inner fold from one pair of passes, then combined.

1. Pass 1, all selection rows: weighted sums and cross-products with the unpenalized
   columns, per fold; ranges on informative rows, per fold. This gives a reference projection
   (the full rows' coefficients of each penalized column on the unpenalized ones).
2. Pass 2, per fold `f` (`columns.take(rows of f)`): columns centred on the reference
   projection, then `S_f`, `cross_f`, `linear_f`, `fixed_response_f`, the spread about the
   reference mean, and the weight total.
3. A training set `T` (all rows, or all but fold `f`) sums its folds' pieces. The exact
   partialling-out that `_RLoss.__init__` already ends with (`schur = moments - cross' solved`)
   removes what the reference centring left in the unpenalized span, so the algebra equals
   centring on `T`'s own span. The spread becomes
   `sum_T w (x - ref)^2 - W_T (mean_T - ref)^2`, clamped at zero (it can round slightly
   negative for a near-constant column; test 9 has a witness). Ranges are the folds' minima and
   maxima.
4. The `n x k` unpenalized columns are kept (they are 16 bytes a row) and factored per `T` by
   the same QR, so the collinearity rule and `factor` are bit-identical. A `k x k` Gram could
   not reproduce the `1e-10` rule.
5. The held-out loss stays streamed. Taking it from moments would subtract nearly equal
   numbers where the loss is small.

Effect: 12 passes become 2 (3 with the held-out pass). Projection: moments 160 s to about 27 s
at n = 10,000, and about 2,700 s at 1,000,000. Values change at rounding level (`1e-13` on `G`),
so stage B needs C1 as much as stage A does.

Memory: the `K` fold matrices are held packed (LAPACK `dtrttp`), `K q^2 / 2`. The lasso phase
becomes `(K / 2 + 4) q^2`, which is `6.5 q^2` at `K = 5`: below today's `7 q^2` LARS term up to
5,800 columns, above today's `5 q^2` beyond it. The guard's formula takes `inner_folds`. At the
R0 cell (kept bias width at most 8,000) that is 3.3 GB, still below the 4.8 GB dictionary phase.

Gate: run the n = 100,000 C2 cell once after stage A. Build stage B if the moments are over a
third of its overhead, as projected. Decide before C1, because C1 runs on the final code.

## 5. Why 10,000 x 20 does not reach 5 minutes, and what was rejected

A bias fold path there has about 4,200 knots and ends with 2,850 of 2,856 columns active.
Every exact method must grow a factor to that size 25 times per fit.

- **Cost floor of a knot-by-knot method.** Each knot reads the factor once to solve for the
  entering column and once for the direction, and reads `G[I, A]` once: about `q a` doubles.
  Over a path that is about 140 GB of memory traffic, 15-20 s at this machine's 10 GB/s
  (`dtrsv` at a = 2,000 measured 1.4-1.7 ms for 16 MB). The prototype is at 34 s; a compiled
  rotation loop would bring it to about 25 s. Twenty-five paths at 25-34 s are 600-850 s.
- **Blocked (BLAS-3) variants** (delayed Schur-complement updates, block entering with a
  predicted candidate set, primal-dual active set): they need 2-3 times the flops for
  candidates that do not enter, leaving at most 1.5-2 times on one thread, with a much more
  fragile algorithm. Drops (724 per path) break the blocks every six knots.
- **Semismooth Newton per penalty:** a fresh `a^3 / 3` factorization per Newton step is about
  1 s at a = 2,800. Hundreds per path.
- **Screening (strong, safe, gap-safe):** removes inactive columns, but the cost here is the
  active block, and the path ends with every column active.
- **Solving fewer penalties.** The chosen index was 0-8 in all 30 model selections I saw, so over
  90% of every fold path lies below the choice. But `lambda.min` is an argmin over the whole
  grid, `Selection.risk` reports every value, and I found no bound that certifies the risk
  below a penalty without solving there. A bound through the fold Grams needs the held-out Gram
  dominated by the training Gram and is far too loose. Dropping a fold once the partial sum
  exceeds the best complete risk saves at most one fold in five and leaves `risk` incomplete.
  Any cut is a change of the estimator's definition (section 9).
- **Sharing across folds or selections:** each has its own dense Gram; a rank-1,600 difference
  between fold Grams does not help a path.
- **Float32 factors, Gauss-Jordan sweep tableaux, explicit inverses:** no gain in traffic, or
  less stable.
- **Threads for the fold paths:** scipy's BLAS wrappers hold the GIL (four threads of `dtrsv`
  gave 1.0 times the throughput of one). Processes work (stage C).
- **Not the lasso:** at 10,000 the dictionary screen (about 48 s a selection, 36 s in two
  pivoted QRs) and the moments (32 s) are about 400 s a fit on one thread. With zero-cost
  paths the cell would still miss 300 s without stage B. Not measured: BLAS threads on the
  wide paths' triangular solves, and glmnet-style early stopping along the grid (a definition
  change, section 9). The screen is X141 part 1 code; this row owns it and takes it after F2.

## 6. Stage C (optional, needs Eric): fold paths in parallel processes

The `K` fold paths of a problem are independent. With `Runtime.n_jobs > 1` they can go through
`cleverly.utils.parallel.map_parallel`: the parent builds the moments, workers solve
`(G, b, grid)` on one BLAS thread each and return the 100 standardized solutions.

- Results are bit-identical to the sequential fit, because each path is deterministic.
  `tests/unit/test_threads_per_fit.py` gains a case with the width gate lowered by a test-only
  parameter, comparing `n_jobs=1` and `n_jobs=2` bit for bit, since C1's study widths never
  reach the gate. Workers return the solutions with `inexact` and `worst`, and refusals are
  raised in fold order.
- Payloads are built lazily per fold. `map_parallel` lists its payloads, so stage C adds a
  `lazy=True` mode to it that passes a generator to joblib with `pre_dispatch="n_jobs"`: at most
  `w` fold problems exist at once outside the workers. joblib's memory-mapped copies live in
  `/dev/shm`, which is RAM, so each in-flight Gram counts twice (parent's and mapped copy).
  The bound needs joblib to unlink each copy when its task ends; the stage C test asserts that
  `/dev/shm` usage returns to its start after the pool. `w = 1` is the sequential path, budgeted
  at `5 q^2` (no pool, no copy).
- Gate on width (proposed `q >= 1,000`), so the registered studies and small fits never start
  a pool.
- Memory: each worker may fall back, so it is budgeted at `5 q^2` like the sequential path;
  with its mapped Gram, `6 q^2` per worker, plus `w q^2` for the payloads being built and `q^2` of margin (the
  full problem is deleted before the fold loop). The guard's lasso term becomes `(7 w + 1) q^2`, and `w` is the
  largest `n_jobs`-bounded count that keeps the term within the dictionary phase; a smaller
  `w` is used, never a refusal. `planned_fits` notes the worker count.
- Projection at 10,000 with four workers: paths about 320 s instead of 800 s. The default
  `n_jobs = 1` fit is unchanged, so this does not meet a "default fit" bar by itself.

## 7. C1 equivalence

What protects the results:

1. Acceptance is the same code: `_slack`, `_lasso`, the path's KKT tolerance, `_not_optimal`,
   the final `problem.kkt` check. No tolerance changes.
2. Where the solution is unique, an accepted point is the same solution up to conditioning.
   Uniqueness needs only general position (Tibshirani 2013, T13), so rank below `q` alone does
   not make it non-unique: the 1,000 cell's continuous covariates give unique solutions. The
   non-unique case is exact dependence among a fold's training rows' columns (duplicates or
   sums that the full-row screen keeps because they differ on other rows). There the homotopy
   reaches the LARS solution and feature-sign may reach another, equally optimal one, with
   a different held-out risk (review 1 M3 measured coefficient gaps of 0.84 and 4.2e-2 with the
   same chosen index).
   Measured: `1e-13` typical. The final path of a selection is on the screened, full-rank
   problem, and that is where test 9's `1e-8` coefficient tolerance applies.
3. The top of the grid returns exact zeros, so identical coefficient vectors still get
   bit-identical held-out losses and exact ties still go to the largest penalty.
4. The grid, the moments (stage A), the risk and the choice rule are untouched.

How C1 is rerun (plan section 5, unchanged rule):

1. Fast: tests 8 and 9 and `test_atmle_equivalence_hook.py` pass unchanged against the dense
   `bcf54f01` reference. The hook's `solver_paths` counts become homotopy knots, bails,
   restarts, feature-sign steps after a candidate, and Newton calls. Its saved mismatch inputs
   drop the LARS limit.
2. Smoke: one `--fresh` replicate of every scenario, hooked and unhooked, identical apart from
   the three timing columns.
3. Pre-flight (new, cheap): a 1-in-50 shard of both studies with the hook, about 10 CPU-hours,
   before the full run, after stage A and again after stage B. It covers every scenario (the
   summary lists keys per scenario). Pass: complete, every call matching, at least 90% of all
   grid points accepted as the homotopy's raw candidate without polish (the hook counts raw
   accepts, polished accepts and fallback solves per path), and no call in the non-unique
   category. Stop: any mismatch that is not a near-tie, or a homotopy share below 90%; the
   cause is diagnosed before the full run.
4. Full C1 in the cloud on the frozen PR branch, sharded as on 2026-12-16
   (`brief-c1-cloud.md`): complete at 47,600 and 4,800, no failure, every call matching;
   `compare` against main's parquet at `1e-10` standard errors. The attribution baseline is
   `f152f0ce`: the 86 drift keys of the first run are expected again, and a key counts against
   this PR only if its refit differs between `f152f0ce` and the run commit.
5. A mismatch follows "If C1 mismatches": near-tie first (two risks within `1e-10` relative
   and both points optimal); then the non-unique category (both points optimal with the same
   fit `G c` and the same l1 norm to `1e-10` relative, different coefficients). The hook flags
   it with the equicorrelation set `E` (columns with `|r_j| >= lam (1 - 1e-9)`) of each
   accepted point: the solution can be non-unique only if `rank(G_EE) < |E|`, with the rank
   taken by pivoted Cholesky at the pivot rule's `1e-12 max diag(G_EE)` (T13 Lemmas 2 and
   16). The active block itself is always full rank under the pivot rule, so its rank says
   nothing; then a replay of the saved call
   at `f152f0ce` itself (today's code, LARS starts included) and at the run commit, then with
   stage B off. A non-unique mismatch in a registered study is reported to Eric before any
   regeneration, since the selection then depends on the solver's choice among optima.
6. C2 pairs: the 600 cell's five pairs and one 1,000 pair must show equal estimates, standard
   errors and selected names at test 9's tolerances. They did in the prototype.

## 8. Tests to add

The polish hides homotopy defects by design, so the homotopy tests read the **raw** candidates
and counters (`_homotopy(...)` returns them; `_RLoss.path` exposes `knots`, `bails`,
`restarts`). All go in `tests/unit/test_atmle_streamed.py` unless noted; no test reads wall time.

1. **Raw candidates are optimal.** On three well-conditioned fixtures (q 20, 60, 150) every
   raw grid candidate meets `_slack`, with 0 bails and 0 feature-sign steps.
2. **Mutation controls, each on a fixture built so the term cannot vanish.** The test asserts
   the witness condition first; under the mutation some raw candidate must miss the slack, or
   the homotopy must bail where that is stated:
   - leaving test off: fixture with at least 5 drops;
   - rotations of `u` skipped on a drop: fixture with a drop followed by at least one knot
     before the next grid point;
   - second entering branch `(lam + r) / (1 + v)` off: fixture where a column enters with a
     negative sign;
   - `r = sign * lam` of a dropped column given the wrong sign: fixture where a dropped column
     re-enters later;
   - compacted-row bookkeeping: `swap-with-last` replaced by no swap; fixture with at least
     three entries so a moved row is read again.
   Grid-point candidates alone can hide a defect made between grid points (review 1 M2: two
   controls passed on a fixture whose drop was the last knot before a grid point). So
   `_homotopy(..., trace=True)` also returns every knot and every grid point's state before the
   fixed-support refresh. At each, the test takes the inactive set as the complement of the
   active set (not the homotopy's own row list), recomputes `r = b - G c` from the full Gram,
   and asserts: the coefficients equal the fixed-support solve to `1e-10`, every inactive
   `|r| <= lam (1 + 1e-10)`, the signs agree, and the homotopy's internal `r` equals the
   recomputed one to `1e-10`. Review 2 ran the five mutations against this check: each failed
   on every fixture. Under each mutation some traced state must fail it. In each
   control the accepted path must still pass (the certifier repairs it), which also shows the
   certifier is independent of the homotopy.
3. **Degenerate inputs end in the fallback, not a wrong answer.** Exact duplicates, a sum
   column, tied binary columns, more columns than rows; near-duplicates `1e-8` apart (expected
   to bail on the pivot rule). Every accepted point meets the slack. A mutation that ignores
   the pivot rule must still return accepted points.
4. **Rank-deficient saturation.** A reduced copy of the captured stalled problem (q about 60
   above its rank): the whole path meets the slack with a bounded count of Newton calls. This
   replaces part 1's stall fixture for LARS.
5. **Restart.** Force one candidate to be perturbed; the next candidates are raw-optimal again.
6. **Factor.** After a random sequence of 200 entries and removals, `L L'` equals `G_AA` to
   `1e-12` norm-relative and the padding is the identity, including after a rebuild in place.
7. **Work counters as the speed guard.** On a q = 300, rank 250 fixture: knots below `8 q + 100`,
   0 bails, at most 2 restarts, 0 grid points needing polish, exactly one allocation of `L` and
   of `GI` per path and no factorization outside a restart (both counters). Deterministic, so
   it fits the CI budget. Any further per-knot cost regression is left to C2's timed cells.
7c. **X141-F1.** On the fold in `rows/X141/findings/X141-F1/bad_fold4.pkl` (copied into the test
   data), with the homotopy off, today's route certifies every penalty: KKT within the slack and
   `|x|` below 1e3.
   - Mutation control: start Newton from feature-sign's output again. The test must fail at
     penalty 94, with the refusal or the divergence (review 4 confirmed it does).
7b. **Non-unique solutions.** A fixture with exact dependence among one fold's training columns:
   every accepted point meets the slack, and the hook's non-unique category classifies a
   homotopy-versus-feature-sign difference there (same fit and l1 norm, different
   coefficients).
8. **Guard.** Test 10 with the new lasso term; `planned_fits` notes; the tightness bound; and
   the memory witness of section 3.4 (active set at least 90% of `q`, one forced restart, one
   fallback), which fails if `L` and `GI` are kept through the fallback.
9. **Stage B, if built.** Per-fold moments summed over all folds equal the one-problem moments
   to `1e-12` norm-relative, for one block and `block_rows = 7`. Witnesses with mutations: a
   column whose mean differs by fold (drop the `W_T (mean_T - ref)^2` correction: the scale must
   be wrong by more than `1e-6`); a column nonzero only on one fold's rows (use global ranges:
   `usable` must be wrong for that fold's training set); the existing centring witnesses of
   test 2 rerun per training set; zero-weight rows in one fold; a near-constant column whose
   spread rounds below zero without the clamp (the clamp must return exactly 0).
10. Collateral edits named up front: the pinned division roster in
    `tests/unit/test_weight_calibration.py`, the LARS tests in `test_atmle_streamed.py` (replaced
    by tests 1-7), the `_atmle_laws.py` LARS stub, `docs/references.md` (EHJT in, LARS-start
    wording out), test 10's LARS forcing, and the C1 hook's `solver_paths` keys.
11. Docs: the lasso section of the technical reference and the docstrings of `_RLoss.path`,
    `_lasso` and `lasso_solutions` (LARS starts out, homotopy in; cite EHJT section 3.1 for the
    step and T13 for why ties are left to the certifier); `tests.docs_impact` before the PR.

## 9. Risks, fallback order, decisions

Risks:

1. **A near-tie in a registered study flips a chosen index** because fold solutions move at
   `1e-13`. Part 1 had the same exposure and passed 52,400 of 52,400. C1 step 5 handles it; the
   regeneration route of plan section 5 applies if it is real.
2. **Non-unique solutions.** With more columns than rows and discrete columns the lasso
   solution need not be unique (T13). Held-out predictions then depend on which solution the
   solver reaches, and the homotopy reaches the LARS one. The registered studies are never in
   that regime; the 1,000 cell is, and its selections did not move. The docs already say the
   solver returns whichever solution it reaches.
3. **Knots can exceed the cap** on some design. The cap then hands the rest of the path to
   today's route. Time only.
4. **The factor is never refactored** between restarts (4,300 updates at q = 2,856 still gave
   `KKT / slack` 0.10). If a wider cell shows drift, refactor every `R` updates; the raw-candidate
   counters would show it as feature-sign steps first.
5. **Stage B's memory term** rises from `5 q^2` to `6.5 q^2` above 5,800 columns.
6. **The Python rotation loop** is the one place a compiled kernel would help (about 25% at
   10,000). Not proposed: it would not bring a missed bar within reach.

Fallback order if a cell still misses after stage A:

1. n = 1,000 over 120 s: trim the leaving step (shift only the left block, slots for `GI`; both
   in `homotopy3.py`); then certification by one symmetric product instead of two gradients.
2. n >= 100,000 over its bar: stage B.
3. n = 10,000 and 100,000 over their bars with stages A and B: report to Eric with the
   profile; stage C if he wants parallel fold paths.

Expected overhead per fit, in seconds. Bold is measured with the prototype; the rest is
projected from the n = 10,000 parts on one thread: paths 800 (320 with stage C; constant in n,
since the widths stay at 1,445 and 2,857), the screen's pivoted QRs 180 (constant), and per
10,000 rows the screen's TSQR 55, the moments 160 (27 with stage B) and the held-out loss 20.

| cell (bar) | today | stage A | A + B | A + B + C (4 workers) | A + B, BLAS threads at default |
| --- | --- | --- | --- | --- | --- |
| 600 x 10 (about 15) | 7 | **about 5** | same | same | same |
| 1,000 x 20 (120) | 290 | **70-85** | same | same | same |
| 10,000 x 20 (300) | 4,101 | **1,352** under load; 1,200 | 1,100 | 600 | 900 |
| 100,000 x 20 (900) | not run | 3,300 | 2,000 | 1,500 | 1,300 |
| 300,000 x 20 (2,700) | not run | 8,000 | 4,000 | 3,600 | 2,100 |
| 1,000,000 x 20 (9,000) | not run | 24,500 | 11,200 | 10,700 | 5,000 |

The last column assumes the streamed parts (moments, TSQR, held-out loss) run 2.5 times faster
on four BLAS threads, which I did not measure; the solver stays on one thread (X154-F3). The
large-n rows are the least certain numbers here. They say three things: stage B is needed
from 100,000 up; the 300,000 and 1,000,000 bars then depend on BLAS threads for the streamed
parts; and 100,000 is bounded by the paths like 10,000. Run the 100,000 cell once after stage A.

Decisions for Eric:

1. **The 10,000 and 100,000 bars.** Not reachable with exact solutions on the full grid at
   these widths. Options: accept a measured bar (about 20 minutes at 10,000); stage C;
   or a definition change, which is a separate row with its own C1 and possibly regenerated
   studies. Candidates for that row: a narrower default dictionary at p = 20, or a grid floor
   tied to the fold rows. glmnet's own early stops would probably not help at 10,000, where
   the fit does not saturate.
2. **Stage C** on `Runtime.n_jobs`: yes or no.
3. **The dictionary screen at 10,000** (240 s a fit) goes to whichever row owns part 1's
   screen; it is not X154-F2.
