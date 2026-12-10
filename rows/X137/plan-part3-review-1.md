# Review of X137 plan-part3 (rev 1)

Verdict: **NEEDS CHANGES**. I read the code at tmle main 78e72bda (/tmp/x137/wt-main).

## Attribution reading

- Blip: correct. `data.py:3832 < 4016 < 4131 < blip.py:1332 < 1311` (old lines) is `history_design`'s hstack (now `data.py:3807`). It runs from `from_node` -> `sub.full_history_design(time)` (`data.py:3990`). The stored LTMLE results in `node_fits` keep all five sub-panel baselines alive. `LTMLE._prepare` returns a `LongitudinalData` input unchanged (`estimator.py:10213-10256`), so `node_fits[k].data` *is* the `from_node` panel. A rebuild by `result.data.from_node(t)` is therefore exact: `subset` renormalisation, `known_mechanisms.from_node` and `markov_order` are all deterministic functions of `prepared`.
- SNMM: correct. The two sites have widths 409 and 398, which are the outcome design of t (`structural.py:466`) and the treatment design of t-1 (`:469`, still bound in `design`). This is the current loop at `structural.py:458-470`.

## Findings

1. **High: the plan does not show that B1+B2 reach the line.** The ~1.7-design remainder is not mainly stage temporaries. Each node's `LongitudinalResult` keeps `repeats[0].fits` (`RegimenFit` steps, cumulative products, `obs_weights`), `mechanism`, `replay_recipe.plans` (`Plan.values`, n_k x T) and `msm_fits`. B1 releases only `.data`, so these records stay held across the node loop. Two more gaps:
   - The arithmetic subtracts removals from the *current* snapshot. Once the top items are gone, the peak can move to another phase. Inner nodes >= 2 build a cached `covariate_history(k)` and then a second `history_design(k)` hstack (`data.py:3807`) beside `sub.baseline`.
   - The plan itself says RSS runs about 4 designs over traced, yet the line is judged on RSS. A traced 2.9 does not imply 3.43 in RSS.

   Before implementation, add two attributions: the live set of a finished result minus `data` (records per node), and a peak re-trace after B1+B2. Also state the expected RSS landing. Otherwise B1/B2 are known to be necessary, but nothing shows they are sufficient.

2. **High: the B2 single-block view is not safe as written** (`data.py:3457-3461`).
   - (a) It skips `nan_to_num`. On a panel with an empty baseline whose only non-empty block is a later `time_varying` block, NaNs at censored rows would reach the readers. Values change, which breaks the bit-identity claim and the fill invariant (`test_the_fill_cannot_reach_the_estimate`).
   - (b) Outside an active fit cache, `cached()` returns `compute()` unfrozen (`_fit_cache.py:160-162`). The view would then be writable and alias the panel's baseline. This applies to `refute.py:1630`, `riesz/longitudinal.py:242,862`, `policy_frame` (`data.py:3564,3659`) and `sequential.py:3652` outside a draw. Set `writeable=False` explicitly in both paths.
   - (c) A view keeps the block's strides. Validated parent blocks can be column slices of one wider array, while `hstack` gives a contiguous result. `owned()` restores contiguity for learners, but other readers (`riesz` matmuls, frame columns) may take different BLAS or no-BLAS paths.

   Restrict the view to finite, C-contiguous blocks, or to the `from_node` baseline (already sanitised), and fall back to the copy otherwise.

3. **Medium: B2 bullet 1 misreads the code.** `from_node` builds the baseline on the row subset `sub` (`data.py:3971,3990`), not the parent. Under `markov_order`, `full_history_design` builds a new object (`data.py:3874`). Only `_fit_draw` runs under the fit cache (`estimator.py:9263`), not `BlipProjection.fit`. So this `covariate_history` is an uncached, writable transient that is absent from the peak snapshot. The bullet is optional. If it is kept:
   - keep `nan_to_num` on the covariate part;
   - compute arm blocks (`arm_indicators`, `dose_block`, `component_design`) row-wise, identically;
   - fill a preallocated output block by block, because per-block `[rows]` temporaries also sum to a design.

4. **Medium: B1 cost and readers.** `node_fits` is read in more places than the four the plan names: `assessment.py:6286`, `validation/_learner_assessment.py:772,926,1069`, `_learner_families.py:1520-1559`, `_weight_longitudinal.py:1254`, `_weight_refusals.py:187`, `_blip_summary.py:141`, `blip.py:2223,2313,2354,2450`, and `plotting` hints. A property that rebuilds every panel would materialise all five sub-panels (about 4.7 designs) on *each* access, and several readers access it repeatedly.
   - Readers that never touch `.data` should iterate slim fits. `node_fit(k)` should rebuild one panel.
   - `dataclasses.replace` resets `assessment_cache` (`init=False`), so an assessment cached on `node_fit(t)` is lost on the next access. Cache the rebuilt fit per k, held weakly, or document the loss.
   - The slimming must happen *inside* the loop (`blip.py:1130-1148`), after `_read_node` and the prefix stage have read `fit`. The peak is at the last node.

5. **Medium: S1.** The `del design` before the next t is what fixes the peak. Sharing one design between the outcome and treatment regressions is bit-identical only if no learner writes its input: `owned()` passes writable arrays through (`_fitting.py:594-606`), and the predict path hands over `design` itself. The risk is low, but keep it in mind; the alternative is to drop only the binding and leave the two builds in place. S2: use a fixed simple learner. As a deterministic witness, assert that `history_design` is called once per t, or that no two designs are alive (a weakref on the previous design is dead while the next is built).

6. **Medium: the L1 fallback would not work.** The learned route's cached history is multi-block: 375 n-vectors via `sequential.py:3660` = W + L blocks. The single-block view never applies there. Given the RSS gap, plan a real fallback, or say that L1 goes to attribution on a miss.

7. **Medium: tests.**
   - B6 checks only after the fit. It cannot see the in-loop retention that sets the peak. Add a witness that node k's sub-panel baseline (via weakref) is dead while node k+1 fits, by wrapping `_fit_node`.
   - B5's mutation (`from_node(t+1)`) fails on shape alone. Use mutations that keep shapes: skip weight renormalisation, drop `markov_order`, leave `known_mechanisms` unshifted. Compare every array field, `weights`, `known_mechanisms` and the names.
   - B8: add a NaN-bearing single block (must still be filled), and a read-only check outside a fit cache.
   - B7: include censoring (n_k < n), a categorical with three or more levels, and a dose or mixed node before the first declared node.

8. **Medium: evidence coverage.** The probe ran the default configuration (`{}`). Untraced paths:
   - the censoring/prefix route: `fit_prefix_retention` and `target_prefix` fit on the *full* panel (`blip.py:1096-1124,1414-1447`), and `PrefixRetention`/`PrefixFit` are retained;
   - curve outcomes: per-(label, horizon) designs and inner horizons (`blip.py:1323-1330`);
   - `weights=` (`policy_frame` per node, `blip.py:1279`);
   - `markov_order`;
   - cross-fitting versus in-sample.

   Add censored-blip and curve-blip traces and rungs (at least 100k and 300k) to the ladder, and add the same slices to the equivalence run. Also add a `save`/`load` round trip of a blip result: the pickled shape changes, which is fine under the no-compatibility policy, but `node_fit` must work after a load. The linear-in-n extrapolation is adequate if it reports traced and RSS side by side.

## Minor

- `_outcome_design` returning the shared design is awkward. A single `_history_design(data, t)` with a docstring naming both nuisances is clearer.
- Risk note: with B1, identity checks on `node_fits` change; the grep the plan proposes is cheap, so do it.
