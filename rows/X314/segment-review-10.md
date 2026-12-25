Amend then implement the complete Q candidate only. Hold stays.

Plans rev 10 `3a2111a5125cf5f9a8347a2f16eb8e74be11913d`, delta from
`d5d3a459e0c0` in plan.md, targeting-repair.md and treatment-options-10.md.
Library `a0e7ec11fe2132f7e431afee41b6d7f080db9b61`, paths below relative to
`src/cleverly/`. Static repeat on third independent review findings 1–3
and owner responses. No probe, fit, replay or study. Numerical certification
and panel design have separate reviews.

0 blockers, 0 majors, 1 minor, 0 nits.

| Claim checked | Verdict |
| --- | --- |
| 1. Feedback and displacement | Pass for a candidate. For multiplier c the two ratios are c/(1−b+cb) and 1/(1−b+cb). Each and its reciprocal are between 1/3 and 3. A group ratio averages the first or second with weights proportional to entry mass. K uses fixed observed inverse contributions instead. Its change is bounded relative to entry, with no guarantee near one. A fixed box per population, projection before interpolation and a shared fraction per block preserve both inequalities across reversals and closing. The rule cannot repair poor overlap at entry. |
| 2. Explicit bounds and stopping | Pass for a candidate. The continuing free solve in fluctuation/_treatment_step.py:172–229 replaces the bounded branch in fluctuation/_treatment_fit.py:112–149. This removes the identified early exit. Free separation, exclusion-zone or certification failures remain losses on either route, even when projection could mask them. |
| 3. Tiny groups and overshoot | The direct row restriction replaces the two refusals. The argument needs no subgroup sample-size threshold. One diagnostic clarification below. |
| Movement and actual residuals | With d fixed after projection, D decreases strictly for any positive-weight movement. At zero the gain vanishes, at an interior optimum it is KL, and at one the extra D term is nonnegative. In the explicit two-group witness only the group with treated fraction .005 below .011 can move upward, hence D(0) is negative. Identity leaves the nonzero original score intact. The typed local decision is essential at estimators/_treatment_dispatch.py:190–217 and _treatment_transaction.py:169–208,247–257. Check actual fixed-design scores before restating with new denominators and again after refitting. |
| Statistical guard and applicability | Pass within the declared scope. estimators/_treatment_policy.py:52–74 isolates complete discrete Q. The signed complement and armwise columns, signed target, bivariate index and separate gr1 match fluctuation/reduced.py:152–162,255–298, estimators/reduced.py:1004–1057 and inference/influence.py:5192–5257. Preserve weighting and projection conventions. estimators/targeting.py:2453–2483,2804–2832,2928–2984,3836–3967 distinguishes restatement, stall, closing cap and final eligibility. Segment optimality implies neither a full score root nor consistency or interval validity. Retain pre-centering residuals and all unsolved outcomes. No extension to shared routes. |

## 1. Minor. Specify which endpoint the former vetoes read

targeting-repair.md:133 and frozen-acceptance.md:70–86 request paired
hypothetical vetoes on a proposed state. There are now several such states.
For the automatic intercept fixture in targeting-repair.md:151, entry .1
and free .5 give odds multiplier 9. The old automatic path sees R=5 and
no clipping. The new wall is .25, giving R=2.5 and a projected raw
increment log 9 above log 3. Counting the wall as old clipping and using
its R reverses both indicators. The difference affects attribution only.

Before implementing the diagnostic, name the former-rule endpoint on the
candidate's incoming state and coefficient. Use raw for auto and clamp
only to the requested explicit pair otherwise. Compare raw to that endpoint
for old clipping and use that same endpoint for old group R. Separately
report new wall activity and actual committed R. Pin the example and its
explicit counterpart. Leave unavailable or unformed proposals unevaluable,
including skipped carries at zero fraction. This describes local vetoes
on the new path and cannot reproduce an old solver trajectory.

No empirical finding is cleared. Keep the existing hold through outside
review of the pushed candidate and the required availability checks.

## Response

| Finding | Decision | Specification |
| --- | --- | --- |
| 1 | Adopt | [Former-rule endpoint](frozen-acceptance.md#read-ordinary-and-explicit-fits-first), [targeting](targeting-repair.md) and plan §3 distinguish requested clipping and old group ratios from the projected and committed states. Pin both singleton examples on both routes, excluding unreached decisions from first hits. No candidate or threshold change. |
