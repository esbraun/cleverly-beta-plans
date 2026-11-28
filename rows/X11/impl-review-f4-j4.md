# X11 (f4, j4) implementation review

Verdict: **merge after fixes** (no blocker; fix M1 and the minors, no second review needed).

Counts: 0 blocker, 1 major, 5 minor, 0 nit.

Reviewed: `git diff 415fca9...2ae9d98` (six commits) on claude/project-thread-wv3wzk, against
plan-f4-j4.md rev 6 and its five reviews, the latest progress.md entry, pr-body-f4-j4.md.

## Verified, no finding

- **Plan conformance (check 1).** Every item in sections 1.2, 3.1 to 3.7, 4.1 to 4.9, 6.2 and 7
  is built. The six refusals the plan lists are removed together with their imports, pins and
  docs rows. Nothing outside the plan changed apart from `_fit_defaults()` (decision 5), which is a
  refactor with no effect on behaviour.
- **R6 (check 2).** `absent_intermediate_cell` (`_strata.py:196`) builds the mask from
  `Z == z & observed`, checks positive weight per arm, whole sample first and then every arm in
  every stratum. `_intermediate_arms_read` (`tmle.py:2876`) uses every arm by default. It relaxes
  only on the resolved stems: when they are all `ey_regime`/`ate_regime` it uses the union of
  `RegimeSet.evaluate`, and when they are all `ey1`/`ey0` it uses those arms. The check runs at
  four places: `_intermediate_preflight` after the configuration refusals (fit, planned fits,
  study), `_single_preflight` (refit, planned refit, engine), and `_bootstrap_point_estimates`
  before `_nuisances`. No TMLE subclass overrides `fit`, `_fit_prepared`, `_intermediate_preflight`
  or `_single_preflight`. CTMLE's non-sharing branch loops over the same `levels`. The other
  estimators that read `intermediate_value` do not fit a level.
- **Mutation controls run here.** (1) Dropping the Δ mask in `_strata.py`: W-r6-6 fails. The file
  was backed up with its sha256 and restored, the hash verified and `git status` is clean.
  (2) A no-op comparator freeze survives (see m1).
- **Study single-level route.** `_estimate_point` and `planned_fits` call `_fit_levels` and
  `_planned_fit_levels` at `functional.intermediate`. Line 8209 is the longitudinal path and
  needs no change. W-r6-5 checks point, variance, curve and bootstrap draws at `abs=1e-12`.
- **Relearning replay with strata and beside comparators.** One validator `_checked_fit`
  replaces the two. Comparators are checked against the stored draws (R5) and then frozen. The
  routing follows the fit (`reports_optimal_rule`), not the alias, and R2 is raised before the
  validators. `frozen_seeds` now keys on `request.frozen_folds`, which only the learned-rule
  validators set, so no other replay changes.
- **Decision 1 (joint fluctuation).** Right, and it does not change what a cell means. The
  shipped fit already estimates each comparator under the joint regime-group submodel (one
  clever covariate per column, every column's score solved), so the fit's own comparator
  estimate is a joint refit too. A cell is "the shipped estimator on the perturbed table", and
  W-f4r1 checks that the anchor cell equals the fit. The comparator's initial regression does
  not depend on the rule (asserted at `test_optimal_rule_sensitivity.py:1166`), so the coupling
  enters through targeting only. validation-methods.md states it.
- **Decision 2 (R6 witnesses against the fit with the check patched out).** Sound. The patch
  removes exactly the new call, and the implementer checked these values bit for bit against an
  archive of the base.
- **Decision 3 (the `ey1` witness).** Sound. Requiring `ey1` to equal `Static(1)`'s `ey_regime` at
  1e-12 on the cut table shows that `ey1` reads the (1, 1) cell alone. A mutation that drops the
  `ey1` case makes the fit raise and the test fail.
- **Decision 4 (R3 split).** It follows plan 1.2. The row reads configuration only and the call
  reads the data check. W-p6 tests both, and tests the defensive sources by patching.
- **Decision 5.** Required by `test_planned_fits_refit`'s signature pin. `_fit_defaults` reads
  the same defaults that `fit` has.
- **Decision 6 (level sweep kinds with treatment strength 0).** Right. F15 stays tested by
  W-j4f6 and W-j4o4.
- **Level placebo reference.** The derived design is built from scratch (Z's name and codes,
  strata as level rows, an assertion on the codes), and the derived estimator drops rule,
  regimes and natural course and uses the intermediate learner for g. W-p2 compares it bit for
  bit with an independent manual fit on `frame.drop("A")` with `treatment="Z"`, so the test is
  not tautological. W-p3 runs at n = 20,000, W-p4 checks that no "exact null", "degrees of
  freedom" or "p-value" is printed, and `statistic_pvalue` is None. A probe here at `repeats=3`
  shows the reference is the mean of the split estimates (0.26649 against a median of 0.26610),
  the same combination as the learned-rule draws.
- **Python 3.11 to 3.13 (check 5).** No PEP 695 or 3.12-only syntax. `typing.Final` and `enum`
  are fine on 3.11.
- **Sweep and pins (check 7).** The diff adds these:
  - three kinds (`optimal_rule_level_study`, `optimal_rule_strata_study`,
    `optimal_rule_natural_course_study`);
  - `simulated_confounding` added to the must-run rows of four kinds;
  - M3 drops `learned_rule+level` and `optimal_rule+intermediate`, because their default
    `refute` now runs, so the identity gate no longer differs; this is correct, not gaming;
  - M8 adds `optimal_rule_natural_course_study`, which widens what the mutation must catch;
  - the request-rule order pin (`level_reference`), the `_FIT_WIDE_RULES` name pins, and the
    removed-refusal assertions in two composition tests.
  None of them weakens a validation test. The plot matrix needs no entry, because no result
  class is added.
- **Docs impact (check 8).** `python -m tests.docs_impact --worktree --body-file
  pr-body-f4-j4.md` passes. The waivers for refutation.md and sensitivity.md are true: neither
  page mentions learned rules. The data-design.md waiver is true in substance: the design checks
  are unchanged, and R6 is an estimator check documented in estimands.md and point-treatment-tmle.md.
- **Registered studies (check 9).** I re-ran `f4j4-studycheck.py` (`primary`, `cde_props`,
  `lri_props`). Every level study has every (arm, Z) cell populated with the Δ mask. The smallest
  are `cde_tmle_properties` at 35, `canonical_cde_tmle` at 188 and `learned_rule_optimal_compositions`
  intermediate at 256. None of the registered level studies combines strata with an
  intermediate, so the whole-sample check is enough. The `intermediate` and `strata` settings of
  `learned_rule_optimal_compositions` are separate. The single-level route equals the
  two-level fit (W-r6-5), so no committed result moves.
- **Targeted tests.** The run here covered `test_learned_rule_intermediate.py`,
  `test_optimal_rule_sensitivity.py`, `test_simulated_confounding_learned_rule.py`,
  `test_learned_rule_optimal_compositions.py`, `test_capability_row_predicates.py` and
  `test_sweep_coverage.py` with `-n 2`: 879 passed. I did not re-run the plot result matrix;
the diff adds no result class.

## Findings

### M1 (major): `planned_refits` undercounts the level placebo and misses its R3 data refusal

`src/cleverly/validation/_planned_refits.py` (the `_planned` path for `placebo`), against
`refute.py:6135-6151`.

- **The count.** `refute` fits the reference TMLE once before any draw. `planned_refits` does
  not count that fit. On `fit_cde(strong_z_frame(), **_spied())[1.0]` with `tests=("placebo",)`
  and `n_replicates=3`, `planned_refits` reports "learner fits = at most 45, upper bound", while
  `refute` made 55 learner fits (spy count). The upper bound is false.
- **The refusal.** The `planned_refits` docstring says it "runs every check `refute` runs before
  its first draw, so a request `refute` refuses raises the same record here". On W-p6's
  fixture (study at level 0 on `stratum_cut_frame()`), `refute(..., tests=["placebo"])` raises R3.
  `planned_refits` with the same arguments raises nothing, because the data check runs only in
  the call.
- **Why the gate passes.** `tests/unit/test_planned_refits.py` has no learned-rule level case,
  only the learned rule without an intermediate (`:226-261`).
- **Smallest fix.** In the placebo branch of `_planned`, for a learned-rule level with an
  intermediate:
  - call `level_reference_refusal(result, estimand)` with the data check on, and raise it;
  - add the reference fit's planned fits to `preparation`, with
    `level_reference_estimator(result)._planned_refit(level_reference_data(result))`. This is the
    precedent of `_CONTROL_CHECK_NOTE`.
  Add a level-placebo case to the `test_planned_refits.py` matrix.
- **Pattern search.** This is the only fit `refute` makes before its first draw without counting
  it. The negative-control check already counts its fits under `preparation`.

### m1 (minor): nothing tests that the comparator freeze is used

`src/cleverly/sensitivity/_simulated_confounding_learned.py:236` (`_freeze_comparators`).

- **Failing state.** I patched `_freeze_comparators` to run its R5 check and then return
  `result.estimator` unchanged. All seven tests of `TestTheRelearningReplayBesideComparators`
  that cover the freeze, the callback and every cell still passed (scratch run, no tracked file
  edited).
- **Why it passes.** `test_the_comparators_are_frozen_at_the_stored_densities`
  (`test_optimal_rule_sensitivity.py:1083`) and its frozen-replay twin
  (`test_simulated_confounding_learned_rule.py:584`) compare `frozen.density(data)` with the
  stored arrays. A declared `Stochastic` returns the same arrays, so the comparison cannot tell a
  frozen comparator from an unfrozen one. The callback test checks the R5 check, not the freeze.
- **Impact.** The PR body and validation-methods.md claim the freeze. Under CLAUDE.md, a guard
  that can disappear needs a witness that fails without it.
- **Smallest fix.** In both tests assert `all(type(c) is _FrozenRegime for c in
  replay.interventions)`. Better, add a callback that changes after validation and show that
  the replay's cells do not move.

### m2 (minor): two pins at `abs=1e-6` on fitted values

`tests/unit/test_learned_rule_intermediate.py:1548` (0.5451295589103848) and `:1645`
(0.44093691219843234).

- **Rule.** contributing.md (lines 40-45 and 123) puts learner-fit noise at a relative 1e-4 and
  asks tests to tolerate rounding from library versions. These are LBFGS logistic fits, and
  `abs=1e-6` can fail on a scipy or sklearn bump with no change in behaviour.
- **Other instances.** The same class pins its other fitted values at `abs=1e-3` (`:1521`,
  `:1522`, `:1702`). These two are the only instances in the diff.
- **Smallest fix.** Use `abs=1e-3`, as the neighbouring pins do. The 1e-12 equalities already
  carry the bit-for-bit claims.

### m3 (minor): plan 6.1's plot tests are missing for the level surfaces and (f4c)

Plan 6.1 asks for "one test per surface kind (`confounding(surface).axes`)". Only the (f4a, f4b)
surface (`known_strata`, `test_optimal_rule_sensitivity.py:1279`) has one. The new intermediate
axis surfaces of (j4a) and (j4b) and the (f4c) contrast surfaces have none. A probe here shows
they draw (`_level_surface(1.0)` and every `_contrast_surfaces("known")` alias), so this is a
missing test, not a defect.

Smallest fix: add `confounding(...).axes` and `pytest.raises(TypeError, sensitivity)` to
`TestTheFrozenReplayAtALevel`, `TestTheRelearningReplayAtALevel` and
`TestTheFrozenReplayBesideComparators`.

### m4 (minor): the repeats branch of `level_reference` has no witness

`src/cleverly/validation/_level_placebo.py:283-286`. When `repeats` is above 1 the reference is
the mean of the split estimates, not the derived fit's own estimate, which is the median. The
learned-rule placebo with `repeats` above 1 runs (`_refuse_learned_rule_splits` exempts the
placebo). No test reaches the branch, so falling back to `refitted.estimates[alias].psi` would
pass every test. On `strong_z_frame()` with `repeats=3`, the two differ by 4e-4 to 8e-4.

Smallest fix: add a W-p2 case at `repeats=3` that asserts the reference equals the mean of the
manual fit's `repeat.psi` and not its median.

### m5 (minor): the roadmap-delivered link points at a branch commit

The new `docs/roadmap-delivered.md` row links `blob/2f2deb3.../docs/roadmap.md`. That is commit 4
of this branch, so it will not be on main after a squash merge. It is also not the last commit
that holds the (f4) and (j4) rows: that is 2a16930, because the rows are removed only in 2ae9d98.
The earlier X11 rows link main commits (for example (f3) links `cfe5678c`, the main merge of PR 1).

Smallest fix: link the base `415fca9`, which is on main and holds both rows.

## Remediation

| finding | fix | commit |
| --- | --- | --- |
| M1 | `_plan_level_reference` in `_planned_refits.py` raises the reference's R3 refusal (`level_reference_refusal`, data check included) and counts the reference fit's `_planned_refit` total under `preparation` with a note; `is_level_placebo` and `level_reference_options` in `_level_placebo.py` share the routing and refit options with `refute`. `test_w1_a_level_placebo_counts_its_reference_under_preparation` (realized fits in the preview; with the count patched out they exceed `candidate_fits`) and `test_w3_a_level_placebo_raises_the_data_refusal_of_refute` (W-p6's fixture, same record as `refute`) in `test_planned_refits.py`; validation-methods.md's preview paragraph says so | 6d31316 |
| m1 | Both freeze tests assert every replay comparator is a `_FrozenRegime`; with `_freeze_comparators` returning `result.estimator` after its R5 check, both fail | 6d31316 |
| m2 | The pins at `test_learned_rule_intermediate.py:1548` and `:1645` use `abs=1e-3` | 6d31316 |
| m3 | `test_the_surface_draws` (`TestTheFrozenReplayAtALevel`), `test_the_surfaces_draw` (`TestTheFrozenReplayBesideComparators`, `TestTheRelearningReplayAtALevel`): `confounding(surface).axes` and `TypeError` from `sensitivity` | 6d31316 |
| m4 | `test_with_repeats_the_reference_is_the_mean_of_the_splits` (`repeats=3`): equals the mean of the manual fit's split estimates and differs from their median; fails when the branch falls back to the estimate | 6d31316 |
| m5 | The delivered row links `blob/415fca9baa7b8f87a6eecb7d10d164bd192df23e/docs/roadmap.md` (on main, holds both rows) | 6d31316 |
| N1 (r2) | `_Test.reference` keeps the reference plan: its `total_fits` go to `preparation` (and `learner_fits`), its `total_candidate_fits` to `candidate_fits`. W1 is parametrized with the reviewer's ensemble case (`intermediate_learner=support.ensemble("gz")`); on 6d31316 it fails (`355 <= 250`), after the fix it passes | 97a4c67 |
| N2 (r2) | `min_fits` adds the reference's `min_fits`, and an upper reference plan makes the test upper | 97a4c67 |
