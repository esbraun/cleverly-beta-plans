# X138 plan A1, revision 6: algorithm-shaped cost forms

Status: for the runner. Nothing here has been run. Section 1 numbers come from the p02b records
and from scratch fits on them. "Local" means a 4-core container, not the calibration VM. Old
holdout and engine ratios are quoted as diagnosis only. Those sets have been read, so they can
never gate again.

**What the gate is, and what changed.**
- **Unchanged:** the tolerance (1.5x) and the pairs (six (member, task) pairs).
- **Changed after p03b failed:** the measurement conditions.
  - The rev 5 gate (plan A1 rev 5, `p03b-results.txt`) failed for 5 of 6 pairs. Only
    random_forest|regression was priced. That failure stays on record.
  - The rev 6 gate reads: every pair is within 1.5x of CPU seconds measured interleaved with the
    calibration fits on the calibration machine, on each untouched sealed design.
  - A pair that misses ships unpriced.
- **Fixed after any sealed design is read:** every tolerance, range, ladder and threshold.
- **Other machines and other sessions:** they stay with `SPREAD = 3.0`. The replication in
  section 3.6 measures the between-session factor but does not gate.

## 1. Diagnosis

Settings were confirmed in `src/cleverly/learners/library.py` and in the sklearn 1.9.1 source.

**D1. Boosting: the flat floor is weighted binning, not early stopping.**
- **Settings.** `early_stopping=False`, so all 200 iterations run, with 15 leaves. The
  SuperLearner passes `sample_weight=np.ones(n)`.
- **The cost.** A weighted column with more than `max_bins` (255) distinct values calls
  `_weighted_percentile` 254 times in a Python loop.
  - Local cost per such column: 41 ms at 500 rows, 38 ms at 2k, 76 ms at 10k, 182 ms at 30k and
    313 ms at 90k.
  - A column with 100 distinct values costs 0.2-3.6 ms.
- **Consequence.** Cost is a constant per dense column plus a linear term in n, which no single
  power of n fits. p03b form A predicted 0.53-0.66 of measured at 60-90k rows and 1.39-1.94 on
  small designs.

**D2. A drift within the p02b session, slowest in its first ~2 h, confounded with task order.**
- **Size.** Identical cells, thread-arm k=1 over the core grid, median per pair:
  - boosting classification 0.64, boosting regression 0.80;
  - forest 0.84-0.85;
  - lasso 0.87-0.99.
- **Shape.** Core over thread-arm k=1 is 1.35-1.70 for cells from the first hour, and 1.26-1.28
  for cells from hours 1.5-3.5.
- **Within-cell repeats** run back-to-back burst up to 1.5x (boosting classification 355 x 30k:
  49.78-77.84 s).
- **Confound.** The grid set the environment variable `OMP_NUM_THREADS=1`, while the thread arm
  used `thread_limit`. The two differ in configuration as well as in time.
- **Consequence.** Much of rev 5's 1.4-1.9x over-prediction of engine and small holdout designs is
  this drift. The 60-90k under-prediction is a true form failure: extrapolation from 30k.

**D3. Lasso classification is bimodal.**
- **The cost.** CPU = c_ep x p x the sum over (C, fold) of n_fit x epochs. Locally c_ep is
  7.5-12.8 ns.
- **Regular fits** total 60-90 epochs per fold over the 8 Cs, constant in n. So cost is
  c x n x p.
- **Convergence-limited fits** approach `max_iter=2000` at large C.
  - Local 500 x 355: epochs per C are [1, 2, 19, 54, 331, 785, 924, 618], for 15.1 s.
  - 2000 x 355 takes 2.68 s.
- **The variable v** = 0.8 n min(pi, 1 - pi) / p: minority rows per column per fold.
- **Grid cells with v ≥ 3.3**, s / (n p):
  - interior cells: about 2.6e-6;
  - the 500-2000 x 12 cells: 1.0e-5 to 2.0e-5, where the overhead dominates;
  - all repeats: 2.4e-6 to 2.8e-5.
- **Above v = 3**, cells of at least 1 s still spread 2.68x, so a single c n p may not hold.
- **Cells with v ≤ 2.25** span 4.0e-6 to 229e-6.
- **The regime depends on the data, not only on the counts.**
  - Binary 2000 x 355 at v = 2.20 is regular (4.2e-6).
  - Mixed 2000 x 355 at v = 2.19 is slow (1.5e-5).
  - Mixed 5000 x 106 at prevalence 0.05 took 24.07 s on the grid, while a binary design with the
    same counts ran regular locally (1.31 s).

**D4. Lasso regression** runs a path of 100 alphas x (5 folds + refit) on a precomputed Gram.
- **The terms.** Building the Gram costs n p^2, each sweep p^2, and the scaler and overhead are
  linear in n p.
- **Timing resolution.** Cells run 0.03-1.94 s, and many sit at 3-10 ticks of the 10 ms CPU
  clock.
- **Near-singular Gram.** 500 x 355 cells, where 0.8 n is about p, take 0.56-0.63 s against
  0.15-0.28 s at 1000 x 355.

**D5. Forest** uses a presorted best-split search.
- **Per tree** the cost is `max_features` x n x depth, with depth about log2(n/10) under
  `min_samples_leaf=10`.
- **Features.** The classifier uses sqrt(p) features; the regressor uses all p.
- **Binary columns saturate.** Classification at 12 binary columns runs 0.32 s at 500 rows and
  3.64 s at 30k.
- **p03b form A.** Regression passed. Classification missed on rare-event designs.
- **Prevalence effect.** Forest cost at prevalence 0.05 over 0.5 on mixed cells is about 0.85-1.1.

**D6. Class cut mismatch.** `_cost.py` calls a column continuous above 32 distinct values, but
boosting's expensive path starts above `max_bins`. Engine designs have one column each in 33-255,
so this did not cause their misses. Integer ages, counts and scores would.

## 2. Forms

**Notation.**
- Every coefficient is fitted as `exp(theta)` with theta in [-40, 5]. Exponents have the bounds
  given with each form.
- w_b, w_c, w_m and w_d count binary, coded, mid and dense columns; p is their sum.
- n is the number of rows passed to `fit`.

**Shape change (all members): four counts.**
- **The split.** Continuous splits at the estimator's cut: `mid` has 33 to `max_bins` distinct
  values, and `dense` has more than `max_bins`.
- **The cut is derived, not written down.** It is read from
  `HistGradientBoostingClassifier().max_bins` (the number of bins minus 1). A unit test ties the
  constant in `_cost.py` to that attribute, so a library change to `max_bins` fails the test
  instead of silently moving the price.
- **Where distinct values are counted:** on the full design.
  - HGB bins fold-training rows (0.8 n) in 5 fits and all n in the refit.
  - A column with 256 to about 320 integer levels can therefore show 255 or fewer values in a
    fold.
  - The resulting bias is overpricing only, of at most 5/6 of that column's floor. The docstring
    states it.
- **The prefix shortcut.** `column_class` currently reads `values[: 64 * DISTINCT_CAP]`. It
  becomes a fixed prefix of 1,024 values.
  - 256 or more distinct values in the prefix means dense.
  - Otherwise the full column is counted.
  - The design-scan cost test covers both branches.
- **Pooling.** Forest and lasso pool mid with dense.
- **No alias** for the three-count shape. Callers, tests and docs change in the same commit.

**Boosting (both tasks), form H.**

    s = f0 + f1 n + sum_j w_j (a_j + b_j n),  j in {binary, coded, mid, dense}

- **The terms.** a_dense carries the weighted-percentile floor; b_j n carries the histogram and
  binning scans.
- **Candidates.** H3 ties (a_mid, b_mid) to coded, with 8 parameters. H4 frees them, with 10.
- **Rejected on the grid:** an exponent on n. It fitted 1.03 and 0.95, gave no LOCO gain, and its
  leave-30k-out RMSE was 0.289 against 0.214.
- **Stated range:** 500 ≤ n ≤ 90,000. `fit_seconds` refuses a point price above
  `CALIBRATED_ROWS`. Above 200,000 rows, sklearn subsamples for binning and the floor vanishes.
- **p02b evidence.** LOCO RMSE of log seconds is 0.159 for classification and 0.120 for
  regression. Form A had 0.251 and 0.195.

**Forest, classification:** `s = f0 + f1 n + p^(beta-1) sum_j w_j a_j r_j(n)`, with classes
binary, coded and pooled continuous.
- **r candidates:**
  - R1: n^g_j, with g_j in [0.5, 1.3];
  - R2: n log2(n/10)^d_j, with d_j in [0, 1.5].
- **beta candidates:** fixed at 0.5 (theory), or free in [0.3, 1].
- **Prevalence candidates:**
  - P0: none;
  - P1: a multiplier (4 pi (1-pi))^h, with h in [0, 1].

**Forest, regression:** the same form, with beta fixed at 1 or free in [0.7, 1.1], and no
prevalence term. p02b evidence: R2 has LOCO 0.111 and leave-30k-out 0.118; R1 has 0.115 and 0.140.

**Lasso classification.**
- **Candidates on cells with v ≥ v0:**
  - LC1: `s = f0 + f1 n + c n p`;
  - LC5: `c n p (1 + h / v)`.
- v uses the design's actual outcome mean and encoded width.
- **Rejected:** class-specific c and free exponents, which gave no LOCO gain (exponents 1.01 and
  1.06).
- **The v0 rule, fixed now.**
  - v0 is the smallest value on the ladder {2, 3, 4, 6, 10} such that every grid cell with
    v ≥ v0, in every family, has all repeats within 1.5x of LC1 refitted on the cells with
    v ≥ v0.
  - If no ladder value qualifies, the pair is unpriced.
  - v0 is never lowered afterwards.
  - Rule S then chooses LC1 or LC5 on the cells with v ≥ v0.
- **Below v0: not priced.**
  - `COSTS` and the PR count the pair as priced only for v ≥ v0.
  - The warning says "not priced; the solver can take up to X seconds".
- **The ceiling X.** X = (66,000 c_max + u_max) n p.
  - 66,000 = 2000 x (8 x 5 x 0.8 + 1).
  - c_max is the largest per-fit c_ep among epoch-dominated grid fits (at least 5,000 recorded
    epochs), with c_ep = (s - overhead) / (p x the sum of n_fit x epochs).
  - u_max is the largest per-fit overhead allowance: (s - c_ep x the epoch work) / (n p), over all
    grid fits.
  - Both are maxima of measured values, not fits.
- **Grid check on the ceiling.** Every recorded grid fit, in every repeat, lies below its ceiling.
  If any fit exceeds it, no bound is stated, and the message says only "not priced".

**Lasso regression.**
- **Candidates:**
  - LR1: `s = f0 + n (a + b p + g p^2) + d p^2`, for kappa = 0.8 n / p ≥ 2;
  - LR2: LR1 plus `e p^2 / (kappa - 1)`, for slow sweeps as the fold Gram nears singular.
- **Below kappa = 2:** an explicit refusal that names rows per column.
- **The kappa extension, fixed now.** The priced range extends to kappa ≥ 1.25 only if both hold:
  - LR2 wins rule S;
  - every grid cell with 1.25 ≤ kappa < 2 has all repeats within 1.5x of LR2 (the v0 rule's
    criterion).
- **p02b evidence.** LR1 has LOCO 0.185 (0.232 without d) and leave-30k-out 0.298. That is why
  the 90k row and finer timing are needed.

**Fitting (all pairs), restating review 4 N1 for rev 6.**
- **Loss.** Least squares on log seconds. One observation per cell: the median over its
  measurements. Equal weight per cell.
- **Starts.** 20 starts from the seed stream `x138-p03c-starts`.
  - Each theta starts uniform within ±3 decades (±6.91) of a moment start, clipped to [-40, 5].
  - Each exponent starts uniform within its bounds.
- **Winner.** The lowest-cost start with optimizer status > 0 and a Jacobian condition number
  below 1e8 after column scaling.
- **Agreement among starts.** All starts within 1e-6 relative cost of the winner must agree within
  2% on every grid prediction. Otherwise the candidate is dropped, not the pair.
- **LOCO refits** start from the full-data winner.
- **Bounds.** A parameter at a bound is reported. A candidate with an exponent at a bound loses to
  one without.

**Rule S (selection, grid cells only, review 4 N9).**
- **Scores.** For each candidate compute two RMSEs of log seconds, and take the larger:
  - leave-one-cell-out;
  - leave-top-rows-out: fit on n ≤ 30k and predict the 90k cells.
- **Choice.** The lowest score wins. A candidate with fewer free parameters, or a theory-fixed
  exponent, wins when within 10% of the best score.
- **Cells scored.**
  - **Classification (boosting and forest):** forms, r and beta are chosen on prevalence-0.5
    cells. P0 or P1 is then chosen by rule S on all cells with that form fixed. Final
    coefficients use all cells.
  - **Lasso classification:** all cells with v ≥ v0.
  - **Regression:** all cells.
  - **Lasso regression:** cells with kappa ≥ 2, and with kappa ≥ 1.25 when LR2 is scored for the
    extension.

**Screened-role price (review 4 N6).**
- **H, LC1, LC5, LR1 and LR2** are monotone in the counts, so the full design is the maximum.
- **Forest with beta < 1** takes the maximum over the 7 non-empty corners of its 3 pooled classes.
- **Forest with beta = 1** is monotone.

## 3. Data: run p02c

p02b can choose candidates, as section 2 does, but it cannot set coefficients:
- the D2 drift;
- a top row at 30k;
- no `n_iter_`;
- no rare prevalence in pure families;
- no mid columns;
- 10 ms timing.

### 3.1 Protocol

- **Processes.**
  - One parent process runs the queue.
  - Fits run in a worker process that the parent restarts at every sentinel set, about every
    30 minutes.
  - Each new worker runs one small warm-up fit of every member before it times anything.
- **Thread limits.** Every fit, in the grid, the sealed designs, the thread triples and the
  sentinels, runs under `thread_limit(k)` from `cleverly`. The environment is the same
  everywhere, with no OMP or BLAS thread variable set; the parent checks this at start.
- **Per-fit record:**
  - `time.process_time_ns` of the worker around `fit`, which gives ns resolution;
  - wall time;
  - `n_iter_` per C and fold for both lassos;
  - load average;
  - CPU used by other processes during the fit.
- **Short fits.** A fit under 0.5 s repeats in the same worker until 0.5 s, and the mean is
  recorded.
- **Sentinels:**
  - boosting classification 5k x 106 continuous;
  - lasso classification 10k x 106 binary;
  - forest classification 5k x 106 mixed.

  Each member's reading is the median of 3 fits.
- **Burn-in.** The first 60 minutes run sentinel sets only. The reference for each member is the
  median of its burn-in readings.
- **Windows.** A window is the run between two sentinel sets. A window is discarded if either set
  at its ends fails, or if CPU used by other processes exceeds 5% of one core over the window. A
  set fails if either holds:
  - the median over the three members of reading over reference is outside [1/1.10, 1.10];
  - any single member's reading over its reference is outside [1/1.20, 1.20].
- **Requeue.** The fits of a discarded window go back into random positions, drawn from a seeded
  stream, in later windows of the same block.
- **Why this band.** p02b core repeats give a pooled log-sd of single fits of 0.078 for boosting,
  0.077 for lasso and 0.060 for forest.
  - Simulated with medians of 3, the rule discards a window from a stable machine with
    probability 0.005-0.006.
  - The member arm catches drift in one member, which D2 shows for boosting.
- **Stop rules.** On a stop the machine is reported unsuitable, and nothing is fitted.
  - More than 25% of windows are discarded.
  - The single projection (3.4) exceeds 20 h after trimming.
  - Elapsed time reaches 20 h.
- **Checkpoints.**
  - Every fit appends one line to `p02c-records/grid.jsonl` or `sealed.jsonl`.
  - A timing-free ledger, `progress.jsonl`, appends each fit's queue position and window status.
- **Restart.**
  - The parent reloads the committed order and the ledger.
  - It runs 20 minutes of sentinel sets, and resumes at the next fit if the median of those
    readings passes the set rule against the original reference. Otherwise it stops and reports.
  - A fit interrupted mid-way is rerun.
- **Sealed output (review 4 N7).**
  - Sealed fits print only a done line.
  - `sealed.jsonl` is opened only by the fit script under `--final`.
  - At the end of the run its SHA-256 is written to `p02c-records/sealed.sha256`.

### 3.2 Blocks

- **Three randomized complete blocks.** Each block holds every light cell once, in an order shuffled
  from a per-block seed committed before the run. Light cells are:
  - grid cells;
  - sealed designs;
  - engine designs;
  - thread triples;
  - sealed thread checks.
- **Heavy cells.**
  - Heavy cells are forest fits estimated at 60 s or more. A committed manifest lists them,
    estimated from p02b.
  - **Heavy grid cells** are measured once. A seeded cost-balanced allocation puts one third of
    them in each block.
  - **Heavy sealed cells** are measured twice, in a seeded rotation over block pairs (1-2, 2-3 or
    1-3), so each block carries about the same heavy load.
- **Why heavy cells get fewer measurements.**
  - Forest cells of 60 s or more have repeat max/min of 1.005-1.08 in p02b, with two outliers at
    1.31 and 1.45. A third measurement adds little.
  - Randomized allocation keeps block state balanced in expectation.
  - The 20 h cap forces the choice.
- **Medians.** Each cell's value is the median over its measurements.

### 3.3 Cells

**Grid.**
- **Existing core and interior cells:**
  - rows 500, 1k, 2k, 5k, 10k and 30k;
  - widths 12, 106 and 355;
  - four families plus the interior mixes.
- **90k rows.** All families and widths, with one exception committed now (B1): forest regression
  at 90k x 355 runs only the mixed family.
  - Forest regression's form is theory-shaped, it passed at 60-90k in p03b, and forest has the
    lowest noise.
  - The other three cells would cost about 2.7 h, measured once.
- **Prevalence 0.02 and 0.05** (classification), for the binary, coded and continuous families:
  - widths 12 and 106 at rows 2k, 10k and 30k;
  - width 355 at 10k rows;
  - width 106 at 90k rows.
- **`mid` family**, at 64 and 200 integer levels:
  - boosting: widths 12 and 106 at rows 1k, 10k and 30k;
  - forest and lasso, both tasks: 10k x 106.
- **Lasso classification boundary.** Mixed and binary families at v in {1.5, 2, 3, 4, 6, 10}, two
  cells per v per family, built by varying pi at widths 106 and 355.
- **Lasso regression boundary.** kappa in {1.1, 1.25, 1.5, 2, 3} at widths 106 and 355.
- **Thread triples.** k = 1, 2 and 4 run back-to-back in one queue slot.
  - All members: the p02b thread-arm cells (rows 1k, 5k and 30k; widths 12, 106 and 355; four
    families).
  - Boosting adds 90k x 106 continuous and mixed, 10k x 106 mid at 200 levels, and 10k x 106
    binary at prevalence 0.05.
- **Not rerun:** the plain (unweighted) arm.

**Sealed holdouts, all tasks that apply.**

| rows | width (b/c/mid/dense) | prevalence | note |
| --- | --- | --- | --- |
| 500 | 250 (0/50/0/200) | - | regression only; kappa 1.6 (LR2 extension) |
| 700 | 24 (8/8/0/8) | 0.30 | small |
| 1,400 | 180 (60/30/10/80) | 0.40 | wide; v about 2.5 |
| 2,500 | 60 (0/0/60/0) | 0.50 | mid only, 128 levels; witness (e) |
| 3,500 | 60 (0/0/0/60) | 0.15 | dense only; witness (a) |
| 3,500 | 250 (200/40/0/10) | 0.08 | dummy-heavy, rare; witness (b) |
| 5,000 | 40 (10/10/10/10) | 0.025 | rare; witness (c) |
| 7,000 | 40 (5/5/20/10) | 0.50 | mid-heavy |
| 15,000 | 24 (20/4/0/0) | 0.03 | rare, narrow |
| 15,000 | 180 (20/20/0/140) | 0.25 | |
| 22,000 | 250 (100/100/10/40) | 0.50 | |
| 45,000 | 60 (30/10/0/20) | 0.10 | |
| 45,000 | 250 (0/50/0/200) | 0.35 | largest forest regression design |
| 70,000 | 24 (0/12/0/12) | 0.20 | |
| 70,000 | 180 (120/30/10/20) | 0.06 | |

- **Lasso classification v brackets.**
  - All on mixed 140 wide (110/0/0/30), with pi = v p / (0.8 n).
  - Only the pair matching the chosen v0 gates.

  | rows | ladder v0 | above v0 (v = 1.2 v0, gates) | below v0 (v = v0/1.5, witness (d)) |
  | --- | --- | --- | --- |
  | 2,400 | 2 | v 2.4 | v 1.33 |
  | 2,400 | 3 | v 3.6 | v 2 |
  | 3,600 | 4 | v 4.8 | v 2.67 |
  | 3,600 | 6 | v 7.2 | v 4 |
  | 6,500 | 10 | v 12 | v 6.67 |

- **Engine designs.**
  - Rerun p09 with a new seed and dump six fresh designs: IPSI treatment first and last, IPSI
    outcome last, rare-survival hazard and censoring, and ATE outcome.
  - Add two designs not used before: a longitudinal censoring design and a binary-outcome ATE
    design at 20k rows.
- **Generators** are as in p02b, with new seeds. `mixed` uses the harness layout plus dummies.
  Mid columns are integer-valued.
- **Hull check, run before the launch on the design list only** (no timings).
  - For each (sealed design, pair), a linear program tests membership in the convex hull of that
    pair's grid cells in (log n, w_b, w_c, w_m, w_d), plus pi for classification.
  - If 70,000 x 180 is outside forest regression's hull, the 90k x 355 binary cell for forest
    regression is restored (1,481 s estimated).
  - Any other design outside its hull is listed in the frozen file as extrapolation. It still
    gates.
- **Rows per column.** A sealed design with v < v0 is a sanity check for lasso classification,
  not a gate (section 5). A design with kappa < 2 that falls outside the adopted range is a
  refusal check.

**Sealed thread checks.**
- **Boosting**, k = 2 and 4: 700 x 24, 3,500 x 60, 15,000 x 180, 45,000 x 60, and three engine
  designs.
- **Forest and both lassos**, k = 4: 700 x 24 and 15,000 x 180.

### 3.4 Budget and trimming

Budget, estimated from p02b per-cell times, including a worker restart per window and warm-up:

| part | hours |
| --- | --- |
| burn-in | 1.0 |
| light cells, 3 passes (about 930 fits per pass) | 7.3 |
| thread triples, 3 passes | 1.9 |
| heavy grid cells, once (43 fits) | 3.4 |
| heavy sealed cells, twice (8 fits) | 1.6 |
| sentinel sets (about 32) | 0.4 |
| parent and worker overhead | 0.4 |
| **planned total** | **about 16.0** |

- **The single projection (review 4 N7).** It is taken at the end of block 1: elapsed time plus
  block 1's wall time scaled by (planned estimate of the remaining fits) / (planned estimate of
  block 1's fits). It is printed as one number and uses no per-fit sealed time.
- **Trimming.** If the projection exceeds 18 h, which leaves 2 h for discards and a restart, trim
  heavy grid cells in this order and recompute after each item:
  1. forest regression 90k x 106, binary and coded;
  2. forest classification 90k x 355, binary and coded;
  3. forest regression 90k x 12, binary and coded.

  If the projection still exceeds 20 h, stop.
- **Never trimmed:** sealed designs, light cells and thread triples.
- **After a trim** the hull check is rerun. Designs that fall outside are listed as extrapolation
  and still gate.

### 3.5 Freeze and unseal

1. **Fit.** `p03c_fit.py` fits on `grid.jsonl` only and applies rule S, the v0 rule and the
   kappa rule.
2. **Write `p03c-frozen.json`**, holding:
   - the forms and coefficients;
   - v0, the kappa range, c_max and u_max;
   - the witness ratios r per sealed design (section 5);
   - the hull list;
   - a SHA-256 of all of the above.
3. **Commit** `p03c-frozen.json` and `sealed.sha256` to git and push.
4. **Run `--final` once.** It checks the hash of `sealed.jsonl` and the frozen hash, and writes
   `p03c-results.txt`.

### 3.6 Replication (does not gate)

- **When.** After `--final`, on another day or another VM of the same type.
- **What.** The sentinel protocol (burn-in included), then four sealed designs per pair, in
  3 blocks: 700 x 24, 3,500 x 60, 15,000 x 180 and 45,000 x 60. About 1 h.
- **Report.**
  - The session factor f per pair: the median over the four designs of replication over p02c.
  - Each pair's predicted over measured on the replication.
- **If max(f, 1/f) x 1.5 > 3.0 for any pair:** the cost warning and the `_cost.py` docstring say
  that the stated range does not cover the between-session variation observed on the calibration
  machine, and name the factor. `SPREAD` never changes.

## 4. Threads

- **Records.**
  - p02b `threads-vm` and the laptop record are diagnosis and transfer evidence only.
  - The cloud terms are fitted on p02c thread triples, which share the grid's blocks and its
    `thread_limit` mechanism.
- **Boosting, cloud, k in {2, 4}.**
  - CPU is `s_k = s_1 + D_k`, with `D_k = g0 + sum_j w_j (u_j + t_j n)`, non-negative, one per
    (task, k).
  - D_k is fitted on the triples with the loss log(s_1 + D_k) - log(measured s_k), where s_1 is
    the triple's measured value.
  - Wall time uses the same form, fitted to wall.
- **Boosting, laptop, k in {8, 16}: a relative term.**
  - The price is `sum_j (1 + rho_{k,j}) C_j`, where C_j are the cloud H components:
    - C_0 = f0 + f1 n;
    - C_j = w_j (a_j + b_j n).
  - rho_{k,j} ≥ 0 is fitted per cell to (s_k^L - s_1^L) / s_1^L = sum_j rho_{k,j} C_j / sum C.
  - rho_mid = rho_coded is declared, since the laptop record has no mid cells.
  - **Precondition (review 4 N5).** `p03b_fit.agreement` at k = 2 and 4 compares the laptop's
    relative overhead with the cloud triples' on shared cells. It must agree within 1.25x, as a
    median over cells and per family. Otherwise k = 8 and 16 are refused with a message.
  - **Additional check, after `--final`.** A fresh laptop pass at k = 1, 8 and 16 runs the four
    replication designs. Predicted s_k / s_1 must lie within 1.5x of measured. A failing k is
    refused.
  - **Topology.** The statement records the laptop's topology: Windows 11, Intel family 6
    model 186, 10 physical and 16 logical cores, and its P-core and E-core counts, read from the
    OS.
- **Forest.**
  - CPU factor 1.0, wall 1/k, with a fitted floor: wall_k = max(s_1 / k, w0 + w1 p).
  - Measured factors were 0.50 and 0.25, except classification at 1k rows: 2.12 CPU, 1.49 wall.
- **Lasso classification:** the (rows, factor) points at k = 4.
- **Lasso regression:** `s_k = s_1 + o_k`, with o_k a constant per k. This replaces the factor
  behind the p03b composition miss.
- **Above k = 4** for forest and lasso, the rev 5 fallback applies, flagged as extrapolated:
  - CPU is `A_4 x k/4`;
  - wall is `A_4`'s.
- **Above 16 threads:** the 16-thread model x k/16.
- **Gate.** On every sealed thread check (3.3), CPU and wall must each be within 1.5x. A failing
  (pair, k) ships without a threaded price, and the warning quotes single-thread CPU only.

## 5. Checks and declared outcomes

1. **Rule S table per pair**, written into the frozen file. Expected: H for boosting and R2 for
   forest regression. Forest classification and both lassos are undetermined.
2. **v0, the kappa range and the ceiling grid check**, by their rules, recorded in the frozen
   file.
3. **Gate.** For every pair, predicted over measured (cell median) on every sealed design and
   engine design in its priced domain lies in [1/1.5, 1.5]. Designs outside the priced domain:
   - lasso classification with v < v0: a sanity check, measured ≥ LC1 / 1.5. Only this low side
     is evidence. Measured above the ceiling is reported as a ceiling failure and removes the
     bound.
   - lasso regression with kappa below the adopted range: a unit test checks the refusal.
4. **Witnesses (review 4 N4, restored).** Shared rules:
   - Each mutant is the frozen model with one component changed.
   - The script computes r = mutant / model per sealed design and writes it to the frozen file
     before `--final`.
   - A design counts for a witness only where max(r, 1/r) ≥ 2.25 and the main model passed.
   - A witness with no such design is "cannot fail here", recorded before unsealing.
   - A witness fails as required if the mutant is outside 1.5x on at least one counting design.
   - A witness that passes withdraws the component's claim in the docs and the statement. The
     shipped model is never edited.

   | witness | mutation | pairs | target design | pre-run margin (p02b candidates) |
   | --- | --- | --- | --- | --- |
   | (a) | a_dense = 0 | boosting | 3,500 x 60 dense | r about 0.18 |
   | (b) | swap dense and binary counts | boosting, forest | 3,500 x 250 | boosting r about 5; forest from continuous/binary 3.5-9.9x. Lasso: cannot fail here (no class terms) |
   | (c) | drop P1 (if chosen) | forest and boosting classification | 5,000 x 40 at 0.025, 15,000 x 24 at 0.03 | r ≤ 1.24 expected: likely cannot fail here |
   | (d) | v0 = 0 (LC1 below v0) | lasso classification | below-v0 bracket for the chosen v0 | no r (the model refuses); see below |
   | (e) | mid priced as dense; as coded (H4 only) | boosting; forest | 2,500 x 60 mid only; also 7,000 x 40 | as dense r about 7; others from the frozen model |
   | (f) | D_k = 0 | boosting threads | 700 x 24 at k = 4 | r about 0.2 |
   | (g) | o_k = 0 | lasso regression threads | 700 x 24 at k = 4 | r about 0.1 |
   | (h) | kappa term removed (LR1) | lasso regression, if the extension is adopted | 500 x 250 | from the frozen model; otherwise cannot fail here |

   - **(d) is a refusal witness.** The model returns no point below v0, so N4's r is undefined.
     If LC1 fits the below-v0 bracket within 1.5x, the claim that cost is unpredictable below v0
     is withdrawn from the docs. The refusal stays, because v0 is never lowered.
5. **Unit tests** in `tests/unit`:
   - the four-count shape and the `max_bins` tie;
   - the 1,024-value prefix;
   - "not priced; up to X" below v0, and "not priced" alone when the ceiling check failed;
   - the kappa refusal;
   - the refusal above 90k rows;
   - form arithmetic against hand values.
6. **p08 engine rerun** with the shipped `COSTS`: stated cost within 1.5x of the engine's
   measured learner time per design.
7. **`_cost.py` docstring and PR text.**
   - **The gate statement** from the header.
   - **`SPREAD`.** The factor of 2 covers machine state as well as hardware; p02b saw a state
     factor of up to about 1.5 on the calibration VM itself.
   - **The replication factor** from 3.6.

**Expected outcome.**
- **Likely to pass:** boosting (both tasks) and forest regression.
- **Lasso regression** passes if finer timing removes the tick noise.
- **Forest classification** is at risk on rare-event designs.
- **Lasso classification** is likely unpriced. Above v = 3 the grid spreads 2.68x, so "no ladder
  value qualifies" is a likely result. Where it is priced, the engine's rare-event designs may
  fall below v0 and shrink the priced domain.

**If a pair fails.**
- It ships unpriced: `COSTS` has no entry, and the warning says the member is not priced and why.
- Nothing moves: no refit using sealed data, and no move of v0, a range or a tolerance.
- A later revision needs a new sealed set.
- If boosting fails, the cost warning's total is suppressed too, since boosting dominates
  default-library time.

## 6. Risks

- **The gate is narrower than rev 5's claim.** The replication measures the gap; `SPREAD`
  carries it.
- **Discards.** Runner noise may discard many windows. The 25% stop and the 20 h cap end the run
  rather than letting it widen anything.
- **The four-count shape** touches `_cost.py` callers and the design scan. It is an API change
  inside this row.
- **Lasso classification's ceiling** can be 50x the regular price. That is what the solver can do
  (D3), but the warning will look alarming.
- **Long-lived workers.** A worker lives up to 30 minutes, so heap state carries between fits
  inside a window. The warm-up and restarts bound this, and the sentinels would show it as drift.

## Response to review 5

| finding | change made | section |
| --- | --- | --- |
| B1 | Adopted: the window is the discard unit; median-of-3 sentinel readings; reference from a 60 min burn-in; requeue within the block; 25% stop; per-fit checkpoints and resume; one projection at the end of block 1; first trim committed (forest regression 90k x 355 runs mixed only); planned 16 h. Band chosen from p02b: median over members within 1.10x, plus any one member within 1.20x. That is tighter than 1.15x on the median and catches drift in one member (D2), at a simulated false-discard rate of 0.5-0.6% per window. A window needs passing sentinel sets at both ends, so drift that starts mid-window is caught. A hard 20 h stop is added. | 3.1, 3.4 |
| B2 | Adopted: N4 restored for every witness, with r in the frozen file; (c) withdraws a claim only, never edits the model; (d) moved to sealed below-v0 brackets; pre-run margins tabled, with a new design for (e) and (c). Deviation: (d) has no r, because the model refuses below v0, so it is declared a refusal witness. | 5.4 |
| M1 | Adopted: the header states what changed and keeps the rev 5 failure on record; grid, sealed and thread cells share blocks; `thread_limit` everywhere with no thread variables set; replication and docstring added. Deviation: heavy forest cells (60 s or more) are measured once (grid) or twice (sealed) in seeded, balanced block allocations instead of three times. Their repeat spread is 1.005-1.08, so a third measurement adds little, and the 20 h cap binds. | header, 3.1, 3.2, 3.6 |
| M2 | Adopted: below v0 is "not priced; up to X"; the ceiling uses the largest recorded c_ep plus a measured overhead allowance, and a grid check removes the bound on any exceedance; the range check is a sanity check; brackets at 1.2 v0 for each ladder value; likely-unpriced outcome stated; D3 ranges corrected. Addition: matching below-v0 brackets (v0/1.5) carry witness (d). | 2, 3.3, 5 |
| M3 | Adopted: cloud D_k fitted only on p02c triples; laptop term relative (rho on the cloud H components); N5 is the precondition; the laptop holdout pass is an extra check, on ratios; topology recorded. rho_mid = rho_coded is declared, because the laptop has no mid cells. | 4 |
| M4 | Adopted: seed stream, finite bounds, start rule, status > 0, cond < 1e8, LOCO from the winner, the agreement wording, the cells rule S scores (N9), the screen rule per form, done-line-only sealed output, frozen file and sealed hash committed before `--final`. | 2, 3.1, 3.5 |
| M5 | Adopted: rare-prevalence cells at 10k x 355 and 90k x 106; kappa 1.6 design at 500 x 250 with the v0 rule's criterion; 3 blocks for sealed designs under 60 s. mid cells extended to forest and lasso, both tasks, since all four pool mid with dense. Addition: a design-only LP hull check before launch, with a declared restore if 70,000 x 180 falls outside. | 2, 3.2, 3.3 |
| M6 | Adopted (e)-(h). (e) gets a mid-only 2,500 x 60 design (r about 7) besides 7,000 x 40, whose margin is diluted by 20 non-mid columns. | 3.3, 5.4 |
| m1 | Adopted: the cut is read from `max_bins`, with a unit test; counted on the full design, with the overpricing bias (at most 5/6 of one column's floor) stated; prefix fixed at 1,024 values with a fall-through to the full count; the design-scan test covers it. | 2 |
| m2 | Deviation: one parent, plus a worker restarted every window and warmed up once per member, instead of a fresh child per fit. A fresh child costs 1.6-2.9 s of imports per fit (about 2 h over the run) and still times a cold first fit; the warm-up fixes the cold start for every cell. Restarts bound carry-over to 30 minutes, and the sentinels would show it. Wording fixed to "one parent process". | 3.1 |
| m3 | Adopted: D2 reworded, and the environment-variable versus `thread_limit` confound named. | 1 |
| Q3 | Adopted all four conditions: the gate statement in the plan, PR and docstring; the rev 5 failure on record; a non-gating replication with the 3.0 rule; the `SPREAD` docstring corrected; `SPREAD` and the tolerances never widened. | header, 3.6, 5.7 |
