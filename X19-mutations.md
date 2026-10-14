# X19 IPSI mutation proofs (sections 3.3 and 6.4)

**Where this ran.** The assigned worktree (`/home/claude/cleverly-beta-plans/.claude/worktrees/agent-a4cbd4bd0e0cc82d6`) is a worktree of the *plans* repository and holds no `src/cleverly`. So every mutation ran in a scratch clone of `/home/claude/cleverly-tmle` checked out at `d25e70220b66` (`scratchpad/cl`). Its `src/` and `tests/unit/` are byte-identical (`diff -rq`) to the shared checkout on `claude/project-thread-790g2z`. `import cleverly` resolved to `scratchpad/cl/src/cleverly/__init__.py`. The shared checkout was never written to.

**Baseline (unmutated).** `test_ipsi_exact_laws.py`, `test_ipsi_construction.py` and `test_ipsi_e2e.py` gave 115 passed: 68 in the two exact/construction files and 47 in e2e.

**Method.** I made one minimal edit per mutation (`scratchpad/apply.py`; each diff is in `scratchpad/out_M*/diff.txt`). Then I ran both IPSI exact/construction files (68 tests) and restored with `git checkout -- src/`. After each restore the sha256 of all 14 files under `longitudinal/` and `interventions/` matched the backup. The effect is the largest change against the unmutated fit (`scratchpad/measure.py`):
- `dpsi` is the largest |Δ estimate| over every reported parameter.
- `dcurve` is the largest |Δ curve| over every row.
- The fits are the exact-law cases (base, tilt, three, survival, competing, positivity), the T14 known-mechanism fit, the T5 weighted fit, and the T7 logistic/linear fits (in sample, and at 5 folds).

**Scope of the edits.** Every mutation is limited to the IPSI path:
- **M2, M4, M11** rebind the plan's `tilt_deltas` inside `ipsi._recursion`.
- **M8** passes `_weights` a copy of the mechanism with unit censoring.
- **M12** wraps the masks in `fit_cells_ipsi`.
- **M17** is a flag in shared code that only `ipsi._recursion` sets.
- **M18** is gated on `any(plan.has_tilt)`. LTMLE's translated plans carry no `tilt_deltas`, so it does not trigger there.

| id | file:function edited | tests run | named tests failing (total failing) | effect size | caught |
| --- | --- | --- | --- | --- | --- |
| M1 | ipsi.py:_recursion (`and time != 2` on the mechanism-term guard) | exact_laws + construction | curve_is_the_gateaux_derivative[all 6 cases], longhand T7 [1/5 × natural/per_node] (18) | dcurve 2.67 (tilt); T7 dpsi 1.8e-3 (5 folds) | yes |
| M2 | ipsi.py:_recursion (δ_2→1 in `tilted`, so the factor and carried value; the term keeps δ_2) | same | estimate_is_the_tilt_functional[all 6], curve[all 6] (23) | dpsi 8.0e-2 (tilt, triple) | yes |
| M3 | ipsi.py:_weights (tilt factor = q(A)/max(g(A), g_lower)) | same | curve[positivity], known_tilt_needs_no_positivity (2) | dcurve 0.71 (positivity); dpsi 0 | yes |
| M4 | ipsi.py:_recursion (δ_1→1/δ_1) | same | estimate[all 6], curve[all 6], +others (24) | dpsi 0.22 (tilt, triple) | yes |
| M5 | ipsi.py:_recursion (term weight `weights[time]`) | same | curve[all 6], estimate[all 6] (22) | dcurve 5.97, dpsi 0.27 (tilt) | yes |
| M6 | ipsi.py:_recursion (`** 1` in place of `** 2`) | same | curve[all 6] (14) | dcurve 2.16 (tilt) | yes |
| M7 | ipsi.py:_recursion (carried value = observed-arm prediction at tilt nodes) | same | estimate[all 6], curve[all 6] (25) | dpsi 0.26 (tilt, triple) | yes |
| M8 | ipsi.py:_weights (censoring factor dropped from W_t) | same | curve[base, tilt, survival, competing, positivity] (16) | dcurve 9.6 (tilt), 9.8 (survival); "three" (uncensored) unchanged | yes |
| M9 | ipsi.py:fit_cells_ipsi + _recursion (2nd pass: node-1 target from the stitched out-of-fold node-2 values) | same | stitched_target_is_a_different_estimate (gap became 0.0, so the engine now equals longhand "stitched" exactly), T7[5-natural], T7[5-per_node] (3) | dpsi 1.48e-4 natural, 1.23e-3 per_node (5 folds) | yes |
| M10 | ipsi.py:_finish (psi = mean of fold means) | same | estimate_pools_unequal_folds (1) | dpsi 1.92e-3 (0.35977 vs 0.35784) | yes |
| M11 | ipsi.py:_recursion (δ_2 := δ_1) | same | estimate[base, tilt, positivity, survival, competing] via per_node, curve[...] (18) | dpsi 0.11 (tilt, per_node) | yes |
| M12 | ipsi.py:fit_cells_ipsi (`_LateMasks.at_risk` reads event_free at t−2) | same | estimate[survival], curve[survival], estimate[competing], curve[competing] (4) | dpsi 3.0e-2 (survival), 0.10 (competing) | yes |
| M13 | ipsi.py:_recursion (drop `time not in known`) | same | test_a_known_mechanism_drops_the_mechanism_term, known_tilt_needs_no_positivity (2) | dcurve 2.67 (known) | yes |
| M14 | ipsi.py:_weights (W = numerator / clip(raw/tilt)) | same | curve[all 6 incl. positivity], +others (17) | dcurve 0.41 (positivity); mixed always→tilt(0.25) on the positivity law: **0 (1e-16)** | yes (see Gaps) |
| M15 | ipsi.py:_weights/_recursion (term weight = tilt product only) | same | curve[all 6 incl. tilt], T7, Kim T9, stitched (15) | dcurve 2.17 (tilt) | yes |
| M16 | ipsi.py:_weights/_recursion (term weight = tilt / bounded censoring; label factor dropped) | same | curve[base, three, tilt], weighted oracle (4) | dcurve 2.0 (tilt, always_then_tilt) | yes |
| M17 | sequential.py:_pseudo_outcome (1−Y^j, IPSI-gated) | same | estimate[competing], curve[competing] (2) | dpsi 0.195 (cif natural, relapse @ t=2) | yes |
| M18 | sequential.py:_categorical_node (unit weights, tilt plans only) | same | test_the_weighted_fit_is_the_oracle_of_the_weighted_law (1) | dpsi 3.5e-2, dcurve 23.9 (weights) | yes |

## Gaps

Every mutation is caught, and each failing named test reports an effect above 1e-4. The weakest effect is M9 on `natural` at 1.48e-4. Its `per_node` effect is 1.23e-3. Two notes on what does the catching:

- **M14.** The upper bound is what catches it. The exact-law fits use `g_bounds = (1e-8, 1.0)`, and `raw/tilt` exceeds 1 wherever the tilt factor is below 1. The lower bound 0.05 does not catch it. The positivity case also fails, but probably through the same upper-bound clipping. The requested mixed witness (`always` then `tilt(0.25)` on the positivity law, `g_bounds = (0.05, 1)`) moves nothing (max |ΔW_2| = 2e-16). In that witness the label·censoring product at node 2 lies in [0.094, 0.1875], so the lower bound never binds, and `raw/tilt` lies in [0.088, 0.61], so the upper bound never binds either. So that plan is not a witness for M14 on this law. A witness would need a cumulative label product below 0.05 with a tilt factor that moves it across the bound.
- **M3.** Only the curve catches it, through `curve[positivity]` and the T14 binding-law test. The positivity estimate is unchanged (dpsi = 0) because the saturated fits make P_n of the weighted residuals zero.

## Source integrity

After the final restore, `sha256` of all 14 files under `src/cleverly/longitudinal/` and `src/cleverly/interventions/` matches `scratchpad/backup.sha256` ("HASHES OK"). `git status` in the clone is clean at `d25e70220b6690e81b5bc310ffecbc21ecec7156`. No test file was edited.
