# X106 part G2 implementation review

Reviewer: independent Opus subagent, 2026-11-20. Diff: `git diff 40d276caa..HEAD` on
`claude/x106-part-g2` (ec594a4ad, 327a48df9) in cleverly-tmle, against
`comparison-plan.md` rev 4.

## Verdict: READY AFTER FIXES

The shared preflight, the plasmode split, the facades and the nominal switches are sound. The
`nominal=False` paths are unchanged, and the `planned_refits` routing matches `refute()`'s
seed resolution and the options of each refit. Two count errors break the record's own
contract: an "upper" row below the realized fits (finding 1), and an "exact" row that
undercounts (finding 2). Both are small, local fixes. Neither is caught by the witnesses,
because W1 covers neither fixture.

## What was checked

- Read `_planned_refits.py` line by line against `refute()` (refute.py:5355-5880),
  `_run_empirical_refits`, `_bootstrap_stability_test`, `_bootstrap_measurement_error_test`,
  `_generated_outcome_test`, `_future_treatment_test`, and against
  `_continuous_survival_refute.continuous_survival_refute`. Seeds: `random_state`, then
  `estimator.random_state`, else unknown. This matches `resolve_assessment_seed`. Noise
  `fit_seed`/`frozen_seeds` match. Structural frozen folds/seeds match (with a frozen seed,
  `_fit_seed()` ignores `random_state`, so the preview's `fit_seed = repeat_seeds[0]` is
  harmless). Survival uses `_for_estimate_refits()`: noise at `estimator.random_state`,
  placebo/subset at the root, `seed_spread` children of the root. The replay copy is used for
  noise, `seed_spread`, subset and bootstrap, and `result.estimator` for placebo and the
  generated tests, as `refute` does. The intermediate option is passed everywhere `refute`
  passes it.
- (c) The `_refute_preflight` extraction keeps the order: augmented trial, then
  `_validated_tests`/`_RefuteRequest`, then `continuous_survival_rules` or `_first_refusal`.
  `refute()` then builds the generated targets once.
- (d) In `_longitudinal_plasmode_target` every `CapabilityError` precedes
  `LongitudinalPlasmodeLaw.fit`. The law and `truth` raise only `ValueError`/`RuntimeError`.
  The other callers of `_validate_generated_eligibility` use the default `build=True`.
- (f) TMLE/EP/longitudinal/survival with `nominal=False` give the same strings, rows and
  minimums as before (`label` defaults reproduce "bootstrap replicate(s)",
  `replicates=int(False)=0`, `upper=None`). `test_planned_fits_refit.py` passes.
- Ran `test_planned_refits.py` and `test_planned_fits_refit.py` (338 passed). Ran the related
  files `test_variable_importance`, `test_access_summaries`, `test_summary_coverage`,
  `test_documentation_api`, `test_assessment_cache_budget`, `test_refutation_gate`,
  `test_longitudinal_plasmode`, `test_structural_refutation`,
  `test_continuous_survival_refute` and `test_study_provenance` (766 passed). The prose tests
  pass.
- Scratch sweep (`/tmp/claude-0/g2-review/sweep*.py`, `extra.py`). Every capability-sweep kind
  ran with placebo, random_common_cause, subset and bootstrap_stability at R=2, comparing the
  facade preview with `facade.refute` under `support.class_wide()`. Point, CTMLE, DRTMLE,
  clustered (`few_clusters`), multi-repeat (`fold_targeted_repeated`), learned/optimal rule,
  LTMLE/SDR/IPSI/g-comp/g-formula/IPW/competing/separable/hazard and SNMM kinds all lie in
  bounds, with two exceptions (findings 1 and 2). Extra cases also lie in bounds:
  `bootstrap_measurement_error` (point, longitudinal), bootstrap_stability (longitudinal,
  structural), and dummy/simulated/plasmode on the Gaussian panel. `continuous_survival*` kinds
  read high on learner fits only because the counter counts the default logistic selection's
  candidates. Realized fits equal `candidate_fits` exactly (48 = 48), so they are not a
  finding.

## Findings

### 1. Major: the nominal TMLE preview omits a learned rule's learner fits, so placebo's "upper" bound lies below the realized fits

`src/cleverly/estimators/tmle.py:2747-2775` (`_planned_nominal_single`) rebuilds
`_plan_single` from `_plan_bootstrap`, which has no counterpart of `_plan_draw`'s
`self._plan_rule(...)` (tmle.py:2276-2281). A refit of a fit with
`LearnedRule(loss != "plug_in")` that does not hold the rule relearns it in every fold. That is
the placebo refit (refute.py:5555, `hold_rule=False`), and the EP engines inherit the same gap
through `engine._planned_refit(data, nominal=True)` (ep.py:1542).

Failing scenario:
`rules.fit(learned_rule=LearnedRule(loss="blip", learner=LinearRegression()))` from
`tests/unit/_learned_rule_support.py`, then
`planned_refits(result, tests=["placebo"], n_replicates=2, random_state=0)`. The preview reads
upper, min 0, max 20, and `refute` makes 130 fits (120 LogisticRegression, 10
LinearRegression). The capability kinds `learned_rule_ep_learner` (130 vs 20) and
`learned_rule_ep_sieve` (120 vs 20) fail the same way through the facade. The generated tests
also price `result.estimator` and would undercount the same way wherever a learned-rule fit
admits them.

Fix: price the rule learner in the nominal path. One way is to thread a nominal `FitCounter`
through `_plan_draw`/`_plan_rule` instead of re-deriving the draw from `_plan_bootstrap`.
Another is to call a nominal `_plan_rule` per draw inside `_planned_nominal_single`, with
`upper` set and `min_fits=0`. Add the blip-loss learned-rule placebo case to W1, and an EP
learned-rule case.

### 2. Medium: `future_treatment` reads "exact" but `refute` makes two more fits, which the preview also makes, and the notes do not say so

`_refuse_future_treatment` (refute.py:1390) calls `_control_residual_reason`
(refute.py:4595-4632). That function fits two `sklearn` `LinearRegression`s inside the shared
preflight, as the pre-treatment negative-control check does.

Failing scenario: `T._longitudinal()` from `test_planned_refits.py`, with
`tests=["future_treatment"]`, `future_treatment_control=rng.normal(size=n)` and
`random_state=0`. The preview reads exact, 4 fits; `refute` makes 6 (GLM 4,
LinearRegression 2). The preview itself makes the 2 OLS fits, so W2's zero-fit claim and the
docstring's "It fits nothing" fail for this request. Unlike the pre-treatment row
(`_CONTROL_CHECK_NOTE`, `_planned_refits.py:557-558`), the future-treatment row
(`_planned_refits.py:584-592`) adds no note. The technical reference names only the
pre-treatment check. W1 has no future-treatment case.

On recorded deviation (1): the preview making two cheap, deterministic OLS fits is acceptable.
Labelling the row "exact" while the realized count is `learner_fits + 2` is not, because it
breaks the W1 contract the record states.

Fix, either of:
- (a) Count the check's fits as `preparation` on both rows: 2 when the check reaches its loop
  (the control varies, the adjustment set is nonempty, n >= 4). Then `learner_fits` equals the
  realized count. Add the note to the future-treatment row and name both checks in
  validation-methods.md.
- (b) Make `_control_residual_reason` closed-form least squares (`np.linalg.lstsq` on
  `[1, X]`), so neither the preview nor `refute` fits an estimator. The share moves only by
  rounding, but it gates a refusal, so declare it.

In both cases add `future_treatment` and the pre-treatment control to W1.

### 3. Minor: the technical-reference table states exactness by seed, but a row is exact only where the engine's own preview is exact

`docs/technical-reference/validation-methods.md:3102-3103` says "exact where the fit's seed is
known". A seeded DRTMLE (`drtmle+constant_pair`), LTMLE (pseudo-outcome rows), SDR,
`ltmle_mtp_censored` and similar fits read upper on `random_common_cause` because their
`refit_plan` is not exact. Fix: say "exact where the seed is known and the estimator's refit
preview is exact (`refit_plan`); otherwise an upper bound with its floor."

### 4. Minor: the noise row drops to nominal when the recorded repeat seed is `None` though the refit is deterministic, and the preview passes a different `random_state` from refute

`_planned_refits.py:507-534`. With `repeats[0].seed is None` (for example
`KINDS["ltmle"]`, an in-sample LTMLE with `random_state=5`), `refute` refits with
`random_state=None` (refute.py:5629-5638). The refit then uses the estimator's own seed, so it
is deterministic. The preview sets `fixed=False`, counts nominally, and passes
`random_state=root` rather than `None`. The bound is still valid but loses exactness. Fix: pass
`fit_seed` through unchanged (as `refute` does). Treat it as fixed when `fit_seed` is not
`None` or `estimator.random_state` is not `None`, provided the repeat seeds pass the same
test.

### 5. Minor: plan witnesses missing beyond the recorded deviations

- W3: the plan requires a mutation control ("dropping the banded replay must fail a banded case
  whose third draw refuses") and a structural subset-after-placebo case showing the declared
  limit. Neither is in `test_planned_refits.py`, so the banded replay at
  `_planned_refits.py:470-489` is unwitnessed. A mutation deleting it passes the suite.
- W1 lacks `future_treatment`, `bootstrap_measurement_error`, a learned-rule placebo, and the
  longitudinal dummy/simulated outcomes. The first and third would have caught findings 2
  and 1.
- W9 (`test_w9_the_longitudinal_plasmode_preview_builds_no_law`) compares `preparation` with the
  number of `_Logistic.fit`/`_Linear.fit` calls. `_Logistic.fit` on a constant column is a call
  that fits nothing, and `_longitudinal_plasmode_preparation` counts it as 0. The witness holds
  only because the fixture has no constant column. Count `LogisticRegression`/`LinearRegression`
  fits (`support.class_wide()`) instead.

Recorded deviations: (2), a bootstrap_stability constant-fold witness, is acceptable. (3) is
acceptable: W3 runs the actual shared preflight with a sentinel across every sweep kind, and
the preflight is literally the same function, so parity follows by construction. It still
needs the banded mutation control above.

### 6. Minor: `min_fits` of some new nominal rows defaults to the nominal count

`PlanBuilder.add` sets `min_fits = count.fits` when none is given (`_planned_fits.py:978`).
In the survival nominal path (`survival/engine.py:1088-1125`) the selection rows get
`upper=why` and no `min_fits`. A realized refit selects at
`min(learner_folds, observed.max())` inner folds, so a draw with few events of every code
realizes fewer fits than `min_fits` for a multi-member library. The structural nominal
regression rows (`structural.py:1972-1978`, `min_fits=None` for regressions) do the same where
a sliced split compacts labels. This is unlikely at practical n, but the floor is stated as a
guarantee "when no draw fails". Fix: give these rows explicit floors, for example selection at
the fewest inner folds the engine admits, or 0.

### 7. Nit: the longitudinal plasmode preparation duplicates the law's fitting loop

`_planned_refits.py:294-318` re-derives `LongitudinalPlasmodeLaw.fit`
(`_longitudinal_plasmode.py:142-205`): repeated-outcome copies, the binary rule, the
constant-rate skip and censoring. A change to the law silently desynchronises an "exact"
preparation count. Fix: a `LongitudinalPlasmodeLaw.planned_fits(data)` classmethod beside
`fit`, sharing one per-node iterator. Do the same for `_point_plasmode_preparation`, which
counts `_frozen_logistic` models without its constant check.

### 8. Nit: docs and display

- `docs/user-guide/results-assessment.md:671` links `#refutation-operations`. The new heading
  "Counting the refits before they run" is the precise target, and a heading anchor resolves
  under the link test.
- The same paragraph says the preview "raises the same error `refute()` would raise for a
  request it rejects". After the plasmode split, a build `DataError` and draw-time refusals
  come only from `refute()`. Add "before its first refit".
- The nominal TMLE/LTMLE unit summaries print "Folds: the ones the fit uses (seeded)" over rows
  labelled "per drawn-data refit" (`builder.build(state)` in `_planned_nominal_single` and
  `_plan_state`). The "Folds" line should say the drawn data's folds are counted nominally.

### Process

The acceptance packet items (the 2% preview-timing bound at 100k and the longitudinal plasmode
split ratio, lower bound >= 1.4) are not part of the diff and were not verified here.

## Resolution (owner, 84e6ab217)

1. Fixed. `TMLE._planned_nominal_single` counts the rule learner's inner cross-fit and fit on each draw (`_plan_rule(..., nominal=True)`, which leaves the inner-support refusal to the refit). Every learned-rule and optimal-rule kind of the capability sweep now lies in its bounds for placebo, subset and bootstrap_stability (`learned_rule_ep_learner` placebo: preview at most 130, realized 130; `learned_rule_ep_sieve` 120 and 120). W1 gains a blip learned-rule adapter.
2. Fixed by counting. `refute._residual_check_fits` states the fits `_control_residual_reason` makes (that function now reads it), and the preview adds them as `preparation` on the pre-treatment negative control and on `future_treatment`, with a note. `candidate_fits` now includes `preparation`. W1 gains both cases; W2 allows exactly those two fits. The check itself is unchanged, so no refute value moves.
3. Fixed: the docs table says a row is as exact as the engine's own refit preview, and that seeded DR-TMLE or LTMLE fits give upper rows.
4. Fixed: the noise row passes `random_state=fit_seed` as refute does, and reads a refit as fixed where the estimator holds its own seed.
5. Partly fixed: W1 adds `future_treatment`, `bootstrap_measurement_error`, a learned-rule placebo and the longitudinal dummy and simulated outcomes; W3 adds the banded replay case with its mutation control (the preview accepts the request once `_band_placebo_states` is a no-op); W9 counts the law's scikit-learn fits class-wide, so a constant column counts as none on both sides. Not added: the structural subset-after-placebo case, because no small structural panel gave a subset refusal before a GLM separation refusal; the limit stays declared in the record's note and the docs.
6. Fixed for the structural rows (`min_fits=0` at nominal counts). The survival rows count one top-level fit per selection whatever the inner folds, so their floors hold; the inner folds move only candidate counts, which W1 now reads as the ceiling.
7. Left: W9's equality pins the preparation counter to the law's fits.
8. The link stays on `#refutation-operations`, because MyST gives the level-4 heading no anchor (the docs build refused it). The sentence now says "before its first refit". The fold label of a nominal unit is left as is.
