Amend then implement

# X190 plan review, rev 1

Plans commit `205b858c88821ed5f34dd6f797adeaf8690e50ed`. Library commit `6a08da3dad963ac066f1ece5abcb7a0e8b53be9c`. No accepted findings. Static review only. No benchmark or study run.

Blockers 0 · Majors 1 · Minors 0 · Nits 0

| Claim checked | Verdict |
| --- | --- |
| EFA-006 and the scope concern first use on the point route | Verified against external-follow-up-audit-findings.md:1279–1292 and probes/H1/point.py and H2/inspect_assess.py. H1 stops memory sampling before assessment and H2 profiles a first call. Neither measures complete cached assessment. |
| A single inverse-weight reading bounds a full call | Holds with default cache retention. Finding 1 applies under a byte budget. |
| Preview can use the real eligibility and reference logic | Verified at validation/nuisance.py:1383–1420 and validation/_weight_calibration.py:993–1103,1693–1726,2169–2186,2333–2369. The eligibility pass precedes augmentation and seed resolution. Count grouped work separately from family membership. |
| Statistical preservation | No finding. Keeping the whole family together preserves the threshold and the fixed-score simulation at validation/_weight_calibration.py:1217–1235. The plan distinguishes learned scores from a fixed true score. No new inference or reduced regression on an estimated index arises, so the linear-remainder check is inapplicable. |
| Deferral and recovery | No finding. assessment.py:265–274,2311–2313,2448–2474,3604–3674,4880–4898 and 6594–6662 support two guarded paths and one visible omission. The refusal of simultaneous refits addresses validation/_learner_assessment.py:957–994. Bypassing deferred aggregates is the simpler proposed option. |
| Tests and control sensitivity | No finding beyond finding 1. The complemented-score witness in tests/unit/test_weight_calibration.py:458–471 has a positive finding. In the planted cell the treated fraction is centered at 0.5 against a constant prediction of 0.2, so grouping tied scores still leaves a nonzero marginal discrepancy. Requiring the named finding excludes an unrelated warning. The separate score-equation failure tests preservation. |
| Paired evidence and acceptance | No finding. The same seeded input across repetitions measures timing variability. There is no calibration or power claim requiring independent statistical replications. The fresh-process comparison, child-inclusive sampled peaks, fit counts, mixed-mode recovery and residual reporting address the scope. Freeze numerical tolerances in the declaration before running. |
| Public surfaces, docs and open questions | No finding. No new fitted state, plot input, support value or capability kind. Direct operations remain unchanged. The guide at docs/user-guide/assessment.md:143 needs the proposed correction. No X190 or EFA-006 prose or Python references found in docs or tests. No outstanding questions. |
| Nuisance standard | No finding. LinearRegression Q and LogisticRegression G reproduce the audit. The constant prediction is a deliberate test fault. The existing phase_one_learner supplies design augmentation only on full execution. Existing slope eligibility stays internal. No new learner shipped, learner-dependent support rule, certification or endorsement. |

## 1. Major — a small cache can double the advertised upper estimate

Plan §§3–4 explicitly exclude multiplying by both callers and call the product a cold upper estimate. A cache-residency caveat covers uncertainty about reuse from earlier calls but misses eviction **within** the first call on an empty cache.

On a seeded ordinary point fit, utils/random.py:71–83 returns the fit seed without marking fresh entropy. The nuisance operation defaults to deterministic summarize (assessment.py:378–389,560–574) and can be evicted (assessment.py:8484–8510, tests/unit/test_assessment_cache_budget.py:74–79). Set `result.assessment_cache.max_bytes = 1`. An oversized evictable answer is dropped immediately (_assessment_cache.py:405–423,745–766). Validation invokes nuisance_models, then diagnostics invokes it again (assessment.py:4880–4898,3604–3674,6647–6662). Both miss. In the plan's H1 example the first assessment can therefore consume twice the advertised product. The cap applies separately to each reading.

Keep the single-reading count and label its unit. Give a separate conservative per-assessment bound under budgets allowing both invocations, including for bootstrap work, or guarantee one execution by reusing the answer within that call without changing persistent cache semantics. Add a small seeded two-arm test with the one-byte budget spying on actual member lengths and draw counts across both paths. Require the preview bound to cover their sum, including on repeat use, and require zero calls when deferred. Retain the ordinary unlimited-cache and unseeded pinned-answer controls. Explain the distinction in the pre-call guide.

## Rev 2 remediation

| Finding | Decision | Sections changed | Resolution |
| --- | --- | --- | --- |
| 1 (major) | Adopted | 3, 4, 7 | Separate the single-reading estimate from the whole-assessment upper bound. Budgeted caches allow two readings including bootstrap. Test both invocations under one-byte eviction, unlimited reuse, entropy pinning and deferral. |
