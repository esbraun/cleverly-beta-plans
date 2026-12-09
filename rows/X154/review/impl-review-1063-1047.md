# X154 implementation review: PR #1047 (x154-minors) and PR #1063 (x154-f6)

Reviewed on 2026-12-07 against `origin` fetched the same day.

- PR #1047 is **already merged**: merge commit 951e0d4e is on `origin/main`, and the branch tip
  2cf23d3a is its merge base. The diff reviewed is `bcf54f01..2cf23d3a`, three commits. Anything
  below for #1047 is a follow-up, not a merge blocker.
- PR #1063 is open. Its tip is c06602bf and its base is 511530b1. The base does not contain #1047,
  but `git merge-tree` with the current `origin/main` is clean.

## Verdict

- #1063: no blockers. One major: two docs pages still list the engines that refuse a classifier
  outcome learner, and adaptive TMLE is missing from both. There are also two minors. The code is
  correct.
- #1047: no blockers and no majors. One minor docstring inaccuracy (`plot()`), and small docs
  points.

## PR #1063 (X154-F6): classifier outcome learner refusal

### Correctness, checked

- `atmle_result.py:885` (`_check_and_build`): the refusal runs on the raw spec
  `kwargs["outcome_learner"]` before `resolve_learner` and before any learner fit. The point,
  dose and mediation engines do the same on the raw spec. `plan_trial_effect` (line 950) and
  `fit_trial_effect` (line 1064) both start with `_check_and_build`, so the preview and the fit
  refuse together. Nothing before `_check_and_build` on the `study.py:9030` route fits a learner.
- `atmle_result.py:1177` (`refit_trial_effect`): this check sees *resolved* learners
  (`result.learners`) merged with the overrides. I checked that it does not refuse a valid refit
  (probe, gaussian and binomial):
  - The resolved default library on a gaussian outcome is `SuperLearner(task="regression")`, and
    `only_classifies` reads `False`. The plain refit and the share refit
    (`atmle_shared_estimator(...).refit`, which wraps the learner in `_TrainingShare`) both pass.
    `_TrainingShare.__sklearn_tags__` forwards the wrapped learner's tags.
  - An explicit regressor `SuperLearner(task=None)` passes.
  - On a binomial outcome, the resolved classification `SuperLearner` passes because the family
    is binomial.
  - The check therefore only fires for a classifier override. That is right: the frozen roles
    already passed the fit-time check.
- The only learner-tool route into a refit is `ATMLERefitter.refit`
  (`validation/_learner_families.py:1737`). It goes through `refit_trial_effect`, so learner swaps
  are covered.

### Nonzero witness, checked

I replaced each new call with `pass` in turn and ran `pytest -k classifier` on
`tests/unit/test_atmle_refusals.py`:

- With the `_check_and_build` call removed, `test_a_classifier_outcome_learner_on_an_integer_outcome_refuses_before_any_fit`
  fails (DID NOT RAISE).
- With the `refit_trial_effect` call removed, `test_a_regressor_on_the_integer_outcome_still_fits_and_a_refit_refuses_a_classifier`
  fails (DID NOT RAISE).

With the fix in place, the whole module passes (102 tests in about 1 s). `fits == 0` together with
the `no_engine` spy pins "before any fit" for both `planned_fits` and `estimate`.

### Findings

1. **Major, docs.** Two central lists of the engines that refuse a classifier outcome learner are
   now stale. Adaptive TMLE is missing from both:
   - `docs/technical-reference/nuisance-learners.md:85-87` reads "The point `TMLE`,
     `DoseResponseTMLE` and `MediationTMLE` fits refuse such an `outcome_learner=` before any
     learner".
   - `docs/technical-reference/scope-and-refusals.md:1173`, the "wrong by construction" row, lists
     point TMLE (and its forms), `DoseResponseTMLE` and `MediationTMLE`, and cites only
     `tests/unit/test_classifier_outcome_refusal.py`.

   The PR adds rows at `scope-and-refusals.md:346` and `adaptive-tmle.md:355`, but a reader of the
   general row would conclude that adaptive TMLE does not refuse. Fix: add adaptive TMLE
   (`AdaptiveTMLEMethod`) to both lists, and cite `tests/unit/test_atmle_refusals.py` in the row.
   I rated this major rather than minor because the general row is the one the nuisance-learner
   page links to. Downgrade it if you prefer.
2. **Minor, docs waiver.** The waiver's reason for `docs/user-guide/trial-with-external-data.md`
   is weak. Line 84 says "Any scikit-learn regressor and classifier works", and after this PR a
   classifier as the outcome learner on a non-binary outcome is refused. Fix: reword it to "a
   regressor for a continuous outcome, a classifier for a binary outcome and for the treatment and
   trial-membership models". Or give a waiver reason that is true.
3. **Minor, another entry point.** `cleverly.estimators.atmle.fit_adaptive_tmle` (`atmle.py`,
   listed in `__all__` and named in `nuisance-learners.md:73,268`) fits the outcome learner through
   `check_adaptive_inputs` and `_fit_checked` with no check. On an integer `outcome` with the
   default `outcome_family="gaussian"` and a classifier, it reads class labels silently, which is
   the F6 behavior. It is the engine API and is not on the API pages, so this is minor.

   Fix: call `refuse_classifier_outcome(outcome_learner, outcome_family)` at the top of
   `fit_adaptive_tmle`. The function does not use `missingness_learner` for the check, so moving
   the call into `check_adaptive_inputs` would mean adding an argument there. If this is left
   alone, say in the PR that the engine API is deliberately unchecked.
4. **Nit.** The `_check_and_build` docstring (`atmle_result.py:866-872`) lists what the preview
   refuses: learner specifications, bounds, split and input checks. It could name the
   outcome-learner/family check. The module docstring of
   `tests/unit/test_classifier_outcome_refusal.py` lists "the point, dose-response and mediation
   engines". Either add a pointer to `test_atmle_refusals.py` there, or leave it.
5. **Nit.** The tests do not cover the `SuperLearner`-of-classifiers branch on adaptive TMLE. The
   shared helper's own tests cover it, and the call site passes the spec unchanged, so this is
   acceptable.

Docstring rules: no new public docstrings. The comments are fine. Code-comment provenance
"(X154-F6)" is consistent with the helper's "(X156-F6)".

## PR #1047 (X154-F4, F5, F7, F8), already merged

### Checked

- **F4.** `n_folds=10` adds 45 fits, one per unordered pair. This matches the technical reference
  and the finding's probe counts.
- **F7.** The refusal now names `AdaptiveTMLEMethod(working_basis=...)`, and that field exists
  (`methods.py:2837`). The reference copy in `test_atmle_selection_equivalence.py` was updated in
  step; that file compares `str()` of both refusals. The new test forces the KKT path with
  `KKT_TOLERANCE=-1` and fails on the old message.
- **F5.** `plot()` delegates to `forest(self, **kwargs)`, as `TMLEResult.plot` does
  (`estimators/base.py:1887`). Targeted tests pass: refusals, selection equivalence, and the plot
  test.
- **F8 count.** `planned_fits(method=AdaptiveIPTWMethod())` at n=3000, p=5 reports "475 model
  fits, 8,550 candidate fits, upper bound, at least 75" for both a binary and a continuous
  outcome. The default is `n_folds=10` with `cross_fit=True`. "Up to 475 Super Learner fits" is
  accurate.
- **F8 time.** 1,223 s is 20.4 min, so "about 20 minutes ... on one core" is a fair rounding of the
  measurement (one BLAS thread). The finding's cell used a binary outcome, which the docs do not
  say. The reduced regressions are one-dimensional and the cost is dominated by the 55 propensity
  Super Learner fits, so the omission is unlikely to mislead. Adding "with a binary outcome"
  would make it exact.

### Findings

1. **Minor, docstring inaccuracy.** At `src/cleverly/estimators/atmle_result.py:782-783`, the
   `Returns` section of `plot()` says "the row carries the experimental label". It does not:
   - `forest`'s own Notes (`plotting/_forest.py:287`) say "The figure carries no note text. It
     does not mark an experimental fit".
   - In a probe, the figure's text is "estimate [95% CI]", "0.95 [0.72, 1.18]" and the subtitle.
     The experimental status and the projection caveat appear only in
     `cleverly.plotting.notes(fig)`.

   Fix: "One row for the trial effect. `cleverly.plotting.notes` on the figure says the interval
   is experimental and covers the working-model projection."
2. **Minor, docs.** At `docs/technical-reference/adaptive-iptw.md:57`, "(`planned_fits()` gives
   the count)" sits under an example that uses the `AdaptiveIPTW` estimator, which has no
   `planned_fits`. The method exists on the identified effect. Fix: name
   `effect.planned_fits(method=AdaptiveIPTWMethod())`.
3. **Nit.** At `docs/user-guide/methods-learners.md:218-223`:
   - The F8 disposition asked both pages to point to `planned_fits()`, and the user guide does not.
   - The rewrap left a ragged paragraph: line 219 is 102 characters, and line 221 is short
     ("matters. Fitting in sample (`cross_fit=False`)").
4. **Nit.** The `plot()` docstring copies `TMLEResult.plot`'s kwargs list, which omits `xlabel`,
   `ylabel`, `legend` and `figsize` from `forest`. The two siblings match, so this is acceptable.
   `forest`'s `*items` type list and its See Also name `TMLEResult` but not
   `AdaptiveTMLEResult`, which works as a mapping. Optional.
5. **Nit.** The forest row reads the raw key `ate`. The test pins this (`labels ==
   list(result.keys())`). It is fine if that matches the sibling convention.

## Commands run

The worktrees were in the scratchpad and have since been removed. I used `PYTHONPATH=<wt>/src`
and `OPENBLAS_NUM_THREADS=1`.

- f6: `pytest tests/unit/test_atmle_refusals.py` gave 102 passed. Each mutation (one call replaced
  with `pass`) made one test fail.
- f6: a probe of refits on a gaussian outcome (default library, regressor `SuperLearner`) and a
  binomial outcome (classifier `SuperLearner`), each plain and through the share refit. All
  passed.
- minors @2cf23d3a:
  - `pytest test_atmle_refusals.py test_atmle_selection_equivalence.py` gave 132 passed.
  - The plot test passed.
  - Probes of `planned_fits` and of `notes(fig)`.
- `python -m tests.docs_impact` on f6 lists `trial-with-external-data.md` as MISSING. The PR body
  waives it, and see F6 finding 2 on that waiver.
