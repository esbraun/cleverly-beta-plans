# X16 plan review (rev 1 plan, reviewed 2026-10-06)

Reviewer read: `AGENT-BRIEF.md`, `X16-plan.md` (incl. orchestrator decisions), `_x16_ctmle_src/*.R`
(ctmle `18de559`), `_x16_src/1804.00102.txt`, `1706.10029.txt`, `1703.02237.txt`, `1707.05861.txt`,
`vdlg2010.txt`, and the worktree at `58bdf635` (`ctmle.py`, `_inference_status.py`,
`utils/bounds.py`, `fluctuation/iterative.py`, `tests/canonical/ctmle_selector/*`,
`tests/studies/canonical_ctmle_selector.py`, `ctmle_selector_properties.py`,
`multi_arm_*_properties.py`, `datasets/synthetic.py`). No R was run (no local R, no image).
glmnet behaviour below is from the glmnet sources as recalled; the smoke must confirm it.

Verified as stated in the plan: every R line locator in 1.3 and 1.4; `var(D*)` in R and
`_penalty_of` both use the `n - 1` denominator (`functions.R:46`, `ctmle.py` `ddof=1`), so the
full-sample penalties agree up to `n mean(D*)^2`; the stop rule (`bestScore == minScore` accepts,
strict increase stops); the type-1 empty `lambdas_remain` path; the `cv_general` fold redraw and
the `set.seed` trick (only `glm` runs between `set.seed(s)` and `ctmle_general.R:287`, so the redraw
reproduces `folds_R`); `ctmleGeneral` type 1 has no final step; type-1 `var.psi` is plain
`var(D*)/n` (`ctmle_glmnet.R:316,366`); MC-error arithmetic; Section 5.3/5.4 quotations.

Severity: High = the plan as written would produce a wrong or unverifiable claim or a failing
fixture; Medium = a required design change; Low = wording or completeness.

---

## 1. High. The `glmnet` tolerance of 1e-7 is not supported by glmnet's own accuracy

Evidence. glmnet stops coordinate descent when the largest `xv_j * delta_j^2` is below
`thresh * dev0`. At `thresh = 1e-14` the last step is about `1e-7`, and with linear convergence the
coefficient error is that step divided by `1 - rate`. Predictions are then accurate to about 1e-7
to 1e-6, not better. The plan's own contract (KKT residual `< 1e-8`, 3.3 W6) also does not imply
1e-7 predictions: the error is about `H^-1 r` on the active set, and with an instrument correlated
with a confounder the smallest Hessian eigenvalue on standardized columns can be 0.01 to 0.05.

Required change.
- Split exactness in two. (a) The package solver meets a KKT residual `<= 1e-10` on the stated
  objective (standardized scale, mean-1 weights, unpenalized intercept). Mandate coordinate descent
  with a Newton polish on the active set. Do not accept L-BFGS-B on the split form as the contract
  solver: it will not reach 1e-10 reliably. (b) Objective identity with glmnet: evaluate the
  package's KKT function on glmnet's own coefficients (expect about 1e-7), and compare predictions
  at a tolerance of 10 times glmnet's measured self-gap (`thresh=1e-14` against a tighter run with a
  raised `maxit`). Write the measured gap and the tolerance into the witness README before the
  comparison runs. Expect about 1e-6.
- Prove the tolerance discriminates: record the prediction change of each mutation (intercept
  penalized, no standardization, sample SD instead of population SD, weights not normalized, wrong
  `lambda_max` scale). Add the population-versus-sample SD mutation. It moves predictions by about
  `1/(2n)` relative in the penalty, about 1e-5, so the tolerance must sit below it.
- Keep `default_penalty_grid()[0]` against `glmnet(x, A)$lambda[1]` at 1e-10 (glmnet's `fix.lam`
  extrapolates the first value; agreement should be near machine precision).

## 2. High. Fixture row 4 mixes solver error into the construction check. Feed R's own arrays

Evidence. `ctmleGlmnet` builds candidates from `glmnet(lassox, factor(A), family="binomial")` on
its default path plus `predict(s=)` (`functions_glmnet.R:22-25, 130-135, 203-208`), and the type-1
final step from `glmnet(lambda=lambdas_remain)` (`ctmle_glmnet.R:277-281`). The plan instead feeds
the package `g_lasso` from a `thresh=1e-14` fit and sets a tolerance from a measured gap.

Required change. In `witness.R`, reproduce R's exact internal arrays by the identical calls
(default path + `predict(s=)` for the candidates on the full sample, and the explicit-`lambda` fit
for the final-step columns) and write them out. Feed those to `_indexed_path` and the final step.
Then accepted penalties must be equal exactly, and estimates and losses agree at the `glm`
tolerance (1e-6). Keep the `thresh=1e-14` rows only for the solver (finding 1). Drop the "declared
after measuring the default-thresh gap" tolerance.

## 3. High. In R's lasso path, penalty 0 is not the unpenalized fit, and low penalties can collapse

Evidence. `predict.glmnet(s=)` interpolates through `lambda.interp`, which clamps `s` below the
smallest path value to that value. The default path stops early (`glmnet.control` `fdev = 1e-5`,
`devmax = 0.999`). For p = 3 and n = 2,000 it may stop above `top/100`. So in R's construction,
evaluation and CV, `s = 0` and possibly the last few `STUDY_LAMBDAS` all map to one clamped
coefficient vector. Those R columns are then identical. R's final step, by contrast, uses a true
`lambda = 0` fit (`ctmle_glmnet.R:277`). The package's terminal candidate is the unpenalized MLE. The
plan's quirk list records the interpolation but not the clamp.

Required change. The R runner records `min(gbw$lambda)` for the full-sample fit and each CV
training fit of every replicate. Choose one before the declaration: (a) set
`glmnet::glmnet.control(fdev = 0, devmax = 1)` in the runner, a declared adapter setting that runs
the full 100-value path to `lambda_max * 1e-4`; or (b) a pre-run design check on the smoke that the
path minimum lies below `min(STUDY_LAMBDAS)` with margin. In either case add "penalty 0 clamps to
the path minimum in construction and CV, and is exact only in the final step" to the declared
differences (README, docs, 1.4).

## 4. High. R's CV leaks more than the plan records: the fluctuation is refit on validation rows

Evidence. Inside each CV fold, `evaluate_candidates_glmnet` fits `epsilon` by
`glm(Y ~ -1 + offset(Q[, "QAW"]) + H0W + H1W)` on all rows (`functions_glmnet.R:32`), updates `Q` on
all rows (86-97), and then scores the validation rows (71-73). `evaluate_candidates_general` does
the same (`functions_general.R:184, 213-218, 193-196`). `ctmleDiscrete`, the selector study's
reference, does not: its evaluation reuses the training-row `epsilon` from construction
(`functions_discrete.R:186`). R's CV risk for X16 is therefore close to the in-sample loss. It
favours late indices. That makes `best_k` equal to the last penalty, which is the type-1 crash, a
likely common case rather than an exception. The adapter could become R's main path.

Required change.
- Add this leak to the declared quirk list (1.4, README, `collaborative-tmle.md`).
- The R runner emits per replicate `best_k`, `n_candidates` and `adapter_used`. The smoke measures
  the adapter rate per scenario. The declaration commit records it, with the reading rule fixed in
  advance. Suggested: publish the paired rows over all replicates, and add one descriptive
  (non-verdict) paired row over the non-adapter replicates.
- Pre-declare that a red paired row is first read against this leak and against findings 3 and 5,
  under the `X16-sequence-reading` owner. The owner's diagnostic must be declared before the run.

## 5. Medium. The type-1 adapter and R's learner SE use the wrong variance

Evidence. The plan's adapter reports `results.all$est[best_k]` with `varIC_origscale/n` and calls
that "the package's own rule". `varIC` carries the `calc_varIC(ICg=TRUE)` term computed on the first
covariate only (`functions_glmnet.R:75`). Type 1 otherwise reports plain `var(D*)/n`
(`ctmle_glmnet.R:316`), and so does the package's `plugin_std_error`. Separately, in
`binary_learners` R reports `varIC_origscale[best_k]/n` (`ctmle_general.R:311`), which carries the
same first-covariate-only term. R's coverage and SE-ratio cells there measure that quirk, not the
method.

Required change. The adapter reports `varDstar_origscale[best_k]/n`. It rethrows any error unless
the rebuilt `cv.res$best_k == length(lambdas)`. For `binary_learners`, either mark R's inference
columns descriptive (no SE or coverage verdict for the reference), or pre-declare an owner for
reference-side red SE and coverage cells that names the quirk. Note "up to `n/(n-1)`" wherever the
plan says `plugin_std_error` is "the same quantity" as R's `var.psi`.

## 6. Medium. The `ctmleGeneral` fixture row will meet the `< 1e-5` matching quirk; the rationale is misattributed

Evidence. `evaluate_candidates_general` updates `Q` at the first column within squared distance
1e-5 of the next accepted column (`functions_general.R:209`). With a 100-value grid on n = 1,000,
adjacent columns near the unpenalized end can be that close. R then updates at a skipped index, and
"accepted indices exact" fails for a reason unrelated to the package. The plan says the study grid
"avoids R's `< 1e-5` matching quirk" by not reproducing the intercept-only column. But the glmnet
path matches by exact penalty equality (`functions_glmnet.R:84`), and the learner path has no
intercept-only column. The quirk applies only to `ctmleGeneral`.

Required change.
- The fixture uses a coarse grid (about 20-25 penalties). `regenerate.py` asserts that each
  accepted column is at squared distance `>= 1e-4` from every earlier column in its block.
- `regenerate.py` also asserts an argmin margin at every accepted step: best versus second-best
  score larger than 100 times the score tolerance. This makes "exact" accepted indices robust.
- The study R runner asserts the same separation per replicate, on both the full columns and the
  `gn_candidates_cv` columns of `binary_learners`. A violation fails the run.
- Restate the grid rationale.

## 7. Medium. The fixture's clipping alignment is infeasible as written

Evidence. `shrink_probabilities` refuses `alpha >= 1` (`utils/bounds.py:71`), so "alpha=1.0" is
impossible. The package clips every candidate after each apply (`apply_logistic(...).shrunk(alpha)`,
`iterative.py:686`). R clips only accepted updates to `[0.005, 0.995]`
(`functions_general.R:117, 218`; `functions_glmnet.R:97, 220`).

Required change. Use package `alpha=0.995`, matching R. `regenerate.py` asserts that every R
candidate `Q*` and every updated `Q` lies strictly inside `(0.005, 0.995)`, so both clips are
no-ops. Choose the GLM `Q` in about `[0.02, 0.98]`. Drop the test seam.

## 8. Medium. The multinomial lasso is under-specified

Evidence. glmnet's `family="multinomial"`, `type.multinomial="ungrouped"` uses the symmetric
parameterization: K coefficient vectors, an L1 penalty on all K, and a per-variable re-centring of
coefficients that leaves predictions unchanged. A reference-coded K-1 lasso is a different
estimator. At penalty 0 the symmetric form is not identified.

Required change. State the symmetric parameterization and its `lambda_max` (max over j and k).
Compare predictions only, never coefficients. Define W6's KKT conditions on the symmetric
objective. Define the penalty-0 terminal fit, for example a reference-coded unpenalized
multinomial, which is identified and gives the same predictions.

## 9. Medium. The penalty-0 terminal under separation has no defined behaviour and no escape

Evidence. The unpenalized MLE does not exist under complete or quasi-complete separation. That is
plausible in inner folds (about 0.4n rows), with rare arms, or with binary covariates. The plan
always appends 0 and refuses a user grid containing 0, so a user cannot avoid the failure. R's
`lambdas` is the full candidate list, and the user decides whether to include 0.

Required change.
- `lambdas=`: finite, non-negative, strictly decreasing; 0 allowed only as the last value; no
  automatic append for a user grid (R parity).
- The default grid appends 0.
- Non-convergence at any penalty in any layer raises an error that names the layer and suggests a
  grid ending above 0.
- Update the 2.4 message text.
- W4's independent unpenalized fit must use a tight tolerance. scikit-learn lbfgs at its default
  `tol=1e-4` cannot meet 1e-8.

## 10. Medium. Some property cells do not test what their names say

Evidence.
- `double_robustness/lasso_outcome_correct` uses `linear_dgp`, whose propensity is main-terms
  logistic (`synthetic.py:519-520`). Lasso candidates are L1 logistic whatever `treatment_learner`
  is, and the path ends at the unpenalized main-terms fit. The cell is therefore both-correct, not
  the outcome-correct DR leg.
- The "three-arm law of the multi-arm selector properties" is ambiguous.
  `SelectorSampler.process()` is a strong-instrument law that "push[es] a material share of units
  past the estimator's declared truncation bounds" (`multi_arm_properties.py:80-83`). A
  treatment-correct cell on it carries truncation bias.
- The multi-arm family's RMSE ratio is 0.80 (`multi_arm_ctmle_selector_properties.py`), not 0.50.
- Non-control fits number 7,600, not 7,200 (4 x 1,200 + 2 x 800 + 1,200).

Required change.
- `lasso_outcome_correct`: use a law whose propensity is not main-terms logistic in the covariates
  (for example a quadratic or interaction term), so the whole lasso path is misspecified.
- `learners_outcome_correct`: name misspecified declared learners and a misspecified terminal
  learner.
- Name the multi-arm law exactly. `multi_arm_common.law()` is the robustness law. Report its
  truncation share in the design test.
- State which RMSE-ratio constant each necessity cell uses.
- Fix the fit count and the budget.

## 11. Medium. The array refusal, challenged under the generous rule (orchestrator decides)

Evidence. `ctmleGeneral`'s interface is arrays: full-sample `gn_candidates` and out-of-fold
`gn_candidates_cv` on declared folds (`build_gn_seq.R:80-86`; README "Advanced topic"). The plan's
reason ("a mechanism that saw the validation rows") is right for a single full-sample array. For
the `build_gn_seq` pair it is not: validation-row predictions are honestly out of fold. Only the
training-row predictions saw the validation fold's `(A, W)`, never `Y`. R itself accepts a lone
array with a warning (`ctmle_general.R:141-147`).

Required change. Choose one.
- (Preferred, parity) Accept an entry as a declared `(full, cv)` array pair plus an explicit
  selection split. Restrict it to in sample, `repeats=1`, and the same `n`. Document that the
  training-row mechanism predictions were fitted with the validation fold's `(A, W)`, as in R. This
  also tightens the study: `binary_learners` can then give both sides R's own `build_gn_seq` arrays
  and `folds_R`, so only the outcome refit and finding 4 differ.
- (Fallback) Keep the refusal. Rewrite the message to name the `ctmleGeneral` pair and the unmet
  requirement: an explicit selection split, which `selection_folds: int` cannot express. Add an
  open roadmap item for it, so that the refusal is recorded rather than silent.

## 12. Medium. The final step differs between the paper and R, and the plan does not say so

Evidence. C-LASSO Algorithm 1 steps 14-15 (arXiv p. 23) and Section 4.2 (p. 7-8) fluctuate the
selected candidate's initial estimate. R fluctuates the targeted `Qstar_best`
(`ctmle_glmnet.R:265, 291`). The plan follows R and cites Algorithm 1 steps 13-16 as the locator
without recording the difference. Algorithm 1 step 16 also selects by empirical loss without a
penalty.

Required change.
- Record in 1.3 and in the docs: "the paper fluctuates the selected candidate's initial fit; R and
  `cleverly` fluctuate its targeted fit".
- Add a mutation, "fluctuate the initial fit instead", and show that the fixture catches it.
- State that the final-step criterion is the unpenalized loss even under `penalty=True`.
- W3 as written is vacuous: `final != selected` always holds when a smaller penalty exists.
  Restate it as: the final estimate differs from the selected candidate's by more than 1e-4, and
  `final` is neither the first nor the last remaining index, so the argmin binds.

## 13. Medium. The F18 wording overclaims Lemma 2; the locators must match the published versions

Evidence. Lemma 2 (1804.00102, p. 6) gives a sufficient condition: if the outcome limit equals the
truth and the product rate holds, then `Delta(P1) = 0`. The text then says it is "difficult to
assess" otherwise. Plan 1.3 ("makes `Delta(P1) = 0` only when") and checklist 9 ("zero only under a
consistent outcome regression") turn this into a necessary condition. The current roadmap row
(`roadmap.md:1128`, "zero in one correct-outcome, product-rate regime") is accurate. Corollary 4
also covers the Section 4.1 LASSO-C-TMLE (start at `lambda_CV`, a continuum index, B1-B5, C1
twice-differentiable). The package's discrete grid, stop rule and final step lie outside those
conditions.

Required change.
- Wording: "Lemma 2 gives `Delta(P1) = 0` when the outcome regression is consistent and the product
  rate holds. The paper gives no estimator of `Delta(P1)` otherwise (Section 5.3)."
- Add one sentence that the package's construction is outside Corollary 4's conditions.
  `working_mechanism_plugin` is correct, and the brief forbids a new data-adaptive-selection proof.
- Per the house rule on preprint numbering, verify every locator in step 7 against the published
  versions: C-LASSO in *SMMR* 28(4), Ju-Gruber in *SMMR* 28(2), and Ju-Schwab-van der Laan as
  published. Keep arXiv locators only where no published version exists, which may be the case for
  1804.00102.

## 14. Medium. The bit-identity pin set is too narrow

Evidence. 2.2 pins the estimate, `cv_risk`, `selected` and `n_steps` over strategy x arms x
cross-fit. The refactor touches the cache keys, `_fit_propensity_with` dispatch and `build_path`.
Those can move weighted, missing-outcome and estimand-specific branches.

Required change.
- Add to the pin set: fixed weights, in-sample missing outcomes, `ctmle_estimand` in {`ey`, `rr`},
  `penalty=False`, `fluctuation="linear"`, `repeats=2`, and a clustered fit.
- Pin `train_risk`, `train_loss`, `penalty`, `treatment_risk`, `path`, the selection-fold
  assignment, a hash of `nuisance.propensity`, and `plugin_std_error`.
- Also re-fit two or three committed replicates from `ctmle_selector` and
  `multi_arm_ctmle_selector`, and compare them to the committed rows with
  `float_precision="round_trip"`. Bit-exact locally, `rtol=1e-12` in CI. This ties "no registered
  study moves" to the artifacts.

## 15. Low. Define the `selected` versus `final` semantics everywhere

Evidence and required change.
- With a final step, the reported mechanism is `final`, but these read `selected`:
  `selected_covariates`, `dropped`, the "selected g" footer of `summary()`, the `to_frame`
  "selected" column, `treatment_risk_selected`, `describe()` and `nuisance.treatment_covariates`.
  Define each one, and make `describe()` name the final-step candidate when there is one.
- The `working_mechanism_plugin` reason says the curve is "at the candidate the search stopped
  at". Extend it to "or the final-step candidate".
- Add `variable_importance.py:172` and the `methods.py:763-793` docstrings to the file table.
- Document the new frozen-dataclass fields under `Parameters` in the `name : type` form.

## 16. Low. Grid wording, standardization, the intercept-only claim, cost, and the docs recipe

Evidence and required change.
- The grid is not "the glmnet default sequence", because glmnet truncates the sequence. Say
  "glmnet's default rule, without early stopping".
- State that standardization is recomputed on each training set, as glmnet does, while the grid
  stays fixed.
- "Bit-for-bit equal to the intercept-only mechanism" needs a short-circuit: when every
  `|gradient| <= lambda`, return `_intercept_propensity`'s proportions. Otherwise relax to 1e-12.
- The default grid has 101 candidates, and construction can need up to about 5,150 fluctuations
  per path build x (1 + selection folds). Add a performance acceptance check, and use small user
  grids in the e2e and W5 tests.
- `L1Logistic` stays private, so the docs recipe for a CV starting penalty must use public tools:
  `StandardScaler` + `LogisticRegressionCV(penalty="l1", solver="saga")` with
  `lambda = 1/(C n)`. Do not use liblinear, which penalizes the intercept. The fast tier must run
  the recipe.

## 17. Low. Remaining refusals and diagnostics

- Empty `treatment_candidates`: X18(j) admits a one-candidate discrete fit as an ordinary TMLE.
  For consistency with the generous rule, consider admitting this case the same way. Otherwise
  keep the refusal as written.
- The `ctmleGeneral` docs require decreasing empirical loss along the declared order. Report
  whether `treatment_risk` decreases as a diagnostic in `summary()`, with no refusal.
- A scikit-learn `FrozenEstimator` passes the unfitted-learner type check and is not refit, because
  `clone` returns itself. Say so in the docs; the issue is generic to every learner argument.

## 18. Low. Smaller study points

- The R construction penalty carries `n_train/n` inside CV folds (`functions_glmnet.R:172`); the
  package's does not. Add this to the declared differences.
- The paired-difference SD (implied about 0.0057) is a guess. Measure it on the smoke, before the
  declaration.
- R's cost: `construct_candidates_glmnet` refits the whole default path for every try (line 134),
  so about `K^2/2 x (V + 2)` path fits per replicate. Budget the R phase separately from the smoke.
- The seed block and SEED need the collision test, as the plan already says.

## 19. Q1 decision: types 2 and 3 stay out of X16; open the new row (not cheap)

Evidence.
- Type 3 (C-TMLE0, which is LASSO-PSEUDO-C-TMLE) has no candidate sequence and no CV. It takes
  user `g1W` and `g1WPrev` arrays and runs one 4-covariate fluctuation (`ctmle_glmnet.R:115-201`,
  `ctmle_general.R:168-252`; C-LASSO Appendix B Algorithm 2; Ju, Chambaz and van der Laan
  Section 4.2). It reuses neither `_indexed_path` nor the CV.
- Type 3 needs a 2K-column submodel through `build_submodel`/`apply`, for every estimand, arm
  count, weight and missing-outcome composition. It also needs an input contract for `g1WPrev`.
- Type 2 reuses the construction loop but changes the fluctuation to four covariates. It has no
  published algorithm: the roxygen says "See more details in !!!" (`ctmle_glmnet.R:11-12`), and
  C-LASSO describes only C-TMLE1 and C-TMLE0.
- Type 2 exists only in `ctmleGlmnet`. `ctmleGeneral` type 2 errors, because `eps_try` is
  undefined (`functions_general.R:34-36`).
- Type 2's finite difference disagrees between construction (`lambdas_remaining[j-1]` or `+0.005`,
  `functions_glmnet.R:151-155`) and evaluation (`lambdas[i-1]`, lines 36-40). It also uses an
  absolute 0.005 shift in penalty units.

Decision. Not in X16. Open the new row right after X16, with:
- part (a), C-TMLE0, sourced, plug-in diagnostic only;
- part (b), a `ctmletype=2` parity decision: implement with declared differences, or record it as
  not reproduced, with the reasons above.

The X16 witness image and runner pattern carry over. Q2-Q4 as the orchestrator accepted them.
