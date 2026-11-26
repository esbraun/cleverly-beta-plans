# X118 (e): code review of the three small code findings

Change reviewed: `git diff origin/main...HEAD` on `claude/project-thread-4abz8a-code`
(ddd1b8f6, e54f6d19). Files: `src/cleverly/estimators/ctmle.py`, `src/cleverly/estimators/drtmle.py`,
`src/cleverly/validation/refute.py`, `tests/unit/test_collaborative_learner_messages.py`, and three
technical-reference pages.

## Verdict

**Fix then merge.** Counts: 0 blocker, 0 major, 2 minor, 3 nit.

The code is correct, and no estimate moves. The one thing to fix before merge is a reader-facing
user-guide example that now fires both new warnings on its main path (M1).

## Checks

### 1. Warn rather than refuse or honor: no finding

- **Warning is the right choice.** A declared `treatment_learner` is not useless: it is the
  `missingness_learner` fallback (`ctmle.py:3352`, `ctmle.py:5314`, `tmle.py:2394-2403`). Refusing
  it would block a valid missing-outcome fit. Honoring it is not defined, because C-TMLE0 needs a
  mechanism together with a partner along one path, and `treatment_candidates=(g, plus)` already
  covers that case. I agree with warning.
- **The message is accurate in every case where it fires.**
  - With `lambdas` given or `None`, the warning fires in both cases, and the parenthetical
    describes only the `None` case. Probe: `lambdas=(0.01, 0.02)` warns.
  - With missing outcomes and a `delta=` column, the learner really is used. Swapping
    `LogisticRegression(C=1)` for `C=0.01` moved psi from 0.08440 to 0.08154, and the warning
    correctly says the learner "serves only as the fallback of the missingness learners".
  - An intermediate variable is refused for every CTMLE strategy (`ctmle.py:4326`), so there is
    no other fallback that goes unmentioned.
- **No other reader treats the learner as the mechanism of a derivative fit.**
  - `_full_mechanism` (`sensitivity/omitted_variable.py:1200`) is reached only through
    `_consistent_draws`. For a derivative fit `_refuse_selected_mechanism` returns `None`
    (`:399`), so `lifted is None` and the call raises "Omit the argument" before any refit. A
    derivative fit therefore never reads `treatment_learner` there.
  - `_derivative_nuisances` reads only `treatment_candidates` and the in-house lasso. The lasso
    path (`_lasso_propensities`, `final_step`) never calls `_Selector.propensity`. That method is
    the only reader of `_Selector.learner`, which is resolved but unused under lasso.
- **The warning does not fire spuriously.**
  - The default `treatment_learner` is `None` in both the CTMLE constructor and `ModelSpec`, so a
    default fit stays silent.
  - `treatment_candidates=` silences the derivative warning. Greedy fits are silent.
  - Refits under `benchmark`/refute warn again, which is true of the refit.
- **The warning fires once per draw.** The check sits in `_nuisances`, which runs once per repeat.
  A cross-fitted fit with `repeats=3` gave 3 Python warnings under `simplefilter("always")`; under
  the default filter, which shows a warning once per location, the user sees one. It also gave
  **one** `fit_warnings` record with count 3, because `_Recorder.add` combines duplicate records.
  The warning never fires per fold.

### 2. DR-TMLE refusal: no finding

Every regression slot reads a one-column design (`reduced.py:953-982`):

- `Q_r` reads `propensity.arm(arm)` under both reductions.
- `g_{r,2}` (univariate only) reads `outcome.arms[arm]`.
- On the randomized route, `r_a` and `r_m` read `q_a` and `e` reads `joint_design`.
- Only `g_{r,1}`, the classification slot, gets two columns under the bivariate reduction, and it
  is not checked.

`ParametricOutcome.design_matrix` needs more than `arm_columns >= 1` columns
(`learners/parametric.py:374`), so it fails on every regression slot.

On `origin/main`, extracted to scratch:

- The default, bivariate and `guard=("Q",)` fits with `outcome_learner=ParametricOutcome()` all
  raised the bare `ValueError` "the outcome design needs 1 treatment column(s)...".
- Bivariate with an explicit `reduced_outcome_learner=LinearRegression()` fit, giving psi 0.06305.
  It is still accepted at HEAD, because the bivariate slot list holds only `Q_r`.

At HEAD:

- The default, bivariate, `guard=("g",)` and `guard=("Q",)` fits all raise the new
  `CapabilityError`.
- `guard=()` fits, giving psi 0.06258. It fits no reduced regression (`drtmle.py:~1118`), and the
  check sits under `if self.guard:`.
- Initial reduced fits use `families=None` and fit every family whatever the guard, so refusing
  under any non-empty guard is correct.

No fit that worked before is blocked. `CapabilityError` subclasses `ValueError`, so a caller that
catches `ValueError` still catches it.

### 3. Result-determining change: no finding

The ctmle change only adds a `_warn` call, and the drtmle change only raises before fitting on
fits that already raised. The refute change touches annotations and docstrings only.

The test witness checks that `declared["ate"].psi == default["ate"].psi`. No study can move. The
canonical derivative study does declare an unused learner (N3), but warnings do not change
numbers, and no study artifact records `fit_warnings`; a grep of `tests/canonical/ctmle_derivative`
and the study modules confirms it.

### 4. Tests: no finding

Each new test fails if its change is reverted:

- The derivative and lasso tests use `pytest.warns`.
- The two DR-TMLE refusal tests expect `CapabilityError` and the new "takes outcome_learner="
  text. The old error was a plain `ValueError`.
- The refute test checks the annotation source.

The negative controls (candidates given, greedy) and the positive DR-TMLE control are sound.

Untested: the missing-outcome case, where the learner matters and the warning still fires, and
the once-per-fit record count under repeats. Both behave correctly by probe (nit N1).

Runs, all passing:

- `test_collaborative_learner_messages`, the point-method summary and summary-coverage tests, and
  both derivative-strategy files: 99 passed.
- `test_planned_fits`, the consistent-mechanism tests, the CTMLE candidate, cluster, patience and
  search tests, `test_fold_policy_rules`, `test_evalue_part_g`, and the DR-TMLE fit, routing and
  projection tests: 816 passed.
- The documentation prose, link and API tests: 5825 passed.

### 5. Docs: one minor finding

The technical-reference text is accurate. "Under the first two calls" correctly names the
`lambdas=None` and `lambdas=(lam, lam_plus)` rows. See M1 for the user-guide page.

## Findings

### M1 (minor): a user-guide example now fires both new warnings on its main path

`docs/user-guide/methods-learners.md:35-38` defines
`parametric = ModelSpec(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(...))`.
The same spec is reused for:

- `CollaborativeTMLEMethod(models=parametric, strategy="derivative", lambdas=(0.02, 0.01))` (line 199)
- `CollaborativeTMLEMethod(models=parametric, strategy="lasso", lambdas=lambdas)` (line 238)

`pytest tests/unit/test_documentation_runtime.py -k methods_learners -W always::UserWarning`
shows both warnings, "strategy='derivative' ... fits no treatment mechanism" and
"strategy='lasso' ... fits no candidate".

A data-scientist reader who copies the example gets a warning that their learner is ignored. The
page does not explain it.

**Remediation:** for those two calls, pass a `ModelSpec` without `treatment_learner`, or add one
plain-language sentence saying that these strategies fit their own L1 logistic mechanism and so
ignore `treatment_learner`. Rerun `python -m tests.prose` afterwards. `tests.docs_impact` should
have listed this page, so check that the body waiver does not cover it falsely.

### M2 (minor): `planned_fits` still labels the unused learner as the lasso candidate fitter

This was pre-existing and is now contradicted by the new warning. For `strategy="lasso"`,
`_plan_selector` emits `PlanItem("treatment_learner", "C-TMLE candidate propensities ...",
learner_name(self.treatment_learner), ...)` (`ctmle.py:3472-3498`). The count is empty because
neither branch adds to it.

The planned-fits table therefore names the learner as the candidate fitter while the fit warns
that it fits no candidate.

**Remediation:** label the lasso rows with the in-house L1 logistic, or drop them. You can also
defer this to a follow-up row, since it is not caused by this change.

### N1 (nit): two untested behaviours

Add a missing-outcome case that asserts the warning still fires while the learner changes psi. A
learner that "serves only as the fallback" must not be read as "has no effect". Optionally assert
one `fit_warnings` record under `repeats>1`.

### N2 (nit): the wording overstates the fallback in some cases

The message says the learner "serves only as the fallback of the missingness learners" even when
nothing is missing or `missingness_learner=` is given, and then it serves nothing. "serves at
most as the fallback of `missingness_learner`" is exact in all cases.

`stacklevel=4` also resolves to `tmle.py:2112`, not to user code. That matches the existing
PositivityWarning location, so it is consistent.

### N3 (nit): the canonical study declares the now-warned learner

`tests/studies/canonical_ctmle_derivative.py:283` declares
`treatment_learner=LogisticRegression(max_iter=1000)` beside `strategy="derivative"`, so a rerun
emits the warning on every fit.

Leave it. Removing the learner would change the missingness fallback on that study's
missing-outcome laws, which would be a result-determining change.

The `ParametricOutcome` check uses `isinstance` on the top-level learner, so a `ParametricOutcome`
inside a `SuperLearner` library is not named. That case was out of scope.
