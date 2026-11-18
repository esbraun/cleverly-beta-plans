# X106 K7a implementation review

Reviewer: independent subagent. Code: `claude/x106-part-k7` @ `76da5ac3` against main `b2cc2573`.
Plan: comparison-plan.md rev 2.1 (K7a only).

## Verdict: MERGE AFTER FIXES

The core change is correct. I checked outputs against the baseline worktree myself, not against the
branch's tests. Five fixtures (plain; a fit that warns, with a constant covariate and count weights;
a three-level candidate; polars with cross-fitting and `q_bounds`; a binary outcome with `rr`) gave
these results across baseline, candidate default, candidate `keep_fits=True` and candidate
`keep_fits=False`:

- Identical: `summary()`, `summary(detail="full")`, `_repr_html_`, `repr`, `to_frame()`, the
  entries (including influence-curve bytes), and the shown warning stream (class, message, order,
  source line; 9 warnings on the warn fixture).
- With fits kept: each fit's `fit_warnings` and `summary()` are identical, and the pickle
  round-trips.
- Also checked: `adjust_for_other_candidates=False` and `delta=` give equal results under both
  settings.

No package code reads `VariableImportanceResult.fits`. Every `.fits` hit is longitudinal. I passed
a `keep_fits=False` result to every public function in `cleverly.plotting`, `cleverly.sensitivity`,
`cleverly.validation` and `cleverly.assessment`. Each gave the same outcome as a baseline result:
the same refusal or TypeError, and none touches `.fits`. `serialize.dumps/save` reject VI results
on both versions, so serialization does not change.

`muted()` passes these checks: nested blocks restore the outer value, an exception resets it, a
copied context inherits it, and a muted block still records. A thread started inside the block
does not inherit it, which is the Python 3.13 default.

Other checks:

- Ruff and mypy are clean.
- Targeted tests pass, 492 in total: the retention, `variable_importance`, `fit_warnings` and
  plotting-matrix files.
- The VI-related tests in `test_documentation_api` pass, and so does `test_documentation_prose`.
- I did not run `nox -s docs`.

## Findings

1. **Medium: the summary tells a `keep_fits=False` user to read the fits, which then refuses.**
   `src/cleverly/_summary/vocabulary.py:3895-3896` (`fit_cautions`), used at
   `variable_importance.py:301-305`.
   - Scenario: a `keep_fits=False` run where some fit warns, such as a positivity cap. The summary
     prints "print each with result.fits[name].summary()", and following that advice raises
     `CapabilityError`.
   - Second problem: the user cannot find out *which* warnings made a row cautious without a full
     refit.
   - Fix: store each cautious candidate's warning-note texts, or their `fit_warnings`, in
     `ImportanceFacts`. Then give the `keep_fits=False` summary a note variant that prints those
     texts or says to rerun with `keep_fits=True`.
   - Knock-on: the plan's "summary text identical under both settings" holds only where no fit
     warns. Update `test_both_settings_report_the_same_thing` and the docs sentence
     (`validation-methods.md:3884`) to match.

2. **Medium (test gap, deviates from the plan): the refusal table does not reach the refusals it
   names.** `tests/unit/test_variable_importance_retention.py:289-327`.
   - All cases use `cross_fit=True` on a continuous Y without `q_bounds`. "a withheld clustered
     status" therefore raises the *outcome-scale* refusal. With `cross_fit=False` it raises
     nothing, because 4 clusters of 40 do not withhold.
   - "a candidate with missing values" raises the covariate-missing `DataError` inside the
     `_prepare` call for X1.
   - The third tuple element (the expected exception type) is never used, and every case asserts
     only `pytest.raises(Exception)`.
   - The plan asks for one representative each of fold policy, derivative arrays, outcome scale,
     withheld status and missing candidate. Fold policy, derivative arrays and withheld status are
     missing.
   - Fix: build one fixture per kind. For a withheld status, use few clusters with
     `cross_fit=False`, or estimated weights. Assert the expected class and a message fragment for
     each kind, and drop the unused tuple element.

3. **Low (test gap): the cautious-candidate witness is not discriminating.** `:82` and `:157-187`.
   - In the "a fit that warns" fixture, all three candidates are cautious
     (`cautious=('X1','X2','X3')`).
   - Scenario: a mutation that marks every candidate once any fit warns, or that reorders the
     list, passes every test.
   - Fix: add a fixture where only some candidates warn, for example a strongly confounded X1
     under tight `g_bounds`. Then add a mutation control that marks every candidate.

4. **Low (deviates from the plan): the baseline oracle checks the facts, not the rendered text.**
   - `test_the_stored_facts_are_what_the_fits_said` compares the stored facts with
     `_facts_from_fits`.
   - The plan asks for a test-local copy of the baseline `_importance_summary` and `__repr__` that
     read `fits`, compared on the text.
   - Fix: add the copy as the plan states, or record why the facts-level check suffices. I
     confirmed by hand that the text is identical to the baseline.

5. **Low: the result can be constructed in inconsistent states.** `variable_importance.py:120-125`.
   - `keep_fits` and `kept_fits` are independent public fields.
   - Scenario 1: `dataclasses.replace(r, keep_fits=True)` on a dropped result makes `fits` return
     `{}` silently instead of refusing.
   - Scenario 2: `keep_fits=False` with a non-empty `kept_fits` holds fits it refuses to show.
   - Fix: add a `__post_init__` check (`keep_fits` must equal `bool(kept_fits)`, given at least one
     candidate). Alternatively, use a single `kept_fits: Mapping | None` where `None` means
     dropped, and derive `keep_fits` from it.

6. **Low (docs): two inaccuracies.**
   - `validation-methods.md:3883`, "each of whose data carries the other candidates as
     covariates": this holds only under `adjust_for_other_candidates=True`. Say "by default".
   - The plan says the `fits` docstring states that `hasattr(result, "fits")` raises. The
     `Raises` text (`variable_importance.py:131-135`) does not say so. Add it, since `hasattr` does
     not catch `CapabilityError`.

7. **Nit: `ImportanceFacts` is missing from the public API.** It is in the module's `__all__` and
   is the type of a public field. It is not exported from `cleverly` and is not in
   `docs/api/object-index.rst` or `docs/api/results-assessment.md`, while `VariableImportanceEntry`
   is in all of these. The docs build is not nitpicky, so nothing fails. Add it next to
   `VariableImportanceEntry`, or say why it stays module-level.

8. **Nit: `muted()` has no direct unit test.** It is tested only through `variable_importance`.
   Add a small test to `tests/unit/test_fit_warnings.py`: a muted block records and does not show,
   nested blocks restore the outer value, and an exception resets it. The mutation controls in the
   retention file do catch a mute that drops recording or covers the fit.

## Not findings, checked

- The facts match what the old code derived, including the eager `summary()`. It costs about 1 ms
  per fit and shows no new warnings.
- The release witnesses detect a held pre-pass dataset and a held previous fit.
- With `keep_fits=True`, the fit loop now frees each prepared dataset entry early. This changes no
  output.
- A pre-existing issue outside K7: `cleverly.sensitivity` functions refuse a VI result with a
  *longitudinal* message. This is unchanged from the baseline.

## Response (implementer)

Fixed in `claude/x106-part-k7` (commit after `76da5ac3`):
1. `ImportanceFacts.cautions` now stores each cautious candidate's warning texts (`cautious` is a
   derived property). Under `keep_fits=False` the summary carries a new warning note
   `fit_cautions_listed` that writes the warnings out instead of pointing at `result.fits`; the
   default summary is unchanged. A summary-contract fixture ("importance without fits") fires the
   new code, and the technical-reference paragraph says the summary differs only there.
2. The refusal table now names the expected type and a phrase only that refusal writes, and each
   case reaches it: fold policy, candidate missing values (on the first candidate; the old case hit
   the covariate refusal), empty adjustment set, undeclared cross-fitted scale, and the withheld
   few-cluster status (two clusters with `q_bounds`). The derivative-array refusal precedes the
   pre-pass and keeps its own test in `test_ctmle_derivative_strategy.py`.
3. The warning fixture now warns on the middle candidate only (`cautious == ("X2",)`).
4. The rendered default summary is compared with the baseline across worktrees by the acceptance
   harness: the K7 digest covers `summary()`, `summary(detail="full")` and `repr`.
5. `__post_init__` refuses a result whose `kept_fits` disagrees with `keep_fits`.
6. Both doc gaps fixed (the other-candidates clause names `adjust_for_other_candidates=True`;
   the `fits` docstring says `hasattr` raises).
7. `ImportanceFacts` is exported from `cleverly` and listed on both API pages.
8. `test_muted_records_and_does_not_show` covers nesting and exceptions.
Targeted suites pass (retention, importance, documentation API, summary coverage and contract,
plotting matrix, prose tests).
