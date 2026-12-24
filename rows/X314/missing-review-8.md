Implement B1. 0 blockers, 0 majors, 0 minors, 0 nits.

# X314 independent plan review, rev 8, missing data

Reviewed plans `acc89a01c181..3aca8f43eff735fc4d13b2ca3e898b0d4273d8bb`,
the B1 response in [route-audit.md](route-audit.md), [missing-safety.md](missing-safety.md)
and its binding plan sections against library `codex/x314-treatment` at
`066b8519f64` using pinned Git objects. Static review only. No run or replay.
This verdict covers the B1 design only. The independent hold stays in force.

| Claim | Verdict |
| --- | --- |
| Dispatch and feasibility | Verified at `estimators/composite.py:96–169` and `estimators/drtmle.py:1858–1961`. Use in-sample fitting and omit the weights argument for the unit-weight witnesses. A declaration bypasses treatment learning. Randomization alone retains it. Preserve refusal order, including partial guards on the five-regression path. |
| Three impossible equations | Verified analytically below. The design reaches the named component without requiring a failed preliminary update. |
| Composite | Verified at `estimators/composite.py:171–279,342–384`, `estimators/reduced.py:977–1033` and `fluctuation/reduced.py:149–165,252–263,277–300`. Mask retained unrecorded codes. Bound factors, then separately bound the off-simplex product for division. Raw indices and signed regression targets retain their existing vintages. No binary complement after multiplication. |
| Randomized and declared | Verified at `estimators/targeting.py:2906–3374`, `estimators/reduced.py:377–449` and `inference/influence.py:5283–5331`. The raw joint index for e differs from the product of bounded divisors. The arm mask on observation includes missed outcomes. Only the binary treatment column pair shares a tilt. The three subtractions, signs, scales, final rulers and limitation at `estimators/drtmle.py:665–681` agree. |
| Numerical controls | Verified below and against `fluctuation/mechanism.py:153–160,737–870`. Use the actual endpoint objective even on a shortcut. The mapped original gradient and the independent full-span check are both necessary. A zero column carries no information. |
| Transaction and exposure | Verified at `estimators/targeting.py:2184–2247,2280–2321,2366–2574,3613–3648,3748–3827` and `estimators/_treatment_transaction.py:115–175`. Separate dispatch and explicit component attribution are necessary because null policy disables checks and `_treatment_failure.py:58–78` defaults to treatment. A failed later arm rolls back the entire round. The five-regression route has no prime or closing. Preserve original versus active refit bounds at `estimators/drtmle.py:1506–1556`. |
| Evidence | Verified the named canonical adapters, composite targets, law M, both small-sample readers and MAR band reader at the appendix locators. The constant wrong response law at `tests/studies/mar_drtmle_properties.py:71–110,183–208` makes rank and availability checks consequential. Existing evidence remains provisional pending paired attribution including failed attempts. No new learner, theorem, support key or study clearance. |

## Fixed controls

With half-valued primaries the observed residual means are exactly a quarter
where the observed event fraction is three quarters. The outcome columns
are constant within arm and span its intercept, including when the stacked
extra columns are redundant. The observed logit shift is log(3) or zero.
Require the actual successful returned decision before inspecting the next
design. Composite keeps the incoming qr through the prime. Its score is
bounded above by 32/1024 − 1/16 = −1/32. Randomized response keeps the
incoming e. On the full sample its bound is (64 − 512/4)/1024 = −1/16.
For the treatment isolation case the response residual sums vanish in
each arm, the lower e is zero and the upper column is one half. The bound
is (128 − 1024/4)/2048 = −1/16. No optimizer-specific fallback is required.

At the improving clipped root the pinned group has zero mean residual
and the other group reaches its empirical rate by multiplying odds by
3/5. Tripling the first column leaves both scores solved and gives
absolute increment 3 log(5/3) > log(3) only there. At the descending
root the two residual means cancel at opposite values of L/2 and the
second group loses likelihood by strict concavity. Two changes from a
quarter to a half each attain the individual odds limit and multiply the
joint probability by four. Exercise exact equality and the product veto
independently. The response endpoint at one needs the separate direct
gain comparison even with zero coefficients because the guarded logit
can move it. Include off-arm predictions in the movement checks but give
them zero response solve weight.

## Findings

None. The prescribed fixed controls, rollback tests and paired assessment
are implementation and release obligations. No claim about their observed
pass rates follows from this review.
