# X155-F4 fix progress

- Branch: cleverly-tmle `claude/x155-f4` (from main bcf54f01), commits 097bb34a + docs commit.
- Change: `DirectRiesz.support_tuning` ("user" for a theorem tuning with penalty/c2/inner_folds off
  "cv"/0.1/5) and `support_dictionary` ("declared_sieve" for a user Sieve of kind sieve); point and
  regimen `support_options` use them; `RIESZ_OPTION_VALUES` gains both values; regimen mixed-kind
  rule skips "sieve". Built on main, not X182's branch (none of X182's branches touch these lines).
- Tests: 5-case key test + point label test (test_riesz_direct.py), regimen label test
  (test_riesz_longitudinal.py); all fail without the src change except the default control.
  tests/unit/test_riesz_*.py: 668 passed. ruff, mypy clean. docs_impact PASS with pr-body.md.
- Review 1: merge after fixes; all fixed or answered (review-impl-1.md). Review 2 next.
- Review 2: merge (review-impl-2.md); nits fixed. PR #1050 opened. Next: merge after green CI, tell coordinator.
