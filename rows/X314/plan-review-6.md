Implement after independent clearance. Internal targeting review only. 0 blockers, 0 majors, 1 minor, 0 nits.

Plans `1f0f44796a59`, changes since `1ee119830c0b`. Library objects at `613d6582743`.
Static repeat of [review 2 and response](independent-plan-review-2.md) for the changed targeting
policy and its interface with [frozen acceptance](frozen-acceptance.md). No launch, test or replay.
The hold stays. Numerical solver details, study operating characteristics, evidence inventory
and selection are outside this review. The independent reviewer's empirical blocker is still open.

| Claim | Verdict |
| --- | --- |
| The selected failures require more than root recovery | Agree. [Trace report](frozen-traces.md) shows a solved jump without preceding failure on 44 and a failed return followed by drift on 35. The nonnegative sum in plan §2 forces identical positive-weight probabilities at exact roots for a fixed design. It says nothing about the carries or a later design. |
| Free proposal and constrained alternative | Agree. The Bernoulli log ratio has slope equal to the actual log odds difference in the response. Its expectation under the endpoint is forward KL from that endpoint to entry. A clipped step generally leaves a residual term even at zero original score. Checking actual gain separately is necessary. The two-group fixtures have opposite design signs. When the first probability pins at .01, the second must equal .005 + .005 times its incoming value divided by c, giving both stated examples. The free score changes sign on the proposed bracket. |
| Policy, projections and carriers | Agree. The complete branch must split before initial reduction (`estimators/drtmle.py:1091–1208`). Binary complementation, separate multi-arm margins and term-major weighted reductions match `estimators/_nuisance.py:307–380`, `estimators/reduced.py:644–653,808–811` and `fluctuation/reduced.py:265–284`. The basis is inside the regression target. Projection remains univariate without an evaluation companion. Preserve declaration validation before any explicit projection. |
| Curve and inference | Agree within the stated assumptions. Both subtractions use the updated working mechanism. The projection correction carries its term axis and a shared bounded gr1 (`inference/influence.py:5192–5257`, `estimators/tmle.py:11482–11523`). A declaration initializes a Q-guard tilt. It does not make the returned mechanism fixed. The linear conditioning terms still need the applicable cancellation and reduced-fit conditions, including consistency of the bounded reduction for its required target. Neither the path veto nor mere contact grants an interval theorem. |
| Carries and rollback | Agree with the proposed whole-round boundary. A refit mutates partial carried families and both orders can consume a proposed endpoint immediately (`estimators/targeting.py:2121–2198,2250–2364`). Checking only at outer exit would be too late. The independent evaluation path and frozen training slabs in closing are appropriately distinguished. See finding 1. |
| Independent review findings 1–4 | The proposal answers the design part of 1. The production partition cannot substitute for the true-region checks. C uses its free entry without reference clipping, P its projected entry. Withholding cannot remove a difficult key. Findings 2–3 no longer feed the targeting choice. Finding 4 is reflected in plan §8. No development or standing audit before frozen success and full clearance. |

## 1. Minor. Name and test the failing equation in the transaction

Plan §3 requires rejection of failed inner endpoints. [Targeting repair](targeting-repair.md)
lines 67–77 preserve outcome rules but give only a treatment-update message. The prime can fail
before there is a treatment update. The current prime consumes carried predictions immediately,
an extra outcome failure can increment a counter and continue, and the closing joint solve is
split into column blocks before the final score decision (`estimators/targeting.py:2184–2198,
2270–2276,2340–2346,3475–3509,2543–2555`).

Keep the existing outcome solver and its declared stopping criterion. Pin the transaction rule
with failed (8) prime, (10) intermediate and joint closing outcome returns, each with finite
predictions and a small restated score. Require no downstream consumption, the original reason
and equation in the audit and an accurate public failure message even when (9) never ran.
Keep a separate control for a successful inner step followed by an ordinary outer stall or
closing cap. This clarifies the existing unsafe-endpoint requirement without changing any ruler.

## Response

| Finding | Disposition |
| --- | --- |
| Minor 1 | Adopted in plan §§3–4 and the repair. Preserve original outcome decisions and specify rollback, equation-specific failure and nonconsumption tests even before the first mechanism step. |
