Merge after fixes for this scope. 0 blockers, 0 majors, 0 minors, 0 nits.

## Verified, no finding

Fresh static repeat of [entry findings 1 and 2](entry-review.md) and their
response at plans `28f2173512fb`. Reviewed only the remediation on
`codex/x314-treatment` since `6d5a3e7b3e6`, implementation `c5061766c05`
and tests `a5575dda2b1`. The parent reports 25 passing fixed checks.
No runs here. The independent hold remains in force.

1. **Blocker resolved.** In reduced.py the policy's positive-weight fold
   complement controls the signed quotient and slab prediction before
   division or model calls. The observed-arm filter further restricts
   fitting only. With or without evaluation, fold zero predicts both arms
   on rows 4 through 10 of the fixture. Changing row zero from .2 to .8
   cannot affect that batch, including on a partial qr refit. Unused
   slots stay zero. The endpoint test would catch division before masking.
2. **Major resolved.** In _nuisance.py and reduced.py the mapped evaluation
   prefix selects each model's active rows and each slab uses its own
   stratum intersection. With only B present, A skips evaluation in both
   pooled and foldwise fits. A genuine B exception reaches the shared log
   under fitting code 1 with fold, family and arm, withholding the companion
   while preserving production and training results.

The new test_treatment_isolation.py adds direct regression checks without
changing shared validation, exemptions or thresholds. No further remedy
is needed for these findings.
