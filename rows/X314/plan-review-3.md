**Amend then implement. Repeat review required.**

X314 plan rev 3 at plans main `338ca65724eabb5dc7df05ec5020b6a698cb34e6`, compared with `92b744d70`. Library `fc4b3f216c0`. **0 blockers, 1 major, 1 minor.**

Static repeat of [the independent review and response table](independent-plan-review.md), limited to the changes in the plan and its three new supplements. No study data access, tests or launches. Historical tallies are inputs from the supplied documents. This review does not clear the outside review hold.

| Revised claim | Verdict |
| --- | --- |
| 1. Bound, solve and concentration can be distinguished | The signs, fixed-design derivative and falling two-row objective in bound-analysis.md agree with the code. The score identity justifies no constrained influence function. The paired S ladder, variance decomposition, separate visible reasons and reporting by exit address the original confounding. The endpoint repair still needs finding 1. |
| Point identity and evidence | plan.md lines 14 and 86 separate a solver-induced change of exit from an invariant warning on that solver. Require the first differing decision and matching updates up to it. A changed point with only the warning toggled fails. The wider solver audit includes guarded projections, known mechanisms, composite and cluster fits. Treat standing judgments as provisional through the final combined audit, including the variance reopening clause at docs/roadmap.md line 625. |
| 2. Ordinary yield | The standing-specification crosswalk, moderate foldwise calibration and clear-yield gate measure the support loss. The old .07 rule remains a comparator. |
| 3. Count floor versus excess concentration | Conditional independent squares give the stated fourth-moment variance. The count grid is increasing up to equal propensities. The broad switch events force the corresponding mutation failures. The split on the minimum count rules out every common floor if E qualifies. Choose F absent the required extra evidence. The grid and pilot can reject every candidate. |
| 4 and 5. Controls and user claims | SW tests concentration only. W and the exact laws carry the wrong-propensity check. The L bias limitation is explicit. Resolve finding 2 for replication. No new nuisance certification. |
| 6. Power | The replacement inventory distinguishes paired events, conditional denominators and the rescue subset. The illustrative precision calculations support planning only. Feasibility remains conditional on fresh qualification and the full predictive search before registration. No old forecast clears that step. |

## 1. Major. A valid unconstrained root can return a missing objective

[Solver scope](solver-scope.md) lines 11–27 and 63–68 preserve the entire plain mechanism record and require a finite objective, including when combining arms. In `src/cleverly/fluctuation/iterative.py:156–166,1455–1466`, Newton detail starts with NaN log likelihood. Empty or numerically zero designs and nonpositive total weight return before the likelihood calculation. In `fluctuation/mechanism.py:461–493,731–739` an interior solution passes that value straight through.

For example, take a zero design, two unit weights, responses zero and one, both incoming probabilities one half and interior to the bounds. The score vanishes. The correct contribution is twice the log of one half. The stored NaN survives both the armwise filter at lines 869–887 and the fallback using `or 0.0` in `estimators/targeting.py:2417–2419,3109–3112`. Propagating it disables the objective comparison. Rejecting it would break a legitimate fit. A zero-weight component has the valid objective zero.

Specify a fallback before aggregation for these valid early returns. Compute the guarded plain objective from the returned vector, binary response and actual weights. Preserve other fields, carries and already current finite objectives. A reduction-local evaluator can leave the shared unconstrained solver untouched. Distinguish this case from an invalid endpoint. Pin binary, mixed armwise and observation examples, including one zero design among nonzero components, and check the trace and stall decision. Include newly finite comparisons in the solver evidence audit.

## 2. Minor. L has two bound specifications

[Plan](plan.md) lines 100 and 105 assign automatic bounds and also request replication of the existing L fit. At `tests/studies/drtmle_one_wrong.py:67,447` and `tests/studies/drtmle_sparse_support_laws.py:158–170`, L uses fixed bounds (.01, .99). The distinction also reaches the calibrated inverse in `drtmle_sparse_support_readings.py:17–116`. Keep those fixed bounds for replication and explicitly exclude L from the automatic list. If changing L deliberately, declare a new specification and size it with independent inputs. Pin the effective bounds and the audit's treatment of numeric bounds in the design tests.

## Remediation

| ID | Decision | Plan location |
| --- | --- | --- |
| 1 | Adopt | §3 and [solver scope](solver-scope.md) require a guarded endpoint evaluation for valid missing early-return likelihoods before summation. Preserve finite current values. Add binary, mixed, observation and zero-weight tests and include newly finite comparisons in the evidence audit. |
| 2 | Adopt | §5 retains L's fixed (.01, .99) limits and pins the numeric calibration audit. |
