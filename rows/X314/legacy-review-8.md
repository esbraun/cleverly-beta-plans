Amend then implement. 0 blockers, 1 major, 0 minors, 0 nits.

# X314 rev 8 independent plan review of B2

Reviewed plans `acc89a01c181..3aca8f43eff7` for the shared outcome changes in
[the plan](plan.md) and [the appendix](legacy-safety.md) against the
[audit and response](route-audit.md). Library `codex/x314-treatment` at
`066b8519f642729dfc5b031375858b3c8d8740d5`. The local library checkout was
ahead, with only an unrelated unit test changed in the source, test and
technical-reference trees. Static review only. The hold remains in force.
No assessment of unchanged study design or implementation clearance.

| Claim | Verdict |
| --- | --- |
| Both capped witnesses | Verified analytically. The unweighted direction has one active coordinate. The first logit shift is 2 × .35 or 1 × .7, leaving log(3) − .7, positive and less than .7. The second line search brackets the root. Balanced splits give mean (indicator − .5)/.5 equal to zero, and equal predicted arms give zero incremental blip. See fluctuation/iterative.py:1090–1150,1236–1302, fluctuation/submodel.py:733–791 and estimators/reduced.py:985–1000. These are failure-consumption controls, with no claim of later outer success. |
| Caller and transaction | Verified the policy bypass in estimators/_treatment_transaction.py:101–202, replacement of the objective at estimators/targeting.py:1982–2002, both orderings at 2404–2571, the separate missing path at 2939–2949, and the joint closing split at 3813–3842. The proposed staged checks cover those reads, including carry isolation and failure after an accepted round. |
| Incremental | Verified estimated versus known dispatch at estimators/tmle.py:9417–9490, stratum blocks at 10461–10501 and both mechanism branches and pair ordering at estimators/targeting.py:1081–1093,1181–1245. A failed first outcome must stop before column construction even if the true column would be zero. |
| Terminal controls | Verified empty guard at estimators/drtmle.py:1176–1194, pooled versus declared decisions at estimators/tmle.py:10790–10828 and independent validation at validation/score.py:646–694. Tests in test_targeting_failures.py and test_step_bound.py support the proposed warning and finite-iterate distinction. Keep the planned documentation correction and paired eligibility checks. |
| Tests, rollback and exposure | The proposed failure injections, no-use spies, snapshots, fold cancellation, replay and registry reconciliation address the original B2 cases. The additional projection route needs finding 1 below. |

## 1. Major. Protect the coefficient solve in the log-ratio alternation and readout

[Caller decision 5](legacy-safety.md#decide-at-the-caller) checks the outcome
and limits checks to the loops. The general requirement on inner returns
is appropriate but misses a separate reporting solve outside the loops.
A successful outcome and small outer shift do not certify that the
coefficient equation was solved.

In `src/cleverly/effect_modification.py:784–824` a failed descent or exhausted
Newton budget can return finite beta with `ProjectionFit.converged=False`.
`estimators/targeting.py:979–991,1005–1036` extracts only beta, including
per stratum. Two identical failed returns can show zero shift. Even if
the loop checks every projection, `reported_beta` at 879–892 reprojects
the stitched result at `estimators/tmle.py:10637`. And
`inference/influence.py:5938–5986` projects again, uses beta and factors
the Jacobian without reading the verdict. A failed return here can supply
both the point and curve after every earlier check passed.

Require the full log-ratio projection verdict, finite score and coefficients
and usable required Jacobian before consumption, including initial, updated,
stratum, stitched, and final reporting projections. Preserve the original
criterion and existing domain refusals. Route failure through the same
dependency and audit contract. Inject finite unconverged projection records
with unchanged beta at each boundary while all outcome solves pass. Assert
no downstream design, false zero-shift success, affected point or inference.
Include a successful control and a reporting-only failure in the paired
exposure review. Keep the unrelated closed-form difference and ordinary
working-model routes outside this change.

The final projection addressed here belongs specifically to an estimate
from the coupled log-ratio path. It defines its reported coefficient and
the Jacobian for its curve. Unlike the documented terminal outcome
diagnostic, the current reader discards its verdict altogether. Scope the
check at the coupled caller or pass an explicit context to the reader.
For a deterministic control use a binary complete pooled log-ratio fit
with intercept basis, balanced treatment, both outcomes present in each
arm and .5 initial means. Wrap the real projection and return
`replace(fit, converged=False, score=1e-3)` for the designated call,
leaving its finite beta and nonsingular Jacobian intact. For the final
case wrap only the projection invoked by the coefficient reader.
A separate single-solve diagnostic outside this path keeps its contract.
The supported constant-basis example is in `tests/unit/test_effect_modification_exact.py:285–286`.

## Response

| Finding | Adopted | Section |
| --- | --- | --- |
| 1. Check the log-ratio coefficient solve through readout | Yes | [Coupled log-ratio coefficients](legacy-safety.md#coupled-log-ratio-coefficients) covers each returned verdict, the reporting Jacobian and curve solves, failure propagation and paired controls. |
