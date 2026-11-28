# X122 part (e) implementation review

Verdict: merge after fixes (all findings are minor or nit; none blocks the next step).

Counts: blocker 0, major 0, minor 4, nit 2.

Reviewed: `git diff origin/main...HEAD` on `claude/project-thread-mx4cit` (3 commits, `ae14ce85`,
`f1b472eb`, `40c18766`) against `rows/X122/plan-e.md` rev 3.

## Verified, no finding

- Check 1, plan conformance: every scope item in plan sections 1, 3.1, 3.2, 4, 5 and 7 is built.
  The diff touches only the 14 files those sections name. No shared notebook infrastructure,
  estimator, option or study changed.
- Check 2, scikit-learn floor: `pyproject.toml:35` sets `scikit-learn>=1.8`. I downloaded the
  1.8.0 wheel into a scratch venv. `LogisticRegressionCV.__init__` there has
  `l1_ratios="warn"`, `penalty="deprecated"` and `use_legacy_attributes="warn"`, and with
  `penalty="deprecated"` and `l1_ratios=(1.0,)` it resolves to `penalty="l1"`. I ran the
  library's lasso settings (`Cs=np.logspace(-3, 2, 8)`, `cv=5`, `saga`, `neg_log_loss`,
  `max_iter=2000`, seed 5, 300 rows) on 1.8.0 and on 1.9.1. On both, the new form fits with
  warnings set to error, the old form prints 3 `FutureWarning`s, the largest probability
  difference is 0.0, `C_` is the scalar 0.71969 in the new form and `[0.71969]` in the old, and
  `np.ravel(C_)[0]` is equal for both.
- Check 2, `C_` read: `_mechanism_fit.py:190` gives the same value for the legacy array, the new
  scalar, and the unfitted fallback `params.get("C", 1.0)`. Under the new layout `n_iter_` is
  `(n_folds, n_l1_ratios, n_cs)`, and `.max()` still reads it. Traced the standalone default lasso
  (`StandardScaler` then `LogisticRegressionCV`) through `describe_mechanism` to a finite `C`
  (`test_the_default_lasso_runs_as_a_standalone_treatment_learner`). Nothing in `src/` reads
  `coefs_paths_`, `scores_` or `l1_ratio_`.
- Check 3, tests: `TestLibrary` passes (13 tests, 1.05 s). Mutation controls, run on a scratch
  copy of `src` and `tests` placed first on `PYTHONPATH`:
  (a) restoring the old `C_[0]` indexing fails the standalone test and the `[False]` layout test;
  (b) `l1_ratios=(0.0,)` fails the equal-prediction test.
  Notebook callback: I ran the page's fast cells into a namespace. `check` passes. It fails when
  the declared booster's `max_depth` drifts from the probe's, and when the printed kept set
  changes.
- Check 4, numbers: every decimal and count in the readings matches its stored output or
  `summary.log`. Re-running `summarize.py` on the committed `sweep.csv` rewrites `summary.log`
  byte for byte. The "193 (unscreened)" count equals `sweep.csv`'s `unscreened_covers.sum()`.
  "In the order they entered the lasso" is `screen_by_outcome`'s documented floor rule
  (`screeners.py:425`). The evidence row "this page's simulated data at 500 patients, with a
  deliberately overfit regression tree" is backed by `tests/studies/bounded_cv_laws.py:103-106`.
- Check 5, provenance: `src/cleverly/learners/library.py` appears only under
  `study_module_sha256`, which is recorded but not gated. It is in no manifest's
  `reference_sha256` (I scanned every `manifest.json`). Predictions are bit-identical, so no
  study moves and `provenance-revisions.md` needs no row. No new docstrings in `src/`. No
  compatibility code. No 3.11 to 3.13 difference. The `rtol=1e-10` pin compares two fits in the
  same process, and the measured difference is 0.
- Check 7: the page uses only the existing `plotting.learners` and `plotting.overlap`. The diff
  adds no exemption.
- Check 8: `tests.docs_impact` with `pr-body-e.md` reports PASS. The waiver for
  `nuisance-learners.md` is true: line 123 still describes an L1 `saga` fit over
  `np.logspace(-3, 2, 8)` chosen by 5-fold log loss. `methods-learners.md:224-226` already
  documents the `l1_ratios=(1.0,)` form.
- Check 9: there are 23 notebooks (22 simulated including `plots`, plus TWINS). The examples index
  says 22 and the 23rd. `docs/README.md` says 21 tutorials plus TWINS, which excludes `plots`
  as before. The health-program count goes from 14 to 15. The toctree places `learner-choice`
  after `cross-fitting`. The `example-notebooks.md` row is updated. `REFIT_CELLS =
  ("refutation",)` is the only refit cell. No stored output has a stderr stream, and executing
  the cells emits no warning.

## Findings

### m1 (minor): the probe-settings check covers only part of the learners

`tests/unit/tutorial_semantics/learner_choice.py:76-98`. `_check_settings` compares the booster
parameters, `n_knots`, the fold counts, `q_bounds`, the noise width and `min_retain`. It does not
compare the candidate lists, the non-booster candidates, or the outcome ensemble's `clip`. The
readings' "190 of 200" and the screening numbers describe the probe's ensembles.

Failing state: I ran the page's cells and then edited the namespace. Replacing the outcome
`("linear", LinearRegression())` with `RidgeCV()` passes `check`. Setting the outcome ensemble's
`clip=None` also passes. The plan (m2 in its revisions table, and section 4) says the learners
are compared "through `get_params`".

Smallest fix: move the ensemble construction in `sweep.py` into a factory, for example
`ensembles(seed)`, and have the callback compare it with the notebook's ensembles. Compare
`get_params(deep=True)` with estimator objects mapped to `type` and their own params, or compare
`repr` with `random_state` set to 52. Alternatively, add `library` names, candidate types and
`clip` to `CONFIG` and assert them.

### m2 (minor): the drop counts in the dropdown do not say they come from the all-rows screen

`docs/examples/learner-choice.ipynb`, cell `screening-reading` (Details dropdown). The page says
"The screen dropped `medication_burden` in 147 of them and `age` in 162". `summarize.py` counts
`kept_<name>` from `screen_by_outcome` run on every row (`sweep.py`, `kept = screen_by_outcome(...)`).
The fit's own screen runs per training fold, and the paragraph above says its sets can differ from
the all-rows set. A reader takes the counts as the fitted screen's.

Fix: "The all-rows screen, as printed above, dropped ...".

### m3 (minor): the default lasso's mechanism record now says `penalty="deprecated"`, `l1_ratio=None`

`src/cleverly/estimators/_mechanism_fit.py:194-209`. The record reads `params["penalty"]`, which
is now `"deprecated"`, and `params.get("l1_ratio")`. `LogisticRegressionCV` names that parameter
`l1_ratios`, so the read gives `None`. Before this change the default lasso recorded `"l1"`.
`sensitivity/_mechanism_stack.py:274` (`_resolved_penalty`) would classify this record as `"l2"`.
Today that is unreachable, because `_learner_refusal` refuses every `is_cv` fit first
(`_mechanism_stack.py:288`). The record is still wrong for an L1 fit, and reordering the
refusals would produce a wrong `"l2"` stack.

Fix: for `LogisticRegressionCV`, record `l1_ratio` from the fitted `l1_ratio_`
(`np.ravel(...)[0]`) or from `l1_ratios`. Add an assert in
`test_the_default_lasso_runs_as_a_standalone_treatment_learner`, or in the layout test, that the
recorded `l1_ratio` is 1.0. Same pattern: no other `l1_ratio` read exists in `src/`.

### m4 (minor): `use_legacy_attributes=False` will warn again on scikit-learn 1.10

`src/cleverly/learners/library.py:76` and `tests/unit/test_learners.py:812-825`. The 1.9.1
docstring says "`use_legacy_attributes` will be deprecated in version 1.10 and be removed in
1.12". Versions float, and 1.10 is the next release. When it ships, passing the argument
explicitly will most likely raise a `FutureWarning`. The no-warning test would then fail, and the
page's default-fit cell would print warnings again. In 1.12 the argument becomes a `TypeError`.
The same applies to the `[True]` case of the layout test and to
`tests/unit/test_ctmle_candidate_sequences.py:795`.

Fix, cheap now: pass `use_legacy_attributes=False` only when
`sklearn.__version__ < 1.10`, a library-version branch that CLAUDE.md allows. The `np.ravel` read
already handles both layouts. Otherwise, record the expected break as a known follow-up in the PR
body.

### n1 (nit): the callback's comment claims a check it does not make

`learner_choice.py:115-116`: "and its interval is narrower than the gap the naive comparison
shows". No assertion follows. Drop the clause or assert it.

### n2 (nit): the page compares risks across the two losses

Cell `default-fit-reading`: "whose risk of 0.7301 is the worst in the table". The table mixes log
loss and squared error, and the `weights-reading` cell tells readers to "Compare risks within a
model only". The callback asserts only the treatment-model argmax. Write "the worst of the
treatment model's candidates" instead.

## Check 6, the same pattern in sibling modules

- `C_[0]` reads: none remain in `src/` or `tests/`.
- `penalty="l1"` with `LogisticRegressionCV`: `tests/unit/test_learner_seeding.py:95` (`_saga`).
  It predates this change and silences its `FutureWarning` at line 74. It will raise a
  `TypeError` once scikit-learn removes `penalty` (1.10). Not caused by this diff, but it shares
  m4's timing.
- `docs/technical-reference/validation-methods.md:1559` names `penalty="l1"` in the `l1_penalty`
  refusal row. That is still accurate for `LogisticRegression` on 1.8 and 1.9. Out of scope.
