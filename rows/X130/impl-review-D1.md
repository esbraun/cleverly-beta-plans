# X130 Part D: implementation review D1

- **Reviews:** cleverly-tmle branch `claude/project-thread-vt4nh2-d` at `32e4a858a2`, diffed against `4cb1c2eba0` (main `628f4134` with Part C merged): commits `af00509f8c` to `32e4a858a2`, 20 files, +3241/-198. Fresh worktree, read only; nothing was pushed to the implementation branch.
- **Checked against:** `plan-D.md` rev D3, plan reviews D1 and D2, `sources-D.md`.
- **Scope:** the pieces the implementer reports done: the point history test (Q8), curve routing (Q1), mediation, continuous survival, continuous longitudinal, blip, shared stratified thinning, the refusal and facade changes, and T8. ATMLE, the sampling designs, T11, the study and the docs are still to come, so this review does not cover them.

## Verdict: sound to build on, after two small fixes

The architecture holds up. `_learner_families.py` keeps each family's adapters in one module. Part C's history loop now lives in `run_history`, and Part C's own path through it still behaves the same. The stratified rule is floor-rounded and nested, as rev D3 declares. All the fail-only rules hold:

- No new check returns `passed`.
- Every ladder reading has `flagged=None`.
- A history family made only of numbers-only models (CTMLE) has `flagged=None`.
- No reading I ran contains pass vocabulary.

Two blocking findings remain:

- **I-M1** turns the fast suite red.
- **I-M2** makes the blip ladder give a misleading reading on clustered panels, and nothing refuses it.

Both fixes are small. Fix them before the sampling designs build on `ladder_values` and the stratified wrapper. The minor findings can wait for the PR.

## Evidence

- `PYTHONPATH=<worktree>/src pytest -q -n 8 tests/unit/test_learner_assessment_families.py`: 44 passed in 520 s wall time.
- `tests/unit/test_learner_assessment.py` and `tests/unit/test_learner_assessment_dose.py`: 123 passed. Part A and B behaviour is unchanged, apart from the intended point history default.
- `tests/unit/test_test_tiers.py`: **1 failed** (I-M1).
- **Mediation refit paths, run end to end.** The implementer reported these as never run. I ran law S at `n = 500` with the `truth` learners and `LADDER_DRAWS = 3`, calling `learners()` once per check. All four checks ran:

  | check | status | refits | time | reading |
  | --- | --- | --- | --- | --- |
  | `overfit_gap` | ran | 1 | 0.04 s | +0.12 SE, with the risk ratio of each role |
  | `drift` | ran | 80 | 13 s | |
  | `swaps` with `{"GLM": GLM()}` | ran | 6 | 0.6 s | |
  | `subsample` | ran | | 0.3 s | `flagged=None`, with the not-measured line |

  The same call with the **default** alternatives did not finish within 15 minutes (I-m6).
- **Continuous-longitudinal fixture:** the cross-fitted `cl_fit` (`n = 300`) takes 118 s alone, against 28 s in sample (I-m9).

## Major

### I-M1. The new test module imports study code and has no CI tier, so the fast suite fails

**Where:** `tests/unit/test_learner_assessment_families.py:375` and `:554` import `tests.studies._mediation_static_law` and `tests.studies.continuous_survival_law`. `tests/tiers.py:355-372` (`EVERY_WITH_STUDY_IMPORTS`) does not list the module.

**Effect:** `tests/unit/test_test_tiers.py::test_a_module_that_imports_study_code_declares_its_tier` fails, with `undeclared == ['test_learner_assessment_families.py']`. The fast suite is the handoff gate.

**Fix:** add `"learner_assessment_families"` to `EVERY_WITH_STUDY_IMPORTS`; it checks library behaviour, like `learner_assessment_longitudinal`. Then confirm that the module's group fits within `tests/ci-budget.json` (see I-m9).

### I-M2. On a clustered panel the blip ladder draws panel units, and the reference assumes they are independent

**Where:**

- `_learner_families.py:876`: `n = int(result.data.n)`.
- `_learner_families.py:846`: `rng.choice(n, size=m, replace=False)`.
- `_learner_families.py:892-898`: `result.data.subset(index)`.

All three sit in `mediation_ladder_check` and `ladder_values`, which the blip ladder shares.

**Problem:** `BlipProjection` accepts `cluster=` (`blip.py:1010`), so its SE sums the curve within clusters. The ladder still draws panel rows independently and reads them against Part A's `SE sqrt((n/m - 1) n/(n - 1))`, with `n` and `m` counted in units. The variance of that subsampling about the full fit is the unit-level `S^2 (1/m - 1/n)`, not the cluster variance. A valid clustered fit therefore reads `rho` away from 1 by roughly the design effect. Plan 2.5 ("whole panel units"), and Part A's clustered ladder, count `n` in clusters (`_subsample_ladder.ladder_fractions`: "clusters on a clustered fit").

The reading carries `flagged=None`. It still states a `rho` with an interval, which is a quantity for a different design, and no line says so. CLAUDE.md asks for an explicit refusal rather than a silent approximation. T1's "clustered panel" case is missing, so nothing catches this.

**Fix:** pick one.

- Draw whole clusters on a clustered blip fit, as Part A does: subsample cluster codes, keep every row of each kept cluster, and set `n` and `m` to cluster counts in `subset_reading`.
- Or refuse the rung on clustered panels with a check status that says why.

Either way, add T1's clustered-panel case with an assertion that fails under the current row draw.

## Minor

### I-m1. CDE curves: the deviation is defensible, but its refusal names the wrong reason and the docs say CDE curves run

**Where:**

- `effect_curves.py:782-784` calls `refuse_cde_curve_tools` when `curve.diagnostics` is accessed, before `learners()` can route.
- `nuisance-learners.md:351-356` says "a projection effect curve, whose checks read `curve.fit`".
- `scope-and-refusals.md` says "effect curves run them".

**Problem:** `CDE_CURVE_TOOLS_REFUSAL` (X63) is about tools that "build pseudo-outcomes without the intermediate's selection". `learners()` builds no curve pseudo-outcome: it reads the producing point fit, and Part D's point path already handles an intermediate (`point_mechanisms`, `_learner_families.py:405-418`). So the user is told something untrue about this tool. Plan 1.2.4 and T1 list CDE as routed. No test pins either behaviour.

**Fix:** best is to let `CurveDiagnostics.learners` route a CDE curve to `curve.fit` as for TMLE. That means calling `refuse_cde_curve_tools` per row instead of at facade access, or exempting the `learners` row. Add the CDE case to T6. Second best is to keep the refusal, give it a learner-specific text whose alternative is `curve.fit.diagnostics.learners(estimand=...)`, carve CDE out in both docs pages, and pin the refusal in T1.

### I-m2. Some witness thresholds were lowered without a stated reason, and the K controls are missing

**Where:**

| test | location | threshold |
| --- | --- | --- |
| T4c (mediation `h2`) | `:471-486` | at least 7 of 8 (0.875) |
| T4d (continuous survival) | `:664-675` | at least 4 of 5 (0.8) |
| T4d (point) | `:119-131` | at least 11 of 12 (0.917) |

The plan asks for at least 0.9 of 60, with "the own-input and intercept-only bases at most the 99% upper bound for 5%".

**Judgement on the reported deviation (fewer seeds than 60):** acceptable in the fast tier. These are deterministic wiring witnesses, the study measures the rates (C-M1, C-S1, C-P1), and the cost is real: 131 s and 230 s at the current counts. Two parts are not acceptable:

- Two thresholds now sit below the plan's 0.9 proportion. At 8 and 5 seeds, 0.9 means all of them.
- No test runs the K-style controls. Those show that the detection comes from the window rather than from a wiring artefact.

**Fix:**

- Raise T4c to 8 of 8 and the continuous-survival T4d to 5 of 5 if they pass, or state the reason in the test.
- Add one own-input-basis control per witness: a callable `history_basis` on `(M2, W)` for mediation, and on `(X1, X2)` for continuous survival. Each should flag at most the binomial 99% bound.
- The continuous-survival witness has no oracle-side count. Add one, as the point witness has.

### I-m3. The blip retention omission claims a coverage that is not shown

**Where:** `_learner_families.py:1362-1366`.

**Problem:** the omission says "each node fit's censoring models are [tested]". The pre-node retention (`fit_prefix_retention`, nodes `1..t-1` on the full panel) is a separate fit from the node panel's censoring models. Plan 1.2.3 asks to test it by Part C's censoring rules. The omission is explicit, which is good, but its reason misleads.

**Fix:** either test the retention from its stored out-of-fold probabilities (`result.retention`) by Part C's censoring rules, or reword the omission to a true statement, for example: "The pre-node retention fit is not tested in this version; its error enters the projection through the weight `1 / pi_bar_{t-1}`."

### I-m4. T8 covers calibration and history only, not every new reading

**Where:** `test_learner_assessment_families.py:913-923`.

**Problem:** plan T8 says that every new reading carries its `cannot_show`, its family's remainder sentence, and no pass vocabulary. The sweep never reads drift, the gap, the swaps or the ladder. The mediation calibration reading carries no mediation remainder sentence; only history does. Several refused checks carry `cannot_show=""`:

- R-D2 and R-D3 (`_learner_assessment.py`, the `CL_REFIT_REFUSAL` and `NO_STORED_ESTIMATOR` branches);
- R-D6 (`_overfit_gap_check`, continuous survival);
- the no-dose refusals.

**Fix:** extend the parametrization to `checks="all"` with explicit cheap alternatives and a patched `LADDER_DRAWS`, or to `plan_only=True` plus the refused rows. Assert a non-empty `cannot_show` on every non-refused new reading, and assert that the family remainder appears where the plan places it. Then decide whether refused rows carry a `cannot_show`, and apply that consistently with Part C.

### I-m5. The continuous-survival readings omit plan lines, and the R-D6 text is hard-coded

**Where:** `_learner_families.py:958-964` and `:1218-1222`. Continuous-survival drift is built in `_learner_assessment.py`.

**Problems:**

- Plan 2.4 says the drift reading states that the selections rerun on the thinned data, so drift includes their response. No such line exists.
- R-D6 is specified as "Refused before any refit: `<the estimator's message>`". `CS_GAP_REFUSAL` copies the estimator's sentence by hand, and `cs_swapped_estimator` copies a different shortening of it. If `engine.py`'s text changes, these drift apart without notice.
- Drift and swaps on continuous survival have no end-to-end run. T1 runs calibration, history and the gap; T2 and T3 call `_refit` directly.

**Fix:**

- Add the selection-rerun line to the continuous-survival drift reading.
- Build R-D6 from the estimator's own preflight refusal (the `_refit_configuration_refusal` pattern the point gap uses), not from a literal.
- Add one continuous-survival `checks=("drift", "swaps")` run with a patched refit count, or confirm it is covered later.

### I-m6. The default mediation swaps include the default library, against plan 2.6, and are very slow

**Where:** `_learner_assessment.py:1453-1461` (`_default_alternatives`) and `:1543-1552`. Continuous survival gets `cs_default_alternatives`; mediation falls through to Part A's defaults.

**Problem:** plan 2.6 says the defaults are a main-terms GLM per binary or continuous role. Part A's defaults add a `"default library"` swap: a Super Learner in all six mediation roles, three seeds. The default `learners()` on law S at `n = 500` did not finish within 15 minutes, while drift took 13 s. `checks=None` includes the swaps, so a user's first call hangs.

**Fix:** give mediation its own defaults, `{"GLM": GLM()}` set on every role (GLM serves both tasks), and say in the reading that the default library is available through `alternatives=`.

### I-m7. T1 and T2 leave out variants with their own code paths

**Not exercised anywhere:**

- incremental mediation: the default `de_ipsi` estimand, `INCREMENTAL_PSEUDO_OMISSION`, and the refit through `fit_incremental_pseudo`;
- natural mediation, three-arm mediation, and a bounded continuous outcome (the outcome task in `mediation_shared_estimator`);
- continuous survival with two causes, with restricted horizons, with default libraries (R-D11, `cs_selection_line`), and with `n_bootstrap > 0`;
- blip with survival, with censoring before a node, and clustered (I-M2);
- per-arm CTMLE and DRTMLE curves;
- `planned_refits` raising the same records.

**Tolerances:** blip T2 (`:869-884`) asserts `psi` only, at `rel=1e-9`, where the plan asks for `1e-12` on the estimate and the plug-in SE.

**Fix:**

- Add at least incremental mediation, which has the most new branches, and the R-D11 default-library continuous-survival case to T1.
- Tighten blip T2 to `abs=1e-12` on `psi` and `plugin_std_error`. If the blip refit is not bit-exact at share 1, find out why rather than widening the tolerance.

### I-m8. Plans names in public code and tests

**Where:**

- `assessment.py:1302`: "X130 plan-D R-D2".
- `test_learner_assessment_families.py:3`: "``rows/X130/plan-D.md`` rev D3".
- Plan-internal labels in `src` comments and docstrings: `m7`, `m11`, `Q1`, `Q8` (for example at `_learner_families.py:42`, `:431`, `:516`, `:522`, `:534`, `:578`, `:688`).

**Context:** "X130 Part D plan, sec. N" follows the precedent on main (`_training_share.py:20`, Part B). `rows/...` paths and review-finding ids do not.

**Fix:** drop the `rows/` path and the `plan-D` token. Replace `m7`, `m11`, `Q1` and `Q8` with nothing or with the refusal id, so that X130 and R-Dn remain.

### I-m9. The continuous-longitudinal fixture is heavy for the fast tier

**Where:** `test_learner_assessment_families.py:703-722`.

**Problem:** the cross-fitted fit takes 118 s alone. Under `-n 8` it was built on three workers, each setup reading about 480 s while contended. `test_t8...[cl_fit]` builds it again. The module's wall time was 520 s, dominated by this fixture and by the two witnesses.

**Fix:**

- Give the continuous-longitudinal tests one `xdist_group`, so the fixture is built once.
- Consider `n = 200` or fewer visits. The checks need only the stored rows and enough rows per visit.
- Record the group's time against `tests/ci-budget.json`.

### I-m10. Two docs inaccuracies

**Where:** `nuisance-learners.md:351` says "a static mediation fit", but incremental fits run too (nothing refuses them). CDE is covered by I-m1.

**Fix:** "a mediation fit (static or incremental)". Leave the rest to the docs step.

## Nits

- `mediation_ladder_check` computes `failed` and never uses it (`_learner_families.py:903-906`). Its values omit the per-rung `failed at` that `cs_ladder_check` records.
- The two ladder bodies are near-duplicates. When the two-phase and design I ladders arrive, factor them into one routine with a reference callback.
- The blip history check pairs Part C's node `measured` text with `_POINT_HISTORY_CANNOT_SHOW`, which is worded for mechanisms (`_learner_assessment.py:2577`). Part C's `HISTORY_CANNOT_SHOW` fits better.
- The continuous-survival frozen-plan path restricts the plan's inner labels to the kept units (`engine.py:1539-1543`) rather than redrawing them. That is exact at share 1 and nested, which is fine. At small shares an inner fold could lose every event; that becomes a counted failed refit. Say so in a comment.

## The reported deviations

| deviation | judgement |
| --- | --- |
| CDE curves refused before the learner tools run | **Not accepted as is** (I-m1). The refusal predates Part D and is explicit, but its reason does not apply to `learners()`. Route CDE, or refuse with a true learner-specific text. |
| The ladders live in `_learner_families`, and `refute` redirects to them | **Accepted.** `family_ladder_refusal` is an explicit `api_redirection` with a working alternative, and the continuous-longitudinal case is `implementation_gap` on X105. `refutation.md` must say this when the docs land. Factor the duplicated ladder loops (nit). |
| Survival thinning uses a kept-unit mask | **Accepted.** The continuous-survival engine has no clusters and one row per subject (`engine.py:2466-2469`), so a row mask is unit thinning. Every hazard, censoring and propensity fit reads the masked `train`, and T3 checks the propensity and the inner-fold sizes. |
| Blip: the retention fit is not tested | **Accepted only with a true omission text** (I-m3). |
| Blip: set learners are wrapped without being resolved | **Accepted.** Learner specs are always estimators, `seed_unset` seeds nested parameters, and the outcome learner must not be resolved as a classifier against fractional pseudo-outcomes. One side effect: `resolve_learner`'s branch that gives a classification task to a `SuperLearner(task=None)` cannot see through the wrapper. That is harmless on blip's binary treatments. Pin it with a share-1 test that uses an explicit `SuperLearner()` treatment learner. |
| Blip: the ladder draws rows, not clusters, on a clustered panel | **Not accepted** (I-M2). |
| Witness seed counts below the plan's 60 | **Accepted for the counts, not for the lowered proportions or the missing K controls** (I-m2). |
| The mediation refit paths have no end-to-end run | **Still a test gap.** I ran them, and the gap, drift, swaps and ladder all run correctly. Add one fast end-to-end test with GLM alternatives (about 15 s at `n = 500`), and fix the default swaps (I-m6). |

## Checked and found correct

- **Point mechanisms** (`point_mechanisms`) read the stored unbounded arrays. The propensity reads `mechanism_covariates`, including a declared subset. Missingness and the intermediate are read at each row's own arm on `(A, W)`. A clustered fit tests one row per cluster. CTMLE's collaborative propensity is numbers-only with `flagged=None`, and its mutation control flags.
- **Mediation mechanisms** read `nuisance.oof` before the targeting bound. `h` reads `(M, W)`, not `(Z, M, W)`; `q` reads `(A, W)` and `r` reads `(A, M, W)`, each at the row's own arm.
- **The `v` pairing** is built from each row's own validation fold's models (`out_of_fold(folds, targets)`), as plan 2.3 says. `train_rows` returns index arrays, so the new `units=` arguments are row ids.
- **The mediation refit adapter:**
  - `refit(frozen_folds=)` checks the row count;
  - the stored copy drops `_frozen_folds`;
  - the overfit gap uses no frozen folds, so its in-sample refit really is in sample;
  - share 1 reproduces the estimate and the plug-in SE to `1e-12`.
- **The stratified rule** keeps `floor(share * n_s)` units per stratum, is nested, and passes the 2-PSU witness. The preflight names the strata. `realized_deviation` is ready for the designs.
- **Continuous-longitudinal storage** keeps the decision-visit `p1` at the largest cap, each row's outer-fold model, and `TX`. It round-trips through `save` and `load`. The per-visit test reads one row per unit. The refit checks refuse with R-D2's exact text.
- **The shared-test edits** in `tests/unit/test_learner_assessment.py` replace the two "refused until Part D" tests with their Part D behaviour. They are needed, and they do not game a test.
- **Part C's history path** through `run_history` is unchanged: its family never contains numbers-only models, so `flagged` stays `bool(...)`. The warning `stacklevel` moved from 4 to 5 for the added frame.
