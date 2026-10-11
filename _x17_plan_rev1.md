# X17 plan: outcome-adaptive C-TMLE intervals from per-arm scalar designs (rev 1)

Row: main-roadmap priority 1.11, details `#x17-outcome-adaptive-c-tmle-intervals-from-per-arm-scalar-designs`
(`docs/roadmap.md` at `a076f407`, lines 389-430; F19 at lines 1180-1240; grid row line 75, F19 grid
row line 119). Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17`, branch
`agent/beta-x17`, at `a076f407`. Main is now `58bdf635` (PR #267). PR #267 touches
`tmle.py` (cluster preflight), `inference/influence.py` (reference-df wording, `_reported_pvalue`)
and `inference/results.py`. It does not touch `ctmle.py` or `_inference_status.py`. X12, X13, X15
and F1 are in flight. Start after X15 merges (checklist step 0).

Source text: `_x17_bcvdl.txt` in this folder (pdftotext of `_x18_bcvdl_preprint.pdf`,
arXiv:1901.05056v1). Probe script: `%TEMP%/x17_probe.py` (not committed).

---

## 1. Scope, contract, definition of done

### 1.1 What ships today

- `CTMLE(strategy="oat")` (`src/cleverly/estimators/ctmle.py`). `_outcome_adaptive_nuisances`
  (lines 1014-1069) fits ONE categorical treatment learner on the `n x K` design
  `[Qbar(a, W) for a in arms]`. `_cross_fit_outcome_adaptive` (lines 1071-1192) does the same per
  fold, with the fold-local nesting: the fold-`v` outcome model creates both sides of the design,
  and `g_v` is trained on `train_v` only. The shared TMLE pipeline then runs the `K`-column mean
  fluctuation (clever covariates `1{A=a}/g_a`, disjoint supports, one coefficient per arm).
- `CTMLE._inference_status` (lines 704-732) returns `"generated_design_plugin"` for every `oat`
  fit. `ci`, `pvalue`, `std_error` raise. `plugin_std_error`/`plugin_interval` stay.
- The probe (`x17_probe.py`, n=600) shows that `oat` accepts: in sample, cross-fitted, fixed
  `weights=`, `strata=`, `delta=` in sample only (cross-fitted `delta=` is refused by the
  stacked missing-outcome CV contract), `repeats=` with `simultaneous=False`. `id=` is refused
  (F22). `att`/`atc` are refused. The mean-group estimands are `ey, ey1, ey0, ate, rr, or, ey_obs,
  par, paf`.
- `Propensity(values, arms, simplex=False)` (`estimators/_nuisance.py:142-200`) already supports a
  mechanism that is not a distribution over the arms. `bounded()` clips column by column. The
  DR-TMLE composite (`composite.py:254`) uses it at every arm count, so the K=2 off-simplex path
  through targeting (`targeting.py:2941`), the curve (`tmle.py:4521`) and positivity
  (`positivity.py:864`) is exercised already.

### 1.2 What this row changes

Add the per-arm scalar design and make it the `oat` default. For arm `a`, fit the binary
regression of `1{A = a}` on the one column `Qbar(a, W)`. Column `a` of an off-simplex `Propensity`
holds `P(A = a | Qbar(a, W))`. The existing `K`-column mean fluctuation is then exactly `K` scalar
TMLE updates, because the clever covariates have disjoint supports: each row has one nonzero
column, so the joint score equations separate, and the joint MLE equals the per-arm MLEs. No new
targeting code is needed.

API (decision; Q1 in section 5): `CTMLE(..., oat_design: Literal["per_arm", "shared"] | None = None)`.
`None` resolves to `"per_arm"` under `strategy="oat"` in `__init__`, in the same way as `preorder`.
A selector strategy with a non-`None` value raises `ValueError("oat_design= only applies to
strategy='oat', not 'greedy'")`, which follows the `candidates=`/`ordering=` pattern. A reloaded fit
carries the resolved value. `"shared"` is the current ctmle3 construction, kept bit-identical.
`CollaborativeTMLEMethod` in `methods.py` passes the setting through.

### 1.3 Contract (for `docs/technical-reference/collaborative-tmle.md`, new subsection "The per-arm outcome-adaptive design")

| item | content |
| --- | --- |
| base result | Benkeser, Cai and van der Laan (2020), *Statistical Science* 35(3), Theorem 1. Preprint arXiv:1901.05056v1: Section 3 steps 1-7, printed pp. 8-9; Theorem 1, p. 9; Section 3.1 cross-validated variance, pp. 9-10; Remark, p. 10; Appendix D "Cross-validated CTMLE", p. 26; Appendix F "Details for Theorem 1", conditions (i)-(vi), pp. 28-29, proof pp. 29-33, discussion pp. 33-34. The implementer takes the published article and Supplement A locators and cites them first (memory: preprint and published locators differ). If Supplement A cannot be read, the contract cites the preprint v1 and says so |
| step (a): one treatment-specific mean | Theorem 1 directly. The design is the arm's own prediction. The propensity is fitted on the initial `Qbar_n`, not on the targeted one, as condition (vi) requires |
| step (b): every arm | an indicator reduction to `1{A = a}` for each arm. The Remark on p. 10 states the ATE route itself: "repeating the entire procedure but switching the labeling of the treatment". Then a fixed-dimension stack of the `K` curves on the same rows (Cramér-Wold), with the joint covariance from the stacked curves |
| step (c): contrasts | linearity for `ate` and `par`; the delta method for `rr`, `or` and `paf` (log scale, as shipped). `ey_obs` has curve `Y - E[Y]` and needs no design. A simultaneous band is the stacked vector's multiplier band (fixed dimension) |
| step (d): cross-fitted | Appendix D, p. 26: fold-trained `Qbar_{n,v}` and `G_{n,v}(. | Qbar_{n,v})`, one coefficient "found by pooling over the validation samples", sample splitting in place of the Donsker part of condition (iv). The shipped fit pools one coefficient per arm over the stacked validation rows. Verdict (k) of the natural-extension verdicts records this |
| one divergence from Appendix D | the plug-in is the stacked whole-sample mean `sum_v (n_v/n) P_{n,v} Qbar*`, not `(1/V) sum_v P_{n,v} Qbar*`. `random_partition` deals near-equal folds (`abs(n_v - n/V) <= 1`), so the difference is bounded by `V/n` times the outcome range, which is `o(n^{-1/2})`. A stratified split adds at most `K` rows per fold. The F19 section already states this; it moves into the contract |
| variance | in sample: the empirical variance of `D(Qbar*_n, G_n(. | Qbar_n))`, which is consistent under condition (iv). Cross-fitted: the stacked out-of-fold curve, as for the ordinary cross-fitted TMLE. Section 3.1's fold-centred variance is not added (the package refuses `cv_evaluation=True` for `CTMLE`) |
| inherited conditions | (i) the curve equation solved to `o_p(n^{-1/2})`; (ii) `Qbar_n` and `Qbar*_n` converge at `o_p(n^{-1/4})` in `L2(P0)`; (iii) `G_n(. | Qbar_n)` converges to `G_0(. | Qbar_n)` at `o_p(n^{-1/4})`; (iv) `L2` convergence of the curve, with the Donsker condition in sample and no Donsker condition cross-fitted; (v) `G_0(. | Qbar_n, Qbar_0)` differentiable in `Qbar_0` with a bounded derivative; (vi) the second-order term from fitting `G` on the initial `Qbar_n`. Add: positivity of the reduced mechanism `P(A = a | Qbar_0(a, W)) > delta`; iid rows; a consistent outcome regression. Unlike TMLE, a correct `g` alone does not give consistency |
| what the limit is | a pointwise limit at a fixed law. The estimator is superefficient by design (Theorem 1, p. 9: "super efficient"), so the interval is not claimed locally uniform. The contract says so in one sentence |
| admitted configurations (status `influence_curve`) | `strategy="oat"`, `oat_design="per_arm"`, complete outcomes (no `delta=`), no `weights=`, no `strata=`, `repeats=1`; in sample and cross-fitted; `K >= 2`; `ey`, `ey1`, `ey0`, `ate`, `rr`, `or`, `ey_obs`, `par`, `paf`; pointwise intervals, p-values, the default simultaneous band, the X20 derived contrasts, the E-value with CI, `variable_importance` |
| still `generated_design_plugin` | every `oat_design="shared"` fit (F19 keeps it); a per-arm fit with `delta=`, `weights=`, `strata=` or `repeats > 1` (section 2.6) |
| bootstrap | `n_bootstrap=` on every `oat` fit keeps the diagnostic framing (`bootstrap sd`, `percentile range`). Theorem 1 does not cover the bootstrap of a superefficient estimator, and no cell measures it |
| key | `per_arm_design_admits(estimator, data)` in `ctmle.py` reads the declaration and the prepared data only (strategy, `oat_design`, `data.has_missing`/`delta`, `data.is_weighted`, `data.strata`, `repeats`). It never reads a fitted array. This is the same rule as `declares_full_adjustment_only` |

### 1.4 Definition of done

- `oat_design` ships. The per-arm design is the default. `"shared"` arrays are bit-identical to
  `a076f407` for the canonical subjects (section 3.5).
- The admitted fits take `influence_curve`. Every other `oat` fit takes `generated_design_plugin`
  with the rewritten reason (section 2.6). Status tests cover both designs.
- Fast-tier tests, nonzero witnesses and mutation controls of section 3 pass.
- The registered study `ctmle-oat-per-arm` (section 3.4) runs once, last. Its verdicts are
  published under the declared policy.
- Docs: the contract, the verdict (k) marked shipped, the references entry, inference/scope tables,
  the evidence page, the validation-grid row, `evidence.md`, the module docstrings. The prose ledger
  is judged. X17 leaves `docs/roadmap.md`. F19 is narrowed. Cross-references are updated.
- `ruff format`, `ruff check`, `mypy`, the fast suite, `python -m tests.prose`, and `nox -s docs` pass.
  CI is green, and `gh pr view --json mergeable` reads MERGEABLE.

### 1.5 Parity table

| comparator (pinned) | construction | what it reports | `cleverly` after X17 |
| --- | --- | --- | --- |
| `ctmle3` 0.1.0 `LF_oat` + `tmle_oat_TSM_all` (`a4ea77b`) | shared design, in sample, `K` TSM fluctuations | points; a Wald CI from the curve | `oat_design="shared"`: the same points (studies `canonical-ctmle-oat`, `canonical-multi-arm-ctmle-oat`, unchanged). `ci` is withheld (F19). `plugin_interval` equals the ctmle3 interval (existing 5/5 and 9/9 equivalence) |
| `drtmle` 1.1.2 `adapt_g=TRUE`, `a_0` = every level (`538a3a2`) | shared design (`R/estimate.R` 70-92) | `tmle` est and cov | as the row above. No registered pairing |
| `drtmle` 1.1.2 `adapt_g=TRUE`, `a_0 = a` (one level), `cvFolds=1` | the per-arm scalar design: `I(A = a_0[1]) ~ QaW` (`R/estimate.R` line 182 branch), with the scalar logistic fluctuation `H1 = 1{A=a}/g` (`R/fluctuate.R` `fluctuateQ1`) | `tmle$est`, `tmle$cov` for arm `a` | `oat_design="per_arm"`, `cross_fit=False`: a new paired comparison in the registered study (points, SE, coverage), one `drtmle` call per arm |
| `drtmle` with `cvFolds > 1` and `adapt_g` | `g` is fitted on stitched out-of-fold `Qn` (`allW <- Reduce(cbind, Qn)`). This is not the fold-local nesting | — | no parity claim. The cross-fitted fit follows Appendix D. The implementer confirms the reading before the evidence page states it |
| `ctmle` 0.1.2 | no outcome-adaptive path | — | — |

---

## 2. Design

### 2.1 Nuisance code (`ctmle.py`)

- `_outcome_adaptive_nuisances`: branch on `self.oat_design`. Per arm `j`, in sample: call
  `cross_fit_predictions(learner, design[:, [j]], (data.treatment == arm).astype(float), data.weights,
  base.folds, task="classification", classes=(0.0, 1.0), clip=(0,1), ...)`, then take the class-1
  column. Stack the columns into `Propensity(values, arms, simplex=False)`. Resolve one learner
  per arm with the same seed rule (`_resolve_learner(..., seed=seed)`). A stochastic learner then
  draws independently per arm, and the draws are deterministic given the seed.
- `_cross_fit_outcome_adaptive.run_fold`: after building `generated` from the fold's own outcome
  model, fit `K` binary models on `train` rows, `generated[:, [j]]` against `1{A = arm_j}`. Predict on
  `generated[test, [j]]`. The nesting is unchanged: one outcome model per fold creates both sides
  of every arm's design.
- `CTMLEOutcomeAdaptiveFit`: add `design: Literal["per_arm", "shared"]`. Under `per_arm`,
  `treatment_features` stays `("Qbar[a]", ...)` (one per arm, each used alone), and
  `treatment_risk` becomes the sum over arms of the weighted binary deviance
  `-sum w [1{A=a} log g_a + (1-1{A=a}) log(1-g_a)]`. Add a per-arm mapping `treatment_risk_by_arm`.
  `describe()` names the design: "used one Qbar feature per arm in K binary mechanisms" or
  "used K Qbar features in one categorical mechanism". `summary()` prints the design.
- Diagnostics: `nuisance_diagnostics["propensity"]` becomes a list of per-arm learner diagnostics.
  The implementer audits every consumer of `nuisance.propensity.values` for a simplex assumption
  (`grep -rn "propensity.values\|\.arm(" src/cleverly`). Calibration/discrimination,
  `positivity_report`, `truncation_curve`, `missingness_tilt`, the assessment battery and the
  simulated-confounding surface (`_simulated_confounding_incremental.py:108` already branches on
  `simplex`) each get a per-arm K=2 and K=3 smoke test.

### 2.2 The curve per arm, the joint covariance, contrasts and bands

Nothing new is computed. The shipped curve for arm `a` is
`D_a = 1{A=a}/g_a(W) (Y - Qbar*(a,W)) + Qbar*(a,W) - psi_a`, with `g_a` the bounded column `a`.
`g_a` is now `P(A=a | Qbar_n(a,W))`. The stacked `n x K` curve matrix feeds the shipped covariance,
delta-method contrasts, `ey_obs`/`par`/`paf` stacking, and the multiplier band. The tests in section 3
pin that the cross-covariance blocks enter (`cov(D_1, D_0) != 0` on the witness law).

### 2.3 Status (`_inference_status`)

```
if declares_full_adjustment_only(...): return super()._inference_status(data)
if is_selector_strategy(self.strategy): return "working_mechanism_plugin"
if per_arm_design_admits(self, data): return super()._inference_status(data)   # "influence_curve"; clusters are refused before this
return "generated_design_plugin"
```

`variable_importance` asks the same hook before its first fit, so an admitted per-arm fit now runs
it. A refused fit refuses as today.

### 2.4 Bootstrap licence

Add a hook `TMLE._bootstrap_inferential(self, data) -> bool` that returns `POINT_BOOTSTRAP_INFERENTIAL`
(`tmle.py:453`, used at line 1557). `CTMLE` overrides it to return `False` when
`strategy == "oat"`. A test pins that a per-arm fit with `n_bootstrap=20` reports `bootstrap_sd` and
the range columns, and no `bootstrap_ci_*`.

### 2.5 Which `oat` fits become inferential

| fit | before | after |
| --- | --- | --- |
| `CTMLE(strategy="oat")` default, complete, unweighted, no strata, `repeats=1`, in sample or cross-fitted, any `K` | `generated_design_plugin` | `influence_curve` |
| the same fit with `ey1`-only (part a) | `generated_design_plugin` | `influence_curve`. Its `ey1` equals the `ey1` of the full fit to 1e-12 (disjoint supports) |
| `oat_design="shared"`, any configuration | `generated_design_plugin` | unchanged |
| per-arm with `delta=` (in sample) | `generated_design_plugin` | unchanged. Appendix C, p. 24: "We leave to future work the identification of general strategies for selecting adaptive censoring mechanism target parameters". This is a recorded open item, so the composite-indicator step does not qualify |
| per-arm with `weights=`, `strata=`, or `repeats > 1` | `generated_design_plugin` | unchanged in X17 (Q2) |

### 2.6 Remaining non-inferential outputs: the rewritten reason

`NON_INFERENTIAL["generated_design_plugin"].reason` (`_inference_status.py:197-210`) becomes
(STE, RM37 style; the implementer runs the prose check on the doc copies):

> "This outcome-adaptive collaborative fit, strategy='oat', reports no confidence interval, no
> p-value and no standard error. Benkeser, Cai and van der Laan (2020), Theorem 1, covers the
> per-arm design, oat_design='per_arm', on complete, unweighted and unstratified data with one
> split. The shared design, oat_design='shared', fits one treatment mechanism on the outcome
> predictions of every arm, and no result covers it. Missing outcomes, weights, baseline strata
> and repeated splits are outside the theorem for both designs. The point estimate stands. The
> plug-in standard error of the ordinary curve remains as a diagnostic under plugin_std_error and
> plugin_interval. For an interval, fit oat_design='per_arm' without these settings, or fit TMLE.
> F19 in docs/roadmap.md reopens the rest."

`assessment_note`, `summary_label` and `diagnostic_noun` are unchanged. `bootstrap_note` is
unchanged. `ctmle.py`'s docstrings, `methods.py:763-767`, and `CTMLE` class docstring say the same.

### 2.7 F19 narrowing (roadmap edit)

F19 keeps: (1) the shared multinomial design (Appendix D's vector construction, the joint
fluctuation and the shared-mechanism covariance); (2) the uniformity question for both designs,
stated as "the per-arm interval is pointwise"; (3) transport: missing outcomes (Appendix C records
it as future work), and weights, strata and repeats. Its "X17 builds..." sentence becomes "The
per-arm design ships with the `influence_curve` status. [Collaborative TMLE](...) states its
contract." The F19 grid row (line 119) changes "Every `strategy="oat"` fit refuses" to "Every
`oat_design="shared"` fit, and every per-arm fit with missing outcomes, weights, strata or repeats,
refuses". The two red F19 cells (`generated_design/estimated`, `generated_design/oracle_design` in
the multi-arm study) stay with F19. They measure the shared design.

### 2.8 Deletions (alpha, no compatibility)

There is no alias for the old behavior. Tests that assert the shared design under bare
`strategy="oat"` (`test_multi_arm_collaborative.py:429-506`, `test_ctmle.py:1292-1317`,
`test_outcome_adaptive_status.py`) either pass `oat_design="shared"` or move to the per-arm
assertions. The study modules `canonical_ctmle_oat.py`, `ctmle_oat_properties.py`,
`canonical_multi_arm_ctmle_oat.py` and `multi_arm_ctmle_oat_properties.py` pass
`oat_design="shared"` explicitly. Python module hashes are not gated, so this edit is result-neutral
and needs no provenance row. Section 3.5 proves that it is neutral.

---

## 3. Evidence

### 3.1 Fast-tier tests (new `tests/unit/test_outcome_adaptive_per_arm.py`, xdist group `outcome_adaptive_per_arm`)

1. **Design witness (exact law).** A discrete law (pattern of `tests/discrete_law_multi.py`): `W` in
   {0,1,2,3}. `Qbar(1, .)` is injective. `Qbar(0, 0) = Qbar(0, 1)`, and `g_0(0) != g_0(1)`. The
   learner is `_SaturatedCategorical` (move it from `test_multi_arm_collaborative.py` to
   `tests/conftest.py` or a support module). Assert: per-arm column 0 equals the pooled
   `P(A=0 | W in {0,1})` on those rows to 1e-12, and the shared design's column 0 equals the
   separated values. The two arrays differ by more than 0.05 (nonzero).
2. **Point witness.** On the same law, an outcome learner shifted by a constant gives
   `psi_per_arm != psi_shared` by more than 1e-3. At the exact `Qbar`, both equal the truth to
   1e-12 (the exact-law check is blind there, so the shifted case carries the witness).
3. **Longhand Theorem 1 (binary, in sample).** `make_binary_outcome(n=500)`, GLM learners
   (unpenalized `LogisticRegression(penalty=None)`), `g_bounds` inactive. A numpy/scipy longhand
   of steps 1-7 (p. 8-9) and the curve gives `psi`, `std_error` and `ci` per arm, and they agree with
   the fit to 1e-8. Three arms: `make_multi_arm(n=600)`, per-arm longhand, the same tolerance.
4. **Part (a) = part (b).** An `ey1`-only fit's `ey1` (`psi`, curve) equals the full fit's to 1e-12.
5. **Score per arm.** For each arm, `|mean(H_a (Y - Qbar*))| < 1e-8` after targeting, on a sample whose
   initial per-arm scores differ in sign (nonzero witness, asserted).
6. **Joint covariance.** The `ate` std error equals `sqrt(var(D_1 - D_0, ddof=1)/n)` from the stacked
   curve to 1e-12. Witness: `|cov(D_1, D_0)| > 1e-3 * sqrt(var D_1 var D_0)`. The three-arm case uses
   `rr` (log scale) and the simultaneous band's critical value from the stacked correlation.
7. **Fold-local nesting (cross-fitted, per arm).** Change every validation-fold outcome. Each
   row's own per-arm `g_a` and initial `Qbar` do not move (the existing F19 test, parametrized over
   both designs).
8. **Status.** Parametrize the RM20 cases of `test_outcome_adaptive_status.py` over designs. Shared:
   withholds (as today; this is the roadmap acceptance "a status test that the shared design still
   refuses"). Per-arm binary, three-arm, `ey1`-only, cross-fitted: `ci`, `pvalue`, `std_error`,
   the band, the E-value with CI, `variable_importance` and `summary()` columns all present. Per-arm
   with `delta=`, `weights=`, `strata=` and `repeats=3, simultaneous=False`: withholds with the
   exact rewritten reason. Each refusal is known before any learner is fitted
   (`never_fit_learners`).
9. **Save/load round trip.** Both designs keep their status and `oat_design` (`assert_round_trips`).
10. **API.** `oat_design="shared"` with `strategy="greedy"` raises the `ValueError` above. A default
    selector fit stores `None`. An `oat` fit stores `"per_arm"`.
11. **Bootstrap framing** (section 2.4).
12. **Capability rows.** `available_methods`/per-request capability rows (RM23,
    `tests/unit/test_capability_row_predicates.py`, the 30-kind sweep) report inference available
    for an admitted per-arm request and unavailable, with the reason, for the others.

### 3.2 Mutation controls (in-test monkeypatch only; no source mutation; one probe process at a time)

| mutation | test that must fail |
| --- | --- |
| feed arm `j+1`'s column to arm `j`'s design | 3.1 #1 (pooled value) and #3 (longhand) |
| block-diagonal stacked covariance (drop `cov(D_a, D_b)`) | 3.1 #6 |
| one shared coefficient for all arms | 3.1 #5 |
| `simplex=True` on the K=2 per-arm propensity | 3.1 #1/#3 (construction raises, or arm 0 becomes `1 - g_1`) |
| `g` fitted on the targeted `Qbar*` | 3.1 #3 (longhand uses the initial `Qbar_n`, condition vi) |
| stitched global out-of-fold `Qbar` for the cross-fitted design | 3.1 #7 |
| status hook returns `influence_curve` for `shared` / `generated_design_plugin` for admitted `per_arm` | 3.1 #8 |
| `per_arm_design_admits` ignores `weights` (and, in turn, `strata`, `delta`, `repeats`) | 3.1 #8 |

### 3.3 Comparator pairing (`drtmle` 1.1.2, per arm)

- Container: reuse `tests/canonical/drtmle/Dockerfile` (pinned image and commit). New runner
  `tests/canonical/drtmle_oat_per_arm/run_drtmle_oat_per_arm.R`. Its hash is gated, so list it in
  the study modules.
- Per replicate and per arm `a`, call `drtmle(W, A, Y, a_0 = a, adapt_g = TRUE, Qn = <cleverly's
  in-sample Qbar(a, W) list>, glm_g = "Q<a>W", stratify = FALSE, cvFolds = 1, tolg = <g lower bound>,
  guard = NULL, targeted_se = TRUE, returnNuisance = TRUE)`. Report `tmle$est`, `sqrt(tmle$cov)`, and
  the fitted `gn` if `returnNuisance` exposes it. Supplying `Qn` pins the outcome regression. The
  pairing then compares the adaptive mechanism, the fluctuation and the curve.
- Smoke before declaration (1 replicate per scenario): (i) the call runs for a single level with
  binary and three-level `A`; (ii) per-arm points agree to 1e-6 and SEs to 1e-6 relative (drtmle uses
  `cov/n` with `ddof=1`, as cleverly does); (iii) `gn` agrees row-wise to 1e-6. If (i) fails with
  user `Qn`, use `glm_Q` with the same formula on both sides. If that also fails, drop the R pairing.
  Then record the limitation and keep 3.1 #3 as the construction check (decision recorded in the
  progress file before declaration).
- Contrasts: the R side gives arm points only, because each call returns one arm's covariance. The
  paired comparison covers `ey_a` points and SEs and the contrast points. Contrast SEs are checked
  by 3.1 #6.

### 3.4 Registered study `ctmle-oat-per-arm` (gated)

| item | declaration |
| --- | --- |
| record | name "outcome-adaptive per-arm C-TMLE", slug `ctmle-oat-per-arm`, artifacts `tests/canonical/drtmle_oat_per_arm/`, document `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle.md`, `implementation="cleverly-ctmle-oat-per-arm"`, `reference="drtmle adapt_g per arm"`, `Margins()`, `publication_policy="gated"`, runner `tests.studies.canonical_ctmle_oat_per_arm`, properties `tests.studies.ctmle_oat_per_arm_properties` |
| laws | binary: the `canonical_ctmle_oat` law (three covariates, logistic outcome, GLM-correct). Three-arm: the `canonical_multi_arm_ctmle_oat` law. Both are imported, not edited. Property cells use the bounded twins of `bounded_cv_laws` with `q_bounds=(0, 1)` and `stratify_folds="none"`, as `ctmle_oat_properties.py` does. Before declaration, confirm that each law has `g_0` not measurable in `Qbar_0(a, .)`, so that superefficiency is active and the designs differ. Report the probe value of `mean |g_per_arm - g_shared|` |
| truth | the law functionals (`law.functional` / the existing `truth_*` columns), including `ey_obs`, `par`, `paf` for binary |
| subject | `CTMLE(strategy="oat")` (per-arm default), GLM learners as the parent studies, `G_BOUNDS = (0.025, 0.975)`, `random_state=0` |
| primary (paired, in sample) | binary n=1,000, R=800: `ey0, ey1, ate, rr, or, par, paf`. Three-arm n=1,500, R=800: three means plus `ate`/`rr`/`or` against the parent study's reference. MC SD of coverage at 0.95 is 0.0077 |
| property families | `interval_calibration` cross-fitted (`n_folds=5`) binary and three-arm, n=2,000, R=1,000 each (MC SD 0.0069), with `shrunken_se_control`. `type_i_error` binary sharp null `ate`, cross-fitted, n=1,000, R=800, and `power` alternative. `root_n_and_efficiency` binary cross-fitted n in {500, 2,000, 8,000}, R=700, with the reported quantity "SE ratio to ordinary TMLE" on the same draws (expected <= 1; reported, not gated). `robustness_contract` `outcome_correct` (positive) and `outcome_wrong` (control; it must fail, because OAT has no treatment-only leg), R=1,000. `crossfit_overfitting` `cross_fitted_oat` vs `in_sample_control` with the parent study's trees and budget. `simultaneous_coverage` three-arm cross-fitted: the default band over the three means and two `ate`s, and the `pointwise_joint_control`; R by RM36's power rule (2,400, raised to 4,000 or 9,600), fixed in the declaration commit |
| reported quantity | `design_gap`: on the primary draws, `mean |psi_per_arm - psi_shared| / SE` (800 extra shared fits per scenario), quoted through `claims.py`. A diagnostic only |
| pass rules | the shared verdict functions and constants (`apply_shared_verdicts`, `robustness_verdicts`, `crossfit_overfitting_verdicts`, `finish`). Coverage uses the 99% Clopper-Pearson interval against the 0.90 floor. The SE ratio is in [0.8, 1.2]. Bias uses the equivalence margin of `Margins()`. Paired equivalence vs `drtmle` uses the parent `drtmle` study margins |
| seeds | a new `SEED`, fixed in the declaration commit and checked unused. Primary: `draw_replicate(STUDY, ...)`. Properties: `stream_seed(STUDY, "property_sample", family, cell, r)`. Controls reuse their positive cell's draws as the parents do. `declared_cells()` exposes every cell |
| failure rule | a replicate that raises is not redrawn. Before declaration, a failure-only probe (2,000 draws per cell) measures the failure rate. A cell with any probe failure is dropped before declaration, and its gap becomes a page limit. In the full run, a failed replicate makes its cell red, and the count is published. There is no reseeding after a result |
| smoke | 20 replications per cell (disposable), the R smoke of 3.3, times per fit. Keep probes at n <= 8k and < 4 GB while another study runs |
| budget | estimate: about 30,000 Python fits (GLM OAT, 0.05-0.3 s each, cross-fitted x5) is 1-3 CPU-hours, plus `drtmle` 800 x 5 calls at about 0.2-0.5 s, under 1 CPU-hour. The declaration commit replaces this with a measured table (cells, R, n, fits, s/fit). Python phase then R phase, never concurrent, all cores, no other heavy run on the machine |
| red-cell policy (declared now) | gated. If the first full run has a red cell: stop and look for a defect. If a defect is found, fix it and regenerate once, with the revision declared in `tests/canonical/provenance-revisions.md`. If none is found, there is no re-run: publish that run under `publication_policy="reporting"`, with an owner row declared now as "finite-sample limits of the per-arm outcome-adaptive C-TMLE interval: the listed red cells of `ctmle-oat-per-arm`" (ID assigned by the orchestrator then). Never move a margin, R, n, the law, the learners or the fold count after a result |

### 3.5 Studies that must not move

Before any source edit, record locally (never committed) the estimates, curves and propensity
arrays of one replicate of the subjects of `canonical-ctmle-oat`, `canonical-multi-arm-ctmle-oat`
and their property studies (`float_precision="round_trip"` when reading CSVs). After the edits (with
`oat_design="shared"` in the study modules), assert `np.array_equal`. Any difference is a defect,
and it is fixed. Every other registered study does not import `ctmle.py` paths that change. The
ordinary-TMLE bootstrap hook (2.4) returns the same constant, and the `full-refit-bootstrap` subject
replays bit-identically.

---

## 4. Ordered checklist

0. Wait for X15 to merge. `git merge origin/main` into `agent/beta-x17` (main is at least `58bdf635`;
   X12, X13, X15 and F1 change `tmle.py`/`ctmle.py`/docs). Run the fast suite once as a baseline.
1. Record the baselines of 3.5 (local only).
2. Read the published article and Supplement A. Record the published locators for Theorem 1,
   Section 3/3.1, the Remark, Appendix C's future-work sentence, Appendix D's CV-CTMLE, and the
   conditions. Record every cross-reference mismatch: main text "Appendix G" for the conditions,
   which Supplement A labels F; the Remark's "Appendix F" for the direct-ATE C-TMLE, which is
   Appendix D in v1; and Appendix D's "condition (iv) of Appendix E", which is Appendix F in v1.
   Save the notes in `X17-progress.md`.
3. Code: `oat_design` (constructor, validation, `methods.py`), per-arm nuisances in sample and
   cross-fitted (2.1), `CTMLEOutcomeAdaptiveFit` fields, `per_arm_design_admits`, the status hook
   (2.3), the bootstrap hook (2.4), the rewritten reason (2.6), docstrings (numpydoc `name : type`).
4. Update the shared-design tests and study modules to `oat_design="shared"` (2.8). Assert 3.5.
5. Write the fast tests 3.1 and run the mutation controls 3.2, one at a time, with a hash-verified
   backup if any source file is touched. Prefer monkeypatch.
6. Simplex audit of every propensity consumer (2.1), with K=2/K=3 smokes.
7. Study code: `tests/studies/canonical_ctmle_oat_per_arm.py`, `ctmle_oat_per_arm_properties.py`,
   descriptions in `tests/studies/evidence/descriptions.py`, the R runner, the registry record, and
   the modules list (`test_study_provenance`).
8. Smokes (3.3, 3.4), the failure probe, design power, and the measured budget. Then the declaration
   commit (R, seeds, budget, red-cell owner wording). Push `agent/beta-x17` (the run guard needs
   HEAD = the pushed upstream).
9. Docs (STE): `collaborative-tmle.md` (contract 1.3, the "outcome-adaptive path" paragraphs at
   lines 264-303 rewritten for two designs, the variations table row, the evidence table);
   `inference.md` status table (line 90); `scope-and-refusals.md` (lines 62, 407);
   `natural-extension-verdicts.md` (k): verdict "shipped", owning row → the contract anchor, and
   the conditions row (k) with the full list; `references.md` (Benkeser et al. entry: published
   locators, Remark, Appendix C sentence, the `drtmle` single-level `adapt_g` provenance; the RM5
   audit paragraph "No source it read closes ... the cross-fitted multi-arm part of F19" →
   narrowed); `evidence.md` variants row; `validation-grid.md` new row and the two OAT rows'
   "the package publishes no interval" → "for the shared design"; `red-cells.md` if a red cell
   publishes; `docs/user-guide/methods-learners.md` (and other user-guide hits for `oat`);
   `ctmle.py` module docstring lines 76-115 and 192; `methods.py:763-767`.
10. Roadmap: delete the X17 grid row (line 75) and the X17 details section (389-430). Narrow F19 (2.7)
    and its grid row (119). Fix every `#x17-...` link (`grep -rn "x17-outcome-adaptive" docs src tests`):
    verdicts (k), F19, `references.md`. If Q2 is decided "new row", add it with the next unused ID
    after this section's text is agreed with the orchestrator.
11. Run the full study once, last (Python phase, then R phase). Write the evidence page from the
    artifacts. Apply the red-cell policy exactly.
12. Checks: `ruff format .` and `ruff check .` (whole tree, Markdown examples included), `mypy`,
    `pytest -q -n auto --dist loadgroup`, `python -m tests.prose`, then `--update`, and judge each
    finding in `tests/prose-report.md`; `nox -s docs` (`-W`). Merge `origin/main` again, check
    `gh pr view <n> --json mergeable`, and use a CI-safe tolerance (`rtol=1e-12`, not hex pins) on
    every literal pin.

---

## 5. Risks and open questions (with proposed decisions)

| # | question / risk | proposed decision |
| --- | --- | --- |
| Q1 | Default design. The roadmap says the shared design stays default "only if this item decides so". | Make `per_arm` the default. It has the theorem, and it limits refusals (the default `oat` fit reports an interval). `shared` stays one keyword away for `ctmle3` parity. Alternative: keep `shared` default. That changes no existing study code, but the default fit keeps refusing |
| Q2 | Weights, strata and repeats on the per-arm design. Fixed weights use the chain rule with a known weight. Strata use a finite partition, but that needs the design fitted inside each stratum: `P(A=a | Qbar(a,W), S=s)`, because Theorem 1's projection argument needs the indicator `1{S=s}` to be a function of the design. Repeats need the median aggregation. | Keep them `generated_design_plugin` in X17. Each needs code (the per-stratum design) or cells of its own. Propose a new main-roadmap row right after X17, "per-arm outcome-adaptive transports (weights, strata, repeats)", with readiness "natural extension". The orchestrator assigns the ID or folds it into X17 if the user prefers fewer refusals now |
| Q3 | Missing outcomes. | Stays refused, by the recorded objection of Appendix C p. 24 ("We leave to future work ..."). F19 keeps it |
| R1 | `drtmle` single-level `adapt_g` with a user `Qn` may not run, or may scale differently (`fluctuateQ1` scales by the observed range; binary `Y` makes it the identity). | Smoke first. The fallbacks are in 3.3. The binary-outcome laws make the scaling identical |
| R2 | In-sample per-arm fits with flexible learners violate condition (iv). | The same as ordinary in-sample TMLE: stated as a condition, not refused. The `crossfit_overfitting` in-sample control shows it |
| R3 | Superefficiency and nonuniform coverage near laws where `g_0` is nearly a function of `Qbar_0`. | State the pointwise claim. The study laws are fixed before the run. A red cell follows the declared policy |
| R4 | Off-simplex K=2 propensity in consumers that assume `g_0 = 1 - g_1`. | The audit in 2.1. DR-TMLE's composite already runs this path. Mutation 3.2 row 4 |
| R5 | Published locators differ from the preprint (memory). | Checklist step 2 is before any doc text |
| R6 | Merge collisions with X12/X13/X15/F1 in `tmle.py`, `_inference_status.py`, `scope-and-refusals.md`, `inference.md`, `roadmap.md`. | Step 0 merges after X15. Merge `origin/main` again before the study declaration and before the PR |
| R7 | An `ey1`-only per-arm fit still fits every arm's design (cost only). | Accept. Equality to the full fit is a test (3.1 #4). A later optimization may skip unrequested arms |

## Orchestrator decisions (2026-10-06)
- Q1: `per_arm` is the default (limit refusals); pin `oat_design="shared"` in the existing OAT study modules and prove no study result moves (section 3.5).
- Q2: do NOT open a new row by default. Weights (weighted estimating equation), strata (finite partition: design fitted inside each stratum) and repeats (fixed-dimension average) are standard steps; include each in X17 if the reviewer finds it cheap (code + study cells), and open a single follow-up beta row only for whatever is genuinely not cheap.
