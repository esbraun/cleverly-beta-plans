# X138 plan A1, revision 6.4: algorithm-shaped cost forms

Status: for the runner. Revision 6.1 resolves review 6, and revision 6.2 applies review 7's
minor fixes (tables at the end). Attempt 1 of p02c stopped on its discard rule; revision 6.3
moves the closing sentinel set into a fresh worker and restates the budget (section 7).
Attempt 2 stopped when the cloud VM rebooted; revision 6.4 lets an attempt continue across a
VM reboot under the crash-restart rules, checked against the original reference (section 8).
No sealed record has been read. Section 1 numbers, the witness margins in 5.4, the hull list in 3.3 and the budget in 3.4
come from the p02b records and from scratch fits on them (scripts under `/tmp`, records only). "Local" means a 4-core container, not the calibration VM. Old
holdout and engine ratios are quoted as diagnosis only. Those sets have been read, so they can
never gate again.

**What the gate is, and what changed.**
- **Unchanged:** the tolerance (1.5x) and the pairs (six (member, task) pairs).
- **Changed after p03b failed:** the measurement conditions.
  - The rev 5 gate (plan A1 rev 5, `p03b-results.txt`) failed for 5 of 6 pairs. Only
    random_forest|regression was priced. That failure stays on record.
  - The rev 6 gate reads: every pair is within 1.5x of CPU seconds measured interleaved with the
    calibration fits on the calibration machine, on each untouched sealed design.
  - "The calibration machine" is one attempt of p02c: one launch, one burn-in reference, one
    CPU model and core count. Rev 6.4 lets the attempt span VM boots; every window on every boot
    is held to that one reference (3.1, section 8).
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
    v ≥ v0, in every family, has its cell median (the fitting unit below) within 1.5x of LC1
    refitted on the cells with v ≥ v0.
  - **Why cell medians (review 6 m3).** The gate compares cell medians, and this rule decides
    where the gate applies, so it uses the same unit. Single repeats would decide the domain on
    timing bursts: in p02b about 4% of single lasso fits sit more than 1.16x from their cell
    mean, which leaves a few-hundred-repeat rule only about 1.25x of room.
  - If no ladder value qualifies, the pair is unpriced.
  - v0 is never lowered afterwards.
  - Rule S then chooses LC1 or LC5 on the cells with v ≥ v0.
- **Below v0: not priced.**
  - `COSTS` and the PR count the pair as priced only for v ≥ v0.
  - The warning says "not priced; the solver can take up to X seconds".
- **The ceiling X.** X = (66,000 c_max + u_max) n p.
  - 66,000 = 2000 x (8 x 5 x 0.8 + 1).
  - Epoch work E of a fit is the sum over (C, fold) and the refit of n_fit x epochs, from the
    recorded `n_iter_`.
  - **c_max** is the maximum, over grid fits with E / n ≥ 5,000 epochs, of s / (p E). The
    overhead is not subtracted, so c_max includes it and is conservative.
  - **u_max** is the maximum, over grid fits with at most 200 total epochs, of s / (n p).
  - Both are maxima of single measured fits, not fitted values, and neither is defined in terms
    of the other (review 6 m4).
- **Grid check on the ceiling.** Every recorded grid fit, in every repeat, lies below its ceiling.
  If any fit exceeds it, no bound is stated, and the message says only "not priced".

**Lasso regression.**
- **Candidates:**
  - LR1: `s = f0 + n (a + b p + g p^2) + d p^2`, for kappa = 0.8 n / p ≥ 2;
  - LR2: LR1 plus `e p^2 / (kappa - 1)`, for slow sweeps as the fold Gram nears singular.
- **Below kappa = 2:** an explicit refusal that names rows per column.
- **The kappa extension, fixed now.** The priced range extends to kappa ≥ 1.25 only if both hold:
  - LR2 wins rule S;
  - every grid cell with 1.25 ≤ kappa < 2 has its cell median within 1.5x of LR2 (the v0 rule's
    criterion and unit).
- **Sealed extension gates.** 500 x 250 (kappa 1.6) and 560 x 355 (kappa 1.26). If the extension
  is not adopted, both are refusal checks.
- **Fitted and scored cells.** Rule S first compares LR1 and LR2, each fitted on and scored on
  the grid cells with kappa ≥ 1.25. If LR2 wins and passes the kappa rule, it ships with the
  range kappa ≥ 1.25. Otherwise rule S is applied again to LR1 and LR2, each refitted and scored
  on the cells with kappa ≥ 2, and the winner ships with the range kappa ≥ 2. The kappa 1.1
  cells enter no fit; LR2's predicted over measured on them is reported only.
- **p02b evidence.** LR1 has LOCO 0.185 (0.232 without d) and leave-30k-out 0.298. That is why
  the 90k row and finer timing are needed.

**Fitting (all pairs), restating review 4 N1 for rev 6.**
- **Loss.** Least squares on log seconds. One observation per cell: the median over its
  measurements. Equal weight per cell.
- **Starts.** 20 starts from the seed stream `x138-p03c-starts`, parts (member, task, candidate).
  - **The moment start (review 6 M4.7).** Write the candidate as K additive terms, each a
    coefficient exp(theta_j) times a regressor x_j (for example n, w_dense, w_dense n, n p, or
    p^(beta-1) w_j n log2(n/10)^d_j), with every exponent at the midpoint of its bounds. Then
    theta_j's moment start is the median, over grid cells with x_j > 0, of log(s / (K x_j)): the
    value at which term j alone would carry 1/K of the measured seconds.
  - Start 1 is the moment start itself, with exponents at their midpoints. Starts 2-20 draw each
    theta uniform within ±3 decades (±6.91) of its moment start, clipped to [-40, 5], and each
    exponent uniform within its bounds.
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
  - **Lasso regression:** as stated under Lasso regression (fitted and scored cells).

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
  - Fits run in a worker process. A sentinel set between windows runs in a fresh worker: the
    parent ends the worker that ran the window, starts a new one, and the new worker's warm-up
    precedes the set (rev 6.3, section 7). That worker then runs the next window's fits, so the
    set's readings, which also open the next window, are taken in the worker that runs it. The
    first window after the burn-in or restart settling runs in the worker that ran their last
    set. In the burn-in and in restart settling, one worker runs the sets and is replaced every
    30 minutes. Every set is therefore read in a worker that has run only warm-up fits and
    sentinel sets, the same state as the burn-in sets that make the reference.
  - Each new worker runs one small warm-up fit of every member before it times anything.
- **Thread limits.** Every fit, in the grid, the sealed designs, the thread triples and the
  sentinels, runs under `thread_limit(k)` from `cleverly`. The environment is the same
  everywhere, with no OMP or BLAS thread variable set; the parent checks this at start.
- **Per-fit record:**
  - `time.process_time_ns` of the worker around `fit`, which gives ns resolution;
  - wall time;
  - `n_iter_` per C and fold for both lassos;
  - load average.
- **Short fits.** A fit under 0.5 s repeats in the same worker until 0.5 s, and the mean is
  recorded.
- **Sentinels:**
  - boosting classification 5k x 106 continuous;
  - lasso classification 10k x 106 binary;
  - forest classification 5k x 106 mixed.

  A set is one reading per member; each member's reading is the median of 3 fits. A set takes
  about 41 s at p02b speed.
- **Burn-in (review 6 M1).** The burn-in runs sentinel sets only.
  - It lasts at least 60 minutes.
  - **End rule.** After each set from minute 60 on, the parent compares, for every member, the
    median of the readings of the last 20 minutes with the median of the readings of the 20
    minutes before them. The burn-in ends when that ratio lies in [1/1.05, 1.05] for all three
    members.
  - **Reference.** Each member's reference is the median of its readings over the last 40
    minutes of the burn-in.
  - **Cap.** If the end rule has not held by 3 h, the run stops and reports the machine
    unsuitable.
  - **Why this rule.** D2 shows a slow first hour and then a stable state, so a clock-ended
    burn-in can take the slow phase as the reference, and every later set then fails. About 25
    sets fall in 20 minutes. With p02b's single-fit log-sd of 0.06-0.08, a median of 3 has a
    log-sd of about 0.05-0.06, and a 20-minute median of about 25 readings about 0.014. The
    difference of two such medians has a log-sd of about 0.02, so 1.05 is about 2.5 sd: a stable
    machine ends the burn-in at its first check with high probability, and a phase still drifting
    by 5% in 20 minutes does not end it. Attempt 1 measured a set log-sd of 0.015-0.021 on the
    VM (section 7), well under this assumption, and its burn-in ended at the first check.
- **Windows (review 6 M4.3).**
  - **Boundary rule.** A sentinel set runs after the first fit that ends 30 minutes or more after
    the end of the previous set, and after the last fit of each block. A window is the run of
    fits between two consecutive sets. Windows never span blocks: the set that closes a block
    also opens the next one.
  - **Discard.** A window is discarded if either set at its ends fails, or if CPU used by other
    processes exceeds 5% of one core over the window. The parent measures that CPU from
    `/proc/stat` over the whole window, from its first fit to the end of its closing set: total
    busy time minus the window worker's CPU over the window, the whole CPU of the fresh worker
    that ran the closing set, and the parent's own. It does not use fit records.
  - **Set rule** (unchanged). A set fails if either holds:
    - the median over the three members of reading over reference is outside [1/1.10, 1.10];
    - any single member's reading over its reference is outside [1/1.20, 1.20].
- **Why this band.** p02b core repeats give a pooled log-sd of single fits of 0.078 for boosting,
  0.077 for lasso and 0.060 for forest.
  - Resampling the empirical p02b repeat deviations (review 6 `band.py`), a stable machine fails
    a set with probability about 1.0%, so a window, which needs two passing sets, is discarded
    with probability about 2%. Rev 6 quoted 0.5-0.6% from a normal simulation; the empirical
    tails are heavier.
  - A drift of 1.1 on all members trips about 48% of sets, and 1.15 about 98%. A drift of 1.2 in
    boosting alone trips about 53%, through the member arm, which D2 calls for.
- **Requeue (review 6 M4.4).**
  - The fits of a discarded window go back into the same block's queue, at positions drawn from
    the stream `x138-p02c-requeue`, parts (block, window index), among the block's fits not yet
    run.
  - If the block has no fits left, the requeued fits form an appended window at the end of the
    block, in an order drawn from the same stream, closed by a set.
  - A fit is requeued until it lands in a passing window.
  - Only measurements from passing windows enter any fit, gate or witness. Discarded measurements
    stay in the records, and the ledger marks them.
- **Crash (review 6 M4.5).** The window open at a crash has no closing set. It is discarded with
  status `crash`, and its completed fits are requeued as above. A crash window does not count
  toward the 25% stop, because it says nothing about machine state; a third restart stops the
  run (below).
- **Restart.**
  - There are two kinds, told apart by /proc/sys/kernel/random/boot_id against the boot of the
    session that ended (rev 6.4, section 8):
    - a **same-boot restart** (the parent died, the VM did not) begins within 2 h of the
      ledger's last line;
    - a **new-boot restart** (the VM rebooted) begins within 6 h of the ledger's last line;
    - any later restart stops the attempt, and the next attempt is a fresh run (3.4).
  - Either kind needs the launch's hardware: the same `nproc` and the same CPU model string
    (the `model name` lines of /proc/cpuinfo), both recorded at launch. A change stops the
    attempt, because a different processor is a different machine, not a machine state.
  - The parent reloads `queue.json` and the ledger, and starts a new worker. The launch checks
    (thread variables, hull, engine design hashes) run again.
  - A same-boot restart runs sentinel sets for at least 40 minutes, under the burn-in end rule
    (last 20 minutes against the 20 minutes before), capped at 1 h. A new-boot restart runs them
    for at least 60 minutes, as long as a burn-in, because D2's slow first hour may recur on a
    fresh boot, capped at 2 h. If the cap is reached, the run stops.
  - It then compares, for each member, the median of the last 20 minutes' readings with the
    original reference, by the set rule. If that passes, the run resumes with a set that opens a
    new window. Otherwise it stops and reports. The reference is never reset, on any boot.
  - A fit interrupted mid-way is rerun.
  - Deviation from review 6 M1: a same-boot restart settles for at least 40 minutes rather than 60,
    because the 20-minute comparison needs two 20-minute halves and the reference is not reset;
    the comparison with the original reference is what protects the gate.
- **Stop rules (review 6 M4.6, m1; rev 6.4).** On a stop the machine is reported unsuitable,
  and nothing is fitted.
  - More than 25% of windows are discarded. This is evaluated at each window close from the 8th
    window on, over all windows closed so far, crash windows excluded.
  - The single projection (3.4) exceeds 18 h after trimming.
  - The burn-in does not end by 3 h, or a restart does not settle or fails its comparison.
  - A third restart, of either kind, would be needed.
  - A restart comes later than its gap limit (2 h same boot, 6 h new boot), or on a different
    `nproc` or CPU model string.
  - The run clock reaches 20 h. The clock counts time the parent is running, from the start of
    the burn-in, including restart settling; downtime between a crash or a reboot and the
    restart is not counted.
- **Records and checkpoints (review 6 M4.8).** Every fit appends one line to exactly one file:

  | file | holds | read by |
  | --- | --- | --- |
  | `p02c-records/grid.jsonl` | grid cells (core, interior, 90k, prevalence, `mid`, both lasso boundary sets) and thread triples | `p03c_fit.py` |
  | `p02c-records/sealed.jsonl` | sealed designs, v brackets, engine designs, sealed thread checks | `--final` only |
  | `p02c-records/sentinels.jsonl` | every sentinel fit: burn-in, windows, restarts | the window rules only |
  | `p02c-records/progress.jsonl` | timing-free ledger: queue position, block, window index, cell key, window status (`pass`, `discarded`, `crash`); the boot id, `nproc` and CPU model at launch and at each restart | the parent |

  - `queue.json` (block orders, heavy allocation, data seeds) and `heavy.json` (the heavy
    manifest with each cell's estimate) are committed before launch.
  - Sentinels have their own file, not tagged lines in `grid.jsonl` as review 6 suggested, so
    that no fit can read them by mistake.
  - Grid, sealed and sentinel records carry the session (0 at launch, n after restart n) and
    the boot sequence number (0 at launch, +1 at each new boot), for the diagnostic only
    (section 8).
- **Seed streams (review 6 M4.9).** All use `p03b_fit.stream` (SHA-256 of the JSON list
  [name, *parts], first 8 bytes little-endian, into `numpy.random.default_rng`):

  | stream | parts | draws |
  | --- | --- | --- |
  | `x138-p02c-order` | block | the block's shuffle of its light cells and heavy share |
  | `x138-p02c-heavy` | none | the heavy grid allocation (3.2) |
  | `x138-p02c-requeue` | block, window index | requeue positions and appended-window order |
  | `x138-p02c-data` | cell key | grid data |
  | `x138-p02c-sealed-data` | design key | sealed and bracket data |
  | `x138-p02c-sentinel-data` | member | sentinel data, the same in every set |
  | `x138-p02c-p09` | none | the p09 engine dump |
  | `x138-p03c-starts` | member, task, candidate | fitting starts (section 2) |

- **Sealed output (review 4 N7).**
  - Sealed fits print only a done line.
  - `sealed.jsonl` is opened only by the fit script under `--final`.
  - At the end of the run its SHA-256 is written to `p02c-records/sealed.sha256`.

### 3.2 Blocks

- **Three randomized complete blocks.** Each block holds once each of the following, plus its
  share of the heavy grid cells, in an order shuffled from `x138-p02c-order`:
  - grid cells under 60 s (light cells);
  - thread triples;
  - every cell that goes to `sealed.jsonl`, whatever its cost: sealed designs, v brackets, engine
    designs and sealed thread checks.
- **Every sealed-file cell is measured three times, once per block, whatever its cost (review 6
  M2).** That includes the 11 forest sealed-file cells estimated at 60 s of wall time or more:
  the 10 sealed designs listed in 3.4 and the forest regression 15,000 x 180 sealed thread check
  at k = 4 (about 63 s). With two measurements the median is their mean, and one burst of up to 1.2x moves it by about 45% of the log
  tolerance; with three, a single burst does not move the median past the other two.
- **Heavy grid cells.**
  - Heavy cells are forest grid fits estimated at 60 s of wall time or more. `heavy.json` lists them with
    their estimates: p02b medians, and for 90k rows the p02b 30k median times the measured
    p02b 90k/30k ratio of the mixed family (2.0-3.3).
  - The 42 heavy grid cells are measured once.
  - **Allocation.** The three trim cells of 3.4 are taken out of the draw and placed in block 3,
    shuffled into its order with its light cells; the other 39 are allocated as follows. Sort
    them by estimated cost, largest first, ties by cell key. Take them in
    consecutive triples; each triple goes one to each block, by a permutation drawn from
    `x138-p02c-heavy`. A leftover cell goes to a block drawn from the same stream. Each block's
    share is then shuffled into its order with its light cells.
- **Why heavy grid cells get one measurement.** Forest cells of 60 s or more have repeat
  max/min of 1.005-1.08 in p02b, with two outliers at 1.31 and 1.45; grid cells are pooled by a
  fit of several parameters across 43 or more cells, so one burst moves the fit far less than it
  moves a gate ratio. Three measurements would add about 6.4 h and breach 20 h. This is a declared
  deviation, kept from rev 6.
- **Medians.** Each cell's value is the median over its measurements from passing windows.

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
  - The hull LP below puts every sealed design inside forest regression's hull without them.
  - The three dropped cells would cost about 1.8 h measured once (binary about 554 s, coded
    about 1,605 s, continuous about 4,261 s, scaled from p02b 30k by the mixed 90k/30k ratio).
    Rev 6's 2.7 h was high (review 6 m1).
- **Prevalence 0.02 and 0.05** (classification), for the binary, coded and continuous families:
  - widths 12 and 106 at rows 2k, 10k and 30k;
  - width 355 at 10k rows;
  - width 106 at 90k rows.
- **`mid` family**, at 64 and 200 integer levels:
  - boosting: widths 12 and 106 at rows 1k, 10k and 30k;
  - forest and lasso, both tasks: 10k x 106.
- **Lasso classification boundary (review 6 M4.1): 24 cells.** Two families: `binary` (all
  columns binary) and `mixed` (85/0/0/21 at width 106, 285/0/0/70 at width 355, binary/coded/
  mid/dense). Each v is reached by pi = v p / (0.8 n) at fixed rows:

  | width | rows | v = 1.5 | 2 | 3 | 4 | 6 | 10 |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | 106 | 5,000 | pi 0.0398 | 0.0530 | 0.0795 | 0.1060 | 0.1590 | 0.2650 |
  | 355 | 10,000 | pi 0.0666 | 0.0888 | 0.1331 | 0.1775 | 0.2663 | 0.4438 |

  Each (width, v) cell runs in both families: 2 x 6 x 2 = 24.
- **Lasso regression boundary (review 6 M4.2): 10 cells**, `mixed` family, rows =
  round(kappa p / 0.8):

  | width | kappa 1.1 | 1.25 | 1.5 | 2 | 3 |
  | --- | --- | --- | --- | --- | --- |
  | 106 | 146 | 166 | 199 | 265 | 398 |
  | 355 | 488 | 555 | 666 | 888 | 1,331 |

  Rows below 500 are intended. At width 106 they are the only way to reach kappa < 2, and two
  widths separate LR2's e term from the p^2 terms. They are grid cells only; no sealed gate has
  fewer than 500 rows.
- **Thread triples.** k = 1, 2 and 4 run back-to-back in one queue slot.
  - All members: the p02b thread-arm cells (rows 1k, 5k and 30k; widths 12, 106 and 355; four
    families).
  - Boosting adds 90k x 106 continuous and mixed, 10k x 106 mid at 200 levels, and 10k x 106
    binary at prevalence 0.05.
- **Not rerun:** the plain (unweighted) arm.

**Sealed holdouts, all tasks that apply.** Mid columns take the level count in the last column
(review 6 M4.10); every count lies within the grid's 64-200.

| rows | width (b/c/mid/dense) | prevalence | mid levels | note |
| --- | --- | --- | --- | --- |
| 500 | 250 (0/50/0/200) | - | - | regression only; kappa 1.6 (LR2 extension) |
| 560 | 355 (0/71/0/284) | - | - | regression only; kappa 1.26; second extension gate; witness (h) (review 6 M3) |
| 700 | 24 (8/8/0/8) | 0.30 | - | small |
| 1,400 | 180 (60/30/10/80) | 0.40 | 200 | wide; v about 2.5 |
| 2,500 | 60 (0/0/60/0) | 0.50 | 128 | mid only; witness (e) on boosting |
| 3,500 | 60 (0/0/0/60) | 0.15 | - | dense only; witness (a) |
| 3,500 | 250 (200/40/0/10) | 0.08 | - | dummy-heavy, rare; witness (b) |
| 5,000 | 40 (10/10/10/10) | 0.025 | 64 | rare; witness (c) |
| 7,000 | 40 (5/5/20/10) | 0.50 | 128 | mid-heavy |
| 15,000 | 24 (20/4/0/0) | 0.03 | - | rare, narrow |
| 15,000 | 180 (20/20/0/140) | 0.25 | - | |
| 18,000 | 60 (0/0/60/0) | 0.50 | 64 | mid only; witness (e) on forest (review 6 M3) |
| 22,000 | 250 (100/100/10/40) | 0.50 | 200 | |
| 45,000 | 60 (30/10/0/20) | 0.10 | - | |
| 45,000 | 250 (0/50/0/200) | 0.35 | - | largest forest regression design |
| 70,000 | 24 (0/12/0/12) | 0.20 | - | |
| 70,000 | 180 (120/30/10/20) | 0.06 | 100 | |

- **Why 18,000 x 60.** Forest "mid as coded" has r of 0.50 (classification) and 0.47
  (regression) at 2,500 x 60 under p02b R2 fits, so 2,500 x 60 does not count for forest. At
  18,000 x 60 it is 0.36 and 0.40 (form A: 0.33 and 0.37), max(r, 1/r) 2.5-3.0. Larger rows
  barely help (0.39 at 30k, 0.38 at 45k for regression), so 18,000 is chosen as the smallest
  design that clears 2.25 for both tasks.
- **Why 560 x 355.** LR2 without its kappa term has r 0.57 at 500 x 250 (kappa 1.6), which does
  not count. At 560 x 355 (kappa 1.26) r is 0.29 (1/r 3.45). It also tests the extension at the
  low end of its range, at the second grid width.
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
  - Rerun p09 with seed stream `x138-p02c-p09` and dump six fresh designs: IPSI treatment first
    and last, IPSI outcome last, rare-survival hazard and censoring, and ATE outcome.
  - Add two designs not used before: a longitudinal censoring design and a binary-outcome ATE
    design at 20k rows.
- **Generators** are as in p02b, with the seed streams of 3.1. `mixed` uses the harness layout
  plus dummies. Mid columns are integer-valued.
- **Hull check (review 6 m5), run now on the design list only (no timings).**
  - **Coordinates.** Boosting, whose form prices mid and dense separately, uses (log n, w_b, w_c,
    w_m, w_d). Forest and both lassos pool mid with dense, so they use (log n, w_b, w_c,
    w_m + w_d). Classification adds min(pi, 1 - pi).
  - **Method.** For each (sealed design, pair), a linear program tests membership in the convex
    hull of that pair's planned grid cells (classification excludes no cell; prevalence-free
    designs enter regression only).
  - **Result (scratch LP, `/tmp/x138r61/hull.py`).** Outside their pair's hull:
    - boosting classification: 5,000 x 40 at 0.025, 70,000 x 24 at 0.20, 70,000 x 180 at 0.06;
    - forest classification: 70,000 x 24 at 0.20;
    - lasso classification: 70,000 x 24 at 0.20.

    Every regression pair holds every sealed design in its hull, 70,000 x 180 and both
    mid-only designs included, so rev 6's restore clause is removed as moot. The v brackets
    are inside lasso classification's hull.
  - The launch script recomputes the list from `queue.json` and stops before the burn-in if it
    differs. Engine designs are added by the same LP after the p09 dump, before launch.
  - Designs outside a hull are listed in the frozen file as extrapolation. They still gate.
- **Rows per column.** A sealed design with v < v0 is a sanity check for lasso classification,
  not a gate (section 5). A design with kappa below the adopted range is a refusal check.

**Sealed thread checks.**
- **Boosting**, k = 2 and 4: 700 x 24, 3,500 x 60, 15,000 x 180, 45,000 x 60, and three engine
  designs.
- **Forest and both lassos**, k = 4: 700 x 24 and 15,000 x 180.

### 3.4 Budget and trimming

Budget from p02b per-cell wall medians: a 0.5 s floor plus 0.05 s per fit; 90k cells scaled from
30k by the measured p02b mixed-family 90k/30k ratio (2.0-3.3); sealed designs by the p03b form A
predictions. Scratch: `/tmp/x138r61/budget.py`.

| part | hours |
| --- | --- |
| burn-in (60 min minimum; up to 3 h) | 1.0 |
| light cells, 3 passes (about 968 fits per pass, 2.32 h each) | 7.0 |
| forest sealed-file cells of 60 s or more, three times (11 cells, 33 fits) | 3.0 |
| heavy grid cells, once (42 fits) | 3.2 |
| thread triples, 3 passes (0.33 h each) | 1.0 |
| sentinel sets (about 36, plus burn-in sets counted above) | 0.45 |
| parent and worker overhead | 0.4 |
| requeue after about 2% false discards | 0.3 |
| **planned total** | **about 16.3** |

- Light cells per pass: core 1.06 h, 90k 0.36, prevalence 0.40, `mid` 0.05, boundary 0.16,
  sealed designs and brackets 0.23, engine 0.03, thread checks 0.03.
- The ten sealed forest cells of 60 s or more (p03b form A predictions): regression 15,000 x 180
  (252 s), 18,000 x 60 (130), 22,000 x 250 (268), 45,000 x 60 (188), 45,000 x 250 (1,502),
  70,000 x 24 (202) and 70,000 x 180 (632); classification 45,000 x 250 (165), 70,000 x 24 (60)
  and 70,000 x 180 (87). Together 0.97 h per pass.
- With a 3 h burn-in the plan is about 18.3 h. p02b core times come from D2's slow state; at
  review 6's reference-session bias of about 1.25 the plan is about 15.5 h.
- **Attempt 1's speed (rev 6.3, section 7).** On the 4-vCPU VM, block 1's wall time was 1.20x
  the queue estimate of its fits. The estimate in `queue.json` (14.08 h for all three blocks)
  counts fits only; the 1.20 includes sets, worker starts and the sealed-file fits. At that
  speed attempt 2 takes about 1.0 + 14.08 x 1.20 = 17.9 h before requeue, and its projection is
  about 17.9 h, under the 18 h limit without a trim. At 1.06 it takes about 15.9 h. The
  projection, its 18 h limit and the 20 h hard stop are unchanged. After both trims the
  projection stops the attempt when block 1 runs slower than about 1.23x its queue estimate
  after a 1 h burn-in.
- **Attempt 2's speed (rev 6.4, section 8).** Block 1 ran at 0.86x the queue estimate (set to
  set, sets and worker starts included). At that speed an attempt takes about
  1.0 + 14.08 x 0.86 = 13.1 h before requeue. The two attempts bracket attempt 3 at about
  13-18 h, plus 1.2-2.5 h per VM reboot (3.1).
- **The single projection (review 4 N7).** It is taken at the end of block 1: run-clock time plus
  block 1's wall time scaled by (planned estimate of the remaining fits) / (planned estimate of
  block 1's fits). It is printed as one number and uses no per-fit sealed time.
  - Rev 6.4: restart settling inside block 1 counts in the run-clock term, once, and is left
    out of block 1's scaled wall time, because it is not block work and does not recur in
    blocks 2 and 3. The fits of a crash window stay in the scaled wall, as discarded windows'
    fits do.
- **Trimming (review 6 m1).** If the projection exceeds 18 h, which leaves 2 h for discards and a
  restart, trim heavy grid cells in this order and recompute after each item:
  1. forest regression 90k x 106, binary and coded (about 170 s and 495 s);
  2. forest classification 90k x 355, coded (about 124 s). Its binary cell (about 57 s) is light
     and stays.

  Together they save about 0.22 h. They are allocated to block 3 (3.2), so the trim always
  removes them. Rev 6's item 3 (forest regression 90k x 12) is dropped: its cells are light. If
  the projection still exceeds 18 h, stop. A projection stop ends the attempt cleanly. Its
  records are archived under p02c-attempt-<i>/ and nothing in them is fitted. Its sealed.jsonl
  is hashed and never opened, so the sealed designs stay sealed. The next attempt is a fresh
  run (new burn-in, all three blocks) from the same queue.json. It never resumes the stopped
  attempt, because block 1 and blocks 2-3 would then rest on different burn-in references.
  A restart within an attempt (3.1) is not a new attempt: it keeps the attempt's reference and
  is held to it.
- **Never trimmed:** sealed-file cells, light cells and thread triples.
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
   - the attempt's sessions and boots (from the ledger), and the boot effect of the
     window-effect diagnostic (section 8), which does not gate;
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
    p02c is one attempt even when it spans VM boots; its within-attempt boot effect (section 8)
    is reported beside f, so a reader can see how much of f a reboot alone produces.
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
4. **Witnesses (review 4 N4, restored; outcomes named per review 6 m2).** Shared rules:
   - Each mutant is the frozen model with one component changed.
   - The script computes r = mutant / model per sealed design and writes it to the frozen file
     before `--final`.
   - **Counting design**, known before unsealing: a design whose r has max(r, 1/r) ≥ 2.25.
   - **"Cannot fail here"**, known before unsealing: no design counts. It is recorded in the
     frozen file.
   - **After unsealing**, a witness **fails as required** if the mutant is outside 1.5x on at
     least one counting design where the main model passed the gate.
   - **"Uninformative"**, known after unsealing: the main model failed the gate on every counting
     design.
   - **Arithmetic (review 6 section 3).** Where the model passed, its ratio q lies in
     [1/1.5, 1.5], and the mutant's ratio is r q. With max(r, 1/r) ≥ 2.25 that is at or beyond
     1.5x, and the edge counts as outside. So a counting design where the model passed always
     makes the witness fail as required, and the only other outcomes are the two named ones.
   - **A witness that cannot fail here or is uninformative withdraws the component's claim** in
     the docs and the statement. The shipped model is never edited.
   - **Pre-run margins** below are r from scratch fits of the candidate forms on p02b records
     (`/tmp/x138r61/witness.py`, `prev.py`, `thr.py`, `h.py`); the frozen model's r replaces them.
     Where two numbers are given they are classification / regression, except in (c), which is
     classification only and gives the two designs.

   | witness | mutation | pairs | design | pre-run r (p02b candidates) | counts? |
   | --- | --- | --- | --- | --- | --- |
   | (a) | a_dense = 0 | boosting | 3,500 x 60 dense | 0.26 / 0.27 (H3) | yes (1/r 3.8, 3.7) |
   | (b) | swap dense and binary counts | boosting | 3,500 x 250 | 5.16 / 5.22 | yes |
   | (b) | same | forest | 3,500 x 250 | 3.43 / 3.84 (R2, beta 0.56 / 0.97) | yes |
   | (b) | same | both lassos | - | 1 (no class terms) | cannot fail here |
   | (c) | drop P1 (if chosen) | boosting classification | 5,000 x 40 at 0.025; 15,000 x 24 at 0.03 | 1.20 (5,000 x 40) / 1.18 (15,000 x 24) at the median candidate h of 0.078; at most 1.49 / 1.44 | no: cannot fail here unless the frozen h ≥ 0.348 (5,000 x 40) or ≥ 0.377 (15,000 x 24) |
   | (c) | same | forest classification | same | 1.17 / 1.15 (same designs) at the median candidate h of 0.066; at most 1.95 / 1.85 | as above |
   | (d) | v0 = 0 (LC1 below v0) | lasso classification | below-v0 bracket for the chosen v0 | none (the model refuses) | refusal witness, below |
   | (e) | mid priced as dense | boosting | 2,500 x 60 mid only; 18,000 x 60 mid only; 7,000 x 40 | 7.09 / 7.65; 4.56 / 4.97; 2.01 / 2.07 | yes, yes, no |
   | (e) | mid priced as coded | boosting (H4 only) | same | 1.00 (p02b has no mid cells, so H4's mid terms are unidentified there) | from the frozen H4 fit on p02c `mid` cells |
   | (e) | mid priced as coded | forest | 2,500 x 60; 18,000 x 60; 7,000 x 40 | 0.50 / 0.47; 0.36 / 0.40 (form A 0.33 / 0.37); 0.65 / 0.65 | no, yes (2.8 / 2.5), no |
   | (f) | D_k = 0 | boosting threads | 700 x 24 at k = 4 | 0.14-0.20 (threads-vm s1/s4 at 1k x 12) | yes |
   | (g) | o_k = 0 | lasso regression threads | 700 x 24 at k = 4 | 0.03-0.13 | yes |
   | (h) | kappa term removed (LR1) | lasso regression, if the extension is adopted | 560 x 355 (kappa 1.26); 500 x 250 (kappa 1.6) | 0.29; 0.57 (LR2) | yes (1/r 3.45), no |

   - **Thin margins, declared.** Forest regression's (e) margin at 18,000 x 60 is 2.5 against the
     2.25 bar, and LR2's e term is identified in p02b only by the 500 x 355 cells (kappa 1.13);
     p02c's kappa boundary cells (3.3) identify it at two widths. If the frozen r falls below
     the bar, the witness is "cannot fail here" and the claim is withdrawn; no design is added
     after the freeze.
   - **(d) is a refusal witness.** The model returns no point below v0, so N4's r is undefined.
     If LC1 fits the below-v0 bracket within 1.5x, the claim that cost is unpredictable below v0
     is withdrawn from the docs, and the refusal text says "outside the validated domain", not
     "unpredictable". The refusal stays, because v0 is never lowered.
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
   - **The gate statement** from the header, including what "the calibration machine" means
     and the number of boots the attempt spanned.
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
- **Long-lived workers.** A worker lives for one window, about 30 minutes and under an hour even
  when a heavy fit starts just before the 30-minute mark, so heap state carries between fits
  inside a window. Attempt 1 showed that this state moved in-worker sentinel sets by up to 1.23x
  (section 7), so rev 6.3 reads every set in a fresh worker. Attempt 1 showed no carry-over
  into the fits themselves at the precision of its repeat cells.
- **A slow phase during the blocks.** Attempt 1's grid fits ran about 12-16% slower over hours
  2.5-5 than in its first and last windows, and its in-worker sets did not track this. If such a
  phase recurs, the fresh-worker sets fail, those windows are discarded, and the 25% stop may
  end the attempt. That is the intended outcome: no band is widened to keep a run going. If
  instead the phase does not reach the small sentinel fits even in a fresh worker, its windows
  pass. Only the post-run window-effect diagnostic (section 7, change 4) would show that, and it
  does not gate (review 8).
- **A long burn-in can trip the projection stop.** At p02b speeds the plan is 15.3 h after the
  burn-in, and the trim saves 0.22 h. So the stop fires when the burn-in exceeds about 2.9 h at
  p02b speed, or when block 1 runs about 1.125x slower than p02b after a 1 h burn-in. No second
  trim tier is declared. By the hull LP, dropping forest regression 90k x 106 continuous or 90k
  x 355 mixed puts 45,000 x 250 or 70,000 x 180 outside the hull, and the hull-safe heavy cells
  total only 0.18 h. The stop is kept and ends the attempt cleanly (3.4). A burn-in can also end
  on a stable slow phase that later speeds up. The window discards and the 25% stop then end
  the attempt in the same way.
- **At attempt 1's speed the projection has almost no room (review 8).** The projection is about
  B + 3.04 x (block 1 wall), where B is the burn-in and 3.04 = 14.08 / 4.63 h of queue estimate.
  Block 1's wall includes the fits of its discarded windows. At 1.20x the projection is about
  17.9 h against 18.22 h with both trims. So a burn-in past about 1.3 h, or one discarded window
  in block 1 (about 0.5 h of fits run again, about +1.5 h of projection), stops the attempt at
  that speed. This is the declared rule, unchanged, and the stop is clean (3.4).
- **VM reboots (rev 6.4, section 8).** The cloud VM can reboot during a run of about 15-18 h;
  attempt 2 met one at 3.3 h of run clock. Each new-boot restart costs 1-2 h of run clock
  (settling) plus the open window's fits. Two restarts are allowed in all. At attempt 1's speed
  (1.20x) a reboot in block 1 makes the projection exceed 18 h and stops the attempt cleanly;
  at attempt 2's speed (0.86x) the plan absorbs two. A reboot can land the VM on another host
  of the same CPU model at a slightly different speed. The set rule against the original
  reference then decides, window by window, as it does for drift on one boot: a host within
  the band passes, a host outside it fails its settling comparison or discards windows. The
  boot effect of the post-run diagnostic reports the size of any such step; it does not gate.
- **The restart record depends on the working tree.** The ledger and records must survive the
  reboot on the VM's disk. If they are lost, the attempt cannot resume; the runner reports and
  does not restore records from a checkpoint commit, because the restored ledger would end
  before the last fits run and the gap would be measured from the restore.
- **Thin witness margins.** Forest regression's (e) at 18,000 x 60 (2.5) and (h) on one p02b
  kappa point may fall below 2.25 in the frozen model. The outcome is then "cannot fail here" and
  a withdrawn claim, declared before unsealing.

## 7. Attempt 1 and changes (rev 6.3)

Attempt 1 of p02c ran rev 6.2 on a 4-vCPU cloud VM. It stopped after about 6.3 h when 6 of its
first 8 windows were discarded, against the 25% limit. Its records are archived under
`p02c-attempt-1/` on `claude/x138-calibrate-c` (PR #1589, not merged). This diagnosis reads only
`grid.jsonl`, `sentinels.jsonl` and `progress.jsonl`. `sealed.jsonl` stays hashed and unopened.

- **The run.**
  - The burn-in ended at its first check, after 60 minutes.
  - Block 1 ran 5.25 h and did 660 of its 1,069 fits.
  - Other-process CPU was 0.4-1.0% in every window, and wall over CPU was 1.00-1.02 in every
    set, so neither stray load nor extra threads caused the discards.
- **The machine was stable in the burn-in.**
  - The burn-in's 97 sets had a log-sd of 0.019 (boosting), 0.015 (forest) and 0.021 (lasso).
  - Its first set in a newly started worker read 0.94-1.03 of the reference.
- **The closing sets measured the window's worker, not the machine.**
  - Closing sets, as reading over reference (boosting, forest, lasso), with the result:

    | window | readings | result |
    | --- | --- | --- |
    | 0 | 1.22, 1.12, 1.21 | fail |
    | 1 | 1.05, 1.04, 1.01 | pass |
    | 2 | 1.12, 1.09, 1.21 | fail |
    | 3 | 1.04, 1.02, 1.00 | pass |
    | 4 | 1.09, 1.09, 1.23 | fail |
    | 5 | 1.16, 1.00, 0.99 | pass |
    | 6 | 0.98, 0.98, 0.97 | pass |
    | 7 | 1.05, 1.02, 1.06 | pass |

    Windows 1, 3 and 5 were discarded because the failing set before them also opened them.
  - Lasso is bimodal across sets: 1.19-1.28 in failing sets against 0.96-1.09 in passing ones,
    and consistent across the 3 fits inside a set. That is a state of the process, not timing
    noise.
  - The failures do not follow the machine. Fitting cell and window effects to the 210 repeated
    grid cells gives a slow phase of 12-16% over windows 2-5. Window 0 was the fastest grid
    window but its set failed. Window 3's fits were 12% slower but its set read about 1.02.
  - In window 4, the grid cell that matches the lasso sentinel (classification 10k x 106 binary)
    read 1.05 of the lasso reference. The closing set's lasso, in the same worker minutes later,
    read 1.23.
  - The failures do not follow the window's content either. Windows 1 and 7 held the heaviest
    fits of the block, the 1,982 s forest regression 90k x 106 and the 90k x 355 lassos, and
    their sets passed.
- **No carry-over into fits.** Within windows, a fit's CPU over its estimate does not depend on
  the previous fit's size (slope -0.009 +- 0.012 per decade of estimated seconds) or on the
  largest fit before it in the window (-0.017 +- 0.014). Position in the window has slope +0.004
  overall, +0.09 +- 0.04 in failing windows. The first 3 fits in a worker read +0.06 +- 0.04. So
  rev 6.3 adds no refresh of the worker inside a window.
- **Speed.** Block 1's wall time was 1.20x the queue estimate of its fits, and grid fits alone
  were 1.19x. Section 3.4 states the budget.

**Changes in rev 6.3.**
1. Every set between windows runs in a fresh worker after its warm-up, and that worker runs the
   next window (3.1). There is still one worker start per window. Sets, burn-in and settling
   sets now share one worker state.
2. Other-process CPU covers the closing set's fresh worker (3.1).
3. Grid and sealed records carry the run clock, the worker pid and the worker's sequence number,
   for diagnosis only.
4. After the run, a diagnostic estimates window effects from repeated grid cells and sets them
   beside the window's set readings. It does not gate.
5. No gate, tolerance, range, band, threshold or `SPREAD` changes, and the budget limits do not
   change.

**Attempt 1's data is not reused.**
- Only windows 6 and 7 passed, about 1.5 h, and their pass rests on in-worker sets, which this
  diagnosis shows do not measure the machine.
- Attempt 2 runs in another session with its own burn-in and reference. Section 3.4 forbids
  mixing sessions within an attempt.
- Attempt 1's `sealed.jsonl` is never opened. Its grid, sentinel and progress records serve
  only this diagnosis.

Attempt 2 is a fresh run from the same `queue.json`. Its records are archived as
`p02c-attempt-2/`.

## 8. Attempt 2 and changes (rev 6.4)

Attempt 2 of p02c ran rev 6.3 on a 4-vCPU cloud VM (its ledger did not record the CPU model). Its records are
archived under `p02c-attempt-2/` on `claude/x138-calibrate-d` (PR #1592, not merged). This
note reads only `progress.jsonl` and `sentinels.jsonl`; `sealed.jsonl` stays hashed and
unopened.

- **The run.**
  - The burn-in ended at its first check, after 60 minutes.
  - Windows 0-2 passed, with closing sets of 0.96-1.08 of the reference. Window 3's closing set
    read 0.92, 0.91 and 0.89 (boosting, forest, lasso): a fast set, median 0.907 against the
    1/1.10 = 0.909 edge, so window 3 was discarded. Other-process CPU was 0.05-0.4%.
  - Block 1 ran at 0.86x the queue estimate of its fits (0.90, 0.90, 0.83, 0.81 by window),
    against attempt 1's 1.20x. Window 4 was open with 43 fits when the VM rebooted, at 3.27 h of
    run clock (about 00:39Z on 12-12). 541 fits had run.
  - The runner relaunched; the harness stopped with "restart on a different VM boot (boot_id
    changed)", as rev 6.3 required.
- **Why the rule must change.** A run planned at 13-18 h of run clock, plus restarts, spans most
  of a day of cloud time. If reboots like this one come every few hours, a rule that stops on
  any reboot makes the attempt nearly impossible to finish, and a stop on a reboot says
  nothing about machine state.
- **Why a reboot can be a restart without weakening the gate.** The gate measures predicted
  over measured on sealed designs whose fits ran in passing windows, and a window passes only
  when both of its sets are within the band of the one burn-in reference. That holds on any
  boot: the reference is not reset, so a new boot whose state differs from the reference fails
  its settling comparison or discards windows, exactly as drift on one boot would. What a
  reboot can change that the sentinels cannot see is the hardware, so the hardware must match.

**Changes in rev 6.4.**
1. **A new boot is a crash restart (3.1).** The open window is discarded with status `crash`
   and its fits requeued; the crash window does not count toward the 25% stop. The reference
   stays the launch's burn-in reference. Rejected: a new burn-in and reference on the new boot,
   which would put windows judged against two references into one attempt.
2. **Hardware must match.** The launch records `nproc` and the CPU model string; every restart
   records them again and stops if either differs. A different processor may change members'
   relative costs in ways three sentinels do not cover.
3. **Longer settling on a new boot:** at least 60 minutes (a burn-in's minimum, for D2's slow
   first hour), capped at 2 h, under the burn-in end rule, then the comparison of the last 20
   minutes' medians with the original reference by the set rule. A same-boot restart keeps 40
   minutes, capped at 1 h, unless no settling has yet completed on its boot (a new-boot restart
   that died mid-settle); then it settles as a new boot (review 9).
4. **Gap.** A new-boot restart must begin within 6 h of the ledger's last line (same boot: 2 h,
   unchanged). A reboot needs the cloud session to resume before the runner can relaunch, which
   may take longer than a crash. With at most two restarts and a 20 h run clock, an attempt
   spans at most about 32 h of wall time.
5. **Restarts.** At most two in all, of either kind, unchanged. Each costs 1-2 h of run clock,
   so a third would not fit the 20 h stop at any measured speed.
6. **Clock.** Unchanged: run clock counts parent time, settling included, downtime excluded.
   The 20 h hard stop applies to it. Each restart stamps its resumed clock in
   `sentinels.jsonl` before any other write, so a session that dies at once does not carry the
   next gap into the clock (review 9).
7. **Projection (3.4).** Restart settling inside block 1 is counted in the run clock but not
   scaled into blocks 2-3. Without this, a 1 h settle in block 1 would add about 3 h to the
   projection for 1 h of actual cost.
8. **Records.** Grid, sealed and sentinel records carry the session and boot sequence number;
   the ledger's launch and restart lines carry the boot id, `nproc` and CPU model. The post-run
   window-effect diagnostic (section 7, change 4) estimates a boot effect beside the window
   effects, from repeated grid cells. It does not gate; the frozen file records it (3.5), and
   the replication (3.6) reports it beside the session factor.
9. **Test hooks.** `P02C_TEST_BOOT_ID` and `P02C_TEST_CPU_MODEL` simulate a reboot on dry
   queues; a real queue refuses to start with either set.
10. **Unchanged:** every gate, tolerance, range, band, threshold and `SPREAD`; the seeds; the
    queue (`queue.json`, `heavy.json`), which the rev 6.4 keys do not touch (the harness
    supplies them and the launch line records them); the sealed-holdout handling; the
    projection limit (18 h), trims and the 20 h hard stop.

**Smoke test (dry queue, `/tmp`).** With the dry queue's shortened clocks, a same-boot crash
resumed after the short settling and completed; a new boot with sentinels in band resumed after the longer settling and
completed; a new boot whose settling sets read 3x the reference stopped on the comparison; a new
boot with a different CPU model string stopped before settling; a real queue refused the test
hooks.

**Budget for attempt 3.** 1.0 h burn-in plus 14.08 h of queue estimate at 0.86-1.20x: about
13.1-17.9 h of run clock, plus about 0.3 h of requeue, plus 1.2-2.5 h per reboot. At attempt
2's speed two reboots fit under 20 h; at attempt 1's speed none does in block 1 (section 6).

**Attempt 2's data is not reused.** Attempt 3 is a fresh run from the same `queue.json`, with
its own burn-in and reference, archived as `p02c-attempt-3/` on `claude/x138-calibrate-e`.
Attempt 2's `sealed.jsonl` is never opened.

## Response to review 5

| finding | change made | section |
| --- | --- | --- |
| B1 | Adopted: the window is the discard unit; median-of-3 sentinel readings; reference from a 60 min burn-in; requeue within the block; 25% stop; per-fit checkpoints and resume; one projection at the end of block 1; first trim committed (forest regression 90k x 355 runs mixed only); planned 16 h. Band chosen from p02b: median over members within 1.10x, plus any one member within 1.20x. That is tighter than 1.15x on the median and catches drift in one member (D2), at a simulated false-discard rate of 0.5-0.6% per window. A window needs passing sentinel sets at both ends, so drift that starts mid-window is caught. A hard 20 h stop is added. | 3.1, 3.4 |
| B2 | Adopted: N4 restored for every witness, with r in the frozen file; (c) withdraws a claim only, never edits the model; (d) moved to sealed below-v0 brackets; pre-run margins tabled, with a new design for (e) and (c). Deviation: (d) has no r, because the model refuses below v0, so it is declared a refusal witness. | 5.4 |
| M1 | Adopted: the header states what changed and keeps the rev 5 failure on record; grid, sealed and thread cells share blocks; `thread_limit` everywhere with no thread variables set; replication and docstring added. Deviation: heavy forest cells (60 s or more) are measured once (grid) or twice (sealed) in seeded, balanced block allocations instead of three times. Their repeat spread is 1.005-1.08, so a third measurement adds little, and the 20 h cap binds (superseded by R6-M2: sealed-file cells are measured three times). | header, 3.1, 3.2, 3.6 |
| M2 | Adopted: below v0 is "not priced; up to X"; the ceiling uses the largest recorded c_ep plus a measured overhead allowance, and a grid check removes the bound on any exceedance; the range check is a sanity check; brackets at 1.2 v0 for each ladder value; likely-unpriced outcome stated; D3 ranges corrected. Addition: matching below-v0 brackets (v0/1.5) carry witness (d). | 2, 3.3, 5 |
| M3 | Adopted: cloud D_k fitted only on p02c triples; laptop term relative (rho on the cloud H components); N5 is the precondition; the laptop holdout pass is an extra check, on ratios; topology recorded. rho_mid = rho_coded is declared, because the laptop has no mid cells. | 4 |
| M4 | Adopted: seed stream, finite bounds, start rule, status > 0, cond < 1e8, LOCO from the winner, the agreement wording, the cells rule S scores (N9), the screen rule per form, done-line-only sealed output, frozen file and sealed hash committed before `--final`. | 2, 3.1, 3.5 |
| M5 | Adopted: rare-prevalence cells at 10k x 355 and 90k x 106; kappa 1.6 design at 500 x 250 with the v0 rule's criterion; 3 blocks for sealed designs under 60 s. mid cells extended to forest and lasso, both tasks, since all four pool mid with dense. Addition: a design-only LP hull check before launch, with a declared restore if 70,000 x 180 falls outside. | 2, 3.2, 3.3 |
| M6 | Adopted (e)-(h). (e) gets a mid-only 2,500 x 60 design (r about 7) besides 7,000 x 40, whose margin is diluted by 20 non-mid columns. | 3.3, 5.4 |
| m1 | Adopted: the cut is read from `max_bins`, with a unit test; counted on the full design, with the overpricing bias (at most 5/6 of one column's floor) stated; prefix fixed at 1,024 values with a fall-through to the full count; the design-scan test covers it. | 2 |
| m2 | Deviation: one parent, plus a worker restarted every window and warmed up once per member, instead of a fresh child per fit. A fresh child costs 1.6-2.9 s of imports per fit (about 2 h over the run) and still times a cold first fit; the warm-up fixes the cold start for every cell. Restarts bound carry-over to 30 minutes, and the sentinels would show it. Wording fixed to "one parent process". | 3.1 |
| m3 | Adopted: D2 reworded, and the environment-variable versus `thread_limit` confound named. | 1 |
| Q3 | Adopted all four conditions: the gate statement in the plan, PR and docstring; the rev 5 failure on record; a non-gating replication with the 3.0 rule; the `SPREAD` docstring corrected; `SPREAD` and the tolerances never widened. | header, 3.6, 5.7 |

## Response to review 6

| finding | change made | section |
| --- | --- | --- |
| R6-M1 | Adopted: the burn-in runs at least 60 minutes and ends when, for every member, the last 20 minutes' median is within 1.05x of the previous 20 minutes' (about 2.5 sd of that difference); the reference is the median of the last 40 minutes; a 3 h cap stops the run. The restart uses the same settling rule before comparing with the original reference. Deviation: the restart settles for at least 40 minutes (two 20-minute halves), not 60, capped at 1 h, because it keeps the original reference rather than setting a new one. Budget: 1 h planned, up to 3 h. | 3.1, 3.4 |
| R6-M2 | Adopted: every sealed-file cell is measured once per block, three times, whatever its cost; the block-pair rotation is removed. The heavy sealed set is now 11 cells (including the forest regression 15,000 x 180 thread check at k = 4; the two new designs add 18,000 x 60 regression), 33 fits, 3.0 h. Heavy grid cells stay at one measurement (declared deviation, unchanged). | 3.2, 3.4 |
| R6-M3 | Adopted: sealed 18,000 x 60 mid-only (64 levels, prevalence 0.5, both tasks) and 560 x 355 regression (0/71/0/284, kappa 1.26), the latter also a second extension gate. Every margin is filled from scratch fits on p02b: forest (e) at 18,000 x 60 is r 0.36 / 0.40, (h) at 560 x 355 is r 0.29. Both clear 2.25; 2,500 x 60 (forest) and 500 x 250 (h) stay but do not count. 18,000 rows was chosen on merit: the forest r barely falls beyond it (0.39 at 30k, 0.38 at 45k). | 3.3, 5.4, 2 |
| R6-M4.1 | Adopted: 24 tuples listed: binary and mixed (85/0/0/21, 285/0/0/70), width 106 at 5,000 rows and width 355 at 10,000 rows, pi = v p / (0.8 n) for v in {1.5, 2, 3, 4, 6, 10}. | 3.3 |
| R6-M4.2 | Adopted: 10 tuples, mixed family, rows = round(kappa p / 0.8): 146-398 at width 106, 488-1,331 at width 355. Rows below 500 are intended (grid only). | 3.3 |
| R6-M4.3 | Adopted: a set runs after the first fit that ends 30 minutes or more after the previous set ends, and after each block's last fit; windows never span blocks; other-process CPU from `/proc/stat` by the parent. | 3.1 |
| R6-M4.4 | Adopted: requeue positions from `x138-p02c-requeue` (block, window) among the block's unrun fits; with none left, an appended window closed by a set; requeued until in a passing window. | 3.1 |
| R6-M4.5 | Adopted: the crash window is discarded (status `crash`) and its fits requeued; the 20 h clock is parent-running time from the burn-in start, restart settling included, downtime excluded. Deviation: crash windows do not count toward the 25% stop, since they say nothing about machine state; a third restart stops the run instead. | 3.1 |
| R6-M4.6 | Adopted: the 25% stop is evaluated at each window close from the 8th on, over all closed windows. | 3.1 |
| R6-M4.7 | Adopted, with the moment start defined rather than dropped: each term's log-coefficient starts at the median over grid cells of log(s / (K x_j)), exponents at bound midpoints; start 1 is that point and starts 2-20 are uniform within 3 decades of it, clipped to the bounds. A log-linear least-squares start was not used because the forms are not log-linear in their terms. | 2 |
| R6-M4.8 | Adopted with one change: `grid.jsonl` holds grid cells and thread triples; `sealed.jsonl` holds sealed designs, v brackets, engine designs and sealed thread checks; sentinels go to their own `sentinels.jsonl` instead of `grid.jsonl`, so no fit can read them by mistake. | 3.1 |
| R6-M4.9 | Adopted: eight named streams (order, heavy, requeue, data, sealed data, sentinel data, p09 dump, starts), all through `p03b_fit.stream`. | 3.1 |
| R6-M4.10 | Adopted: mid levels 200 (1,400 x 180), 128 (2,500 x 60), 64 (5,000 x 40), 128 (7,000 x 40), 64 (18,000 x 60), 200 (22,000 x 250), 100 (70,000 x 180), all within the grid's 64-200. | 3.3 |
| R6-m1 | Adopted: stop if the projection after trimming exceeds 18 h; rev 6's item 3 dropped (light); item 2 now trims only the coded cell, because the binary one (about 57 s) is light. Rechecked: the three dropped 90k x 355 forest regression cells cost about 1.8 h, not 2.7 h; the restore estimate (554 s, not 1,481 s) is moot because the restore clause is removed (m5). | 3.3, 3.4 |
| R6-m2 | Adopted: "cannot fail here" by r alone before unsealing; "uninformative" when the model failed on every counting design; both withdraw the claim; the edge-at-1.5x arithmetic stated. | 5.4 |
| R6-m3 | Adopted: the v0 rule and the kappa extension use cell medians, as the gate does. | 2 |
| R6-m4 | Adopted: c_max is the maximum of s / (p E) over grid fits with at least 5,000 epochs (overhead included, conservative); u_max is the maximum of s / (n p) over grid fits with at most 200 epochs. | 2 |
| R6-m5 | Adopted: the LP was run now in pooled coordinates for forest and lasso (separate mid and dense for boosting). Outside: boosting classification 5,000 x 40, 70,000 x 24 and 70,000 x 180; forest and lasso classification 70,000 x 24. No regression design is outside; the restore clause is removed. The launch script must reproduce the list. | 3.3 |

## Response to review 7

| finding | change made | section |
| --- | --- | --- |
| R7-m1 | Applied as given: a set between windows runs in the worker of the window it closes; the parent then replaces the worker, whose warm-up precedes the next window; burn-in and restart settling replace their worker every 30 minutes. | 3.1 |
| R7-m2 | Applied as given: the three trim cells go to block 3 outside the triple draw (39 cells drawn); a projection stop archives the attempt under `p02c-attempt-<i>/`, hashes and never opens its `sealed.jsonl`, and the next attempt is a fresh run from the same `queue.json`; the long-burn-in risk restated with no second trim tier. | 3.2, 3.4, 6 |
| R7-m3 | Applied as given: 11 heavy sealed-file cells (the forest regression 15,000 x 180 thread check at k = 4 added), 33 fits, 3.0 h; 42 heavy grid cells; the 60 s threshold is wall time. | 3.2, 3.4, response to review 6 |
| R7-m4 | Applied as given: a restart must begin within 2 h of the ledger's last line and on the same `boot_id`, otherwise the attempt stops. Rev 6.4 keeps this for a same-boot restart and adds a new-boot restart (6 h, same hardware, 60-120 min settling, original reference; section 8). | 3.1 |
| R7-m5 | Applied as given: LR1 and LR2 fitted and scored on kappa ≥ 1.25 first, then on kappa ≥ 2 if LR2 does not win and pass; kappa 1.1 cells enter no fit. | 2 |
| nit | Applied: the review 5 M1 row notes that R6-M2 supersedes "twice (sealed)". | response to review 5 |
