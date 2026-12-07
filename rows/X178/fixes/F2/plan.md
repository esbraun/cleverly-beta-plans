# X178-F2 fix plan: the DR-TMLE derived risk ratio is a refit

Finding: [X178-F2](../../../../external-review/library-audit-2026-12-06/findings/X178-F2.md).
Code branch: `claude/project-thread-h6som5`, the same PR as F1, F3 and the minors.

## The defect

`SensitivityFacade._evalue_row` (`assessment.py:7554`) declares the derived risk ratio branch
`execution="retarget"`, `cost="cheap"`. On a fit where `refits_reduced_regressions(result)` is
true (guarded DR-TMLE; adaptive IPTW does not reach the derived branch), that retarget refits
every reduced regression on every fold (`_derived.py`), so `run_all()` and a no-flag `assess()`
run it by default: 780 L0 fits at n = 1,500, about 65 minutes of CatBoost at n = 100,000. The
answer is also filed evictable, against the eviction rule ("an answer that refits or fits a
learner is pinned"). The E-value's own note says "no nuisance model was refit", which is false
on that fit.

## Change

1. `_evalue_row`: when the branch is `_DERIVED_RR` and `refits_reduced_regressions(result)`,
   declare `execution="refit"`, `cost="expensive"`, `requires_replay="retarget_cached_nuisances"`,
   matching the guarded truncation-curve row (`assessment.py:1797-1818`). The cost class follows
   the truncation curve's: the work is the fit's reduced-regression stage, once.
   The eviction rule (`_cache_eviction_rule`) reads `execution`, so the answer is pinned with no
   further change; a test asserts it.
2. `run_all()` and `assess()` then defer the row with the next step naming
   `include_refits=True`, as for every refit (`assessment.py:3893`).
3. `_evalue_from_selection` (`evalue.py:1048-1055`): on such a fit the `derived` part says the
   ratio was retargeted from cached primary nuisances and the reduced regressions were refit on
   the fit's folds; elsewhere the text is unchanged.
4. Docs: the capability table row in `docs/technical-reference/validation-methods.md` ("Which
   operations each result family runs") and the "Checks that cost more on some fits" list in
   `docs/user-guide/assessment.md` name the DR-TMLE derived E-value beside the truncation curve.
   `tests/unit/test_assessment_coverage_table.py` regenerates whatever table it rebuilds.

## Tests

- `p06` as a unit test (L0 learners, n small, existing DR-TMLE fixture if one fits):
  `capability("evalue")` reads `refit`/`expensive`; a no-flag `assess()` and `run_all()` make no
  learner fit (counted with a wrapped learner) and defer `evalue` naming `include_refits=True`;
  `assess(include_refits=True)` runs it and the cache entry is pinned (`AssessmentCache.info()`).
- control: a TMLE fit of the same binary outcome keeps `evalue` as `summarize`/`retarget` cheap
  and evictable (the change is keyed to the refit predicate, not to the branch).
- witness: the existing E-value value on the DR-TMLE fit is unchanged under
  `include_refits=True` (same number as before the fix, `rtol=0`).

## Study impact

None: the number is unchanged; only when it runs and how it is filed move. `study moved: none`.
