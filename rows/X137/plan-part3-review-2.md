# Review 2 of X137 plan-part3 (rev 2)

Verdict: **NEEDS CHANGES**. One High finding: R2's bit-identity claim is false for multi-output learners. Everything else is Medium or Low.

I read the prototype at 44721e7f (`/tmp/x137/wt-p3`) against `/tmp/x137/wt-main`. My checks are in `/tmp/rv2/`.

## What I checked and found sound

- **R1 fill semantics.** `nan_to_num` is the identity on finite entries, so filling per chunk only when the chunk holds a non-finite entry gives the same result as filling the whole stacked matrix.
  - Covariate columns match `covariate_history`/`window_covariates`. `covariate_history`'s `last` only drops zero-width blocks, and `_fill_covariates` drops those too.
  - Markov windows match: `start` equals `window_start`, and the arm blocks come from the shared `_arm_blocks`.
  - The arm encoders are row-wise: `arm_indicators`, `atom_block` via `dose_block`, and `component_design`. So the panel-then-index order in `from_node` equals main's subset-then-encode.
- **The `from_node` zero-width replace.** `LongitudinalData` has no `__post_init__`. `subset` only slices the blocks. The panel replaces all four `_FROM_NODE_HISTORY` fields. `self.full_history_names(t)` equals `sub.full_history_names(t)`.
- **The CovariateHistoryRows routing condition.** `markov_order is None and not plan.has_policy` is exactly the branch where `outcome_design` returns `covariate_history` (`sequential.py:3650-3656` on main). The condition is correct.
- **The SNMM constant column.** It is unreachable both before and after the change, because a baseline is required (`data.py:1989`).
- **The NodeFits rebuild.** The rebuilt panel is the fitted panel: `_node_estimator` calls `data.from_node(node.time)` with `data=prepared`, and LTMLE passes a panel through unchanged.
  - Walking the referents of a finished result reaches 5 sub-panels on main and 0 on the prototype. That holds with and without censoring (`ld_reach.py`).
  - `save`/`load` works, and so do slices, `in` and `==`. `hash` fails on main too.

## Findings

1. **High: R2 is not bitwise for learners whose prediction is a GEMM.**
   - **Evidence.** In `cross_fit_companion.predict`/`predict_rows` (`_nuisance.py:1456-1483`), the last block can be tiny, e.g. 17 rows. OpenBLAS sends small blocks to a different kernel.
     - At n = 2·16384+17 on this venv, `X @ W` with W of 3, 16 or 64 columns differs in exactly the 17 tail rows.
     - sklearn's multinomial `LogisticRegression.predict_proba` differs on 9 rows, and `MLPRegressor.predict` differs too. Binary logistic and plain gemv happen to match.
     - The library itself admits batch dependence: torch's `check_row_independence` allows a tolerance of 1e-5 (`torch/_core.py:687`).
   - **Where the paths run.** The row-source path does run on the X165 routes: 300 calls for blip and 80 for learned at n = 20k (`r2fire.py`). The equivalence run passed only because L0 has no multi-output learner.
   - **Scope.** The read-only-ndarray branch applies to every `cross_fit_companion` caller with a frozen design: the LTMLE fit-cache designs, `ep.py`, `collaborative.py` and the sensitivity modules. That reaches far beyond the routes the equivalence run covers, so "no study regenerates" does not follow.
   - **Fix:**
     - Never emit a block shorter than `_PREDICT_ROWS`: fold the remainder into the previous block. In my check, that was bitwise for every GEMM shape at three values of n.
     - Or drop the ndarray branch, which the X165 routes do not need, and keep only the row-source branch.
     - T8 must cover a 3+-level treatment (multinomial), an MLP, the torch learner and the default library, plus a tail of 1-17 rows.
     - Add an in-sample equivalence slice with n > 2·16384 and a 3-level node.
     - If any family stays non-bitwise, say so and regenerate the affected studies.

2. **Medium: the time cost is in the gather, and a cheaper gather exists.**
   - **Evidence.** `/tmp/x137/p3/snmm.prof` puts 75 of 102 s in `_fill_covariates`: 400 calls at 0.19 s each.
   - **Benchmark.** At 90k × 411 (311 + 4×25 covariate columns + 3 arms), main's fancy index takes 0.55 s and the prototype's chunk loop 0.68 s. Writing each row chunk with one `np.concatenate([b[rows] for b in blocks + arms], axis=1, out=out[first:last])` takes 0.22 s. All three are bitwise equal. That approach writes a contiguous row slice instead of narrow strided column slices.
   - **Arm blocks.** `history_rows` also encodes every arm block on all n rows and then indexes it (`_arm_blocks` plus `block[index]`). Under R2's blocks that costs O(n²/16384) at 1M.
   - **Fix.** Use the concatenate-into-row-chunk approach, encode arms from `codes[index]`, then re-measure SNMM.
   - **Sharing rows across regressions.** Building rows once per fold and sharing them across the regressions of t would still hold about (K−1)/K of a design, plus a learner copy if the rows are read-only. The plan is right to reject it on memory grounds.

3. **Medium: NodeFits rebuilds the panel for readers that never read `.data`.** Review 1 #4's first bullet is still open.
   - **Evidence.** `in_sample` reads only `folds` (`_learner_longitudinal.py:230-232`). `blip_history_check` iterates `node_fits` twice (`_learner_families.py:1549,1559`), and `:1520` and `:1532` iterate it again.
   - **Cost.** Each access runs `from_node`. At 1M that is an n_k × 412 gather, about 3.3 GB and seconds, per node per pass.
   - **Fix.** Expose `NodeFits.slim` (records without panels), move the readers that do not read data to it, and give the per-access cost in numbers. In T6, count the `from_node` calls during `assess()`.

4. **Medium: gaps in the tests.**
   - T5, T7 and T8 name no mutation. For T7, use "restore `_with_constant(history_design)` bound across passes". For T8, see finding 1.
   - T1's "fill only the first chunk" mutation needs non-finite rows after row 8,192, under both a sorted and an unsorted index.
   - There is no witness for the CovariateHistoryRows routing condition. Add a plan with a policy node at 1 and a label node at 2. The mutation `not plan.is_policy_node(time)` must fail it, because node 2's design then loses the node-1 policy block.

5. **Low: uninitialised columns are possible.** `history_rows` allocates `np.empty` with `history_width`. If the width ever overcounts, the trailing columns hold garbage silently. Fix: raise unless `column == out.shape[1]`, and add T1's mutation "width + 1".

6. **Low: the assessment cache is shared across rebuilds, which the plan does not describe.** `_slim` and the rebuild both use `copy.copy`, so every rebuilt fit shares the slim fit's `AssessmentCache`. I verified this with `is`. It persists across rebuilds, which is better than "same object while held". After `res.assess()`, no `LongitudinalData` other than `result.data` is alive (`cache.py`). Fix: state this, and pin it in T6.

7. **Low: statements the code does not support.**
   - "Predictions are row-wise, so the concatenation is bitwise": false (finding 1).
   - `rows/X137/part3/time.md` does not exist, and no log for SNMM's 95 s vs 54 s is under `rows/`.
   - "One `_history(data, t)`": the code keeps both wrappers, `_outcome_design` and `_treatment_design`. It also keeps a vestigial `design = None` / `del design` (`structural.py:466-468`). Remove that.
   - "When the node has no policy block": the condition is plan-wide (`has_policy`).
   - The prototype's equivalence hashes the numeric report columns only (`route_eq.py`), not the stored records. That is fine as evidence, but say so.

## Review 1 coverage

- #2, #3, #5, #6, #7, #8 and the minor point: answered. The minor point is answered only in part, since the wrappers remain.
- #1: answered by measurement. Blip still lands at 4.62 against the confirmed 3.43, and it passes only under the open card's recommended option. The plan says this openly.
- #4: answered only in part (finding 3).
