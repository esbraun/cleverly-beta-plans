# X143 part 1: implementation review 1

- Reviewed cleverly-tmle commit: `26fc8a429248c7e8f196db213735453451fe375a` (branch
  `claude/project-thread-1qxgmk`, baseline `4e57880a`). HEAD was `d7af9216` when the review
  started; `26fc8a42` changes only `docs/technical-reference/validation-methods.md` and one
  docstring in `marginal.py`, and both are covered below.
- Date: 2026-12-07
- Plan: `rows/X143/plan.md` rev 5
- Verdict: **REMEDIATE**

## What was checked

- Diff `4e57880a..HEAD -- src tests`, read line by line against the baseline and the plan.
- Ran (one core): the new X143 tests in `test_simulated_confounding_point_laws.py` and
  `test_simulated_confounding_missing_laws.py`, plus the selected tests in the longitudinal,
  survival and continuous modules (all pass); all of `test_marginal_sensitivity.py` (71 pass);
  the calibration and separation tests in `test_simulated_confounding.py` (pass);
  `test_fit_warnings.py`, `test_thread_limit.py` and `test_docs_map.py` (pass);
  `test_keep_learners_sites.py` (**fails**, finding 1); ruff (**fails**, finding 2); mypy on the
  five changed source modules (clean).
- Ad hoc probes: `sklearn.base.clone` and `get_params` of `_LinearQuantile` (`{'quantile': 0.3}`);
  a pickle round trip of a fitted `_LinearQuantile` (works); zero, large-constant and shifted
  outcomes (all stay on the dual route); a near-separated law (two rounds at 20,000 x 50, five
  rounds at 6,000 x 150, where the verdict is `True`); the overlap law at 20,000 x 50 (one round,
  1,000 pairs); a K = 3 law with n = 7, smaller than the batch (agrees with the dense programme);
  a single-class target (finding 5).
- Equivalence points with no finding: calibration rows come out in the baseline's order (names
  outer, then treatment or components, then outcome). Recorded-row handling is identical whether
  or not the masks are all True. The `np.mean` and `np.average` weighting is unchanged. Vector
  components without levels still take the Gaussian branch. The Gaussian branch indexes
  `data.covariates[:, block][recorded]`, which equals the baseline's
  `data.covariates[recorded][:, block]`. In the survival path, `models is None` and
  `model.model is None` give the baseline's methods, and the cached verdict is computed only
  when `models` is not None. `solver_` is reset at the start of each fit, so a refit holds no
  stale value. The constraint-generation loop ends because each round adds at least one
  inactive pair. `status != 0` maps to `False` as before. Neither `_BinaryModel` nor
  `_LinearQuantile` is held by any result, so serialization is unaffected. I found no shared
  mutable state that `map_parallel` workers could race on.

## Findings

1. **blocker**: `tests/unit/test_keep_learners_sites.py:81` (with
   `src/cleverly/sensitivity/simulated_confounding.py:1673-1675` and
   `src/cleverly/sensitivity/marginal.py:728`).
   Problem: the static fit-site gate fails on the branch. The `LogisticRegression.fit` calls moved
   from `_binary_calibration` to `_binary_model`, and `_LinearQuantile._fit_primal` adds a new
   direct `QuantileRegressor.fit`. The test reports the three unfiled sites
   (`marginal._fit_primal`, `simulated_confounding._binary_model` twice). Once those are allowed,
   its stale-entry assertion also fails on `("cleverly.sensitivity.simulated_confounding",
   "_binary_calibration")`, which no longer fits directly. The fast suite is red.
   Wanted fix: in `ALLOWED`, rename the `_binary_calibration` entry to `_binary_model` (reason
   `_CHECK`) and add `("cleverly.sensitivity.marginal", "_fit_primal"): _INSIDE`, since the
   primal fit runs inside `_LinearQuantile.fit`, which `fit_learner` files. Then rerun
   `test_keep_learners_sites.py`. This was missed because only the files the plan names were run:
   run the static gates (`test_keep_learners_sites.py`, `test_fit_warnings.py`) on any change
   that moves a `.fit(` call.

2. **minor**: `src/cleverly/sensitivity/marginal.py:642` (introduced by `26fc8a42`).
   Problem: `ruff check` fails with E501 (101 > 100 characters) on the rewritten docstring line
   ("programme: maximize ``y'd`` subject to ..."). The lint job fails.
   Wanted fix: rewrap the docstring paragraph to 100 columns and rerun `ruff check` over the tree.

3. **major**: `src/cleverly/sensitivity/_simulated_confounding_longitudinal.py:615-631`.
   Problem: this is a peak-memory regression against the baseline. The `prepared` cache keeps
   `kept = design[keep]` (a copy of the baseline design whenever `keep` is a boolean mask, which
   it always is) and `weights[keep]` for every binary node and the outcome until `_calibrate`
   returns. The baseline held one transient copy at a time. With T binary nodes, peak memory now
   grows by (T + 1) designs (for example 1M x 100 and T = 10 is about 8.8 GB). The row is about
   removing per-covariate design copies, and this adds per-node copies that persist.
   Wanted fix: use `design` and `weights` uncopied when `keep` is all True, as
   `_calibration_target` does. Better still, compute one node's rows for every name before
   moving to the next node (keyed by `(name, node)`), then emit them in the baseline's
   names-outer order, so only one node's copy is alive at a time. Add an assertion, for example
   that `prepared[key][1] is design` on a fixture with no censoring, so the copy cannot come back.

4. **minor**: `src/cleverly/sensitivity/simulated_confounding.py:1668-1669` and `:1856`.
   Problem: (a) `_binary_model` copies `design[carried]` for the separation test even when every
   weight is positive, a full transient design copy per binary target (4 GB at 1M x 500). The
   baseline did the same, but scope step 1's 1M x 500 confirmation will measure it.
   (b) `_calibrate` keeps every `_CalibrationTarget`, each with its own `design[recorded]` copy,
   alive for the whole name loop. On a fit with a missing treatment and a vector treatment, the C
   components share one mask but hold C copies, plus one for the outcome. The baseline held one
   transient copy at a time.
   Wanted fix: (a) `design if carried.all() else design[carried]` (and likewise for `target`).
   (b) Share the masked design between targets whose `recorded` arrays are equal: compute the
   treatment mask's design once and pass it to each component's `_CalibrationTarget`.

5. **minor**: `tests/unit/_simulated_confounding_support.py:373-401`, and the plan's
   single-class witness.
   Problem: the "frozen baseline" `_dense_classes_separate` is not verbatim. It drops the
   baseline's `if not np.any(keep): continue`, so on a single-class target it builds a zero-row
   programme and returns `False`; I checked that it does not raise. The baseline raised
   `ValueError` from `vstack`. The plan's witness ("a single-class target raises `ValueError` in
   both versions") is absent, and the new explicit `ValueError` in `_classes_separate` is
   untested.
   Wanted fix: restore the `continue` in the frozen copy so it matches `4e57880a` byte for byte
   in logic. Add a test that both `_dense_classes_separate` and `_classes_separate` raise
   `ValueError` on `np.zeros(n)`, with the new message matched.

6. **minor**: `tests/unit/test_simulated_confounding_point_laws.py:880-893`.
   Problem: the plan's overlap work guard (n = 20,000, p = 50 overlap: the largest restricted
   programme under 10% of the pairs) is missing. The near-separated guard asserts no verdict and
   no minimum round count, so a change that exits after one round would pass it vacuously. At
   6,000 x 150 the "near-separated" law is in fact separable (verdict `True`, five rounds), which
   the docstring does not say.
   Wanted fix: add the overlap case (one restricted programme, at most 0.10 n pairs). In the
   near-separated case assert `len(records) > 1` and the verdict (`False` at 20,000 x 50, `True`
   at 6,000 x 150, or compare with `_dense_classes_separate` where it fits in the fast tier), and
   correct the docstring.

7. **minor**: `tests/unit/test_simulated_confounding_missing_laws.py:239`.
   Problem: the plan says the caller's zero-weight mask is covered by the calibration witnesses.
   The weighted fixture's weights are `uniform(0.5, 2.0)`, so `carried` is all True and the
   zero-weight path of `_binary_model` (separation test on the carried rows, fit on all rows) is
   never compared with the frozen baseline.
   Wanted fix: set the weight of a few rows of `_binary_weighted_fit` to zero (or add a second
   fixture with zero weights), assert `np.any(fit.data.weights == 0)`, and keep the `==`
   comparison.

8. **nit**: `tests/unit/test_marginal_sensitivity.py:969-990`.
   Problem: the plan's end-to-end witness compares with "the baseline values, recorded from the
   baseline run". The test instead compares a `_LinearQuantile` factory with a `QuantileRegressor`
   factory, both on the candidate. That is a valid equivalence check, but it does not exercise
   the default candidate set (`quantile_learner=None`) with its linear-against-boosted selection.
   Wanted fix: either add a default-path assertion (`quantile_learner=None` gives the same bounds
   as the run with `_default_quantile_candidates` patched to `QuantileRegressor`), or align the
   plan's wording with the test as written.

9. **nit**: `tests/unit/test_simulated_confounding_point_laws.py:898`.
   Problem: the docstring says "two tests, two fits", but the test counts only separation tests.
   Wanted fix: count `LogisticRegression.fit` calls too, or drop "two fits".

10. **nit**: `src/cleverly/sensitivity/marginal.py:681`.
    Problem: if every sample weight is zero, the fit raises numpy's "zero-size array to reduction
    operation maximum". scikit-learn's own message is "Sample weights must contain at least one
    non-zero number".
    Wanted fix: when `not carried.any()`, raise a `ValueError` that says so (or fall through to
    `_fit_primal`, which gives scikit-learn's message).

11. **nit**: `src/cleverly/sensitivity/marginal.py:667, :735`.
    Problem: `# numpydoc ignore=PR01,RT01` on `fit` and `predict`. `.claude/rules/docstrings.md`
    reserves the inline ignore for findings "nobody can fix", and these parameters can be
    documented. The class is private, so nothing renders it, and there is precedent in
    `learners/torch/_transformer_module.py`.
    Wanted fix: document `X`, `y`, `sample_weight` and the return under Parameters and Returns,
    or leave as is if the private-class precedent is accepted.

## Remediation

| finding | adopted | change |
| --- | --- | --- |
| 1 | adopted | `test_keep_learners_sites.py` `ALLOWED`: `_binary_calibration` renamed to `_binary_model` (`_CHECK`, a post-fit calibration that keeps nothing); `("cleverly.sensitivity.marginal", "_fit_primal"): _INSIDE` added (the primal fit runs inside `_LinearQuantile.fit`, which its outer learner holds). Shared-test edit, noted in the PR body; the gate fails if either entry goes stale |
| 2 | adopted | docstring rewrapped |
| 3 | adopted | longitudinal calibration prepares one binary target at a time and reads every name before the next; no copy when the mask is all True |
| 4 | adopted | `_binary_model` skips the copy when every weight is positive; `_calibrate` keeps one masked design per recorded-row mask, shared by vector components |
| 5 | adopted | frozen dense copy restores `if not np.any(keep): continue`; single-class witness: both raise `ValueError` |
| 6 | adopted | overlap work guard restored (lost in an edit); near-separated guard asserts the dense verdict (overlap at 20,000 x 50, separable at 6,000 x 150) and more than one round |
| 7 | adopted | ten zero-weight rows in the weighted fixture, asserted present |
| 8 | adopted | default-candidate end-to-end test against the baseline candidate set, 1e-8 |
| 9 | adopted | docstring |
| 10 | adopted | all-zero weights raise `ValueError` naming the cause; witness |
| 11 | rejected | private class, existing precedent in the package; the parameters are scikit-learn's estimator protocol |
