<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq4N88EDdLqEQBJ35gyqFmow)_

## What this changes

A result now owns its learners, its settings and the question it was fitted with. Before this change
it kept the caller's own objects. `learner.set_params(...)` after a fit moved every refit and
refutation of a kept result, and could turn an unlicensed in-sample tilt into a licensed one. An
edit of a declared regimen moved the next estimate of the same effect (0.676 became 0.797), with no
warning.

- `cleverly.learners._settled` copies settings by kind: learners as unfitted clones, frozen learners
  and generators as deep copies, arrays read-only, collections item by item.
- Each engine entry that builds a result carries `fits_a_copy` as its outermost decorator, so the
  object the fit ran is the one the result holds.
- `CausalStudy` copies the design, `identify` the question, and `estimate` the method and the
  question under one memo, so the estimator, method and question of one result hold the same objects.
- The refits of `refute` share one copy, because it drops them, and a refit inside a fit reuses the
  copies of that fit.

Read `src/cleverly/learners/_settled.py` first. Part A of the row (#1342) made the data the study's own.

For the release notes: **Fixed:** a learner, setting or regimen changed after a fit changed what the
result reported and refitted, and an edited regimen changed the next estimate of the same effect.
**Changed:** `result.estimator` is the result's own copy, so set a learner there to change a refit on
purpose, and a subclass that records on `self` during a fit finds the record there.
`result.identified_effect == effect` is `False` when the question holds a learner, and comparing
questions that hold arrays can raise, as NumPy does. A function, an object of a user's own class, a
learner that cannot be cloned and a prefitted model that cannot be deep-copied stay shared.

Row: X346

## Evidence

- Estimates, variances, influence curves, statuses, labels and summaries of all 253 kinds of the
  capability sweep (850 estimates) equal the base bit for bit. No study can move, so none is rerun.
- `tests/unit/test_settings_ownership.py` walks the result of each kind and finds no learner,
  estimator, array or collection of the caller's. With the copy removed, the same walk fails for each
  of the 12 result classes.
- Operations on questions that hold a learner answer as before, and refuse if the fit makes a second,
  independent copy.
- Cost: the copy is 0.31% to 0.35% of a refit in `refute` at n = 600 with in-sample `Ridge` and
  `LogisticRegression` (limit 1%).

Shared tests edited, because they asserted or used the old sharing: `test_crowded_fits_registry.py`
and `test_continuous_longitudinal.py` now assert a copy with the caller's parameters;
`canonical_adaptive_iptw_pairing.py` reads what its subclass captured from `result.estimator`;
`test_reassignment.py` patches the defaults of `refute` under its decorator; and
`test_learner_assessment_dose.py` lists `__sklearn_clone__` as no declaration of a learner.

`test_learners.py` is a repair of main: scikit-learn 1.10 made `LogisticRegressionCV.C_` a property
without a setter, so the test now sets the penalty that the installed version reads.

## Docs

Updated: `docs/user-guide/results-assessment.md`, `docs/user-guide/methods-learners.md`,
`docs/technical-reference/validation-methods.md`,
`docs/technical-reference/continuous-time-survival.md`,
`docs/technical-reference/collaborative-tmle.md`, `docs/architecture-invariants.md`.

Docs-waiver: docs/technical-reference/blip-projections.md: no estimate, option or refusal of the fit changes, only whose learners its result holds
Docs-waiver: docs/technical-reference/conditional-effects.md: no estimate, option or refusal of the fit changes, only whose learners its result holds
Docs-waiver: docs/technical-reference/continuous-time-longitudinal.md: no estimate, option or refusal of the fit changes, and the page does not say what a result keeps of its estimator
Docs-waiver: docs/technical-reference/dose-response.md: no estimate, option or refusal of the fit changes, only whose learners its result holds
Docs-waiver: docs/technical-reference/longitudinal-tmle.md: no estimate or option changes, and the replay recipe it describes cloned its learners already
Docs-waiver: docs/technical-reference/mediation.md: no estimate, option or refusal of the fit changes, only whose learners its result holds
Docs-waiver: docs/technical-reference/nuisance-learners.md: how a learner is fitted does not change, and the results page says whose copy a result keeps
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: no estimate or option changes, and the page does not say what a result keeps of its estimator
Docs-waiver: docs/technical-reference/structural-dynamic-effects.md: no estimate, option or refusal of the fit changes, only whose learners its result holds
Docs-waiver: docs/user-guide/conditional-effects.md: the results page owns the rule on what a result keeps, for every estimator
Docs-waiver: docs/user-guide/data-design.md: the page covers the data, and a declared design is copied without any change to its use
Docs-waiver: docs/user-guide/estimands.md: the page describes estimands, and none of them changes
Docs-waiver: docs/user-guide/longitudinal-estimators.md: the page describes estimator choices, and none of them changes
Docs-waiver: docs/user-guide/longitudinal-plans.md: the page describes treatment plans, and how they are declared does not change
Docs-waiver: docs/user-guide/longitudinal.md: the results page owns the rule on what a result keeps, for every estimator
Docs-waiver: docs/user-guide/mediation.md: the results page owns the rule on what a result keeps, for every estimator
Docs-waiver: docs/user-guide/refutation.md: the refutations and their numbers are the same, and only the copy that their refits share is new
Docs-waiver: docs/user-guide/survival-exact-times.md: the results page owns the rule on what a result keeps, for every estimator

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4ZdebGW9Xa9LzJUQqJ
