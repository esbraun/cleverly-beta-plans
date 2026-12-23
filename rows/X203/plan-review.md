implement

Reviewed X203 rev 1 at plans 0b2515b8bba3 against cleverly-tmle 6a08da3dad96. Blockers 0, majors 0, minors 1, nits 0. Static review only. C and T use the plan's abbreviations.

| Claim | Verdict |
| --- | --- |
| Audit and source anchors | Verified. H2-ties.py and scope describe an intercepted request. C:491–508 constructs both exponential arrays regardless of support. |
| Conditional law and work | Verified. Each nonempty subset has exactly one leading member. Multiplication of its proposal mass by the stated acceptance probability cancels the envelope. The accepted mass sums to Z/B. The denominator of the acceptance ratio is at most h_k + d h_r, giving the stated bound. The argument assumes independent random variates, as usual for a pseudorandom implementation. No changed inference or linear remainder. |
| Replay and coupling | Verified at C:451–613,645–765,1019–1098,1166–1225. The set stream is distinct and the draw occurs before the grid loop. Pair integration survives. A changed seed mapping for larger sets is disclosed. |
| Budget and cost | Verified guard location outside state catches and explicit override semantics against utils/memory.py:291–359 and survival/engine.py:735–741,931,1862. Cox blocks and information matrices fit the proposed orders. Verify coefficients against final code as planned. C:252–368,948–978 and assessment.py:7718–7743 support separating preparation, optional calibration and moved refits while retaining expensive status. |
| Tests and studies | T's exact two-cause integration and mutations are retained. Production trial integration, scripted retries, dense replay, guarded public witness and isolated budget checks directly address acceptance. No empirical study needed. See finding 1. |
| Scope, plots, assessment and nuisances | No new exposed option, class or kind. T:1205–1271 covers existing surface behavior. CoxHazard main fits are existing internal replay components for causes and pre-end censoring. Stored estimator refits remain unchanged. No learner selection, tracking, certification or recommendation added. |
| Docs and questions | The three planned pages cover law, operation and cost. No standalone X203 or EFA-020 reference found in docs or tests. No open decisions. |

1. **Minor**. Explicitly test the numerical winner repair in §3.2. C:451–462 clips an out-of-range index to the final cause and C:585–603 stops after bounded nudges. The §4 tiny-winner subset oracle alone cannot exercise that path. Add deterministic conditioning and replay checks with two finite jumps whose sum overflows, and a tiny last winner after a unit jump whose cumulative interval collapses. Require a valid position in [0,1) selecting the winner in the first case and an explicit draw error in the second. A position of one must never count as success through index clipping.

| Finding | Decision | Implementation obligation |
| --- | --- | --- |
| 1 | Adopted | Exercise §3.2 directly in the §4 numerical tests. Require finite positions below one with overflowing totals and explicit failure on a collapsed last interval. |
