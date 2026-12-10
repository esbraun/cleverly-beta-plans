# Review 3 of X137 plan-part3 (rev 3)

Verdict: **NEEDS CHANGES**. One High finding: R2 is still not bitwise. Full blocks fixed the short
tail, but OpenBLAS's small-matrix kernel makes some learner shapes depend on the block size. The
other findings are Medium or Low.

I read the prototype at 695134d1 (`/tmp/x137/wt-p3`) against `/tmp/x137/wt-main` (78e72bda). My
scripts and logs are in `/tmp/rv3/`.

## What I checked and found sound

- **R1 fill, across versions.** I built a 20,001-row, 3-node panel with these features: a 3-level
  node, an empty first covariate block, and NaN in the time-3 block only at rows after 9,000 (that
  block's finite flag is False, the others True). On it I hashed each p3 `history_rows`/`covariate_rows`
  against main's `history_design(t)[index]`/`covariate_history(t)[index]`, over:
  - t 1-3, with and without `include_current`;
  - with and without a plan, under Markov order None and 1;
  - no index, a sorted index (12,345 rows) and an unsorted index (15,000 rows);
  - the `from_node` baselines and names at t 2 and 3.

  All 83 hashes match (`hr_cmp.py`). The span and flag indexing (`finite[start : time + 1]` against
  `time_varying[start - 1 : time]`) is correct.
- **Memo copies.** `replace` and `subset` build new instances, so they never carry
  `_finite_covariates`. `copy.copy` and pickling go through `__getstate__` and drop it, which I
  checked (`stale.py`). Pickled bytes therefore match main's whatever the memo state, so joblib
  hashes and cache keys stay stable. No library code writes into a panel's blocks or uses
  `object.__setattr__` on a `LongitudinalData` (grep). `test_the_fill_cannot_reach_the_estimate`
  builds a new panel by `replace`, so it still tests the fill.
- **Review 2 #2-#7 in the code.**
  - Arms are encoded from `codes[index]`.
  - The width check raises `RuntimeError`.
  - `NodeFits.slim` is used by both validation readers.
  - `_outcome_design`, `_with_constant` and the vestigial `design = None` are gone. `_treatment_design`
    stays, with its reason given (the M2 seam).
  - The routing condition is `has_policy`.
  - `part3/time.md` exists.
  - The plan text matches each of these.
- **R2's remainder fold.** `_row_blocks` never emits a block under 16,384 rows. I checked n = 32,767
  to 1,000,000. On the shapes rev 3 tested, the old tail differs and the new blocks do not: 3- and
  4-class multinomial at 40 columns, MLPRegressor, binary logistic, and linear regression, at
  r = 1 to 16,383.
- **Multi-threaded equivalence.** At this container's default 4 BLAS threads, main gives blip
  `c038894187000c77` and SNMM `ada17463c210b551` on two runs. Rev 3 gives the same hashes
  (`m1.log`, `m2.log`, `p1.log`; blip and SNMM at 40k x 12).
- **The T2-T7 mutations would fail.**
  - T7's restored `_with_constant(history_design)` keeps t-1's full matrix alive through t's
    outcome regression.
  - T6's call count catches `blip_history_check` reading `node_fits` again.
  - T5's "store `fit`" keeps the sub-panel reachable.
  - T1b's `is_policy_node` mutation drops node 1's policy block from node 2's design.
- **The time cost.** It is stated and measured, and the plan accepts it on the merits rule.

## Findings

1. **High: R2 is still not bitwise, even with full blocks.**
   - **Mechanism.** OpenBLAS 0.3.34 (scipy-openblas, Haswell) routes a DGEMM with M·N·K ≤ 1,000,000 to
     its small-matrix kernel. A 16-column, 3-output product differs between block sizes 20,833 and
     20,834, exactly at that boundary (`thr.py`). A 16,384-row block therefore takes another kernel
     whenever the learner's inner product has N·K ≤ 61, while the one call over n ≥ 32,768 rows
     does not.
   - **Evidence, all at n = 2·16,384 + r with full blocks.**
     - Multinomial `LogisticRegression.predict_proba` at 16 or 20 columns with 3 classes differs on
       about 8,000 of 32,785 rows (max 1.7e-16), at 1 and at 4 threads.
     - At 24+ columns, or with 4 classes at 16 columns, it matches (`lrp.py`, `lr16.py`).
     - `MLPClassifier(hidden_layer_sizes=(16,))` with 3 classes differs on 22,000 rows, through its
       16×3 output layer (`mlp.py`).
     - Bare `A @ W` with K = 16 and N = 2 or 3 differs (`gemm.py`).
     - Rev 3's own check used wide designs, which is why it passed.
   - **Consequences.**
     - "With full blocks only, a GEMM's rows do not depend on the block" is false.
     - The threshold is specific to the build and architecture, so no block size makes R2 bitwise
       everywhere.
     - T8 as specified (no width named) can pass while the bug is present.
   - **Fix.**
     - Gate R2 on the design's size, not on n alone. For example, block only when
       n × width ≥ 2^24 elements. That still fires at 100k x 411 and at 1M, so the ladder rungs
       exercise it.
     - State that above the gate, predictions may move in the last bit for learners with small
       inner products.
     - Add a firing counter, and show that no registered study crosses the gate (finding 3), or
       regenerate the ones that do.
     - In T8, add a 3-class multinomial at 16 columns and an `MLPClassifier((16,))` with 3
       classes. Both fail today. With the gate, they must be below it, or the test asserts that
       the documented difference stays within 1e-15.

2. **Medium: the thread-count statement is wrong.**
   - **What the plan says.** "Multi-threaded BLAS is not run-to-run bitwise on main itself" and
     "multi-threaded BLAS already varies run to run on main".
   - **What I measured.**
     - Main at 4 threads gave the same hashes on two runs.
     - Main at 1 thread gives different hashes (`mainbig1.log` against `mainbig.log`). The results
       depend on the thread count, not on the run.
     - Rev 3 at 4 threads equals main at 4 threads.
     - Three of the five "40k 5/5" routes were compared with main at the default thread count only.
       They match, but no one-thread main run exists for them.
   - **Fix.**
     - Restate it: results are deterministic at a fixed thread count and differ between thread
       counts.
     - Run Evidence 1 at one thread and at the thread count the registered study runners use.
     - Record the 4-thread match as evidence.
     - Drop "nothing a registered study records changes class" as a justification; it does not
       follow.

3. **Medium: Evidence 1 does not name the registered studies that R2 can reach.**
   - **Where R2 fires.** The ndarray branch fires on any read-only design of ≥ 32,768 rows that is
     predicted whole. The row-source branch fires on one-fold fits.
   - **Registered studies at that size (grep of `tests/studies`).**
     - `canonical_long_horizon_categorical_ltmle`: 64k rows, a 5-level node.
     - `canonical_longitudinal_incremental`: 64k and 96k rows.
     - `long_horizon_properties`: `LEARNED_N` of 40k and 48k.
     - `projection_methods_law`: a 64k ladder.
     - `_inverse_weight_laws`: `LARGE_N` of 100k.
     - `few_cluster_learned_rule`: 200k reference rows.
     - `_learned_regimen_k3_law`: 100k evaluation rows.
   - **Gap.** Evidence 1 names only blip and SNMM study slices. "No study regenerates" cannot rest on
     the X165 routes, given finding 1.
   - **Fix.**
     - With the R2 counter on, run one replicate of each listed study's config at its real n,
       under base and candidate, and list where R2 fires.
     - Require bitwise equality where it fires, or regenerate.
     - With finding 1's gate, this should come back empty. Show it.

4. **Medium: the cached finite flags go stale if a block is written in place.**
   - **Evidence.** `from_frame` blocks are writeable. After one `history_rows(2)` call, writing a NaN
     into `data.time_varying[1]` reaches the next `history_rows(2)` output unfilled (`stale.py`).
     On main, `covariate_history` is cached only inside a fit-cache scope, so the fill reflects the
     current values.
   - **Impact.** No library path writes blocks. User or test code that does would break
     `covariate_history`'s documented finite contract. A learner that accepts NaN (e.g.
     HistGradientBoosting) would fit silently different data.
   - **Fix.** Either make the blocks read-only at construction, or scope the flags in the fit cache
     (`cached("finite_covariates", (self,), ...)`) as `covariate_history` was. Add a test that
     writes into a block after a fill.

5. **Low: T1's chunk mutations.**
   - **The two chunk sizes.** The fill chunk is 1,024 (`_FILL_ROWS`) and the scan chunk is 8,192
     (`_HISTORY_CHUNK`).
     - "Fill only the first chunk" fails on any non-finite entry after row 1,024.
     - The 8,192 requirement belongs to a separate mutation: `_finite_covariates` reads only the
       first 8,192 rows. Name that mutation.
   - **Add a flag-alignment mutation.** Use `finite[start - 1 : time]` in `history_rows`, on a Markov
     window with NaN in exactly one time-varying block next to clean ones. My panel above has that
     layout.

6. **Low: workers rescan the flags.** `__getstate__` drops the memo, so every process worker that
   receives a pickled panel rescans every block once. That costs about 0.34 s at 1M x 411 (measured
   at 1M x 100 and scaled). This is small against the fits, but say so in the cost note. The
   alternative is to pickle the flags, since they are a pure function of the arrays and tiny.

## Review 2 coverage

- **Answered in plan and code:** #2, #3, #5, #6, #7.
- **#4:** answered, except finding 5 here.
- **#1:** the tail is fixed, but the claim it supported is still false (finding 1 here).
