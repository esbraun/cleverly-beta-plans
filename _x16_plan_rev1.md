# X16 plan: C-TMLE candidate sequences (rev 1)

Row: main-roadmap priority 1.12, details `#x16-c-tmle-candidate-sequences` (`docs/roadmap.md` at
`58bdf635`: grid row 76, section lines 425-444; F18 at 1096-1178; Red-cell owners 204-260).
Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x16`, branch `agent/beta-x16`, at
`58bdf635`. **Implementation starts after X17 and X29 merge** (checklist step 0). X17 rewrites the
OAT status machinery in the same file (`ctmle.py`: `_validate_ctmle_settings`, `_inference_status`,
module docstring), so X16 must branch its edits from the post-X17 file.

Local files in this folder (none committed):

| file | content |
| --- | --- |
| `_x16_ctmle_src/` | `ctmle` 0.1.2 sources at `18de559` (via `gh api`): `ctmle_glmnet.R`, `functions_glmnet.R`, `ctmle_general.R`, `functions_general.R`, `build_gn_seq.R`, `ctmle_discrete.R`, `functions_discrete.R`, `functions.R`, `README.md`, `DESCRIPTION` |
| `_x16_src/1706.10029.txt` | Ju, Wyss, Franklin, Schneeweiss, Häggström, van der Laan, C-LASSO preprint (arXiv:1706.10029v1) |
| `_x16_src/1804.00102.txt` | Ju, Chambaz, van der Laan, continuously indexed C-TMLE (arXiv:1804.00102) |
| `_x16_src/1703.02237.txt` | Ju, Gruber et al., scalable C-TMLE preprint (arXiv:1703.02237) |
| `_x16_src/1707.05861.txt` | Ju, Schwab, van der Laan, propensity truncation preprint (arXiv:1707.05861v1) |
| `_x16_src/vdlg2010.txt` | van der Laan and Gruber (2010), PMC2898626, text |

All locators below were read first-hand in these files. PDF page numbers are preprint pages; the
references entries keep the house caveat "the published numbering may differ".

---

## 1. Scope, contract, definition of done

### 1.1 What ships today

`CTMLE` (`src/cleverly/estimators/ctmle.py`) builds candidates from covariate sets only:

| strategy | path | construction rule (`_Selector`) |
| --- | --- | --- |
| `greedy` | forward stepwise from intercept-only to all covariates | `_forward_path`: every candidate fluctuates `base_fit`; `base_fit` moves to the current targeted fit only when no addition improves (`stepped`) |
| `ordered` | the same rule over a fixed order (`ordering=`, or `preorder="logistic"`/`"partial_correlation"`, Ju et al. 2019 Algorithms 2 and 3) | `_forward_path` with `order` |
| `discrete` | an explicit list of covariate sets | `_discrete_path`: every candidate fluctuates the initial fit once |
| `oat` | no path (X17 territory) | n/a |

The stopping index is chosen by `_Selector.cross_validate` (selection folds, nested inner folds,
pooled penalty), and every selector fit takes `working_mechanism_plugin` (F18), except a `discrete`
fit that declares one full candidate (X18 part j). The pinned `ctmle` 0.1.2 has two candidate
sources that `cleverly` lacks: a lasso penalty path (`ctmleGlmnet`) and a declared sequence of
propensity estimators (`build_gn_seq` + `ctmleGeneral`). Both use a different construction rule from
the shipped paths (1.3).

### 1.2 What this row adds

| part | API | candidates | construction | final step |
| --- | --- | --- | --- | --- |
| (a) lasso path | `CTMLE(strategy="lasso", lambdas=None)` | an L1-penalized logistic mechanism (binomial at two arms, ungrouped multinomial at `K` arms) on the standardized covariates, at each penalty of a strictly decreasing grid, then the unpenalized fit (penalty 0) as the terminal candidate | the indexed rule of 1.3 | the C-TMLE1 step of 1.3 |
| (b) declared learners | `CTMLE(strategy="learners", treatment_candidates=[...])` | each declared unfitted learner, in the declared order (least to most adaptive), fitted by `cleverly` on all covariates under the same fold discipline as a covariate-set candidate; then `treatment_learner` on all covariates as the terminal candidate | the indexed rule of 1.3 | none (`ctmleGeneral` has none) |

Both are selector strategies: they join `CTMLE_SELECTOR_STRATEGIES`, take
`working_mechanism_plugin`, report point estimates, the path and the plug-in diagnostic, and refuse
`ci`, `pvalue`, `std_error`, contrasts, bands, E-values, `variable_importance` and
`tipping_gamma(use_ci=True)` exactly as the shipped selectors do. Every composition the shipped
selectors accept is accepted (in sample and cross-fitted, `K >= 2` arms, every `ctmle_estimand`,
fixed weights, in-sample missing outcomes, `delta=` in sample, `repeats=`, `n_bootstrap=` as a
diagnostic, the `random_common_cause` refit). Every composition they refuse stays refused with the
same message (`id=`, `targeting_scheme="fold"`, `cv_evaluation=True`, `learned_rule=`, continuous
dose, `att`/`atc`, cross-fitted arm-indexed missing outcomes, stratified selection folds).

Default grid (`lambdas=None`): the `glmnet` default sequence computed on the analysis sample. The
covariates are standardized with the weighted mean and the weighted population SD;
`lambda_max = max_j |sum_i w_i x~_ij (a_i - abar_w)| / sum_i w_i` (multinomial: max over `j` and
arm `k` with `1{A=k} - pbar_k`); 100 log-spaced values down to `lambda_max * ratio`, with
`ratio = 1e-4` when `n >= p` and `1e-2` otherwise; then penalty 0. The first candidate is
therefore exactly the intercept-only mechanism, and the last is the unpenalized main-terms logistic
on every covariate, so the lasso path spans the same range as the covariate paths. The grid is read
from treatment and covariates only, fixed once on the analysis sample before any split, and reused
at every layer (outer folds, selection folds, inner folds), as `ctmleGlmnet` reuses its `lambdas`.
A user grid (`lambdas=`) must be non-empty, finite, positive and strictly decreasing. Penalty 0 is
appended. The C-LASSO recommendation to start at the cross-validated penalty (Section 4.2) is a
user grid; the docs show it.

`CTMLESelection` gains `labels: tuple[str, ...]` (`"lambda=0.0123"`, `"lambda=0"`, or the learner's
class name with its index) and `final: int | None` (the final-step candidate; `None` when no final
step ran). `path[k]` holds the covariates with a nonzero coefficient in at least one fit that
produced candidate `k` on the analysis sample (lasso), or every covariate (learners).
`treatment_features` reads `path[final]` when `final` is set. `summary()` and `to_frame()` gain the
label column. `describe()` is unchanged in form ("C-TMLE lasso selected candidate 7 of 21 for ate").

### 1.3 Contract: base results and exact locators

| item | content | locator |
| --- | --- | --- |
| general template | candidates `g_n,delta` over an index set, ordered by empirical fit `d(delta) = P_n L1(g_n,delta)`; the most adaptive end is consistent for `g0`; a TMLE per candidate; cross-validation selects the index | van der Laan and Gruber (2010), Section 2.4, "A template for collaborative targeted MLEs" and its last paragraph, "Cross-validation to select number of iterations k" (PMC2898626) |
| ordering requirement | "empirical losses of `Qbar_n,k` and `g_n,k` are decreasing in k"; the last candidate consistent | Ju, Gruber et al. (2019), Section 4.1, Algorithm 1, step 2 (arXiv:1703.02237, PDF pp. 5-6). `ctmleGeneral` docs: "Estimate in the column with larger index should have smaller empirical loss"; `build_gn_seq` docs: "ordered by the model complexity, with the last one be a consistent estimator" |
| indexed construction rule | from the current initial `Q^k`, fluctuate with every remaining candidate, take the one with the smallest criterion; store every skipped candidate between the previous accepted index and this one as a fluctuation of `Q^k`; the accepted candidate's targeted fit becomes the next initial; drop every candidate up to and including it | C-LASSO Appendix A, Algorithm 1, steps 5-12 (arXiv:1706.10029, PDF p. 23); `construct_candidates_general` and `evaluate_candidates_general` (`R/functions_general.R` lines 1-230; argmin line 81; jump line 124; stop line 129); `construct_candidates_glmnet` and `evaluate_candidates_glmnet` (`R/functions_glmnet.R` lines 1-262; argmin line 184; jump line 253; stop line 256) |
| construction criterion and stop | `ctmle` scores each try by loss + `var(D*) * n_train / n` and stops when the best try does not improve the best score so far; the remaining candidates then fluctuate the last initial. The package uses its own selection `risk` (loss, plus `tr(Cov D*) + n mean(D*)^2` with `penalty=True`). On the full sample the two penalties agree to solver tolerance, because the two-column fluctuation solves both arm score equations, so `mean(D*)` is about 0. With `penalty=False` no try can exceed the current initial's loss, so the stop never binds, which is Algorithm 1 as printed | `R/functions_general.R` lines 60-75, 96-129 |
| C-TMLE1 final step (lasso only) | after the CV picks `lambda_ctmle`, fluctuate the selected targeted fit with each `g_lambda`, `lambda < lambda_ctmle`, and report the one with the smallest empirical loss. When no smaller penalty exists, report the selected candidate | C-LASSO Section 4.2 (PDF pp. 7-8) and Algorithm 1 steps 13-16 (p. 23); `R/ctmle_glmnet.R` lines 265-330 and 364. The package follows R, which fluctuates `Qstar_best` (the selected targeted fit). It uses the estimator's own loss; R uses `-logLik(glm)` of a binomial glm, which rounds a fractional outcome (declared difference for continuous outcomes) |
| lasso candidate | `beta_lambda = argmin (1/n) sum L(A_i, logit(beta W_i)) + lambda ||beta||_1` | C-LASSO Section 4.2 display (PDF p. 7); Ju, Chambaz and van der Laan (2018), Section 4.1 steps 1-2 (PDF p. 16); `glmnet` objective with `standardize=TRUE`, unpenalized intercept, weights normalized to mean 1 |
| declared learners | a SuperLearner library ordered by complexity, fitted per fold for the CV column and on the whole data for the full column | `R/build_gn_seq.R`; `R/ctmle_general.R`; `ctmle` README "Advanced topic: the general template of C-TMLE". Ju, Schwab and van der Laan (2019), Section 3.3.2, Algorithm 2 (arXiv:1707.05861v1, PDF pp. 10-11), uses the same template over truncation levels: a user can declare that sequence as learners |
| answer to the roadmap's fold question | a declared candidate is an unfitted learner. The package fits it on exactly the rows a covariate-set candidate uses: outer folds when cross-fitted; in each selection fold, inner out-of-fold fits for training rows and one full-training fit for validation rows. A pre-fitted array is refused (2.4), because it cannot be refit inside a selection fold, so its cross-validated risk would score a mechanism that saw the validation rows | `collaborative-tmle.md` "Selection folds are separate from nuisance cross-fitting" |
| why no interval (F18 kept) | Ju, Chambaz and van der Laan (2018) Theorem 1 (PDF p. 6) and Corollary 4 (Section 3.6, p. 15) give the influence function `D*(Q1, G0) + Delta(P1)` for their LASSO-C-TMLE under B1-B5 and C1-C4, which include a twice-differentiable path in the penalty and their own index rule. Lemma 2 (p. 6) makes `Delta(P1) = 0` only when the outcome regression is consistent with a product rate. Section 5.3 (p. 20): "Because Delta(P1) is difficult to estimate, we estimate (34) with the empirical variance of D*", anticipated, not shown, to be conservative; Section 5.4 (p. 21): even those intervals "fail to provide the wished coverage except when sample size n is large". C-LASSO Section 4.2 asserts asymptotic linearity and cites that work; it states no theorem. No source supplies a variance for a selected lasso index or a declared learner index. Both parts keep `working_mechanism_plugin` | F18 row "Ju et al. (2018), Lemma 2" is extended (checklist 9) |

Multi-arm, weights, cross-fitting and missing outcomes: the template (Section 2.4) is stated for any
index set of candidate mechanisms, and the shipped joint multi-arm selector, weighted loss, nested
folds and response-mechanism handling are reused unchanged. Only point estimates and diagnostics are
reported, so no limit theorem is needed and no natural-extension verdict row is added. The
multinomial lasso has no comparator; its solver is pinned against R `glmnet` (3.2).

### 1.4 Parity table

`ctmle` 0.1.2 at `18de559` and archived `ctmle3` 0.1.0 at `a4ea77b`:

| comparator feature | cleverly after X16 | status |
| --- | --- | --- |
| `ctmleDiscrete(preOrder=FALSE)` greedy | `strategy="greedy"` | shipped |
| `ctmleDiscrete(preOrder=TRUE, order=)` | `strategy="ordered", ordering=` | shipped |
| logistic and partial-correlation pre-orders (paper Algorithms 2, 3; `ctmle` needs `order=`) | `preorder=` | shipped, beyond `ctmle` |
| explicit covariate-set candidates | `strategy="discrete", candidates=` | shipped. The module docstring's claim "the analogue of `ctmleDiscrete` / `ctmleGlmnet`" is corrected: `ctmleGlmnet` maps to `lasso` |
| `ctmleGlmnet(ctmletype=1, lambdas=)` | `strategy="lasso", lambdas=` (default grid, terminal penalty 0, final step) | X16 (a) |
| `build_gn_seq(SL.library, folds)` + `ctmleGeneral(ctmletype=1, gn_candidates, gn_candidates_cv)` | `strategy="learners", treatment_candidates=` | X16 (b). Arrays refused (2.4) |
| `ctmleGlmnet(ctmletype=2)`: the path with an extra derivative clever covariate | none | out of X16. Proposed new row (5, Q1) |
| `ctmleGlmnet`/`ctmleGeneral(ctmletype=3)`: C-TMLE0 with `g1W`, `g1WPrev` (LASSO-PSEUDO-C-TMLE) | none | out of X16. Proposed new row (5, Q1) |
| `Wg=` (separate propensity covariates), every entry point | none | out of X16. Proposed X22 part (h) (5, Q2) |
| `patience=` | none | X22 (g), open |
| `stopFactor=` | the stop rule | not needed: `stopFactor` binds only when the best try is worse than the best score, where the stop rule already ends construction |
| `like_type`, `PEN`, `gbound`, `fluctuation`, `V`, `folds` | `loss`, `penalty` (published penalty, not R's), `g_bounds`, `fluctuation`, `selection_folds` (own split) | shipped, declared differences |
| `best_k`, `candidates`, `cv.res`, `detailed=TRUE` | `result.extra["ctmle"]`: `path`, `labels`, `cv_risk`, `selected`, `final` | X16 extends |
| `var.psi`, `CI`, `pvalue` | `plugin_std_error`, `plugin_interval` (F18). For `ctmleGlmnet` type 1, `var.psi` is the plain `var(D*)/n` of the final step, so `plugin_std_error` is the same quantity. `logistic_plugin` stays for covariate-set paths | shipped; refusals for (a), (b) |
| `ctmle3` `LF_oat` | `strategy="oat"` | shipped (X17). Not a candidate sequence. `ctmle3` ships no other sequence |

Recorded `ctmle` quirks that the package does not reproduce (declared in docs and study README):
`cv_general` discards supplied `folds` and redraws them (`R/functions_general.R` line 287);
`evaluate_candidates_glmnet` refits `glmnet` on every row, validation rows included, inside the CV
(`R/functions_glmnet.R` line 24); `glmnet` `predict(s=)` interpolates between path points;
`evaluate_candidates_general` matches the next accepted candidate by squared distance `< 1e-5`
(line 209), not by index; the `calc_varIC(ICg=TRUE)` term in both general paths passes only the
first column of `Wg` (`X[test_set, 2]`, line 198 and `functions_glmnet.R` line 75); `ctmleGlmnet`
type 1 has no branch for a selected last penalty (`lambdas_remain` is empty at line 270).

### 1.5 Definition of done

- (a) and (b) ship with the API, messages and status above; every shipped strategy is
  bit-identical on the pin set of step 0.
- The R witness fixture (3.2) passes at its declared tolerances; the nonzero witnesses and
  mutation controls of 3.3 exist and each mutation was run once and failed.
- The registered study (3.4) is declared before its run, run once, last, and published under
  `reporting` with every red cell owned.
- Docs, roadmap, prose ledger, `nox -s docs`, ruff, mypy and the fast suite pass (step 9).
- X16 leaves the roadmap; F18 names the new strategies; any approved new row is added.

---

## 2. Design

### 2.1 Files

| file | change |
| --- | --- |
| `src/cleverly/learners/_l1_logistic.py` (new, private) | `L1Logistic(penalty=..., weights-aware, binomial/multinomial)` sklearn-compatible classifier; `penalty_path(X, A, w, lambdas)` with warm starts; `default_penalty_grid(X, A, w)`. Solver: smooth split form `beta = beta+ - beta-`, `beta+- >= 0`, scipy L-BFGS-B, or coordinate descent. Contract: KKT residual `< 1e-8` at every penalty (3.3 W6). No new dependency |
| `src/cleverly/estimators/ctmle.py` | strategies, validation, `_Selector` generalization (2.2), indexed construction (2.3), final step, status set, `CTMLESelection` fields, refusal fragments, module and class docstrings ("Three ways" becomes five) |
| `src/cleverly/_inference_status.py` | `working_mechanism_plugin` reason names the five selector paths |
| `src/cleverly/methods.py` | `CollaborativeTMLEMethod.lambdas`, `.treatment_candidates` (store as the learner fields of `ModelSpec` are stored), docs, `estimator_kwargs` |
| `tests/canonical/ctmle_sequence_witness/` (new) | R witness fixture (3.2) |
| `tests/canonical/ctmle_sequences/`, `tests/studies/canonical_ctmle_sequences.py`, `tests/studies/ctmle_sequence_properties.py` (new) | the registered study (3.4) |
| `tests/unit/test_ctmle_candidate_sequences.py` (new), `tests/e2e/test_ctmle.py`, `tests/unit/test_ctmle.py`, `tests/unit/test_selector_path_inference_reach.py`, `tests/unit/test_capability_row_predicates.py`, other strategy sweeps (grep `"greedy", "ordered"`) | tests |

### 2.2 `_Selector` generalization (no behaviour change for shipped strategies)

- A candidate is identified by a key, not by a covariate tuple: `("cov", names)` for the shipped
  paths, `("lasso", k)` and `("learner", k)` for the new ones. `propensity()` caches on
  `(tag, key)`. `_fit_propensity_with` gains a branch per kind; every kind reuses the three existing
  fold branches (`train_folds`/`train_mask`, cross-fitted `base.folds`, `train` rows).
- Lasso candidates of one fit come from one warm-started `penalty_path` per training set (one per
  outer fold, per inner fold, per full-training set), cached per tag, not one solve per candidate.
- `build_path` dispatches `lasso` and `learners` to `_indexed_path(rows, train, tag, keys)`.
- Step 0 records pins (estimate, `cv_risk`, `selected`, `n_steps` of greedy, ordered, discrete,
  admitted-discrete and both `oat` designs on fixed seeds, binary and three-arm, in sample and
  cross-fitted). The refactor must reproduce them bit-for-bit locally and to `rtol=1e-12` in CI.

### 2.3 Indexed construction (pure function, the exactness seam)

`_indexed_path(initial, propensities: Sequence[Propensity], rows, criterion) -> list[_Candidate]`,
callable on arrays without learners (the R fixture test feeds it R's arrays):

```
current_initial = initial; best_score = inf; start = 0; accepted = []
while start < K:
    tries = [fluctuate(current_initial, g_j) for j in start..K-1]   # criterion on `rows`
    j* = first argmin (NaN -> inf)
    if score(j*) > best_score: break                                  # stop rule
    best_score = score(j*); accepted.append(j*)
    record candidates start..j* as fluctuations of current_initial      # skipped + accepted
    current_initial = targeted fit of j*;  start = j* + 1
record candidates start..K-1 as fluctuations of current_initial          # after a stop
n_steps[k] = 1 + number of accepted indices before k
```

Candidate `k` is always position `k`, so every selection fold's path has length `K` and the CV picks
a penalty or a learner index, as `cv_glmnet`/`cv_general` do. The lasso final step runs on the
analysis sample after selection only, never inside the CV, and it sets `final`; the reported
`nuisance.propensity` is then `g_final` and `targeting_outcome` the final fluctuation, and the
shipped pooled continuation runs from it (epsilon about 0).

### 2.4 Refusals and messages (exact text)

| trigger | type | message |
| --- | --- | --- |
| unknown strategy | `ValueError` | `strategy must be 'greedy', 'ordered', 'discrete', 'lasso', 'learners' or 'oat'; got {strategy!r}` |
| `lambdas=` off `lasso` | `ValueError` | `lambdas= only applies to strategy='lasso', not {strategy!r}` |
| `treatment_candidates=` off `learners` | `ValueError` | `treatment_candidates= only applies to strategy='learners', not {strategy!r}` |
| bad grid | `ValueError` | `lambdas must be a non-empty sequence of finite positive penalties in strictly decreasing order; got {list!r}. The path appends the unpenalized fit, penalty 0, as its last candidate.` |
| empty learner list | `ValueError` | `strategy='learners' needs at least one declared candidate in treatment_candidates=. The path ends at treatment_learner on every covariate, so with no declared candidate it is the ordinary TMLE. Fit TMLE for that.` |
| an array, Series or DataFrame in `treatment_candidates` | `CapabilityError` | `treatment_candidates= takes unfitted learners, and entry {i} is a {type}. A propensity array fitted outside this fit cannot be refit inside each selection fold, so its cross-validated risk would score a mechanism that saw the validation rows. Pass the learner that produced it.` |
| `logistic_plugin` on `lasso` | `CapabilityError` | scope sentence + `This fit used strategy='lasso', which fits an L1-penalized logistic path rather than one logistic model on a covariate set. R ctmleGlmnet type 1 reports the plain D* variance, which plugin_std_error gives.` |
| `logistic_plugin` on `learners` | `CapabilityError` | scope sentence + `This fit used strategy='learners', which fits declared learners rather than one logistic model on a covariate set.` |
| `ci`, `pvalue`, `std_error` | `CapabilityError` | the `working_mechanism_plugin` reason, first sentence now `The greedy, ordered, discrete, lasso and learners collaborative paths report no confidence interval, no p-value and no standard error.` |

`treatment_learner` stays the missingness fallback under `lasso`; the docs say the lasso candidates
do not use it. Under `learners` it is the terminal candidate. A learner `Pipeline` that selects
columns is allowed. `declares_full_adjustment_only` stays `discrete`-only; no new admitted fit.

---

## 3. Evidence

### 3.1 Bit-identity

Step 0 pins (2.2). No registered study result can move, so no existing study is regenerated. The
selector study modules are not edited; if a helper is shared, Python module hashes are ungated.

### 3.2 R witness fixture (exactness pairing; not a registered study)

`tests/canonical/ctmle_sequence_witness/`, the `ctmle_logistic_plugin` pattern: `regenerate.py`,
`witness.R`, `inputs.csv`, outputs, `manifest.json` (image id, file hashes, `glmnet`/`SuperLearner`
versions), `README.md`. Image `cleverly-ctmle-reference:18de559` from the unchanged
`tests/canonical/ctmle_selector/Dockerfile`, runner mounted.

Inputs: one sample (n = 1,000, p = 6, a law with an instrument, two confounders, one outcome-only
covariate and two noise columns), the GLM `Q0W`, `Q1W` (all values in `[0.005, 0.995]`, so R's
`alpha` bound is a no-op; the package side uses a shrink that is a no-op, `alpha=1.0` if accepted,
else a test seam), a five-fold assignment, a three-arm treatment column and weights. `regenerate.py`
selects the seed by a declared search and asserts the witnesses W1-W3 below, so a regeneration
that loses them fails.

| R call | output | package test | tolerance |
| --- | --- | --- | --- |
| `glmnet(x, A, "binomial", lambda=grid, thresh=1e-14)`; `predict(type="response")` | `g_lasso.csv`, `glmnet(x, A)$lambda[1]` | `penalty_path` predictions; `default_penalty_grid()[0]` equals R's first default penalty | 1e-7; 1e-10 |
| the same with `weights=w`; and `family="multinomial"` on `A3` | `g_weighted.csv`, `g_multinomial.csv` | the weighted and multinomial paths | 1e-7 |
| `ctmleGeneral(..., gn_candidates = G_aug, ctmletype=1, family="binomial", like_type="loglik", gbound=0.025, PEN=FALSE, detailed=TRUE)`, `G_aug = cbind(G, g_glm_full)` | accepted indices (`candidates$candidates$gns` matched to columns), `results.all$est`, `results.all$likelihood` | `_indexed_path` on the same arrays, `penalty=True`, `loss="loglik"`: accepted indices equal; estimates and losses | exact; 1e-6 |
| `ctmleGlmnet(..., lambdas=grid on glmnet's default path, ctmletype=1, folds=fixture folds, PEN=FALSE, detailed=TRUE)` | `best_k`, final `est`, `results.all$est`, accepted penalties | `_indexed_path` on `g_lasso` + the final step at R's `best_k` | declared after measuring the default-`thresh` versus `1e-14` gap: 10 x the measured maximum, written to the README before the comparison runs |

The package's own CV is not compared to R (it refits every candidate and the outcome inside each
selection fold; R does not), so the fixture is construction and final-step exactness only.

### 3.3 Witnesses and mutation controls (unit and e2e)

Nonzero witnesses (each fails if its component is removed):

| id | witness |
| --- | --- |
| W1 | the fixture's path accepts at least two candidates and skips at least one (a jump wider than one index), so a rule that accepts every candidate or never updates the initial fails |
| W2 | the stop rule binds on the fixture (penalized), and at least one candidate is recorded after the stop |
| W3 | the final step picks `final != selected`, and the final estimate differs from the selected candidate's by more than 1e-4 |
| W4 | path ends: the last lasso candidate equals an independent unpenalized logistic fit on every covariate (1e-8); the first candidate under the default grid equals the intercept-only mechanism bit-for-bit; the last learners candidate equals `treatment_learner`'s own fit bit-for-bit. Binary and three-arm |
| W5 | forced selection (e2e, the `TestSelectionIsForcedWhenTheOutcomeModelCannotHelp` pattern) for both strategies: constant outcome learner, instrument law, three seeds at n = 1,500; the selected mechanism includes the confounder and is never intercept-only; a do-nothing selector's MAE is at least 5 times larger |
| W6 | KKT residual `< 1e-8` at every penalty, active and inactive coordinates, weighted and multinomial |
| W7 | row-identity spy learners: under `learners` and `lasso`, no selection-validation row reaches a fit that scores it, and no training row reaches the model that predicts it |
| W8 | order matters: swapping two declared learners changes the path on a law where they differ |

Mutation controls (run once each, serially, from a hash-verified backup; record outcomes in the
progress file): reverse the candidate order inside `_indexed_path` (fails W1 and the fixture); accept
every candidate (fails W1); never update the initial (fails W1); drop the stop rule (fails W2); drop
the final step (fails W3); drop the terminal append (fails W4); penalize the intercept or skip
standardization (fails the `glmnet` comparison); fit candidates on all rows inside the CV (fails W7);
remove `lasso`/`learners` from `CTMLE_SELECTOR_STRATEGIES` (fails the status test, which must then
see `generated_design_plugin`).

Status and refusal tests: every message of 2.4; `plugin_std_error` present; the five derived
operations refuse; `logistic_plugin` refusals; save/load round trip of both strategies;
`CollaborativeTMLEMethod` round trip; the `random_common_cause` refit includes the added covariate.

### 3.4 Registered study `canonical-ctmle-sequences`

| item | declaration |
| --- | --- |
| record | name `C-TMLE candidate sequences`; slug `canonical-ctmle-sequences`; page `docs/technical-reference/method-evidence/c-tmle-candidate-sequences.md`; implementation `cleverly-ctmle-sequences`; reference `r-ctmle`; `Margins()` defaults; `publication_policy="reporting"`, declared before the run |
| reference | `ctmle` 0.1.2 at `18de559`; image from `tests/canonical/ctmle_selector` (context, unchanged Dockerfile); `Reference(mount_runner=True, build_context=..., runner_root=tests/canonical/ctmle_sequences, runner="run_ctmle_sequences.R", extra_files=("lambdas.csv",))` |
| law and truth | the selector study's binary law (`scenario_dgp("binary")`, W1-W3), exact ATE from `truth_for`; own datasets through `draw_replicate` on this record, new `SEED` (20261601 unless the collision test objects) |
| primary scenarios | `binary_lasso` and `binary_learners`, estimand `ate`, n = 2,000, 800 replicates each (the selector study's budget) |
| `binary_lasso` | package: `strategy="lasso", lambdas=STUDY_LAMBDAS`, `LogisticRegression(C=1e6)` outcome, in sample, `selection_folds=5`, `selection_inner_folds=2`, `penalty=False`, `g_bounds=(0.025, 0.975)`, unstratified folds (assert as `assert_unstratified_selection`). R: `ctmleGlmnet(lambdas=c(STUDY_LAMBDAS, 0), ctmletype=1, family="binomial", like_type="loglik", gbound=0.025, PEN=FALSE, V=5, folds=` the package's selection folds`)`, GLM `Q` as `run_ctmle.R` |
| `binary_learners` | package: `strategy="learners", treatment_candidates=[L1Logistic(l) for l in LEARNER_LAMBDAS]` (4 penalties), terminal `LogisticRegression(C=1e6)`. R: `set.seed(s); folds_R <- by(sample(1:n, n), rep(1:5, length = n), list)`; `build_gn_seq` with the README's `SL.glmnet_new` wrappers at the same 4 penalties plus `SL.glm`, on `folds_R`; `set.seed(s)`; `ctmleGeneral(..., folds=folds_R)`. `cv_general` then redraws exactly `folds_R` (no RNG call precedes it; the implementer verifies once with `trace` and records it), so R's CV column and R's split agree. The two sides use different splits, a declared difference |
| grid | `lambdas.csv`, read by both sides: 20 log-spaced penalties from `top` down to `top/100`, with `top = 0.8 x` the 1st percentile of `lambda_max` over 50 design draws, so no penalty reproduces the intercept-only column (avoids R's `< 1e-5` matching quirk); `LEARNER_LAMBDAS` = grid entries 4, 8, 12, 16. Computed in the pre-run design test and committed with the declaration |
| primary rows | `REPLICATE_COLUMNS`; `std_error`/`ci_*` are the plug-in diagnostic (`reported_inference`), as in the selector study; R `initial_estimate` is the nonzero targeting witness |
| primary verdicts | framework defaults: bias equivalence (0.25 SD), plug-in coverage floor 0.90 and SE-ratio sanity 0.8-1.2 per implementation; paired mean difference 0.15 SD, RMSE ratio 1.10, coverage difference -0.025, calibration excess 0.05 |
| property cells (cross-fitted, bounded twins via `bounded_twin`, `q_bounds`, unstratified, `n_folds=5`, `selection_folds=3`, inner 2) | `double_robustness/lasso_outcome_correct` (linear law, `LinearRegression`, n 700, 1,200 reps, positive); `double_robustness/lasso_treatment_correct` (`DummyRegressor`, n 2,000, 1,200, positive); `learners_outcome_correct`, `learners_treatment_correct` (same sizes); `double_robustness/both_wrong` (control: `discrete` `((),)`, `DummyRegressor`, n 700, 1,200; must be discriminated); `selector_necessity/lasso_collaborative`, `selector_necessity/learners_collaborative` (instrument law, `DummyRegressor`, n 1,500, 800, positive) with `selector_necessity/empty_control` (control, same seed block) and the joint clause RMSE ratio `<= 0.50` for each collaborative cell; `multi_arm/lasso_treatment_correct` (three-arm law of the multi-arm selector properties, multinomial lasso, `DummyRegressor`, n 2,000, 1,200, positive) with `multi_arm/empty_control` (control). Seed block 16_100-16_400 (confirm unused) |
| no rejection cells | the study has no type-I or power cell: no test is licensed on these paths, and the selector studies already measure the diagnostic's size. The power-cell sizing rule is therefore not triggered. If the review adds a rejection cell, it needs a power cell whose exact-law power, from the declared contrast, efficiency SD and n, is computed in the pre-run design test and reaches the floor before the declaration commit |
| MC error | primary: bias SE about 0.0216/sqrt(800) = 7.6e-4 against a margin of 0.0054; coverage 99% half-width about 0.020 against the 0.90 floor; paired SE about 2e-4 against a margin of 0.0032. Properties: 99% bias half-width about 0.074 SD (1,200 reps) and 0.091 SD (800) against 0.25 SD |
| failure rule | any failed or dropped replication, non-finite estimate, or R error fails the run (framework). One declared adapter exception: `ctmleGlmnet` type 1 errors when `best_k` is the last penalty (empty `lambdas_remain`, `R/ctmle_glmnet.R` line 270). The smoke run probes it. If it errors, the runner catches only that error, rebuilds R's own pieces with `ctmle:::stage2_glmnet` and `ctmle:::cv_glmnet` on the same `Qinit` (the preamble of `R/ctmle_glmnet.R` copied verbatim, cited by line), checks that `best_k` is the last index, and reports `results.all$est[best_k]` with `varIC_origscale/n`, which is the package's own rule. The count goes into the README and a `claims.py` quantity |
| red-cell policy (declared before the run) | reporting. Coverage, SE and `selector_necessity` red cells are owned by `F18` (its acceptance text names this study, as for the two selector studies). A red paired row or a red double-robustness positive cell gets a standing-record owner `X16-sequence-reading` with a declared diagnostic that reads the committed rows once, added in the same PR before merge. Budgets, margins, laws and sizes never move after a verdict is seen |
| budget | measured on the disposable smoke (10 reps per cell, n as declared) and written into the declaration. Expected about 15-25 CPU-hours (property fits about 3-8 s each, about 7,200 non-control fits; primary about 1,600 package fits and 1,600 R fits). If the smoke projects more than 40 CPU-hours, shrink the grid size before the declaration commit, never the replicates or margins. Python and R phases never run concurrently; no fast suite beside it |
| run | after every input settles (step 8), once, from a pushed `agent/beta-x16` HEAD (run guard) |

---

## 4. Checklist

0. After X17 and X29 merge: `git merge origin/main` into `agent/beta-x16`; re-read `ctmle.py`
   (`_inference_status`, `_validate_ctmle_settings`, `_selector_only_overrides`, `oat_design`);
   re-check that no other row took the new-row ID of Q1; baseline fast suite; write the pin set of
   2.2 from unedited code.
1. `_l1_logistic.py` with W6 tests. Build the witness fixture (3.2) with Docker; commit LF bytes;
   verify hashes as LF.
2. `_Selector` generalization; pins reproduce bit-for-bit.
3. `_indexed_path`, the final step, `lasso`, `learners`, default grid, validation and messages (2.4),
   `CTMLESelection` fields, `summary`/`to_frame`, status set and reason text, `logistic_plugin`
   fragments, `CollaborativeTMLEMethod`.
4. Fixture tests, W1-W8, status/refusal/round-trip tests, updated strategy sweeps. Run the
   mutation list serially from a hash-verified backup; record results.
5. Study modules, R runner, `lambdas.csv` design test, registry entry, `descriptions.py` keys,
   empty generated blocks on the new page. Disposable smoke outside the artifact dir; probe the
   `ctmleGlmnet` last-penalty error and the `cv_general` RNG claim; measure the budget.
6. Declaration commit: grid, cells, sizes, seeds, budget, policy and owners (3.4). Push
   `agent/beta-x16`.
7. Docs (all STE): `collaborative-tmle.md` (algorithm table: the indexed rule; Variations rows;
   the 1.3 contract table; the F18 paragraph; the evidence table row), `scope-and-refusals.md`
   (CTMLE `ci` row names five strategies; new rows for the array and `logistic_plugin` refusals),
   `inference.md` status row, `references.md` (locators of 1.3 for van der Laan and Gruber 2010
   Section 2.4; Ju, Wyss et al. Section 4.2 and Appendix A; Ju, Chambaz and van der Laan Theorem 1,
   Lemma 2, Corollary 4, Sections 4.1 and 5.3; Ju, Schwab and van der Laan Section 3.3.2),
   `user-guide/methods-learners.md`, `technical-reference/index.md` row,
   `method-benchmarking.md` survey (ctmle entry points), `CTMLE` and module docstrings
   (numpydoc `name : type`; `CollaborativeTMLEMethod` is on the example spine: keep its example
   fast).
8. Run the study once (`python -m tests.canonical.ctmle_sequences.regenerate`). Then the evidence
   page (generated blocks via `python -m tests.studies.evidence.document`, measured values through
   `claims.py`), `evidence.md`, `validation-grid.md` row, red-cell ledger
   (`python -m tests.studies.evidence.red_cells`), owners table.
9. Roadmap: delete the X16 grid row and section; F18 first paragraph and `working_mechanism_plugin`
   wording name the five paths; F18 sources row "Ju et al. (2018)" adds "Corollary 4 gives the
   LASSO-C-TMLE expansion with an unestimated term Delta(P1), zero only under a consistent outcome
   regression"; F18 acceptance names this study's `selector_necessity` cells; add the rows the
   orchestrator approves (Q1, Q2); fix every cross-reference to `#x16-...`. Then
   `ruff format .`, `ruff check .`, mypy, `pytest -q -n auto --dist loadgroup`,
   `python -m tests.prose`, review, `--update`, judge `tests/prose-report.md`, `nox -s docs`.
10. `git merge origin/main`; rerun the fast suite; PR; `gh pr view --json mergeable` is
    `MERGEABLE`.

---

## 5. Risks and open questions (proposed decisions)

| id | question | proposed decision |
| --- | --- | --- |
| Q1 | `ctmletype` 2 and 3 (derivative clever covariate; C-TMLE0) are `ctmle` features | out of X16: they change the fluctuation submodel, not the candidate sequence. Open one new beta row right after X16 (next unused X ID, re-checked at step 0): "C-TMLE with a derivative clever covariate", sources Ju, Chambaz and van der Laan (2018) Section 4.2 and C-LASSO Appendix B, comparator `ctmleGlmnet`/`ctmleGeneral` types 2 and 3, point plus diagnostic |
| Q2 | `Wg=` separate propensity covariates | add X22 part (h), "propensity covariate subset", default bit-identical. It changes what "the full model" means for every strategy and for X18 (j), so it does not belong here |
| Q3 | public L1 learner | keep `L1Logistic` private. The study imports it; users can pass any sklearn classifier as a candidate |
| Q4 | default grid start | `lambda_max` (intercept-only), not the cross-validated penalty: no hidden inner CV, and the path spans the same range as the covariate paths. The docs show the `lambdas=` recipe from a CV penalty |
| Q5 | paired construction differs: `penalty=False` versus `PEN=FALSE` with R's always-on construction penalty | keep the selector study's declared convention; the fixture checks the penalized construction exactly |
| Q6 | SL-C-TMLE (Ju et al. 2019, Algorithm 4: one CV over several pre-orders) | out: not a comparator feature and no shipped refusal; no row |
| R1 | runtime: indexed construction is `O(K^2)` fluctuations per layer at worst | warm-started paths, cache per tag, smoke-measured budget; the study grid is 21 candidates |
| R2 | L1 solver precision or speed at large `p` | KKT contract and the `glmnet` fixture; coordinate descent if L-BFGS-B is slow |
| R3 | merge conflicts with X17 in `ctmle.py` and `_inference_status.py` | start after X17 and X29 merge; pins first |
| R4 | `selector_necessity` cells may be red, as in both selector studies (standardized bias 0.217 there, margin 0.25) | declared F18 ownership before the run (3.4) |
| R5 | `ctmleGlmnet` crash at a selected last penalty | the declared adapter of 3.4, probed on the smoke |

## Orchestrator decisions (2026-10-07)
- Q1: prefer including ctmleGlmnet types 2 and 3 (derivative covariate, C-TMLE0) in X16 if they reuse the same indexed construction and the same R witness; the reviewer decides feasibility. Open a new beta row right after X16 only if they are not cheap.
- Q2 (Wg= -> X22 part (h)), Q3 (L1 learner private), Q4 (grid starts at lambda_max): accepted.
