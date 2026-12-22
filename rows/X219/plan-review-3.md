implement

X219 Rev 3, plans `8fe468b63b50` merged at `8f61d1635dbd`, library `d13835f3229`.

Blocker 0 · Major 0 · Minor 0 · Nit 0

Repeat review limited to the disposition of Rev 2 finding 1 and the changes to §7 since `367e2f2d1a72`. The merged plan matches the reviewed revision.

| Claim | Verdict |
| --- | --- |
| The study measured logistic GLMs in both nuisance slots. | Verified. In `tests/studies/_option_adjustment_laws.py:199–221,307–329`, both factories select the declared study learner `PerturbedLogistic`. Column omissions and a controlled prediction offset induce errors. This use meets nuisance standard point 1. |
| Flexible learners do not uniformly make T54 experimental. | Verified. For independent observations, `src/cleverly/_support.py:1758–1774,2423–2429,3743–3753` checks the Donsker condition for in-sample fitting and bypasses that interval restriction for point support. Stacked fitting escapes this condition. The existing theory check meets point 2. |
| The study certifies no learner. | Verified. The proposed replacement at `option-treatment-adjustment.md:173–175` separates the study limit from the method exclusions. The prior review used a user-supplied `RandomForestClassifier` solely to check routing. No new learner, evidence gate or certification follows, satisfying points 1–3. |
| Users choose and validate learners. | Verified. §7 requires that message and diagnostics on affected pages discussing learner choice. The link from `option-outcome-by-arm.md:167–169` resolves to `methods-learners.md:484`, which explains all three principles. Lines 1261–1278 contain the shared link to retain. The explicit pointer to `result.assess()` meets point 4. |

## Findings

1. Rev 2 finding 1 (major) resolved in §7. No new findings.
