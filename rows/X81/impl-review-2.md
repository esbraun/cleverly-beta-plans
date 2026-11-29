# X81 PR 1 implementation review 2 (remediation of review 1)

**Verdict: merge.** 0 blockers, 0 majors, 0 minors, 1 nit (optional).

Reviewed `git diff 9633cb2 f055c89` (commits 81fe8da, 48ca450, f055c89) and the code it touches.
Everything review 1 listed as verified is accepted and was not re-reviewed. Read only: three
source mutations were run in place with sha256 copies in scratch, restored, and verified with
`sha256sum -c` (OK). `git status` was clean afterwards.

## Checks

1. **M1 fix, `resolve_learner` (`src/cleverly/learners/super_learner.py:875-880`): no finding.**
   - Correct. The guard `isinstance(spec, SuperLearner) and spec.task is None and task ==
     "classification"` runs after `_validate_learner` and before `seed_unset`, so the clone is
     seeded as before. A tasked learner, a regression role and a non-SuperLearner pass through
     unchanged (`is` identity, which the test asserts).
   - Clone. `clone_learner(spec).set_params(task=task)` never touches the caller's object.
     Mutation: replacing it with `spec.set_params(task=task)` fails
     `test_a_classification_role_gives_its_task_on_a_clone` (`untasked.task is None`).
   - No result that ran before moves. `SuperLearner.fit` reads `self.task` in one place
     (`super_learner.py:339`, `self.task or infer_task(target)`), and `_planned_fits.py:535` does
     the same. Everything downstream (stratification, one-vs-rest, meta-learner, risk) reads the
     resolved task. So on a 0/1 target the forced task equals the inferred one. A spot-check of
     the implementer's caller argument:
     - The binomial outcome roles are 0/1 by `resolve_family` (`data/validate.py:500-505`).
     - The longitudinal pseudo-outcome learner resolves as `task="regression"`, including its
       `fallback=outcome_learner` (`longitudinal/estimator.py:6317`).
     - `structural.py:_regress` classifies only a 0/1 target.
     - `_rule_learners.py:424` resolves the blip as regression.
     - The only read of `learner.task` before a fit is the preflight (`tmle.py:5135`). It now asks
       the two-rows rule of such a learner, which is the side effect review 1 accepted.
       `interventions/learned.py:566/590` reads the caller's unresolved learner.
   - Empirical check. A script ran at the base (9633cb2, extracted with `git archive` to scratch)
     and at the head, with an untasked two-candidate SuperLearner in every classification slot.
     It fitted LTMLE (binary outcome, two nodes, censoring, cross-fitted) and TMLE (binary
     outcome, cross-fitted and in-sample). The outputs are identical (full `repr` of every psi).
   - Docstrings. The `task` parameter matches `super_learner.py:347`: classification with more
     than two levels fits one-vs-rest. The `resolve_learner` paragraph is accurate.
   - Docs. `nuisance-learners.md:35-39` and `point-treatment-tmle.md:492-495` are accurate. The
     preflight reads the resolved learner's `task`, which is now "classification" at any number
     of arms.
   - Tests. `test_untasked_super_learner_roles.py` and `test_adaptive_iptw_refusals.py` pass:
     59 passed. Control: replacing the clone line with `pass` fails 4 of 8 tests (the clone unit
     and the three three-arm cells), as the body states.
2. **m1: no finding.** With `git show 432070a -- src/cleverly/estimators/tmle.py | git apply -R`,
   both `TestSuperLearnerPreflightReadsRecordedTreatments` tests fail with
   `ValueError: cannot convert float NaN to integer` (2 failed). The progress.md witness line is
   corrected.
3. **f055c89, `docs/user-guide/methods-learners.md:373-375`: n1 (nit).**
   - The treatment-slot clause is true.
   - "takes the task of its slot" overstates the regression side. A regression slot leaves
     `task=None` to the target (`resolve_learner`, and `nuisance-learners.md` says so). A 0/1
     target in a regression slot (for example a declared `family="gaussian"` on a 0/1 outcome)
     still infers classification.
   - Smallest fix: "A `SuperLearner` passed without `task=` takes the task of a classification
     slot, so in a treatment slot it fits class probabilities at any number of arms."
   - Optional, because it does not change any number.
4. **docs_impact: no finding.** `python -m tests.docs_impact --base 3adb64f --body-file
   rows/X81/pr-body-1.md` reports PASS. Its one waiver (`cv-tmle.md`) was accepted in review 1.
   The body states both extra fixes truthfully:
   - the 432070a bullet: both tests fail when the fix is reverted;
   - the `resolve_learner` bullet: it was a pre-existing crash at 3adb64f, the forced task moves
     no result, and removing the line fails 4 of 8 tests;
   - the Docs paragraph names the three pages.
5. **ruff and mypy: no finding.**
   - `ruff check` and `ruff format --check` pass on the 3 changed Python files and the 3 changed
     pages.
   - The project's `mypy` (files `src/cleverly`, `scripts`) reports no issues in 283 source files.
   - Running mypy directly on the test files reports pre-existing errors, for example
     `test_adaptive_iptw_refusals.py:519`, which is in unchanged code. `tests/` is outside the
     configured mypy files.
