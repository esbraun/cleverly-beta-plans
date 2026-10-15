# X45 implementation review (branch `claude/project-thread-0ivfrf`, c5c7c77..a0a98cd over 1dd77126)

Reviewer: Opus, read-only. Scope: `src/cleverly/longitudinal/gformula.py`, the
`ParametricGFormula` wiring in `estimator.py`, `regimen.py`, `sequential.py`, `methods.py`,
`study.py`, `assessment.py`, `validation/longitudinal.py`, and `tests/unit/test_parametric_gformula.py`,
against plan rev 2.1 (R2.1-R2.8 override rev 1), the plan review, `X45-sources.md` and
`reviews/x45/mutations.md`. Study files under `tests/studies/` were not reviewed.

**Verdict: approve after one blocker.** The estimator, the stacked curve, the Monte Carlo term
and the draws are correct. I checked each against the plan and against my own numerical runs
(section 2). The blocker is a silent substitution: a declared treatment mechanism is ignored on
a tilt or MTP node, and the summary then states the opposite. The should-fix items are evidence
gaps and result size. Fix them before the PR. None of them moves an estimate that the witnesses
cover.

| severity | count |
| --- | --- |
| BLOCKER | 1 |
| SHOULD-FIX | 5 |
| NIT | 11 |

## 1. Verified against the plan

| item | where | verdict |
| --- | --- | --- |
| Philox4x32-10 block function | `gformula.py:126-164` | matches the three Random123 known answers. I re-ran them: `6627e8d5 e169c58d bc57ac4c 9b00dbd8`, `408f276d ...`, `d16cfe09 ...`. Counter = (unit, copy, node<<16 \| column, stream), key = 64-bit seed. 53-bit uniform on the open interval |
| inverse-CDF draws only | `_draw_covariate`, `_categorical`, `_tilted`, `_modified` | Bernoulli `U < p`, categorical cumulative sum, Gaussian `mu + sigma * ndtri(U)`. Draw consumption does not depend on theta. Natural treatment, policy/tilt and MTP branch draws take columns 60001, 60000 and 60002, so they never collide with a covariate position |
| common random numbers | every `_Simulator` keys on (seed, stream) only | regimens share uniforms. Stream 0 drives phi-hat, stream 1 drives D and the copy variances |
| covariate typing | `resolve_covariates` | only `{0,1}` is inferred; other undeclared columns at nodes 2..T are refused before any learner with `INVALID_DECLARATION` (RefusalReason has no `INVALID_REQUEST`, so the plan's name was wrong, not the code). One-hot groups are validated and drawn once. Declared categoricals, node 1 included, enter designs as drop-first indicators (`write_variable` -> `arm_indicators`) |
| fit rows | `fit_models` | covariates and natural treatment: uncensored and event-free through t-1. Hazards: uncensored through t and event-free through t-1. Outcome: uncensored through T. Matches R2.3 |
| absent classes | `FittedModel.class_probabilities`, `class_jacobian`; `GLM.score_contributions` | a node whose fit rows hold classes {0, 2} fits a binomial GLM whose `classes_` maps the raw codes, so scores, Jacobians and probabilities agree. A one-class response is a constant and leaves the stack |
| node 1 | `_Simulator.__init__`, `_modified` | node-1 covariates are each unit's observed values. An MTP takes the observed A1 as natural; `treatment:1` is fitted only for a tilt (`gformula.py:1185`) |
| outcome functional | `_Functional` | end of study: the predicted mean at T, never a drawn outcome. Survival/competing: `F_j(k) = sum_{t<=k} S(t-1) h_jt` from a baseline-category multinomial hazard. I re-derived the hazard pathwise derivative: the tail term `S(t-1) prod_{t<s<u}(1 - H_s) h_ju * dp_0` matches `tails` and `jacobian[:, 0]` |
| score-function D | `_simulate_plan` stream-1 loop | leave-one-copy-out baseline `(m f - total)/(m-1)` is correct. Tilt score `x(a - q)` with `q = expit(eta + log delta)` is the score of the tilted law. Gaussian `x r / sigma^2` and `(r^2 - sigma^2)/(2 sigma^4)` are correct |
| stacked curve | `FittedModel.projection`, `run_gformula` | the unscaled Gaussian score and information cancel in `M^-1 S`; the variance row is `w (r^2 - sigma^2) / mass` with the MLE divisor, so the cross block is exactly 0. The outer term is `w/w_bar (phi_hat - psi_hat)` |
| Monte Carlo share | `monte_carlo_share` | `sum (w/w_bar)^2 var_1(f)/m / sum curve^2`, with cluster sums in the denominator and paired copies for a contrast. The units are independent given the data, so the numerator stays a unit sum under clustering. That is correct |
| fixed dose | `has_fixed_dose`, `_record_support`, `_report` | accepted only for a number at a continuous node (`regimen.py` `allow_fixed_dose`). `model_reliance` is always set, the support rows report the weighted off-support share of simulated histories and the window share, and the dose models are fitted but not stacked |
| aliased extrapolation | `_span`, `_refuse_aliased` | run on every covariate, natural-treatment, outcome and hazard design of stream 0 (see N2) |
| status | `_simulated_parametric`, `ModelBook.parametric` | every stacked model (covariates, outcome or hazards, tilt or MTP treatment) a GLM or a constant -> `influence_curve`; else `adaptive_baseline_plugin` with the non-GLM blocks dropped from the diagnostic curve. A non-GLM learner for a Gaussian covariate or a continuous natural treatment is refused |
| default outcome family | `fit_models` `outcome_family`, `ParametricGFormula._refuse_design` | `_declared_outcome=None` fits `GLM(family="binomial")` only when `data.family == "binomial"`, and `resolve_family` gives that only for a 0/1 outcome. A continuous outcome in [0, 1] is Gaussian. A declared `GLM()` (auto) on a continuous outcome with no `q_bounds` raises `GCOMP_SCALE_REFUSAL` exactly as X41 does. Safe |
| refusals | estimator `_refuse_design`, `__init__` | cross-fit, MSM, fluctuation settings, pseudo learner, RR tilt, untyped covariate, unused learner, GLM family override, repeated outcome (X71): all are raised before any learner, and each has a test with a `NeverFit` learner where it applies |

## 2. Independent numerical checks (scripts in the reviewer's scratchpad, not committed)

| check | setup | result |
| --- | --- | --- |
| Monte Carlo variance against the reported share | law B with a strong L2 effect, n = 300, 120 seeds per `n_draws`, `n_derivative_draws = 20`. The across-seed variance of psi-hat compared with the mean of `se^2 * share` | m = 1: always 5.42e-4 (+-0.70) vs 4.84e-4; never 4.05e-4 (+-0.52) vs 4.48e-4; contrast 5.06e-4 (+-0.66) vs 4.43e-4. m = 3: 1.31e-4 (+-0.17) vs 1.61e-4; 1.12e-4 (+-0.15) vs 1.49e-4; 1.20e-4 (+-0.16) vs 1.48e-4. Every row is within 2 SE, for levels and for the paired contrast |
| end-to-end Gateaux derivative of the production estimator | W ~ N, binary A1, Gaussian L2 (declared normal), binary A2, logistic Y with a 1.5 slope on L2. Non-uniform weights, n = 120, `n_draws = n_derivative_draws = 1500`. Full refits at `w_i (1 +- 1e-5)` with a fixed seed: the Gaussian draws are smooth in theta, so the central difference is the pathwise derivative of stream 0 | over 12 units the largest absolute difference from the production curve is 0.0056, against a curve SD of 0.52. This is the expected Monte Carlo gap between the score-function D-hat and the pathwise derivative. The run covers the Gaussian mean and variance scores, the weights and the outer term |
| Philox known answers | the three Random123 vectors | exact |
| extra mutations (copy of the tree, one at a time, full test file) | see table below | 6 killed, 1 survived |

| extra mutation | verdict | killer |
| --- | --- | --- |
| contrast share ignores the reference copies | KILLED | `TestExactLaws::test_w1...[binary]`, `[competing]`. Incidental: the contrast's 4 Monte Carlo SE band moves |
| draw order reversed in the simulation only, fit order kept (the plan's R2.5 row, absent from mutations.md) | KILLED | `TestOrderAndNodeOne` |
| Gaussian covariate draw uses sigma^2 as the SD | KILLED | `TestProductionLawR` |
| categorical covariate written as one ordinal code | KILLED | `TestProductionLawR` |
| sign of the survival tail term flipped | KILLED | `TestSurvivalAndCompetingRisks::test_the_production_terms...[1]` |
| off-support share unweighted and rescaled | KILLED | `TestFixedDose` |
| support window share uses sigma^2 for the SD | **SURVIVED** | none (S3) |

Targeted runs: `tests/unit/test_parametric_gformula.py` (91 passed, 24 s at `-n 2`),
`test_repeated_outcome_subclasses.py`, `test_documentation_api.py`, `test_estimator_contract.py`,
`test_documentation_prose.py`, `test_capability_row_sweep.py` (517 passed), the three new doctests.
Ruff check and format are clean on the changed files.

## 3. Findings

### BLOCKER

**B1. A declared treatment mechanism is ignored at a tilt or MTP node, and the summary says it
was used.** `gformula.py:1178-1214` (`fit_models` treatment block) always fits a GLM for every
tilt node and every MTP node >= 2. Nothing in `gformula.py` reads `treatment_probabilities`. I
ran law B with `Incremental(2.0)` and with
`treatment_probabilities={"A1": {0: .5, 1: .5}, "A2": {0: .7, 1: .3}}`. Both fits return
psi = 0.594043, both stack `treatment:1` and `treatment:2`, and both report `influence_curve`. The
summary of the second fit also prints "known factors (declared, no learner): A1, A2". That is
false for this estimator. When the declared law is not main-terms logistic in the history, the
fitted g is misspecified, and the tilt targets a different q. CLAUDE.md forbids this silent
substitution of a convenient approximation.
*Remediation:* in `ParametricGFormula._refuse_design` (`estimator.py:6209`), refuse before any
learner when a tilt node, or an MTP node >= 2, has a declared treatment factor. Use
`INVALID_DECLARATION` or `IMPLEMENTATION_GAP` with a roadmap id, and say that the g-formula draws
the natural treatment from a fitted model. The alternative is to honour the declared factor: draw
from it, and keep `treatment:t` out of the stack (a known q has no parameter). Add a `NeverFit`
refusal test, or an exact test against `phi_t` with the declared g.

### SHOULD-FIX

**S1. `FitSimulation.copy_values` makes the result grow with n x m_d x cells.**
`gformula.py:2118-2123` stores a `(n, n_derivative_draws)` array on every `RegimenFit`, and
`result.save()` pickles it. On a survival curve with 20 horizons, 2 causes and 3 regimens at
n = 10^5 and m_d = 10, that is 1.2e8 floats (about 1 GB). Only `monte_carlo_share` reads the
array.
*Remediation:* compute the shares inside `run_gformula`, or in `_finish` before it returns. Then
replace `copy_values` with the per-unit variance of each level and of each reference contrast, or
drop it. Keep the `TestClusterMonteCarloShare` reconstruction working through the stored variances.

**S2. No test checks the reported Monte Carlo share against the actual simulation variance.**
`TestClusterMonteCarloShare` (`test_parametric_gformula.py:613-640`) restates the formula of
`monte_carlo_share`. W4 checks the copy variance against the exact sigma_i^2, not the share
against what the estimate actually does across seeds. The share is the declared Monte Carlo
error that the roadmap acceptance names, and it drives the warning.
*Remediation:* add the check of section 2 in a cheap form: law B, n = 300, `n_draws = 1`, about
60 seeds. Assert that `var(psi-hat across seeds)` equals `mean(se^2 * share)` within 4 of its
SEs, for one level and for one contrast. It ran in under a minute per `n_draws` here. Mark it
slow if the fast tier cannot carry it.

**S3. The support window share is not tested.** The mutation "window uses sigma^2" survived.
`TestFixedDose::test_the_simulated_estimate_and_the_support_diagnostic`
(`test_parametric_gformula.py:1554`) asserts `off_support` with loose bounds and never reads
`window`.
*Remediation:* compute the weighted share of observed doses within `SUPPORT_Z * sigma_A` of each
fixed dose directly in the test, and assert equality to 1e-12. Tighten `off_support` to an exact
recomputation from `book.treatment[node].mean` on the simulated tables, or to a Monte Carlo band.

**S4. Plan section 6 docs and two roadmap edits are missing.** No
`technical-reference/parametric-gformula.md`, user-guide, `capabilities.md`,
`scope-and-refusals.md` or evidence rows exist yet. Roadmap m4 asks for the follow-up row X73
(pooled-over-time models) in this PR, and it is absent. The new X71 (b) row (`docs/roadmap.md:1649`)
names the kind `gformula`, but the kind is `parametric_gformula`.
*Remediation:* write the docs with the prose procedure. Cite Pakes-Pollard and Newey-McFadden for
the simulated-estimator step only at the locators in `X45-sources.md`. State that no published
analytic variance exists. Add X73, fix the kind name in X71 (b), and run `nox -s docs`.

**S5. `mutations.md` does not record the rows of the plan's R2.5 list that it skips.**
"Covariates simulated in the wrong order (fit order kept)" and "simulated censoring" have no row.
The second has no code path, because no censoring model is simulated. The first is killed (see
the extra mutations above). Binary and categorical draw scores share one line
(`gformula.py:778`), so M01 and M02 cover both. MTP and tilt natural-treatment draws go through
the same line too. The record should say this.
*Remediation:* add a deviation note for each one, and add rows for the extra mutations of
section 2 (order in draw only, categorical as code, survival tail sign, window share once S3
lands).

M04 and M07 are adequate substitutes. M04 reaches the curve through the W4 hybrid hook, which
builds the curve in `run_gformula` from the simulated phi-hat. A curve without the Monte Carlo
term therefore fails W4. M07 is the right stand-in, because no inverse-CDF pathwise term exists
to double count. W3b on law R checks the Gaussian derivative entirely through the score function.

### NIT

- **N1.** `estimator.py:6415` derives the seed with `default_rng(random_state).integers(0, 2**62)`.
  A `Generator` passed as `random_state` is advanced in place, and the seed shares its first draw
  with every other `default_rng(random_state)` consumer. Use
  `np.random.SeedSequence(...).spawn` or `generate_state` on a dedicated child. This has no
  statistical effect, because Philox output does not depend on how the key was made.
- **N2.** The aliased-span check runs on stream 0 only (`gformula.py:1709` sets `check_span=True`
  and `1721` does not). The refusal therefore depends on the seed when an off-span history has a
  small probability. Check stream 1 too, or say in the message that the check reads the simulated
  histories.
- **N3.** `gformula.py:1714, 1727` divide the derivative by `n`, while psi divides by `sum w`. This
  is correct only because `LongitudinalData` normalizes the weights to mean one. Divide by
  `weights.sum()`, or assert the normalization.
- **N4.** `estimator.py:6309`: one fixed-dose plan replaces the mechanism with NaNs for every
  regimen of the fit. The positivity diagnostics of the other regimens are then lost. Fit the
  mechanism for the plans without a fixed dose, or document this in the docstring and the summary.
- **N5.** `GFORMULA_RR_TILT_REFUSAL` (`estimator.py:321`) is `API_REDIRECTION`, but its condition
  describes a validation gap. Reword it ("simulates an odds tilt only"), or make it
  `IMPLEMENTATION_GAP` with a roadmap id.
- **N6.** A rule at a continuous node gets the LTMLE refusal text about pathwise
  differentiability (`regimen.py` `refuse_continuous_assignments`). That text is inaccurate under
  a parametric model. Give the g-formula its own condition, an implementation gap for a
  history-dependent dose.
- **N7.** `ParametricGFormula._fit_mechanism` (`estimator.py:6277`) repeats the body of
  `SequentialGComputation._fit_mechanism`. Factor out the shared try/warn block.
- **N8.** numpydoc: `normal_learner_refusal` (`gformula.py:1217`) is in `__all__` and has no
  docstring. `_Paths.n` has none either. The `ParametricGFormula` docstring does not document its
  explicit `pseudo_learner` parameter (PR01 if the class is ever rendered).
  `_gformula_settings(data)` never reads `data`.
- **N9.** `test_repeated_outcome_subclasses.py:166`: `_NO_REDUCTION_YET` is test-local tracking,
  not compatibility code, so CLAUDE.md does not forbid it. I checked that the fit raises (a
  reshape `ValueError`) if the allowlist admits the kind today, so nothing returns wrong numbers.
  Prefer `pytest.param(kind, marks=pytest.mark.xfail(strict=True, reason="X71 (b)"))`, so that
  the exemption flips when the reduction lands. The dict value is never read.
- **N10.** The engine kind `parametric_gformula` is consistent with the method name. Keep it, and
  fix only the roadmap text (S4).
- **N11.** `GFormulaSettings.exact` and `ParametricGFormula._exact` put a test hook on the
  production surface, and `_replicate_estimator` copies it. This is acceptable for an
  exact-law design. Mark it private in the docstring ("test hook, not API").

## 4. Deviations the implementer recorded

| deviation | assessment |
| --- | --- |
| engine kind `"parametric_gformula"` | fine (N10). The roadmap text is wrong (S4) |
| risk-ratio tilt refused | matches R2.3. The reason code needs a reword (N5) |
| fixed dose: NaN mechanism, `preflight_terminal_outcomes` skipped | skipping the follower preflight is right: no model fits on followers. A level that no unit received makes its indicator column all-zero, so `_refuse_aliased` refuses the regimen. The NaN mechanism is too broad (N4) |
| seed from `default_rng(random_state).integers` | works and repeats exactly; tidy it (N1) |
| default outcome family | safe (section 1). The X41 scale refusal carries over unchanged |
| `_NO_REDUCTION_YET` exemption | acceptable; prefer a strict xfail (N9) |
