# X58b plan review (section 13, rev 3.0)

Reviewer: adversarial plan review, cloud session, 2026-10-15. Plan: `X58-plan.md` section 13 at
`add3358` (branch `claude/project-thread-qm2csl`), with sections 1, 2, 5 and 12 for context. Code:
`cleverly-tmle` main `4e0f34ef` (X58a at `5bd51b1e`). Probes of this review:
`reviews/x58/x58b/review/` (each runs in seconds from the `cleverly-tmle` clone).

## Verdict

**Implement after fixes.** No blocker. The theory of the delta is correct where I checked it: the
exact V-fold stack, the fold-weight algebra `m_v`, `par`/`paf` through `U_obs`, the weighted
equations and the median-of-repeats expansion. The witness set is strong. The two major findings
concern policy and merge order, not mathematics. Several mutation controls are vacuous or
misassigned, and some clause-binding rows do not match the X58a rows they claim to copy.

| grade | count |
| --- | --- |
| BLOCKER | 0 |
| MAJOR | 2 |
| MINOR | 14 |
| NIT | 6 |

## 1. What I verified and found correct

| item | check | result |
| --- | --- | --- |
| which `beta` evaluates each row's score | read `_cross_fit_outcome_adaptive` (`ctmle.py:2801-2964`) and `_fit_per_arm_factors` (`:4202-4282`) | row `i`'s outcome score enters `beta_k` for every `k != v(i)`; its mechanism score enters `gamma_{a,k}` at `q^k`; its fluctuation and mean rows read `beta_{v(i)}`, `gamma_{a,v(i)}`. The plan's row-function table (13.3) is the code's system exactly |
| `m_v` | forward substitution by hand: `IF_{beta_k,i} = 1{v(i) != k} IF_{beta,i} / (1 - pi_k)`, the same factor on `IF_{gamma_{a,k}}` (the `(1 - pi_k)` in `A_{gamma_k, beta_k}` cancels), and `A_{eps|psi, beta_k} = pi_k A_{eps|psi, beta}` | `m_v = sum_{k != v} pi_k / (1 - pi_k)` is correct. Equal folds give 1 exactly. At `n = 1,503`, `V = 5` I get 0.99958 and 1.00062 (plan 0.999585 and 1.000624, rounding). The first-order bound `|m_v - 1| <= V^2 / ((V - 1)^2 n) <= 4 / n` confirms F2 for unweighted folds |
| structural zeros and order | the block order `(beta_1..V, gamma_{a,1..V}, eps_a, ..., psi)` | lower triangular; `A_{gamma_{a,k}, beta_j} = 0` for `j != k`; the cross-arm zeros of 13.2 hold because `R_a R_b = 0` |
| the conditional-on-partition step | `stratify_folds="none"` is the only cross-fitted value (`tmle.py:680-692`), so the labels read only the seed | valid in substance. See m1 for the citation |
| `par`/`paf` | `targets/builtin.py:354-380`, `targets/base.py:449-453` | `U_obs` decouples, its row is `w (Y - P_n^w Y)`, the gradients `(1, -1)` and `(psi_ref / psi_obs^2, -1 / psi_obs)` match the code. The material term is the stacked reference curve (F8 is right) |
| weighted equations | `weighting.py:132-174`, `counterfactual_means` (`influence.py:1313-1365`) | `IF_i = (w_i / w_bar)(-A_m^{-1} U_i)` with `A_m` on the normalized mass. Mean-one weights make it `w_i (-A_m^{-1} U_i)`. The "shipped minus stacked, then times `w`" route is exact if the recomputed shipped curve uses the weighted `psi` (F9 is right) |
| median of repeats | `median_estimates` (`influence.py:1136-1246`) | each draw is `psi + P_n IF + o_P(n^{-1/2})`, so the median is too. The displacement term is `O_P(n^{-2})` for parametric nuisances, so the split-adjusted variance is consistent and nearly exact |
| exact-law numbers | reran nothing long; read `par_paf_quadrature.log`, `three_arm_*_quadrature.log`, `band_joint_coverage.log` | every number in 13.2 and 13.4 matches its log |
| sizing arithmetic | `0.95 ** (1/6) = 0.99149`, `** (1/8) = 0.99361`, `** (1/14) = 0.99634`; budget sums 6.83 and 6.17 CPU-h | correct |
| negative controls at the exact law | logs and code | `shipped_curve` 0.845 (cross-fitted binary), 0.780 (`ey[1]`), 0.766 (`par`), 0.819 (weighted `ey0`), `cross_term_dropped` 1.163 (`ate[1 vs 0]` equals `ate[0 vs 1]` in SE), pointwise joint 0.826, shipped band 0.861 (reference 1). Each separates from its band at the planned sizes |

## 2. Major findings

### M1. D6 admits unstudied compositions, but 13.10 lets X58b merge before RM42b

**Where.** D6, 13.7, 13.10 row "RM42b".

**Finding.** D6 admits every composition the stack covers (`K >= 4`, weights with repeats, any `V`,
any `repeats`, a cross-fitted bounded outcome). The justification is RM42b: "a composition with no
studied support row returns its interval with the `experimental` label". But 13.10 says "the
predicate, the stack and the studies do not depend on it" and that the rows "follow in a small PR"
if RM42b has not merged. Between the two merges, an unstudied composition publishes an
unlabelled `influence_curve` interval. That breaks the standard the plan cites. The reverse order
also fails: RM42b's `test_support_rows.py` requires every registered study to be the evidence of a
row (RM42b-plan 3.6, item 3). If RM42b merges after X58b, its test fails on the two new slugs. If
X58b merges after RM42b without its rows, X58b's own CI fails on the same test.

**Remedy.** Make RM42b a hard dependency of the admission widening, not of the stack:

1. If RM42b has merged when a PR is ready, the PR adds its 13.7 rows and `RowCase`s in the same
   PR. Drop "follow in a small PR".
2. If RM42b has not merged, the predicate admits only the studied values: `n_arms <= 3`,
   `repeats in {1, 3}`, `n_folds == 5`, weights without repeats, and the studied cross-fitted
   outcome family. The widening to D6 then lands with the rows.
3. Tell the coordinator now that RM42b's G2a needs the two new slugs, or an `EXEMPT_STUDIES` entry,
   whichever merges first.

### M2. Estimated weights stay withheld, against the package's own rule and RM42b

**Where.** D5, 13.4 "Status", 13.5 row `weights_estimated=True`, Q3.

**Finding.** The plan keeps `weights_estimated=True` at `generated_design_plugin` (withheld)
because "the weight estimate adds a term to the curve that no equation here carries". That is true
of every estimator in the package, and the package answers it in another way.

- The ordinary `TMLE` reports the interval conditional on the weights at `influence_curve`
  (`weighting.py:120-128`: "the interval conditions on the weights, which `weights_estimated=`
  declares").
- The longitudinal stacked g-computation curve stamps `estimated_weight_plugin`
  (`longitudinal/estimator.py:3501-3534`), which RM42b makes a **shown** status with an
  `experimental` label (RM42b-plan 3.3, X50).

The per-arm stack conditional on the weights is exactly the fixed-weight stack of 13.4. So the
interval can be computed. RM42b's rule is "shows it, labelled, wherever an interval can be
computed". Today `_inference_status` already returns
`precedent_status(["influence_curve", super()._inference_status(data)])` for an admitted fit
(`ctmle.py:1610-1616`). One added status gives the right result.

**Remedy.** Admit `weights_estimated=True` on the `weights` axis. For an admitted fit with
estimated weights, stamp `estimated_weight_plugin`, as the longitudinal stacked curve does, with
the reason that the stacked curve conditions on the weights. Under RM42b that status is shown and
labelled `experimental` (evidence X50). Add one unit test of the status and the label, and no study
cell. If the plan wants to keep it withheld, put the question to Eric as a decision that departs
from the TMLE and LTMLE rule, and do not justify it with a missing term.

## 3. Minor findings

| # | where | finding | remedy |
| --- | --- | --- | --- |
| m1 | 13.3 "The limit argument" | "Theorem 5.21 then applies to the conditional law" is loose. Conditional on the partition, the rows are independent but not identically distributed, because each row function depends on its label. Theorem 5.21 is stated for i.i.d. data | Write the system as `sum_k (n_k / n) P_{n,k} U^{(k)}`, with each fold's rows i.i.d. given the partition. State the `V`-sample Z-estimator result: the Theorem 5.21 conditions per fold, independent sums, and `n_k / n -> 1 / V`. Or cite a multi-sample M-estimation result. Keep "Lindeberg" only for the CLT step |
| m2 | 13.2 code table, row `_oat_stack.py:620-626`; 13.8 X58b1 contents | The change that reads the shipped curve from the fit's arrays is listed under part (b), so it lands in X58b2. X58b1 needs it. `stack_report` rebuilds the shipped curve from one `beta` and one `gamma`, and a cross-fitted fit has `V` of each. The correction `shipped_recomputed - stacked` is exact only if the rebuilt curve equals the one `counterfactual_means` subtracts it from. Otherwise the reported curve is not the stacked curve. CW4 would catch it late | Move the `:620-626` change into X58b1's contents in 13.8. Add an exact check to CW0: the recomputed shipped curve equals the fit's shipped curve (from `counterfactual_means` without corrections) to `1e-14`, cross-fitted and in sample |
| m3 | F7, D4; reachable on main | The binary-only held set is reachable **today at `K = 2`**. `STACKED_ESTIMANDS` admits `ey`, whose binary names are `ey[0]`, `ey[1]`. `held = {f"ey{arm:g}"}` (`ctmle.py:1729`) is `{"ey0", "ey1"}`, so one failed arm withholds both arm means. Probe `review/probe_held_set_ey.py`: with arm 1 forced to fail, `estimands=("ey", "ate")` stamps `ey[0]` `stack_failure_plugin`, but `("ey0", "ey1", "ate")` keeps `ey0` at `influence_curve`. Conservative: the error withholds an interval that is valid, and it publishes no wrong interval | Move `_arms_read` (D4) and KW6's binary half into X58b1, or into a hotfix now. Add a `K = 2` case with `estimands=("ey", "ate")` to KW6. Build `_arms_read` from the target definition, not by parsing names. For example, let `TargetContext.finish` record the arms each estimate reads |
| m4 | F12; reachable on main | `ParametricOutcome.arm_columns` is unchecked, and the fit is **admitted**. Probe `review/probe_arm_columns.py`: binary data with `arm_columns=2` reads `W1` as an arm column and publishes `influence_curve` intervals. The stack is consistent with that model, so the interval covers that model's `psi*`. But the fitted model is not the declared `"arm_interactions"` model, so a user who believes the declared model is correct can undercover `psi_0`. The summary note also names the declared features | Hotfix candidate, small. The 13.2 preflight refusal is right, but it fires only on `type(outcome_learner) is ParametricOutcome`. Also check where a learner is resolved, so a `ParametricOutcome` inside a library or a wrapper is checked too. Alternatively, make `arm_columns=None` the default and have the estimator set it from `data.treatment_block`. Land it before X58b2, in X58b1 or a hotfix |
| m5 | F13; 13.2 row `ctmle.py:786-794`; 13.2 unit tests | The finding overstates the effect. On binary data, `estimands=None` and `"all"` resolve to sets with `att` and `atc`, and `CTMLE._check_estimands` refuses them before any fit (`ctmle.py:3157-3170`; probe `review/probe_stack_cost_and_estimands.log`). `"all"` contains `att`/`atc` at every `K`, so no CTMLE fit with `"all"` exists. At `K >= 3`, `None` gives `(ate, ey, rr, or)`, but the treatment axis refuses first. So F13 changes nothing on main, and the planned unit test "`'all'` judged by the resolved set" cannot be written. Also, `_resolve_estimands_for_data` runs refusals and can raise. The predicate runs from `_inference_status`, `_stack_report`, `_estimates_for` and `summary()` | Read `resolve_estimands(estimator.estimands, data.family, data.n_arms)` (pure, `targets/__init__.py:206`) inside a `try`. A raise means "refused, axis `estimands`". Replace the `"all"` test with a `K = 3` `estimands=None` admission test, and a test that binary `None` still raises the CTMLE `att`/`atc` refusal |
| m6 | DW0, DW2 mutation controls | DW0 lists "the unweighted mass in `A`" as a mutation it must catch. DW0 checks only `P_n[w U_i] = 0`, the score rows, and no Jacobian entry enters a row. That mutation cannot fail DW0. DW2 (`w -> 7 w`) is vacuous at the fit level, because `CausalData` rescales weights to mean one (`weighting.py:134-141`) before the stack sees them. Its mutation "an unnormalized mass" never reaches DW2's input | Drop the `A` mutation from DW0. DW1 carries it. Run DW2 on `StackProblem` directly, with raw masses `w` and `7 w` and no data layer. At the fit level, assert that the stored `data.weights` are the same for `w` and `7 w`, which is the real invariant |
| m7 | RW2, RW1 | RW2 asserts "the stored `repeats[r].estimates` keep their own statuses". `RepeatFit` has no `estimates`, only `nuisance`, `fluctuations`, `psi` and `seed` (`_nuisance.py:710-740`). RW1 needs each draw's curve and SE, which the result does not store either. The `repeats` group's `shipped_curve` median control needs each draw's shipped SE | Specify where per-draw statuses, curves and shipped SEs come from: recompute them through `fitted_stack(result, draw=r)` and `stack_report`, or add a per-draw status record to `RepeatFit` that `save()` carries. Rewrite RW2's last clause to check that record |
| m8 | D2 (`tmle.py:1713-1738`) | The restamp applies `precedent_status` over each name's draws for **every** point fit. Today two different *fit* statuses across draws raise `ValueError` in `median_estimates`, and that guard catches a real defect. With D2 such a fit returns the more restrictive status. Under RM42b, `median_estimates` also requires one `support` across draws (RM42b-plan 3.2 step 8). A restamped status changes the label, so the support must be recomputed after the restamp | Restrict the restamp to `PARAMETER_STATUSES` beside one shared fit status, and keep the `ValueError` for differing fit statuses. Do the restamp before RM42b's support stamp, or recompute `support` from the final status. Name the ordering in the X46 helper both rows share |
| m9 | 13.6 "RM39b2 contract", clause-bindings table | The table says it copies X58a's rows (`clause-bindings.csv:509-518`), but it differs. X58a binds `interval_calibration, coverage in calibration band` to `bias`, and the plan writes `affine`. The `simultaneous_coverage` rows copy `canonical-multi-arm-tmle` (`se_low`, `se_low`). The per-arm OAT precedent `ctmle-oat-per-arm` binds them to `se_high` and `none` (`:505-506`). The row `se ratio above band` is marked "both", but X58b1 has no inflated control (`cross_term_dropped` is only in X58b2), so its subject may not use that clause | Copy X58a's `coverage` binding (`bias`). Mark the `simultaneous_coverage` perturbations "from the binding search". Drop `se ratio above band` from X58b1 unless the search shows a positive row decides it alone |
| m10 | 13.6 "Sizing" | `G` counts calibration groups only, as X58a did. The type I groups (`crossfit_null`, `three_arm_null`), the X58b2 primary phase (800 replicates, gated rows) and the negative controls, which must come out red, also decide whether the study passes under `gated`. The study-wise probability is the product over all of them, not `0.95` | In the design test, compute each type I group's exact pass probability at the declared ceiling, each control's probability of being red, and the primary rows' pass probability. Either fold them into `G` or show that their product is at least `0.999` and report the study-wise figure with them included |
| m11 | 13.6 groups `three_arm_crossfit`, `three_arm_generated_design` | The old three-arm cells fit `reference="0"` with `estimands=("ate",)` (`ctmle_oat_per_arm_properties.py:362-383`), so they read `ate[1 vs 0]` and `ate[2 vs 0]`. The new cells fit `reference="1"` and read `ate[0 vs 1]` and `ate[2 vs 1]`. `ate[0 vs 1]` has the same SE as `ate[1 vs 0]`, but `ate[2 vs 0]` is not measured. So "re-measures the old three-arm cell" is incomplete, and F19's partial closure would rest on a different contrast. The `reference="1"` reason (F15) concerns `par[0]` and the in-sample `three_arm` group, not these | Fit `three_arm_crossfit` and the three-arm generated-design pair with `reference="0"`, the old cells' setting. The shipped ATE ratio there is still 0.882, which the control separates. Keep `reference="1"` for `three_arm` (in sample, `par[1]`) |
| m12 | D5, 13.5 rows `target_weights`, `cv_evaluation`, fold-specific targeting, `split_plan` | The reasons do not meet the RM42b standard or CLAUDE.md ("explain what is missing"). "Not studied" (`target_weights`, Q4) is not a reason to withhold under RM42b. Unstudied means experimental. For fold-specific targeting and `cv_evaluation=True`, the claim that they "need a new argument" is wrong for parametric nuisances. A per-fold `eps_{a,k}` (and per-fold `psi_{a,k}`) is the same finite stack with fold masks on the `eps` and `psi` rows, the standard step of 2.4. `split_plan` has a real theory reason the plan does not state: a supplied plan can read the data, which breaks the label-independence step of 13.3 | State each reason as what is missing: `target_weights=True` and fold-specific targeting are "not implemented in the stack" (one equation each), and `split_plan` is "a supplied partition can depend on the data, and the conditional argument needs labels independent of the data". Optionally carry fold-specific `eps_{a,k}` in `FoldStackProblem` (masks only) and admit it as experimental under RM42b |
| m13 | 13.3 code table, predicate `n_folds` "any value" | The theory needs `V` fixed as `n` grows, and the dense build scales badly. `StackProblem.blocks` allocates a dense `(dim, dim)` Jacobian and an `(n, dim)` row matrix, with `dim = V (p + K r) + 2K`. At `K = 3`, `p = 12`, `r = 4`, `V = n = 1,500` (leave-one-out), `dim = 36,006`, which needs a 10 GB Jacobian. Nothing refuses it | Refuse a fold count whose smallest training or held-out fold is below a stated floor (for example `n_k < 30`), or `V > 20`, with `INVALID_DECLARATION` and the reason. Or build the fold blocks block-sparse. State in 13.3 that the result holds for fixed `V` |
| m14 | 13.9 F10 | The premise "ordered only by `map_parallel`'s order" is not a defect: `map_parallel` returns in job order (joblib `Parallel`, `utils/parallel.py:46-52`), and the job order is the fold order. The real fragility is that `_cross_fit_outcome_adaptive` drops `None` diagnostics (`if q_diagnostic is not None`, `if entry is not None`), so a missing entry shifts every later fold. Strata would add several entries per fold and arm | Keep `FoldCoefficients` keyed by fold. Restate F10: "entries are positional and a dropped `None` shifts them". Make `FoldCoefficients` construction raise if any fold lacks its entry, and do not filter |

## 4. Nits

| # | where | finding | remedy |
| --- | --- | --- | --- |
| n1 | F2 | Under weights, `pi_k = P_n^w[1{v = k}]` is random, so `m_v - 1 = O_P(n^{-1/2})`, not `O(1/n)`. The limit is still 1, and the exact stack is unaffected | Add the weighted rate to F2 |
| n2 | PW1 mutation "an `ey_obs` row set independent of the arm rows" | No code path computes a `par` variance without the cross term (`par`'s curve is a difference of curves), so the mutation tests the witness, not a seam | Replace it with a seam mutation: `_par` reads the arm mean from before the correction |
| n3 | 13.2 band numbers | The exact-law band numbers quoted (0.867 shipped band) are for `reference="0"`. The three-arm study fits `reference="1"` (0.861) | Quote the reference-1 numbers, or state the reference |
| n4 | 13.5 row `simultaneous=True` with `repeats > 1` | Behaviour change to record. `simultaneous` defaults to `True`. Today a repeated per-arm fit is refused by the predicate, so its band is skipped and the fit returns. After X58b2 admits it, `refuse_after_repeats` raises (`tmle.py:1784-1790`). This matches `TMLE`, but a default-configured repeated fit that returns today will raise | Add a unit test and a docs line. The `repeats` group must pass `simultaneous=False` |
| n5 | 13.6 band cells under D3 | The plan does not say how a replicate with a failed arm counts for `simultaneous_coverage`, where the band is built over a subset or not built | State that any estimate of the band set at a status other than `influence_curve` makes the replicate lost for the band cell, as RM39b2 counts the pointwise cells |
| n6 | 13.6 cost | The plan's own per-replicate costs give `5,000 x 3.75 = 18,750` CPU-s (5.2 h) for pilot step 2, not 4 h. From this review's timings (`review/probe_stack_cost_and_estimands.log`: in-sample stack 0.011 s at 1,500 and 0.049 s at 8,000; cross-fitted fit without the stack 0.062 s and 0.161 s), a V-fold stack at about `V x` the in-sample cost puts `crossfit_8000` near `(0.16 + 0.25) x 1.5 = 0.62` CPU-s, against 0.50. The three-arm in-sample time (0.026 s) was measured on a refused fit, which ran no stack | Restate the pilot as about 5 CPU-h and the total as about 32 CPU-h, inside the stated 25 to 45. Measure a three-arm admitted fit before the budget table is fixed |

## 5. Shipped-code bugs: reachable on main today?

| plan finding | reachable on main at `4e0f34ef`? | why | hotfix candidate |
| --- | --- | --- | --- |
| F5 repeats crash on a stack failure | no | the predicate refuses `repeats != 1` (`ctmle.py:652`), so no draw reads the stack and every draw is `generated_design_plugin` | no |
| F6 band crash on a failed estimate | no | the predicate refuses `simultaneous=True` (`ctmle.py:678-681`); a refused fit is non-inferential and the band is skipped (`tmle.py:1776-1781`) | no |
| F7 binary-only held set | **yes, at `K = 2`** (m3), not at `K >= 3` | `ey` is in `STACKED_ESTIMANDS` and names `ey[0]`, `ey[1]` on binary data. Over-withholding only | yes, low severity, conservative |
| F9 unweighted `psi` | no | the predicate refuses weights (`ctmle.py:713-717`) | no |
| F10 fold coefficients not keyed by fold | no | `cross_fit=True` is refused, `fitted_stack` refuses a cross-fitted fit, and the order is deterministic (m14) | no |
| F12 `arm_columns` never checked | **yes** (m4) | binary data with `arm_columns=2` is admitted and publishes `influence_curve` intervals for an undeclared model | yes, small |
| F13 `estimands=None` / `"all"` | no observable effect | binary `None`/`"all"` are refused by `CTMLE._check_estimands` (`att`, `atc`); `K >= 3` meets the treatment axis first (m5) | no |

## 6. PR split and dependencies

| item | holds? | note |
| --- | --- | --- |
| X58b1 = (c) binary unweighted, X58b2 = (b) + (d) on X58b1's stack | yes | needs m2 (shipped-curve reading in X58b1) and preferably m3 and m4 in X58b1 or a hotfix |
| old three-arm and weighted cells need (c) (F11) | yes | verified: every old property cell except `in_sample_control` cross-fits at `V = 5` |
| RM42b soft | no for D6 | M1 |
| X46 shared helper for D2 | yes, with m8's scope | the helper must handle parameter statuses only and the RM42b support stamp |
| RM39b2 | merged; contract mostly complete | m9, m10, n5 |

## 7. Remedy checklist for rev 3.1

1. M1: RM42b becomes a hard dependency of the D6 widening, with rows in-PR and a fallback
   predicate restricted to studied values.
2. M2: admit estimated weights at `estimated_weight_plugin`, or take it to Eric explicitly.
3. m2, m3, m4: move the shipped-curve reading, `_arms_read` and the `arm_columns` refusal into
   X58b1 or a hotfix.
4. m5: use the pure `resolve_estimands`, and fix the tests.
5. m6, m7, n2: repair the vacuous or misassigned mutation controls and the RW fields.
6. m8: restrict D2 to parameter statuses and order it with the support stamp.
7. m9, m10, m11: clause bindings, study-wise `G`, and `reference="0"` on the re-measuring
   three-arm cells.
8. m1, m12, m13, m14, n1: theory wording, refusal reasons, the `V` floor, and F10's premise.
