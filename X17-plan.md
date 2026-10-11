# X17 plan: outcome-adaptive C-TMLE intervals from per-arm scalar designs (rev 2)

Rev 2 adopts `X17-plan-review.md` (15 findings) and the orchestrator decisions of 2026-10-06. The
review disposition and the orchestrator decisions are at the end. Rev 1 is saved as
`_x17_plan_rev1.md`.

Row: main-roadmap priority 1.11, details `#x17-outcome-adaptive-c-tmle-intervals-from-per-arm-scalar-designs`
(`docs/roadmap.md` at `a076f407`: lines 389-430; F19 at 1180-1240; grid row 75; F19 grid row 119).
Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17`, branch `agent/beta-x17`, at
`a076f407`. Main is at `58bdf635` (PR #267). PR #267 does not touch `ctmle.py` or
`_inference_status.py`. **Implementation starts after X15 merges** (checklist step 0).

Local files in this folder (none committed):

| file | content |
| --- | --- |
| `_x17_bcvdl.txt` | pdftotext of `_x18_bcvdl_preprint.pdf` (arXiv:1901.05056v1) |
| `_x17_law_design.py`, `_x17_law_design.log` | the law-level design numbers of 3.4 (10^6 Monte Carlo, Gauss-Hermite projections, no estimator fit) |
| `%TEMP%/x17_probe.py` | the configuration probe of 1.1 |

---

## 1. Scope, contract, definition of done

### 1.1 What ships today

- `CTMLE(strategy="oat")` (`src/cleverly/estimators/ctmle.py`). `_outcome_adaptive_nuisances`
  (lines 1014-1069) fits ONE categorical treatment learner on the `n x K` design
  `[Qbar(a, W) for a in arms]`. `_cross_fit_outcome_adaptive` (lines 1071-1192) does the same per
  fold with the fold-local nesting: the fold-`v` outcome model builds both sides of the design, and
  `g_v` is fitted on `train_v` only. The shared TMLE pipeline then runs the `K`-column mean
  fluctuation. `mean_submodel` (`fluctuation/submodel.py:463-470`) builds the disjoint columns
  `1{A=a}/g_a`.
- `CTMLE._inference_status` (lines 704-732) returns `"generated_design_plugin"` on every `oat` fit.
- The probe (`x17_probe.py`, n=600) shows what `oat` accepts:
  - in sample and cross-fitted;
  - fixed `weights=` and `strata=`;
  - `delta=` in sample only;
  - `repeats=` with `simultaneous=False`.

  It refuses `id=`, `att` and `atc`. The mean-group estimands are
  `ey, ey1, ey0, ate, rr, or, ey_obs, par, paf`.
- `Propensity(values, arms, simplex=False)` (`estimators/_nuisance.py:142-200`) supports a mechanism
  off the simplex, and `bounded()` clips it column by column. The DR-TMLE composite (`composite.py:254`)
  uses it at every arm count.

### 1.2 What this row changes

The row adds the per-arm scalar design and makes it the `oat` default. For arm `a`, the fit regresses
`1{A = a}` on the one column `Qbar_n(a, W)`. Column `a` of an off-simplex `Propensity` holds
`P(A = a | Qbar_n(a, W))`. The existing `K`-column mean fluctuation then targets each arm with its own
coefficient. The columns have disjoint supports, so the log-likelihood is separable and strictly
concave in `(eps_1, ..., eps_K)`.

- For the iterative logistic and linear fluctuations, the joint MLE equals the `K` scalar MLEs **at
  convergence**, to solver tolerance. The iterates are coupled: `_newton_logistic`
  (`fluctuation/iterative.py:733-771`) backtracks with one step scale, and the outer loop stops on the
  joint maximum relative score (line 579).
- For `targeting="one_step"` (`CTMLE` does not refuse it), the universal-path direction is joint, so
  `Q*` differs from `K` scalar one-step updates. Each arm's equation is still solved, which is
  condition (i).

No new targeting code is needed (finding 5).

**API.** `CTMLE(..., oat_design: Literal["per_arm", "shared"] | None = None)`. `None` resolves to
`"per_arm"` under `strategy="oat"` in `__init__`, as `preorder` resolves. A selector strategy with a
non-`None` value raises `ValueError("oat_design= only applies to strategy='oat', not 'greedy'")`. A
reloaded fit carries the resolved value. `"shared"` is the current construction, kept byte-identical.
`CollaborativeTMLEMethod` (`methods.py`) passes the setting through.

### 1.3 Contract (new subsection of `docs/technical-reference/collaborative-tmle.md`, "The per-arm outcome-adaptive design")

| item | content |
| --- | --- |
| base result | Benkeser, Cai and van der Laan (2020), *Statistical Science* 35(3), Theorem 1. Preprint arXiv:1901.05056v1, printed pages: Section 3 steps 1-7, pp. 8-9; Theorem 1, p. 9; Section 3.1, pp. 9-10; Remark, p. 10; Appendix D "Cross-validated CTMLE", p. 26; Appendix F "Details for Theorem 1": conditions (i)-(vi) pp. 28-29, proof pp. 29-33, discussion pp. 33-34. The published article and Supplement A locators come first in the contract. If Supplement A cannot be read, the contract cites preprint v1 and says so |
| the reported curve | `D(O | Qbar_0, Q_0W, G_0(. | Qbar_0))`, the influence function of Theorem 1. It is **not** the efficient influence function. Its variance is at most the EIF variance (superefficiency, Theorem 1, p. 9). No doc text, summary label or `assessment_note` reachable from an admitted `oat` fit calls this curve "efficient". The implementer greps `efficien` in those strings |
| why no generated-design term | the proof writes `R2 = R21 + R22 + R23 + R24` (pp. 30-31). R24 is the effect of the generated regressor. Lemma 1 with condition (v) bounds it by `||Qbar_n - Qbar_0||`, and condition (ii) makes the product second order. R22 is condition (vi). R23 is condition (iii). The term is absent **because** of (iii), (v) and (vi) |
| the measurability step | the proof replaces `A` by `G_0(. | Qbar_n, Qbar_0)` inside `P0[(G_n - A) f]`. That step needs `f = (Q*_n - Qbar_0)/G_0(. | Qbar_n)` to be measurable in `(Qbar_n(W), Qbar_0(W))`. In `cleverly`, `Q*(a, W) = expit(logit(shrink(Qbar_n(a, W))) + eps_a / bound(g_a(Qbar_n(a, W))))`. `mean_submodel` reads only column `a`, and `shrink` and `bound` act elementwise. So `Q*(a, .)` is a function of `Qbar_n(a, W)`, per arm, in sample and in each fold |
| step (a): one treatment-specific mean | Theorem 1 directly. The design is the arm's own initial prediction (condition vi) |
| step (b): every arm | an indicator reduction to `1{A = a}` for each arm. The Remark on p. 10 states the ATE route: "repeating the entire procedure but switching the labeling of the treatment". Then a fixed-dimension stack of the `K` curves on the same rows, with the joint covariance from the stacked curves |
| step (c): contrasts | linearity for `ate` and `par`. The delta method for `rr`, `or` and `paf`, on the log scale as shipped. `ey_obs` has the curve `Y - E[Y]`. The band is the multiplier band of the fixed-dimension stack |
| step (d): cross-fitted | Appendix D, p. 26: fold-trained `Qbar_{n,v}` and `G_{n,v}(. | Qbar_{n,v})`, and one coefficient "found by pooling over the validation samples". Sample splitting replaces the Donsker part of (iv). The fit pools one coefficient per arm over the stacked validation rows. There is no fold-local update. Verdict (k) records this |
| step (e): fixed weights | Theorem 1 under the weight-tilted law. The projection identity `E^w[(G^w(. | Qbar) - A) f(Qbar)] = 0` holds, with `G^w` the weighted projection. The weighted empirical process gains a fixed bounded factor (the chain rule with a known weight). The in-sample design already passes `data.weights` (`ctmle.py:1033`), and so does the cross-fitted `fit_on_rows` (`ctmle.py:1135`). Estimated weights keep `estimated_weight_plugin` through `super()._inference_status` |
| step (f): repeats | each draw is asymptotically linear with the split-free curve `D(Q_0, G_0(. | Q_0))`. This is the setting of Chernozhukov et al. (2018), equation 3.14, and `median_estimates` (`inference/influence.py:1129`) ships. With `repeats > 1`, more than one estimate and the default `simultaneous=True`, an admitted fit raises through `refuse_after_repeats` (`tmle.py:1533`), as `TMLE` does |
| one divergence from Appendix D | the plug-in is the stacked whole-sample mean `sum_v (n_v/n) P_{n,v} Q*`, not `(1/V) sum_v P_{n,v} Q*`. `random_partition` deals near-equal folds, so the difference is `O(V/n)` times the outcome range, which is `o(n^{-1/2})` |
| variance | in sample: the empirical variance of the reported curve, consistent under (iv). Cross-fitted: the stacked out-of-fold curve. The Section 3.1 fold-centred variance is not added, because `CTMLE` refuses `cv_evaluation=True` |
| inherited conditions | (i) the curve equation is solved to `o_p(n^{-1/2})`. (ii) `Qbar_n` and `Q*_n` converge at `o_p(n^{-1/4})` in `L2(P0)`. **(iii), operational: the treatment learner is consistent for `P(A = a | Qbar_n(a, W))` at `o_p(n^{-1/4})`.** A misspecified learner makes R23 first order whenever `Q*_n - Qbar_0 = O_p(n^{-1/2})`, which includes every correctly specified parametric outcome model. (iv) The curve converges in `L2`; the Donsker condition applies in sample only. (v) `G_0(. | Qbar_n, Qbar_0)` is differentiable in `Qbar_0` with a bounded derivative. (vi) The term from fitting `G` on the initial `Qbar_n` is negligible. **Positivity: the projection `P(A = a | Qbar_0(a, W))` lies inside `g_bounds`.** A binding bound makes `G_n` inconsistent for the projection on the clipped set, and R23 is then first order there. Also: iid rows, or fixed known weights, and a consistent outcome regression. A correct `g` alone does not give consistency |
| the source's own warnings | Section 4.1 (p. 12): "the estimated standard errors of CTMLE had poor performance, often underestimating the true variability". The Discussion (pp. 17-18) calls it "an irregular estimator, it may perform poorly for certain data generating distributions", and notes "the poor behavior of the confidence intervals in both simulations". The limit is pointwise at a fixed law, not locally uniform. The contract quotes both passages and states the revert rule of 3.4 |
| admitted (status `influence_curve`) | `strategy="oat"`, `oat_design="per_arm"`, complete outcomes, no `strata=`, fixed weights or none, and `repeats >= 1`. In sample and cross-fitted, `K >= 2`. Estimands `ey, ey1, ey0, ate, rr, or, ey_obs, par, paf`. Outputs: pointwise intervals, p-values, the default band (`repeats=1`), the X20 derived contrasts, the E-value with CI, and `variable_importance`. This holds only while `OAT_PER_ARM_INFERENTIAL` is `True` (3.4) |
| still `generated_design_plugin` | every `oat_design="shared"` fit (F19), and a per-arm fit with `delta=` or `strata=` (X29, 2.7) |
| bootstrap | `n_bootstrap=` keeps the diagnostic framing on every `oat` fit. Theorem 1 does not cover the bootstrap of a superefficient estimator |
| key | `per_arm_design_admits(estimator, data)` in `ctmle.py`. It reads the strategy, `oat_design`, whether the data have missing outcomes, `data.strata`, and `OAT_PER_ARM_INFERENTIAL`. It never reads a fitted array, which is the rule of `declares_full_adjustment_only` |

### 1.4 Definition of done

- `oat_design` ships, with per-arm as the default. For the canonical subjects, `"shared"` arrays are
  byte-identical to `a076f407` (3.6).
- Admitted fits take `influence_curve`. Every other `oat` fit takes `generated_design_plugin` with the
  rewritten reason (2.6). Status tests cover both designs.
- The fast tests, nonzero witnesses and mutation controls of 3.1 and 3.2 pass.
- The registered study `ctmle-oat-per-arm` (3.4) runs once, last. It publishes under the declared
  policy, and the revert flag applies as declared.
- The docs of step 9 are updated. Verdict (k) reads "shipped", and the new X29 verdict row is added.
  The references entry is updated, and the prose ledger is judged.
- X17 leaves `docs/roadmap.md`. X29 is added, and F19 is narrowed.
- `ruff format`, `ruff check`, `mypy`, the fast suite, `python -m tests.prose` and `nox -s docs` pass.
  CI is green, and the PR reads MERGEABLE.

### 1.5 Parity table

| comparator (pinned) | construction | reports | `cleverly` after X17 |
| --- | --- | --- | --- |
| `ctmle3` 0.1.0 `LF_oat` + `tmle_oat_TSM_all` (`a4ea77b`) | shared multinomial design, in sample, `K` TSM fluctuations | points; Wald CI from the curve | `oat_design="shared"`: the same points (studies `canonical-ctmle-oat` and `canonical-multi-arm-ctmle-oat`, unchanged). `ci` is withheld (F19). `plugin_interval` equals the ctmle3 interval (the existing 5/5 and 9/9 equivalence) |
| `drtmle` 1.1.2 `adapt_g=TRUE`, `a_0` = every level (`538a3a2`) | with two levels, one logistic fit on `(Q1W, Q0W)`. With three or more, a sequential conditional-binary chain over the levels (the multi-level branch, `R/estimate.R` 337-371) on the stacked `QaW` columns. It is not one multinomial | `tmle` est and cov | no per-arm parity, and no registered pairing |
| `drtmle` 1.1.2 `adapt_g=TRUE`, binary recode per arm (3.3) | `A_a = 1{A = a}`, `a_0 = c(1, 0)`, `Qn = list(Qbar(a, W), Qbar(a, W))`. Level 1 is `P(A = a | Qbar(a, W))`, with `H1 = 1{A=a}/g` (`fluctuateQ1`) | `tmle$est[1]`, `tmle$cov[1, 1]` | `oat_design="per_arm"`, `cross_fit=False`: the paired primary of the registered study, per arm |
| `drtmle` `cvFolds > 1` with `adapt_g` | `g` is fitted on stitched out-of-fold `Qn` (`allW <- Reduce(cbind, Qn)`), not on the fold-local nesting | — | no parity claim. The implementer confirms this reading before the evidence page states it |
| `ctmle` 0.1.2 | no outcome-adaptive path | — | — |

---

## 2. Design

### 2.1 Nuisance code (`ctmle.py`)

- In sample, `_outcome_adaptive_nuisances` calls, for arm `j`,
  `cross_fit_predictions(learner, design[:, [j]], (data.treatment == arm).astype(float),
  data.weights, base.folds, task="classification", classes=(0.0, 1.0), clip=(0, 1), ...)`. It takes
  the class-1 column and stacks the columns into `Propensity(values, arms, simplex=False)`.
- Every arm uses **one seed**, the seed of the draw. Each arm's learner clone then gets the same
  random stream, and the result is deterministic (finding 14).
- Cross-fitted, `_cross_fit_outcome_adaptive.run_fold` lets the fold's outcome model build
  `generated` first. It then fits `K` binary models on `train`, regressing `1{A = arm_j}` on
  `generated[train, [j]]`, and predicts on `generated[test, [j]]`. The nesting is unchanged.
- `CTMLEOutcomeAdaptiveFit` gains `design: Literal["per_arm", "shared"]` and
  `treatment_risk_by_arm: Mapping[str, float] | None`. Under per-arm, `treatment_risk` is the sum over
  arms of the weighted binary deviance. `describe()` names the design: "used one Qbar feature per arm
  in K binary mechanisms", or "used K Qbar features in one categorical mechanism". `summary()` prints
  the design.
- `nuisance_diagnostics["propensity"]` becomes a list of per-arm learner diagnostics.
- The implementer audits every consumer of `nuisance.propensity.values` and `.arm(` for a simplex
  assumption. Each one below gets a per-arm smoke test at K=2 and K=3:
  - calibration and discrimination;
  - `positivity_report`, `truncation_curve` and `missingness_tilt`;
  - the assessment battery;
  - the simulated-confounding surfaces. `_simulated_confounding_incremental.py:108` already branches
    on `simplex`.

### 2.2 The curve per arm, the joint covariance, contrasts, bands

Nothing new is computed. Arm `a`'s curve is `1{A=a}/g_a (Y - Q*(a,W)) + Q*(a,W) - psi_a`, with `g_a` the
bounded per-arm column. The stacked `n x K` curve feeds the shipped covariance, the contrasts,
`ey_obs`/`par`/`paf`, the median aggregation and the band.

### 2.3 Status and the revert flag

```
#: Whether an admitted per-arm outcome-adaptive fit publishes inference. Declared True with the
#: registered study ctmle-oat-per-arm. A red positive coverage or calibration cell of that study,
#: with no defect found, sets this to False: the per-arm status is then generated_design_plugin.
OAT_PER_ARM_INFERENTIAL: Final[bool] = True        # in ctmle.py, beside the status hook

def _inference_status(self, data):
    if declares_full_adjustment_only(...): return super()._inference_status(data)
    if is_selector_strategy(self.strategy): return "working_mechanism_plugin"
    if per_arm_design_admits(self, data): return super()._inference_status(data)
    return "generated_design_plugin"
```

`super()` gives `influence_curve`, or `estimated_weight_plugin` for estimated weights. `id=` is refused
earlier. `variable_importance` asks the same hook before its first fit. A test flips the flag by
monkeypatch, and asserts that every admitted case then withholds with the reason (3.1 #8).

### 2.4 Bootstrap licence

Add `TMLE._bootstrap_inferential(self, data) -> bool`, which returns `POINT_BOOTSTRAP_INFERENTIAL`
(`tmle.py:453`, used at line 1557). `CTMLE` returns `False` when `strategy == "oat"`. The ordinary TMLE
path returns the same constant, so the `full-refit-bootstrap` subject replays byte-identically.

### 2.5 Which `oat` fits become inferential

| fit | before | after |
| --- | --- | --- |
| default `oat` fit: complete, no strata, unweighted or fixed weights, any `repeats`, in sample or cross-fitted, any `K` | `generated_design_plugin` | `influence_curve`, while the flag is `True` |
| the same fit with estimated weights | `generated_design_plugin` | `estimated_weight_plugin` |
| `oat_design="shared"`, any configuration | `generated_design_plugin` | unchanged (F19) |
| per-arm with `delta=` (in sample) or `strata=` | `generated_design_plugin` | unchanged in X17. Both qualify as natural extensions, and X29 builds them (2.7) |

### 2.6 The rewritten reason of `generated_design_plugin`

`NON_INFERENTIAL["generated_design_plugin"].reason` (`_inference_status.py:197-210`), in STE:

> "This outcome-adaptive collaborative fit, strategy='oat', reports no confidence interval, no
> p-value and no standard error. The shared design, oat_design='shared', fits one treatment mechanism
> on the outcome predictions of every arm, and no result covers it. The per-arm design,
> oat_design='per_arm', has a result: Benkeser, Cai and van der Laan (2020), Theorem 1. The package
> does not yet build that design for missing outcomes or baseline strata. The point estimate stands.
> The plug-in standard error of the ordinary curve remains as a diagnostic under plugin_std_error and
> plugin_interval. For an interval, fit oat_design='per_arm' on complete data without strata, or fit
> TMLE. F19 and X29 in docs/roadmap.md track the rest."

If the revert flag is set (3.4), the post-run commit adds one sentence that names the red cells of
`ctmle-oat-per-arm`. It also drops "For an interval, fit oat_design='per_arm' ...". The other
`StatusRecord` fields stay unchanged.

### 2.7 Roadmap: F19 narrowed, new row X29

**F19** keeps two items:

1. the shared multinomial design, with its vector target, joint fluctuation and shared-mechanism
   covariance;
2. uniformity for both designs.

- Its transport item narrows to the shared design.
- Its "X17 builds ..." sentence becomes "The per-arm design ships with the `influence_curve` status;
  [collaborative TMLE](...) states its contract."
- The F19 grid row (line 119) becomes "Every `oat_design="shared"` fit, and every per-arm fit with
  missing outcomes or strata, refuses ...".
- The two red F19 cells measure the shared design, and they stay with F19.

**X29** is the next unused ID. `git log -p origin/main -- docs/roadmap.md` shows X1-X28. The rev-1 X15
plan proposed X29 and then dropped it, so X29 never entered the file. The implementer re-checks the ID
after merging X15 and the other in-flight rows. X29 sits in the grid right after X17, at priority
1.12, and the rows after it move down by one.

| field | text |
| --- | --- |
| grid | `\| 1.12 \| Per-arm outcome-adaptive C-TMLE with baseline strata and missing outcomes \| natural extension of Theorem 1 \| X17 \| [X29](#x29-...) \|` |
| contract, part (a): baseline strata | the base is Benkeser, Cai and van der Laan (2020), Theorem 1, as X17 ships it. The step is a finite partition with a per-stratum design, `P(A = a \| Qbar(a, W), S = s)`. Theorem 1's projection step needs `1{S = s}` to be measurable in the design. This mirrors the DR-TMLE reduced regressions that are fitted inside each stratum (`dr-tmle/supported-estimands.md:163`) |
| contract, part (b): missing outcomes | the step is the composite-indicator reduction `C_a = 1{A = a, Delta = 1}`, with `Qbar = E[Y \| A = a, Delta = 1, W]`. The adaptive target is `P(C_a = 1 \| Qbar(a, W))`, and the curve is `C_a / P(C_a = 1 \| ...) (Y - Qbar) + Qbar - psi`. The data `(W, C_a, C_a Y)` then have the structure of Theorem 1. The Appendix C sentence (p. 24) is about general CAR strategies, not about this reduction |
| work | the per-stratum design in both builders; stratum-by-fold trainability refusals; the composite design, with its effect on `pi_a`, `ey_obs`, `missingness_tilt` and the missingness diagnostics. The row decides the cross-fitted `delta=` refusal of `oat`, which comes from the stacked missing-outcome CV contract |
| acceptance | an exact-subset test (the `test_stratified_drtmle_exact.py` pattern); a composite-design witness, and a mutation that drops `Delta` from the indicator; a registered study with stratum-specific and missing-outcome cells |

`natural-extension-verdicts.md` gets a new row (m):

- name: "per-arm outcome-adaptive C-TMLE with baseline strata and missing outcomes";
- refusal: `generated_design_plugin`;
- base: Theorem 1;
- steps: a finite partition and an indicator reduction;
- objection search: "Appendix C, p. 24, is about general CAR strategies, and it does not record this
  reduction as open";
- verdict: "qualifies for implementation";
- owner: X29.

If F1, X12, X13 or X15 adds verdict rows first, the implementer uses the next free letter.

### 2.8 Deletions and the fast-test blast radius

There is no alias. `strategy="oat"` occurs 22 times in `tests/unit` and `tests/e2e` (finding 11).
Step 4 takes each file below and decides whether it pins `"shared"` or moves to a per-arm assertion.

- `test_ctmle.py`, `test_ctmle_logistic_plugin.py`, `test_fold_policy_rules.py`, `test_inference.py`.
- `test_influence_gateaux_multi_collaborative.py`. Its line 227 asserts IC = EIF on an injective
  shared design, so it pins `"shared"`. The per-arm IF test is 3.1 #13.
- `test_multi_arm_collaborative.py`, `test_natural_course_boundary.py`,
  `test_outcome_adaptive_status.py`, `test_post_fit_assessment_battery.py`,
  `test_selector_path_inference_reach.py`.
- The three `test_simulated_confounding*` files, `test_summary_and_message_accuracy.py`,
  `_capability_sweep_support.py`, `_confounding_support.py`, and `tests/e2e/test_ctmle.py`.

A custom K-class learner in those tests must accept a binary target with `classes=(0, 1)`. If it
cannot, the test pins `"shared"`.

The four study modules pass `oat_design="shared"`: `canonical_ctmle_oat.py`, `ctmle_oat_properties.py`,
`canonical_multi_arm_ctmle_oat.py` and `multi_arm_ctmle_oat_properties.py`. Python module hashes are
not gated, and 3.6 proves that the edit is result-neutral.

---

## 3. Evidence

### 3.1 Fast-tier tests (new `tests/unit/test_outcome_adaptive_per_arm.py`, xdist group `outcome_adaptive_per_arm`)

1. **Design witness (exact law).** A discrete law with `W` in {0,1,2,3}. `Qbar(1, .)` is injective,
   `Qbar(0, 0) = Qbar(0, 1)`, and `g_0(0) != g_0(1)`. The learner is `_SaturatedCategorical`, moved to
   a shared support module.
   - The per-arm column 0 equals the pooled `P(A=0 | W in {0,1})` on those rows, to 1e-12.
   - The shared column 0 equals the separated values.
   - The two arrays differ by more than 0.05.
2. **Point witness.** On the same law with a constant-shifted outcome learner,
   `|psi_per_arm - psi_shared| > 1e-3`. At the exact `Qbar`, both equal the truth to 1e-12.
3. **Longhand Theorem 1.** On `make_binary_outcome(n=500)` and `make_multi_arm(n=600)`, use the
   finding-3 treatment learner (3.4) and an unpenalized GLM outcome. A numpy/scipy longhand of steps
   1-7 (pp. 8-9) per arm, plus the curve, gives `psi`, `std_error` and `ci`. They agree with the fit
   to 1e-8. This test carries part (a).
4. **K columns = K scalar fluctuations.**
   - Iterative logistic and linear fluctuations: per arm, the fit's `epsilon_a` and `Q*(a, .)` equal a
     scalar `solve_fluctuation` call on that arm's column alone, to 1e-9.
   - `targeting="one_step"`: each arm's mean score is below the solver tolerance.
   - The `ey1`-only fit equals the full fit bitwise. This is a plumbing check, not evidence for part (a).
5. **Score per arm.** `|mean(H_a (Y - Q*))| < 1e-8` for each arm. The witness asserts that the initial
   per-arm scores differ in sign.
6. **Joint covariance.**
   - The `ate` standard error equals `sqrt(var(D_1 - D_0, ddof=1)/n)` to 1e-12.
   - Witness: `|cov(D_1, D_0)| > 1e-3 * sqrt(var D_1 var D_0)`.
   - The three-arm case checks `rr` on the log scale, and the band's critical value from the stacked
     correlation.
7. **Fold-local nesting.** Change every validation-fold outcome. Each row's own per-arm `g_a` and
   initial `Qbar` stay the same. This is the existing F19 test, parametrized over both designs.
8. **Status.** The RM20 cases of `test_outcome_adaptive_status.py`, parametrized over designs:
   - the shared design withholds (the roadmap acceptance item);
   - per-arm binary, three-arm, `ey1`-only, cross-fitted, fixed weights, and `repeats=3,
     simultaneous=False` report `ci`, `pvalue`, `std_error`, the band (with `repeats=1`), the E-value
     with CI, `variable_importance`, and the `summary()` columns;
   - per-arm with `repeats=3` and the default band raises the `refuse_after_repeats` message;
   - per-arm with estimated weights takes `estimated_weight_plugin`;
   - per-arm with `delta=` or `strata=` withholds with the exact 2.6 reason, before any learner fits
     (`never_fit_learners`);
   - with `OAT_PER_ARM_INFERENTIAL` monkeypatched to `False`, every admitted case withholds.
9. **Save and load.** Both designs keep their status and their `oat_design`.
10. **API.** `oat_design="shared"` with `strategy="greedy"` raises. A selector fit stores `None`, and an
    `oat` fit stores `"per_arm"`.
11. **Bootstrap framing.** A per-arm fit with `n_bootstrap=20` reports `bootstrap_sd` and the range,
    and no `bootstrap_ci_*`.
12. **Capability rows.** Per RM23 (`tests/unit/test_capability_row_predicates.py` and the 30-kind
    sweep), inference is available for an admitted per-arm request. For the other requests it is
    unavailable, with the reason.
13. **The crux on an exact law** (finding 10.1). On the #1 tie law, with an oracle `Qbar` and the
    saturated design learner, the reported per-arm curve equals `D(Q_0, G_0(. | Q_0))` row by row, to
    1e-12. Witness: on the tied rows it differs from the EIF by more than 1e-3.
14. **Fixed weights = duplication.** Integer weights in {1, 2, 3} give the same `psi` as duplicated
    rows, to solver tolerance (unpenalized GLMs, in sample).
15. **No "efficient" wording.** The status and summary strings that an admitted `oat` fit reaches do
    not contain "efficien" (finding 1.3).

### 3.2 Mutation controls (in-test monkeypatch; no source mutation; one probe process at a time)

| mutation | must fail |
| --- | --- |
| feed arm `j+1`'s column to arm `j`'s design | #1, #3 |
| use a block-diagonal stacked covariance | #6 |
| use one shared coefficient for all arms | #4, #5 |
| set `simplex=True` on the K=2 per-arm propensity | #1, #3 |
| fit `g` on the targeted `Q*` | #3 |
| use stitched global out-of-fold `Qbar` for the cross-fitted design | #7 |
| report the EIF curve (true `g`) for the per-arm fit | #13 |
| make the status hook return `influence_curve` for shared, or `generated_design_plugin` for admitted per-arm | #8 |
| make `per_arm_design_admits` ignore `strata` (then `delta`, then the flag) | #8 |
| drop the weights from the per-arm design fit | #14 |

### 3.3 Comparator pairing: `drtmle` 1.1.2 by binary recode (finding 4)

- **Container and runner.** The study reuses `tests/canonical/drtmle/Dockerfile` (pinned). The new
  runner is `tests/canonical/drtmle_oat_per_arm/run_drtmle_oat_per_arm.R`. Its hash is gated, so it is
  listed in the modules.
- **Why the single-level call fails.** With `a_0 = a`, `estimate_g` enters the multi-level branch.
  There, the `glm_g` sub-branch sets `colnames(thisDat) <- c("A", colnames(W))` (line 351) with the
  wrong length. `gn` also gets two entries against one `Qn`.
- **The call**, per replicate and per arm `a`:

  ```r
  drtmle(W, A = as.numeric(A == a), Y, a_0 = c(1, 0), adapt_g = TRUE,
         Qn = list(Qbar(a, W), Qbar(a, W)),
         glm_g = "qlogis(pmin(pmax(Q1W, 1e-6), 1 - 1e-6)) + I(qlogis(...)^2) + I(qlogis(...)^3)",
         cvFolds = 1, guard = NULL, targeted_se = TRUE, tolg = 0.01, returnNuisance = TRUE)
  ```

  Read `tmle$est[1]` and `tmle$cov[1, 1]`.
- **What the call does.** It enters the two-level branch (lines 316-329), whose design uses the
  `Q1W`/`Q0W` names. Level 1 is exactly `P(A = a | Qbar(a, W))`. `Qn` comes from the in-sample
  `cleverly` fit, so the outcome regression is pinned.
- **Bound alignment.** `drtmle`'s `tolg` truncates below only (lines 593-596), while `cleverly` clips
  at `G_BOUNDS = (0.01, 0.99)`. Each paired replicate records how many rows sit at either `cleverly` bound. The
  laws keep the projection inside the bounds (3.4), so the expected count is 0. A replicate with a
  nonzero count is reported, not dropped.
- **Penalty alignment.** The Python learner is unpenalized, `LogisticRegression(C=np.inf)`, to match
  `glm`. sklearn 1.8 deprecates `penalty=None`.
- **Smoke** (1 replicate per law). It asserts that:
  - `length(tmle$est) == 2`, and entry 1 is arm `a`;
  - `gn[[1]]` agrees with the `cleverly` column to 1e-6;
  - the points and SEs agree to 1e-6.

  If the smoke still fails after these alignments, record the reason in `X17-progress.md` before the
  declaration commit. Then drop the R pairing and keep #3 as the construction check.
- **Contrasts.** R gives the arm points and SEs, and the contrast points are paired. Test #6 checks
  the contrast SEs.

### 3.4 Registered study `ctmle-oat-per-arm` (gated, with a revert flag)

**Active laws** (finding 2) live in a new module, `tests/studies/oat_per_arm_laws.py`. They are the
laws of `_x17_law_design.py`.

- `W = (W1, W2, W3)` is iid N(0,1).
- `W3` enters only the treatment law, so it is an instrument.
- Each arm's outcome index is a different combination of `(W1, W2)` (an `A x W` interaction on the
  logit scale).
- The outcome is binary: `Y ~ Bernoulli(Qbar_0(A, W))`.

| law | `logit Qbar_0(a, W)` | treatment scores (softmax, arm 0 = 0) |
| --- | --- | --- |
| `binary_active` | a=0: `-0.3 + 0.8 W1 - 0.8 W2`; a=1: `0.3 + 0.8 W1 + 0.8 W2` | a=1: `0.5 W1 + 1.6 W3` |
| `three_arm_active` | a=0: `-0.4 + 0.7 W1 + 0.7 W2`; a=1: `0.7 W1 - 0.7 W2`; a=2: `0.4 - 0.8 W1 + 0.5 W2` | a=1: `0.9 W1 + 1.0 W3`; a=2: `-0.3 W1 - 1.0 W3` |

A first three-arm candidate (arm 2 index `0.4 - 0.9 W1`, scores `±(0.4 W1 + 1.4 W3)`) was rejected
before any fit. Its arm-2 index reads `W1` only, so the per-arm and shared limits coincide for arm 2
(gap 0). Its arm-0 gap was 0.005 (`_x17_law_design_v1.log`).

Law-level numbers (`_x17_law_design.log`): 10^6 Monte Carlo, projections by 40-node Gauss-Hermite,
no estimator fit.

| quantity | `binary_active` | `three_arm_active` |
| --- | --- | --- |
| arm means `psi_a` | 0.4406, 0.5593 | 0.4178, 0.4999, 0.5834 |
| efficiency ratio `Var D(Q_0, G_0(. \| Q_0)) / Var EIF`, arm means | 0.428, 0.428 | 0.792, 0.178, 0.178 |
| efficiency ratio, `ate` against arm 0 | 0.428 | 0.323 (arm 1), 0.322 (arm 2) |
| asymptotic SE of `ate` at n=1,000 | 0.0300 | 0.0386, 0.0391 |
| `L2` gap, per-arm limit against shared limit, per arm (target >= 0.02) | 0.059, 0.059 | 0.037, 0.114, 0.059 |
| projection range per arm | [0.213, 0.750], [0.239, 0.757] | [0.064, 0.308], [0.047, 0.906], [0.0255, 0.708] |
| share of rows with the projection outside (0.025, 0.975) | 0, 0 | 0, 0, 0 |
| share of rows with the true `g_0` outside (0.025, 0.975) | 0.029 | 0.004, 0.072, 0.065 |
| `L2` distance, learner limit to projection (threshold 0.01) | 0.00000, 0.00002 | 0.00016, 0.00004, 0.00005 |

The efficiency ratio is at most 0.8 in every cell (`ey0` of the three-arm law is 0.792, the closest).
The arm-2 projection reaches 0.0255, close to 0.025. The study therefore declares
`G_BOUNDS = (0.01, 0.99)`, so that no bound binds on the projection, and `tolg = 0.01` on the R side.
The true `g_0` leaves the bounds on 3-7 % of rows. That is deliberate: the instrument makes the EIF
variance large, and only the ordinary `TMLE` comparison of `root_n_and_efficiency` reads `g_0`.

The three conditions of finding 2 hold:

- (a) each arm has its own index;
- (b) `g_0` reads `W3`, which no `Qbar_0(a, .)` reads;
- (c) the projection range is inside the declared `G_BOUNDS = (0.01, 0.99)`.

Every cell of the study is on these laws, including the `drtmle` pairing, so every cell carries the
X17-specific claim. The study does not use the canonical OAT laws, because they are degenerate for X17.
Their outcome and propensity indices have cosine 0.998, and they are additive in the arm, so both
designs have one limit.

**Treatment learner** (finding 3), the same in Python and R:

```python
Pipeline([
    FunctionTransformer(...),  # clip q to [1e-6, 1 - 1e-6], take logit, return (l, l**2, l**3)
    LogisticRegression(C=np.inf, max_iter=1000),
])
```

The table above gives its population-limit `L2` distance to the projection. The declared threshold is
0.01, set before any coverage is seen. If the distance is above it, the implementer adds a
natural-spline basis with 3 interior knots and recomputes the distance before declaration. The
outcome learner is an unpenalized logistic GLM on `(A one-hot, W, A x W)`, which is correctly
specified.

| item | declaration |
| --- | --- |
| record | name "outcome-adaptive per-arm C-TMLE"; slug `ctmle-oat-per-arm`; artifacts `tests/canonical/drtmle_oat_per_arm/`; document `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle.md`; `implementation="cleverly-ctmle-oat-per-arm"`; `reference="drtmle adapt_g per-arm binary recode"`; `Margins()`; `publication_policy="gated"`; runner `tests.studies.canonical_ctmle_oat_per_arm`; properties `tests.studies.ctmle_oat_per_arm_properties` |
| truth | the arm means come from 1-D Gauss-Hermite over each normal index. `ey_obs = E[sum_a g_0a Qbar_0a]` comes from Gauss-Hermite over `(W1, W2, W3)`. The contrasts follow from those. A unit test checks the truth against a 10^6 Monte Carlo, to 3 MC SEs |
| subject | `CTMLE(strategy="oat")` (the per-arm default) with the learners above, `G_BOUNDS = (0.01, 0.99)`, `q_bounds=(0, 1)`, `stratify_folds="none"` and `random_state=0` |
| primary (in sample, paired with `drtmle`) | `binary_active`, n=1,000, R=800: `ey0, ey1, ate, rr, or, par, paf`. `three_arm_active`, n=1,500, R=800: the three means, plus `ate`, `rr` and `or` with `reference=0` (the contrast arm). The truth is the law functional, and the equivalence reference is the per-arm `drtmle` (3.3). MC SD of coverage at 0.95 is 0.0077 |
| `interval_calibration` | cross-fitted (`n_folds=5`), both laws, n=2,000, R=1,000 each (MC SD 0.0069), with `shrunken_se_control` |
| `generated_design` (finding 10.2) | per law, `oracle_design` (`Qbar` pinned to the truth) against `estimated`, one seed per pair. It uses the verdict logic of `ctmle_oat_properties.summarize_properties` (each arm calibrated, the deficit reported) and `GENERATED_DESIGN_REPLICATES`. This pair is the empirical test of "no generated-design term" |
| `weighted` | `binary_active`, cross-fitted, `interval_calibration`, R=1,000, n=2,000. The declared known weight is `w(W) = 0.5 + 1{W1 > 0}`. The truth is under the weight-tilted law, computed the same way |
| `repeats` | `binary_active`, cross-fitted, `repeats=3`, `simultaneous=False`, R=800, n=2,000. It measures the coverage and SE ratio of the median estimate |
| `type_i_error` and `power` | the null cell uses a sharp-null twin of `binary_active`: the arm 1 index equals the arm 0 index, so `ate = 0`, and the treatment law is unchanged. The power cell uses `binary_active`. Both are cross-fitted, n=1,000, R=800 |
| `root_n_and_efficiency` | `binary_active`, cross-fitted, n in {500, 2,000, 8,000}, R=700. It reports the SE ratio to the ordinary `TMLE` on the same draws. The expected value is the law's efficiency ratio (table above). The ratio is reported, not gated |
| `robustness_contract` | `outcome_correct` (positive) and `outcome_wrong` (control: the main-terms GLM without `A x W`), R=1,000. The control must fail, because OAT has no treatment-only leg |
| `crossfit_overfitting` | `cross_fitted_oat` against `in_sample_control`, with the parent's trees and budget, on `binary_active`. Declared risk (finding 6): the tree's training-side design `Qbar_v(a, W_i) = Y_i` differs in law from the test side. That is Appendix D's own construction. A red positive cell follows the red-cell rule below |
| `simultaneous_coverage` | `three_arm_active`, cross-fitted: the default band over the three means and two `ate`s, and the `pointwise_joint_control`. R follows RM36's power rule (2,400, raised to 4,000 or 9,600) and is fixed in the declaration commit |
| reported quantity | `design_gap`: on the primary draws, `mean |psi_per_arm - psi_shared| / SE`, which costs 800 extra shared fits per law. It is quoted through `claims.py`. Its population counterpart is the law-level `L2` gap above |
| pass rules | the shared verdict functions `apply_shared_verdicts`, `robustness_verdicts`, `crossfit_overfitting_verdicts` and `finish`. Coverage uses the 99% Clopper-Pearson interval against the 0.90 floor. The SE ratio must lie in [0.8, 1.2]. Bias must lie within the `Margins()` equivalence margin. The pairing uses the paired equivalence margins of the parent `drtmle` study |
| seeds | a new `SEED`, fixed in the declaration commit and checked unused. Primary draws use `draw_replicate`. Property draws use `stream_seed(STUDY, "property_sample", family, cell, r)`. Controls reuse the draws of their positive cell. `declared_cells()` exposes every cell |
| failure rule | a replicate that raises is not redrawn. Before declaration, a failure-only probe runs 2,000 draws per cell. A cell with any failure is dropped and stated as a limit. In the run, a failed replicate makes its cell red, and the count is published |
| smoke | 20 replications per cell (disposable output), the R smoke of 3.3, and the time per fit. Probes stay at n <= 8k and < 4 GB while another study runs |
| budget | about 40,000 Python fits (cubic-logit GLMs, 0.05-0.3 s each, x5 when cross-fitted), so 2-4 CPU-hours. `drtmle` adds 800 x 2 + 800 x 3 calls at 0.2-0.5 s, under 1 CPU-hour. The declaration commit replaces these estimates with a measured table. The Python phase runs first, then the R phase. They never run at the same time. They use all cores, with nothing else heavy on the machine |
| **revert flag (declared now, finding 9)** | the flag is `OAT_PER_ARM_INFERENTIAL` (2.3). The listed positive coverage and calibration cells are: the primary coverage cells (each estimand, both laws), `interval_calibration/correctly_specified` (both laws), `generated_design/estimated` and `/oracle_design`, `weighted`, `repeats`, and `simultaneous_coverage/band`. If one of them is red and no defect is found, the post-run commit sets the flag to `False`. Every per-arm fit then takes `generated_design_plugin`, and the reason names the red cells (2.6). The study publishes under `reporting`, and the docs say that per-arm intervals are withheld and cite the cells. Other red cells (bias, power, robustness, overfitting, the simultaneous control) follow the red-cell rule below and do not trip the flag. This consequence is declared before the run, so it does not buy a pass. It stops an undercovering interval from being published as inference |
| red-cell rule | the policy is gated. If the first run is red, stop and look for a defect. If one is found, fix it and regenerate once, with a revision row in `tests/canonical/provenance-revisions.md`. If none is found, there is no re-run. Apply the revert flag if a listed cell is red, and publish under `publication_policy="reporting"`. The owner row is declared now: "finite-sample limits of the per-arm outcome-adaptive C-TMLE: the listed red cells of `ctmle-oat-per-arm`". The orchestrator assigns its ID then. Never move a margin, R, n, the law, the learners or the fold count after a result |

### 3.5 Doc evidence links

The study adds a new evidence page and a validation-grid row. It updates the `evidence.md` variants
row (lines 298-324), and `red-cells.md` if a cell is red.

### 3.6 Studies that must not move

Before any source edit, record locally (never committed) the estimates, curves and propensity arrays
of one replicate of each subject of `canonical-ctmle-oat`, `canonical-multi-arm-ctmle-oat` and their
property studies. Read CSVs with `float_precision="round_trip"`. After the edits, with
`oat_design="shared"` in the study modules, assert `np.array_equal`. Any difference is a defect, and the
implementer fixes it. The `full-refit-bootstrap` subject replays byte-identically through the 2.4 hook.

---

## 4. Ordered checklist

0. Wait for X15 to merge. Then `git merge origin/main`, which brings at least `58bdf635` plus X12,
   X13, X15 and F1. Run a baseline fast suite. Re-check that X29 and the next verdict letter are free.
1. Record the 3.6 baselines (local only).
2. Read the published article and Supplement A. Record the published locators for Theorem 1,
   Section 3/3.1, the Remark, Section 4.1, the Discussion passages, Appendix C, the Appendix D
   CV-CTMLE, the conditions, and R21-R24. Record these cross-reference mismatches of v1:
   - the main text says "Appendix G" for the conditions, which are in Appendix F (Supplement A also
     labels them F);
   - the Remark says "Appendix F" for the direct-ATE C-TMLE, which is Appendix D;
   - Appendix D says "condition (iv) of Appendix E", which is Appendix F;
   - Appendix F's discussion (p. 33) says "a CVTMLE routine described in Appendix F", which is
     Appendix D;
   - the placeholders "Appendix 17" (p. 3) and "Appendix XXX" (p. 12), by the extract's page markers.

   Write them in `X17-progress.md`.
3. Code: `oat_design`, the per-arm nuisances (2.1), `CTMLEOutcomeAdaptiveFit`, `per_arm_design_admits`,
   `OAT_PER_ARM_INFERENTIAL`, the status hook (2.3), the bootstrap hook (2.4) and the reason (2.6).
   Docstrings are numpydoc (`name : type`).
4. Go through the 2.8 test list file by file, and pin `"shared"` or move each test to per-arm. Pin the
   four study modules. Assert 3.6.
5. Write the 3.1 tests. Run the 3.2 mutations one at a time by monkeypatch. Make a hash-verified
   backup if any source file is touched.
6. Run the simplex audit (2.1) with the K=2 and K=3 smokes.
7. Write the study code:
   - `oat_per_arm_laws.py`, with the laws and truths of `_x17_law_design.py`;
   - `canonical_ctmle_oat_per_arm.py` and `ctmle_oat_per_arm_properties.py`;
   - the descriptions in `tests/studies/evidence/descriptions.py`;
   - the R runner, the registry record and the modules list.
8. Recompute the law numbers inside the repo module; they must match the log. Then run the learner
   distance, the R smoke, the 20-replicate smokes, the failure probe, the design power and the
   measured budget. Make the declaration commit with R, the seeds, the budget, the revert-flag cell
   list and the owner wording. Push `agent/beta-x17`.
9. Docs (STE):
   - `collaborative-tmle.md`: contract 1.3; the outcome-adaptive paragraphs at lines 264-303,
     rewritten for two designs; the variations row; the evidence table;
   - `inference.md`: the status table (line 90), and line 428, where "outcome-adaptive paths ... no
     band" is false for per-arm;
   - `scope-and-refusals.md`: lines 62, 178, 315 (the `logistic_plugin` refusal on `oat`) and 407;
   - `validation-methods.md`: lines 455-462 (the `describe()` text) and 1266-1388;
   - `natural-extension-verdicts.md`: (k) becomes "shipped", owned by the contract anchor, with the
     full conditions list in conditions row (k); new row (m) for X29, with its conditions row;
   - `references.md`: the Benkeser et al. entry (published locators, the Remark, the Section 4.1 and
     Discussion warnings, Appendix C read correctly, the `drtmle` binary-recode provenance), and the
     RM5 audit paragraph, narrowed;
   - `evidence.md` and `validation-grid.md` (a new row; the two OAT rows now say "for the shared
     design"), and `red-cells.md` as needed;
   - user-guide pages that mention `oat` (`methods-learners.md`, `data-design.md`, `estimands.md`);
   - the `ctmle.py` module docstring (lines 76-115 and 192) and `methods.py:763-767`;
   - the `omitted_variable.py:197` refusal text: check that it is still accurate.
10. Roadmap: delete the X17 grid row and section. Add X29 (2.7). Narrow F19 and its grid row. Fix every
    `#x17-...` link (`grep -rn "x17-outcome-adaptive" docs src tests`).
11. Run the study once, last: the Python phase, then the R phase. Apply the red-cell rule and the
    revert flag exactly as declared. Write the evidence page from the artifacts.
12. Checks:
    - `ruff format .`, `ruff check .` and `mypy`;
    - `pytest -q -n auto --dist loadgroup`;
    - `python -m tests.prose`, then `--update`, and judge each finding in `tests/prose-report.md`;
    - `nox -s docs`.

    Then merge `origin/main` again and check `gh pr view --json mergeable`. Literal pins use
    `rtol=1e-12`.

---

## 5. Risks and open questions

| # | item | decision |
| --- | --- | --- |
| Q1 | the default design | per-arm by default (orchestrator decision). `"shared"` gives ctmle3 parity |
| Q2 | weights, repeats, strata, missing outcomes | decided: weights and repeats are in X17 (steps e and f; cells `weighted` and `repeats`). Strata and missing outcomes go to X29 (2.7) |
| Q3 | missing outcomes | they qualify through the composite indicator, and X29 builds them. Appendix C does not object (finding 7) |
| R1 | the `drtmle` recode may still disagree at 1e-6 | the alignments of 3.3. The fallback is recorded before declaration |
| R2 | in-sample flexible learners violate (iv) | stated as a condition, as for in-sample TMLE. The overfitting control shows it |
| R3 | superefficiency, nonuniformity, and the source's own anti-conservative SEs (Section 4.1, Discussion) | the pointwise claim, the quotes in the contract, and the revert flag declared before the run |
| R4 | the learner limit is not the projection (condition iii) | the cubic-logit basis, the measured `L2` distance, the 0.01 threshold, and knots before declaration |
| R5 | consumers that assume `g_0 = 1 - g_1` | the 2.1 audit and mutation 4 |
| R6 | the published locators differ from the preprint | step 2 comes before any doc text |
| R7 | merge collisions with X12, X13, X15 and F1 | step 0, and a merge again before declaration and before the PR |
| R8 | the training-side design of the overfitting cell (finding 6) | declared. A red cell follows the rule. The cell is not in the revert-flag list, because its in-sample control is the point of the cell |

---

## Review disposition (`X17-plan-review.md`, rev 1 to rev 2)

| # | sev | disposition | where |
| --- | --- | --- | --- |
| 1 | confirm | adopted: (iii) made operational, positivity as the projection inside `g_bounds`, the IF and not the EIF, the R21-R24 mechanism, the measurability step, the "efficien" grep | 1.3; 3.1 #15 |
| 2 | HIGH | adopted: two active laws with arm-specific indices and an instrument. The numbers come from the law (`_x17_law_design.log`). Every cell is on them, including the pairing. The canonical laws are dropped | 3.4 |
| 3 | HIGH | adopted, with one change that the code proves: the unpenalized learner is `LogisticRegression(C=np.inf)`, because sklearn 1.8 deprecates `penalty=None` (a FutureWarning in the worktree venv). The cubic basis on `logit q`, the measured distance, the 0.01 threshold, knots before declaration | 3.4; 3.3 |
| 4 | HIGH | adopted: the binary recode call, the two-level branch, the `tolg` and penalty alignments, the smoke assertions | 3.3 |
| 5 | MEDIUM | adopted: "equal at convergence", the one-step caveat, the scalar-equality test, and the `ey1`-only test no longer cited as evidence | 1.2; 3.1 #4 |
| 6 | MEDIUM | adopted: the cross-fitted form is confirmed, and the overfitting risk is declared | 1.3 (d); 3.4; R8 |
| 7 | MEDIUM | adopted: missing outcomes qualify and go to X29. The Appendix C wording is removed | 2.5-2.7 |
| 8 | DECISION | adopted per the orchestrator: weights and repeats in X17 with cells; strata and missing outcomes in X29 | 1.3 (e, f); 2.7; 3.4 |
| 9 | MEDIUM | adopted per the orchestrator: the quotes, and `OAT_PER_ARM_INFERENTIAL` with its cell list declared before the run | 1.3; 2.3; 3.4 |
| 10 | MEDIUM | adopted: the exact-law IF test and the per-arm `generated_design` pair | 3.1 #13; 3.4 |
| 11 | LOW-MED | adopted: the full file list, taken file by file in step 4 | 2.8 |
| 12 | LOW | adopted. By the extract's page markers, "Appendix 17" is on p. 3 and "Appendix XXX" is on p. 12, not pp. 2 and 10. The implementer confirms on the PDF | step 2; step 9 |
| 13 | LOW | adopted: `reference=0` is named as the contrast arm, and the truth and the `drtmle` reference are stated. The K=3 `drtmle` chain wording is fixed | 3.4; 1.5 |
| 14 | LOW | adopted: "one seed for every arm" | 2.1 |
| 15 | LOW | adopted: F19 narrowed to the shared design and uniformity; the X29 row and verdict row (m) | 2.7 |

## Orchestrator decisions (2026-10-06)

- Q1: `per_arm` is the default, to limit refusals. Pin `oat_design="shared"` in the existing OAT study
  modules, and prove that no study result moves (3.6).
- Q2 (first round): do not open a new row by default. Include each standard step in X17 if the
  reviewer finds it cheap.
- Q2 (second round, binding): fixed weights and repeats are in X17. Strata and missing outcomes go to
  ONE new beta row right after X17, X29, with the short contract of 2.7.
- Finding 9: declare a revert flag before the run, `OAT_PER_ARM_INFERENTIAL` (2.3, 3.4).
- The study laws follow finding 2, with the efficiency ratio and the design gap computed beforehand
  (3.4). The treatment learner follows finding 3, with a probe. The `drtmle` call uses the finding-4
  recode.
- Implementation starts after X15 merges.

## Orchestrator decision (study red, 2026-10-08)

The per-arm intervals fail calibration everywhere: SE ratios of 0.76 to 0.92, flat in n. The
diagnosis (X17-red-diagnosis.md) traces this to the paper's condition (v), which fails for an
estimated design Qbar_n. The remainder is linear in Qbar_n - Qbar_0, the same structure as the X21
WP302 finding. The oracle-design control is calibrated, so the code is not at fault.

Decision: take the declared revert (b). `OAT_PER_ARM_INFERENTIAL = False`, so per-arm fits take
`generated_design_plugin`, with a reason that names condition (v) and the red cells. The per-arm
design and its point estimates stay, and the study publishes under `reporting` as declared. This
follows the user's X21 principle that an interval ships only where the cited theory holds.
- Widen F19, or open a post-beta row, for the per-arm generated-design term `c' IF_beta`. The
  diagnosis probe shows that the term restores calibration under a parametric Qbar; deriving it in
  general is new work.
- Mutation controls and witnesses that pinned the inferential per-arm status are rewritten to pin
  the withheld status. The revert flag's own control stays.
- X29, which depends on per-arm intervals, is re-scoped to point estimates and replanned.
