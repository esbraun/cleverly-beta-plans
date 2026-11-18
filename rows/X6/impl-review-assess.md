# X6 / X101 core: implementation review of continuous-time survival assessment

Branch `x6-assess` at b9d8ede2 (rebased on origin/main 80895cf8), worktree `/home/user/x6-assess`.
Reviewed the code in `git diff 80895cf8..b9d8ede2` (24 files).

**Verdict: approve with fixes.** The code is correct. No estimate moves, the stored arrays mean
what they say, and every refusal is explicit and agrees with its row. Two of the witnesses the
brief asks for are missing (findings 1 and 2). Both are test-only fixes. The rest are minor.

## What I checked and confirmed

- **Estimates unchanged.** I ran a before/after on a fixed fit (n = 300, two causes, horizons
  0.5 and 1.0, Cox libraries, `random_state=0`). I used a scratch copy of 80895cf8 `src`
  against the branch, both in-sample and cross-fitted (3 folds). All 16 estimates had
  bit-identical `psi`, `variance`, `log_psi` and influence curves. `standardized_score`,
  `bounded_share`, `steps` and `initial_psi` on the record were also identical. The engine diff
  only adds reads: `retention[..., idx]` is a fancy-index copy taken before the `del`, it uses
  no randomness, and it feeds no later computation.
- **`retention_before`.** `searchsorted(grid, horizons, "left") - 1` is the last grid index
  strictly before t_k, and `retention[..., m]` is the product through `grid[m]`. So the stored
  value is the product over observed times u < t_k. `before < 0` gives 1. Axis 0 is arm code
  0/1, which is `result.arms` order. It matches the `retention_before` the weights use at a
  grid time (`retention[m-1]`). The clip on `dgam` matches too.
- **`p1`.** Filled per fold from `p1[predict]`, so it is out of fold under `cross_fit=True`
  and in sample otherwise. `_fit_propensity` returns `predict_proba` unclipped (engine.py:225
  and :240). The 1e-12 clip at :233 applies only inside the library CV loss. The engine bounds
  only the product, which matches the docstring.
- **`weight_floor`.** This is the same `floor` used in `np.maximum(product, floor)`.
- **Support tiers.** Severity grades `bounded_share` on `STRAIN_SHARE` = 0.01 and
  `SERIOUS_SHARE` = 0.05, with strict `>`. The point report's `_grade` uses the same rule.
  `_continuous_survival_item` maps strain and serious to WARNING with the shared
  `_POSITIVITY_SEVERITY_REASON`, as `_support_warning` does for the point report. The Kish ratio
  is reported and not graded, as the point report also does. `bounded_share` is over factual,
  at-risk cells, so it is the right analogue of the truncated fraction.
  `last_time_floor_share` is counterfactual reach and is reported only. That choice is sensible.
- **Score row.** It reads `standardized_score`, `cutoff`, `converged`, `steps`, `halvings` and
  `off_grid_share`. The names follow the engine's (arm, cause, time) order, and the test
  checks that they are a subset of the estimate keys. Refusing `tolerance=` is justified:
  the walk's cutoff is the stopping rule, so a caller tolerance would grade against a bound the
  fit never solved to. This is the same reasoning as the adaptive-TMLE precedent.
- **Refusals.** Every facade row (diagnostics: refute and truncation_curve refuse with X101,
  corrections is not applicable; sensitivity: 10 rows) agrees with its call. The capability
  sweep for the `continuous_survival` kind passes. `assess(include_refits=True,
  include_retargets=True)` does not raise. The 13 free functions in `cleverly.sensitivity` and
  `cleverly.validation` that take a result all raise `CapabilityError` on this fit before they
  read any point attribute. That covers `correction_check`, `nuisance_diagnostics`,
  `score_check` and `positivity_report`, which redirect to the facade, and
  `covariate_balance`, which refuses with X100 as on main. Nothing returns an approximation.
  The E-value record is now shared between the facade and `_select_evalue`, with no change in
  meaning.
- **Shared-test edits.** All three are approved:
  - test_assessment_contract.py:278 adds the family to the exhaustive set. This is required,
    and the test still asserts set equality.
  - test_sweep_coverage.py drops the `ContinuousSurvivalResult` UNSWEPT exemption. This is
    required now that a kind sweeps it, and it tightens the gate.
  - `_capability_sweep_support.py` adds the `continuous_survival` kind with
    `refits=False` and `_READ` must-run rows. This is accurate: no row refits.
- **Numpydoc.** `numpydoc.validate` reports no GL06/GL07/PR01/PR02/PR04/PR10 findings on the new
  classes, functions, `assess`/`validate` or the extended `ContinuousSurvivalRecord`.
- **Save and load.** A saved fit reloads, and its diagnostics run.

## Tests run (targeted only)

| run | result |
| --- | --- |
| test_continuous_survival_assessment.py | 39 passed |
| test_sweep_coverage.py | 10 passed |
| test_roadmap_layout, test_refusal_codes, test_plotting_result_matrix, test_continuous_survival, test_continuous_survival_design | 318 passed |
| test_capability_row_sweep.py -k continuous_survival | 11 passed |
| test_documentation_prose.py, test_documentation_links.py | 25 and 4694 passed (the docs edits leave the prose ledger current) |
| test_assessment_contract.py | 150 passed in 15 min on 4 cores. The slow tests are point-treatment estimand-deferral cases (about 230 to 245 s each) and do not involve this change |

## Findings

1. **major: the t_k− witness does not detect an off-by-one.**
   - Where: tests/unit/test_continuous_survival_assessment.py:287-334, which guards
     src/cleverly/survival/engine.py:616.
   - Scenario: I changed `side="left"` to `side="right"` at engine.py:616, which stores
     S_c(t_k) in place of S_c(t_k−). All 39 tests still pass.
   - Why it is blind: the witness's horizons (0.5 and 1.0) are never observed times, so the
     two sides agree. Its recomputation also mirrors the engine's own `searchsorted` logic.
   - Size of the effect: with a horizon set to an observed censoring time on the
     `_arm_censored` data (seed 3, t = 0.6118), the mutation moves stored values by about
     0.002 to 0.004 (for example 0.9137 to 0.9121).
   - Fix: add a horizon equal to an observed censoring time in `_arm_censored`. Recompute the
     expected value independently, as the product over `grid[grid < t_k]`. Also assert
     `retention_before[..., k]` > S_c(t_k) for some rows, so the jump at t_k is shown to be
     excluded.
2. **major: no witness that `p1` is out of fold under cross-fitting.**
   - Where: tests/unit/test_continuous_survival_assessment.py. Every fit there uses
     `cross_fit=False`.
   - Scenario: a later edit stores an in-sample (full-data) propensity in `record.p1`, for
     example by refitting for the plot. The engine docstring (engine.py:129-133) and the
     technical reference claim out-of-fold values, but no test fails.
   - Fix: fit with `cross_fit=True, n_folds=3` and monkeypatch `_fit_propensity` to return a
     value that encodes its training mask, such as `np.full(predict.sum(), train.mean())` or
     a fold tag. Assert that each row's `record.p1` equals the value for the fold that excluded
     it.
3. **minor: the roadmap names a field that does not exist.**
   - Where: docs/roadmap.md:840, X101 part (c) base: "the record's `positivity_floor`".
   - Scenario: the record field is `weight_floor`, and `positivity_floor` appears nowhere in
     `src`.
   - Fix: rename it to `weight_floor`.
4. **minor: X101 is a tier-2 row that the tier legend does not list.**
   - Where: docs/roadmap.md:71 lists tier 2 as "X91, X70, X6", and :87 adds X101 at tier 2.
   - Scenario: the legend says the owner set the tiers and their order, and an agent added an
     item to tier 2 without updating the legend. test_roadmap_layout passes, so this is a
     convention problem, not a CI one.
   - Fix: append X101 after X6 in the tier-2 legend and note that it follows X6. Or ask the
     owner to place it.
5. **minor: `correction_check` gives a different refusal reason from its row.**
   - Where: src/cleverly/_continuous_survival_family.py:112-140, with `correction_check` not in
     `_FUNCTIONS`, and src/cleverly/validation/drtmle.py:605.
   - Scenario: the facade row `corrections` is `not_applicable` with `invalid_declaration`
     ("does not use the correction system"). The free function falls through to `_REPORT`, an
     `api_redirection` that points the user at support, score, nuisance and influence. The
     brief requires each capability row to agree with its call.
   - Fix: map `correction_check` to a `corrections` refusal that the assessment.py row also
     uses, so both share one record. Add `correction_check`, `nuisance_diagnostics` and
     `score_check` to `_free_calls` in the test. I checked that each refuses today, but no
     test pins it.
6. **minor: two prose points in the docs.**
   - Where: docs/technical-reference/continuous-time-survival.md:111 and
     docs/user-guide/survival.md:205.
   - Scenario: the reference says storing the arrays "left every estimate of a fixed fit
     bit-identical", but cites no test or artifact. My before/after run confirms the claim,
     but the docs rules ask for evidence. The user-guide sentence "whether the nudged risks
     satisfy their equations" uses "nudged" without defining it for the data-scientist
     reader.
   - Fix: cite the evidence, or drop the clause, since "no estimate reads these arrays" already
     carries the point. Reword the user-guide sentence in plain terms, for example "whether the
     adjusted risks solve the equations that make their intervals valid".
7. **minor: the combined report uses the point-treatment label for the nuisance row.**
   - Where: src/cleverly/_summary/vocabulary.py:2076, reached through
     `_continuous_survival_item`.
   - Scenario: `assess().summary()` labels the row "outcome and treatment models". For this fit
     the row lists cause hazards, the censoring hazard and the treatment model.
   - Fix (optional): use a family-specific label, or leave it and track the gap.
8. **minor: the new reports have no `summary()`.**
   - Where: src/cleverly/survival/diagnostics.py (`ContinuousSurvivalSupport`,
     `ContinuousSurvivalScores`, `ContinuousSurvivalNuisances`).
   - Scenario: `result.diagnostics.support()` displays a raw dataclass repr of nested quantile
     dicts. The point and adaptive reports print a summary. This works, but it is not as
     readable.
   - Fix: add a follow-up item, or a minimal `__repr__` and `summary()`. This does not block.

## Note for in-flight work

`p1`, `retention_before` (2, n, K, in arm order), `weight_floor` and `arm` are correct as
stored. The X100 overlap and weights plots can build on them directly. Once findings 1 and 2
add their witnesses, nothing in those plots will need rework.
