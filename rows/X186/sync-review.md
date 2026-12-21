Merge after fixes. No fixes required. 0 blockers, 0 majors, 0 minors, 0 nits.

## Verified, no finding

- Reviewed staged _support.py blob 2ef3820e618 against e016075d85e and 643b4ae11e6. The cache wrapper and invalidation dependencies survive intact. The extracted _classify body retains X186 tie selection. Exact bound normalization precedes lookup and the support explanation follows it.
- Direct witnesses compared 63 calls against explicit fresh tables, checking classifications and influence-curve records. Instrumentation confirmed warm registered calls skipped _classify and explicit tables bypassed the cache. T01.binary at 0.9995 and C10.in_sample at 0.995 matched. Adjacent floats, narrow values, swapped bounds and rational aliases remained experimental. Windows longdouble has no extra precision here.
- Both tie orders, cross-engine explanations, mechanism-only cases and public linear and logistic derivative checks passed. Forcing relevance true broke the linear tie control as intended.
- Four additional warm comparisons replaced registered tables in memory. C10 won both orders, disappeared when removed and won again on restoration. An initial probe wrongly expected a bound warning even with every derivative row removed. The corrected probe verified that the fallback requires a measured procedure.
- No changes to shared tests, thresholds or exemptions in the resolution. Parent owns wider gates. No studies run.

## Findings

None.
