_Independent review, 2026-12-25 (UTC). Row X337, cleverly-tmle 36006ebb...6d0e6ed6. The text below is unedited._

**Verdict — Request changes.** The adaptive floor fixes the motivating examples in principle, but the interval justification fails for clustered contrasts, two cross-validation paths read held-out outcomes, and the hazard safeguards remain incomplete.

**6 blockers · 2 major · 1 minor**

### 1. Blocker — The residual rate does not protect a clustered contrast

`src/cleverly/utils/bounds.py:286-292`, `docs/technical-reference/point-treatment-tmle.md:923,964-968`, `plan.md §2.3`

**Input.** Take 1,000 independent clusters of 20 observations, half with \(W=0\) and half with \(W=1\). There are two treated observations per low cluster and 18 per high cluster. Both potential outcome means are zero at \(W=0\) and 0.5 at \(W=1\). Within each arm of every high cluster, balance outcomes of 0.4 and 0.6, adding a shared cluster disturbance of \(+10^{-5}\) or \(-10^{-5}\), balanced across clusters. Use the true outcome regression, a fitted propensity of 0.5 and bounds \([0,1]\).

**Result.** Solving the two logistic score equations gives approximately

| Quantity | Value |
|---|---:|
| Effective events in the limiting arm | 961.54 |
| Automatic lower floor | 0.00004604 |
| True ATE | 0 |
| Targeted ATE | 0.00020432 |
| Cluster-summed influence-curve SE | 0.00000415 |
| Error in SE units | 49.2 |

The individual residuals are substantial, but their sums within arm and cluster almost cancel. The contrast also cancels the shared outcome regression. The floor uses the individual residual squares, while inference uses the squared cluster sums. Neither the event count nor the residual count detects this discrepancy.

The plan's assertion that ignoring clustering is conservative for floor bias therefore fails. The example has many independent clusters and nonzero outcome noise.

**Confidence** High. I calculated the limiting arm scores and cluster influence contributions directly.

**Smallest fix.** Withdraw the unconditional clustered-contrast guarantee and add this witness. For clustered inference, protect the relevant cluster-summed residual scale or mark fits where the proposed protection cannot be established.

### 2. Blocker — The cross-fitted backward hazard recursion reads validation outcomes

`src/cleverly/longitudinal/hazard_backward.py:737-742,1088-1115,1635-1667`

**Input.** Two visits, two outer folds, a time-varying covariate and a hazard learner predicting zero on some training observations at visit two. Change only the held-out visit-two event indicators, keeping both training outcomes and fitted hazards fixed.

**Reasoning.** `_stitched_continuations` constructs `train`, but passes the complete data and weight arrays to `backward_pass`. The latter constructs the node panel over `masks.at_risk(k)`. Its new `hazard_floors` call therefore counts held-out events. Even with `walk=False`, the resulting clipped initial state determines `pseudo_distribution`. The continuation regression subsequently applies `train` to pseudo-outcomes that already depend on validation outcomes.

For example, with 10,000 scored visits and zero initial hazards, changing the event count from 10 to 100 changes the lower floor from approximately 0.0001373 to 0.0002171. Training pseudo-outcomes change with it.

This contradicts the training-only claim at `hazard_backward.py:1252-1256`.

**Confidence** High.

**Smallest fix.** Thread the training mask through the untargeted backward pass and apply it to floor resolution and held-cell construction. Predict on all rows afterward. Add a held-out outcome mutation test that compares the training pseudo-outcomes and fitted continuations.

### 3. Blocker — A separated hazard rule can report convergence immediately

`src/cleverly/longitudinal/hazard.py:2093-2117,3870-3891,3935,4613-4620,4664`

**Input.** One visit, binary treatment, binary baseline \(W\), with all four treatment-by-\(W\) cells represented equally. Report the rule \(A=W\). Set \(Y=1\{A\ne W\}\) and supply its exact hazard regression. Use the ordinary relative stopping rule.

**Reasoning.** Each observed treatment level contains both events and non-events, so the treatment-level empty-cell hold does not apply. Neither treatment level has any initial residual. The automatic lower floor consequently reaches \(10^{-12}\).

Every follower of the reported rule has zero events. The rule's score has no finite logistic root, but its initial relative score is approximately \(10^{-12}\), below the default tolerance \(10^{-10}\). Both hazard algorithms can report convergence at iteration zero. The likelihood check never gets an opportunity to intervene.

The point solver's new finite-root check addresses this exact problem for ordinary logistic fluctuations. The hazard solvers still equate sufficiently small scores with a solution.

**Confidence** High for the score and convergence calculation.

**Smallest fix.** Detect boundary-only solutions on the actual hazard target support, including rule followers and working-model cells. Add a zero-event follower witness for both algorithms and require an appropriate failure or explicit held-boundary status.

### 4. Blocker — The finite-root fallback misses genuine separation

`src/cleverly/fluctuation/_score.py:307-309,345-375`, `tests/unit/test_outcome_floor.py:223-239`

**Input.** Unit weights, equal initial predictions of 0.5, and

\[
X=\begin{pmatrix}1&1\\1&1+10^{-8}\end{pmatrix},
\qquad y=(0,1).
\]

Repeat each row if a larger sample is desired.

**Reasoning.** \(X\) is invertible. The score equations require \(p=y\), so there is no solution strictly inside the unit interval.

After the implementation's column and row normalization, the two design rows still differ by only about \(10^{-8}\). With the LP coefficients confined to \([-1,1]\), no separating direction can move either row by the required \(10^{-6}\) while respecting the other's sign constraint. `further` is empty and `separated_rows` returns no separated rows. `finite_root` consequently returns true.

The randomized LP comparison uses ordinary random columns and does not exercise almost coincident design rows. This matters for continuous modifiers and nearly redundant policy columns.

**Confidence** High. The bound on the attainable LP margin follows directly from the two constraints.

**Smallest fix.** Use a rank-aware feasibility test in a well-conditioned basis for the column space. Distinguish numerical uncertainty from a certified finite root. Add the two-row witness and a reflected version.

### 5. Blocker — An unsearched bounded hazard step bypasses the loss limit

`src/cleverly/longitudinal/hazard.py:3901-3916,4174-4182`, `docs/technical-reference/longitudinal-tmle.md:298-300`

**Input.** One visit, one reported static regimen, propensity 0.5, initial hazard 0.5, observed event proportion 0.51 in the scored arm. Set `step_bound=1`, `step_search=False`, `max_iter=1`.

**Reasoning.** The normalized direction moves the scored logits by 2. The predicted hazard becomes approximately 0.8808. The mean negative log-likelihood on those rows changes from 0.693147 to 1.106928.

`_bounded_hazard_step` returns that state directly. Only the secant branch receives `limit`. The outer loop accepts the bounded state without checking its loss, and the last-iterate policy reports it. With one offered candidate, the best-iterate policy can also report it.

The record will correctly indicate nonconvergence in this example, but the worse estimate is still returned. The documentation explicitly promises rejection above the initial loss.

**Confidence** High.

**Smallest fix.** Check the initial-loss limit on every candidate before accepting or offering it as best. Include the unsearched bounded route in the uphill mutation tests.

### 6. Blocker — The numerical guard can still produce a wrong, apparently solved estimate

`src/cleverly/utils/bounds.py:300-302`, `src/cleverly/fluctuation/iterative.py:805-828,1614-1621`, `docs/user-guide/settings.md:105`

**Input.** A balanced randomized treatment with a correct propensity of 0.5. In the control arm use equal numbers of outcomes 0.05 and 0.15, with true initial prediction 0.1. In the treated arm use outcomes 9.95 and 10.05, with true prediction 10. Declare `q_bounds=(0, 1e12)`.

**Reasoning.** The numerical guard forces the control prediction from 0.1 to 1 in outcome units. The normalized control gradient is approximately \(9\times10^{-13}\). The inner Newton solver accepts zero correction at its \(10^{-12}\) tolerance, and the outer relative criterion passes as well. A finite solution exists, so the separation check does not help.

The resulting control mean is approximately 1 instead of 0.1. The ATE is approximately 9 instead of 9.9. All residual and outcome effective counts can be made arbitrarily large by repeating the balanced observations.

The input is extreme, but permitted. It also disproves the unqualified claim that the automatic clip vanishes faster than the SE. A positive fixed guard cannot have that asymptotic property.

**Confidence** High.

**Smallest fix.** Detect when the guard overrides the statistical rate and assess the remaining score in outcome or SE units. Warn or withhold unsupported inference when material. Qualify the documentation and add a guard-binding test with a correct propensity.

### 7. Major — Survival collaborative selection retains full-data boundary decisions

`src/cleverly/longitudinal/collaborative.py:1649-1652,1673-1681`, `src/cleverly/longitudinal/hazard.py:2193-2195`, `tests/unit/test_survival_ctmle.py:738-766`

**Input.** A selection training fold has no event in an arm at a particular visit. Compare two validation folds, one containing an event in that cell and one containing none.

**Reasoning.** The selector builds `self.base` on the complete dataset. `hazard_inputs` derives `empty` and `full` at that point. `begin` changes the weights before resolving the floor but retains those full-data masks.

The validation event therefore determines whether the training branch holds a hazard at zero or starts a movable hazard at the adaptive floor. This dependency predates part of the change, but compromises the new branch-specific protection.

The validation-isolation test cannot catch it. It permutes outcomes after constructing `begun` and `start`, preserving the already resolved floor and held-cell decisions in both calls.

**Confidence** High.

**Smallest fix.** Recompute boundary masks using branch training weights. Rebuild the branch independently in the test after changing validation outcomes, holding nuisance predictions fixed.

### 8. Major — The continuation test does not establish reuse of the original pair

`tests/unit/test_outcome_floor_routes.py:63-84`

**Input.** Mutate a DR-TMLE closing pass or a later collaborative link to use a newly resolved, different automatic pair with `clip_start=False`.

**Reasoning.** The test establishes that some continuation exists and that the reported pair occurs among some initial calls. It never compares each continuation with its own branch's original pair. It also accepts any positive lower bound below the cap, and `moved is not None` is vacuous for a float field with a default of zero.

A continuation can carry the wrong events, moved share or pair while these assertions pass. Likewise, the hazard group test at `test_outcome_floor_groups.py:324-330` checks the recorded minimum alone. A solver retaining the old numerical clip while recording the adaptive pair can pass that test.

**Confidence** High.

**Smallest fix.** Associate captured calls with the branch and fitting rows. Assert equality of the pair and counts throughout each chain. For hazard groups, inspect the actual clipped starting logits and include a mutation that changes only the applied clip.

### 9. Minor — The reported moved share can describe a different interval

`src/cleverly/utils/bounds.py:190-211`, `src/cleverly/longitudinal/msm.py:729-764`, `src/cleverly/longitudinal/separable.py:1405-1413`

**Input.** Two equally sized stacked cells. The first resolves a floor of 0.0004 and has predictions of 0.0002. The second resolves a floor of 0.00001 and has no predictions outside its interval.

**Reasoning.** `combined_floor` takes the smallest lower bound but averages the original moved shares. It reports 50% moved even though the common lower bound of 0.00001 moves none of those predictions.

Averaging is appropriate when summarizing distinct solves. It is incorrect when constructing one shared solve. The ordinary hazard `walk_floor` already recomputes the share for this reason.

**Confidence** High.

**Smallest fix.** Recompute the moved share against the final shared pair on the scored rows, and reserve weighted averaging for summaries of genuinely separate solves.

---

## Checked and found sound

- **No finding — Basic rate arithmetic.** The minimum, complementary ceiling, caps, residual sum of squares and frequency-count formula agree with the stated rule for ordinary finite inputs. Counts enter the sums of squares once.
- **No finding — Ordinary outcome transformations.** Positive affine changes of outcome and declared bounds preserve the normalized calculation. Reflection exchanges the two rates in the point resolver, up to floating-point rounding. Widening bounds alone has no general equivariance guarantee.
- **No finding — Ordinary point targeting.** The automatic starting clip, numeric every-step clip, linear bypass, and ordinary arm separation handling are consistent with their intended distinctions.
- **No finding — Main routing.** I found the adaptive resolver or an explicit intended exemption in the point, stacked, one-step, collaborative, longitudinal, dose, learned-rule, mediation, shift, Riesz and DR-TMLE paths inspected. The fixed blip prefix and mechanism margins are deliberate exceptions.
- **No finding — Main hazard loss checks.** The secant acceptance check, ordinary one-step rejection and separable best-state selection enforce the initial-loss condition for finite candidates on their respective paths. The bounded exception is finding 5.
- **No finding — Frequency bootstrap arithmetic.** The fast longitudinal refit passes frequencies separately from observation weights.

## Could not check

This was a read-only static review with independent scalar calculations. I did not run the library, tests or studies. I could not establish numerical parity across all refits, sensitivity operations, saved-result round trips and replay combinations, or verify the empirical coverage and stability claims. I treated the pending registered studies and support-row migration as known gaps, not findings.