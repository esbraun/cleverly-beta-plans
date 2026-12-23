# X190 evidence and final documentation review

Merge after the remaining repository gates. No further evidence run needed.

Blockers 0 · Majors 0 · Minors 0 · Nits 1

Reviewed plans 2ceef89aba47 against the scope, plan, declaration and prior implementation review. The library change from measured candidate 854900158a1 to 5aa97a7a319 adds only the guide passage in docs/user-guide/assessment.md. The earlier test and omission wording fixes precede the candidate. This review covers the evidence, decision and final prose. It does not certify CI or a rendered docs build.

## Verified, no finding

- The evidence tree matches b3a681313d8b. All 29 scheduled records match their jobs, library pins, driver digest at e02e4b8d4ab0 and common environment. The recorded native pools used one thread each. All 85 iterations are present in order, with no partial or error records. I reapplied the saved-answer checks and checked timing identities, training and draw counts, RSS boundaries and stored summaries without running a benchmark.
- I independently checked all 184 results table rows against the records. These comprise 29 timing rows, 8 paired revision differences, 86 memory and operation rows, 2 previews, 27 report rows and 32 profile entries. Differences, ratios and remainders are formed before warm medians. The guide rounds the underlying values correctly, including the warm ratio of 2.754704 to 2.75. H2 has overlapping cumulative times and its own warnings. Neither H2 nor smoke enters the headline comparisons.
- Across 121 complete reports the seeded readings match their cell baselines at the declared tolerances. Both planted members flagged in every full fault report, with the named warning retained on repeats and restored after skipping. The driver generates fair assignments and substitutes constant predictions for both arms. All 36 deferred reports block validation, record one model omission, remove the model payload and preserve unrelated statuses and findings. This supports retaining the check by default. It establishes neither general detection power nor statistical calibration.
- The guide gives the preview and skip calls before routine assessment, explains the full omission and recovery, and distinguishes a reading from a finite-budget assessment. The unlimited H1 preview matches two 100,000 by 2,000 streams. Neither the repeat nor explicit deferral drew again. Explicitly disabling refits still incurred both streams on first use. Only fitting trained models.
- The first complete H1 call still exceeded its own fit by 2.204 seconds cold and 2.313 seconds warm. The remaining times after subtracting redraws were below fitting. Deferral also removes other work, so its savings cannot all be attributed to simulation. The guide discloses sampled absolute memory and possible missed peaks. The timings are descriptive for this setup. They do not demonstrate scaling, a general speed change or performance under eviction.

## Wording

1. Nit — docs/user-guide/assessment.md, measurement dropdown. “Using one thread” describes the computation. The driver also starts an RSS sampling thread. “Using one compute thread” would make that distinction explicit.

Resolved in 037f05ec0b0. The guide now specifies one compute thread and links directly to the reviewed tables.
