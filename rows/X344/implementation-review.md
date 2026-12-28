**Verdict: merge after fixes.** No code path gives a wrong count, cap or verdict. One row sentence is false for a fit that the row licenses.

Counts: blocker 0, major 1, minor 2, nit 2.

Scope: `git diff 9055fced...e75d2025`, plan rev 5.

## Verified, no finding

- **Tests run.** The nine affected test modules: 802 passed. The `static` tier: 11,778 passed. Ruff check and format are clean on the changed code, and mypy is clean on `_design_width.py` and `_interpretation.py`. The full fast suite, `nox -s docs` and `tests.docs_impact` were not run.
- **Check 1, plan conformance.** Sections 3 to 5 are built except the items that wait for the study. Nothing outside the plan changed.
- **Check 2, traced counts.**
  - `ContinuousSurvivalTMLE`: 6 columns with the default library and 3 covariates, 45 with a declared class.
  - `ContinuousLongitudinalTMLE`: 0, 7 and 14 by `terms`.
  - `LTMLE`: 7 with main terms, 35 with products, 42 with all squares. Each equals the rank of the fitted design.
  - Pooled hazards on law LT1, fitted here: 3 and 9, equal to the rank.
  - Unset censoring learner, collaborative fit, iterated fit and joint network: as the plan states.
  - Dose on atoms: 9 (4 atoms) and 27 (13 atoms) by the density route, infinite by the classifier route.
- **The merge with X341 is right for the dose row.** The bound needs a count for the treatment model. A forest as outcome or treatment model is also refused in sample by the Donsker axis, so `counted_models={"treatment"}` leaves no gap. The other capped rows take discrete treatments only, so the infinite count of a continuous dose withdraws no other reading.
- **Check 3, mutations.** 25 single mutations of `src` ran in a scratch copy, each against selected tests. 22 failed at least one test. The other three are in minor 1. They covered the interaction count, unread learners, strata, the first node only, the censoring fallback, the collaborative override, the joint network, swapped clocks and records, atoms, the ratio route, and the caps of O5, `path_pit` and `censored_pit`.
- **Study code.** Cells, roles, replicates, switches, target times, gates, withheld readings and the outcome rule match the plan. The step-up record follows its rule. Seeds are distinct, and the added covariates use a stream apart from the law's. The nuisance-only route equals the full fit bit for bit on the two tested cells, and on S4, P1, P3, P4, R8, K1, T2, T3 and K2 (2 samples each at n = 400). The module list matches the imports.
- **Check 4, numbers.** 15%, 18%, 33%, 45%, 97%, over 99%, 3% and 6% match the plan's evidence files.
- **Checks 5, 7 and 8.** Tiers and compatibility rules hold. Every reader found of the count, the caps and the crowding clauses handles infinity and `None`. No verdict reads a learner's name or penalty beyond the column count.

## Findings

### Major 1. The two panel rows say that an uncounted model is not covered, and they cover it

`src/cleverly/validation/_interpretation.py`, `_crowding_of_a_test`, used by the `LTMLE` rows of `path_pit` (survival and censoring).

- **Input.** A ten-fold hazard `LTMLE` on law LD with `RandomForestClassifier` for the hazards and the censoring. Its count is `None`. With n set to 2,000, `scope.mismatches` is empty for both clocks, so the row licenses the verdict. The default Super Learner also counts `None`.
- **Problem.** The sentence ends "one whose columns cannot be counted is not either". The code, the plan (section 2a) and the docstring of `counted_models` say that the covariate caps answer for such a learner.
- **The test holds the false text.** `test_a_capped_row_says_which_models_it_leaves_out` asserts the clause on every row, while its own comment says that a tree is covered on the calibration tests.
- **Fix.** On the two panel rows, say that a model with no such columns, such as a tree or the default library, answers to the covariate cap alone, and that a model whose columns cleverly cannot read is not covered. Change the test to match.
- **Same pattern elsewhere.** The four Cox rows are correct: their count is always a number or infinite. The cross-fitted interval rows name the model that needs a count beside this clause, and the in-sample ones refuse a tree as outside the Donsker classes. Only the two panel rows are wrong.

### Minor 1. Parts of `node_columns` have no witness

`src/cleverly/_design_width.py`, `node_columns`. Three mutations pass the panel tests:

- `indicators = False`;
- a treatment width of 1 in place of `sum(blocks)`;
- `None` in place of infinity in the `except` branch.

The first matters inside the row's scope: `PolynomialFeatures(2)` with squares repeats the indicator of a binary treatment, and the panel tests use `interaction_only=True` only. The code is right there (42 columns, rank 42). The second matters only for designs that no row covers.

**Fix.** Add a panel case with `PolynomialFeatures(2, include_bias=False)` that compares the count with the rank. Add one direct call on data that raises, which must read infinite.

### Minor 2. The panel figures have no source in the repository

`_WIDE_PATH_LD` in `_interpretation.py` states 97%, over 99%, 3% and 6%. They come from pilots of 300 and 600 fits in the plans repository. `calibration-columns` has no panel cell, so no later artifact will replace them, unlike the figures of the Cox rows.

**Fix.** In the docs step, put the four rates with their fits and Monte Carlo errors on the `longitudinal-calibration` page, marked as pilots outside the gates.

### Nit 1. The docstring of `FitConfiguration.fitted_columns` is wrong for some fits

It says `None` "on every other fit". A dose with a continuous part, a dose by the classifier route and an iterated-mean `LTMLE` read infinite. **Fix.** Say that these read infinite.

### Nit 2. The pooled count is tested on a panel that the fit refuses

`test_an_unset_censoring_learner_reads_the_treatment_learner` sets `hazard_pooling="pooled"` on law LD, which has time-varying covariates, so `refuse_pooled_designs` would stop that fit. **Fix.** Use a real pooled fit on law LT1. It gives 3 with main terms and 9 with products.

## Remediation at 78f40089

| finding | fix |
| --- | --- |
| major 1 | the two panel rows say that a tree, a forest or the default library answers to the covariate cap alone, and the test compares the sentence with what the scope covers |
| minor 1 | three panel tests: squares of the treatment, two decisions, and a panel that cannot be read. The first two fail under the mutations |
| minor 2 | goes on the `longitudinal-calibration` page in the docs step |
| nit 1 | the docstring names the fits that read infinite |
| nit 2 | a real pooled fit on law LT1, 3 and 9 columns |

The [repeat of both reviews](reviews-repeat.md) found that lost fits did not reach the ungated readings. Fixed and clean at `fcc4c4cb`.
