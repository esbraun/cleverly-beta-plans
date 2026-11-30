# R1 implementation review 3: stage C5 (543ce66e, base e81051e1)

**Verdict: merge after fixes.** This review is read-only. The fixes are two test or reporting changes and some plan and docs edits. No change to the estimator arithmetic is needed. Re-review only the M1 test and the M2 fix.

Counts: 0 blockers, 2 majors, 5 minors, 1 nit.

Method: I read the diff, plan rev 6 (2.1, 2.5, 2.6, 3.4, 3.5, 4.1-4.5, 8.1-8.2) and the C5 entry in progress.md. I ran `tests/unit/test_riesz_longitudinal.py` (24 passed, 24 s) in a detached worktree at 543ce66e and ran four source mutations. Each file was restored and its sha256 checked. Ad-hoc probes of the summary and the fold refusals are below.

## Verified, no finding

- **(e) Freeze 1.** `git diff e81051e1 543ce66e -- src/cleverly/riesz/{dictionary,min_distance,direct,engine,targeting,nested}.py src/cleverly/estimators/_nuisance.py src/cleverly/fluctuation/` is empty. Point engine code changed in only two places:
  - `representers.py`: the additive `cumulative=None` field. Every changed branch is guarded by `if self.cumulative is not None`, and the point engine never sets it.
  - `methods.py`: the `longitudinal=True` branch only.

  Python module hashes are not gated (CLAUDE.md), so no row is needed in provenance-revisions.md.
- **(a) The `LTMLE._recursion` hook is result-neutral on every shipped path.**
  - `_SequentialEstimator._recursion` (estimator.py:6328) returns `_run_recursion(data, plans, mechanism, **settings)`. It receives exactly the arguments the old call site passed (8461), so the shipped behaviour is unchanged by construction.
  - No shipped class overrides it. The other `_recursion` names (ipsi.py:368, sdr.py:270, policy_variance.py:232) are module-level functions, not methods. `RieszLTMLE` is the only override.
  - Two paths never reach the hook: the learned-rule path (8435, `fit_learned_regimen`) and the truncation refit (12359, `_run_recursion`). A Riesz fit cannot take the learned-rule path because R-G7 refuses learned regimens. The refit is the known C6 item.
- **Storage order (check 2).**
  - Analytic: `omega_observed[j]` is `clever_t = 1(following t)/Gbar_t`, the product of the node 1..t factors (stored j..J-1). `omega_plugin[j]` is `counterfactual_t = 1(at risk t)/Gbar_t`, which equals `alpha_star[j] * omega_observed[j+1]` because at risk at t means following through t-1.
  - The derived `alpha[j] = omega_observed[j]/omega_observed[j+1]` gives `1(followed at t) Gbar_{t-1}/Gbar_t`, as plan 3.4 specifies. It is zero where the outer product is zero.
  - Direct: the products are formed by `_outer` (C4 code). `test_the_direct_products_are_formed_innermost_first` checks them against the stored factors.
- **Static regimen with censoring, traced.**
  - The analytic covariate route reads the shipped `pooled_node_inputs`, `_targeted_step` and `_finish_regimen_fit`. The curve reads `step.clever`. Off the rows at risk the plug-in is replaced by `_FILLER`, so the zero `sign(omega_plugin)` there does not matter.
  - Weighted plus logistic is exactly LTMLE: `test_the_weighted_analytic_fit_is_ltmle` gives `==` and `array_equal` on psi, curve, SE, CI, p-value, status, support row, per-node clever, rows and epsilon. It covers static, dynamic, contrast, clustered and weighted cases, all with censoring.
  - Mutation M4 (analytic `omega_plugin = clever`, the observed-state plug-in): 7 tests fail.
- **T-PAR-LC.** It meets the plan: the predictions differ by more than the floor, both scores are below 1e-8, `psi != psi_LTMLE`, and the gap is at most 0.1 SE.
- **T-CENS and T-CAT (check 3).** The substitution is sound, and it is stronger than the plan's wording.
  - The 2.7 remainder is an algebraic identity in `omega_n`. It holds for any representer, so a wrong representer cannot break it.
  - The Gateaux mismatch at oracle regressions tests the representer when the regression is right.
  - The bias with every regression wrong tests it when the regression is wrong: `P_n = P_0` and the score is solved, so the bias equals the remainder. That is zero at the true `omega` and nonzero at the mutated one.
  - Both are nonzero witnesses with the floor margin. The intent of plan 4.1 (the representer of the third arm, and the censoring factor) is tested.
- **(b) T-REPEATS deviation: correct on merits.** Shipped `LongitudinalResult.covariance` (estimator.py:2439) implements the Chernozhukov et al. (2018, eq. 3.14) matrix rule with `repeats > 1`, and documents it. A regimen fit is a `LongitudinalResult` whose weighted analytic twin is LTMLE itself. Refusing only for `riesz_tmle` would break the parity and the inherited support row, and would refuse a published rule. Only the plan text is wrong (see m1).
- **(d) NaN mechanism with the truncation warning silenced.** Within the estimate this hides nothing: psi and the curve read only `step.clever`, which the direct path replaces with the learned product (longitudinal.py:657). Mutation "drop the replacement" fails 2 tests (progress entry). `_draw_status` reads only `ratio_trims`. The guard checks that `omega` is finite. The NaN does surface in reporting, though; see M2.
- **The hook, refusals and dispatch.** `cross_fit=False` is refused by R-L1 in `configuration_refusal` before `cross_fit` is popped, so popping it is safe. Learned, stochastic, policy, MSM and survival regimens are refused by the catalog. The `plan.fold_average` branch only applies to tuned policies, which are also refused.
- **X129.** No learner is certified, and the new docs name none.
- **Check 7.** C5 adds no public result class and no new plot or sweep exemption. `RieszRegimenFit` subclasses `RegimenFit`.
- **Python 3.11-3.13.** Nothing version-specific: the dataclass subclass adds only defaulted fields. Ran on 3.13.

## Findings

### M1 (major): the direct longitudinal representer has no correctness witness

`src/cleverly/riesz/longitudinal.py:453-454`; tests at `tests/unit/test_riesz_longitudinal.py:385-433`.

**Failing state.** Mutate line 454 to `alpha_star = np.where(at_risk, member.alpha, 0.0)`. This evaluates the representer at the observed state, not the intervention state, so the plug-in update vanishes on non-followers at risk.

- All 24 tests pass.
- On the `_direct()` fixture the contrast moves from 0.3966 to 0.3835: 0.48 SE. The analytic estimate is 0.3812.

The direct tests check internal consistency only:

- the products equal the factors;
- the stored fits reproduce the factor;
- no mechanism is fitted;
- the support label.

Nothing compares the adapter's moment (`_stage_history`: covariate history, cell `following(t)`, state cell = 1, rows `A_j`) with the true node representer.

Mutation M2 (moment taken over all training rows, not `A_j`) was caught only incidentally: B1 refused one fixture. Mutation M3 (wrong fold evaluation) was caught by the same internal consistency check.

**Smallest fix.**

1. Add a population solve through the adapter's own `_stage_history` on NESTED3: saturated dictionary, unpenalized, weighted rows as in C4. It should return the true `alpha_t` and `alpha_star_t` at each node to 1e-12, with the M1 and M2 mutations as controls.
2. Add a finite-sample check that direct psi lies within a fixed multiple of the SE of the analytic psi on the `make_longitudinal` fixture.

### M2 (major): a `riesz_tmle` regimen fit's summary reports models and truncation that did not happen

`LongitudinalResult.summary()` on `riesz/longitudinal.py` results, with the NaN mechanism from `_unavailable_mechanism` (longitudinal.py:844-845).

**Failing input.** `_panel_study(800, 4)`, `RegimeMean({"always": 1, "never": 0})`, `estimate("riesz_tmle", n_folds=2, random_state=5, ...)` with the default `DirectRiesz`. `summary()` prints:

- the header "Longitudinal estimate (LTMLE)" and "Method: ... (LTMLE)";
- "Treatment model: super learner (default library)" and "Censoring model: super learner (default library)", although none was fitted;
- "Probability limits: [0.01, 1]";
- note [4]: "cleverly limited the estimated probability of following plan always through time 1 to [0.01, 1] for 100.0% of the units", followed by advice to refit with `truncation_curve`.

The note is false. The NaN cumulative is read as clipped everywhere, which is the same reason the C5 decision gives for silencing the warning. The method line is wrong on analytic fits too.

This is not in the known C6 list, which covers diagnostics and plot refusals, not the summary.

**Smallest fix.** Either take the summary into C6 explicitly, with a refusal or a riesz-specific method and model block, and record that in progress.md, or fix it now:

- The method line reads `fitted_method`.
- A direct fit shows no treatment, censoring or probability-limit rows and no truncation note.

A summary test on one direct and one analytic regimen fit should pin both.

### m1 (minor): the plan still says repeated longitudinal `covariance()` refuses

Plan 3.5 and the T-REPEATS line in 4.5 say `covariance()` refuses. The code keeps the shipped median rule, correctly (see (b) above).

**Fix.** Amend plan 3.5 and 4.5 to "point: refuses (`refuse_after_repeats`); regimen: the shipped matrix rule of `LongitudinalResult.covariance`".

### m2 (minor): the plan does not record the `split_plan`/`stratify_folds` refusal on regimen fits

`methods.py:3803-3818` refuses both on regimen fits. This is an explicit refusal, as CLAUDE.md asks, but it deviates from plan 3.5 ("one SplitPlan per draw ... a supplied plan" is gated), and plan 1.3 lists no refusal record for it.

On check (c): the longitudinal folds are LTMLE's own draw, and regressions and representers share them by construction (`folds` is passed to both, and `_evaluate` reads `folds.assignment`). So the only fold claim specific to the longitudinal path is "no training support on a node's `A_j`". A direct fit refuses that case through B1, with the positivity message seen under mutation M2. It is not pinned by a test.

**Fix.**

1. Add the refusal to plan 1.3 and 3.5, and mark T-FOLDS and T-UNEQUAL as point-only in 4.5.
2. Add one regimen test: a fold whose training rows hold no follower at node 2 refuses before any outcome learner, with its message.

### m3 (minor): the T-FOLDS assertions do not pin a reason

`tests/unit/test_riesz_longitudinal.py:556-567, 585` each accept any of `(DataError, CapabilityError, MethodConfigurationError)`. I checked that each case currently raises for its own reason:

- 119 vs 120 rows;
- the fingerprint;
- no generator record;
- a 'vfold' draw on clustered data;
- no arm in the training complement.

A regression to a common earlier error would still pass.

**Fix.** Add `match=` to each.

### m4 (minor): `capabilities.md` leaves out two conditions

`docs/user-guide/capabilities.md:156-168`:

1. "No registered study ... covers it yet, so its estimates read experimental" names only `DirectRiesz`. The analytic covariate route over several time points also keys `riesz_tmle` and reads experimental (`_support_engine`, longitudinal.py:807-809). The page does not say so.
2. The longitudinal parity sentence lacks the "only when its targeting step solves" condition the point sentence carries. The D8 guard (`check_direction`) can raise where LTMLE would report.

**Fix.** Two clauses on the page.

### m5 (minor): the point T-REPEATS refusal check is broad

`tests/unit/test_riesz_longitudinal.py:499` uses `pytest.raises(Exception, match="draw")`.

**Fix.** Assert `CapabilityError` and the record of `refuse_after_repeats`.

### n1 (nit): the test-file docstring overstates T-CENS and T-CAT

`tests/unit/test_riesz_longitudinal.py:16-18` says the mutations "break the Gateaux derivative and the remainder". They break the Gateaux derivative and the bias witness. The remainder identity itself still holds, as the C5 decision says.

**Fix.** Reword.

## Mutation log (worktree at 543ce66e, restored, sha256 verified)

| mutation | result |
| --- | --- |
| M1: direct `alpha_star := alpha` (longitudinal.py:454) | 24 passed: **survives** (M1 finding) |
| M2: direct training rows not restricted to `A_j` (`rows &= moment_rows` removed) | 1 failed, incidentally (B1 refusal in `test_a_direct_fit_learns_each_node...`) |
| M3: direct evaluation at the other fold's fit | 1 failed (bit-for-bit evaluate check) |
| M4: analytic `omega_plugin := clever` | 7 failed |

## Remediation (2026-11-30, commit 80c0b569)

| finding | fix | evidence |
| --- | --- | --- |
| M1 | `test_the_population_direct_solve_returns_each_true_node_factor`: NESTED3 as two mass-weighted copies of its support, prepared by the engine; fold k holds copy k, so each outer fold trains on the whole law. `direct_regimen_representer` runs through `_stage_history` and `_fit_stage` with a saturated indicator dictionary per node and an unpenalized `G rho = M` solve. Every node's `alpha` and `alpha_star` equal the longhand `1(follow)/P(follow at t \| H_t)` to 1e-12. In-test control: the moment read at the observed state is off by more than 1e-3. `test_the_direct_contrast_lies_near_the_analytic_one`: \|direct - analytic\| <= 2 analytic SE. | Source mutation `alpha_star := member.alpha` (the review's M1): 1 failed. Removing `rows &= moment_rows`: 2 failed. Both files restored, sha256 checked. |
| M2 | Fixed now. `method_key` returns `"riesz_tmle"` for a Riesz fit. The title is "Longitudinal estimate (Riesz LTMLE)" and the method line names the weight source. A direct fit has no treatment or censoring model row, no probability-limit row or setting, and no capped note. Vocabulary is additive (`LONGITUDINAL_*_NAMES["riesz_tmle"]`, `RIESZ_WEIGHT_SOURCES`). | Two summary tests, direct and analytic. Mutations: dropping the capped-note guard fails 1; dropping the `method_key` branch fails 2. |
| m1 | Plan text only; the proposed amendment is in the report to the coordinator. | none |
| m2 | `test_a_regimen_fold_with_no_follower_in_training_is_refused_before_any_learner`: one follower through time 2, learners that raise. Asserts the LongitudinalError message. The refusal fires in the shipped LTMLE preflight, before B1. Plan text in the report. | test passes |
| m3 | Each T-FOLDS case asserts its exception class and `match=`. | test passes |
| m4 | capabilities.md regimen paragraph: the analytic fit over several time points reads experimental unless `submodel="weighted"`, and it matches LTMLE only when its targeting step solves. | prose 0 findings; docs build passes |
| m5 | `CapabilityError`, `match="no established joint aggregation rule"`, `refusal.reason == INFERENCE_GAP`. | test passes |
| n1 | Test docstring reworded: the mutations break the Gateaux derivative and the bias with every regression wrong; the remainder identity is no witness. | none |
