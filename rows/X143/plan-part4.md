# X143 part 4 plan: the plug-in nu^2 second-order stack, streamed in closed-form blocks (rev 1)

**Scope chokepoint** (`scope.md`; scaling review C2, `diagnostics.md` lines 52-60):
`omitted_variable_bounds(result, ..., nu2_estimator="plugin")` (and
`omitted_confounding(..., nu2_estimator="plugin")`) builds the stacked estimating equation of the
treatment mechanism and the second moment (`sensitivity/_mechanism_stack.py`: `_stacks`,
`plugin_mechanism_term`, `_engine`, `LogisticStack`; `sensitivity/_second_order.py`:
`PluginStack`). With P = F (K - 1) d + 1 (plus 1 for an ATT or ATC share) it materializes
`(n, P)` rows, builds the `(P, P)` Jacobian with one `jvp` per column (twice per call), takes a
dense `(P, P)` inverse and eigendecomposition, and runs up to P `second_directional` calls. At the
default `n_folds=10` and p = 100 (d = 356 with the intercept), P = 3,561.

**What part 3 measured was the refusal path.** Part 3's `plugin300.out` (100k x 300,
`LogisticRegression(C=1.0, max_iter=2000)`, 7.0-8.7 s, +3.1 GB) and X175's R0 cell (100k x 100,
peak 1.64 GB) both stop at fold 0 in `_stacks` with `score_not_zero`: lbfgs does not reach
`ROOT_TOLERANCE`. X175's "P = 356" is one fold's size. The stack never ran in either. Section 1
measures it where it runs.

**The row's criterion** (one for every chokepoint): the audit's section 4 thresholds
(`external-review/library-audit-2026-12-06/README.md`): peak memory above the input at most 8
copies of the largest design, at most 3 GB at R0, and a ladder extrapolation of at most 8 GB at
1M x 100; a sensitivity analysis with no refit at most max(60 s, 0.5 x the fit's wall time) (major
above, blocker above 30 min); growth exponent in n at most 1.3, in p at most 1.5. On main
`5535a74b` the qualifying path breaks the memory and time lines at R0 by orders of magnitude
(section 1: about 7.4 h and about 20 GB at 100k x 100, extrapolated from an 8-cell ladder; a
blocker on both), and the refusal path holds 3.8 design copies at R0.

**Closes when:** section 5's gate passes. At 100k x 100 the qualifying call holds at most 1.0
design copy above the input with two arms and 2.0 with three, and finishes within 60 s; its
30k-100k-300k ladder extrapolates to at most 8 GB at 1M x 100 with an n exponent at most 1.3; at
100k x 300 it holds at most 1.25 copies (its time is judged under decision D4); the refusal path at
100k x 300 holds at most 0.25 copies (main 3.8); and on every agreement cell, where main runs, the
head agrees with main within the section 3 tolerance, every refusal key is equal, and the head is
faster. The estimand and the estimator do not change: the plan computes the same
Rilstone-Srivastava-Ullah bias exactly from the stack's block structure, with one exception
(section 2.5) that is a correctness fix (decision D1).

**Prototype** (`scratchpad/p4/proto/`, not a branch; it imports main's package from the pinned
checkout and replaces two functions): `blockstack.py` is the engine; `stream.py` the whole
streamed `plugin_mechanism_term` (shared design, streamed `_stacks`, term and truncation check).
Checks, each with its `.out`: `compare.py` (engine against main's on the unit test's stacks),
`realfits.py` (on fitted results), `compare_stream.py` (whole path through `sensitivity_elements`; its readings are in `queue3.out`),
`cutoff.py` (section 2.5), `rank.py` (2.8), `term_bits.py` (2.9), `mutations.py` (section 4),
`syrk.py` (D4). Probe `measure.py`; readings `ladder_main.out`, `ladder2.out`, `queue3.out`,
`trimmed.out`. Fit pickles in `scratchpad/p4/pk/` (4.1 GB; one per cell, reusable by the gate).

## 1. Measurement (main `5535a74b`)

Probe `proto/measure.py`. `fit` fits the harness `point` law (binary outcome, L0 outcome learner,
`random_state=0`) with `LogisticRegression(C=1.0, solver="newton-cholesky", tol=1e-10,
max_iter=200)` (`nc`, which passes `_stacks`' root check) or part 3's
`LogisticRegression(C=1.0, max_iter=2000)` (`lbfgs`, which refuses), at a chosen `n_folds`
(`cross_fit=False` for one fold), and pickles the result. `call` loads it in a fresh process and
makes one `omitted_variable_bounds(res, "ate", nu2_estimator="plugin")` call
(`"ate[1.0 vs 0.0]"` with three arms). Memory: the psutil peak (0.05 s) above the pre-call RSS,
and VmHWM after writing `5` to `/proc/self/clear_refs` just before the call. The two agree within
25 MB in every cell. Default threads, 4 cores. Some main cells ran beside single-threaded
prototype checks, so their times are upper bounds by a few percent; the gate runs alone.

### 1.1 The qualifying path

| n | p | d | F | K | P | s | MB above | `(n, P)` arrays | outcome |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 2,000 | 20 | 72 | 1 | 2 | 73 | 0.18 | 14 | 12 | corrected, B = 0.0944 |
| 4,000 | 20 | 72 | 2 | 2 | 145 | 1.41 | 38 | 8.2 | `correction_unstable` |
| 4,000 | 20 | 72 | 5 | 2 | 361 | 9.55 | 86 | 7.4 | `correction_unstable` |
| 20,000 | 20 | 72 | 3 | 2 | 217 | 21.4 | 231 | 6.6 | corrected, B = 0.0822 |
| 2,000 | 20 | 72 | 10 | 2 | 721 | 20.0 (under cProfile) | 97 | 8.4 | `correction_unstable` |
| 4,000 | 20 | 72 | 10 | 2 | 721 | 39.7 | 163 | 7.1 | `correction_unstable` |
| 8,000 | 20 | 72 | 10 | 2 | 721 | 84.8 | 308 | 6.7 | corrected, B = 0.1575 |
| 4,000 | 40 | 143 | 10 | 2 | 1,431 | 174.5 | 377 | 8.2 | `correction_unstable` |
| 4,000 | 20 | 72 | 10 | 3 | 1,441 | 50.5 | 186 | 4.0 | `truncation_active` by margin: one `information` build, no bias |

`correction_unstable` is decided after the bias, so those calls pay the full cost. At 8,000 x 20,
10 folds, 6.7 `(n, P)` arrays are **67 design copies**. The three-arm cell's second parameter
(`ate[2.0 vs 0.0]`, full path) took 165 s single-threaded (`queue3.out`, the `compare_stream` block).

**Where the time goes** (cProfile, 2,000 x 20, 10 folds, 20.0 s): `jvp` 1,443 calls, 11.3 s (two
full `information()` builds of P columns: `truncation_refusal` calls `root_variance()`, and
`bias()` builds it again); `second_directional` 721 calls, 6.1 s (the eigen loop kept all 721
eigenvalues); the rest is `rows`, the meat `centred.T @ centred`, the first-order `jvp` on `(n, P)`
directions and the curve. Each `jvp` and `second_directional` call writes an `(n, P)` array and
loops over the F folds with elementwise einsums, so the work is O(n P^2) = O(F^2 n r^2) at memory
bandwidth. **Where the memory goes:** `rows` (`base_units`), the `(n, P)` directions, the `jvp`
output and its per-fold temporaries, and in the curve line `rows(eta)`, the `(n, P)`
`_allocation` and their sum; plus F `(n, d)` design copies (one `_design` per fold, held by the
fold list and the engine) and a few `(P, P)` matrices.

**Model and extrapolation.** Time t = c n P^2 with c between 1.7e-8 and 2.3e-8 s on every
two-arm cell; memory 6.6 to 8.4 `(n, P)` arrays. With c = 2.1e-8 and 7 arrays:

| cell | P | time | memory above the input | against the criterion |
| --- | ---: | ---: | ---: | --- |
| R0, 100k x 100, 10 folds | 3,561 | about 7.4 h | about 20 GB (70 designs) | blocker: over 30 min, over 12 GB, beyond this machine's 15 GB |
| 1M x 100 | 3,561 | about 74 h | about 200 GB | blocker |
| 100k x 300, 10 folds | 10,521 | about 65 h | about 59 GB | blocker |

The P^2 law is measured up to P = 1,441 (exponent 2.05 from P = 361 to 721 at n = 4,000, 2.1
from 721 to 1,431). A main reading at P = 3,561 (2,000 x 100) refused `truncation_active` on
clipped rows before the stack ran (0.83 s), so it checks nothing; a 4,000 x 100 reading would take
about 17 min and was not run.

### 1.2 The refusal path (what part 3 and X175 saw)

| cell | main | copies | prototype | copies |
| --- | --- | ---: | --- | ---: |
| 100k x 100, `lbfgs`, `score_not_zero` at fold 0 | 1.82 s, +1,076 MB | 3.8 | 0.37 s, +64 MB | 0.22 |
| 100k x 300, `lbfgs` (part 3's cell) | 7.08 s, +3,188 MB | 3.8 | 1.82 s, +118 MB | 0.14 |

Main's copies: `_design` (1), `information`'s `x = design[rows]` and `x * (w factor)` (2 of
`n_train` rows), `matrix_rank`'s weighted copy and its SVD workspace (1 and more), `score`'s
`(n_train, K-1, d)` temporary and its weighted copy (2), not all live at once.

## 2. Changes: the exact reformulation

Notation. Rows i with weights w_i (mean one) and, in the fixed-design tests, masses m_i (1 in
production); W = sum_i m_i w_i. Fold k has design rows x_i^(k) (d columns), coefficients theta_k
((K-1) x d, reference form), probabilities g_i^(k) = softmax(0, theta_k x_i), training mask tau_ik
(through the `_training_mask` hook); k(i) is the fold that holds i as a test row; r = (K-1) d. The
base rows are those of `_second_order`'s module docstring:

    u_{i,theta_k} = w_i tau_ik (e_{A_i} - g_i^(k))_{-0} (x) x_i^(k)
    u_{i,p}       = w_i (1{A_i = c} - p)                       (ATT, ATC)
    u_{i,nu}      = w_i (alpha_i(theta_{k(i)}, p)^2 - nu)

with the penalty -P_k theta_k on each theta_k block. Units c are rows, or clusters under `id=`.
b = d alpha / d g and e = d^2 alpha / d g^2 as `representer_derivatives` returns them.

### 2.1 A is block lower-triangular, so Q is block-arrowhead with Q_{theta,nu} = 0

Each theta_k row reads theta_k only; the p row reads p only; the nu row reads theta_{k(i)}, p and
nu. So, in the order (theta_1 .. theta_F, p, nu), A = sum_i m_i grad u_i + grad pen has

    A_{theta_k theta_k} = -J_k,  J_k = sum_i m_i w_i tau_ik (diag(g_-0) - g_-0 g_-0') (x) x_i x_i' + P_k
    A_{theta_k theta_j} = 0 (j != k),   A_{theta_k p} = A_{theta_k nu} = 0
    A_pp = -W,   A_{p theta} = A_{p nu} = 0
    A_{nu theta_k} = rho_k',  rho_k = sum_{i: k(i) = k} m_i w_i 2 alpha_i (g_m (b_m - b.g))_{m >= 1} (x) x_i
    A_{nu p} = a = sum_i m_i w_i 2 alpha_i alpha_p,i    (alpha_p = -alpha / p; absent without a share)
    A_{nu nu} = -W.

(d alpha / d theta_{k,m} = g_m (b_m - b.g) x for m >= 1, the reference column included through
b.g.) The penalty is block diagonal in the theta_k and the share's row is linear in p alone, so
neither breaks the structure. Main's `_q` returns Q = -((A - Pi)^{-1} + Pi) with
Pi = blockdiag(N_k N_k') on the unidentified directions. With M_k = (J_k + Pi_k)^{-1}:

    Q_{theta_k theta_k} = M_k - Pi_k,   Q_pp = 1/W,   Q_{nu nu} = 1/W,
    Q_{nu theta_k} = rho_k' M_k / W,    Q_{nu p} = a / W^2,   every other block 0.

So Q_{theta,nu} = 0 and Q_{p,nu} = 0. **Checked:** the prototype builds Q from these blocks alone
and agrees with main's dense route in every case of section 2.11, including two null-direction
cases (a duplicated column in each of three folds, ATE and ATT).

### 2.2 Which coordinates any caller reads

| output | read by | in the new engine |
| --- | --- | --- |
| `bias().point` (beta_nu) | `_corrected`, the shipped correction; `test_omitted_variable_plugin_refusals.py` patches `PluginStack.bias` | yes |
| `bias().curve` | only `TestThePackageReadsTheStack` (engine curve equals the shipped `psi_nu2`); the shipped curve is `plugin_mechanism_term`'s own term | kept: one O(F r) dot per row, and the test is a cross-check |
| `bias().root` (full beta) | W11: `root[:2]` (Cox-Snell), `root[0]` and `root[-1]` (random design) | kept: a P-vector, free from the bracket |
| `root_variance()` | `truncation_refusal`, the diagonal theta_k blocks only; no test calls it | replaced by `fold_variance(k)` (V_kk) |
| `rows`, `jvp`, `second_directional`, `information`, `penalty_jacobian`, `penalty` | W10 only (central differences, complex step, summed Jacobian) | not in the new engine; kept in the frozen oracle (section 4) |
| `layout`, `root` (the base root) | `_parts`, `TestThePackageReadsTheStack`, `Design.truth` | kept |
| hooks `_assemble`, `_sandwich`, `_training_mask`, `_stacks_share` | M13-M19, `_parts` | kept, with block arguments (section 4) |

The brief's `_limits.py`, `_design.py` and `_refusals.py` are the test modules
`test_omitted_variable_plugin_{limits,design,refusals}.py`
(`src/cleverly/sensitivity/_limits.py` is the unrelated `bound_limits`). None reads the engine
beyond `PluginStack.bias`; `_limits` reads `_stacks` and `LogisticStack` (section 4).

So beta needs only the bracket blocks, and V only V_kk, V_kp and V_pp:

    beta_{theta_k} = Q_kk b_{theta_k},   beta_p = b_p / W,
    beta_nu = sum_k Q_{nu theta_k} b_{theta_k} + Q_{nu p} b_p + b_nu / W,
    V_kk = Q_kk S_kk Q_kk,   V_kp = Q_kk S_kp / W,   V_pp = S_pp / W^2,

with b = first + curvature / 2 + pen. No other block of S is read: Q's theta and p rows have no
nu entry and no cross-fold entry, and the curvature reads V only on the blocks each row touches.

### 2.3 The meat: three block types, one row pass per fold

    S_kk = sum_c um_c Zt_{c,theta_k} Zt_{c,theta_k}',  S_kp = sum_c um_c Zt_{c,theta_k} Zt_{c,p},  S_pp = sum_c um_c Zt_{c,p}^2

where Zt_c is the unit's summed rows, centred within its stratum in the fixed-design tests, and um
the unit mass (m_i for an unclustered row, 1 for a cluster). Unclustered, S_kk is a weighted Gram
of the fold's score block, accumulated over row blocks: O(n r^2) per fold, (r, r) memory.

### 2.4 The first-order term, per row block

first = sum_i m_i grad u_i [d_{c(i)}] with d_c = Q Zt_c. The theta_k block of a unit's direction
is Zt_{c,theta_k} Q_kk (one GEMM per block, O(B r^2)); reshaped to (K-1, d) and dotted with x_i it
gives t_i (t_0 = 0):

    first_{theta_k} = - sum_i m_i w_i tau_ik (dg_i[t_i])_{-0} (x) x_i,   dg_c = g_c (t_c - g.t)
    first_p        = - sum_i m_i w_i d_{c(i),p},   d_{c,p} = Zt_{c,p} / W
    first_nu       =   sum_i m_i w_i (2 alpha_i (b_i . dg_i[t_i^(k(i))] + alpha_p,i d_{c,p}) - d_{c,nu})
    d_{c,nu}       =   sum_k Q_{nu theta_k} Zt_{c,theta_k} + Q_{nu p} Zt_{c,p} + Zt_{c,nu} / W.

first_nu is linear in d_nu, so sum_i m_i w_i d_{c(i),nu} accumulates per fold as a scalar; the
alpha-term of a test row is formed in its own fold's pass. Unclustered and cross-fitted, a test
row's own theta_{k(i)} score is zero (tau = 0), so t^(k(i)) = 0 there; in sample it is not, and
the "drop the own-fold t" mutation (section 4) fails by 2.0 relative.

### 2.5 The curvature as traces against each row's Hessian; the eigen loop goes, and why that is a fix

Main computes sum_c grad^2 Z_c[V] as sum_j lambda_j grad^2 u[v_j, v_j] over the eigenpairs of V
with lambda_j > 1e-13 lambda_max. With every eigenvalue kept that equals the trace
sum_i m_i tr(grad^2 u_i V), which needs only the blocks each row touches:

* theta_k rows read theta_k only, through K-1 linear predictors. With
  Omega_i[m,l] = x_i' V_kk^(m,l) x_i (zero reference row and column) and
  d^2 g_c[t,t] = g_c (t_c - g.t)^2 - g_c sum_m g_m (t_m - g.t) t_m,

      E d^2 g_c = g_c (Omega_cc - 2 (Omega g)_c + 2 g' Omega g - diag(Omega) . g),
      curv_{theta_k} = - sum_i m_i w_i tau_ik (E d^2 g_i)_{-0} (x) x_i.

* the p row is linear in p: zero.
* the nu row reads (theta_{k(i)}, p). With J_g = dg/dt, beta_g = J_g' b and
  omega_m = x_i' V_{k(i)p}^(m):

      E dalpha^2  = beta_g' Omega beta_g + 2 alpha_p beta_g' omega + alpha_p^2 V_pp
      E d^2 alpha = b . E d^2 g + tr(e J_g Omega J_g') + 2 b_p' J_g omega + alpha_pp V_pp
      curv_nu     = sum_i m_i w_i (2 E dalpha^2 + 2 alpha_i E d^2 alpha).

Only V_kk, V_kp and V_pp are read, through one quadratic form per row and fold, X_B V_kk:
O(B d r) per block. No eigendecomposition.

**What the cutoff changes** (`proto/cutoff.py`, 240 rows, 3 folds, weights, no penalty). Rescale
one covariate by s and divide its coefficient by s: the same model, and the bias of nu^2 is
invariant (the expansion is covariant under a linear reparametrization). The trace form returns
0.4391302774244 (ATE) and 0.4068743284005 (ATT) for every s from 1 to 1e8, to 15 digits. Main:

| s | 1 | 1e2 | 1e4 | 1e5 | 1e6 | 1e7 |
| --- | --- | --- | --- | --- | --- | --- |
| main / exact - 1, ATE | -9e-16 | 1.1e-13 | 4.2e-10 | -5.9e-7 | -1.7e-2 | -0.17 |
| main / exact - 1, ATT | 2e-16 | 5.3e-13 | 1.3e-8 | -9.9e-7 | -9.0e-2 | -0.19 |
| eigenvalues kept (ATE) | 10/10 | 10/10 | 10/10 | 10/10 | 9/10 | 7/10 |

Two effects: `eigh` of a V whose eigenvalues span many decades loses relative accuracy on the
small ones even when all are kept (1e-10 to 1e-6 at s = 1e4 to 1e5), and past about 13 decades the
cutoff drops directions whose lambda grad^2 u[v, v] is not small (lambda shrinks as 1/s^2 while
grad^2 u grows as s^2). A bare `LogisticRegression` on a raw covariate in the 1e6-1e7 range (a
count, a date in seconds) reaches that regime. The trace form is a **correctness fix** there and a
rounding-level change elsewhere (section 3, D1).

### 2.6 One shared design; a fitted StandardScaler as an affine map of it

Main builds `_design(fit, data.covariates)` once per fold, a full `(n, d)` copy each (the
intercept `column_stack`, then each scaler step's `(x - mean) / scale`), held by the fold list and
by the engine: F copies at once (2.8 GB at 100k x 100 with 10 folds). The plan holds none.
`LogisticStack.design` becomes a `FoldDesign(fit, covariates)` with `shape` and
`rows(index) = _design(fit, covariates[index])` for a row block; `covariates` is `data.covariates`
itself (`np.asarray(..., float)`, no copy for float64). Each fold's design is an affine map of the
one matrix, D_k = [1, X] T_k with T_k = [[1, -mu_k / s_k], [0, diag(1 / s_k)]] composed over the
steps; the plan does not apply T_k as a matrix but rebuilds the block through `_design`'s
elementwise steps, so a block's values equal the rows of main's full design bit for bit, and the
M11 patch of `_design` still acts. Cost: O(B d) per block per pass, memory-bound (about a quarter
of the call at p = 100).

### 2.7 Clusters, mass and strata, complex inputs

* **Clusters (`id=`).** Sort rows by cluster code once (stable argsort, O(n log n)); cut blocks on
  cluster boundaries, so each cluster's rows sit in one block; unit sums by `np.add.reduceat`;
  unit directions back to rows by `np.repeat`. A block holds at least one whole cluster, so its
  size is max(budget, largest cluster). The meat and the first-order directions are unit-level;
  J, rho, the curvature and the curve are row-level. Checked on W10's 16 clustered stacks.
* **mass, strata** (test-only arguments of the fixed-design witnesses). mass multiplies each row's
  sums. strata centre units within a stratum: a first pass per fold forms each stratum's
  mass-weighted mean of the theta_k score block (`(strata, r)`), and the p and nu means in O(n);
  the main pass subtracts them. Clusters with strata are refused (main never combined them: its
  `_centred` indexes units by the row-level strata). The theta-block centring vanishes at the law
  (each stratum's score mean is zero there), so its witness is off the law (section 4).
* **Complex-analytic inputs.** Only W10 evaluates rows at complex parameters (the complex step),
  to check `jvp` against `rows`. The new engine evaluates closed forms at the real root only, so it
  takes no complex input. The complex-step and central-difference witnesses stay on the frozen
  oracle, and the new engine is tied to the oracle by direct comparison: finite differences ->
  oracle -> new engine.

### 2.8 `_stacks`: the rank check, the information, one eigh

Per fold main computes `matrix_rank(design[train] * sqrt(w))` (a weighted `(n_train, d)` copy
and its SVD) **even under an L2 penalty, where the result is never read** (`expected = dimension`),
then `_pseudo_inverse(information)` (one eigh) and a second eigh of the same matrix for the null
vectors.

* L2 (the default `C=1.0`): skip the rank. Same decision, bit for bit.
* Unpenalized: the rank of sqrt(W) X_train from a row-blocked Householder QR,
  R <- qr([R; block], mode="r"), then R's singular values with main's own tolerance
  s_max max(n_train, d) eps. Householder QR is backward stable, so R's singular values equal the
  SVD's to O(eps s_max): the **same rule**; a decision can differ only for a singular value within
  rounding of the threshold. The Gram X'WX is not equivalent: it cannot resolve singular values
  below about sqrt(eps) s_max. `proto/rank.py` (6,000 x 40, weighted):

  | design | s_min / s_max | main | row-blocked QR | Gram |
  | --- | --- | ---: | ---: | ---: |
  | random | 0.84 | 40 | 40 | 40 |
  | duplicate column | 2.8e-16 | 39 | 39 | 39 |
  | full one-hot beside the intercept | 1.5e-16 | 39 | 39 | 39 |
  | near-collinear (4 designs) | 5e-3 to 5e-7 | 40 | 40 | 40 |
  | near-collinear (5 designs) | 4.9e-8 to 5e-12 | 40 | 40 | **39** |
  | near-collinear (3 designs) | 5e-13 to 5e-15 | 39 | 39 | 39 |

  QR agrees in 14 of 14, the Gram in 9. In the Gram's band main counts the direction, the
  information's condition exceeds `CONDITION_LIMIT` and the fold refuses `singular`; with the
  Gram the direction would count as null and the fold would pass. The information's own eigh
  cannot serve either: separation drives its eigenvalues down while the design keeps full rank,
  which is exactly the `singular` refusal. Cost O(n d^2 + (n/B) d^3) with B >= 2d. Decision D2.
* `information` and the score residual accumulate over row blocks (the score as `(w res)' X_B`, a
  GEMM, not the 3-D temporary); the probabilities are built per block into the `(n, K)` array
  `LogisticStack.probabilities` already holds, and the mismatch check reads it.
* One eigh per fold gives the pseudo-inverse, the condition number, the count above the cutoff and
  the null vectors (main's second eigh of the same matrix returns the same ascending vectors).
* The engine computes its own J_k in its first pass, independent of `_stacks`' information, as
  main's engine does through `jvp` (decision D3).

### 2.9 The mechanism term and the truncation check

The term (the shipped curve) streams per fold: the gradient over test rows as an axis-0 sum whose
running total is carried as the first row of the next block (bit for bit main's sum, 12 of 12 in
`term_bits.py`; numpy's axis-0 reduction of a C-ordered array is sequential), and
`term[train] += n * rows @ direction` per block, which is not bitwise: a row block's gemv rounds
differently from the whole one in 3 of 12 cases at one thread and 7 of 12 at four, by at most
2.4e-16 relative. `truncation_refusal` reads V_kk from `fold_variance(k)` and forms each test
row's logit standard error per block as rowsum((G V_kk) * G). Its clipped-rows clause runs first,
before any engine pass, as on main (the prototype ran pass 1 first; at 2,000 x 100, where clipping
refuses, that made it slower than main, 2.6 s against 0.83 s). Pass 1 is cached on the engine, so
the truncation check and `bias()` share it (main built the full information twice).

### 2.10 Row-block streaming at a fixed budget, and the complexity

Every pass walks row blocks of B = max(256, budget / (8 r)) rows (budget 8 MiB; 32 MiB costs
memory and gains nothing, `trimmed.out`), cluster-aligned under `id=`. The engine keeps two
(r, r) matrices per fold after the dense step (Q_kk and V_kk; J_k and S_kk are dropped) and r- and
n-vectors; per-row nu terms are formed in their own fold's pass.

| piece | main | new |
| --- | --- | --- |
| designs held | F (n, d) | none (the shared covariates) |
| `_stacks` rank | SVD of an (n_train, d) copy, always | skipped under L2; row-blocked QR O(n d^2) otherwise |
| `_stacks` information, score | O(n r^2) with (n_train, d) and (n_train, r) copies | O(n r^2), block temporaries |
| eigh per fold | 2 x O(r^3) | 1 x O(r^3) |
| term | O(n r) with (n_train, r) copies | O(n r), blocks |
| A (Jacobian) | P `jvp` calls, twice: O(n P^2) = O(F^2 n r^2), an (n, P) array each | J_k, rho_k: O(n r^2) per fold |
| meat | (n, P)' (n, P): O(n P^2), (P, P) | S_kk, S_kp, S_pp: O(n r^2) per fold |
| Q | dense inverse O(P^3) | F inverses, O(F r^3) |
| first-order | one `jvp` on (n, P) directions | Zt Q_kk per block: O(n r^2) per fold |
| curvature | eigh O(P^3) and up to P `second_directional`: O(n P^2) | X_B V_kk: O(n d r) per fold |
| curve | three (n, P) arrays | O(n F r) |
| **time** | O(F^2 n r^2) elementwise + O(F^3 r^3) | **O(F n r^2 + F r^3)**, GEMM-bound |
| **memory above the input** | about 7 n P floats + F n d | O(F r^2 + n F K + B r) |

**O(F n r^2) is this estimator's floor.** The curvature needs, for every row and fold, the
quadratic form of the row's predictor under that fold's V_kk; the alternative, contracting the
d^3 tensor sum_i a_i x_i (x) x_i (x) x_i with V, is worse. It is the order of one Newton step of
the treatment model on every fold, and `newton-cholesky` takes several. The prototype's constant
is about five GEMM-equivalents per fold (the `_stacks` information, the engine's J and S, the
Q and V forms) plus the design rebuilds.

**Prototype at scale** (`trimmed.out`, `ladder2.out`, `queue3.out`; harness law, `nc`, 10 folds):

| cell | s | MB above | design copies | outcome | split (s): stacks / term / pass 1 / truncation / pass 2 |
| --- | ---: | ---: | ---: | --- | --- |
| 30k x 100 | 6.6 | 155 | 1.8 | `correction_unstable` | |
| **100k x 100 (R0)** | **24.2** | **229** | **0.80** | corrected, B = 0.0657 | 3.8 / 3.3 / 7.8 / 0.7 / 7.1 |
| 300k x 100 | 69.9 | 377 | 0.44 | corrected, B = 0.0214 | |
| 100k x 100, three arms (P = 7,121) | 47.4 | 436 | 1.53 | corrected, B = 0.199 | 8.1 / 5.3 / 17.2 / 1.7 / 14.8 |
| 100k x 300 (P = 10,521) | 91.6 | 768 | 0.91 | `correction_unstable` | 21.1 / 8.8 / 34.6 / 2.5 / 28.9 |

The 30k-300k ladder gives 0.82 KB per row, so about 0.95 GB at 1M x 100 (8 GB line), and a time
exponent in n of 1.03 (1.3 line). The fits took 15.7 s (100k x 100), 68.3 s (three arms) and
67.3 s (100k x 300), so the R0 line is 60 s; R0 two-arm uses 40% of it, three-arm 79%. At
100k x 300 the call is 1.36 times its fit (D4).

### 2.11 Verified agreement (prototype against main)

* **Engine on the unit test's stacks** (`compare.py`): each engine the unit test builds, rebuilt
  as a `BlockStack` with block sizes 2, 3 or 7 (every case crosses blocks and ends on a short
  one); point, every root coordinate, the curve (relative to the largest row entry: the random
  design's curve is zero at the law, rounding noise of 1e-16) and each V_kk. **46 cases, worst
  relative deviation 1.1e-14**: W10's 32 random stacks (K = 2 and 3; mean, ATE, ATT, ATC; 1 and 3
  folds; with and without clusters), the nine W12 laws at `LAW_ROWS` = 1e7 with masses and strata,
  the known ATE, Cox-Snell at m = 400, the random design at n = 1e7, and two null-direction cases.
* **Engine on fitted results** (`realfits.py`, the engine `_engine` built): the four wiring fits,
  harness fits at 2,000 x 20 in sample, 4,000 x 20 with 2 and 5 folds, and 4,000 x 20 three-arm
  with 10 folds (P = 1,441): **worst 1.9e-14** (a root coordinate and a V_kk entry); the point at
  most 4.4e-15.
* **Whole streamed path** (`compare_stream.py`, main's `sensitivity_elements` against the
  prototype's): the wiring fits, the three cell fits (truncation by clipping, by margin, and none),
  the 2,000 x 20 and 4,000 x 20 harness fits, the three-arm fit's two contrasts and 8,000 x 20 with
  10 folds. **Refusal keys equal in every case**; `nu2` and `psi_nu2` bit for bit at these sizes
  (one block); the correction within 7.6e-14 (worst, a cell fit; 2.3e-15 at 8,000 x 20). Main took
  90 s at 8,000 x 20 single-threaded, the prototype 0.36 s.

## 3. Results contract

The rule is "results do not change unless the change is a correctness fix". This change reorders
floating-point sums (block GEMMs for elementwise loops, F small inverses for one large one, a
trace for an eigen sum), so the bias, its root and V_kk move at rounding level, and the term moves
by an ulp through the blocked gemv. Two kinds of movement, stated apart:

1. **Rounding, on every well-scaled fit.** Contract: every reported float (`nu2_correction`, the
   corrected `nu2`, every entry of `psi_nu2`, the bound ends and limits, `rv`, `rva`) agrees with
   main within relative 1e-10 of its own magnitude (`psi_nu2` relative to its largest entry);
   every refusal key and count is equal. Why honest: the measured worst is 1.9e-14 (section
   2.11), so 1e-10 leaves four orders of margin for other platforms and thread counts, and it is
   far below any precision the repository reads (the study's Monte Carlo error is about 1e-3,
   notebook freshness allows 1e-4, the x26 refit tests compare committed rows at 1e-9).
   Discrete decisions (`correction_unstable`, `corrected_nonpositive`, the 3-SE truncation margin,
   `ROOT_TOLERANCE`, `CONDITION_LIMIT`, `MISMATCH_TOLERANCE`, the rank) are threshold comparisons of
   these values; a flip needs the statistic within about 1e-14 relative of its threshold. The
   contract says so, and the replay witness below checks that none occurs on the registered study's
   fits. The tests compare to tolerances, never bits (GEMM rounding moves with the thread count).
2. **The eigen cutoff, on badly scaled fits: a correctness fix.** Where a covariate's scale makes
   the coefficient variances span many decades (s >= 1e4 in section 2.5), main's own eigen route is
   off by 1e-10 to 19%; the head returns the exact trace, invariant to the scaling. The witness is
   the invariance test of section 4, which main fails by 0.17 at s = 1e7 (D1).

**Registered evidence that reads the plug-in path** (`grep` of `tests/studies`, `tests/canonical`,
`tests/diagnostics`, `docs/technical-reference`, notebooks):

| evidence | reads | moves? |
| --- | --- | --- |
| `tests/canonical/omitted_variable_bound_plugin` (`omitted-variable-bound-plugin-se`; 8 scenarios, n = 1,000, in sample or 5 folds, `make_linear_ate` covariates on the N(0, 1) scale, d <= 4, 10,000 replicates) | the whole plug-in path: correction, curve, limits, refusal counts | rounding only (well scaled, not the section 2.5 regime). Its replicates are float64 in parquet and CSV, so a regeneration would rewrite bytes; no verdict, count or refusal moves under the contract |
| `tests/diagnostics/x26_crossfit_bias` (refit test of replicate 0 at each n, atol 1e-9) and `x26_red_cells` (refit standard errors, rtol 1e-9) | the corrected nu2, its standard error, refusals | no: they are standing replay witnesses and must pass unchanged |
| `omitted_variable_bound`, `ovb_limit_coverage` | `nu2_estimator="auto"`, which resolves to doubly robust | not on this path |
| `docs/user-guide/sensitivity.md` example | prints a plug-in summary; stores no output | no |
| tutorial notebooks | none calls the plug-in estimator | no |

**Study disposition: "study moved: none"**, on two pieces of evidence the PR commits: the
contract tests of section 4, and a declared **replay witness**: replicates 0 to 49 of each of the
study's 8 scenarios (all three parameters each) refit at head and with the frozen engine and term
substituted, asserting equal refusal keys and every value within 1e-10. The tolerance and the
replicates are declared before the run (testing strategy: "Declare any numerical replay tolerance
before fitting"). Any discrete difference lists the study in `reruns-pending.md` for
regeneration; it is not argued away. No hash is rewritten, and no `provenance-revisions.md` row is
needed (Python module hashes are not gated).

## 4. Tests

- **Frozen oracle.** `tests/unit/_plugin_stack_frozen/`: main's `_second_order.py` and
  `_mechanism_stack.py` from `5535a74b`, imports rewritten to each other (the latter imports
  package modules the change does not touch: `_refusal`, `_typing`, `MechanismFit`, `ScreenMask`).
  It keeps `rows`, `jvp`, `second_directional`, `information`, the eigen loop, the hooks and the
  unstreamed `_stacks` and term.
- **W10 moves to the oracle**: its central-difference, complex-step and summed-Jacobian tests keep
  testing the closed forms the new engine is compared with.
- **W10b, new engine against the oracle**: the W10 grid with and without clusters (32 stacks),
  the W12 laws and the same laws 0.1 off their coefficients, the known mechanisms, the
  null-direction cases and the random design, at block sizes 1, 7 and n. Point, every root
  coordinate, curve and V_kk; and the block pieces (J_k, rho_k and a against the oracle's
  `information` blocks; first and curvature as P-vectors through each engine's `_assemble`).
  Tolerance 1e-11 relative (measured worst 1.1e-14). A structural test asserts that the oracle's A
  is exactly zero outside the arrowhead blocks on random stacks: the claim of section 2.1.
- **W11 and W12 run on the new engine** unchanged (`Design.stack` builds it); `LIMIT_RTOL`,
  `RANDOM_RTOL` and the Cox-Snell 1e-10 hold (the engines agree to 1e-14).
- **Hooks.** `_assemble(q, first, curvature, penalty, layout)` takes a block operator q (`apply`,
  `nu_nu`, the theta blocks); `_sandwich(q, meat, layout)` returns the V blocks;
  `_training_mask` and `_stacks_share` are unchanged. `_parts` and M13 to M17 are rewritten against
  the block q (M16 sets V_kk = Q_kk). M18 and M19 are unchanged. Their floors are re-measured on
  the same witnesses and must stay above `LIMIT_RTOL`.
- **New mutation controls.** CLAUDE.md asks for a witness wherever a term vanishes at the truth or
  by symmetry. `proto/mutations.py` measured the largest relative deviation of the point from the
  oracle per group of stacks:

  | mutation | W12 at the law | W12 off the law | W10 random | W10 clustered | the test pairs it with |
  | --- | ---: | ---: | ---: | ---: | --- |
  | none | 2.6e-15 | 5.7e-15 | 1.0e-14 | 5.6e-15 | |
  | drop rho (Q_{nu theta} = 0) | 1.2 | 1.2 | 0.48 | 0.60 | W12a |
  | drop V_kp | 1.4 | 1.2 | 0.83 | 0.49 | W12c (share) |
  | V_kk of the wrong fold | **2.6e-15** | **5.7e-15** | 0.27 | 0.31 | W10b random (the W12 folds are symmetric) |
  | drop the theta curvature | 0.43 | 0.40 | 0.20 | 0.19 | W12a |
  | drop the own-fold t | 2.0 | 2.0 | 1.3 | 1.3 | W12a in sample |
  | meat on rows, not units | **2.6e-15** | **5.7e-15** | **1.0e-14** | 0.57 | W10b clustered |
  | no strata centring, theta block | **2.6e-15** | 2.3e-2 | 1e-14 | 5.6e-15 | W10b off the law: the means vanish at the law |
  | no strata centring, p and nu | 1.8e-2 | 2.3e-2 | 1e-14 | 5.6e-15 | W12 |

  Each test also asserts the paired witness's floor. Further controls in the test: a dropped last
  short block (block sizes 7 and n then differ), the sign of Q_{nu p}, the 2 g' Omega g term, and
  the eigen cutoff reinstated (fails the invariance test).
- **Invariance witness** (section 2.5): one covariate scaled by 1e7 with its coefficient divided by
  1e7, unpenalized, 3 folds, ATE and ATT: the point equals the unscaled one within 1e-9. The
  oracle fails it by 0.17; the docstring records that difference as the correctness fix.
- **`_stacks` and the term.** The 14 rank designs of section 2.8 (QR rank equals `matrix_rank` on
  all; the Gram rank, as a mutation, fails the five band cases); a spy shows L2 skips the rank; one
  eigh per fold returns main's null vectors; `FoldDesign.rows(index)` equals main's
  `_design(fit, covariates)[index]` bit for bit with and without scaler steps and intercept; the
  streamed information and score residual equal main's within 1e-13; the term within 1e-15
  relative and the gradient bit for bit.
- **Existing tests that touch internals.** `test_omitted_variable_plugin_limits.py` W6 reads
  `fold.stack.design` as a full matrix (`softmax(design, theta)`, `design[:, [j]]`); it calls
  `fold.stack.design.rows(slice(None))`. M2, M7, M9 (`LogisticStack.information`), M3, M10
  (`replace` of the fold and the stack), M5 (`_reference_form`, `_softmax_reference`,
  `_penalty_matrix`) and M11 (`_design`) keep their hooks: the streamed
  `information(rows, weights)` keeps its signature, `_design` is called per block, and `replace`
  works on the frozen dataclasses. `test_omitted_variable_plugin_refusals.py` patches
  `PluginStack.bias`: unchanged.
- **Whole-path oracle**, new module `tests/unit/test_plugin_stack_scale.py`: the frozen
  `plugin_mechanism_term` against the head through `sensitivity_elements` on the wiring fits, the
  cell fits (all three truncation outcomes), a three-arm two-fold fit, a clustered fit and an
  unpenalized fit with a duplicated covariate: keys equal, values within 1e-10. It imports no study
  code, so it is not in `tests/tiers.py`'s `ONCE`; about 20 s serially; each test far under
  `tests/ci-budget.json`'s per-test cap. It joins the sensitivity area of `tests/docs_map.py`.
- Handoff: `pytest -q -n auto --dist loadgroup`, the targeted modules, `python -m tests.docs_impact
  --worktree --body-file <body>`, `nox -s docs`.

**Docs.** `docs/technical-reference/validation-methods.md` line 2385 (the test file's row: the
oracle, W10b, the new mutations); the method-evidence page
`omitted-variable-bound-plugin-standard-error.md` (lines 31 and 590 name the witnesses; add the
replay witness and the eigen-cutoff fix with its regime); the `_second_order` module docstring
(section 2's derivation replaces the eigen language; the Derivatives paragraph points at the
oracle).

## 5. The gate (fixed before any head is measured against it)

Probe: `proto/measure.py` promoted to `rows/X143/evidence/part4/p4_gate.py`. `fit` as in section
1 (one pickle per cell serves both commits; the fit runs no changed code); `call` in a fresh
process; the psutil peak (0.05 s) and VmHWM after the `clear_refs` reset, both above the pre-call
RSS; a digest (sha256 over the 17-digit repr of `nu2`, `nu2_correction`, the ends, the limits and
the refusal key) and the raw values for the tolerance check. Pinned detached checkouts of main
`5535a74b` and the head; interleaved; default threads; nothing else running. A design copy is
n d 8 bytes (d with the intercept).

| cell | fit | commits, repeats | pass (medians) |
| --- | --- | --- | --- |
| A1 R0 two-arm | 100k x 100, binary ATE, 10 folds, `nc` | head, 3 | peak <= 1.0 copy (285 MB) and <= 3 GB; VmHWM within 0.1 copy of the peak; time <= 60 s (max(60 s, 0.5 x the fit's 15.7 s)); corrected, no refusal |
| A2 R0 three-arm | 100k x 100, `treatment="multi"`, `ate[1.0 vs 0.0]`, 10 folds, `nc` | head, 3 | peak <= 2.0 copies; time <= 60 s (fit 68 s); corrected |
| A3 ladder | 30k, 100k, 300k x 100, as A1 | head, 3 each | the median peaks' line through 30k and 300k reads <= 8 GB at 1M; fitted n exponent of time <= 1.3 |
| A4 wide p | 100k x 300, as A1 | head, 3 | peak <= 1.25 copies (842 MB each); time recorded with its fit's, judged under D4 |
| B1 refusal path | 100k x 300, `lbfgs` (part 3's learner) | main and head, interleaved, 5 | head peak <= 0.25 copy; head time <= main's; refusal key and digest of the bounds equal |
| C1-C4 agreement | 8k x 20, 10 folds; 20k x 20, 3 folds; 4k x 20 three-arm, 10 folds (both contrasts); 2k x 20 in sample; all `nc` | main and head, interleaved, 3 | refusal keys equal; every value within relative 1e-10; head time <= main's |

Main is not run on A1-A4 (section 1.1: about 7.4 h and 20 GB at R0); those are recorded as
extrapolations. Expected from the prototype: A1 24 s and 0.80 copy; A2 47 s and 1.53 copies; A3
about 0.95 GB at 1M, exponent 1.03; A4 92 s and 0.91 copy; B1 0.14 copy against 3.8. A miss is
reported and fixed before the PR, not re-read under a new rule.

## 6. Studies

`omitted-variable-bound-plugin-se` reads the path; on its well-scaled designs the movement is
rounding only; **study moved: none**, on the contract tests and the declared replay witness of
section 3. The x26 diagnostics' refit tests are standing witnesses at 1e-9. No other registered
study calls `nu2_estimator="plugin"`.

## 7. Risks

- **The eigen-cutoff fix moves results on badly scaled bare-logistic fits** (D1): it is the exact
  formula and the invariance witness shows it, but a saved result on such a design will read a
  different correction (up to 19% at scale 1e7). The method-evidence page states the regime.
- **Threshold decisions at rounding distance.** A statistic within about 1e-14 of a threshold can
  flip. The contract states it; the replay witness checks the study's fits.
- **The p exponent is 2** (D4). At 100k x 300 the call is 92 s against its 67 s fit.
- **Per-fold (r, r) memory at wide p**: two per fold is 177 MB at p = 300 and 10 folds; at
  p = 1,000 (r about 3,500) it is 2 GB. The memory scales as F r^2, which the audit's p = 300 line
  covers and a much wider design would not.
- **Three arms** hold 1.53 copies at R0 (the per-fold (r, r) matrices grow as (K-1)^2); the gate's
  2.0 line leaves room, not much.
- **A huge cluster** sets the block size: one cluster of most rows holds its own `(rows, r)` block.
  The docstring says so; no cell exercises it.
- **Strata with clusters** are refused (test-only arguments; main never combined them).

## 8. Open decisions for Eric

- **D1. Replace the eigenvalue cutoff by the exact trace.** Recommended: yes, as a correctness fix,
  with the invariance witness, the regime stated on the method-evidence page, and no study
  regenerated (its designs are well scaled; the replay witness checks it). Keeping main's numbers
  instead would need the `(P, P)` sandwich and its eigendecomposition, which is the chokepoint.
- **D2. The rank check.** Recommended: skip it under L2 (the default) and use the row-blocked QR
  when unpenalized: the same rule as `matrix_rank`, 14 of 14 designs. The Gram rank is cheaper but
  turns `singular` refusals into passes for relative singular values between about 5e-12 and 5e-8.
- **D3. The engine's own J_k.** Recommended: keep it independent of `_stacks`' information. It
  costs one GEMM per row block (about 4 s of 24 at R0, about 17 s of 92 at p = 300), and it keeps the
  M2, M7 and M9 mutations of `LogisticStack.information` confined to the term they test while the
  engine stays a check on it. Sharing saves that GEMM.
- **D4. The p exponent.** The call costs O(F n r^2), exponent 2 in p, above the audit's 1.5 line
  for library code; at 100k x 300 it takes 92 s, over 60 s and 1.36 times its fit. It is the
  estimator's floor (section 2.10), the order of the treatment model's own Newton fit, and the
  BLAS is already near its peak (`syrk.py`: GEMM runs at 150 to 210 GFLOP/s on a block, and BLAS
  `dsyrk` is no faster). Recommended: record it as intrinsic cost, with the ratio to the fit measured
  in A4, rather than as a finding. If a lower time is wanted, sharing J (D3) and building each
  design block once for `_stacks` and the engine's first pass save an estimated 20 to 25 s at
  p = 300, which still leaves it above 60 s.
- **D5. Where the frozen code lives.** Recommended: `tests/unit/_plugin_stack_frozen/`, as part 3's
  frozen balance module, with W10 moved onto it.
