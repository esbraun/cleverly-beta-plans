# X138 plan A1, review 5 (Opus design reviewer, 2026-12-11)

Reviewed: `plan-a1-rev6-draft.md` against review 4's fitting rules, `probes/p03b_fit.py`, the
p03b results, the p02b records (`probes/p02b-records/`, and the laptop arm from
`origin/claude/x138-laptop-threads:rows/X138/probes/p02b-laptop/`; it is not on this branch), and
sklearn 1.9.1 in cleverly-tmle's `.venv`. The scratch scripts are in `/tmp/rv5/`: `d2.py`,
`drift2.py`, `lasso.py`, `sent.py` and `bin.py`. All of them only read records, except `bin.py`,
which times one column.

**Verdict: ready after fixes.** The diagnosis is mostly sound and the forms follow the
mechanisms. The p02c protocol cannot be run as written: the sentinel discard rule would discard
nearly every block, and the 24 h budget has no slack. One witness changes the shipped model
after unsealing, and the witness rules fall back from review 4. Both blockers and all majors can
be fixed in the text without new data. Re-review only section 3 (p02c) and section 5
(witnesses) once they are revised.

## Question 1: is the diagnosis supported?

**D1 (boosting binning): confirmed.**
- `binning.py` lines 80-101: a column with more than `max_bins` = `n_bins - 1` = 255 distinct
  values takes the weighted branch when weights are passed. That branch builds the 254 thresholds
  with a Python list comprehension over `_weighted_percentile`.
- `_BinMapper.fit` (lines 240-256) subsamples above `subsample = int(2e5)` and then sets
  `sample_weight = None`, so the draft's statement about 200k rows is right.
- The thresholds are computed under `Parallel(backend="threading")` (line 287), which supports
  the GIL explanation in section 4.
- Local timing of one column (`bin.py`; 2.5 ms plain at 30k):

  | rows | weighted, dense | weighted, 200 distinct |
  | --- | --- | --- |
  | 500 | 29 ms | 0.1 ms |
  | 2k | 32 ms | 0.1 ms |
  | 10k | 53 ms | 0.3 ms |
  | 30k | 135 ms | 1.3 ms |

  At 2k rows, columns with 256 or 300 distinct values cost about 31 ms. So the cut at 255 is
  real, and a constant plus a linear term in n is the right shape.

**D2 (session offset): the numbers are confirmed, but the explanation is incomplete.** I matched
each thread-arm k=1 cell to the same core cell.
- **Medians.** Boosting: 0.757 at 1k, 0.735 at 5k, 0.769 at 30k. Forest: 0.84-0.85. Lasso:
  0.87-0.99. These match the draft.
- **Split by task.** Boosting classification is 0.64 (27 cells) and boosting regression is 0.80.
- **Run order.** In `run_grid` the core classification cells ran in the first ~1.7 h of the
  session and core regression in hours 1.7-5.1. Interior ran at 5.1-6.3 h and the holdouts
  last.
- **Ratio over time.** For cells of at least 1 s, core over thread k=1 for boosting is:
  - 1.35-1.70 in the first hour;
  - 1.26-1.28 in hours 1.5-3.5.

  Forest and lasso move less than boosting within the same window (1.22 and 1.17 against 1.35).
- **Reading.** The slow state is a drift within the session, mostly a slow first one to two
  hours, and it is member-dependent. It is not a constant offset between sessions. The rev 5
  holdouts *were* in the grid's session, just hours later.
- **What fixes it.** "Same session" does not by itself define a calibration state. The
  randomized blocks are what fix it.
- **One confound.** Grid mode sets `OMP_NUM_THREADS=1` in the environment, while threads mode
  uses `thread_limit(k)` at run time. Part of the gap may come from this configuration and not
  from the machine.

**D3 (lasso classification bimodality): supported in kind, but the quoted ranges are wrong.**
- **The ranges.** The draft says every cell with v ≥ 3.3 has s/(np) in 3.4e-6 to 7.1e-6. The
  records give:
  - 2.6e-6 for interior cells;
  - 1.0e-5 to 2.0e-5 for the 500-2000 x 12 cells, which take 0.1-0.3 s and are dominated by
    overhead and the 10 ms tick;
  - 2.4e-6 to 2.8e-5 for all repeats.
- **Spread among cells of at least 1 s with v ≥ 3.** It is 2.68x (max over min of the cell
  medians). That is above 2.25 = 1.5², so a single `c n p` cannot hold every cell within 1.5x.
  Part of the spread is D2 again: the interior cells ran later.
- **The transition depends on the family.** Binary 2000 x 355 at v = 2.20 is regular
  (4.2e-6), while mixed 2000 x 355 at v = 2.19 is slow (1.5e-5).
- **Verified.** The 24.07 s for mixed 5000 x 106 at prevalence 0.05 is correct.

**Laptop claims: confirmed.**
- k=16 over k=1 is 2.34-3.24 on dense 106-wide cells and 13.5 on binary 12-wide at 1k.
- The laptop is Windows 11 on an Intel hybrid part (family 6, model 186), with 10 physical and
  16 logical cores. This matters for M3.

## Findings

### B1. Blocker: the sentinel discard rule would discard almost every block, and the budget has no room for one discard

**Problem.**
- **Sentinel noise.** Back-to-back core repeats of the declared sentinels vary by:
  - 1.21x for boosting classification at 5k x 106 continuous (6.71-8.12 s);
  - 1.45x for lasso classification at 10k x 106 binary (3.56-5.15 s);
  - 1.01-1.07x for forest.

  Over all core cells of at least 1 s, the 90th percentile of repeat max/min is 1.27-1.32.
- **Too many checks.** A block is a full pass of about 7 h. With a sentinel every 30 minutes,
  each block gets about 14 x 3 single readings, and any one of them outside 1.15x discards it.
- **No slack.** The plan runs 21 h plus 2.5 h of threads on a 24 h session, before the overhead
  of a fresh child per fit (about 3,500 fits at 1-2 s each to spawn and import). There is no
  room for even the one discarded 7 h block that the plan budgets.
- **The reference.** "From the run median" is not known online.
- **Checkpoints.** They sit at block boundaries, so a restart loses up to 7 h.

**Fix.**
- **The discard unit is the window** between two sentinels, not the block.
- **The sentinel reading** is the median of 3 fits for each member. The window statistic is the
  median over the three members of reading divided by reference.
- **The reference** is the median of the readings in a declared 60-minute burn-in, which runs
  sentinels only and absorbs the warm-up seen in D2.
- **Choosing the band.** Choose it now from the p02b repeat distribution, or keep 1.15x on the
  median-of-medians statistic and justify it with that distribution.
- **Requeue.** Fits from a discarded window go back into random positions in later windows of
  the same block.
- **Stop rule.** If more than 25% of windows are discarded, stop and report that the machine is
  unsuitable, without fitting.
- **Checkpoint every fit** (append-only JSONL, as p02b does) and resume at the next fit in the
  block's committed order.
- **Plan for 20 h or less.** Commit the first trim item now (no second 90k block for forest
  regression at width 355) and budget the child-spawn overhead explicitly.
- **Declare one projection point** (review 4 N7): the end of block 1, elapsed time plus the
  remaining fits priced at block 1's per-fit rate. Trim only on that projection.

### B2. Blocker: witness (c) changes the shipped model after unsealing, and the witness rules drop review 4 N4

**Problem.**
- **(c) is a post-unseal model change.** "Drop the prevalence term ... else the term is removed
  as unsupported" picks between two models on sealed data. That contradicts "No refit using
  sealed data". The term entered by rule S on the grid, and the gated model is the one with the
  term.
- **(d) is in-sample.** It tests v0 = 0 on a boundary *grid* cell, which is the data v0 was
  chosen on.
- **N4 is gone.** The draft says only "must fail at least one". It has none of the parts of
  review 4 N4:
  - mutant-over-model ratios computed before unsealing;
  - the two-sided bar `max(r, 1/r) >= 2.25`;
  - judging only on designs where the main model passed;
  - "cannot fail here" declared in advance.

  A mutant whose predicted shift is below 2.25x on every sealed design can pass for reasons
  that say nothing about the component.

**Fix.**
- **Restore N4 for every witness**, with r computed per sealed design from the frozen model and
  written into `p03c-frozen.json`.
- **Witness (c).** If it passes, ship the gated model unchanged and withdraw only the *claim*
  that prevalence matters (docs and statement). Never edit the model.
- **Move (d) to sealed designs.**
- **Check margins before p02c.** For each witness, use the p02b-fitted candidates to confirm
  that at least one sealed design has a margin of 2.25 or more. Where none does, add one. For
  example, (a) at 3,500 x 60 dense-only removes about 60 x 45 ms from a fit of about 4 s, so r
  is about 0.4, which qualifies.

### M1. Major: the same-session gate is acceptable only as an interleaved, conditional claim, stated as such (question 3)

See the recommendation below. The draft's opening line "The gate is unchanged" is not accurate:
the measurement conditions changed after the rev 5 gate failed.

**Fix.**
- **Say what changed.** The gate's tolerance and pairs are unchanged. Its conditions changed after
  p03b failed: the gate is now conditional on the machine state of an interleaved run, and the
  rev 5 failure stays on record.
- **Put grid and sealed cells in the same blocks.** Give them the same number of blocks, or take
  each cell's median only over blocks that every cell has. As drafted, core cells get 3 blocks,
  90k cells and sealed designs 2, so block 3's state enters the grid and not the gate.
- **Use one thread-limiting mechanism.** `thread_limit(k)` everywhere, with the same
  environment, for the grid, the sealed designs and the thread arm.
- **Add the replication and the docstring correction** in the recommendation.

### M2. Major: lasso classification below v0 is a bound, not a price, and its check cannot fail at the top (question 4)

**Problem.**
- **Not a disguised widening, as long as two things hold.** Restricting the point claim to
  v ≥ v0 narrows the domain, with v0 chosen on the grid by a rule fixed now. That is legitimate,
  provided the range below v0 is not counted as "priced" and the range check is not counted as
  passing the gate.
- **The ceiling is not a bound by construction.**
  - `66,000 c_ep n p` checks out: 2000 x (8 x 5 x 0.8 + 1) = 66,000.
  - But c_ep is a *fitted* value, and D3's local c_ep spans 7.5-12.8 ns (1.7x).
  - The scaler and overhead sit outside the epoch count.
- **The check cannot fail at the top.** "Measured in [low/1.5, ceiling]" has only one side that
  can fail.
- **Few designs sit just above v0.** The sealed v values are about 7.0, 2.49, 7.0, 0.90, 70,
  15, 16.7, 35, 60, 50, 467 and 18.7. Only 1,400 x 180 (v = 2.49) sits within 2x above a
  candidate v0, and only if v0 = 2. For v0 in {3, 4, 6} the nearest designs above sit at 7.0.
  Yet the plan's own risk is "mixed-family designs just above v0".
- **The engine designs that matter fall below v0.** The rare-event designs will likely land
  there, which shrinks the priced domain where the engine actually lives.

**Fix.**
- **Report v < v0 as unpriced:** "not priced; the solver can take up to X". In `COSTS` and in
  the PR, the pair counts as priced only for v ≥ v0.
- **Build the ceiling from the maximum recorded c_ep**, plus a measured per-fit overhead
  allowance. Add a grid check that every recorded fit lies below its ceiling, and if any fit
  exceeds it, give no bound.
- **Label the range check a sanity check.** Only its low side is evidence.
- **Add sealed mixed-family designs at v ≈ 1.2 v0 for each ladder value**: v ≈ 2.4, 3.6, 4.8,
  7.2 and 12. Small n keeps them cheap. Only the one matching the chosen v0 gates.
- **State in the expected outcomes** that the observed 2.68x spread above v = 3 makes "no ladder
  value qualifies", and so unpriced, a likely result.
- **Correct D3's ranges** with the numbers above.

### M3. Major: additive thread overheads D_k mix sessions and machines in absolute seconds; review 4 N5 is dropped

**Problem.**
- **D_k is in absolute CPU seconds.** `s_k = s_1 + D_k` adds seconds to the p02c-calibrated s_1.
- **Old session records.**
  - The draft reuses `threads-vm` records from the p02b session, whose state differs by
    0.64-0.85x (D2).
  - The binning floor that D_k carries is exactly the component that drifts most (boosting).
- **The laptop.** Its D_8 and D_16 are Windows seconds on hybrid P/E cores, added to cloud-VM
  s_1.
- **N5 is gone.** The laptop/cloud agreement rule at k = 2 and 4 within 1.25x (review 4 N5,
  implemented in `p03b_fit.agreement`) is replaced by a laptop pass over four holdouts. That
  pass tests the composite, not the transfer.

**Fix.**
- **Fit cloud D_k only on p02c thread cells**, run in the same blocks as the grid. The
  `threads-vm` records become diagnosis only.
- **Make the laptop term relative:** `D_k^laptop / s_1^laptop` per cell, fitted as a factor on
  the matching class components, then applied to the cloud s_1. Keep the N5 agreement rule at
  k = 2 and 4 as the precondition. Keep the four-holdout laptop pass as an additional check, not
  a replacement.
- **Record the laptop's core topology** (P and E cores) in the statement.

### M4. Major: the fitting rules diverge from review 4 and p03b without saying so

| review 4 / p03b rule | rev 6 |
| --- | --- |
| N1: declared bounds; 10 uniform starts within the bounds from a named seed stream; winner = lowest-cost start with status > 0 and cond < 1e8; leave-one-cell-out refits start from the full-data winner | Exponent bounds only; other parameters exp-unbounded; 20 log-uniform starts ±3 decades, no seed named; status > 0 and the LOCO start rule not stated |
| Winner choice | New: "two best optima agree within 2%". As worded, a worse local optimum in second place drops a good candidate |
| N9: select on prevalence-0.5 cells, then fit prevalence on all cells | Prevalence cells and P1 inside rule S; unstated whether rule S uses all cells |
| N6: screened-role price under (A) is the max over corners | Not restated for H, forest R1/R2 and LC1. H and LC1 are monotone in counts, so the full design is the max. Forest with `p^(beta-1)` has (A)'s quasi-convex structure, so the corners rule holds |
| N7: holdout timings never printed | Not stated for `sealed.jsonl` |
| N4: two-sided mutation bar | Dropped (B2) |
| N5: laptop agreement | Dropped (M3) |

**Fix.**
- **Restate each rule explicitly.**
- **Name the seed stream** (`x138-p03c-starts`) and give finite bounds on every free parameter.
- **Agreement among starts:** "all starts within 1e-6 relative cost of the best agree within 2%
  on every grid prediction".
- **Keep status > 0, and keep LOCO refits starting from the full-data winner.**
- **Say which cells rule S scores.**
- **Restate the screen rule** per form, as in the table.
- **Sealed fits print only a done line.**
- **Commit `p03c-frozen.json`, plus a SHA-256 of `sealed.jsonl` taken at the end of the run, to
  git** before `--final` runs.

### M5. Major: the sealed set leaves gaps in the joint hull and has too few replicates

**Problem.**
- **Outside the joint hull.** The rare-prevalence grid cells stop at width 106 and 30k rows, but
  three sealed designs sit outside that box:
  - 70,000 x 180 at prevalence 0.06;
  - 3,500 x 250 at 0.08;
  - 15,000 x 24 at 0.03, which is inside.

  So "inside the grid hull" holds per factor, not jointly.
- **No sealed check of the kappa extension.** No sealed lasso-regression design has kappa in
  [1.25, 2). The kappa extension would ship unchecked, and "holds on the boundary cells" has no
  stated criterion.
- **Two blocks are thin for a 1.5x gate.** A 2-block median is the mean of two fits, against a
  per-fit noise whose 90th-percentile max/min is 1.3.
- **No `mid` evidence for forest and lasso.** The `mid` family is boosting-only on the grid,
  but forest and lasso pool `mid` with dense, with no grid evidence.

**Fix.**
- **Extend the rare-prevalence cells** to width 355 at 10k rows and to 90k rows at width 106,
  for classification. Forest and lasso cost under 2 minutes there; boosting about 1 minute.
- **Add one sealed design at kappa ≈ 1.6**, 500 x 250, regression.
- **Make the kappa criterion** the v0 rule's: all repeats within 1.5x.
- **Use 3 blocks for every sealed design under 60 s.**
- **Add `mid` cells for forest classification** at 10k x 106.

### M6. Major: components without witnesses

CLAUDE.md asks for a nonzero witness wherever a term can vanish. Four components have none:
- the `mid` class (under H4);
- D_k (threads);
- the lasso-regression overhead o_k;
- the kappa refusal.

**Fix.** Add four witnesses under B2's rules:
- (e) price `mid` as coded and as dense. Expect a failure on 7,000 x 40 mid-heavy.
- (f) D_k = 0 on the sealed boosting thread checks.
- (g) o_k = 0 on the lasso-regression k = 4 checks.
- (h) the kappa ≥ 1.25 extension against the new sealed kappa design.

### m1. Minor: the four-count shape API (question 5)

The split is right: it follows sklearn's actual branch. Settle four details:
- **Derive the cut from the estimator.** Use `n_bins - 1` from `max_bins`, not a literal 255,
  and add a unit test that ties the two together. Otherwise a later library change to
  `max_bins` silently breaks the price.
- **Say where distinct values are counted.** HGB sees fold-training rows (0.8 n) and the final
  refit on n. A 256-300-level integer column at 500 rows has fewer than 255 observed values and
  costs 0.1 ms, not 30 ms. Count on the full design and state the resulting bias, or count on an
  0.8 n subsample.
- **Rescale the prefix shortcut.** `column_class` uses a prefix of `64 * DISTINCT_CAP` values.
  At a cap of 256 that is a 16k-value prefix, so rescale it or drop it, and have the
  design-scan cost test cover it.
- **What is already right.** No alias, and the callers, tests and docs change in the same
  commit, as CLAUDE.md requires.

### m2. Minor: timing in a fresh child

- **Warm up before timing.** A fresh child times cold first fits for large cells and warm,
  repeated fits for cells under 0.5 s. Run one tiny warm-up fit of the same member in each
  child before timing.
- **Fix the wording.** "One process" should be "one parent process".

### m3. Minor: wording in D2

- **Replace "slower machine state than everything else"** with "a drift within the session,
  slowest in its first ~2 h, confounded with task order".
- **Name the configuration confound** (environment variable against `thread_limit`).

## Question 3 recommendation (the flagged decision)

**Accept the interleaved same-session gate, with conditions. It is honest, and it does not hide
a miss.**

**Why the claim was always conditional.** The 1.5x tolerance was always a claim about *model*
error on one calibration VM. Machine and state variation was always assigned to `SPREAD`, whose
docstring already says 1.5 x "a declared factor of 2 for other hardware, which no run has
measured". The p02b records show the D2 drift *within* one session, and rev 5's holdouts already
shared the grid's session. Randomized complete blocks turn that drift into balanced noise. That
is the correct design for measuring model error, and it is not a widening.

**Where it would hide something.** It hides a miss only if the shipped text implies 1.5x on any
machine, or if `SPREAD`'s factor of 2 is left untested when D2 shows that the state alone moves
the calibration VM by 1.3-1.55x.

**Conditions.**
1. **State the conditions of the gate.** Write the reading the draft flags into the plan, the
   PR and the `_cost.py` docstring: "within 1.5x of CPU seconds measured interleaved with the
   calibration fits on the calibration machine". Keep rev 5's failure on record.
2. **Replicate in a second session.** On another day or VM, rerun the sentinels and four sealed
   designs per pair. This is cheap, about 1 h. Report the session factor; it does not gate
   pricing.
   - **If the factor times 1.5 exceeds `SPREAD` = 3.0**, that is a factor above 2. Then the
     warning and docstring must say that the stated range does not cover the observed
     variation between sessions, and must name the factor. Do not change `SPREAD` to pass.
3. **Correct the `_cost.py` docstring.** The factor of 2 covers machine state as well as
   hardware, and p02b observed a state factor of up to about 1.5 on the calibration VM itself.
4. **Satisfy B1 and M1** (burn-in, equal blocks, one mechanism for thread limits). Without
   them, "the calibration state" is undefined.

The draft's fallback is a second sealed session as the gate. It would test something real, but
that thing is a hardware/state claim the product does not make at 1.5x. Use the replication in
condition 2 instead.
