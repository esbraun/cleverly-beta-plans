# X178-F2 fix plan: the DR-TMLE derived risk ratio is a refit

Finding: [X178-F2](../../../../external-review/library-audit-2026-12-06/findings/X178-F2.md).
Code branch: `claude/project-thread-h6som5`, the same PR as F1, F3 and the minors.

## The defect

`SensitivityFacade._evalue_row` (`assessment.py:7554`) declares the derived risk ratio branch
`execution="retarget"`, `cost="cheap"`. On a fit where `refits_reduced_regressions(result)` is
true (guarded DR-TMLE, and `AdaptiveIPTW`, which `DERIVED_METHODS` also admits: review 1 R8
measured 100 learner fits for one `evalue()` on a known-mechanism binary fit), that retarget
refits reduced regressions, so `run_all()` and a no-flag `assess()` run it by default: 780 L0
fits at n = 1,500 on DR-TMLE, about 65 minutes of CatBoost at n = 100,000. The inner
`sensitivity.derived_risk_ratio` answer is already pinned; the outer `evalue` entry is
evictable and recomputes from it, which breaks no rule (R10), and becomes pinned only as a
consequence of the `refit` row. The E-value's own note says "no nuisance model was refit",
which is false on both fits.

## Change

1. `_evalue_row`: when the branch is `_DERIVED_RR` and `refits_reduced_regressions(result)`,
   declare `execution="refit"`, `cost="expensive"`, `requires_replay="retarget_cached_nuisances"`,
   matching the guarded truncation-curve row (`assessment.py:1797-1818`). The cost class follows
   the truncation curve's: the work is the fit's reduced-regression stage, once.
   The eviction rule (`_cache_eviction_rule`) reads `execution`, so the answer is pinned with no
   further change; a test asserts it.
2. `run_all()` and `assess()` then defer the row with the next step naming
   `include_refits=True`, as for every refit (`assessment.py:3893`).
3. `_evalue_from_selection` (`evalue.py:1048-1055`): the `derived` part names the refit per
   method: DR-TMLE refits the reduced regressions on the fit's folds; `AdaptiveIPTW` refits the
   reduced regression of the outcome on the propensity in each targeting round. Elsewhere the
   text is unchanged.
4. Docs: `docs/user-guide/assessment.md` near lines 496-499 ("An E-value that needs one more
   outcome regression is a refit too") names the derived risk ratio of a DR-TMLE or
   AdaptiveIPTW fit; the status-contract section of `validation-methods.md` likewise.

## Tests

- `p06` as a unit test (L0 learners, n small, existing DR-TMLE fixture if one fits):
  `capability("evalue")` reads `refit`/`expensive`; a no-flag `assess()` and `run_all()` make no
  learner fit (counted with a wrapped learner) and defer `evalue` naming `include_refits=True`;
  `assess(include_refits=True)` runs it and the cache entry is pinned (`AssessmentCache.info()`).
- the same on `fit_iptw_known` (AdaptiveIPTW).
- consistency (R9): over derived kinds (DR-TMLE, AdaptiveIPTW known, a TMLE binary fit, a
  C-TMLE derivative fit), `capability("evalue").execution == "refit"` exactly when the derived
  computation records a `learner_fit` mark (the `_classify` wrapper of
  `test_assessment_cache_budget.py`). The inner `derived_risk_ratio` entry is pinned.
- witness: the existing E-value value on the DR-TMLE fit is unchanged under
  `include_refits=True` (same number as before the fix, `rtol=0`).

## Study impact

None: the number is unchanged; only when it runs and how it is filed move. `study moved: none`.
