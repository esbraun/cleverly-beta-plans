# X139 plan review 4 (rev 3, section 11: PR B)

Reviewer: plan review with the study-design review of its checks (Opus), 2026-12-03. Scope: plan
section 11 (PR B), read against sections 0-1 and 5, `pr-b-exploration.md`, `design-walk.md`, and
the cleverly-tmle working tree `claude/project-thread-fq426a` at `564c2de8` (`longitudinal.py`,
`_longitudinal_targeting.py`, `_longitudinal_nuisance.py`, `_chunked.py`, `_memory.py`, `cox.py`).
Sections 1-10 were not re-reviewed. Scratch experiments are in `/tmp/claude-0/review-plan3/`
(`blas.py`, `fold.py`, `win.py`). Abbreviations: `L`, `T`, `N`, `M`, `C` as in the exploration.

**Verdict: REVISE.** The direction is right. The plan streams the dense node arrays on C2's
resident/replay pattern, drops the `(cU, d)` repeat for the shipped continuation, and documents
C-1's n x M exponent as the estimator's cost. Two claims that carry the design are false on this
tree, though. First, "same calls on fewer rows are bitwise": a matrix-vector product is not
row-batch invariant here, and `cox.py:620-623` says so itself. Second, B2 inherits C2's
`_Walker` without designing the longitudinal walk loop it has to replace. Several cross-row and
side-effect terms are also missing (`floor_cells`, the windows' grid re-basing, the nuisance phase
in the guard). And no acceptance cell runs the streamed path or goes past n = 20,000. Each fix is
local: a rewritten B2 paragraph, B1/B4/B5 claims that match the arithmetic, a fuller B6, and
corrected tests and cells. The parts and their order can stay.

## Findings

### Blockers

**X1. blocker: the "bitwise under blocking" claims fail, because predictions are not row-batch
invariant. B2's replay contract needs kept per-row factors (C2's `HazardSource`), which the plan
never names.** (11.2 B1 generic path, B2, B5; 11.4 tests 1 and 5)

- B1 says the generic blocked path is "bitwise equal to today for row-wise `predict`". B5's test
  asks for `_prefix` "bitwise equal for block sizes 1, 7 and all rows". On this tree's NumPy
  2.5.5 / OpenBLAS, `X @ b` on row subsets differs from the full product in the last bits on
  535-1,092 of 1,003 rows, for blocks of 1, 7 and 64 at d = 7 to 58 (`blas.py`). sklearn 1.9.1
  `Pipeline(StandardScaler, LogisticRegression).predict_proba` per block of 1 or 7 rows differs
  from the full call on 784 and 235 of 2,000 rows (up to 3.7e-15 relative), and the saga member
  does the same. `CoxHazard.hazard_factors`' docstring (`cox.py:620-623`) states the same fact:
  "the scale ... depends on the rows it is computed with in its last bits ... a caller that
  rebuilds the hazards of some rows later keeps the scales of one call". design-walk 2.5 measured
  it as well (p1 3e-16 apart, "7 rows vs 1").
- Consequences:
  - Tests 1 and 5 as written fail on correct code, or pass by luck of the block size. Blocks of
    64 happened to match here.
  - B2's "replayed and resident blocks are bitwise equal" holds only if every per-row prediction
    is made by the same call on the same rows in both paths.
  - The 11-intro claim "only summation and evaluation order change" is true. The bitwise claims
    are not.
- Fix:
  - In B2, adopt C2's `HazardSource` contract (`C:1267-1360`) for every node hazard: each cause,
    the visit hazard at the slot design and at the observed design for non-followers (the
    `factual` path, `L:1176-1185`), and censoring. A `CoxHazard` keeps one `(c,)` scale per node
    and fold from one whole-node `hazard_factors` call, plus the `(M,)` baseline. A
    `StratifiedNelsonAalen` keeps cells while the number of cells is at most a block. Any other
    learner is called per block of one fixed partition, under `_LEARNER_LOCK`.
  - Do the same for `_prefix` (B5) and for B1's linear path: keep `a_i = x_i . w_x` from one
    whole-node product per fold group. That is O(c) memory.
  - Then B5's test is truly bitwise for Cox and SNA: `scale * base` and the row reductions are
    row-wise.
  - Restate test 1. The generic path is bitwise only for a learner whose `predict` is elementwise
    (use one in the test). With sklearn members it is a tolerance check, and an equivalence-check
    item.
  - State the partition contract: one row partition per node, a function of `(c, M, U, B, J, P,
    d)` and `NODE_CELLS` only, never of the budget, `resident` or `n_jobs`. Node construction, the
    `scheduled_visits` sweep, B1's sub-blocks (nested in a walk block, in a fixed order) and the
    walk all use it.

**X2. blocker: B2 does not design the longitudinal walk loop. Taken literally, "follow C2's
`_Walker`" leaves the replay cost, the direction's storage and the resident scope open.**
(11.2 B2)

Today `walk_node` (`T:568-655`) builds a whole-node direction `(E, c, M)` + `(J, c, U, B)` once
per accepted step (`_direction`, `T:528`). It then tilts the whole node per trial into a
whole-node `candidate`, and accepts by swapping states. None of that survives streaming. The plan
has to say:

1. **What a resident block keeps.** Keep the state, plus the direction at the current accepted
   state. Then a resident trial is tilt + evaluate, as today, and acceptance swaps in the block's
   candidate. Alternatively it keeps the state only and recomputes the direction per trial. That
   adds about 450 ns/cell (design-walk 6) on each of about 13 trials per walk, against about
   4 directions today: roughly 2x the walk cost.
2. **What a non-resident block costs per trial.** A trial costs a rebuild (`_node_base`
   transients and the continuation), then replaying t accepted steps (direction + tilt, about
   516 ns/cell each), then the direction, the tilt and the evaluation. With about 3 steps and 8
   halvings per node (exploration 1), a streamed node costs several times a resident one. C2
   amortises this with a ladder: one rebuild evaluates the step and its halves (`LADDER = 4`,
   `ladder_decision`, `C` docstring). B2 should adopt it, with the longitudinal loop's rules
   reproduced exactly: the step doubles back up to its first value after an acceptance,
   `halvings < 2 * max_steps`, `MIN_STEP`. Otherwise it should record the overhead it accepts,
   and an acceptance cell must bound it (M5).
3. **Resident scope.** Today one `bases` list serves the initial and targeted passes of a regime,
   and all nodes' bases are alive together. Say whether resident blocks are per walked node
   (bases rebuilt for the targeted pass, budget reused node by node) or kept across nodes and
   passes. The guard's term (B6) depends on that answer.
4. **The cross-fit training passes.** `_pass(..., train, position, "fit", walk=False)`
   (`L:1588`) builds its own bases (`bases=None`, `L:1306`) for about 0.9 n rows, n_folds times
   per regime. They need the same streamed construction, with `fixed=position`.
5. **The final state.** `soft_outcome` needs the final state of every block. For non-resident
   blocks that is one more rebuild and replay. `start` and `parts` come from the accepted trial's
   committed `(c, P)` arrays.

Fix: replace B2's walk sentence with a short design that covers 1-5. Name the restructured
functions: `walk_node`, `_evaluate` and `_direction` become one block loop with `state(k)`,
`keep(k)` and a trial per block. Name the counters: `replayed`, plus rebuilds per node.

### Majors

**M1. major: `_node_base` has side effects that streaming would repeat. `floor_cells` is
incremented in the builder (`L:1217-1218`), and every rebuild would count again.**
(11.2 B2, "integer sums over blocks")

`self.floor_cells[0/1] += ...` runs inside `_node_base`. Today it runs once per regime for the
shared bases, plus once per cross-fit training pass, because those passes build bases too
(`L:1306`). So today's `bounded_share` already includes the training passes' cells, and an
equivalent implementation must keep that. With rebuilds, each visit to a non-resident block would
add its cells again. `bounded_share` would then depend on `resident`, while test 2 compares only
psi, SE, ICs, steps and halvings, so nothing would catch it. The same holds for
`death_bounded`/`visit_bounded` if they are re-derived on rebuild. They must be per-row flags
taken once, because `run` sums them (`L:1625-1627`).

Fix:
- Split construction into a once-per-node-per-pass sweep, which computes the `scheduled` vector,
  the floor counts and the bounded flags, from a pure block builder used for rebuilds.
- Keep the training passes' floor counting, so the equivalence holds.
- Extend test 2 to compare the whole `ContinuousLongitudinalRecord` (`bounded_share`,
  `jump_bound_share`, `visit_bound_share`, `node_scores`, `steps`) across `resident` all/half/none
  and `n_jobs` 1/4. Add a mutation (count on every rebuild) that must fail. Its witness is a
  fixture with a nonzero floored-cell count at a non-resident block.

**M2. major: B4's windows. The grid-indexed fields need re-basing, and the plan does not list
them. `start` is not bitwise and depends on block composition. Construction must not be
windowed.** (11.2 B4; 11.4 test 4)

- `NodeProblem` holds grid indices that a slice `[w0, M)` moves:
  - `tau` (used by `_mask`, which is `np.arange(M) <= tau`, `T:220`);
  - `bin_of` `(M,)`;
  - `visit_grid` (written as `visit_value[:, :, visit_grid]` and read as
    `weight[:, visit_grid]`). Positions below `w0` would index from the end;
  - `visit_at`, if U is sliced too;
  - the event positions, or B3's `lo`/`hi`/`t_i`.

  Fix: list them and re-base each one. Either slice U to visit-grid positions at or after `w0`,
  together with `lam`'s U axis, or state that U is not sliced and drop the visit-grid entries
  below `w0` from the problem.
- Exactness. Exits, weight, direction and tilt are elementwise or a reverse `cumsum` (`_after`,
  `TJ:212`), so they are bitwise under the slice. But `start = weighted.sum(axis=1)` (`T:257`) is
  NumPy's pairwise sum. Leading zeros change its tree: 309 of 1,200 rows differ (`win.py`). So
  `start`, and `parts` through `node_scores`' `.sum(axis=1)`, change in the last bits. They also
  depend on the block's `min lo`, so on which rows share the block. That is fine under X1's fixed
  partition. Fix: test 4 asserts direction, tilt and `soft` (einsum: 0 differences in `win.py`)
  bitwise, and `start`/`parts` within a scaled tolerance (m3). B4's "the slice is exact" becomes
  "exact in every cell; the row sums change order".
- Construction. The walk arrays are zero before `lo` (exits are zeroed at `u <= entry`, the
  weight too), but the censoring jumps are zeroed only strictly before entry (`closed=True`,
  `L:1205`). `dC` at the entry time enters `retention`, and through `censoring_before` it enters
  the weight at `lo`. `_jumps` also needs the column before the window for its `diff`. A block
  builder that windows construction to `[min lo, M)`, a natural memory saving, would drop the
  censoring jump at a visit time. Fix: say construction runs on the full grid, or starts at
  `searchsorted(grid, entry, "left") - 1`. Add a mutation (windowed construction) whose witness
  is a row whose censoring baseline jumps at its entry time. Ties make that common on L3's
  rounded grid. Also require a stable sort by `lo`, applied to every per-row array (`rows`,
  `unit_weight`, `follow`, `visit_at`, `next_value`, `segment`, `slot`) and undone for `parts`,
  `start` and `soft`.

**M3. major: B3's forward cumulative sum costs precision at large M and has lost its purpose.
Rebuild `Y` and `dN` per block instead, which is bitwise to today.** (11.2 B3; 11.4 test 3)

B3 came from the class engine (design-walk 2.4), where one cumulative sum serves a whole class.
With the class engine out (11.1), every row is its own class, and B3 is the same O(cM) work.
- A forward `cumsum` over a row's window is a sequential sum: at M = 2e6 its relative error was
  4.2e-14, against 1.8e-17 for NumPy's pairwise sum (`win.py`). That is worse than today, against
  the rule "never a cheaper approximation with poorer results".
- B3's memory gain, `(1 + E)` of 36 bytes per cell, disappears once B2 keeps only block-sized
  bases.
- Fix: replace B3 with "each block regenerates `at_risk` (from `lo`, `hi`) and `events` (from
  `t_i`, `e_i`) as block temporaries and runs today's `node_scores` unchanged". That is bitwise to
  today and keeps the NaN rule for free, with no new tolerance. Keep B3's mutation controls as
  tests of the regenerated masks (`lo + 1`, `hi - 1`, cause swapped, visit position off by one).
  Each needs its nonzero witness, as listed.
- If the plan keeps the prefix form, it needs pairwise summation over the masked window, and its
  NaN rule has to be spelled out. Followers and non-followers alike: today `h = 0` times a
  non-finite value gives NaN (`T:299-306`), and `next_value` reaches only the seen rows (m7).

**M4. major: B6 leaves out terms that become the peak once the walk is streamed.**
(11.2 B6; `M:747-830`)

- **The nuisance phase.** `_fit_cap` (`L:976`) holds `X` `(R, d)`, `X[train]` per fold and fit,
  `TX` and `by_baseline(TX)` `(V, 2d - 1)`, the Cox internals and the treatment selection's
  copies. `longitudinal_peak_bytes` has no term for any of it (only the node base's
  `rows * (2P + d)`). At 1M units, p = 50, `X` alone is about 1.3 GB and `by_baseline` about
  2.5 GB. At the row goal's "hundreds of features" this phase can exceed a 13 GiB budget while
  the walk fits, which is the wrong acceptance that A7 exists to prevent. Fix: add a nuisance
  term, as the maximum over phases, reusing PR A's `COX_ROWS`-style counts.
- **The continuation fit.** `ContinuationModel.fit` stacks `(c' B_live, d + 1 + B)`, then
  `np.vstack([X, X])` (`N:494`), the scaler's copy, `keep` subsets and inner folds. It has no M
  axis but grows with n p. Count it.
- **The block working set per thread.** Count the rebuild transients (about 14 `(c_blk, M)`
  equivalents, exploration 2.3), the block's state, direction, candidate and the two tilt
  temporaries, `node_curves`' `(P, c_blk, M)` `values` and `visit_value`, and B1's block. Today's
  `6 * block_cells` is not enough for this, so derive the count and test it with the block-slope
  test. For the generic path, state the assumed multiple of a user learner's predict copy, as
  `stacked` does now.
- **Resident scope** (X2.3), and the cross-fit training passes' bases (uncounted today,
  exploration 4.3).

Fix: list these in B6 and add each to test 6's slope or bound checks. Also update
`check_longitudinal_memory`'s message, which says "in its largest node's walk".

**M5. major: no acceptance cell runs the streamed path or approaches the row goal. L3's
threshold is too loose to detect a regression.** (11.5 table)

- With PR B's footprint, L2 (n 4,000, p 50: resident bases about 1.7 GB per regime, node-0
  continuation 0.7 GB, a few state copies) and L3 (n 20,000, M about 2,000: `(c, M)` 0.32 GB) very
  likely fit resident in 13 GiB. Then `resident < blocks` never runs in acceptance, and its time
  overhead (X2.2) is unmeasured.
- L3's cells: 1.65 x 2e4 x 2e3 = 6.6e7 per regime, at about 5.5 us per cell, is about 6 minutes
  per regime on one thread. The 2 h limit is about 5-10x slack, so a 3x streaming regression
  would still pass.
- Nothing measures n above 20,000. The 11.1 floor says bounded-M fits are linear in n. At large
  n with bounded M, the nuisance stage (Cox on R about 2.9 n rows, the four-model treatment
  selection, the saga continuation on `c' B` rows) stops being 1% of the time, and its share is
  unmeasured.
- Fix:
  - **L2s**: L2 again with a budget that forces streaming (for example 3 GiB, or a private
    `resident` override set to 0 and to half). Acceptance: completes, peak at most the
    prediction, results bitwise equal to the resident run, wall time at most a stated multiple of
    the resident run (2x with the ladder is a reasonable target), with the replay count recorded.
  - **L3**: replace the 2 h limit with a per-cell rate. The walk's time per walked cell must be
    at most 1.25x L1's rate (this checks linearity in cells). Keep a 45 min budget stop.
  - **L5**: n 100,000, p 50, times on a 0.1 grid (M about 200), `n_jobs` 4. Acceptance:
    completes within 1 h. Record the phase split (nuisance, construction, walk, continuation)
    and the peak against the prediction (which tests M4's nuisance term), and give the 1M
    projection from the measured rates in B8.
  - Give each L cell a budget column and the 5.2 repetition rule. L2, L2s, L3 and L5 are
    candidate-only (the base refuses or cannot run them).

**M6. major: test 6's n 2,000, p 50 fit cannot run in the fast suite.** (11.4 test 6)

The base fit at n 2,000, p 20 took 249 s (exploration 4.1). p 50 takes longer, and `tracemalloc`
costs another 2-3x. That breaks the unit group budget (`tests/ci-budget.json`,
`unit_seconds: 1500`) on its own. Fix: test 6 shows admission with streaming at n 300 under a
budget small enough that the old guard refuses it and the new streamed minimum admits it. Keep the
peak bound and the slope test there. Move "the size the old guard refused (n 2,000, p 50)" to
L4/L2s, where it already belongs.

**M7. major: B1's linear path leaves several branches and its tolerance unstated.**
(11.2 B1; 11.4 test 1)

- **Live bins.** `stack` keeps only `bins[b] > u` (`N:582`). Dead bins get 0, and `taken`
  accumulates only over live ones. The broadcast `(c_blk, U, B)` expit must zero dead bins, and
  B1 does not say so. Mutation: drop the live mask. Witness: visit-grid times in `(10, 20]`,
  where bin 0 is dead, which the CT law has.
- **Constant members.** `_SoftLogistic.constant_` (`N:499`) predicts 0 or 1 with no pipeline, and
  a float model (`N:676`) is a constant fraction. Give both an explicit constant branch rather
  than a folded `+-inf` intercept. `_ZeroContinuation` replaces the whole `ContinuationModel`
  (`L:1758`), not a member, so it needs its own branch.
- **What to fold.** `predict_proba` on sklearn 1.9.1 is `expit(X_s @ coef + b)` for binary
  (consistent with `fold.py`). `StandardScaler` sets `scale_ = 1` for constant columns, and the
  one-hot columns are scaled too, so `e_b = w_b / s_b` and `mu_b` folds into the intercept. Keep
  `np.clip(fraction, 0, 1)` for parity.
- **Tolerance.** Folding moves the logit by up to `eps * (|b| + sum_j |mu_j w_j / s_j| + ...)`.
  With near-collinear `s_k` and `u` (unpenalised member coefficients +-37), the relative
  difference in p already reached 2.3e-14 (`fold.py`). Coefficients 30x larger, possible for the
  `C = inf` member on correlated designs, fail a fixed 1e-13. Fix: pin the check against a derived
  bound: the logit within `8 eps` times the sum of absolute folded terms, and p within
  `p (1 - p)` times that.
- **Mutations.** Dropping the scale, dropping the live mask, a `taken` chain that skips cause 0
  (J = 2, with a nonzero witness for cause 0) and skipping the `u <= entry` zeroing. Each must
  fail, alongside the planned dropped mean.

### Minors

**m1.** B2 never defines the light per-node record. Under streaming, `base.problem` (with M
arrays) is gone, but these read it after or across walks:
- `_fit_continuation` (`L:1275-1287`: `base_next.visits`, `.units`, `.problem.unit_weight`);
- the `next_value` lookup (`L:1332-1340`: `base.segment`, `problem.follow`, `following.visits`,
  `following_start`);
- `_influence` (`score_of(base.problem, ...)`: `unit_weight`, `total_weight`; `base.units`);
- `run` (`death_bounded`, `visit_bounded`, `visits.size`).

List these `(c,)`/`(c, P)` fields as the record that `_PassResult` keeps, so B7 can drop the rest.

**m2.** `scheduled_visits`: the vector is computed once per node per pass on X1's partition and
kept, both for rebuilds (otherwise each rebuild re-sweeps all rows: O(c M) per block) and for the
initial and targeted passes. Its `factual >= 1.0` threshold is ulp-sensitive. Under X1 the scales
are those of today's whole-node call, so it is bitwise. Without X1, a flip is possible, and only
the 11.5 check would see it. The test-2 fixture needs a time that is scheduled within one block
and unscheduled in another (an at-risk reaching row there that does not exit). That needs a
hand-set visit model with jumps of 1 or more. Name that witness.

**m3.** "Relative" tolerances on `parts` (B3 1e-13, B4 1e-15) are undefined near 0. Parts are
signed sums, exactly 0 for some rows and tiny for others. Use
`|a - b| <= k * eps * sum_m |terms of the row|`, with the row's absolute integrand computed in the
test.

**m4.** Generic B1 block: `NODE_CELLS // (U B (d + 1 + B))` with "at least one" row. At large U,
one row exceeds `NODE_CELLS` many times over (U = 1.5e5, d = 55: about 1.7e7 cells per row). Also
split U for the generic path. And `predict` is called on about c/6 rows at a time at n 2,000, so
record the per-call overhead for user learners.

**m5.** L1 says "results within 11.5's rule", but 11.5's rule decides regeneration, not pass/fail.
State the L1 outcome on a flip (recorded and sent to the equivalence check, not an L1 failure). L4
does not give p (use 2 and 50) or how streaming is forced, and should name the meter
(`tracemalloc` for the bound, RSS recorded).

**m6.** `_past_cap` (`L:1701`) calls `_prefix` again (covered by B5). Its own `(chosen, M)`
temporaries are small because `visit_cap` puts fewer than `VISIT_CAP_MIN_FOLLOWERS` per fold past
the cap. Say so in B2's cross-row list, so the reader does not have to find it.

**m7.** NaN rule: today a non-follower's part is `0 x (...)` and stays NaN when a cell is
non-finite, and `next_value` enters only the seen rows. Under M3's fix both hold automatically.
Under the prefix form they must be stated and tested (a non-follower with an overflowed cell, and
a seen row with a NaN `next_value`).

**m8.** The 11.4 checks omit three things:
- the longitudinal notebook's slow cells
  (`pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow`, CLAUDE.md);
- `tests/docs_map.py` and `tests/tiers.py` entries for any new module;
- `python -m tests.docs_impact` for B8.

**m9.** The 11.5 equivalence check runs at study sizes, where everything is resident. Say so, and
say that resident equals streamed rests on test 2's bitwise check (and on L2s). Then the check
covers the ulp changes of B1's linear path and B4's sums, which are expected, with flips possible
and decided by the rule.

### Nits

- n1. B6's "Counted now: B7's releases make the old uncounted retention go away rather than adding
  terms for it" would read more clearly as two sentences: what is now counted, and what is
  released.
- n2. B8 could also put the predicted walked cells (1.65 n M per regime) and the projected time in
  `plan()` or a log line. A fit that is admitted at n 1e5 on a continuous grid runs for about
  44 h (design-walk 6), and the user should see that before it starts.
- n3. L3's "times rounded to a 0.01 grid" needs a procedure. Rounding creates ties between visit
  and event or censoring times, and duplicate visit times within a unit. Specify ceil-to-grid with
  duplicate visits dropped, and check that `ContinuousLongitudinalData.from_frame` accepts the
  result before the run.
- n4. B1 lists "`_ZeroContinuation`" among members; it is a model-level stand-in (M7).

## Answers to the review questions

1. **Exactness.**
   - B1 generic: not bitwise for sklearn learners (X1).
   - B1 linear: exact in real arithmetic, but the live mask, the constants and a scale-aware
     tolerance are missing (M7). `predict_proba` is expit of the linear predictor on this sklearn,
     so folding is valid, and the saga member is the same function with sparse coefficients.
   - B2: bitwise only with kept factors and a fixed partition (X1, X2).
   - B3: the prefix form loses accuracy at large M, and per-block masks are bitwise (M3).
   - B4: every cell is exact, `start`/`parts` sums change order, the fields need re-basing, and
     construction must stay unwindowed because of the censoring jump at entry (M2).
   - B5: bitwise only with kept factors (X1).
2. **Cross-row terms missed.**
   - `floor_cells`/bounded flags as builder side effects, including the training passes (M1);
   - the light record that `_fit_continuation`, `next_value`, `_influence` and `run` need (m1);
   - the `scheduled` cache (m2);
   - the training passes' bases (X2.4);
   - `_past_cap` (m6).

   Covered by the plan: `soft` to the earlier node, `start`/`parts`, the `next_value` dict, the
   cross-fit stitched models (models only), and `build_result`, which reads only `fit.data`,
   `fit.est` and `fit.causes`.
3. **Guard B6.** Sound in shape (C2's `resident_count`), but missing the nuisance phase, the
   continuation fit, the rebuild transients and the resident scope (M4). Test 6 is not runnable
   in CI at n 2,000 (M6).
4. **Can each test fail on its defect?**
   - Tests 1 and 5 fail on correct code (X1).
   - Test 2 misses the double counting (M1).
   - Test 4's tolerance is ill-defined (M2, m3).
   - B1 needs more mutations (M7).
   - Test 7 (weakref) is fine: ndarrays accept weak references.
5. **Acceptance cells.**
   - L1: measurable. 0.8x is reachable: B1 removes most of the 35% continuation share, and the
     windows save about 10% of the walk. The flip outcome needs stating (m5).
   - L2/L3: likely resident, and L3's threshold is loose (M5).
   - L4: needs p and the forcing mechanism (m5).
   - Missing: a streamed cell and an n 100k cell (M5).
   - The equivalence check is well specified by 5.1's rule. Add m9's note.
6. **Missing for the row goal.** The nuisance-phase guard term (M4) and the large-n bounded-M cell
   with its phase split and 1M projection (M5 L5). Everything else to 1M on bounded grids is a
   constant factor that 11.1 documents.
