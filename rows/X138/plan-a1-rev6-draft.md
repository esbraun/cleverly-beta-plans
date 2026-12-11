# X138 plan A1, revision 6 (draft): algorithm-shaped cost forms

Status: draft for review. Nothing here has been run on the runner. Section 1 numbers come from the
p02b records and from scratch fits I ran on them; "local" means a 4-core container that is not the
calibration VM. Old holdout and engine ratios are quoted as diagnosis only: those sets are now
read and cannot gate anything again.

The gate is unchanged: every (member, task) within 1.5x of measured CPU seconds on each untouched
holdout and each engine design, else that pair ships unpriced. No tolerance, range or threshold
moves after a holdout is read.

## 1. Diagnosis

Settings confirmed in `src/cleverly/learners/library.py` and sklearn 1.9.1 source.

**D1. Boosting: the flat floor is weighted binning, not early stopping.** `early_stopping=False`
is set explicitly; all 200 iterations run with 15 leaves (checked locally). The SuperLearner passes
`sample_weight=np.ones(n)`. In `_hist_gradient_boosting/binning.py::_find_binning_thresholds`, a
weighted column with more than 255 distinct values calls `_weighted_percentile` 254 times in a
Python loop. Local cost per such column: 41 ms at n=500, 38 ms at 2k, 76 ms at 10k, 182 ms at 30k,
313 ms at 90k. A 100-distinct column costs 0.2-3.6 ms. Grid, classification, continuous 106 wide:
5.36 s at 500 rows, 6.13 at 1k, 5.57 at 2k, 7.36 at 5k, 8.48 at 10k, 17.75 at 30k. Plain minus
ones arm on the same cells: +4.88 s at 500, +7.28 at 10k, +15.17 at 30k; binary and coded
families +0.1 to +3.3 s. So cost is `constant per dense column + linear in n`, which no single
power of n fits: p03b form A predicted 0.53-0.66 of measured at 60-90k and 1.39-1.94 on small
designs.

**D2. The core grid ran in a slower machine state than everything else.** Identical cells, thread
arm k=1 over core grid: median 0.76 (1k), 0.73 (5k), 0.77 (30k) for boosting; forest 0.84-0.85;
lasso 0.87-0.99. Interior cells over the additive mix of core cells: boosting classification
median 0.70 (0.59-0.76, 12 cells), lasso classification 0.69. Within-cell repeats, run
back-to-back, burst up to 1.5x (boosting classification 355 x 30k: 49.78-77.84 s). A 1.5x gate
cannot be passed across sessions that differ by 1.3-1.45x. Much of the 1.4-1.9x over-prediction
of engine and small holdout designs is this offset; the 60-90k under-prediction is a true form
failure (extrapolation from 30k).

**D3. Lasso classification is bimodal.** CPU = c_ep x p x sum over (C, fold) of n_fit x epochs,
c_ep 7.5-12.8 ns locally. Regular fits total 60-90 epochs per fold over the 8 Cs, constant in n,
so cost is c x n x p. Convergence-limited fits approach max_iter=2000 at large C: local 500 x 355
epochs per C [1, 2, 19, 54, 331, 785, 924, 618] (15.1 s) against 2.68 s at 2000 x 355. With
v = 0.8 n min(pi, 1-pi) / p (minority rows per column per fold), every grid cell with v >= 3.3 has
s/(n p) in 3.4e-6 to 7.1e-6; cells with v <= 2.25 span 4.0e-6 to 229e-6. Below the threshold the
cost depends on the data, not the counts: mixed 5000 x 106 at prevalence 0.05 took 24.07 s on the
grid, while a binary design of the same counts ran regular locally (1.31 s). Form A's exponent hit
its bound (1.5) trying to average the two modes: LOCO 0.840, holdouts 0.35-0.47 and 2.6-2.7.

**D4. Lasso regression** is a path of 100 alphas x (5 folds + refit) on a precomputed Gram:
n p^2 to build, p^2 per sweep, plus scaler and overhead linear in n p. Cells run 0.03-1.94 s; many
sit at 3-10 ticks of the 10 ms CPU clock. 500 x 355 cells (0.8 n approx p, ill-conditioned Gram)
take 0.56-0.63 s against 0.15-0.28 s at 1000 x 355.

**D5. Forest.** Presorted best-split search: per tree, `max_features` x n x depth, depth about
log2(n/10) with `min_samples_leaf=10`. Classifier uses sqrt(p) features, regressor all p. Binary
columns saturate (classification, 12 binary: 0.32 s at 500 to 3.64 s at 30k). p03b form A:
regression passes (1.12-1.30), classification 1.26-1.60 with the misses on rare-event cells
(binary 3000 x 44 at prevalence 0.05; hazard design with 25 events).

**D6. Class cut mismatch.** `_cost.py` calls a column continuous above 32 distinct values, but
boosting's expensive path starts above 255. Engine designs have one column each in 33-255, so
this did not cause their misses; integer ages, counts and scores would.

## 2. Forms

All parameters non-negative (fitted as exp of a free value) unless a bound is given. w_b, w_c, w_d
are counts of binary, coded and continuous columns; p is their sum; n is rows passed to `fit`.

**Shape change (all members).** Split continuous at 255: `mid` (33-255 distinct) and `dense`
(> 255). Raise the distinct-count cap in `_cost.py` from 33 to 256; the descriptor becomes four
counts. Forest and lasso forms pool mid with dense. No alias for the old three-count shape.

**Boosting (both tasks), form H, 8 parameters (10 with mid):**

    s = f0 + f1 n + sum_j w_j (a_j + b_j n),  j in {binary, coded, mid, dense}

a_dense carries the weighted-percentile floor; b_j n the histogram and binning scans. `mid` shares
binary/coded mechanics, so candidate H3 ties (a_mid, b_mid) to coded and H4 frees them; choose by
rule S. Rejected on the grid: exponent on n (fitted 1.03 and 0.95, no LOCO gain, leave-30k-out
RMSE 0.289 against 0.214). Stated range: 500 <= n <= 90,000. Above 200,000 rows sklearn subsamples
for binning and drops the weights, so the floor vanishes; `fit_seconds` keeps refusing a point
price above `CALIBRATED_ROWS`. Grid evidence: LOCO RMSE of log seconds 0.159 classification, 0.120
regression (form A: 0.251, 0.195).

**Forest, classification:** `s = f0 + f1 n + p^(beta-1) sum_j w_j a_j r_j(n)`, classes binary,
coded, continuous. Candidates for r: (R1) n^g_j with 0.5 <= g_j <= 1.3; (R2) n log2(n/10)^d_j with
0 <= d_j <= 1.5. Candidates for beta: fixed 0.5 (theory) or free in [0.3, 1]. Plus one prevalence
term, candidate P0 none, P1 multiplier (4 pi (1-pi))^h with 0 <= h <= 1 (purer nodes stop early).
**Regression:** same with beta fixed 1 or free in [0.7, 1.1], no prevalence term. Grid evidence:
regression R2 LOCO 0.111, leave-30k-out 0.118 (R1: 0.115, 0.140); classification R1 and R2 tie on
LOCO (0.159, 0.162).

**Lasso classification:** LC1 `s = f0 + f1 n + c n p` on cells with v >= v0, candidate LC5
`c n p (1 + h / v)`. Class-specific c and free exponents gave no LOCO gain (exponents 1.01, 1.06).
For v < v0 the model returns no point; it returns a range: low = LC1, high = the solver ceiling
`c_ep p n_fit-weighted 2000 x (8 x 5 x 0.8 + 1)` = 66,000 c_ep n p. c_ep is fitted from recorded
`n_iter_` in the new run (seconds over p x sum n_fit x epochs), so the ceiling is a bound by
construction, not a fit. The warning says the fit may be up to the ceiling. v uses the design's
actual outcome mean and encoded width.

v0 rule, fixed now: v0 is the smallest value on the ladder {2, 3, 4, 6, 10} such that every grid
cell with v >= v0, in every family, has all repeats within 1.5x of the LC fit refitted on cells
with v >= v0. If no ladder value qualifies, the pair is unpriced. v0 is never lowered afterwards.

**Lasso regression:** LR1 `s = f0 + n (a + b p + g p^2) + d p^2` for kappa = 0.8 n / p >= 2;
candidate LR2 adds `e p^2 / (kappa - 1)` (slow sweeps as the fold Gram nears singular). For
kappa < 2: unpriced region, explicit refusal message naming rows per column, unless LR2 wins
rule S and holds on the boundary cells, in which case the range extends to kappa >= 1.25. Grid
evidence: LR1 LOCO 0.185 (without d: 0.232), leave-30k-out 0.298, which is why the 90k row and
finer timing (section 3) are needed before this pair can be trusted.

**Fitting, all pairs.** Least squares on log seconds; one observation per cell = median over
blocks; equal weight per cell. 20 starts (log-uniform over +-3 decades around a moment start),
keep the best; require the two best optima to agree within 2% on every grid prediction and the
Jacobian condition number below 1e8 after column scaling, else drop the offending candidate (not
the pair). A parameter at a bound is reported; a candidate with an exponent at a bound loses to
one without.

**Rule S (selection, grid only).** For each candidate compute (i) leave-one-cell-out RMSE of log
seconds and (ii) leave-top-rows-out RMSE (fit n <= 30k, predict 90k cells). Score = max of the two.
Choose the lowest score; a candidate with fewer free parameters or a theory-fixed exponent wins
when within 10% of the best score. The script writes the chosen forms, coefficients and a SHA-256
of both to `p03c-frozen.json` before any code path can open the holdout file.

## 3. Data

p02b suffices to choose candidates (done above) but not to set coefficients: D2, top row at 30k,
no `n_iter_`, no rare prevalence in pure families, no mid columns, 10 ms timing. New run p02c.

**Design: randomized complete blocks, one process, one session.** A block is one pass over every
grid cell, every holdout and every engine design in fresh random order (seed per block committed
beforehand). Holdout and engine records go to `p02c-records/sealed.jsonl`, which the fit script
opens only under `--final`. Sharing blocks removes the D2 offset from the gate without touching
the tolerance; the declared claim becomes "within 1.5x on a machine in the calibration state",
and cross-machine spread stays with `SPREAD = 3.0`. Reviewer should confirm this reading.
Per fit: `process_time_ns` of a fresh child (no 10 ms tick), wall, `n_iter_` for both lassos,
load average and other-process CPU during the fit. Fits under 0.5 s repeat in-process until 0.5 s
and report the mean. A sentinel (boosting 5k x 106 continuous, lasso classification 10k x 106
binary, forest 5k x 106 mixed) runs every 30 minutes; a block whose sentinels sit more than 1.15x
from the run median, or with foreign CPU above 5% of one core, is discarded whole and rerun.
Discard rule is on sentinels only, never on the cells being fitted.

**Grid.** Existing core and interior cells (rows 500, 1k, 2k, 5k, 10k, 30k; widths 12, 106, 355;
four families plus interior mixes), 3 blocks. Additions:
- 90k rows, all families and widths, 2 blocks (holdouts become interpolation).
- Prevalence 0.02 and 0.05 for binary, coded, continuous families at widths 12, 106 and rows 2k,
  10k, 30k (classification only).
- `mid` family: 64 and 200 distinct values, widths 12, 106, rows 1k, 10k, 30k (boosting only).
- Lasso classification boundary: mixed and binary families at (n, p, pi) hitting v in
  {1.5, 2, 3, 4, 6, 10}, two cells per v per family, built by varying pi at widths 106 and 355.
- Lasso regression boundary: kappa in {1.1, 1.25, 1.5, 2, 3} at widths 106 and 355.
The plain (unweighted) arm is not rerun.

**Sealed holdouts (12 designs x applicable tasks, 2 blocks),** all inside the grid hull, none on
a grid point in rows, width, mix or prevalence:

| rows | width (b/c/mid/dense) | prevalence | note |
| --- | --- | --- | --- |
| 700 | 24 (8/8/0/8) | 0.30 | small |
| 1,400 | 180 (60/30/10/80) | 0.40 | wide, v about 2.5: range only if v0 > 2 |
| 3,500 | 60 (0/0/0/60) | 0.15 | dense only |
| 3,500 | 250 (200/40/0/10) | 0.08 | dummy-heavy, rare |
| 7,000 | 40 (5/5/20/10) | 0.50 | mid-heavy |
| 15,000 | 24 (20/4/0/0) | 0.03 | rare, narrow |
| 15,000 | 180 (20/20/0/140) | 0.25 | |
| 22,000 | 250 (100/100/10/40) | 0.50 | |
| 45,000 | 60 (30/10/0/20) | 0.10 | |
| 45,000 | 250 (0/50/0/200) | 0.35 | largest forest regression cell |
| 70,000 | 24 (0/12/0/12) | 0.20 | |
| 70,000 | 180 (120/30/10/20) | 0.06 | |

Generators as p02b (`mixed` uses the harness layout plus dummies) with new seeds; integer-valued
mid columns. **Sealed engine designs:** rerun p09 with a new seed and dump six fresh designs (IPSI
treatment first and last, IPSI outcome last, rare-survival hazard and censoring, ATE outcome), plus
two not used before: a longitudinal censoring design and a binary-outcome ATE design at 20k rows.
2 blocks each. A design whose v < v0 is a range check for lasso classification (measured must lie
in [low / 1.5, ceiling]), not a point check.

**Cost (single process).** Rerun of core and interior about 6.1 h (5.07 h measured for core in
p02b); 90k row about 3.9 h per block, 7.8 h (forest regression is 3.2 h of each); additions about
2 h; holdouts and engine about 4.5 h; sentinels 0.5 h. About 21 h, or 84 vCPU-hours billed on the
4-vCPU runner; thread arm (section 4) about 2.5 h more. The runner must hold a single 24 h
session; blocks checkpoint so a restart resumes at a block boundary, and blocks from a restarted
session are kept only if their sentinels pass. Trim order if the session is cut: second 90k block
for forest regression at width 355 first, then the third block of 30k cells. Sealed cells are
never trimmed.

## 4. Threads

Cloud record: boosting CPU at k=4 over k=1 runs from 1.2-1.5 (binary, coded, 30k x 106) to 5-7
(small cells); the extra CPU is about constant per dense column, 150-250 ms, whatever n is
(continuous 106: +15.0, +16.0, +16.0 s at 1k, 5k, 30k), because binning runs under a thread pool
holding the GIL. Laptop (16 logical): k=16 over k=1 is 2.3-3.2 on dense 106-wide cells, 13-15 on
12-wide binary at 1k; wall beats one thread only at 30k rows or without dense columns.

- Boosting CPU at k: `s_k = s_1 + D_k`, `D_k = g0 + sum_j w_j (u_j + t_j n)`, non-negative, one
  D per (task, k, machine class): cloud k in {2, 4}, laptop k in {8, 16}. Fit D_k on paired
  differences (k and 1 measured back-to-back in the same cell and block), relative loss
  log(s_1 + D_k) - log(measured s_k) with s_1 the measured value. The existing `threads-vm` and
  laptop records are paired within session, so they stay usable; p02c adds 90k cells, mid cells
  and prevalence cells at k = 1, 2, 4, 2 blocks. Boosting wall at k: same form fitted to wall.
- Forest: CPU factor 1.0, wall 1/k (measured 0.50, 0.25), except classification at 1k rows (2.12
  CPU, 1.49 wall): state a floor, wall_k = max(s_1 / k, w0 + w1 p), fitted on the arm.
- Lasso classification: CPU 0.95-1.29, wall 0.40-0.53 at k=4: keep the (rows, factor) points.
- Lasso regression: CPU 3.3-8.9x at k=4 on fits of 0.1-0.4 s (+0.3 to +1.2 s absolute). Replace
  the factor with an additive overhead `s_k = s_1 + o_k`, o_k a constant per k. This is the p03b
  composition failure (1.40).
- Sealed thread checks: boosting at k = 2, 4 on four of the sealed holdouts (700 x 24,
  3,500 x 60, 15,000 x 180, 45,000 x 60) and three engine designs; forest and lasso at k = 4 on
  two each. Same 1.5x on CPU; wall within 1.5x. A failing (pair, k) ships without a threaded
  price and the warning quotes single-thread CPU only. Laptop k = 8, 16 has no sealed set on the
  runner: it ships only if a fresh laptop pass of the same four holdouts agrees within 1.5x, else
  those k are refused with a message.

## 5. Checks and declared outcomes

1. Rule S table per pair, written before unsealing. Expected: H for boosting, R2 for forest
   regression; forest classification and both lassos undetermined.
2. v0 and kappa boundary determined by their rules on grid cells; values recorded in the frozen
   file.
3. Unseal once. Per pair: predicted over measured (cell median) on every sealed holdout and engine
   design, all in [1/1.5, 1.5]. Range designs checked against [low / 1.5, ceiling].
4. Witnesses (CLAUDE.md, terms that vanish): (a) zero a_dense in H: must fail at least one dense
   small-n sealed design; (b) swap dense and binary counts: must fail; (c) drop the prevalence
   term if chosen: must fail a rare design, else the term is removed as unsupported; (d) set
   v0 = 0: must fail a boundary cell. A mutation that still passes means the gate cannot see that
   component, and the component's claim is withdrawn.
5. Unit tests in `tests/unit` for the four-count shape, the range return below v0, the refusal
   below kappa bound and above 90k rows, and form arithmetic against hand values.
6. p08 engine rerun with the shipped `COSTS`: stated cost within 1.5x of the engine's measured
   learner time per design.

Expected outcome, honestly: boosting (both tasks) and forest regression pass; lasso regression
passes if finer timing removes the tick noise; forest classification is at risk on rare-event
designs; lasso classification is at risk on mixed-family designs just above v0.

**If a pair fails:** it ships unpriced (`COSTS` has no entry; the warning says the member is not
priced and why). No refit using sealed data, no v0 or range move, no tolerance change. A later
revision needs a new sealed set. If boosting fails, the cost warning's total is suppressed too,
since boosting dominates default-library time.

## 6. Risks

- The same-session gate is a real narrowing of the claim (section 3). If the reviewer rejects it,
  the alternative is a second sealed session a day later, and D2 says most pairs would then fail
  at 1.5x for reasons unrelated to form.
- Runner noise may discard many blocks; budget assumes at most one discarded block.
- The four-count shape touches `_cost.py` callers and the design scan (distinct counts up to 256
  per column): small cost, but it is an API change inside this row.
- Lasso classification below v0 gets a range up to about 66,000 c_ep n p, which can be 50x the
  regular price. That is what the solver can do (D3), but the warning will look alarming.
- Local microbenchmarks are from a different machine; only the shapes, not the constants, carry.
