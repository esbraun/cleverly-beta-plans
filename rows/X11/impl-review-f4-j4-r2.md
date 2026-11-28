# X11 (f4, j4) implementation review, round 2

Verdict: **merge after fixes** (one new major in the M1 fix; no further review needed once the
fix and its test land).

Counts: 0 blocker, 1 major (new), 1 minor (new), 0 nit. Previous findings: 6 of 6 resolved
(M1 partly: the refusal and the top-level count are right, the candidate count is not; see N1).

Reviewed: `git diff 2ae9d98 6d31316` (8 files) on claude/project-thread-wv3wzk, against the
remediation table of impl-review-f4-j4.md. Unchanged code was not re-reviewed.

## Previous findings

| finding | status | evidence |
| --- | --- | --- |
| M1 refusal | resolved | `_plan_level_reference` (`_planned_refits.py:429-453`) calls `level_reference_refusal(result, estimand)` with the data check on, as `refute.py:6144` does. Routing `is_level_placebo` is `_is_learned_rule_level and declares_intermediate`, the same test as `_placebo_null` (`refute.py:1694-1696`), and both read `request.estimand`. W3 test passes; mutation (the three `raise` lines removed, file backed up with sha256, restored, hash verified, `git status` clean) makes it fail with "DID NOT RAISE CapabilityError". |
| M1 count | partly resolved | The reference's top-level fits are counted, with the same refit options as `refute` (`level_reference_options` is shared with `level_reference`, a pure extract). The W1 test passes and carries its own mutation (`_plan_level_reference` patched to a no-op makes the realized fits exceed `candidate_fits`). But the reference's candidate fits are counted as its top-level fits: N1. |
| m1 | resolved | Both tests assert `type(...) is _FrozenRegime`. Mutation (`_freeze_comparators` returns `result.estimator` after its R5 check): both fail; restored, hash verified. |
| m2 | resolved | `:1560` and `:1657` use `abs=1e-3`. |
| m3 | resolved | `test_the_surface_draws` (`TestTheFrozenReplayAtALevel`), `test_the_surfaces_draw` in `TestTheFrozenReplayBesideComparators` (covers the (f4c) contrast surfaces) and `TestTheRelearningReplayAtALevel`; all pass. |
| m4 | resolved | `test_with_repeats_the_reference_is_the_mean_of_the_splits` passes. Mutation (the mean branch disabled, so the reference falls back to the estimate): fails, 0.73638 against 0.73557; restored, hash verified. |
| m5 | resolved | The delivered row links `blob/415fca9baa7b8f87a6eecb7d10d164bd192df23e/docs/roadmap.md`. |

Targeted tests run here: the two new `test_planned_refits.py` cases, the touched classes of
`test_learned_rule_intermediate.py`, all of `test_simulated_confounding_learned_rule.py`, and the
touched `test_optimal_rule_sensitivity.py` tests: 71 passed. validation-methods.md's new
sentences match the code.

## New findings

### N1 (major): the reference fit's candidate fits are undercounted, so `candidate_fits` is a false upper bound again

`src/cleverly/validation/_planned_refits.py:452` adds `plan.total_fits` (top-level fits) to
`test.preparation`, and `_Test` (`:269-272`) adds `preparation` to `fits`, `candidate_fits` and
`min_fits` alike. When the reference's learners are ensembles, its base-estimator fits exceed its
top-level fits, and the difference is lost.

- **Failing input.** `fit_cde(strong_z_frame(), intermediate_learner=support.ensemble("gz"))[1.0]`
  (`tests/unit/_planned_fits_support.ensemble`, two logistic candidates; the reference uses the
  intermediate learner for g), `tests=["placebo"]`, `n_replicates=2`, `random_state=0`.
  The reference plan has `total_fits` 10 and `total_candidate_fits` 115. `planned_refits`
  reports `candidate_fits` 250; `refute` makes 355 base-estimator fits (class-wide count, the
  W1 test's `_realized`). The gap, 105, is exactly 115 - 10. With single learners (the W1
  fixture) the two totals coincide (10 and 10), which is why W1 passes.
- **Impact.** The same false upper bound M1 reported, now on any fit with a Super Learner, which
  is the default library.
- **Smallest fix.** Count the reference's candidate fits separately: give `_Test` a
  `preparation_candidates` field (default 0) that `candidate_fits` sums instead of
  `preparation`, set it to `plan.total_candidate_fits` in `_plan_level_reference`, and keep
  `preparation` at `plan.total_fits` (the control-check path, one least-squares fit per count,
  is unaffected). Add the ensemble case above to W1 (`_within(plan, realized)` fails today).

### N2 (minor): `min_fits` takes the reference's `total_fits`, not its `min_fits`

Same line. A reference plan that is an upper bound (the reference preview of an engine whose
own preview is an upper bound) would raise the test's floor above what `refute` may make. Not
reached by the fixtures here (the reference plan is exact). Smallest fix: add `plan.min_fits` to
the floor, which needs the same split as N1 (`preparation_min`, or add the reference as a
`parts` entry with multiplier 1 and keep `preparation` for the display only).
