Implement

# X190 plan review, rev 2

Plans commit `b02c5f3c17519e0e95acaf16cc9c436ae4141c55`. Library commit `6a08da3dad963ac066f1ece5abcb7a0e8b53be9c`. Static repeat review of finding 1, its remediation and the changes since `205b858c8882`. No runs.

Blockers 0 · Majors 0 · Minors 0 · Nits 0

| Claim checked | Verdict |
| --- | --- |
| Finding 1, whole-assessment bound | Resolved. Validation and diagnostics each reach the same argument-free nuisance key at most once on the default route (assessment.py:3604–3674,4296–4343,4880–4898,6646–6661). Unlimited retention allows one reading. Under a finite budget, immediate removal or intervening eviction permits two even when the preview sees a resident key (_assessment_cache.py:405–423,717–733,745–766). Section 7 requires both bounds before first use. |
| Work units and cap | Verified. The cap determines draws per reading (validation/_weight_calibration.py:1086–1103). Ordinary batches use each layout's score length. Bootstrap replicates resample all rows or sets including zero vectors, so counting replicates separately avoids conflating units with cap rows (:1217–1235,1379–1394,1431–1467,1785–1801). |
| Regression controls | Adequate. The seeded one-byte fixture requires both misses and sums actual products on each assessment, exposing a missing multiplier. Unlimited retention and fresh entropy exercise distinct reuse mechanisms (utils/random.py:71–83, _assessment_cache.py:374–386, assessment.py:8479–8510). Bootstrap and interleaved deferral check the bound and zero work separately. |
| Deferred aggregates | Bypassing both aggregate caches prevents full answers from masking deferral and deferred answers from contaminating recovery. The shared guard remains necessary at both invocation sites. |
| Evidence order | The revised sequence keeps attribution separate from timing, freezes tolerances before execution and preserves independent design review before any run. No changed statistical claim. |

## Findings

None.
