# X139 Q1: the continuous-time longitudinal walk at scale (design note)

**Verdict: PARTIAL.** Rows of a node whose inputs coincide can share one state exactly. On those
rows the walk costs O((G M + c) per evaluation), with G the number of distinct input rows, and the
targeted fit is the same to rounding. In practice this covers node 0 of designs with discrete
baseline covariates and a common entry time, for any learner. **Exact near-linear scaling is NOT
FEASIBLE** in two cases: any node whose inputs carry a continuous covariate, and every node k >= 1
when visit times are continuous. That includes X139's target of 1M rows x hundreds of features.
The obstruction comes before targeting. The code's product-limit survival
`prod_m (1 - s_i a_m)` already has infinite separable rank in (row, time), so Cox's rank-one
hazards never give a finite per-row state. After a step, the conditional value Z(i, u) sits
inside the exponent of the tilt. Those nodes stay on the blocked dense path. That path costs
about 5 us per (row, grid-time) cell per node walk (measured), so it is linear in n only when the
number of distinct times M is bounded, for example day-resolution data.

Working tree `/home/user/cleverly-tmle`, branch `claude/project-thread-fq426a`, HEAD `564c2de8`.
Prototype and raw output: `/tmp/claude-0/x139-walk/` (`capture.py`, `compressed.py`,
`obstruction.py`, `throughput.py`, `compose.py`, `*.txt`). Abbreviations: `L` =
`src/cleverly/survival/longitudinal.py`, `T` = `_longitudinal_targeting.py`, `N` =
`_longitudinal_nuisance.py`, `TJ` = `_targeting.py`, `C` = `_chunked.py`. Symbols as in
`pr-b-exploration.md`: c node rows, M grid, U visit grid, E exits, J causes, B bins, P targets,
and G distinct input rows ("classes") of a node.

## 1. What the walk computes (the code's own quantities)

For one node and regime (`T:1-44`), row i, grid time u_m, and exit e (J deaths, then the visit):

- `exits[e, i, m]` = dE_e(i, u_m). For a death, d Lambda^{d_l}(i, u_m) =
  `diff(cumulative_hazard(X_slot))`, zeroed at u <= entry (`L:1160-1163`, `_jumps` `L:1089-1095`),
  then scaled by `bound_jumps` where sum_l >= 1 (`L:1164`, `C:1214`). For the visit,
  (1 - sum_l dLambda^{d_l}) dLambda^v (`visit_exit` `L:227`). dLambda^v is clipped to 1 at
  scheduled times and to 1 - delta elsewhere (`L:1190-1200`).
- `slot_weight[i, m]` = h(i, u_m) = 1 / max(prefix_i pi_i S_c(i, u_m^-), delta), zero at
  u <= entry (`L:1203-1216`, `floored_weight` `L:308`).
- `continuation[l, i, w, b]` = lambda_l(i, u_w, b), with bin hazards after a visit at visit-grid
  time u_w (`L:1240-1267`). With the default learners, cause l's fraction is a logistic of a
  linear function of `[x_i, u, e_b]` (`N:461-555`, `N:662-690`).
- The curves `node_curves` (`T:230-270`): S_i(u_m) = prod_{m' <= m} (1 - sum_e dE_e(i, u_m')).
  The visit value is v^p_v(i, u) = 1{u <= tau_p} F^p(i, u), with F the continuation's incidence.
  Then Z^p(i, u_m) = sum_{m' > m} S_i(u_{m'}^-) g^p(i, u_{m'}) / S_i(u_m) and
  g^p = dE_{j_p} 1{u <= tau_p} + v^p_v dE_v. Where S = 0, Z = v_v (the guard). `start` is
  Z^p(i, entry).
- The clever covariate is c^p_e(i, u) = 1{e = j_p} 1{u <= tau_p} + 1{e = v} v^p_v(i, u) - Z^p(i, u).
- The score part of row i (`node_scores` `T:273-314`) is
  `sum_u f_i h(i,u) sum_e c^p_e(i,u) (dN_e(i,u) - Y(i,u) dE_e(i,u))`, plus
  `f_i h(i, u_vis) (next_value_ip - F^p(i, u_vis))` at the observed next visit. Here f_i =
  `follow` and Y(i, u) = 1{entry_i < u <= stop_i} (`L:1168`).
- The direction (`node_direction` `T:317-374`) is d_e(i, u) = h(i, u) [o_e(i, u) - sum_p v_p
  Z^p(i, u)]. Its terms are o_{d_l}(u) = sum_{p: j_p = l} v_p 1{u <= tau_p} and o_v(i, u) =
  sum_p v_p v^p_v(i, u). The continuation direction at (i, w, b, l) is h(i, u_w)
  [sum_p v_p (1{l = j_p} 1{b <= b_p} - rest^p(i, w, b))], which reads only
  lambda(i, w, ., .) and h(i, u_w).
- A trial is `tilt_jumps(state, step * direction)` (`T:377-403`, `TJ:520-549`): the
  multinomial-logit tilt dE'_e = dE_e e^{x_e} / (1 - sum dE + sum dE e^{x}) per cell. On the
  continuation it acts per (i, w, b) over the J causes. `walk_node` (`T:568-655`) accepts a trial
  when the metric length of `score_of` (`T:550`) falls. About 100-200 evaluations per fit
  (exploration section 1).

## 2. Derivation

### 2.1 Tilts compose (exact)

The tilt multiplies each exit's odds against the "no exit" cell:
dE'_e / (1 - sum dE') = e^{x_e} dE_e / (1 - sum dE). Two tilts by x and y are therefore one tilt
by x + y. After T accepted steps a row's exits are the base tilted once by
D_T(i, u) = sum_t step_t d_t(i, u), and the same holds for the continuation. Checked: three tilts
against one by the summed increment differ by at most 1.2e-15 relative (`compose.py`). So a row's
targeted state is a function of its base row and the shared history (v_t, step_t). That is the
replay property C2 uses (`C:570-610`). It does not give a cheap state, because d_t depends on Z_t.

### 2.2 Which pieces are local and which are not

- Local in (i, u): the death direction's o_{d_l}(u) is shared over rows. The visit direction's
  o_v and the whole continuation direction read only cell (i, u). The continuation state
  therefore evolves cell by cell: lambda_T(i, w, .) = Phi_T(lambda_0(i, w, .), h(i, u_w)), with
  Phi_T a shared map fixed by the history.
- Nonlocal along time: S_i(u) and Z^p(i, u) are a product and a sum over a row's whole future on
  (u, tau]. Z enters every exit direction, so every cell's tilt depends on the row's future cells.
- Observed data never enter the state. `node_curves`, `node_direction`, `tilt` and
  `soft_outcome` (`T:406-439`) do not read `at_risk`, `events`, `follow`, `visit_at` or
  `next_value`. Only `node_scores` reads them, and its expression in them is linear (2.4).

### 2.3 Why Cox's rank-one hazards do not carry the state

The plan's candidate asks for a representation in which each needed quantity is
sum_{r <= R} alpha_r(i) beta_r(u). That is a finite set of per-row scalars times shared per-time
arrays, with every integral over u a prefix-sum lookup.

(a) **Before any step.** Under `CoxHazard`, `cumulative_hazard` is `scale[:, None] *
base[None, :]` (`cox.py:599-615`, `hazard_factors` `cox.py:617-643`). The death jumps are
therefore s^l_i a^l_m (rank one). The visit exit s^v a^v - sum_l s^l s^v a^l a^v has rank J + 1.
Both are fine. The survival is not:

    log S_i(u_m) = sum_{m' <= m} log(1 - <alpha(i), beta(m')>).

The kernel K(x, y) = log(1 - x y) has the Taylor expansion -sum_k x^k y^k / k. Its coefficient
matrix is diagonal with nonzero entries, so K has infinite separable rank on any open set. The
same holds for any finite rank inside the logarithm. No finite R represents S, so neither `start`
(sum_u S(u^-) g) nor Z does, even untargeted. In continuous time S_i(u) = exp(-s_i A(u)) would be
a closed form in (s_i, A(u)). The code's estimator is the discrete product limit on the pooled
grid, though, and an exact method must reproduce that.

(b) **The weight.** h(i, u) = 1 / max(w_i S_c(i, u^-), delta) holds a second product limit
(censoring, `L:1207`) and a per-cell kink. The kink sits at the (row, time) where w_i S_c falls
below delta.

(c) **After a step.** The tilt's exponent is step h(i, u) [o_e - sum_p v_p Z^p(i, u)]. Z sits
inside an exponential, so the tilted odds are exp of a nonseparable function. Every further step
nests the previous Z_t.

(d) **Clipping.** `bound_jumps` (sum >= 1 scaled to 1 - delta), the visit clip to 1 or 1 - delta,
and the guard Z = v_v where S = 0 are per-cell nonlinear maps. They act in the tails: small risk
sets and large scales.

So the targeted state is a function of a few per-row scalars and the shared history (2.1), but
none of the integrals the walk needs is a prefix sum of that state. Any exact evaluation of
`start` or the score of a row with its own scalars reads that row's cells over (entry, tau]. Per
evaluation that is Theta(sum_i window_i), about c M at node 0.

What the numbers say (`obstruction.py`, node 0, n = 1,500, M = 2,965, `CoxHazard("main")` for all
hazards): the matrices are not exactly low-rank, but they are numerically low-rank. Rank counts
singular values above tol x the largest:

| matrix (c x M) | one continuous baseline covariate, @1e-12 / @1e-15 | five continuous covariates, @1e-12 / @1e-15 | discrete design (24 classes), @1e-15 |
| --- | --- | --- | --- |
| log S, initial | 7 / 9 | 9 / 9 | <= 24 |
| Z^0, initial | 32 / 50 | 43 / 73 | 23 |
| log S, targeted | 31 / 56 | 55 / 124 | 23 |
| Z^0, targeted | 35 / 59 | 60 / 131 | 23 |
| tilt log-odds increment D_T, cause 0 | 44 / 103 | 83 / 184 | 24 |

The numerical rank grows with the targeting and with the dimension of the per-row scalars. An
interpolation scheme in that scalar space would be an approximation with no certificate, and the
kinks in (b) and (d) defeat it (section 7). It is not proposed.

### 2.4 What is exact: the score's observed data, by prefix sums

Expand the score part (`T:295-313`). Let t_i be the grid position of row i's observed exit e_i,
if one falls on the grid (`L:1170-1175`). Let lo_i = searchsorted(grid, entry_i, "right") and
hi_i = searchsorted(grid, stop_i, "right"), so Y(i, u_m) = 1{lo_i <= m < hi_i}. Then:

    part_ip = f_i [ h(i, t_i) c^p_{e_i}(i, t_i)                         (jump term)
                    - (Q^p_i(hi_i) - Q^p_i(lo_i))                       (compensator)
                    + 1{visit seen} h(i, u_vis) (next_value_ip - F^p(i, u_vis)) ]
    Q^p_i(m) = sum_{m' < m} h(i, u_m') sum_e c^p_e(i, u_m') dE_e(i, u_m').

The backward recurrence Z(u_{m-1}) = g(u_m) + (1 - dE(u_m)) Z(u_m) gives
sum_e c^p_e dE_e = Z^p(u^-) - Z^p(u), so Q is the Stieltjes sum of h against -dZ. It telescopes
only where h is constant. Delayed entry is lo_i, follow is f_i, and the unit weight enters only in
`score_of`. When rows share their curves, Q is one cumulative sum per class, and each row costs
O(P) lookups. When every row is its own class, the identity is the same O(cM) work as today,
reorganised.

NaN semantics. Today `residual = dN - Y * exits` multiplies a non-finite cell outside the window
by 0, which gives NaN. Any non-finite cell anywhere in a row therefore makes that row's part NaN,
and the trial is rejected (`T:643`). A prefix difference is contaminated only by cells before
hi_i. The class form must flag a class whose integrand, `values` or exits hold any non-finite
cell, and set all its rows' parts to NaN. That keeps the rejection identical.

### 2.5 What is exact: equivalence classes of rows

**Lemma.** Suppose rows i and i' of a node have bitwise-equal `exits[:, i]`,
`slot_weight[i]` and `continuation[:, i]`. Then after every accepted step and every trial their
states, curves, directions and soft outcomes are equal.

*Proof.* Equal at step 0 by assumption. By 2.2 the direction of a row is a function of its own
state, its weight row and the shared v. The tilt is per cell. Observed data enter neither. By
induction on steps, both rows follow the same sequence of states, because the accept/halve
decisions are shared (they read only the (P,) score). Only `node_scores` separates the rows, and
by 2.4 it does so through O(1) lookups. QED.

The node is then walked on G representative rows. Per row, only lo, hi, t_i, e_i, f_i,
`visit_at`, `next_value` and `unit_weight` are kept. The class of a row is set by its inputs, not
its outputs, if each per-row scalar is computed once per distinct input. The inputs are the fold's
model index, the slot design row `X_slot` (`N:198-221`, `[A=slot, W, L(s_k), A(s_{k-1}), k,
s_k]`), the entry time, `prefix_i` and pi_i. The last two are functions of the earlier history
and of the treatment design row. Every learner the engine accepts predicts row-wise: the blocked
engines already call `predict` on row subsets (`C` module docstring). So evaluating a learner on
the distinct input rows and scattering the result is legitimate for Cox, `StratifiedNelsonAalen`,
the default continuation and user learners alike.

Bitwise caution, measured. In the n = 400 discrete fit, node 0 of regime 2 has 24 distinct exits
rows but 25 distinct weight rows. Two rows with identical inputs got p1 values 3e-16 apart: the
last row of a vectorised kernel (7 rows vs 1). Keying on computed outputs is exact but
unpredictable. Computing each scalar once per distinct input ("canonical scalars") makes G a
pre-learner count. It moves today's numbers by about 1 ulp, so it is an equivalence to rounding,
not bitwise. The guard then needs it (section 3.3).

**Which nodes have small G.**

- At node 0, prefix = 1 exactly (`L:1123-1127`), s_0 is the unit's first visit time, and the
  slot is fixed. G_0 is the number of distinct (fold, W, L(s_0), entry) rows.
- At node k >= 1 the design holds s_k, prefix_i holds the censoring retention over earlier
  segments, and h holds S_c from s_k. With continuous visit times every row is its own class.
- With rounded (day) times, nodes k >= 1 compress only as far as their histories repeat. They are
  not a scaling lever: M is then bounded anyway.

### 2.6 Cross-row terms of node construction, on classes

Each one is an exact integer or boolean reduction:

- `scheduled_visits` (`L:282-305`) is `reach.any(0) & ~(reach & ~exits_here).any(0)`, with
  `reach = (factual >= 1) & at_risk`. `factual` is the visit jump at the observed design for rows
  not following the slot (`L:1181-1192`). It has its own classes, keyed by the observed design.
  For each factual class f with set F_f = {m: factual_f(m) >= 1}, count the rows of f at risk at
  m: a difference array over (lo, hi), O(c + G_f M). Then count the rows of f that exit at m.
  The time m is scheduled iff some at-risk count is positive and, in every class, at-risk equals
  exiting.
- `floor_cells` (`L:1217-1218`) counts the relevant (row, time) cells and those with
  product < delta. Per class, take a prefix count along time of `product < delta` and read it at
  each follower's window. Integer arithmetic, exact.
- `death_bounded` and `visit_bounded` are per-row `.any()` over the row's whole M axis
  (`L:1165`, `L:1199`), hence class properties. Only their sums are read (`L:1625-1627`).
- The continuation input becomes `(J, G, U, B)` on the representatives. PR B's broadcast
  evaluation of the linear predictor applies unchanged.

## 3. Algorithm and complexity

### 3.1 The class engine (one code path, dense = the case G = c)

1. **Keys.** Per node, `np.unique` over the stacked input rows (fold index, `X_slot`, entry,
   prefix, TX row) gives `reps` `(G,)` and `inverse` `(c,)`. The per-row scalars (Cox scale per
   hazard and fold, `StratifiedNelsonAalen` cell, p1, continuation features) are computed on the
   distinct rows and scattered. Cost O(c d log c).
2. **Base.** Run `_node_base` on the G representatives: `(E, G, M)` exits, `(G, M)` weight,
   `(J, G, U, B)` continuation. The per-row observed vectors (lo, hi, t_i, e_i, f_i,
   `visit_at`, `next_value`, `unit_weight`) are `(c,)`. Add the class reductions of 2.6.
3. **Walk.** `walk_node` unchanged. `_evaluate` runs `node_curves` on the G representatives,
   then the row parts by 2.4 (one cumulative sum per class and target, then gathers).
   `_direction`, `tilt` and `soft_outcome` run on the G representatives. Soft outcomes and
   `start` go to rows through `inverse`.
4. **Blocking.** The blocks of `_blocks` (`T:461-468`) cut the class axis, so the
   `NODE_CELLS` bound holds. When G = c the engine is today's dense walk with the score
   reorganised by 2.4, and C2-style residency and replay (PR B) apply to it unchanged.

### 3.2 Cost

Per evaluation, with W the per-row window (2.3):

| part | today | class engine |
| --- | --- | --- |
| curves, direction, tilt | O(P E sum_i W_i + P J B c U) | O(P E G M + P J B G U) |
| row score parts, start | O(P E c M) | O(c P) gathers, plus one cumulative sum per class and target |
| memory of the node state | 8 (E c M + J c U B) x ~5 live copies | the same with G for c, plus O(c P) |
| node construction | O(c M) per learner, plus (c U, d) repeats | O(c d log c + G M + G U B d) |

For node 0 of a discrete design this is O((n + G M) steps). M grows linearly in n on continuous
grids, so that is linear in n for fixed G. Nodes k >= 1 with continuous visit times keep
G = c_k, and the fit stays quadratic overall, now with about a 0.35-0.4 share of today's walk
cells (node 0 is about 60% of the walked cells and walk time; measured below).

### 3.3 The guard

`longitudinal_peak_bytes` (`_memory.py:747`) takes `node_rows`. It would take `node_classes`:
node 0's G_0 from the pre-learner unique count (exact under canonical scalars), and c_k for
k >= 1. The (J, c, U, B) and (c U, d) terms then use G at node 0. Without canonical scalars G is
not known before the learners, and the guard has to assume G = c. That refuses fits the engine
could run, so canonical scalars are required, not optional.

## 4. Coverage

| learner or option | covered exactly (G < c possible) | stays on the dense path (G = c) |
| --- | --- | --- |
| `CoxHazard` (death, visit, censoring) | yes, scale per distinct (fold, X_slot) | rows with distinct linear predictors (any continuous covariate) |
| `StratifiedNelsonAalen` | yes, cell per distinct row. Per-stratum sharing of the curves alone is **not** enough: h (through p1, prefix, entry) and the continuation must also coincide | strata that coincide but carry continuous p1 or continuation inputs |
| any user hazard learner returning (c, M) curves | yes, if row-wise (the engine already assumes so); evaluated on distinct rows | distinct rows |
| default continuation (`_DefaultContinuation`, `_SoftLogistic`, constants, `_ZeroContinuation`) | yes, on distinct x rows | continuous x (always at k >= 1: x holds s_k) |
| user continuation learner | yes, if row-wise | distinct rows |
| treatment learner (p1) | yes, canonical on distinct TX rows | continuous TX |
| cross-fitting | the fold index is in the key (G grows by at most the number of folds) | — |
| delayed entry | entry is in the key: a common entry compresses; staggered continuous entry does not (h depends on S_c from entry) | staggered entry |
| `bound_jumps`, scheduled clip, floor, guard Z = v_v | per-cell maps of the row's own cells and global vectors: class-preserving, exact | — |
| unit weights (private seam) | per-row, only in `score_of` | — |
| nodes k >= 1 | only with repeated histories (discrete times) | continuous visit times |

## 5. Numerical check

`capture.py` records every `walk_node` call of a real fit: `simulate_ct(n, 1)`, horizons (10, 20),
regimes always/never, `cross_fit=False`, `CoxHazard("main")` for all three hazard libraries,
default treatment and continuation learners. `compressed.py` reimplements `walk_node` on class
representatives. It groups by row bytes (outputs, so no canonical-scalar change), scores rows by
2.4, and runs `node_direction`, `tilt` and `node_curves` only on the representatives. It then
compares the result with the recorded dense walk.

The discrete design is `simulate_ct`'s own (W1 binary, W2 in 1..6, L binary). n = 1,500, M = 2,965.

| node (regime 1) | c | G | steps (class / dense) | halvings | max rel. diff, parts | start | final exits | final continuation | time class / dense |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 6 | 6 | 2 / 2 | 3 / 3 | 1.6e-16 | 5.6e-17 | 6.0e-16 | — | — |
| 3 | 100 | 100 | 10 / 10 | 10 / 10 | 6.0e-16 | 5.6e-17 | 4.7e-16 | 1.3e-15 | 2.3 / 2.5 s |
| 1 | 581 | 581 | 4 / 4 | 6 / 6 | 4.1e-16 | 5.6e-17 | 6.4e-16 | 8.6e-16 | 8.9 / 6.6 s |
| 0 | 1,500 | 26 | 3 / 3 | 8 / 8 | 4.6e-16 | 5.6e-17 | 5.0e-16 | 9.9e-16 | **0.61 / 16.9 s** |
| 0 (regime 2) | 1,500 | 24 | 2 / 2 | 5 / 5 | 5.6e-16 | 1.1e-16 | 6.5e-16 | 1.3e-15 | **0.53 / 13.6 s** |

Every walked and initial-pass node of the n = 400 and n = 1,500 fits agrees, step for step:
`compressed_1500_disc.txt`. One continuous covariate, n = 400, has G = c at every node. There the
prefix-sum score of 2.4 alone reproduces every node, with parts within 6.4e-15 and equal step and
halving counts (`compressed_400_cont.txt`). That confirms the identity of 2.4 independently of the
classes. The slower class times at G = c are the unblocked prototype; the engine would use today's
blocks. Node 0 is 61% (discrete) and 65% (continuous) of the walk time of these fits.

## 6. The dense path: what it costs and what exact constant factors remain

**Measured** (`throughput.py`, node 0, c = 1,500, M = 2,965, U = 2,268, B = J = 2, P = 4, one
thread): `_evaluate` 269 ns, `_direction` 450 ns (it recomputes `node_curves`), `tilt` 66 ns
per (row, grid-time) cell. These include the continuation's (U B J) cells, about 3 per exit cell.
A node walk takes about 13 evaluations, 4 directions and 11 tilts (3 steps, 8 halvings), so about
5-6 us per cell. That matches the recorded 20.9 s for 4.45M cells. The cells per regime are about
sum_k c_k M, which is about 1.65 n M (follower profile, exploration section 2.6).

| n | M (distinct times) | walk, one regime, one thread | with four threads (`n_jobs`) |
| --- | --- | --- | --- |
| 1e5, continuous times (M about 1.94 n) | 1.94e5 | about 44 h | about 11 h |
| 1e6, continuous times | about 2e6 | about 190 days | about 48 days |
| 1e6, day resolution over 10 years | 3,653 | about 8 h | about 2-2.5 h |
| 1e6, day resolution over 1 year | 366 | about 50 min | about 15 min |

The n x M exponent is a property of the estimator on its pooled grid. With continuous times at 1M
rows no exact implementation is feasible, compiled or not: 2e12 cells per evaluation. With
discrete times the dense path is already linear in n. Exact reductions of the constant, none of
which changes the exponent:

1. **Windows.** A row's exits and weight are exactly zero at u <= entry. Its direction there is
   0 x finite = 0, and 0 x e^0 = 0 under the tilt, so slicing each block to [min lo, tau] is exact
   with no overflow probe. Measured 0.835 of today's cells over all nodes (nodes k >= 1 save
   35-75%).
2. **Active grid.** Censoring-only times hold no exit jump for any row. Dropping them inside the
   window brings the total to 0.761 of today's cells. A dropped cell's tilt is 0 x e^{x}, which
   is NaN when x > 709. The dense walk then rejects the trial, so this needs C2's overflow probe
   (`C:62` `OVERFLOW_BOUND`, `reach`/`overflow` `C:705`, `C:1191`) to stay identical.
3. **Reuse the accepted trial's curves in `_direction`.** This saves about 270 of the 450 ns, but
   it costs 2 P f8 per cell of resident memory, so only for resident blocks. The next v is known
   only after a full pass, so the direction cannot be fused into that pass.
4. **A fused compiled kernel** (numba or C) removes about 30 full-array passes per evaluation. It
   is the plan's native-code case: likely 5-20x and still n x M.

## 7. Considered and rejected

- **Truncated log1p series** log S_i = -sum_k (1/k) sum_m (x_i a_m)^k for Cox at step 0. It can
  be certified to eps where max_m x_i a_m <= rho, and the numerical ranks of log S above show it
  converges in about 9 terms. It covers only the initial pass, one evaluation of about 150,
  fails in the tails where Breslow jumps approach 1, and does not survive a tilt (2.3 c). Usable
  at most for the one-time `_prefix` products (`L:1097-1128`, O(R M) once per regime).
- **Fast multipoint evaluation** of the degree-M polynomial prod_m (1 - s a_m) at n points. It is
  exact in exact arithmetic, but numerically unstable at large degree, and it covers only step 0.
- **Low-rank or interpolation in the per-row scalar space** (2.3 table). Approximate, with no a
  priori certificate. The rank grows with the targeting and with the scalar dimension (q is about
  7 regardless of p: J + 2 hazard scales, p1, J continuation predictors). Floors, `bound_jumps`,
  scheduled clips and the S = 0 guard are kinks or jumps in that space. It also changes the
  estimator's numbers above rounding, and the walk's accept/halve decisions can flip. A research
  item with its own validation study, not an X139 change.
- **Fewer evaluations through a different line search.** It changes which point within the cutoff
  the walk stops at. That is statistically equivalent but a different fit, and only a constant
  factor (about 2-3x).
- **Coarser targeting or continuation grids.** These are analysis changes, the user's choice. They
  are out of scope under the plan's equivalence mode (section 1).

## 8. Risks

1. **Canonical scalars move today's numbers by about 1 ulp** (the 25-vs-24 case in 2.5). Step,
   halving and selection decisions can flip at a knife edge. The plan's 5.1 study-equivalence
   check must cover the change, as it does for PR A.
2. **NaN and overflow semantics** (2.4). The class score must reproduce "any non-finite cell in a
   row rejects the trial". A missed case silently accepts a trial the dense walk rejects.
3. **Prefix-difference rounding.** Q(hi) - Q(lo) cancels when lo > 0 (delayed entry, nodes
   k >= 1). The error is about eps |Q(hi)|, against eps |window sum| today. At node 0 lo = 0 and
   there is no cancellation. For the G = c path a direct window sum per row keeps today's
   accuracy; use the prefix form only for shared classes, or a compensated cumulative sum.
4. **Small real benefit for X139's target.** With continuous covariates G_0 = n, and the class
   engine is the dense walk plus bookkeeping. The benefit is for discrete or saturated designs,
   such as RCT-like analyses and the exact-law fixtures, about 2.5x at node 0's walk share.
   Weigh the code against that.
5. **Guard coupling.** If the class count is wrong (non-canonical scalars, a non-row-wise user
   learner), memory exceeds the prediction. Under canonical scalars, verify the post-learner G
   against the pre-learner count. A mismatch means a non-row-wise learner, and the engine should
   refuse with an explanation rather than run.

## 9. Implementation outline (reviewable steps)

Each step is result-neutral to rounding. Each passes the fast suite and the longitudinal module's
tier.

1. **Score by prefix sums** (`node_scores`, `T:273-314`). Use the jump term, the window sum and
   the visit term from per-row lo, hi, t_i and e_i, read from the base (no `(c, M)` `at_risk` or
   `events` arrays). Persistent memory falls by 1 + E bytes per cell (`at_risk`, `events`).
   Tests:
   - parts equal to the old `node_scores` (relative 1e-13) on captured nodes of the CT law with
     and without continuous covariates.
   - The same steps and halvings on `test_continuous_longitudinal` fits.
   - Mutation controls, each of which must fail:
     - lo + 1, the first at-risk cell dropped. Witness: a row with nonzero exits at its first
       grid time after entry.
     - hi - 1, the exit cell's compensator dropped. Witness: nonzero dE at stop.
     - Sign flip of the -Z term at the observed exit. This vanishes only where Z = 0, so the
       witness is a death before the last target with Z > 0.
     - v_v omitted from a visit-exit jump. Witness: a seen visit before tau with F > 0.
     - follow ignored. Witness: a non-follower with a nonzero window.
   - A forced-overflow trial is rejected exactly as before (NaN semantics).
2. **Windows (6.1)** in `_evaluate` and `_direction` blocks: rows sorted by lo, each block sliced
   to [min lo, tau]. Tests:
   - bitwise or 1e-15 equality of parts, start and direction on nodes k >= 1.
   - A mutation that slices at lo + 1 must fail on a row with nonzero exits at lo.
3. **Class keys and canonical scalars** (`_fit_cap` p1, `_cumulative`, `_continuation_input`,
   PR B's broadcast continuation). Tests:
   - G_0 for the CT law equals the distinct (W1, W2, L) count, 24 per slot.
   - The class base expanded by `inverse` equals the dense base to about 1 ulp, including
     `death_bounded`, `visit_bounded` and `floor_cells`, which must be exactly equal integers.
   - `scheduled_visits` from the class counts equals the dense function on a fixture with a
     scheduled time and an unscheduled one: one at-risk row that does not exit where factual
     reaches 1. A mutation using "some row exits" in place of "every at-risk row exits" must
     fail on it.
   - A key that omits the weight must fail on a hand-built `NodeProblem`: two rows with equal
     exits and different h, which must end in different states.
4. **The walk on classes** (`walk_node`, `_evaluate`, `_direction`, `soft_outcome`, `_pass`
   mapping of `start` and `soft` through `inverse`, `_influence`). Tests:
   - the class walk against the dense walk on discrete-design fits (Cox and
     `StratifiedNelsonAalen`, in sample and cross-fit): the same steps and halvings, and psi,
     SE and influence curves within 1e-12.
   - G = c fits unchanged.
   - The exact-law tests (`exact_errors`, saturated learners) pass unchanged; they are discrete
     designs and exercise the class path.
   - The documentation-runtime slow cells for the longitudinal notebook.
5. **Guard** (`longitudinal_peak_bytes` gets `node_classes`). Test: the measured peak within the
   existing 1.5x bound on a discrete fixture at an n the dense guard refuses.
6. **Optional, separate decisions:**
   - the active grid with the C2 overflow probe (6.2).
   - curve reuse for resident blocks (6.3).
   - a compiled kernel under the native-code review case (6.4).

Studies: none changes an estimand. Run the plan's 5.1 equivalence check after steps 3-4,
because canonical scalars move results by an ulp.

## 10. Answer to Q1 for the plan

The Cox-factorised walk the plan hoped for does not exist in exact form. The product-limit
survival is not finitely separable even before targeting, and the targeting puts Z into the
exponent. What exists exactly:

- (i) the prefix-sum form of the score (step 1), useful on its own: no `(c, M)` `at_risk` or
  `events` arrays.
- (ii) the class engine, which makes node 0 linear in n for discrete designs.
- (iii) constant-factor reductions on the dense path.

C-1 for continuous covariates at 1M rows stays a cost of the estimator on a continuous time grid:
about 5 us x 1.65 n M per regime. It should be documented as such: cost grows with n x the number
of distinct times, and day-resolution times bound M. Do not present it as an engine defect. The
compiled-kernel route (plan direction ii) is the only remaining lever on the constant.
