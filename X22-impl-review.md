# X22 implementation review (Part I, plan rev 3.2.1)

Reviewer: Opus 5.5 subagent, 2026-10-15. Diff `241a851e..f6d189df` (66 files, +18,592/-253),
read at worktree `/tmp/claude-0/x22-review-wt` (detached `f6d189df`). Python ran from the worktree
(`cleverly.__file__` = `/tmp/claude-0/x22-review-wt/src/cleverly/__init__.py`), one process, each
probe under 5 minutes. Probe scripts and outputs are in `/tmp/claude-0/x22-impl-review/`
(`probe1.py` to `probe6.py`, `*.out`). The plan's choices were not re-reviewed.

**Verdict: merge after remediation.**

**Counts: 1 blocker, 1 major, 4 minor, 5 nit.**

| check | result |
| --- | --- |
| 1 default bit-identity | no finding (N4 notes a plan deviation that pins and replay cover) |
| 2 stopping rules, score check, exits | F1 (blocker), F2 (major), F3 (minor), F4 (minor, the G6 question) |
| 3 step bound, best iterate, composition | no finding beyond F4 |
| 4 (f) per-arm sites | no finding |
| 5 (h) restriction text, witness, full-set paths | no finding (N5) |
| 6 (g) patience | F5 (minor) |
| 7 refusals | F6 (minor); every I-2.8 text and code is present |
| 8 pending fixtures and R scripts | no finding |
| 9 tests | folded into F1 and F2 (the gates that miss them) |
| 10 docs | F4, F5, N1, N3 |

---

## Findings

### F1. Blocker: `score_check` holds rule-governed outcome equations to the default bar, so a fit that met its declared rule reads FAIL

**Evidence.** Under a declared rule, `score_check` judges only the top fluctuation row by the rule
(`_judged_by_rule`, `validation/score.py`). Three other rows come from solves that the rule
governs, and they keep the shipped bar `tolerance * se / sqrt(n)`:

| row | built at | why the rule governs it |
| --- | --- | --- |
| `<group> (reduced)` | `validation/score.py:862-883` | DRTMLE equation (8) second column (the comment calls it "the second outcome half"); the reduction loop and the closing pass judge it by the rule ratio |
| `<group> (D*_Q)[a]`, `(D*_Y)[a]` correction rows | `_correction_rows`, `validation/score.py:1055` | the terms the curve subtracts for the same ruled outcome columns |
| `<group> (strata)` | `validation/score.py:806-825` | the nested stratum fluctuation is a `solve_submodel` outcome solve under the rule |

The rule leaves a residual by design, so these rows fail whenever the solve is a walk:

- `probe5.out`: complete-data `DRTMLE`, both orders, both rules, with `targeting="one_step", step_size=0.01`
  or `step_bound=0.01, max_iter=200`. Every one of the 8 fits has `check.passed == False`, with
  `mean (reduced)` at about 3e-5 to 6e-5 against 5.5e-6 and `mean (D*_Q)[0]` at about 5e-4.
  These are the configurations the plan's (b) alternating-exit tests use (I-3.2).
- `probe4.out`: missing-outcome `DRTMLE` (the `_missing_drtmle` fixture of
  `test_stopping_rule_engines.py`) with `record.converged == True` and `failure is None` under both
  rules. The check reads `FAIL -- 3 equation(s) held to the default bar not solved`. The same fit
  under `relative` passes.
- `probe6.out`: `msm-logit-strata` point TMLE, `stopping="sample_size", step_bound=0.01`, every
  fluctuation converged; `msm (strata)` fails (0.0025 against 1.4e-05).

`TMLEResult.summary` prints `verdict.one_line()` on a failure (`estimators/base.py`), and
`assessment.py:2673` reads the same check. So the user sees "not solved" on a fit that met its rule.
That contradicts plan I-2.4 ("The generic 'unsolved' text appears only when the rule was not met")
and `point-treatment-tmle.md` ("score_check(), fluctuation rows: the bar is
`Fluctuation.thresholds`. A row passes when the rule ratio is at most one").

**Why the tests miss it.** `TestEveryPointGroupReports.test_the_check_and_the_summary_run` and
`test_a_doubly_robust_fit_keeps_its_default_bar_rows` (`tests/unit/test_stopping_rule_report.py:505-545`)
never assert `check.passed`. The DRTMLE case uses Newton solves, which reach about 1e-12 anyway.
The comment at `:517` ("A mechanism or strata equation ... keeps the default bar") states the
defect as intended for strata.

**Fix.** Under a declared rule, judge the `(reduced)` row by the ratio of the closing record's
extra column (`_close_at_frozen_reductions` already computes `extra_thresholds, extra_ratio`; carry
them on the record), and the `(strata)` row by `stratified.rule_ratio`. Make the `D*_Q` / `D*_Y`
correction rows `"diagnostic"` under a declared rule, as the estimand rows are, because they restate
a ruled residual. Keep the default bar for the mechanism rows and for equations (9) and (10).
Add `assert check.passed` (and the failure case) to the two report tests on a one-step DRTMLE,
a missing-outcome DRTMLE and a stratified MSM fit, plus a mutation that restores the default bar
on each row.

### F2. Major: `rule_bound_se` reads the wrong columns on a stratified fit

**Evidence.** `_column_weights` (`validation/score.py:1003-1025`) maps an arm parameter to column
`codes.index(arm)` of the group's thresholds (`:1018`). Under `strata=` the `"mean"` submodel has
one block per stratum and no marginal column (`fluctuation/submodel.py:1566-1594`, `stratify`):
`probe2.out` shows names `("h0 | V='high'", "h1 | V='high'", "h0 | V='low'", "h1 | V='low'")`. So
`ey1` reads the high-stratum arm-1 block and `ate` reads the high-stratum pair. `probe1.out`
(strata kind of `test_stopping_rule_engines.KINDS`, `scaled_var`, `n = 400`, `c = 0.166904`):

| row | `rule_bound_se` | expected |
| --- | --- | --- |
| `ey1` | 0.146328 | `c` (unit-weight arm mean) |
| `ey0` | 0.160881 | `c` |
| `att`, `atc`, `ate` | 0.23064, 0.216682, 0.319361 | a combination over both strata |
| `ey1[V='high']` and every stratum row | `nan` | undocumented |

The row docstring and `point-treatment-tmle.md` say the value is "the residual the rule implies
before the fit is read", and for an arm mean "c, to 1e-12". On a stratified fit that number is
neither. The same function also returns `nan` silently for MSM, shift/MTP, IPSI and policy rows,
while the docs table lists only DRTMLE and several draws as `nan` cases. The plan's I-3.2 (b)
report row names an MSM.

**Fix.** Return `nan` when the group's submodel is stratified (`len(thresholds) != len(arm codes)`
for `"mean"`, or the names carry `" | "`), or derive the stratum weights and sum over the blocks.
Map columns through the fit's own column names instead of the sorted arm codes. List every `nan`
case in the docs table and the row docstring. Add a stratified case to `TestTheRuleBound`.

### F3. Minor: the missing-outcome DRTMLE record reports a ratio that its own verdict does not use

**Evidence.** `_solve_missing_outcome_reduction` judges `unsolved` and `converged` by
`outcome_ratio`, the ratio of the stacked standard and extra blocks. It stores
`rule_ratio=standard_ratio` and `thresholds=standard_thresholds`, of the standard blocks alone
(`estimators/targeting.py:2627`, `:2687`). The score-check row reads that stored ratio.
`probe3.out`, `max_outer=2` and `3`: the record has `converged=False`,
`failure="max_iter_reached"`, the exit ratio is 0.85 to 0.86 (stacked), the stored ratio is 0.51 to
0.64, and the outcome row passes. The fit still fails overall through other rows, so no wrong
overall verdict was observed, but the row and the record disagree.

**Fix.** Store the stacked ratio and thresholds on the returned fluctuation, or store both and have
the row read the stacked one. Pin the agreement in the missing-outcome audit.

### F4. Minor: the first-step semantics differ between solvers, and the docs state the wrong one

**Evidence.** Under a declared rule the unbounded Newton path always takes at least one step
(`_solve_fluctuation_ruled`, `fluctuation/iterative.py:829`, step then test). The bounded walk tests
first (`:1059`) and can take zero steps. `probe1.out`, `make_linear_ate(n=400, seed=s)`,
`scaled_var`: without a bound every group has `n_iter=1`; with `step_bound=0.05`, seeds 1, 2, 4, 5
give `n_iter=0` and `epsilon=0` on several groups. `tmle3_Update$update` steps before it tests (plan
section 0; the G11 parity code forces one step to compare).

`point-treatment-tmle.md:844` says "`solve_fluctuation` tests first, so a fit whose initial score
meets the rule takes no step". That is false for the default (unbounded) algorithm.

**Decision on the G6 question.** Taking no step is statistically valid: the rule is a bound on
`|P_n S|` at the reported fit, and the initial fit meets it, so the I-1.2 residual bound and the
realised line hold unchanged. It is not tmle3's semantics, and it makes the result depend on
whether `step_bound` is set, at an initial score that both paths would accept. The `Targeting`
docstring (`methods.py:438`, under `step_bound`) states it correctly for the bounded walk.

**Fix.** Preferred: make `_solve_fluctuation_bounded` take at least one step, as tmle3 and the
Newton path do (and drop the parity harness's `forced` branch). Otherwise, correct
`point-treatment-tmle.md:844` and the README row of `tests/canonical/option_fixtures/` to say that
the bounded walk and the one-step walk test first and the Newton path steps first.

### F5. Minor: the patience text says later candidates are not fitted, which is false for `lasso` and `learners`

**Evidence.** `_indexed_path_iter` (`estimators/ctmle.py`) fluctuates every remaining candidate in a
pass before it yields, and `_lasso_propensities` fits the whole penalty grid before the path starts.
So for the indexed strategies, positions after the stop are fitted (not scored). The summary line
says "later candidates were not fitted or scored" (`ctmle.py:1043`), and
`collaborative-tmle.md:181` says "No position after the stop is fitted or scored".

**Fix.** Say "not scored" for every strategy, and "not fitted" only for greedy, ordered and
discrete; or branch the summary line on `_INDEXED_STRATEGIES`.

### F6. Minor: R-abc4 says there is no alternative, but the iterated-mean survival model is one

**Evidence.** `hazard_rules_refusal` (`longitudinal/hazard.py:1270-1285`) uses `IMPLEMENTATION_GAP`
with `alternative=NO_ALTERNATIVE` for all three names. Plan I-2.8 gave `step_bound=` the code
`API_REDIRECTION` with alternative `survival_model='iterated_mean'`. The iterated-mean survival fit
accepts `iterate=`, `stopping=` and `step_bound=`, so "no alternative" is untrue for all three.
The deviation is logged (M4/R-abc4 item 1) but not this consequence.

**Fix.** Keep `IMPLEMENTATION_GAP` and roadmap `X33`, and set
`alternative="survival_model='iterated_mean' applies iterate=, stopping= and step_bound= at each node."`
Update the pinned test text and the `scope-and-refusals.md` row.

### N1. Nit: the contrast-bound sentence mixes two ratios

`point-treatment-tmle.md:676-677` cites ratio 9.95 (the repository test), then "At c = 0.1, a residual
of b = 1.009 ... 0.8277". `b = 1.009` is the reviewer's ratio 10.09 at `c = 0.1`. At 9.95 the bound
is about 0.831. Say that 0.8277 is the pinned value of `wald_coverage_bound(1.009, 0.05)`, or quote
`b = 0.995` and its bound.

### N2. Nit: a stale docstring

`_stacked` (`estimators/targeting.py:3366`) says "The arm mapping is carried over ... nothing reads it
here." `_rule_state` now reads `arm_columns` of the stacked submodel to choose the arm-curve
contributions (missing-outcome loop and the closing joint solve). Update the sentence.

### N3. Nit: the LTMLE unit count reads two ways

`point-treatment-tmle.md:765` says "the clusters among the node's rows, else the rows".
`node_stop_context` and `longitudinal-tmle.md` use the clusters or rows of the whole panel, because
the node solver receives every row. Use the panel wording on both pages.

### N4. Nit: the C-TMLE default path bodies changed

Plan I-2.0 says no old body changes. G10 rewrote `_indexed_path`, `_forward_path`, `_discrete_path`,
`build_path` and `cross_validate` (now `_fold_selector`) into generator form. The pins (direct
greedy, ordered and discrete fits) and the replay (`canonical-ctmle-selector`,
`canonical-ctmle-sequences` for lasso and learners) pass at `rtol 0`, so no defect follows. Record
the deviation in the progress file.

### N5. Nit: two (h) edge cases differ from the plan or from each other

- `with_covariates` keeps `treatment_covariate_names` (dataclass `replace`); plan I-2.6.1 said it
  resets to `None`. Keeping it is the safer choice, because a reset would fit `g` on the full set.
  Log the deviation.
- `_point_identification` (`study.py:2853`) prints the restriction when `treatment_adjustment`
  differs from `adjustment` only by a column that `check_covariates` drops as degenerate, while
  the data and `_check_prepared` treat that declaration as no restriction. Compare after removing
  `data.dropped_covariates`, or accept the extra text and say so.

---

## Checks with no finding

- **1 Default bit-identity.** Every new option dispatches at the top of its function
  (`solve_fluctuation`, `solve_one_step`, `solve_submodel`, `_fluctuate_node`,
  `_restated_outcome_score`). The alternating exits evaluate the shipped expression through
  `_outcome_ruler(spec, relative, None) == relative`. `mechanism_covariates` returns
  `self.covariates` itself when no subset is declared. `score_check`, `summary`, `IdentifiedEffect`
  and `CTMLESelection.summary` add nothing under defaults. Paths that pins and replay do not reach
  (`TMLE.fit(treatment_covariates=None)`, the DRTMLE companion's `treatment_covariates=None`,
  `_check_prepared` with both sides `None`) are no-ops by reading.
- **2 (parts).** Thresholds match I-2.1: `span`, distinct units of the solver's rows, `ddof=1`,
  `min(log n_u, 10)`, the full arm curve only for unit-weight `"mean"` columns (D4 elsewhere), and
  the per-unit IC `(n_u/n) sum`. The MSM stack tiles the subject codes, so the unit IC and its SD
  are right. The DRTMLE exits read the restated ratio in both orders; the missing-outcome loop
  recomputes it from the restated scores; point IPSI reads the solver's ratio, which is current at
  its exit. `residual_se` and `coverage_bound` are correct; `rule_bound_se` equals `c` at 1e-5 on
  unstratified arm rows (`probe1.out`).
- **3** The bounded step is `t* s/||s||`, `t*` by bounded Brent on `[0, delta]` with `xatol` `sqrt(eps)`
  on the weighted mean quasi-loss, one column `sign(s)`. The best iterate ranks iterates `k >= 1` by
  the raw score norm with strict `<` (first tie), last tie on the one-step walk, and judges
  `converged` at the reported iterate. All three compose through `solve_submodel` on TMLE, IPSI,
  DRTMLE, C-TMLE candidates, CV-TMLE folds and every LTMLE node.
- **4 (f)** Per-arm fits at `fit_nuisances`, `fit_inner_designs`, `_Selector._selection_base` and the
  OAT honest base (`_cross_fit_outcome_adaptive`). No other pooled outcome design remains in the
  point engines (`grep treatment_design()`).
- **5 (h)** The text is pinned byte-equal and prints on TMLE, DRTMLE (plus its pinned line), every
  C-TMLE fit (admitted discrete-equal-to-Wg and empty-learners fits included), study and low-level
  fits. The witness measures `P_0[(1 - g_0/gbar)(Q* - Q_0)]` exactly on a `P_n = P_0` law at 1e-10
  with a 1e-3 floor; the full-set mutation zeroes it. Every remaining `data.covariates` read in
  `estimators/`, `interventions/` and `sensitivity/` is an outcome, observation, rule or diagnostic
  design. `subset`, `composite_view`, the companion and the refit copies keep the field.
- **6 (g)** `_PatienceCounter` matches `functions_discrete.R:600-650` (pointer, `>` counts, `<=`
  resets while not done); D7 and D7b are declared. The lazy path runs the full and fold paths in
  lockstep and stops on the summed fold risk; `patience=None` runs the eager path.
- **7** Every I-2.8 refusal exists with its text and code (R-a1 to R-h6); R-c2's `algorithm=`
  wording on `TMLE(targeting=)` is logged (G6 deviation 6).
- **8** Pending fixtures `xfail` with the reason and never pass. The registry ties hashes and the
  docs label. The R scripts call `ctmleDiscrete(Y, A, W, Wg, Q, preOrder, order, patience, ...,
  folds, detailed)` and read `cv.res$penlikelihood`, `best_k`, `candidates$terms`, which match
  `_x16_ctmle_src/ctmle_discrete.R:85-205`; `drtmle(..., stratify, glm_Q, glm_g, guard, cvFolds,
  tolg, returnNuisance)` and `nuisance_aiptw_c` match `_x21_src/drtmle-538a3a2.../R/drtmle.R:215-235,
  832, 883`. The tmle3 calls could not be checked against a tracked copy of `tmle3_Update.R`.

---

## Disposition (remediation, cleverly-tmle 1f045e58, merged to af65b2b6 / 8644f7ff / ec1a2996)

| finding | disposition | where |
| --- | --- | --- |
| F1 blocker | fixed: `(reduced)` judged by the reduction record's new `rule_ratio` (equation (10)'s columns), `(strata)` by the nested fluctuation's ratio, `D*_Q`/`D*_Y` diagnostic under a rule (identity rows kept); mechanism rows keep the default bar; the closing record judges equation (10) by the same ratio | `validation/score.py`, `estimators/targeting.py`; `TestRuleGovernedRows`, `TestEveryPointGroupReports` (asserts `check.passed`), mutation controls |
| F2 major | fixed: columns mapped by name; stratified rows summed over stratum blocks (weights verified exact against each curve mean at 1e-10); `nan` with reasons for DRTMLE, draws, IPSI, MSM, shift/policy/regime/ratio | `_column_weights`, `_rule_bound_se`, `point-treatment-tmle.md`; `TestTheRuleBound` |
| F3 minor | fixed: outcome record stores the stacked ratio; reduction record stores the drift part; audit pins agreement | `_solve_missing_outcome_reduction`, `missing_problems` |
| F4 minor | docs option (deviation): a forced first step moved the DRTMLE closing pass off equation (10) at a met pair; docs now say the Newton path steps first and the bounded and one-step walks test first | `point-treatment-tmle.md`, fixtures README, new step-bound test |
| F5 minor | fixed: "fitted but not scored" for lasso/learners | `ctmle.py`, `collaborative-tmle.md`, `test_patience.py` |
| F6 minor | fixed: alternative names `survival_model='iterated_mean'` with `targeting='iterative'`; X33 kept | `hazard.py`, `scope-and-refusals.md`, `test_hazard_x22_refusal.py` |
| N1-N3 | fixed | docs, `_stacked` docstring |
| N4, N5 | recorded in X22-progress.md; N5 second bullet accepted (design-level record) | X22-progress.md |

Gate exit codes are in X22-progress.md, section "Review remediation".
