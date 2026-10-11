# X30 plan review (rev 1): C-TMLE0, `strategy="derivative"`

Reviewer: plan reviewer, high effort. Inputs read first-hand: `X30-plan.md` (rev 1, with the
2026-10-07 orchestrator decisions), `AGENT-BRIEF.md`, `X16-plan.md` rev 2 (1.2.1, 5 Q1, review
disposition), `X16-plan-review.md` finding 19, `X17-plan.md` (status pattern),
`_x16_ctmle_src/ctmle_glmnet.R` lines 86-201 and `README.md` lines 220-235, rendered pages
`_x30_pages/classo_p8.png`, `classo_p24.png`, `jcv_p8.png`, `jcv_p9.png`, `jcv_p17.png`, the text
dumps `1706.10029.txt` (Table 3, Sections 6.4-6.5) and `1804.00102.txt` (Sections 5.2-5.4), and
the worktree at `d7727727`: `estimators/ctmle.py`, `estimators/tmle.py:669-699, 975-985`,
`estimators/targeting.py:417-466`, `fluctuation/iterative.py:705-770`,
`fluctuation/submodel.py:394-477`, `estimators/_nuisance.py:455-480`,
`sensitivity/omitted_variable.py:193-213, 339-351, 697-810, 1286-1395`, `_inference_status.py`,
`methods.py:565-595`, `tests/studies/evidence/registry.py` (Margins),
`tests/studies/evidence/property_verdicts.py` (calibration, union-model and necessity rules),
`tests/studies/canonical_ctmle_selector.py`, `canonical_ctmle_oat.py`, and the
`CALIBRATION_REPLICATES` constants of 11 sibling studies.

Verdict: **the ordinary TMLE status is justified** (finding 1). The plan is sound in its
algorithm transcription and its R parity design. It needs changes before implementation in the
study sizing (2), the revert diagnostic (3), the necessity family (4), the clustered law (5),
numerics and witness thresholds (6, 9), the mutation set (7, 8), one API gap (10) and the retarget
semantics (11).

---

## Findings

### 1. Status crux: the ordinary TMLE status holds. Tighten the written argument (Decision; Medium for the contract text)

Evidence, checked step by step.

- **The EIF equation is solved.** The `2K` columns contain the `K` columns `h_a`
  (`mean_submodel`, `submodel.py:463-477`). A logistic MLE with an offset solves every column's
  score equation. So `P_n h_a (Y - Q*) = 0` for each arm, and the plug-in mean makes
  `P_n D*(Q*, g_n) = 0`. R's `Dstar` (`ctmle_glmnet.R:169-170`) is the plain EIF at `(Q*, g)`,
  and its mean is 0 for the same reason. The shipped K-column continuation then re-solves the
  `h_a` equations. Its gradient is already below `tol`, so `_newton_logistic` returns epsilon
  exactly 0 at its first check (`iterative.py:735-737`). Even if the 2K solve stops early, the
  continuation restores `P_n D* = 0`.
- **The expansion does not care how `Q*` was built.** `psi_n - psi_0 = (P_n - P_0) D*(Q*, g_n) +
  R2(Q*, g_n)`, with `R2 = sum_a P_0 (g_0a pi_0a / (g_na pi_na) - 1)(Qbar_0a - Q*_a)`
  (`submodel.py:85-91`). The plan's statement in 1.3 is correct.
- **`Q*` stays consistent.** At `Qbar_0`, `P_0 H (Y - Qbar_0) = 0` for every function `H(A, W)`,
  so the population fluctuation is 0 in any direction. The directions are data-dependent and
  shrink (`g_lambda - g_lambda+ = O(lambda_cv)`, and `lambda_cv -> 0`). The robust form of the
  argument is at function level: `Q*` minimizes the empirical risk over a fixed-dimension (`2K`)
  span through `Qbar_n`, so its KL risk is at most that of `Qbar_n` plus `O_p(K/n)`. No Gram
  condition on the columns is needed. The plan's sentence "the population fluctuation coefficient
  is 0 at `Qbar_0` for any bounded direction" is true but leaves the empirical step implicit.
- **The reported IC is the EIF.** Under condition (ii) (both nuisances consistent, product rate
  `o_p(n^-1/2)`), the IC is `D*(Qbar_0, g_0)`, the nonparametric EIF. The g-estimation term
  appears only when `Qbar_n` is inconsistent. That is exactly the collaborative regime the plan
  does not claim.
- **No F18 selection occurs.** `lambda_cv` minimizes a cross-validated *treatment* deviance. It
  never reads `Y` or a targeted fit. It is a nuisance estimator of the same kind as a
  `LogisticRegressionCV` or a Super Learner treatment learner, which the shipped `TMLE` status
  already admits. The partner is a deterministic function of `lambda_cv` and the grid. F18 is
  inference after a stopping index chosen by a *targeted* loss. The Eligibility sentence "a
  data-adaptive selection step has no established argument" therefore does not bind here.
- **Cross-fitting.** The pooled 2K fluctuation over out-of-fold `Qbar_n`, `g_n`, `g+_n` is
  Zheng and van der Laan (2011)'s pooled CV-TMLE with a finite-dimensional fluctuation. No
  fold-local update occurs.
- **The sources' warnings sit outside condition (ii).** C-LASSO Table 3 reports C-TMLE0 coverage
  0.920 and 0.872 (`1706.10029.txt:768-771`) with `Qbar` fitted on 10 or 20 of 40 confounders
  (line 590). JCvdL Section 5.4 (`1804.00102.txt:1807-1809`) reports poor coverage with a
  `Qbar` that is "necessarily mis-specified" (line 1218). I confirmed the plan's quotes.

Required plan changes (1.3 text and the verdict row).

- (a) Replace the consistency sentence with the function-level risk argument above. Name the
  class: a `2K`-dimensional parametric fluctuation of `Qbar_n` with directions bounded after
  `g_bounds`. That class is Donsker in sample when `Qbar_n`, `g_n` and `g+_n` are.
- (b) Add one row: "why `lambda_cv` is not an F18 selection". Use the treatment-loss-only
  argument and the deterministic partner. Put the same sentence in the verdict row's objection
  search. The row must say that the record restates the base result and adds no new step.
- (c) State that the reported curve is `D*(Q*, g_n)` with the bounded `g` only. The derivative
  columns enter `Q*` and never the curve. Name R's `Dstar` lines as the parity witness.
- (d) Solver failure: if the 2K solve does not converge, `P_n D* = 0` still holds after the
  continuation, but the fit is no longer C-TMLE0. Raise a `ValueError` that names the
  derivative solve and the arm with the largest unsolved normalized derivative score. Do not
  warn and continue. Add a refusal row to 2.4 (the count becomes 18) and a W8 case.

Decision: **ordinary TMLE status** (`super()._inference_status(data)`, as 2.5 writes it). The
`derivative_plugin` status is drafted but used only if the revert rule of 3.4 fires. The X16
rev 2 phrase "plug-in diagnostic only" was a placeholder without the argument above. This
reading replaces it.

### 2. The interval-calibration cells are sized against the wrong margins and below every sibling (High)

Evidence. The plan's MC-error row (3.4) compares the property cells with "the 0.90 floor" and
"0.8-1.2". Those are the primary-scenario margins (`coverage_floor`, `se_ratio_sanity`). The
`interval_calibration` verdict (`property_verdicts.py:315-323`) requires the 99% interval of the
SE ratio inside `calibration_se_ratio = (0.93, 1.07)` **and** the exact coverage interval inside
`calibration_coverage = (0.92, 0.98)` (`registry.py`, Margins). At 1,200 replicates the SE-ratio
half-width is about `2.576 / sqrt(2 x 1200) = 0.053`. A true ratio outside `[0.983, 1.017]`
then fails by design. Coverage needs a true value in about `[0.936, 0.964]`. Every sibling
study sizes calibration cells at 2,400 or more: `canonical_properties.py:93` (2,400),
`drtmle_properties.py:23` (2,400), `learned_weighted_tmle_properties.py:32` (2,400),
`longitudinal_msm_properties.py:48` (4,000), `cde_tmle_properties.py:49` (12,000). The sources
report an under-estimated SE for C-TMLE0. A cell red only from MC width would be read as
evidence against the method.

Required plan change.

- Re-state the MC-error row per verdict rule: primary scenarios against `coverage_floor` and
  `se_ratio_sanity`; `interval_calibration` cells against `calibration_se_ratio` and
  `calibration_coverage`; DR cells against the 0.25 SD bias margin and `UNION_MODEL_SE_BAND`;
  `type_i_error` against `alpha + type_i_margin` and the coverage floor.
- Size every `interval_calibration` cell (in_sample, cross_fitted, multi_arm, missing_outcome,
  clustered) at 2,400 or more. In the design test, compute the tolerable true-ratio and
  true-coverage window at the declared count, and write both into the declaration. At 2,400 the
  window is about `[0.967, 1.033]` for the ratio. Re-measure the budget on the smoke with the new
  counts, before the declaration commit.
- The arithmetic in the plan (0.074 SD, 0.0063, 0.934, 0.020, 0.091, 0.0077) is correct. Only
  the margins it was compared with are wrong.

### 3. The revert diagnostic cannot refit "the same g" in cross-fitted and clustered cells; compute the paired TMLE in the run (Medium)

Evidence. 3.4 says the diagnostic refits the ordinary `TMLE` "with the same `g` (array learner)"
on the committed seeds of each red cell. 2.4 refuses an array under `cross_fit=True`, and the
TMLE learner path has no per-fold array route. `lambda_cv` differs by outer fold, so no single
penalty reproduces `g`. The diagnostic is then undefined for `cross_fitted` and `clustered`.
A post-run harness also changes a study module after the verdicts are seen.

Required plan change. Emit the paired ordinary TMLE in every interval, type-I and power cell,
during the run. Use the same `Qbar_n`, the same `g` and the same `g_bounds`, with only the
derivative columns removed. That costs one K-column fluctuation per fit, and the seam of 2.3
already has every input. Publish its estimate, SE and coverage as descriptive columns. The
revert reading then reads committed columns only. Declare the paired tests: McNemar for
coverage, and a paired replicate bootstrap (10,000 draws, the framework's
`bootstrap_replicates`) for the SE-ratio difference, both at 1%.

### 4. `targeting_necessity` has a control and no positive arm; the rate ladder is absent (Medium)

Evidence. `necessity_verdicts` (`property_verdicts.py:936-1012`) pairs `f"{label}__{positive}"`
with `f"{label}__{control}"` and needs a declared displacement threshold. Every sibling
declares both arms (`canonical_mar_tmle.py:82` `("ate__targeted", "ate__untargeted")`). The
plan lists only `targeting_necessity/untargeted`. Both C-TMLE siblings also register
`root_n_and_efficiency` (`n_500`, `n_2000`, `n_8000`) and `root_n_rate`
(`canonical_ctmle_selector.py:53-64`, `canonical_ctmle_oat.py:43-51`). C-TMLE0's specific risk
is a finite-sample one: the sources report under-estimated SEs at n = 1,000.

Required plan change.

- Use `ate__targeted` (C-TMLE0 with the `DummyRegressor` outcome) and `ate__untargeted` (its
  initial plug-in) on the same draws. Declare the displacement threshold before the run.
- Add `root_n_and_efficiency` (`n_500`, `n_2000`, `n_8000`) and `root_n_rate`, or record in
  the plan why the study omits the ladder that both C-TMLE siblings carry. The reviewer
  recommends that the study adds it. Budget it on the smoke.

### 5. The clustered law must keep `E[Y | A, W]` inside the outcome learner's class (Medium)

Evidence. 3.4 adds "a cluster random effect" to the primary law and keeps a "correct GLM
outcome". On a binary outcome, a random intercept on the logit scale does not marginalize to a
logistic `E[Y | A, W]`. The outcome GLM is then misspecified, condition (ii) fails by
construction, and the cell tests something the status does not claim.

Required plan change. Induce the within-cluster dependence so that the marginal `E[Y | A, W]`
stays the declared logistic `Qbar`. One way: draw `Y = 1{U < Qbar(A, W)}` with `U` uniform
and correlated within a cluster through a Gaussian copula. Any cluster effect on `A` must
likewise keep `P(A = 1 | W)` main-terms logistic. The design test checks both marginals at
n = 1e5, as it does for the primary law. Keep Q6 (admit `id=`). This finding is a condition on
the cell, not on the admission.

### 6. Column scale, conditioning and the witness thresholds (Medium)

Evidence. `r_a = (g_a - g+_a) / g_a` is of order `|g_lambda - g_lambda+|`, which is about
1e-3 to 1e-2 for adjacent grid penalties. The `dh_a` columns are therefore 2 to 3 orders smaller
than `h_a`. `_newton_logistic` stops on an absolute gradient `max|x' w (y - p)| / sum w <= tol`
(`iterative.py:735-737`). A raw-scale bound means little for a tiny column, and the Hessian is
ill-conditioned before any collinearity. The thresholds in W1 ("`<= 1e-8`" and "`> 1e-3`") are
on the raw scale, so the second one can fail on a valid fixture only because the column is
small. The fixture compares `epsilon` by name at 1e-6 absolute. `eps_dh` scales as
`1 / |g - g+|`, so it can be of order 1e2 to 1e3, and 1e-6 absolute is then a relative
precision of 1e-9 against `glm`'s default convergence (`epsilon = 1e-8` on the deviance).

Required plan change.

- In `_derivative_update`, divide each `dh_a` column by its root mean square over the rows with
  `A = a` and an observed outcome. Apply the same factor to the arm blocks. W3 proves that the
  fit does not change. Report `epsilon` on R's scale by multiplying back, so the parity table
  stays by name.
- State the W1 thresholds on the normalized scale.
- The fixture compares `Q*`, `est` and `var.psi` at 1e-6 absolute, and `epsilon` at 1e-6
  *relative*. Add a second R pass with `glm.control(epsilon = 1e-14, maxit = 100)`. Record the
  verbatim-against-tight gap in the README, before the package comparison runs.
- The zero-column refusal reads the rows with `A = a` **and** `Delta = 1`. Rows without an
  outcome do not enter the fluctuation regression (`submodel.py:65-78`). Add a refusal for an
  exactly collinear column: `r_a` constant on those rows (for example, two constant learners in
  a trial). Use the message "...the partner differs from the mechanism by a constant factor on
  every row with treatment {arm}, so that arm's derivative column repeats its clever covariate...".

### 7. M3 duplicates M2 when it is applied per arm; record D5 and add a combined-form mutation (Medium)

Evidence. JCvdL (19) and (33) (`jcv_p8.png`, `jcv_p17.png`), with `lG = A G + (1-A)(1-G)`.
Applied per arm, `(2A-1) G' / lG` is `A G'/G` and `-(1-A) G'/(1-G)`. M2 is
`1{A=a}(g_a - g+_a)/g_a`. These columns span the same space arm by arm, so M2 and M3 yield the
same `Q*` (W3). M3 cannot fail where M2 passes, so it tests nothing new. The plan's D2 algebra
is correct: `d_h C(G_h) = -G'/lG^2`, and the ratio to (33) is `-(2A-1) lG`.

A fifth discrepancy is not recorded. Algorithm 2 (`classo_p24.png`) prints
`H = (1-A)/(1-g) + A/g`, a *sum* and not the ATE covariate `A/g - (1-A)/(1-g)`. Equation (6)
(`classo_p8.png`) is `-d/dlambda` of that sum. Its two arm terms have opposite signs, while
JCvdL's goal `d_h C = -G'/lG^2` has the same sign on both arms. So the combined (6) and the
combined JCvdL direction differ. The per-arm split contains both (D3), and the implementation
is unaffected.

Required plan change.

- Add **D5** (the printed `H` is a sum; (6) is its derivative; the per-arm split resolves it).
- Redefine **M3** as (33) as printed in its own two-column form, `{C(G), C(G) G'}`. Expected
  failures: W1 (per-arm scores) and the fixture.
- Add **M12**: C-LASSO (6) as printed, two columns `{H_sum, H~}`. Expected failure: W1 per arm.
- W1c names the pair it checks: the ATE pair `{A/g - (1-A)/(1-g), G'/lG^2}`.

### 8. M5 is blind unless the fixture's mechanism itself crosses `gbound` (Medium)

Evidence. M5 ("mechanism unbounded in `r_a` only") changes the output only on rows where `g1W`
lies outside `[gbound, 1-gbound]`. The fixture requires the partner `gP_cross` to cross on 20 or
more rows "where `g1W` does not". Nothing requires `g1W` to cross anywhere. A lasso `g` at an
interior penalty on the declared law may never reach 0.025.

Required plan change. Add a block in which `g1W` is clipped on 20 or more rows while its partner
is not equal to it after the bound, with crossings at both bounds. Assert this in
`regenerate.py`. Keep the "no `ddg == 0`" assertion. The M4 block stays as it is.

### 9. W3's partners leave the bounds (Low)

Evidence. `g+' = g + c (g+ - g)` with `c = -1` or `3` can leave `(0, 1)`, and the array validation
then refuses it. It can also cross `g_bounds`, where the clip breaks linearity, and `Q*` then
changes correctly. W3 would fail for a valid reason.

Required plan change. Test W3 at the seam. Scale the normalized `dh_a` column (or `r_a`) by `c`
and confirm that `Q*` is unchanged. Alternatively, construct partners that the test asserts
lie strictly inside `g_bounds` on every row.

### 10. API gap: the declared budget fallback has no route under `strategy="derivative"` (Medium)

Evidence. R3 and 3.4 say the property cells fall back to "a 40-penalty user grid instead of the
default grid" if the smoke projects more than 20 CPU-hours. Under `derivative`, `lambdas=`
means the `(mechanism, partner)` pair (Q3). No keyword passes a CV grid. The fallback is
therefore not implementable as written. Finding 2 makes the fallback more likely to be needed.

Required plan change. Choose one before the declaration.

- (a) Drop the fallback. Keep the default grid, and let the budget follow the smoke.
- (b) Give the internal CV a grid route: `lambdas=` with more than two entries under
  `derivative` is a strictly decreasing CV grid, and the partner rule applies on it. This
  overloads one keyword three ways. The reviewer prefers (a), or a separate keyword
  `penalty_grid=` that applies to `lambdas=None` only.

Q3 (reuse `lambdas=` and `treatment_candidates=` for the pair) is otherwise accepted. Validate
the pair separately from X16's strictly-decreasing grid rule, because the README partner
(`x 1.05`) is the larger penalty. The message names the per-strategy meaning.

### 11. `retarget`, the truncation curve and the OVB bound continue from a derivative fit made at the original bounds (Medium)

Evidence. `CTMLE._retarget_detailed` (`ctmle.py:1194-1207`) swaps `targeting_outcome` in for
`outcome` and runs the ordinary K-column continuation. `r_a` and `dh_a` are built from `g`
and `g+` *after* `g_bounds`. A `retarget` at other bounds, such as `truncation_curve`, therefore
returns a valid TMLE that is not C-TMLE0 at those bounds: the derivative equation stays solved
only for the original `g_bounds`. The OVB bound reads `repeat.fluctuations[group]` and
`build_submodel` (`omitted_variable.py:713-747`). It is consistent at the fitted bounds only.

Required plan change. Store the partner predictions (per repeat, out-of-fold when
cross-fitted) in the nuisance object, as a new `NuisanceEstimates` field or inside
`targeting_outcome`'s provenance. In `_retarget_detailed`, re-run `_derivative_update` from
`nuisance.outcome` at the requested bounds when the strategy is `derivative`. The seam is pure,
so this is cheap. Add a test: `retarget(g_bounds=b)` equals a fresh fit at `b` to 1e-10.
Persist the partner through save and load, and test the round trip. If the plan keeps the
continuation instead, the docs and the `truncation_curve` docstring must say what a derivative
fit's curve points are.

### 12. The `"oat"` audit needs a per-site classification, not one predicate (Low)

Evidence. At `d7727727` there are 8 branch sites in `ctmle.py` (not 11), plus
`tmle.py:983` (`strategy != "oat"`: the fold policy, because "OAT draws no selector folds") and
`methods.py:595` (`collaborative=... != "oat"`). At those two sites the question is "does the
strategy draw selection folds?". `derivative` must take the *non-selector* path there, the same
path as `oat`. "`derivative` never reaches an `oat` branch" is therefore wrong at those sites.

Required plan change. In 2.1, add a site table. Classify each site by its question: draws
selection folds (selector only), fits the outcome-adaptive mechanism (`oat` only), status, or
messages. Use `is_selector_strategy` for the first, an explicit `== "oat"` for the second, and
the status hook for the third. Re-count after X16 merges. M11 stays as written.

### 13. The `binary_pipeline` R side: interpolated partner and a confused wording (Low)

Evidence. The README computes the partner with `predict.cv.glmnet(glmnet_fit, s = s_prev)`
(`README.md:226-227`). The default `exact = FALSE` linearly interpolates the coefficient path
between grid values. The README partner is also the *larger* penalty. In 3.4, "R's grid without
the package's early-stop rule" reads backwards: X16 defines the package grid without early
stopping, and `glmnet.control(fdev = 0, devmax = 1)` disables R's early stopping.

Required plan change. List among the declared differences: the interpolated partner at
`lambda.min x 1.05` (larger penalty) against the package's grid neighbour (smaller penalty).
Restate the grid difference as "the package appends penalty 0, and R does not". Keep R2's
reading.

### 14. Q7: open the collaborative OVB route on the strategy, and note the full-candidate precedent (Low)

Evidence. `_refuse_selected_mechanism` (`omitted_variable.py:339-351`) refuses every
`collaborative_tmle` fit. The full-candidate `discrete` fit equals the ordinary TMLE and still
refuses, with the sentence "The bound reads the fitted method and has no collaborative route"
(lines 207-213). For `derivative`, the representer is `h` at the lasso `g` on every covariate,
and `sigma^2` comes from the stored targeted fluctuation (lines 713-747). The bound is well
posed.

Required plan change. Branch `_refuse_selected_mechanism` on `CTMLEDerivativeFit` and admit the
lasso and learner sources. Arrays meet the refit message for `benchmark` and
`variable_importance`. Add a capability-row test. In the PR body, record that the full-candidate
`discrete` refusal now has a route available, and leave that change to a separate row (out of
X30's scope). Q7 is accepted.

### 15. Q8 needs an explicit decision for `targeting="one_step"` (Low)

Evidence. `solve_submodel` dispatches `one_step` to `solve_one_step`, the universal
least-favorable path (`targeting.py:438-452`). R type 3 is one logistic MLE. Q8 defers to
whatever `CTMLE` admits after X29.

Required plan change. Decide before code. Either (a) refuse `one_step` on `derivative`, with the
message "...strategy='derivative' runs R's single logistic fit of the 2K columns...", or (b) run
the universal path on the 2K columns with a W1 test. The reviewer prefers (a) for parity. Add
the message to 2.4 and W8.

### 16. Revert-rule and record details (Low)

- Name the action when a defect is found: fix it and regenerate in the same PR, as the user
  policy requires. Do not revert and do not defer.
- A red `double_robustness` positive cell outside condition (ii) is a standing record with no
  status change. Say so.
- Draft separate reason texts for the two `derivative_plugin` uses. The draft in 2.5 says the
  study "measured interval cells below their floors", which is false for the Q1 fallback
  before any run.
- Add W1 variants under fixed weights and under `fluctuation="linear"`. The plan honours both,
  and no witness covers them.
- Define `CTMLEDerivativeFit.treatment_risk` for each source (the CV deviance at `lambda_cv`,
  or the in-sample deviance of `g`). Make `describe()` handle one pair per training set.
- W7's wording: X16 fixes the default grid on the analysis sample, so the grid reads the
  validation rows' `A` and `W`, but not `Y`. Say that "no validation row reaches its fold's
  mechanism fit, except through the shared grid", as X16 states it.

### 17. Locators and claims verified (no change)

| claim | result |
| --- | --- |
| C-LASSO (6), PDF p. 8: `A/g^2`, combined `H~` | confirmed (`classo_p8.png`) |
| Algorithm 2, p. 24: `A/g` without the square (D1) | confirmed; the printed `H` is a sum (finding 7, D5) |
| JCvdL (19)-(21) pp. 8-9; (33) and steps 1-3 on p. 17 | confirmed; D2 algebra correct |
| R type 3, `ctmle_glmnet.R:115-201` (bounds 133-136, columns 138-148, fit 150-153, `Dstar` 169-170, `var.psi` 173) | confirmed line by line |
| R README partner `lambda.min x 1.05` | confirmed (`README.md:226`); interpolated (finding 13) |
| Table 3 coverage 0.920 and 0.872 | confirmed (`1706.10029.txt:768-771`) |
| Section 6.5.1 "under-estimated standard error" | confirmed (line 881) |
| JCvdL Section 5.3 variance and Section 5.4 coverage quote | confirmed (`1804.00102.txt:1273-1290, 1807-1809`) |
| power formula (two-sided normal) and the MC-error arithmetic | correct; margins wrong (finding 2) |
| `MINIMUM_POWER = 0.80` | confirmed (`property_verdicts.py:66`) |
| 17 refusals in 2.4 | count confirmed; finding 1(d), 6 and 15 add three |
| `var.psi = std_error^2 x n/(n-1)` | holds because R's `Dstar` has mean 0 by the score equations |

---

## Decisions

| question | decision |
| --- | --- |
| status (crux) | **ordinary TMLE status**, with the contract edits of finding 1. `derivative_plugin` only through the declared revert rule |
| Q3 reuse of `lambdas=` and `treatment_candidates=` | accepted; finding 10 must be resolved first |
| Q6 admit `id=` | accepted; the clustered cell follows finding 5 |
| Q7 OVB bound and `variable_importance` | accepted, through finding 14 |
| Q8 `one_step` | decide before code; the reviewer prefers a refusal (finding 15) |
| study | re-declare the calibration sizes (2), the in-run paired TMLE (3), the necessity pair and the rate ladder (4) before the smoke |

No finding blocks the row. Findings 2, 3, 4, 5, 10 and 11 change the plan text before
implementation. The other findings can land with the code.
