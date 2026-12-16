# X143 part 4 plan: the plug-in nu^2 second-order stack, streamed in closed-form blocks (rev 3.2)

**Erratum (2026-12-16).** Above 1e8, `psi_nu2` agrees with main to a multiple of κ·eps (4.9 κ·eps measured on CI 3.11 at κ 3.7e9), not within 4e-15: the 3.5e-15 in the `scaled3.out` table and the 4e-15 in sections 2.8, 3 and 4 were one build's reading, since the head forms the information by another formula than main's (the routed-tolerance review of cleverly-tmle PR #1176).

**Rev 3** answers plan review 2 (`plan-part4-review-2.md`, REVISE: 3 major, 3 minor, 1 nit). Its
remediation table is appended to that file, one row per finding. What changed:

* **Main's seams are kept (R2-M1, R2-m2; section 2.12).**
  * `LogisticStack.information` is the only code that forms J_k.
  * `_stacks` keeps main's signature and returns main's fold list.
  * The engine is a `PluginStack`, built by `_engine` after `_stacks` returns. Its `bias()` is
    the method that `_corrected` calls.
  * `truncation_refusal` is the function that `plugin_mechanism_term` calls.
  * Every refusal text is main's, verbatim.

  The rev 3 prototype (`proto3/stream3.py`) installs these seams. The whole plug-in suite
  passes with it installed: four modules, 504 tests, 0 failures (`suite3.out`). Every mutation
  floor reads the same on main and on the head (`floors3.out`). The cost is two more design
  passes per fold: 3% to 15% over rev 2's times on the 100k and 300k cells. Every gate cell was
  re-measured (`callq3.out`, `memq3.out`).
* **Condition first (R2-M2, R2-n1).** `eigvalsh` gives κ first. Above 1e8, or at deficient
  rank, the fold takes main's own `_pseudo_inverse`. So every decision near `CONDITION_LIMIT`
  and `_RANK_CUTOFF` is main's to the bit, and `test_singular`'s fit refuses `singular` with
  main's text. That fit is gate cell C7.
* **Contract domain κ <= 1e4 (R2-M3; section 3).** Review 2 measured 1.3e-10 at κ = 9.1e4. The
  rounding contract now holds at κ <= 1e4, where the worst reading is 5.9e-12. Above 1e4 the
  deviation is main's rounding error, c x eps x κ with c measured at most 9.8 (over κ >= 1e4). The replay
  witness and the method-evidence page use the same edge.
* **D3 re-argued and D4 extended (R2-m3, R2-m1; section 8).**

**Rev 3.1** applies plan review 3 (`plan-part4-review-3.md`, APPROVE: 2 minor, 2 nit) as a text
edit, with one prototype change. Its remediation table is appended to that file.

* R3-m1: section 2.5 now uses the κ <= 1e4 domain, prints `scaled3.out`'s table, and states the
  per-fold routing of `psi_nu2` above 1e8.
* R3-m2: the engine reuses a fold's J_k only when the fold's `LogisticStack` and `train` are the
  objects `_stacks` built (2.8). `floors3.py` gains a theta-editing control
  (`floors31.out`). The suite still passes 504 of 504 (`suite31.out`).
* R3-n1: the c = 9.8 maximum is stated over κ >= 1e4 (section 3).
* R3-n2: D1 names the trade-off between 1e8 and 1e10.

**Rev 3.2** amends gate row S (section 5) after the gate stopped on it. The clause "with none
edited" contradicted section 4, which requires the W10, `_parts` and M16 edits and the
theta-edit control. The ruling (`plan-part4-gate-s-ruling.md`) found that every value assertion
of main's modules survives at the same tolerance and floor. Nothing else changes.

Rev 2 answered plan review 1. That review's remediation table is in `plan-part4-review-1.md`.

**Scope chokepoint** (`scope.md`; scaling review C2, `diagnostics.md` lines 52-60):
`omitted_variable_bounds(result, ..., nu2_estimator="plugin")` and
`omitted_confounding(..., nu2_estimator="plugin")` build the stacked estimating equation of the
treatment mechanism and the second moment. The code lives in:

* `sensitivity/_mechanism_stack.py`: `_stacks`, `plugin_mechanism_term`, `_engine`,
  `LogisticStack`;
* `sensitivity/_second_order.py`: `PluginStack`.

The stack has P = F (K - 1) d + 1 parameters, plus 1 for an ATT or ATC share. On main it:

* materializes `(n, P)` rows;
* builds the `(P, P)` Jacobian with one `jvp` per column, twice per call;
* takes a dense `(P, P)` inverse and eigendecomposition;
* runs up to P `second_directional` calls.

At the default `n_folds=10` and p = 100 (d = 356 with the intercept), P = 3,561.

**What part 3 measured was the refusal path.** Part 3's `plugin300.out` (100k x 300,
`LogisticRegression(C=1.0, max_iter=2000)`, 7.0-8.7 s, +3.1 GB) and X175's R0 cell (100k x 100,
peak 1.64 GB) both stop at fold 0 in `_stacks` with `score_not_zero`, because lbfgs does not
reach `ROOT_TOLERANCE`. X175's "P = 356" is the size of one fold. The stack never ran in either
cell. Section 1 measures it where it runs.

**The row's criterion** is the same for every chokepoint: the thresholds in section 4 of the
audit (`external-review/library-audit-2026-12-06/README.md`).

* **Memory:** peak memory above the input is at most 8 copies of the largest design, at most
  3 GB at R0, and a ladder extrapolation is at most 8 GB at 1M x 100.
* **Time:** a sensitivity analysis with no refit takes at most max(60 s, 0.5 x the fit's wall
  time). It is a major above that and a blocker above 30 min.
* **Growth:** the fitted exponent in n is at most 1.3, and in p at most 1.5.
* **How verdict cells run:** n_jobs=1, with the BLAS and OpenMP variables fixed at one thread as
  in `guide/studies.md`, reported as warm medians of at least 3 repeats.

On main `5535a74b` the qualifying path breaks the memory and time lines at R0 by orders of
magnitude, a blocker on both (section 1: about 7.4 h and about 20 GB at 100k x 100, extrapolated
from an 8-cell ladder). The refusal path holds 3.7 design copies at R0.

**Closes when** section 5's gate passes **and** decision D4 has been taken.

* If Eric amends the time line (D4 "yes"), A4 is judged on the amended line.
* If he declines, the row closes with A4's time breach filed as an open major against the
  criterion. At one thread, on the rev 3 prototype, A4 reads 90.0 s against the current
  72.2 s line, a factor of 1.25 (0.62 x the fit).

The gate's main pass lines are:

* at 100k x 100, the qualifying call holds at most 1.0 design copy above the input with two arms
  and 2.0 with three, and finishes within its line at one thread;
* the 10k to 300k ladder extrapolates to at most 8 GB at 1M x 100, with an n exponent of at
  most 1.3;
* the p ladder (20, 100, 300 at 100k) has a fitted exponent of at most 1.5;
* the refusal path at 100k x 300 holds at most 0.25 copy (main 3.7);
* on every agreement cell, the head agrees with main within the section 3 contract and every
  refusal key is equal.

The estimand and the estimator do not change. The plan computes the same
Rilstone-Srivastava-Ullah bias exactly from the stack's block structure. Main's eigen route
carries a rounding error that grows with the fold condition number; the head does not (section
2.5, decision D1).

**Prototypes** (in `scratchpad/p4/`, not a branch; each imports main's package from the pinned
checkout and replaces `plugin_mechanism_term`):

* `proto/` is rev 1: `blockstack.py`, `stream.py` and their checks.
* `proto2/` is rev 2:
  * `blockstack3.py`: the engine, with the joint factor (2.9). Rev 3 keeps it.
  * `stream2.py`: rev 2's fused path, which bypassed main's seams (review 2, R2-M1).
  * `blockstack2.py`: the intermediate step without the factor, kept for the record.
* `proto3/` is rev 3, which this plan specifies:
  * `stream3.py`: the path with main's seams (2.12);
  * `headplug3.py`: a pytest plugin that installs it for the plug-in suite;
  * `measure3.py`: the gate probe.

  The rev 3 checks, each with its `.out`, are:
  * `floors3.py`: every mutation floor on main and the head;
  * `compare3.py`, with the queue `cmpq3.sh`: agreement and refusal texts;
  * `scaled3.py`: the κ ladder of R2-M3;
  * `sing3.py`: the `test_singular` fit.

  Rev 3.1 adds `suite31.out`, `floors31.out` and `floors31_oldkey.out` (R3-m2).
  The rev 3 readings are in `suite3.out`, `floors3.out`, `compare3.out`, `scaled3.out`,
  `callq3.out` and `memq3.out`.

The rev 2 checks, each with its `.out`, are:

* `compare2.py`: the engine against main's on the unit test's stacks
  (`ENGINE=3 compare2.py > compare2.out`);
* `mutations2.py`;
* `compare_stream2.py` and `compare_keys.py` (agreement cells; `agq.out`, `agq_redo.out`);
* `scaled2.py` (M1; in `agq.out`);
* `micro.py`, `micro4.py`: the BLAS calls of one block.

The probes are `measure2.py` (calls), `fitbench.py` and `fitc.py` (fits). The readings are in:

* `fitq2.out` and `fit_A1_st.out`: fits at one thread;
* `callq2.out`: calls at one thread and at default threads (main's refusal-path times are
  read from here);
* `memq.out`: memory after an import warm-up (main's refusal-path copies are read from here);
* `callq_scipyblas.out`: the run before the numpy-only change, kept for section 2.10.

Rev 3's gate readings are `proto3/callq3.out` and `proto3/memq3.out`, taken with
`proto3/measure3.py` (`measure2.py` with a `stream3` mode) by the queue `proto3/q3.sh`.

The fit pickles in `scratchpad/p4/pk/` serve both commits.

## 1. Measurement

Probes: `proto/measure.py` (rev 1, main's ladder) and `proto2/measure2.py`. `measure2.py`
loads a pickled fit in a fresh process and makes one cold
`omitted_variable_bounds(res, key, nu2_estimator="plugin")` call, then 3 warm calls. It records:

* wall time;
* the psutil peak (sampled every 0.05 s) above the pre-call RSS;
* VmHWM after writing `5` to `/proc/self/clear_refs`;
* the refusal key and the bound ends.

For memory verdicts (`memq.out`, `memq3.out`), `P4_WARMUP` first makes one call on a 2,000-row fit. That
loads the lazy imports, which is the audit's baseline ("data, learners and lazy imports
loaded"), without leaving pages retained by a large call. The call measured next is the reading.
Warm repeats are timed, but their peaks are not used: the allocator reuses pages that the
previous call freed, so a warm peak above the pre-call RSS undercounts.

`fitbench.py` fits the harness `point` law: binary outcome, L0 outcome learner,
`random_state=0`, and `LogisticRegression(C=1.0, solver="newton-cholesky", tol=1e-10,
max_iter=200)` (`nc`). It runs one cold fit, then warm fits, in one process.

The machine has 4 cores and 15 GB. **Threads: one** (OMP, OpenBLAS, MKL, vecLib and numexpr all
set to 1, as in `guide/studies.md`) unless a row says "default". Default means 4 OpenBLAS
threads, which on this 4-core machine is also `thread_limit(4)`.

### 1.1 The qualifying path on main

Main's ladder, from `ladder_main.out`, runs at default threads.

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

Main's work is elementwise einsums at memory bandwidth, so its times move little with the
thread count. Single-threaded readings agree:

* 20,000 x 20 with 3 folds took 36.4 s at one thread (`agq.out`) against 21.4 s at default
  threads;
* 8,000 x 20 with 10 folds took 90 s against 84.8 s (rev 1's `queue3.out`).

The blocker verdict below holds at either thread count. Main is not re-run single-threaded at
R0, where it would take hours.

`correction_unstable` is decided after the bias, so those calls pay the full cost. At 8,000 x 20
with 10 folds, 6.7 `(n, P)` arrays are **67 design copies**.

**Where the time goes** (cProfile, 2,000 x 20, 10 folds, 20.0 s):

* `jvp`: 1,443 calls, 11.3 s. Two full `information()` builds of P columns, because
  `truncation_refusal` calls `root_variance()` and `bias()` builds the information again.
* `second_directional`: 721 calls, 6.1 s.
* The rest: `rows`, the meat, the first-order `jvp` and the curve.

Each `jvp` and `second_directional` call writes an `(n, P)` array and loops over the F folds, so
the work is O(n P^2) = O(F^2 n r^2).

**Where the memory goes:**

* `rows`;
* the `(n, P)` directions and outputs;
* F `(n, d)` design copies;
* a few `(P, P)` matrices.

**Model and extrapolation.** Time t = c n P^2, with c between 1.7e-8 and 2.3e-8 s on every
two-arm cell. Memory is 6.6 to 8.4 `(n, P)` arrays.

| cell | P | time | memory above the input | against the criterion |
| --- | ---: | ---: | ---: | --- |
| R0, 100k x 100, 10 folds | 3,561 | about 7.4 h | about 20 GB (70 designs) | blocker |
| 1M x 100 | 3,561 | about 74 h | about 200 GB | blocker |
| 100k x 300, 10 folds | 10,521 | about 65 h | about 59 GB | blocker |

The P^2 law is measured up to P = 1,441.

### 1.2 The refusal path

`lbfgs` fits, at one thread. Main: `callq2.out` and `memq.out`. Head (rev 3): `callq3.out` and
`memq3.out`:

| cell | main: s, MB above, copies | head: s, MB above, copies |
| --- | --- | --- |
| 100k x 100, `score_not_zero` at fold 0 | 2.83 s, 1,064 MB, 3.74 | 0.46 s, 56 MB, 0.20 |
| 100k x 300 (part 3's cell) | 13.24 s, 3,062 MB, 3.64 | 2.55 s, 86 MB, 0.10 |

Bounds and keys are equal on both cells: 0.11457001731738617 and 0.174226331654843 at
100k x 300. Main's copies come from:

* `_design` (1);
* `information`'s `design[rows]` and its weighted product (2 of `n_train` rows);
* `matrix_rank`'s weighted copy and its SVD workspace;
* `score`'s `(n_train, K-1, d)` temporary.

The head refuses inside `_stacks`, in main's order: after fold 0's probabilities and score
pass, its `information` pass, `eigvalsh` and the factor. The engine is never built, so the
refusal does not pay for S_0 (rev 2 did).

### 1.3 The fit at one thread: the time lines

`fitq2.out` and `fit_A1_st.out`, one process per run, nothing else running:

| fit | cold | warm runs | warm median | line max(60 s, 0.5 x fit) |
| --- | ---: | --- | ---: | ---: |
| 100k x 100, two arms, 10 folds | 28.6 | 28.14, 28.11, 27.92 | 28.1 | 60 s |
| 100k x 100, three arms | 128.0, 130.9 | 129.93, 129.63, 130.13 | 129.9 | **65.0 s** |
| 100k x 300, two arms | 144.2, 143.2 | 143.78, 144.88, 144.45 | 144.5 | **72.2 s** |
| 100k x 100, 2,000 clusters (`id=`) | 28.3 | 28.56, 28.49, 28.67 | 28.6 | 60 s |
| 100k x 20 | 3.9 | 3.87, 4.03, 4.41 | 4.0 | 60 s |

The three-arm and p = 300 fits ran as two processes each (cold + 2 warm, then cold + 1 warm), so
that no process exceeded 10 minutes. The warm median is over the three warm runs.

## 2. Changes: the exact reformulation

**Notation.**

* Rows i have weights w_i (mean one) and, in the fixed-design tests, masses m_i (1 in
  production); W = sum_i m_i w_i.
* Fold k has:
  * design rows x_i (d columns);
  * coefficients theta_k ((K-1) x d, reference form);
  * probabilities g_i^(k) = softmax(0, theta_k x_i);
  * training mask tau_ik (through the `_training_mask` hook).
* k(i) is the fold that holds i as a test row, and r = (K-1) d.

The base rows are those of `_second_order`'s module docstring:

    u_{i,theta_k} = w_i tau_ik (e_{A_i} - g_i^(k))_{-0} (x) x_i
    u_{i,p}       = w_i (1{A_i = c} - p)                       (ATT, ATC)
    u_{i,nu}      = w_i (alpha_i(theta_{k(i)}, p)^2 - nu)

with the penalty -P_k theta_k on each theta_k block. Units c are rows, or clusters under `id=`.
b = d alpha / d g and e = d^2 alpha / d g^2, as `representer_derivatives` returns them.

### 2.1 A is block lower-triangular, so Q is block-arrowhead with Q_{theta,nu} = 0

In the order (theta_1 .. theta_F, p, nu), A = sum_i m_i grad u_i + grad pen has

    A_{theta_k theta_k} = -J_k,  J_k = sum_i m_i w_i tau_ik (diag(g_-0) - g_-0 g_-0') (x) x_i x_i' + P_k
    A_{nu theta_k} = rho_k',  rho_k = sum_{i: k(i) = k} m_i w_i 2 alpha_i (g_m (b_m - b.g))_{m >= 1} (x) x_i
    A_{nu p} = a = sum_i m_i w_i 2 alpha_i alpha_p,i,   A_pp = A_{nu nu} = -W,   every other block 0.

Main's `_q` returns Q = -((A - Pi)^{-1} + Pi), with Pi = blockdiag(N_k N_k') on the unidentified
directions. With M_k = (J_k + Pi_k)^{-1}:

    Q_{theta_k theta_k} = M_k - Pi_k,   Q_pp = Q_{nu nu} = 1/W,
    Q_{nu theta_k} = rho_k' M_k / W,    Q_{nu p} = a / W^2,   every other block 0.

**The head uses M_k for Q_kk, and the subtraction of Pi_k is unobservable by construction
(review m5).**

1. Let N_k span the null space of J_k. J_k is a sum over training rows of PSD terms
   Gamma_i (x) x_i x_i', and Gamma_i = diag(g) - g g' is positive definite for interior g. So
   v' J_k v = 0 forces (I (x) x_i') v = 0 on every training row with w_i > 0. Every null
   direction is therefore orthogonal to e_m (x) x_i for each training row i of fold k. A
   penalized J_k (L2 on every slope) has no null space: the intercept direction meets
   x_i' e_0 = 1.
2. Every vector that Q_kk or Q_{nu theta_k} multiplies is a sum of such terms:
   * the bracket's first-order and curvature terms, sums over training rows of
     (...) (x) x_i;
   * the penalty term, which is zero where N_k is not empty;
   * the meat S_kk and S_kp, built from training-row score units, centred or summed;
   * the first-order directions, d_c = Q Zt_c with Zt_c in the same span.

   So M_k v = (M_k - Pi_k) v and M_k S M_k = Q_kk S Q_kk on everything the bias reads.
3. rho_k itself, a sum over *test* rows, can have a null component, but it enters only as
   rho_k' M_k applied to vectors in that span.

Pi_k therefore enters only through M_k's invertibility. **Witness:** `compare2.py`'s
training-only null family adds a covariate that is zero on fold 0's training rows and not on its
test rows.

* There rho_0 . N / |rho_0| = 0.45 (ATE) and 0.32 (ATT).
* The head still matches main: point within 1.3e-15, every root coordinate, the curve and V_kk
  within 1.7e-15 (`compare2.out`).
* The mutation that reinstates main's M - Pi stays at 7.9e-16 on the null group, the same as no
  mutation (`mutations2.out`, "with-minus-Pi").

No test can pair with this subtraction, and the plan says so instead of listing a control. The
frozen oracle (section 4) keeps main's M - Pi, so W10b compares the head against it on both null
families.

### 2.2 Which coordinates any caller reads

| output | read by | in the new engine |
| --- | --- | --- |
| `bias().point` (beta_nu) | `_corrected`, the shipped correction; `test_omitted_variable_plugin_refusals.py` patches `PluginStack.bias` | yes |
| `bias().curve` | only `TestThePackageReadsTheStack` | kept (O(F r) per row) |
| `bias().root` | W11: `root[:2]`, `root[0]`, `root[-1]` | kept: beta_theta_k = M_k bracket_k through the factor |
| `root_variance()` | `truncation_refusal`, diagonal theta_k blocks only | replaced by the test-row forms (2.9); `Vkk` stays available to tests |
| `rows`, `jvp`, `second_directional`, `information`, `penalty_jacobian`, `penalty` | W10 only | not in the new engine; kept in the frozen oracle |
| `layout`, `root` (the base root) | `_parts`, `TestThePackageReadsTheStack`, `Design.truth` | kept |
| hooks `_assemble`, `_sandwich`, `_training_mask`, `_stacks_share` | M13-M19, `_parts` | kept, with block arguments (section 4) |

beta needs only the bracket blocks, and V only V_kk, V_kp and V_pp:

    beta_nu = sum_k Q_{nu theta_k} b_{theta_k} + Q_{nu p} b_p + b_nu / W,
    V_kk = M_k S_kk M_k,   V_kp = M_k S_kp / W,   V_pp = S_pp / W^2.

### 2.3 The meat

    S_kk = sum_c um_c Zt_{c,theta_k} Zt_{c,theta_k}',  S_kp = sum_c um_c Zt_{c,theta_k} Zt_{c,p},  S_pp = sum_c um_c Zt_{c,p}^2

* Unclustered, S_kk is the Gram of the training rows' score block, `z.T @ z` per row block.
  numpy calls BLAS syrk for an array times its own transpose, which halves the flops of a GEMM.
* Under clusters it is the Gram of the unit sums.

### 2.4 The first-order term

first = sum_i m_i grad u_i [d_{c(i)}] with d_c = Q Zt_c.

* **Rows are units and there are no strata** (production without `id=`): Zt_i = c_i (x) x_i with
  c_i = w_i tau_ik (e - g)_{-0}, so t_i,l = (Q Zt_i)^(l) . x_i = sum_m c_im x_i' M^(lm) x_i. The
  first-order term then needs only the per-row quadratic forms x_i' M^(lm) x_i.
* **Clusters and strata** keep rev 1's unit route: unit sums, then Zt M by GEMM, then back to rows.

In either case:

    first_{theta_k} = - sum_i m_i w_i tau_ik (dg_i[t_i])_{-0} (x) x_i,   dg_c = g_c (t_c - g.t)
    first_p  = - sum_i m_i w_i Zt_{c(i),p} / W
    first_nu =   sum_i m_i w_i (2 alpha_i (b_i . dg_i[t_i^(k(i))] + alpha_p,i d_{c,p}) - d_{c,nu})

### 2.5 The curvature as traces; the eigen loop goes, and what that changes

Main computes sum_c grad^2 Z_c[V] over the eigenpairs of V with lambda_j > 1e-13 lambda_max.
With every eigenvalue kept, that equals the trace sum_i m_i tr(grad^2 u_i V), which reads only
the blocks each row touches. With Omega_i[m,l] = x_i' V_kk^(m,l) x_i:

    E d^2 g_c   = g_c (Omega_cc - 2 (Omega g)_c + 2 g' Omega g - diag(Omega) . g)
    E dalpha^2  = beta_g' Omega beta_g + 2 alpha_p beta_g' omega + alpha_p^2 V_pp
    E d^2 alpha = b . E d^2 g + tr(e J_g Omega J_g') + 2 b_p' J_g omega + alpha_pp V_pp

Here omega_m = x_i' V_{k(i)p}^(m). There is no eigendecomposition of V.

**What changes, and where users can reach it (review M1).** Two effects separate main from the
exact trace.

1. Main's `eigh` of V loses relative accuracy on V's small eigenvalues. The error is of order
   eps x cond, and the fold condition number of J_k drives it.
2. Past about 13 decades the cutoff drops whole directions.

Production refuses `singular` above `CONDITION_LIMIT` = 1e10. The review's `cond.py` on
`cutoff.py`'s engine-level stacks gives fold conditions of 1.3e8 at s = 1e4, 1.2e9 at 3e4,
1.3e10 at 1e5 and 1.3e14 at 1e7. So **every s >= 1e5 in rev 1's table refuses before the engine
runs, on both commits**. That includes all of the 1.7e-2 to 0.19 deviations and the
"raw covariate in the 1e6-1e7 range" example: effect 2 is unreachable in production. Effect 1 is
reachable.

`proto3/scaled3.py` repeats the review's probe on the rev 3 production path: the wiring fit
with W1 scaled by s, C = inf, `newton-cholesky` with tol 1e-12, in sample and 5 folds, ATE and
ATT. It also prints each fit's largest fold condition. Results are in `scaled3.out` (rev 2's
`scaled2.py` table in `agq.out` is superseded: it predates the routing above 1e8):

| s | 1 | 1e2 | 1e3 | 1e4 | 3e4 | 6e4 | 1e5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| κ, in sample | 1.3 | 1.0e4 | 1.0e6 | 1.0e8 | 9.1e8 | 3.6e9 | 1.0e10: both `singular` |
| κ, 5 folds (largest fold) | 1.3 | 1.1e4 | 1.1e6 | 1.1e8 | 9.5e8 | 3.8e9 | 1.1e10: both `singular` |
| main against the head, correction, in sample ATE | 9.7e-15 | 1.3e-12 | 2.8e-10 | 5.2e-9 | 6.7e-8 | 9.5e-7 | |
| the same, in sample ATT | 9.4e-15 | 5.9e-12 | 6.1e-10 | 8.4e-8 | 2.0e-7 | 9.5e-7 | |
| the same, 5 folds ATE | 4.9e-16 | 3.7e-13 | 6.7e-12 | 8.3e-9 | 3.5e-8 | 6.2e-8 | |
| the same, 5 folds ATT | 3.6e-15 | 1.4e-13 | 1.2e-11 | 6.0e-9 | 3.7e-9 | 1.7e-7 | |
| main against the head, `psi_nu2`, in sample, worst of two | 8.2e-15 | 1.8e-12 | 2.8e-10 | 3.5e-15 | 3.5e-15 | 1.2e-15 | |
| the same, 5 folds, worst of two | 1.5e-15 | 7.0e-13 | 1.0e-10 | 5.2e-9 | 2.0e-15 | 2.5e-15 | |
| the head against its own s = 1 value, worst of the four | 0 | 5.5e-14 | 1.3e-13 | 1.4e-13 | 1.4e-13 | 1.4e-13 | |

Values are relative deviations: of the correction, and of `psi_nu2` to its largest entry. The
5-fold ATE correction reads 0.0858269119692999 on the head at every s from 3e4 to 6e4, and
within 1.4e-13 of it from s = 1. Main's reads 0.0858269089 at s = 3e4 and 0.0858269173 at
s = 6e4.

The head's correction is invariant to s within 1.4e-13 wherever both commits pass `_stacks`.
For the correction the head is the accurate side, because Cholesky factors and triangular
solves are covariant under a diagonal rescaling (2.9). Main's correction moves with the fold
condition, up to 9.5e-7 at s = 6e4.

`psi_nu2` is routed per fold (2.8). A fold with κ <= 1e8 forms the term from its Cholesky
factor, so up to 1e8 the term differs from main's by main's rounding error, as the correction
does. A fold above 1e8 forms the term from main's own `_pseudo_inverse`, so when every fold is
above 1e8 `psi_nu2` equals main's within 4e-15 (in sample from s = 1e4, 5 folds from s = 3e4).
The 5-fold fit at s = 1e4 is mixed: its largest fold is at 1.05e8, the others are below the
route, and the term reads 5.2e-9, main's error on those folds. So:

* **inside the contract's domain**, largest fold condition at most 1e4 (section 3), the head and
  main agree at rounding level (at most 5.9e-12 at κ = 1.01e4);
* **between 1e4 and 1e10**, the correction differs by main's own rounding error, c x eps x κ,
  measured at most 9.5e-7 and about 2e-5 at the limit with c = 10. `psi_nu2` does the same on
  folds up to 1e8 and equals main's on folds above it;
* **above 1e10**, both refuse.

Rev 1's 19% figures remain an engine-level fact (`proto/cutoff.py`) and an engine test, not a
production regime.

### 2.6 One shared design

Main builds `_design(fit, data.covariates)` once per fold: F full `(n, d)` copies, 2.8 GB at
100k x 100 with 10 folds. The head holds none.

* `LogisticStack.design` becomes a `FoldDesign(fit, covariates)` with `shape`.
  `design[rows]` returns `_design(fit, covariates[rows])`.
* `np.asarray(design)`, and any tuple index such as `design[:, [j]]`, materializes the whole
  `(n, d)` design through `__array__`. Production never does this. The limits suite's
  finite-difference helpers do it on 200-row fits.
* Contiguous blocks are sliced, not fancy-indexed: a view, then one `column_stack` copy.
* A block's values equal main's full-design rows bit for bit, because every step is elementwise.
* The M11 patch of `_design` still acts.

### 2.7 Clusters, mass and strata, complex inputs

As rev 1:

* **Clusters:** rows are sorted by cluster code and blocks cut on cluster boundaries, with
  `reduceat` and `repeat`. A block holds at least one whole cluster.
* **mass and strata:** test-only arguments. Strata means come from a pre-pass. Clusters combined
  with strata are refused.
* **Complex-step and central-difference witnesses** stay on the frozen oracle. The new engine is
  tied to the oracle by direct comparison.

Clusters and strata use the unit route of 2.4, which runs a GEMM against M_k (rebuilt per fold as
W W') over every row. The clustered R0 cell measures that route (section 2.10).

### 2.8 `_stacks`, the term and the engine, in main's order

Main computes, per fold:

* `matrix_rank` of a weighted `(n_train, d)` copy, **even under an L2 penalty, where it is never
  read**;
* the information over `(n_train, d)` copies;
* `_pseudo_inverse` (one eigh), then a second eigh of the same matrix for the null vectors.

The head keeps main's three stages and their boundaries, because main's mutation tests patch
those boundaries (2.12):

1. **`_stacks(fits, nuisance, data)`** runs per fold, in fold order, with main's checks and
   texts:
   * one pass over every row gives the probabilities (`(n, K)`, main's
     `LogisticStack.probabilities`) and the training-row score sum;
   * `stack.information(train, weights)` gives J_k (2.12);
   * the rank, the condition, the score check, `singular` and `mismatch` come next.

   It returns main's `_FoldStack` list. Each fold also records the information, the factor, and
   the `LogisticStack` and `train` objects that J_k was formed with.
2. **The term** (`plugin_mechanism_term`): one pass over each fold's test rows gives the
   gradient, as an axis-0 sum carried across blocks. That is bit for bit main's order
   (`term_bits.py`). Then `direction = fold.inverse @ gradient`. The training-row part rides on
   the engine's pass 2, through a `TermRider`. When the call refuses before pass 2, or a patched
   `bias` skips it, the rider runs its own term pass.
3. **The engine** (`_engine`, after `_stacks` returns): pass 1 (S_kk, S_kp, rho_k, own g),
   dense, test rows, pass 2 (2.10).

Details:

* **Rank (D2):** skipped under L2, which gives the same decision bit for bit. Unpenalized, it
  uses the rank of sqrt(W) X_train from a row-blocked Householder QR, with main's tolerance
  s_max max(n_train, d) eps. `rank.py`: 14 of 14 designs agree; the Gram rank agrees on 9.
* **Condition first (R2-M2, R2-n1).** `eigvalsh` of the symmetrized J_k gives κ.
  * When the expected rank is full and κ <= `ROUTE_LIMIT` = 1e8, the inverse comes from one
    Cholesky J_k = C C' and C^{-1}, shared with the engine's factor (2.9). Main's pseudo-inverse
    equals it there. The condition and the count above `_RANK_CUTOFF` come from those
    eigenvalues. `diag(M_k)` for the score check is the column sum of (C^{-1})^2.
  * Otherwise (κ > 1e8, deficient rank, or a failed Cholesky), the fold calls main's own
    `_pseudo_inverse` and main's eigh for the null vectors. Then the score check, `singular`
    and their texts are main's, value for value.
  * So a decision can differ only if `eigvalsh` and `eigh` disagree about whether κ is above
    1e8 when the true value is near 1e10 or 1e12. Both are backward stable, and their relative
    error in κ is about eps x κ, about 1e-8 there. So they cannot disagree by a factor of 100.
  * Review 2's separated fit (κ = 2.3e133) now refuses `singular` with main's text
    (`sing3.py`, gate cell C7). In `scaled3.out`, every s >= 1e4 (κ >= 1e8) takes main's route,
    and there `psi_nu2` equals main's within 4e-15.
* **Shared J (D3).** The engine takes J_k and its factor from the fold only when the fold is
  the one `_stacks` built: the same `LogisticStack` object and the same `train` object (R3-m2).
  The stack carries theta, the probabilities, the design and the penalty, so any `replace` of
  it, or of `train`, counts as an edit. A fold edited after `_stacks` returns (M3, M10, or a
  wrapper that shifts theta) gets its J_k again from `fold.stack.information`, as main's
  engine forms its own A from the folds it receives.
* **Rows read in order.** `information` reads the training rows as contiguous slices of the
  design plus a mask when the indices increase, and gathers them only otherwise. A first rev 3
  run that gathered every block in Fortran order took A1 to 17.2 s (`callq3_gather.out`).
* **Release after dense.** The engine drops each fold's J_k and factor once its dense work is
  done, and the term drops the fold list once the engine is built. The peak then holds F pairs
  only while `_stacks` returns (2.10).
* **One penalty matrix.** Main builds a dense (r, r) `_penalty_matrix` for every fold. The head
  builds one for each distinct (penalty, C, intercept, d), through `_penalty_matrix` (the M5
  seam), and the folds share it read-only. At p = 300 the F copies were 89 MB. Sharing took
  the 100k x 300 refusal cell from 0.26 copy to 0.13 in rev 2 (`memq_first.out` against
  `memq.out`).
* **Refusal order is main's:**
  1. `_stacks`' checks, in fold order;
  2. clipped rows and the margin, inside `truncation_refusal`;
  3. the correction.

  The engine is lazy. `truncation_refusal` returns on clipped rows before touching it. The
  margin check runs the engine's pass 1, dense work and test rows. Only `bias()` runs pass 2.
  A refusal at fold k of `_stacks` costs that fold's probability pass and information pass.
* **Numpy's BLAS only.** `scipy.linalg.blas` and `scipy.linalg.solve_triangular` link a second
  OpenBLAS (`scipy.libs/libscipy_openblas`, besides `numpy.libs/libscipy_openblas64_`).
  Alternating calls between the two at default threads made the calls twice slower than at one
  thread (`callq_scipyblas.out`: R0 two-arm 21.3 s against 14.7 s; three-arm 87.7 s against
  44.8 s). The head uses `a.T @ a` (numpy's syrk) and `np.linalg.solve` on C. A comment in the
  code says why.

### 2.9 The joint factor: one GEMM per block gives both quadratic forms

Per fold, after pass 1:

    J_k + Pi_k = C C'               (Cholesky; Pi_k = 0 at full rank, C shared with 2.8)
    G = C^{-1} S_kk C^{-T} = U diag(lam) U'      (eigh of an (r, r) matrix)
    W_k = C^{-T} U:   M_k = W_k W_k',   V_kk = M_k S_kk M_k = W_k diag(lam) W_k'.

For a row block, Y_m = X_B W_k^(m), where W_k^(m) is the d rows of block m, for m < K - 1. Then:

    x_i' M^(ml) x_i = sum_j Y_m[i,j] Y_l[i,j],     x_i' V^(ml) x_i = sum_j lam_j Y_m[i,j] Y_l[i,j].

That is one `(B, d) @ (d, (K-1) r)` GEMM per block, 2 B r^2 flops, for both families of forms.
Rev 2's intermediate step formed them directly as 4 B d^2 (K = 2) and 12 B d^2 (K = 3).

**Accuracy.** Under a diagonal rescaling of the covariates D:

* J -> D J D and S -> D S D;
* C -> D C and C^{-1} -> C^{-1} D^{-1};
* G = C^{-1} S C^{-T} is unchanged, and so are Y and every form.

G is the generalized eigenproblem of (S_kk, J_k). It is near the identity when the model is well
specified, and its conditioning does not depend on covariate scale. That is why the head's
correction is scale-invariant on the production path (2.5), where main's eigen route is not.

The engine keeps W_k (r x r) and lam per fold, plus r-vectors: one (r, r) matrix per fold,
against rev 1's two. The test-row pass uses the same factor for its forms.

### 2.10 Passes, complexity and the prototype at scale

Per fold:

1. **`_stacks`** (2.8):
   * the probability and score pass over all rows (GEMV);
   * `LogisticStack.information` over the training rows (syrk);
   * eigvalsh, then Cholesky and C^{-1}.
2. **The term's gradient** over the test rows (GEMV), and the direction.
3. **Engine pass 1** over all rows: S_kk by syrk on the training rows; S_kp, rho_k and the
   own-fold g by GEMV.
4. **Dense:** G, eigh(G), W_k; V_kp and Q_{nu theta_k}.
5. **Test-row pass:** Y on the fold's test rows gives Omega and omega for the truncation check
   (SE^2 = c' Omega c) and for the nu row's curvature.
6. **Pass 2:**
   * row-local case: the rows with tau != 0 only; Y gives the forms of M and V; GEMVs give
     t_i, the curve, d_nu and the term's training-row part;
   * unit route: every row.

The mechanism term's training-row part rides on pass 2. When the engine refuses or does not run,
a separate term-only pass forms it.

The flops are rev 2's. What rev 3 adds is design building: five passes per fold build design
blocks (probabilities, information, the gradient's test rows, engine pass 1, pass 2) where rev 2
had three. The extra two cost about 14% at 30k x 100: 5.59 s against rev 2's 4.91 s, on the same
machine with nothing else running. That is the price of keeping the seams (2.12).

Flops per fold, in units of n d^2, with n_train = 0.9 n and row-local units:

| piece | K = 2 | K = 3 | rev 1, K = 2 | rev 1, K = 3 |
| --- | ---: | ---: | ---: | ---: |
| `_stacks` J | 0.9 (shared) | 3.6 (shared) | 1.8 | 5.4 |
| engine J | 0 | 0 | 1.8 | 5.4 |
| S_kk | 0.9 | 3.6 | 1.8 | 8 |
| forms on training rows | 1.8 | 7.2 | 3.8 (Q and V, all rows) | 16 |
| test-row forms | 0.2 | 0.8 | 0.2 | 1.6 |
| **total** | **3.8** | **15.2** | 9.4 | 36 |

Fixed costs per fold are an eigvalsh, a Cholesky, a triangular solve, G and an eigh, all
O(r^3).

| piece | main | new |
| --- | --- | --- |
| designs held | F (n, d) | none |
| `_stacks` rank | SVD of an (n_train, d) copy, always | skipped under L2; row-blocked QR otherwise |
| `_stacks` and pass 1 | O(n r^2) with (n_train, d) and (n_train, r) copies | one pass, O(n r^2), block temporaries |
| eigen work per fold | 2 eigh, O(r^3) | eigvalsh + Cholesky + eigh(G) (eigh twice if rank-deficient) |
| A (Jacobian) | P `jvp` calls, twice: O(F^2 n r^2) | shared J_k, rho_k |
| Q | dense inverse O(P^3) | Cholesky and one triangular solve per fold |
| first order and curvature | `jvp` on (n, P); eigh O(P^3) and P `second_directional` | one GEMM per block: O(n r^2) per fold |
| **time** | O(F^2 n r^2) elementwise + O(F^3 r^3) | **O(F n r^2 + F r^3)**, GEMM- and syrk-bound |
| **memory above the input** | about 7 n P floats + F n d | **O(F r^2 + n (F K + K^2) + B r)** |

The memory formula answers n1. F r^2 is one factor per fold. n F K is the F probability arrays
`_stacks` keeps, as on main. n K^2 is the test-row forms Omega. B r is the block temporaries,
with B = max(256, 8 MiB / (8 r)). A 16 MiB budget saved 6% of the time at three arms and cost
more peak memory, so the plan keeps 8 MiB.

**O(F n r^2) is this estimator's floor.** For every training row and fold, the bias needs
quadratic forms of the row's predictor under that fold's M_k and V_k. Contracting the third
moment tensor sum_i a_i x_i (x) x_i (x) x_i instead costs d^3 memory. The forms are the order of
one Newton step of the treatment model per fold. At K = 2 the head's 3.8 n d^2 per fold is
about 2 syrk-equivalents above the information that `_stacks` builds anyway.

**The prototype at scale** (rev 3: `callq3.out` times, warm medians; `memq3.out` memory). All cells use
the harness law with `nc` and 10 folds.

| cell | n x p, d | K | call, warm median s | line s | copies (MB above) | VmHWM copies | default threads s (ratio) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 R0 | 100k x 100, 356 | 2 | **16.0** (16.69, 15.87, 16.04) | 60 | 0.52 (148) | 0.54 | 9.5 (0.59) |
| A2 R0 | 100k x 100, 356 | 3 | **46.2** (46.41, 46.24, 43.42) | 65.0 | 0.90 (257) | 0.90 | 24.2 (0.52) |
| A3 | 10k x 100 | 2 | 1.73 |  | 2.77 (79) | 2.77 |  |
| A3 | 30k x 100 | 2 | 4.56 |  | 1.19 (102) | 1.18 |  |
| A3 | 300k x 100 | 2 | 49.6 |  | 0.37 (320) | 0.40 |  |
| A4 | 100k x 20, 72 | 2 | 2.43 |  | 2.27 (131) | 2.27 |  |
| A4 | 100k x 300, 1,052 | 2 | **90.0** (90.04, 90.72, 87.0) | 72.2 now; 144.5 under D4 | 0.44 (370) | 0.44 | 44.4 (0.49) |
| A5 clustered | 100k x 100, 2,000 clusters | 2 | **27.4** (27.15, 27.37, 28.17) | 60 | 0.62 (176) | 0.64 |  |

Fits for the lines are in 1.3. Rev 1's design at one thread, for comparison (`agq.out`, one cold
call each): A1 39.5 s and 0.77 copy; A2 103.3 s and 1.51 copies, against the 65.0 s line.

Growth and extrapolation:

* **n:** the fitted exponent of time over the four ladder cells is **0.99** (line 1.3). The
  least-squares line of peak on n is 72 MB + 0.82 KB per row, so
  **894 MB at 1M x 100** (line 8 GB).
* **p:** over (20, 100, 300) the fitted exponent is **1.32** (1.33 against d) (line
  1.5). Locally it is 1.17 from 20 to 100 and 1.57 from 100 to 300; the asymptotic law
  is r^2. The fit's own exponent from 100 to 300 is 1.49 (section 1.3).
* The highest copy counts are at small n and small d: 2.77 at 10k x 100 and
  2.27 at 100k x 20. There the fixed part dominates: the F (n, K) probability arrays,
  the (n, K, K) test-row forms, and n-vectors, about 60 MB at n = 100k. All are far under 8
  copies and 3 GB.

**Against rev 2.** The seams cost two more design passes per fold (2.12). Against rev 2's
readings (`callq2.out`, `finq.out`, `finq3.out`) the rev 3 times are 1.15 x at A1,
1.07 x at A2, 1.04 x at A4, 1.03 x at A5 and
1.10 x at 300k; at 10k and 30k they are 1.02 x and
0.87 x, inside the spread between queues. The copies rise by 0.01 to 0.22 against
rev 2 (A1 0.48 to 0.52, A2 0.80 to 0.90, 30k 0.97 to 1.19, p = 300 0.30 to 0.44):
`_stacks` returns all F folds, each holding J_k and its factor, before the engine runs. That is
2 F r^2 floats, 177 MB at p = 300. The engine releases each fold's pair after its dense work
(2.8), which took p = 300 from 0.49 copy to 0.44 and A1 from 0.60 to 0.52.
Every cell stays far inside its line.

Provenance (n3). Every copy count is a `memq3.out` reading on the final prototype
(`proto3/stream3.py`, which reuses `proto2/blockstack3.py`), one measured call after the import
warm-up, at one thread. Every time is a warm median of 3 from `callq3.out`: one process per cell,
nothing else running, the final code. Two earlier rev 3 runs are kept and not used:
`callq3_gather.out`, whose `information` gathered the training rows in Fortran order (A1
17.2 s, replaced by the contiguous-slice reader of 2.8), and `memq3_retained.out`, taken before
the per-fold release (A1 0.60 copy, p = 300 0.49). Rev 2's readings stay in `proto2/`.

**Where A4's time goes** (`callq3.out` sections, the warm runs; `floor.py` for the BLAS rates):

* `_stacks`: the probabilities and score pass, the `information` pass, `eigvalsh` and the
  factor, about 25 s. The gradient, 1.6 s. The engine's pass 1, dense work and test rows,
  about 29 s. Pass 2, about 33 s.
* On one thread this machine runs a (997, 1,052) block syrk at 66 GFLOP/s and its GEMM at
  74 GFLOP/s. At those rates, ten folds of two syrk, the pass-2 GEMM, the test-row GEMM and the
  dense work (0.47 s a fold at r = 1,052) take **64.6 s**, as in rev 2. Rev 3 adds one
  `eigvalsh` per fold, 0.10 s at r = 1,052, so about 1 s.
* The other 24 s are elementwise work on (B, d) and (B, r) blocks: the design block,
  the training-row selection, the weighted copies fed to syrk, the softmax, and the row forms
  from Y. Rev 2 spent 22 s there. The seams add two design passes per fold, which is the
  difference.
* The audit's line is 72.2 s. It leaves about 6.6 s for that work over ten folds of
  100k x 1,052. Fusing the row-form work (one product Y o Y, then one GEMM with [1, lambda])
  could plausibly halve the elementwise time. That gives an *estimate* of about 78 s, not a
  measured figure, and still over 72.2 s. So the plan does not claim that a cut reaches the
  line, and it asks D4.

### 2.11 Verified agreement

* **Engine on the unit test's stacks** (`compare2.out`). Each engine the unit test builds is
  rebuilt as `BlockStack3`, with block size 1 and 7 on W10. The point, every root coordinate,
  the curve and each V_kk agree on **88 cases, worst 1.1e-14**:
  * W10's 32 random stacks, with and without clusters, at two block sizes;
  * the nine W12 laws at `LAW_ROWS`, and the same laws 0.1 off their coefficients;
  * the known ATE;
  * Cox-Snell at m = 400;
  * the random design at n = 1e7;
  * the duplicate-column and training-only null families (ATE, ATT).
* **Whole path, main against the head.** The table is rev 2's head against main
  (`compare_stream2.py`, `compare_keys.py`; `agq.out`, `agq_redo.out`, single-threaded). Rev 3
  is checked in `compare3.out`:
  * directly against main on the small cells, the clustered cell and C7;
  * against rev 2 on the pickled cells. There every key and every refusal text is equal, with
    corrections within 6.3e-16 and `psi_nu2` within 5.7e-15. By the triangle inequality, rev 3
    is within 1.5e-14 of main on the corrections and 4.0e-14 on `psi_nu2`.

| cell | fit | key | refusal, main / head | correction (main's value) | `psi_nu2` | nu2 | main s | head s |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| C4 | 2k x 20, in sample | ate | none / none | 4.3e-15 (0.09445) | 6.9e-14 | 0 | 0.21 | 0.01 |
| C2 | 20k x 20, 3 folds | ate | none / none | 1.4e-15 (0.08215) | 7.1e-14 | 0 | 23.0 | 0.16 |
| C1 | 8k x 20, 10 folds | ate | none / none | 2.8e-15 (0.15752) | 1.0e-14 | 0 | 98.0 | 0.20 |
| C3 | 4k x 20, three arms, 10 folds | ate[1.0 vs 0.0] | `truncation_active` / same | - | 3.1e-15 | 0 | 45.9 | 0.15 |
| C3 | | ate[2.0 vs 0.0] | `correction_unstable` / same | - | 8.2e-15 | 0 | 158.8 | 0.25 |
| C5 | 20k x 20, three arms, 3 folds | ate[1.0 vs 0.0] | none / none | 2.1e-16 (0.26624) | 6.8e-15 | 0 | 90.5 | 0.35 |
| C5 | | ate[2.0 vs 0.0] | none / none | 2.5e-15 (0.26352) | 6.3e-15 | 0 | 95.3 | 0.30 |
| C5 | | att[1.0 vs 0.0] | none / none | 1.3e-14 (0.29198) | 1.0e-14 | 5.3e-16 | 89.7 | 0.28 |
| C5 | | att[2.0 vs 0.0] | none / none | 4.6e-15 (0.28032) | 3.4e-14 | 1.3e-16 | 96.3 | 0.31 |
| C5 | | atc[1.0 vs 0.0] | none / none | 2.9e-15 (0.24509) | 9.6e-15 | 1.3e-16 | 95.7 | 0.35 |
| C5 | | atc[2.0 vs 0.0] | none / none | 1.4e-14 (0.22792) | 2.3e-14 | 4.1e-16 | 95.2 | 0.26 |
| C6 | 8k x 20, 10 folds, `C=np.inf`, rank 72 of 73 | ate | none / none | 7.3e-16 (0.19069) | 3.4e-14 | 2.1e-16 | 98.1 | 0.40 |
| C6 | | att | none / none | 5.2e-15 (0.27681) | 1.5e-14 | 3.9e-16 | 95.6 | 0.33 |
| C6 | | atc | none / none | 3.6e-15 (0.29021) | 7.2e-15 | 1.9e-16 | 97.8 | 0.36 |

The small cells (`compare_stream2.py`, `cs3_small.out`) are the unit test's wiring fit
(in sample and 2 folds, ATE and ATT), three `cell_fit` cells (two `truncation_active`), and
fits with 2 and 5 folds (`correction_unstable`) and 2k x 100 with 10 folds (`truncation_active`).
All of them have equal keys, corrections within 9.4e-14 and `psi_nu2` within 6.9e-14, on rev 2
and on rev 3 (`compare3.out`, directly against main).

Rev 3 adds three cells against main (`compare3.out`). Each has the same key and the same whole
refusal text on both commits:

* **C7 (R2-M2):** `test_singular`'s separated fit, `LogisticRegression(C=1e12, tol=1e-14)`.
  Both commits refuse `singular`, at condition number 2.3e+133.
* **The clustered cell:** 4k x 20, 5 folds, 400 clusters. Both refuse `correction_unstable`,
  and `psi_nu2` is within 6.7e-14.
* **Refusal texts:** they are compared whole on every cell, not only the keys (R2-m2).

The largest fold condition κ on the pickled cells is 993 (C4), 2.6e3 (C2), 2.1e3 (C1), 5.9e3 (C3),
8.8e3 (C5) and 6.4e3 (C6), so every cell is inside the κ <= 1e4 domain (`kappa.py`). C5 is
the closest, at 0.88 of the edge. Every row
was run on the final code. C1, C2 and C4 come from `agq_redo.out`. One key each of C3, C5 and C6
was re-run on the final code in `finq.out`, and all agree to the digits shown. Main's times are
single-threaded, but other probes were running at the same time, so they are not judged except
for "head <= main".

### 2.12 Main's seams, kept (R2-M1, R2-m2)

Rev 2 fused `_stacks` with the engine's pass 1 and formed J_k outside
`LogisticStack.information`. Review 2 ran the four plug-in modules with rev 2 installed and found
six mutation controls blind, plus two text and seam failures. Rev 3 keeps every seam that an
existing test patches. The shipped code keeps these names and signatures in
`_mechanism_stack.py` and `_second_order.py`. The prototype reaches the same seams by installing
them (`stream3.install`).

| seam (main's name and signature) | what the head routes through it | mutations and tests that patch it |
| --- | --- | --- |
| `LogisticStack.information(self, rows, weights)` | J_k for `_stacks` (the score check and the inverse) and, shared, for the engine. It is streamed in row blocks and is the only code that forms J_k | M2, M7, M9; W6 calls it directly |
| `_stacks(fits, nuisance, data)`, returning `_FoldStack`s | the term and `_engine` read the returned folds. An edited fold (another `LogisticStack` or `train` object) makes the engine form J_k again through `information` | M3 (`train=test`), M10 (zero penalty), the theta-edit control (R3-m2) |
| `_engine(result, parameter, arms, folds, *, known=None)`, returning a `PluginStack` | the term and `truncation_refusal` get the engine from it | `elements_and_engine`'s spy (the curve and point tests) |
| `PluginStack.bias(self)`, returning `SecondOrderBias(point, curve, root)` | `_corrected` takes `engine.bias().point`. The engine class stays `PluginStack`, rewritten in place | `test_a_correction_beyond_the_moment_is_nonpositive` |
| `truncation_refusal(clipped, columns, bounds, engine)` | called by `plugin_mechanism_term` through the module; the SE comes from the engine's test-row forms | M20 |
| `_penalty_matrix`, `_reference_form`, `_softmax_reference`, `_design`, `representer_g_derivative`, `ROOT_TOLERANCE`, `Propensity.truncate`, `_conditioning_share_influence` | all looked up through their modules at call time | M4, M5 (both), M6, M8, M11 |
| `_second_order._training_mask` | the engine's training mask | M18 |
| refusal texts | main's, verbatim, every clause | `test_treatment_design` and every text assertion |

**Floors** (`floors3.py`, `floors3.out`). Each mutation is the test's own patch, run on main and
with the head installed, in one process. Each cell gives the smallest deviation over the
mutation's failing witness set, against its floor, then the largest deviation over its passing
set, against its tolerance.

| mutation | seam | failing set: floor, main, head | passing set: tolerance, main, head |
| --- | --- | --- | --- |
| M1 drop the term | `ov.plugin_mechanism_term` | W1-W3 exact 3.7: 3.731, 3.731; W5 jackknife 0.8: 0.8264, 0.8264 | W9 1e-9: 9.9e-14, 9.9e-14 |
| M2 unweighted information | `LogisticStack.information` | W1w 0.02: 0.0233, 0.0233; W5 0.009: 0.009111, 0.009111 | W1 1e-9: 1.1e-13, 8.9e-14 |
| M3 score on the test rows | `_stacks` fold list | cross-fit W5 0.7: 0.786, 0.786 | in sample 1e-6: 2.2e-10, 2.2e-10 |
| M4 derivative on clipped cells | `Propensity.truncate` | W4 3.2: 3.28, 3.28; W5 clipped 2.4: 2.442, 2.442 | W1 1e-9: 1.1e-13, 8.9e-14 |
| M6 no share term | `_conditioning_share_influence` | 7.5: 7.503, 7.503 | 1e-9: 6.8e-14, 7.6e-14 |
| M7 scaled mean information | `LogisticStack.information` | cross-fit W5 0.19: 0.1917, 0.1917 | in sample 1e-6: 2.2e-10, 2.2e-10 |
| M8 reference column frozen | `representer_g_derivative` | W1 3.7: 3.731, 3.731 | W1 ey1 1e-9: 4.8e-14, 1.8e-14 |
| M9 information without the penalty | `LogisticStack.information` | W1r 4.8e-3: 0.004843, 0.004843; ridge W5 0.039: 0.03973, 0.03973 | W1 1e-9: 1.1e-13, 8.9e-14 |
| M10 penalty dropped from the folds | `_stacks` fold list | ridge W5 3.6e-3: 0.003676, 0.003676 | binary 1e-6: 6.1e-10, 6.1e-10 |
| M20 clipping ignored | `truncation_refusal` | the cell fit with bounds (0.3, 0.7): `truncation_active` unmutated on both; no refusal under the mutation on both, as the test asserts | |

**Theta-edit control (R3-m2; `floors31.out`).** A `_stacks` wrapper shifts every fold's theta by
0.05 and recomputes its probabilities, keeping the `train` and `penalty` objects. This is
review 3's `stale.py`. On the wiring fit, in sample and 5 folds, ATE and ATT, the head equals
main within 1.2e-14 relative. Under rev 3's narrower key (train and penalty only;
`floors31_oldkey.out`) the head reads a stale J_k and misses main by 3.2e-2 to 7.4e-2, so the
control has teeth. The PR adds it to the limits suite's mutation tests with a 1e-9 tolerance.
Rev 3.1's floors are otherwise identical to `floors3.out`.

M5 (both tests), M11 and M12 run in the suite as written and pass on the head. `floors3.py` does
not re-measure them, because their seams (`_penalty_matrix`, `_reference_form` with
`_softmax_reference`, `_design`, `ov.plugin_mechanism_term`) are reached the same way on both
commits.

The failing minima are equal on main and the head to four digits. Each mutation acts on the
mechanism term, which both commits form from the same mutated quantity. Under M2, M7 and M9 the
head's correction moves too, because the engine shares J_k (D3). No witness reads the
correction, so no floor changes.

**The whole suite** (`suite3.out`):

* run with `headplug3.py` installed: `test_omitted_variable_plugin_limits.py`,
  `_second_order.py`, `_refusals.py` and `_design.py`, **504 passed, 0 failed**, in 12 s on 4
  workers;
* rev 2 under review 2's `headplug.py`, on the same four modules: 17 failed and 487 passed.
  Review 2 reported 8 failures in 395 on its own selection. The 17 are:
  * the five limits mutations M2, M3, M7, M9 and M10;
  * M20;
  * the eight curve and point tests, which need `_engine` to return the engine;
  * `test_singular`, `test_treatment_design` and the `PluginStack.bias` patch test;
* main with no plugin: 504 passed.

The PR runs the same four modules against the shipped code, with no plugin.

## 3. Results contract

The rule is "results do not change unless the change is a correctness fix". The change reorders
floating-point sums: block syrk and GEMM for elementwise loops, F Cholesky factors for one dense
inverse, a factor and a trace for an eigen sum. **The contract's domain is a checkable quantity
(M1): κ, the largest fold condition number of J_k**, the number main's `_stacks` already computes
for `CONDITION_LIMIT`.

1. **κ <= 1e4: rounding.** Every reported float agrees with main within relative 1e-10 of its
   own magnitude, `psi_nu2` relative to its largest entry. The reported floats are
   `nu2_correction`, the corrected `nu2`, every entry of `psi_nu2`, the bound ends and limits,
   `rv` and `rva`. Every refusal key and count is equal.
   * Measured: worst 9.4e-14 on the corrections and 7.1e-14 on `psi_nu2` on the agreement
     cells (2.11), whose κ is at most 8.8e3.
   * **Why 1e4 (R2-M3).** Main's deviation from the head is c x eps x κ. `scaled3.out` repeats
     review 2's ladder on rev 3:

     | s | 1e2 | 2e2 | 3e2 | 4e2 | 1e3 |
     | --- | ---: | ---: | ---: | ---: | ---: |
     | κ, in sample | 1.01e4 | 4.06e4 | 9.13e4 | 1.62e5 | 1.01e6 |
     | correction, in sample ATT | 5.9e-12 | 4.8e-11 | **1.3e-10** | 3.5e-10 | 6.1e-10 |
     | correction, in sample ATE | 1.3e-12 | 5.9e-12 | 7.1e-12 | 1.0e-10 | 2.8e-10 |
     | correction, 5 folds, worst | 3.7e-13 | 3.0e-12 | 2.8e-12 | 7.3e-12 | 1.2e-11 |
     | `psi_nu2`, worst | 1.8e-12 | 1.2e-11 | 2.0e-11 | 3.4e-11 | 2.8e-10 |
     | c = deviation / (eps κ), worst | 2.6 | 5.4 | 6.5 | 9.8 | 2.7 |

     At κ = 9.1e4 the 1e-10 line fails, as review 2 found. At κ <= 1e4 the worst reading is
     5.9e-12, a margin of 17. With the worst c measured over κ >= 1e4, 9.8, the bound
     at κ = 1e4 is 2.2e-11. c depends on the design, and this is a two-covariate fit. So the
     edge is a measured one, not a proof, and the replay witness asserts it on the study's own
     fits.
   * Discrete decisions are threshold comparisons of these values: `correction_unstable`,
     `corrected_nonpositive`, the margin, `ROOT_TOLERANCE`, `CONDITION_LIMIT`,
     `MISMATCH_TOLERANCE` and the rank. A flip needs the statistic within about 1e-10 relative
     of its threshold. The contract says so, and the replay witness checks the study's fits.
   * **Eigenvalues from a different LAPACK driver (R2-n1).** The head's κ and count come from
     `eigvalsh`, and main's from `eigh`. Their last digits can differ. Below 1e8 that cannot
     move `CONDITION_LIMIT` (1e10) or the rank count (`_RANK_CUTOFF` = 1e-12). Above 1e8 the
     head uses main's `_pseudo_inverse` itself (2.8). So this source is named, and it is
     closed by construction.
   * The tests compare to tolerances, never bits.
2. **1e4 < κ <= 1e10: main's rounding error.** The correction differs by main's own error,
   c x eps x κ: c measured at most 9.8 over κ >= 1e4, and the reading at most 9.5e-7 at
   κ = 3.7e9. (At s = 1, κ is about 1.3 and `scaled3.out` prints c = 12.4 and 34.2; there c is
   rounding noise divided by eps, not a measure of the trend.) With c = 10, the bound at the
   limit is about 2e-5. For the correction the head is the accurate side.
   * `psi_nu2` behaves the same up to κ = 1e8.
   * Above 1e8 the head forms the term from main's own pseudo-inverse (2.8). So `psi_nu2`
     equals main's within 4e-15 when every fold is above 1e8 (`scaled3.out`), and only the
     correction moves. The routing is per fold: a fit with folds on both sides reads main's
     rounding error on the folds below 1e8 (5.2e-9 on the 5-fold fit at s = 1e4, 2.5).
   * **Witness:** the production-path invariance test of section 4. This is decision D1,
     restated at its reachable size.
3. **κ > 1e10:** both commits refuse `singular`. No value is reported.

**Registered evidence that reads the plug-in path:**

| evidence | reads | moves? |
| --- | --- | --- |
| `tests/canonical/omitted_variable_bound_plugin` (`omitted-variable-bound-plugin-se`; 8 scenarios, n = 1,000, in sample or 5 folds, `make_linear_ate` covariates on the N(0, 1) scale, d <= 4, 10,000 replicates; `LogisticRegression(C=np.inf, max_iter=2000)` on 7 of 8) | the whole path | rounding only: its fits have κ inside 1e4. The replay witness records κ per fit and asserts it; a fit above 1e4 fails the witness rather than widening the tolerance |
| `tests/canonical/asymmetric-refit/omitted-variable-bound-plugin-se/` (`capture.json`; `refits.csv`, 1,920 refit rows of the plug-in limits with a `replay` column) | the limits | no. These are committed records of a capture run, which no fast test refits. A future capture replays at `REPLAY_TOLERANCE` = 1e-9 x max(1, abs(committed)) (`band_rerun.py`), looser than this contract |
| `tests/diagnostics/x26_crossfit_bias` (atol 1e-9) and `x26_red_cells` (rtol 1e-9) | the corrected nu2, its SE, refusals | no: standing replay witnesses, which must pass unchanged |
| `omitted_variable_bound`, `ovb_limit_coverage` | `nu2_estimator="auto"` (doubly robust) | not on this path |
| `docs/user-guide/sensitivity.md`, tutorial notebooks | print only, or do not call the plug-in | no |

**`VERIFICATION_BUDGETS` (m4).** `omitted-variable-bound-plugin-se` is listed with stride 7
(`tests/studies/evidence/verification.py`). The fast tier recomputes a declared subset of its
cells from committed rows. The `verification` CI job recomputes every cell when the study's
modules change, so the handoff should expect that job to run. It reads committed rows, so this
change cannot move it.

**Study disposition: "study moved: none"**, on two pieces of evidence the PR commits.

1. The contract tests of section 4.
2. A declared **replay witness**:
   * **Scope:** replicates 0 to 49 of each of the study's 8 scenarios, all three parameters
     each.
   * **What it runs:** each replicate is refit at head, then evaluated with the frozen
     `plugin_mechanism_term` substituted for `ov.plugin_mechanism_term`. That function resolves
     the frozen module's own `_stacks`, `LogisticStack`, `truncation_refusal` and engine (review
     m3). The witness therefore sees any flip in the rank, `singular`, `score_not_zero`,
     mismatch, truncation or correction decisions. The study is unpenalized, so the new QR rank
     runs on every fit.
   * **Threads:** one, as the study runs.
   * **Asserts:**
     * equal refusal keys;
     * every value within 1e-10;
     * each fit's κ at most 1e4.
   * **Declared before the run:** the tolerance, the replicates and the κ bound (testing
     strategy: "Declare any numerical replay tolerance before fitting").

Any discrete difference lists the study in `reruns-pending.md` for regeneration. No hash is
rewritten, and no `provenance-revisions.md` row is needed.

## 4. Tests

- **Frozen oracle.** `tests/unit/_plugin_stack_frozen/` holds main's `_second_order.py` and
  `_mechanism_stack.py` from `5535a74b`, with their imports rewritten to each other. It keeps:
  * `rows`, `jvp`, `second_directional`, `information`, the eigen loop and the hooks;
  * the unstreamed `_stacks`, the term and `truncation_refusal`;
  * main's Q = M - Pi.

  The replay witness and the whole-path test substitute its `plugin_mechanism_term`.
- **W10 moves to the oracle.** Its central-difference, complex-step and summed-Jacobian tests
  keep testing the closed forms the new engine is compared with.
- **W10b: new engine against the oracle**, at block sizes 1, 7 and n, tolerance 1e-11 relative
  (measured worst 1.1e-14). Stacks:
  * the W10 grid, with and without clusters;
  * the W12 laws, and the same laws 0.1 off;
  * the known mechanisms and the random design;
  * both null families: the duplicate column, and the training-only null with
    rho . N / |rho| = 0.45.

  Values compared: the point, every root coordinate, the curve and V_kk, plus the block pieces
  (J_k, rho_k and a against the oracle's `information`; first and curvature as P-vectors).

  A structural test asserts that the oracle's A is exactly zero outside the arrowhead blocks.
- **W11 and W12 run on the new engine** unchanged.
- **Engine hooks.** `_assemble` and `_sandwich` take the block operator, built from the factor.
  `_parts` and M13-M17 are rewritten against it; M18 and M19 are unchanged. Their floors are
  re-measured and must stay above `LIMIT_RTOL`.
- **Path seams (R2-M1).** The seams of 2.12 keep their names and signatures, so M2, M3, M7, M9,
  M10, M20 and the `PluginStack.bias` patch run unchanged. No mutation test is edited. Their
  floors are re-measured (`floors3.out`, `floors31.out`) and asserted unchanged. One control is
  added: the theta-edit wrapper of 2.12 (R3-m2), with the head equal to main within 1e-9.
- **Mutation controls** (`mutations2.out`). The table gives the largest relative deviation of the
  point from main's engine per group; "null" is both null families.

  | mutation | W12 laws | W12 off-law | W10 random | W10 clustered | null | the test pairs it with |
  | --- | ---: | ---: | ---: | ---: | ---: | --- |
  | none | 3.7e-15 | 5.5e-15 | 1.1e-14 | 6.1e-15 | 7.9e-16 | |
  | drop rho | 1.2 | 1.2 | 0.48 | 0.60 | 0.15 | W12a |
  | drop V_kp | 1.4 | 1.2 | 0.83 | 0.49 | 0.13 | W12c |
  | V_kk of the wrong fold | **3.7e-15** | **5.5e-15** | 0.27 | 0.31 | 0.16 | W10b random |
  | drop the theta curvature | 0.43 | 0.40 | 0.20 | 0.19 | 0.094 | W12a |
  | drop the own-fold t | 2.0 | 2.0 | 1.3 | 1.3 | 7.9e-16 | W12a in sample |
  | meat on rows, not units | **3.7e-15** | **5.5e-15** | **1.1e-14** | 0.57 | 7.9e-16 | W10b clustered |
  | no strata centring, theta | **3.7e-15** | 0.023 | 1.1e-14 | 6.1e-15 | 7.9e-16 | W10b off-law |
  | no strata centring, p and nu | 0.018 | 0.023 | 1.1e-14 | 6.1e-15 | 7.9e-16 | W12 |
  | drop the e term | 2.0 | 1.9 | 1.4 | 1.3 | 0.70 | W12a |
  | drop alpha_pp V_pp | 0.65 | 0.46 | 0.56 | 0.30 | 0.046 | W12c |
  | drop alpha_p^2 V_pp | 0.33 | 0.23 | 0.28 | 0.15 | 0.023 | W12c |
  | drop the b_p cross term | 0.69 | 0.60 | 0.41 | 0.24 | 0.064 | W12c |
  | drop the penalty in the bracket | 1.3 | 1.2 | 0.029 | 0.023 | 7.9e-16 | W12f (ridge) |
  | 2 g' Omega g once | 1.0 | 1.5 | 0.96 | 0.90 | 0.66 | W12a |
  | **sign of Q_{nu p}** | **3.7e-15** | **5.5e-15** | 0.054 | 0.38 | 0.015 | **W10b clustered** (m6) |
  | **penalty dropped from J_k** | **1.2e-6** | 0.013 | 0.21 | 0.22 | 7.9e-16 | **W10b random** (m6) |
  | drop the last short block | 3.7e-15 | 5.5e-15 | 0.15 | 6.1e-15 | 0.085 | W10b random at block 7 |
  | main's M - Pi reinstated | 3.7e-15 | 5.5e-15 | 1.1e-14 | 6.1e-15 | 7.9e-16 | none can exist (2.1) |

  Each test also asserts the paired witness's floor, so a later edit cannot make a control
  vacuous.
- **Invariance witnesses (M1).**
  * **Production path** (new, in `test_plugin_stack_scale.py`): the wiring fit with W1 scaled by
    s in {1, 3e4, 6e4}, unpenalized, 5 folds and in sample, ATE and ATT. Both commits pass
    `_stacks` at these s.
    * The head's correction at s = 3e4 and 6e4 is within 1e-10 of its value at s = 1
      (measured 1.4e-13).
    * The oracle's moves by more than 1e-8 at s = 6e4 (measured 6.2e-8 to 9.5e-7 across the four cells): a deliberate
      control that fails when the eigen route is reinstated.
    * The test asserts κ for each s, so the cell stays inside 1e4 < κ <= 1e10.
    * At s = 3e4 (κ ≈ 9e8) the fold takes main's route (2.8), so the test also asserts that
      `psi_nu2` equals the oracle's within 1e-12.
  * **Engine level** (kept from rev 1, relabelled): `cutoff.py`'s stacks at s = 1e7 hold the
    point within 1e-9, while the oracle fails by 0.17. The docstring says production refuses
    these stacks as `singular`.
- **`_stacks` and the term.**
  * the 14 rank designs (the Gram rank as a mutation fails the five band cases);
  * a spy that L2 skips the rank;
  * full rank with κ <= 1e8 uses `eigvalsh` + Cholesky, and its condition and count equal
    main's within rounding;
  * κ > 1e8, deficient rank or a failed Cholesky calls main's `_pseudo_inverse` (a spy), with
    main's null vectors;
  * `test_singular`'s fit refuses `singular` with main's text, through the whole path (C7);
  * `FoldDesign[rows]` bit for bit, and `np.asarray(FoldDesign)` equal to `_design`;
  * the gradient bit for bit;
  * the term within 1e-10 inside the domain.
- **Existing internal tests.** None is edited. The four plug-in modules pass against the
  prototype (`suite3.out`, 504 of 504). They must pass against the shipped code the same way.
  The finite-difference helpers that read `fold.stack.design[:, [j]]` get the materialized
  design through `__array__` (2.6).
- **Whole-path oracle**, new module `tests/unit/test_plugin_stack_scale.py`. The frozen
  `plugin_mechanism_term` is compared with the head through `sensitivity_elements`, asserting
  equal keys and values within 1e-10. The cases are:
  * the wiring fits;
  * the cell fits (all three truncation outcomes);
  * a two-fold three-arm fit with **ATE, ATT and ATC of both contrasts, corrected** (m2);
  * a clustered fit;
  * an **unpenalized rank-deficient fit** (a covariate equal to the sum of two others, so the QR
    branch runs; m2);
  * `test_singular`'s separated fit: the key and the whole text equal (C7);
  * the scaled cells above.

  It imports no study code, so it is not in `tests/tiers.py`'s `ONCE`. It takes about 25 s
  serially, and each test is far under `tests/ci-budget.json`'s cap. It joins the sensitivity
  area of `tests/docs_map.py`.
- **Handoff:**
  * `pytest -q -n auto --dist loadgroup`;
  * the targeted modules;
  * `python -m tests.docs_impact --worktree --body-file <body>`;
  * `nox -s docs`;
  * expect the `verification` job (section 3).

**Docs.**

* `docs/technical-reference/validation-methods.md` line 2385: the oracle, W10b and the new
  mutations.
* `method-evidence/omitted-variable-bound-plugin-standard-error.md` lines 31 and 590: the replay
  witness, and the κ domain with the reachable shift of D1.
* The `_second_order` module docstring: section 2's derivation, the joint factor, and why only
  numpy's BLAS.

## 5. The gate (fixed here, before the head is measured against it)

**Probes.**

* `proto2/measure2.py` is promoted to `external-review/library-audit-2026-12-06/evidence/X143/evidence/part4/p4_gate.py`; `fitbench.py` and
  `fitc.py` go beside it.
* One pickle per cell serves both commits.
* Pinned detached checkouts of main `5535a74b` and the head.

**Threads.** **One** for every verdict: OMP, OpenBLAS, MKL, vecLib and numexpr at 1, with
nothing else running and the load recorded.

**Time.** Each call runs in a fresh process: one cold call, then 3 warm calls. The verdict is
the warm median.

**Memory.** In a separate fresh process, a warm-up call on a 2,000-row fit, then one measured
call. Two readings:

* the psutil peak above the pre-call RSS, sampled every 0.05 s;
* VmHWM after the `clear_refs` reset.

A design copy is n d 8 bytes, with d including the intercept.

**Fit time.** The fit time in a line is fixed by section 1.3 (warm medians at one thread). It
does not depend on the commit.

**Digest.** sha256 over the 17-digit repr of `nu2`, `nu2_correction`, the ends, the limits and
the key, plus the raw values for the tolerance check.

| cell | fit | commits | pass |
| --- | --- | --- | --- |
| A1 R0 two-arm | 100k x 100, ATE, `nc` | head | time <= 60 s; peak <= 1.0 copy (285 MB) and <= 3 GB; VmHWM within 0.1 copy of the peak; corrected |
| A2 R0 three-arm | 100k x 100, `ate[1.0 vs 0.0]` | head | time <= **65.0 s** (0.5 x 129.9); peak <= 2.0 copies and <= 3 GB; VmHWM within 0.1 copy; corrected |
| A3 n ladder | 10k, 30k, 100k, 300k x 100 | head | each peak <= 8 copies; the least-squares line of peak on n over the four cells reads <= 8 GB at 1M; fitted n exponent of time (log-log least squares) <= 1.3 |
| A4 p ladder | 100k x 20, 100, 300 | head | fitted p exponent of time over the three <= 1.5; at p = 300: peak <= 1.25 copies (1,052 MB) and <= 3 GB, VmHWM within 0.1 copy, and time under D4 (below) |
| A5 clustered | 100k x 100, 2,000 clusters, `id=` | head | time <= 60 s; peak <= 1.25 copies and <= 3 GB |
| B1 refusal path | 100k x 300 (part 3's cell, rev 1's line) and 100k x 100, `lbfgs` | main and head, interleaved | at 100k x 300, head peak <= 0.25 copy; at 100k x 100, the audit's lines (<= 8 copies, <= 3 GB); on both, head time <= main's, and the refusal key and the digest of the bounds equal |
| C agreement | see below | main and head, interleaved | refusal keys and whole refusal texts equal; every value within relative 1e-10 (κ <= 1e4 on every cell, asserted); head time <= main's, or both under 0.5 s (n2) |
| C-scaled | wiring, W1 x s, s in {3e4, 6e4} | head and main | head correction within 1e-10 of its s = 1 value; κ recorded (1e4 < κ <= 1e10) |
| S suite | the four plug-in test modules | head | every test passes; the only edits are those section 4 requires, each confirmed by review to keep every value assertion of main's version at the same tolerance and floor |
| D default threads | A1, A2, A4 at 4 threads | head | recorded, not judged: the warm median and its ratio to the one-thread time |

**A4's time line is fixed under each answer to D4:**

* **Eric amends (D4 yes).** For this analysis, the no-refit time line at the audit's cells is
  max(60 s, **1.0 x** the fit's single-threaded wall time). At p = 300 that is 144.5 s, and the
  A4 time must be at most 144.5 s.
* **Eric declines.** The line is the audit's max(60 s, 0.5 x 144.5) = 72.2 s. A miss is filed as
  an open major against the criterion, with its measured ratio, and the row closes with it.

**C cells** (fits in `scratchpad/p4/pk/`, `nc` unless stated):

* C1: 8k x 20, 10 folds;
* C2: 20k x 20, 3 folds;
* C3: 4k x 20 three-arm, 10 folds, both contrasts;
* C4: 2k x 20 in sample;
* C5 (m2): 20k x 20 three-arm, 3 folds, fitted with `estimands=("ate", "att", "atc")`, all six
  keys. All six correct on both commits.
* C6 (m2): 8k x 20, 10 folds, `C=np.inf`, with a covariate equal to x001 + x002 (QR rank 72 of
  d = 73), ATE, ATT and ATC.
* C7 (R2-M2): `test_singular`'s separated fit (200 rows, `LogisticRegression(C=1e12,
  tol=1e-14)`, κ = 2.3e133). The key `singular` and its text equal on both commits.

**Expected from the prototype** (sections 1.2 and 2.10):

* A1: 16.0 s against 60 s; 0.52 copy (148 MB), VmHWM 0.54; corrected (0.0657).
* A2: 46.2 s against 65.0 s (0.71 of the line); 0.90 copy (257 MB); corrected (0.1990).
* A3: copies 2.77, 1.19, 0.52 and 0.37; 894 MB at 1M; n exponent 0.99.
* A4: 2.43 s, 16.0 s and 90.0 s, p exponent 1.32 (local 1.17 and 1.57); at p = 300, 0.44 copy (370 MB), VmHWM 0.44. The time is 0.62 x the fit: it passes the D4-yes line (144.5 s) and misses the current line (72.2 s) by a factor of 1.25.
* A5: 27.4 s against 60 s; 0.62 copy (176 MB).
* B1: 100k x 300: head 2.55 s and 0.10 copy, main 13.24 s and 3.64 copies. 100k x 100: head 0.46 s and 0.20 copy, main 2.83 s and 3.74 copies. Keys `score_not_zero` and the bounds are equal on both.
* C: every key and every refusal text equal; worst 9.4e-14 on the corrections and 7.1e-14 on `psi_nu2`. C7 refuses `singular` on both, with the same text.
* C-scaled: the head within 1.4e-13 of its s = 1 value (`scaled3.out`).
* S: the four plug-in modules, 504 passed, none edited (`suite3.out`, the prototype, which kept main's engine methods).

Row S changed in rev 3.2: its first wording, "with none edited", excluded the edits section 4 requires (`plan-part4-gate-s-ruling.md`).
* D: A1 9.5 s (0.59 of one thread), A2 24.2 s (0.52), A4 44.4 s (0.49).

A miss is reported and fixed before the PR, not re-read under a new rule. A4's time is the
exception, and D4 decides it.

## 6. Studies

`omitted-variable-bound-plugin-se` reads the path. Its fits are expected to be inside κ <= 1e4.
It has N(0, 1) covariates, d <= 4 and n = 1,000, so the movement is rounding only: **study
moved: none**. The evidence is the contract tests and the declared replay witness of section 3:
frozen `plugin_mechanism_term` and `_stacks`, one thread, 50 replicates per scenario, each fit's
κ <= 1e4 asserted. A fit above 1e4 fails the witness; it does not widen the tolerance.

* The asymmetric-refit records and the x26 diagnostics are committed or standing witnesses at
  1e-9.
* `VERIFICATION_BUDGETS` lists the study, so the `verification` job will run.
* No other registered study calls `nu2_estimator="plugin"`.

## 7. Risks

- **Badly conditioned fits read a different correction (D1).** Between κ = 1e4 and the 1e10
  limit, a saved result reads a correction that differs by main's rounding error, c x eps x κ:
  measured 9.5e-7 at κ ≈ 3.7e9, and about 2e-5 at the limit with c = 10. The head is
  invariant. The method-evidence page states the domain. No production fit reaches rev 1's 19%
  regime.
- **A seam broken in the shipped code.** The suite run (S) is the check. Each seam of 2.12 has
  a mutation test that patches it, and every one of those tests must fail its witness under
  its mutation.
- **Threshold decisions at rounding distance** can flip. The contract states it, and the replay
  witness checks the study's fits.
- **The p = 300 time line (D4).** The call takes 90.0 s at one thread against a 72.2 s line.
  Its BLAS products and dense work alone take about 65.6 s at this machine's measured
  single-thread rates. The other 24 s are elementwise block work, two design passes of
  it added by the seams. Fusing it is estimated to reach about 78 s, which is still over the line
  (2.10).
- **Three arms run at 0.71 of their line** (18.8 s of margin). A2's margin rests on
  the shared J and the joint factor. A regression in either shows in the gate.
- **The seams cost time.** Keeping main's seams costs 15% at A1 and
  4% at A4 against rev 2 (2.10). The plan pays it: every mutation control keeps
  its reach.
- **Two BLAS libraries.** The head must call numpy's BLAS only (2.8). A test spies that
  `scipy.linalg.blas` is not imported by the module, and the D cells show the default-thread
  ratio.
- **Per-fold (r, r) memory** is J_k and its factor per fold until the engine's dense work
  releases them: 177 MB at p = 300 with 10 folds, and about 2 GB at p = 1,000.
- **A huge cluster** sets the block size. **The unit route** (clusters) costs about twice the
  row-local route (A5). **Strata with clusters** are refused (test-only arguments).

## 8. Open decisions for Eric

- **D1. The exact factor and trace instead of main's eigen route.**
  * Inside κ <= 1e4 the change is rounding only.
  * Between 1e4 and the existing 1e10 refusal limit, the correction changes by main's own
    rounding error, c x eps x κ. `psi_nu2` does the same up to 1e8 and equals main's above it
    (2.8). Measured: at most 9.5e-7 on the production path, with c <= 9.8 over κ >= 1e4. The
    bound is about 2e-5 at the limit.
  * **The trade-off between 1e8 and 1e10 (R3-n2).** On a fold above 1e8 the term `psi_nu2`
    deliberately carries main's `eigh` error, because it is formed from main's own
    `_pseudo_inverse`. That keeps the term's decisions (`score_not_zero`, `singular`, the
    rank) main's. The correction stays exact there. So in that band the term follows main, and
    only the correction is the accurate side.
  * Above 1e10 both commits refuse.
  * Rev 1's "up to 19%" happens only on stacks that production refuses.

  **Recommended: yes.** Witnesses: the production-path invariance test, and the regime stated on
  the method-evidence page. No study is regenerated. Keeping main's numbers would need the
  `(P, P)` sandwich and its eigendecomposition, which is the chokepoint.
- **D2. The rank check.** Recommended: skip it under L2, and use the row-blocked QR when
  unpenalized: the same rule as `matrix_rank`, 14 of 14 designs, run on C6.
- **D3. Share J_k between `_stacks` and the engine.** **Recommended: share, through the
  information seam (re-argued for R2-m3).**
  * Rev 3 routes production through `LogisticStack.information`: the only code that forms J_k
    (2.12). W6, which tests that method against finite differences, therefore tests the J_k
    that production uses. M2, M7 and M9 reach both the term and the engine. Their witnesses
    fail with main's floors (`floors3.out`).
  * The engine reuses J_k only for the unedited fold that `_stacks` built: the same
    `LogisticStack` and `train` objects (R3-m2). An edited fold (M3, M10, the theta-edit
    control) gets J_k again through the same method.
  * What sharing gives up is an independent second computation of J_k inside the engine. The
    frozen oracle supplies that: W10b compares the engine with the oracle, which forms A by
    `jvp`.
  * The gain is one syrk per fold: 0.9 of 3.8 n d^2 at K = 2, and 3.6 of 15.2 at K = 3. A2 needs
    it: at 46.2 s against 65.0 s, it has 18.8 s of margin.
- **D4. An amendment of the no-refit time line**, a threshold change that only a plan review or
  Eric may make. The exact question:

  > The audit's no-refit line is max(60 s, 0.5 x the fit's wall time). For the plug-in nu^2
  > bound at the audit's p = 300 cell (100k x 300, 10 folds, L0 learners, one BLAS thread), the
  > streamed implementation takes 90.0 s against a 144.5 s fit, so 0.62 x the fit,
  > and the line is 72.2 s. Its floor is O(F n r^2): per fold, it forms the treatment model's
  > information, the score's meat, and one quadratic form per training row under the fold's
  > inverse information and sandwich. That is the order of one to two Newton steps of the
  > treatment fit per fold. The cells at p = 100 pass: two arms 16.0 s and three arms
  > 46.2 s, against 60 s and 65 s. Over p = 20, 100 and 300 the fitted exponent is
  > 1.32, under the 1.5 line. Locally it is 1.17 from 20 to 100 and 1.57 from
  > 100 to 300. The asymptotic law is r^2, an exponent of 2, and the fit's own exponent from
  > 100 to 300 is 1.49.
  > Should the time line for this analysis be **max(60 s, 1.0 x the fit's single-threaded wall
  > time)** (yes), or stay at 0.5 x (no, and the p = 300 overage is filed as an open major)?

  **Recommended: yes.** The call's cost is a fixed number of Gram-sized products per fold. That
  is less than the fit's own Newton iterations, and the measured ratio is 0.62. The BLAS
  products and dense work alone take about 65.6 s on one thread, which leaves about 6.6 s under
  the 72.2 s line for ten folds of elementwise work over 100k x 1,052. The prototype spends
  24 s there, two design passes of it for main's seams. The plan's estimate for a fused
  kernel is about 78 s. That is an estimate, not a measurement, and the plan does not count on
  reaching 72.2 s. The row stays open until Eric answers.
- **D5. Where the frozen code lives.** Recommended: `tests/unit/_plugin_stack_frozen/`, as part
  3's frozen balance module, with W10 moved onto it.
