# F1 implementation review

Reviewer: implementation reviewer, high effort. Scope: `git diff 50af4f5a...HEAD` on
`agent/beta-f1` (71a0d09a code and tests, 83679baa study declaration, 9a561343 docs). The study
is declared and not run. I edited nothing in the worktree. My probes are in this directory:
`_f1rev_probe.py`, `_f1rev_ab_cfmsm.py`, `_f1rev_ab_some.py`, `_f1rev_logit.py`,
`_f1rev_survmsm.py`, `_f1rev_trunc.py`. Outputs: `_f1rev_ab/`.

Verdict: the estimator is correct and the evidence is real. I found no defect that moves a
number. Five findings need an edit before merge. None is blocking at Major or above.

## What I verified

| item | how | result |
| --- | --- | --- |
| Theorem 3, integrated | read `sequential.py`, `regimen.py`, `msm.py` | carried value is `sum_j q_t(j) m*_t(j)` (`_carried`). Clever covariate is `prod pi / bound(prod g c)` at the observed arms, and only the denominator is bounded. There is one intercept fluctuation with the observed-arm offset, loss weight `w R_t`, score on `fitted_on`. Every arm moves by the same epsilon (`_policy_arm` keys). The plug-in and the first IC term read `step.value`, and the residual reads `step.targeted`. All are correct |
| masks | `Plan.masks`, `regimen_masks(support=)` | `prod 1{pi_s(A_s) > 0}`. Deterministic plans call `regimen_masks(values)` unchanged. The `partial` plan has a structural test |
| mechanism at a policy node | `Plan.values` holds the observed codes there | `g_t(A_t | H_t)` and `c_t` are evaluated at the observed history with no change to `fit_mechanism` |
| R11 per outer fold | `preflight_policy_support`, which is called before the binomial early return, plus the repeat in `_fit_node_regression` | before any learner, per training fold. The tests pin exact strings in sample and per fold |
| point-mass collapse | `_resolve_plan`, `_is_point_mass` | exact equality. A fully collapsed plan has `policy=()`, and the fingerprint falls back to `fingerprint_array(values)`. T6a uses `np.array_equal` at 1 and 2 folds and on survival |
| F1 test files | `pytest -n 2` on the 5 new unit files plus `tests/e2e/test_ltmle_multivalue.py` | 122 passed in 15 s |
| M1 to M9 | run inside those tests (monkeypatch). Each asserts a failure size above 1e-4 | all green |
| my own mutations | `_f1rev_probe.py`, one process, monkeypatch only | earlier policy-arm block dropped from `outcome_design`: deviation 1.32. Fold recursion carries the observed-arm initial instead of `initial_marginal`: stitch gap 2.6e-3 against the longhand. Both are caught by existing tests (T1 and the T8 longhand) |
| bit identity (T16) | rechecked 4 of the 13 subjects against the implementer's X27-tip records (`survival`, `competing-crossfit`, `categorical-crossfit`, `clustered-crossfit`) | all EQUAL |
| X27 cross-fitted MSM path, not in the 13 subjects | recorded `canonical_crossfit_longitudinal_msm` (2 primary draws at n=2,500, 1 band draw) at X27 50af4f5a, then compared at F1 | 3/3 EQUAL, 121 arrays each (see finding 5) |
| cross-fitted msm= over policy cells, with the policy carried in the fold recursion | T19 at 1 and 5 folds; the T8 longhand stitch | green. Extra probes: a saturated **logit** MSM over policy cells reproduces the per-cell fits to at most 7.6e-15 at 1 and 5 folds. A saturated survival MSM over (regimen, horizon) policy cells is exact (at most 2.2e-16 on psi and IC) |
| truncation replay | T15 in sample; my cross-fitted probe (per-regimen and 5-fold MSM) | 0.0 at the fitted bound. It moves at 0.1 |
| large-sample sanity | 5-fold saturated fit, n=40,000 | mix z=1.08, taper z=1.28 against the truth |
| compositions | survival/competing/weighted exact laws; clusters (summed IC with J/(J-1), few-cluster status in sample); CausalStudy (T17); save (lambda refusal equal to the rule case) | green |
| lmtp pairing | read `lmtp_policy_adapter.R` and the runner; recomputed `_f1_smoke_out` pairs | `ey_regimen[mix]` paired to 9.7e-11 at most (SE 3e-12, initial 7.9e-11). The adapter never calls `cf_density_ratios`. The shared adapter bytes are unchanged. Screens (i) to (iii) run on unit rows. The bound check is in place. `low` differs by up to 9.2e-3 (pooled vs stratified design, as in the categorical study), so the two ATE rows are not exactness witnesses. The docs state the exactness claim for the policy mean only, which is correct |
| study design | read the study, properties and design test | seeds 20261033 / 2026103301 appear only in F1 files across all worktrees. The drop-and-repeat failure rule and the red-cell route are in the docstrings. `declared_cells` equals the published set (budget-2 run test). Band: 2,000 replications, p0 0.8560, power rule test. Bias controls clear their floors on the exact law (0.5222 and 1.0017 against 0.394). Both arms of the randomizer projection use saturated cell means. The budgets copy the categorical studies |
| identification wording | `declares_policy` selects `_LONGITUDINAL_POLICY_IDENTIFICATION`; first 3 assumptions shared, positivity reworded, policy-known assumption added | correct. The deterministic text is unchanged |
| node_kind conditional | present only if some row is `"policy"` | as recorded; see finding 7 |
| X12 helpers | `_node_numerator(plan, data, time)`, `outcome_design(data, plan, time, arm)`, `_carried(policy, by_arm)`, `Plan.masks` | usable. X12(b) can pass a one-hot `d(A_t, H_t)` matrix as `policy` to `_carried` |
| CI float trap | grep for hex / literal pins in the new tests | none. The exact `==` checks compare two runs of the same code on one platform |
| ruff check, ruff format --check, mypy src | run | clean |

## Findings

### 1. Medium: definition-of-done items remain (roadmap and evidence)

Evidence: `docs/roadmap.md:74` (grid row 1.7) and `:342` (`### F1.`) are still present. The X12
and X19 helper sentences and the X27 note are not written. `evidence.md` says "its run is
pending". The validation-grid row, the method-evidence page and the index row do not exist. The
progress file defers all of these until after the X27 merge and the run (progress steps 2 and 4).
Meanwhile the reader docs (`longitudinal-tmle.md`, the verdicts row (c) "shipped",
`scope-and-refusals.md` "supported") present the feature as shipped.

Required fix: before merge, complete progress steps 2 and 4. When you write the X12 sentence,
name the helper signatures as shipped. `_carried` is `_carried(policy, by_arm)`, not the plan's
`_carried(plan, time, by_arm)`, and `_node_numerator` takes no mechanism argument yet. State that
X27's cross-fitted MSM over policy cells shipped in F1 (T19 at 5 folds).

### 2. Low: two of the three T8 "mutations" are tautological

Evidence: `tests/unit/test_pooled_longitudinal_policy_targeting.py`.
`test_an_in_fold_targeted_carry_moves_the_stitched_fit` adds 0.01 to the fold outputs and then
asserts that the stitched arms differ from the longhand. `test_a_misaligned_observed_arm_column_breaks_the_stitch`
rolls `stitched.initial` and then asserts that `initial` differs from the selected column. Each
assertion reads the array the mutation itself wrote. Neither can fail, whatever production does.
`evidence.md` and `longitudinal-tmle.md` count them as "three mutations". The real witness is
`test_the_stitched_per_arm_predictions_are_the_untargeted_fold_recursions`. I confirmed that it
catches a genuine fold-carry defect: a fold that carries the observed-arm initial gives a gap of
2.6e-3.

Required fix: replace both with production mutations whose failure is read by an independent
check. Examples:
- Patch `sequential._fit_node_regression` to return `initial_marginal=initial`, then assert that
  the longhand-stitch comparison fails above 1e-4. This is the actual "policy carry in the fold
  recursion" control that the orchestrator asked for.
- Stitch the per-arm block from a wrong fold, then assert that the pooled score or the longhand
  fails.

Update the "three mutations" wording to match.

### 3. Low: four doc statements are inaccurate (`longitudinal-tmle.md`, Known stochastic policies)

- (a) The "node regression" row says "covariate history" for a label or rule node. On a plan with
  a policy node, `outcome_design` also adds the earlier policy-node arm blocks at label and rule
  nodes (`sequential.py`, `outcome_design`). Fix: "covariate history, plus the arms of earlier
  policy nodes".
- (b) "Mutations M1 to M9 each move the estimate or the curve by more than 1e-4". M8 and M9 do
  not compare against the oracle. They fail the targeting witness: the marginal against the
  longhand (M8), and the score or epsilon (M9). Fix: say what each set moves.
- (c) "The pre-declaration smoke run paired the policy mean to within 2e-10". The source is an
  uncommitted local run (`_f1_smoke_out`). Fix: after the run, cite the committed primary
  artifact. Until then, state it as the declared gate (1e-6) and name the smoke as unrecorded.
- (d) The composition table credits "contrasts, bands" to `test_longitudinal_policy_plumbing.py`.
  That file replays truncation only. Bands have no policy test. Fix: cite the
  `simultaneous_coverage` study cell (pending), or reword.

### 4. Low: `test_the_failure_probe_found_no_failure` asserts a constant against itself

Evidence: `tests/unit/test_stochastic_categorical_ltmle_design.py:145`. `FAILURE_PROBE_200` is
`dict.fromkeys(..., 0)` in the same file, so the test is true by construction. As a record of the
200-stream probe it is fine (`_f1_failure200b.log`, all zero). As a test it has no witness value.

Required fix: keep the constant as the record and drop the test, or rename it to state that it
records the probe. Do not count it as a check.

### 5. Low: the A/B probe omits X27's cross-fitted MSM path

Evidence: `_f1_ab.py` lists 13 subjects. None runs `canonical_crossfit_longitudinal_msm`. F1
rewired that path: `_pooled_node` became `sequential.pooled_node_inputs`, and the stacked arms
became `_stacked_arms`. I ran the check myself (`_f1rev_ab_cfmsm.py`): 3 subjects, X27 50af4f5a
against F1 HEAD, all bit-identical. So nothing moved.

Required fix: add this subject (or call `_f1rev_ab_cfmsm.py`) to the progress step 1 re-run
after each base merge. The X27 study runs on that path.

### 6. Info: some compositions have probe evidence only

Two compositions have no fast test: logit-link MSM over policy cells, and survival MSM over
policy cells. My probes give exact saturated reductions (at most 7.6e-15). The few-cluster floor
is tested in sample only. Optional: add the two saturated reductions to
`test_longitudinal_policy_msm.py`. They are cheap and they close the "MSM over policy cells"
claim for the logit link and for survival.

### 7. Info: node_kind presence depends on the data

`node_kind` appears only if a `"policy"` row exists. A policy that collapses on one sample and not
on another therefore changes the report schema. This is a recorded deviation, and the `cause` and
`horizon` columns set the precedent. No change is required. Mention it in the
`LongitudinalDiagnostics` docstring, which already says the column is conditional.

### 8. Info: the ATE pairs inherit the categorical-study discrepancy

The smoke gives `ate_regimen[mix vs low]` paired differences up to 9.2e-3 at n=2,000, all from
`low`'s pooled-vs-stratified design. The paired verdicts on the two ATE rows and on `low` read
under the default margins, as in `canonical-categorical-ltmle`. Declare this in the study page's
limits when you write it (progress step 4). Do not cite those rows as exactness evidence.
