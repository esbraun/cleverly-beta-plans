# X128 plan review 3 (rev 3)

**Verdict: amend then implement.** The amendments are two sentences in section 3. There is no
blocker and no major finding.

Scope: a narrow repeat review. It checks that each review-2 finding is fixed by the rev 3 text and
that the changed text adds no new problem (`git diff 2ded6e2 bd9412f -- rows/X128/plan.md`).
Code: cleverly-tmle `main` @ 3adb64f, read only. No repository file was edited.

Counts: blocker 0, major 0, minor 1, nit 2.

## Review-2 findings

| finding | fixed by rev 3 | evidence |
| --- | --- | --- |
| R1 | yes for code, tests and docs; the release-notes part of the fix is not carried into section 3 (S1) | `plan.md:119-125`. Every dotted form in the tree names a module member (`KEEP_FITS_REFUSAL`, `variable_importance_support`, at `_support_rows.py:7408`, `_importance_assessment.py:12` and `tests/studies/variable_importance.py:6`). `import_module("cleverly.variable_importance")` matches the `importlib.import_module(...)` calls at `test_variable_importance_retention.py:264, 415`, `test_variable_importance_plan.py:31` and `test_variable_importance_max_t.py:358`. `` :mod: `` matches `tests/studies/variable_importance_law.py:26`. The bare forms that remain (`tmle.py:1476, 4352, 4490`, `discharge_practices.py:262, 304`, `test_selector_path_inference_reach.py:8`, `object-index.rst:146`, `results-assessment.md:42`) all name the function, so they go to `cleverly.rank_exposures` as the plan says |
| R2 | yes for both kinds of reference; the `property_differential.py` exception is kept (S2) | `plan.md:127-129`. As a prefix, the protected `from tests.studies import variable_importance` also covers the `_law` and `_properties` imports at `test_variable_importance_design.py:21-23` and `variable_importance_properties.py:68-69` |
| R3 | yes | `plan.md:132-134`. Its scope is wide (S3) |
| R4 | yes | `plan.md:174-178`, which matches `method-evidence/variable-importance.md:13-14` (both functions are cited there, and `varimpact` "targets a data-adaptive CV-TMLE parameter") |
| n1 | yes | `plan.md:84-85`. `document.py:1386-1391` calls `red_cells.report()` and `navigation.report()`. Navigation rewrites only the off-grid and pending blocks, and this study is on the grid, so "change nothing" is the right expectation |
| n2 | yes | `plan.md:19-23` |

## Findings

### S1 (minor). Section 3 does not exclude the past release notes from the passes

Evidence: section 1 keeps `release-notes-0.2.7.md` and `release-notes-0.2.9.md` as history
(`plan.md:96-97`), and R1's fix asked that every pass skip them. Section 3, however, excludes only
`tests/canonical/**` (`plan.md:131`). The function rules would rewrite
`release-notes-0.2.7.md:81, 90, 93` (`cleverly.variable_importance_plan()` and bare
`variable_importance`) and `release-notes-0.2.9.md:81`. The same gap applies to the archived
`reviews/notebook-review/` files, apart from `probes/ranking-exposures/sweep.py`
(`plan.md:97-99`). Fix: in section 3, say that the two past release notes and
`reviews/notebook-review/`, except `sweep.py`, are excluded from every pass alongside
`tests/canonical/**`.

### S2 (nit). The `property_differential.py` exception still licenses an edit

Evidence: `plan.md:131-132` still says "except the comment in
`tests/canonical/property_differential.py`". Both of its hits name the kept
`variable_importance_properties` module: the `:97` comment and the `:107` string
`"tests.studies.variable_importance_properties"`. The protected study module paths already keep
them, so the exception names an edit that must not happen. Review 2 asked for this to be dropped,
and the rev 3 remediation table does not mention it. Fix: drop the exception.

### S3 (nit). The residual grep's hit list is long

Evidence: `grep -rIn -i --exclude-dir=.git "variable.importance\|importance"` matches 1119 lines in
123 files on `main`. Of those files, 38 are under `tests/canonical/` (manifests that are kept
as recorded). Matching each hit by hand to the keep list is workable but noisy. Optional fix:
exclude `tests/canonical` and the paths kept by S1 from the residual grep, and check them with a
separate `git diff --stat` that shows they are untouched.

## Remediation (plan rev 4)

Minor and nit findings only, so the review loop ends here (guide/process.md, Repeating a review).

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| S1 | adopted | 3 | release notes and the review archive excluded from every pass (the implementation already did) |
| S2 | adopted | 3 | the `property_differential.py` exception dropped |
| S3 | adopted | 3 | residual grep runs outside the kept paths; those are checked with `git diff --stat` |
