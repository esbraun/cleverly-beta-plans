# X315 initial review of the impact projections

**Revise before launch.** The principal gaps are one reported scenario treated as
gated, the handling of denominators in a short probe, and the cost of the proposed
uncertainty calculation. No new invalidation found by this static review.

Reviewed [projections](projections.md) and [study impact](study-impact.md) at plans
285d06201d14fd36f9e8ea60bf49777475162da8 against library
b48e618c1af2d6b93ce76ad6f8439815528b93b1. The study drivers and canonical tables
have no diff from the declaration's 80ce1184. References below are library paths
unless linked. No studies, fits, draw generation or evidence refresh.

## Disposition and scope

[The guide](../../guide/studies.md#when-a-study-reruns), [plan §5](plan.md#impact-of-the-shared-code)
and docs/development/method-benchmarking.md distinguish a fix, a reason to doubt
a passing claim, and an incidental change. Keep the four fixes. A projection
tests whether the change plausibly costs an existing verdict. It does not need
the pass probability, Monte Carlo precision or replication count of the study
itself. A projected failure under the registered reading matters even if a
paired uncertainty interval overlaps zero. With no evidence of invalidation,
including an inconclusive probe, the result stands. Keep uncertainty, lost
keys and the recorded-before note visible. A deterministic bug needs repair.
A route withdrawn from support loses the corresponding claim.

* **Correct variable importance.** tests/studies/variable_importance.py:107–109,1044
  puts both collinear_pair scenarios in reported_scenarios. The committed
  performance-tests.csv marks collinear_pair__in_sample reported. In
  evidence/performance.py:196–234 the reported flag bypasses the truth decision
  even if a numeric endpoint misses. Use five gated in-sample primary scenarios
  (60 truth rows), not six. Drop that sixth fit from the budget or label it
  diagnostic only. Preserve the five property laws, joint max-t, shared draws,
  one-sided controls and the two calibration targets as proposed. Do not gate
  moderate signals or use marginal coverage to infer family error.
* **Accept the ten no-probe readings with the stated successful-set condition.**
  The two small reporting records license no independent claim. The other
  arguments distinguish moments of fitted points from reported errors, original
  scores from variance weights, and a constant treatment score from a varying one.
  Check adapters that can discard a fit on a changed field. A source trace with
  existing tests can settle that dependency. No separate simulated study or new
  fixture per adapter is necessary. Keep the newer longitudinal and prior-score
  event exclusions. Count a moved ancillary table as recorded before even if
  the target statistic stays fixed.
* Conversely the three option studies use tests/studies/mtp_study_tools.py:307ff
  and their design tests to check truth and selected properties despite reporting
  policy. The reassignment study licenses registry rows and its S6 passed 30/30
  against 21/30 (method-evidence/learner-assessment-reassignment.md, rule S6).
  Retain these checks. Carry the two intercept-only option D controls. Keep
  varying-g positives, the stopping witnesses and the plain versus widened N
  control. In the ordinary families the three quoted K upper anchors match
  properties.csv. The ordinary tmle3 K has no derived controls. The two weighted
  records do. Use the declared roles, not the union of all K rules.
* Keep separate comparator and truth readings. The truth overcoverage flag and
  SE resolution column do not independently fail the standard truth reader.
  In evidence/comparison.py:198–247 calibration resolution *does* enter the
  decision alongside similarity, noninferiority and superiority. Recompute
  subject validity before using superiority. Keep the shared in-sample CV
  control with each registration's own positive and gain. Keep the two band
  sources' joint hit indicators and critical values, trial a1b K1, and the
  omitted-bound curve reconstruction separate from the plug-in fix. The sparse
  3 + 5 + 2 + 4 coverage readings match sparse_arm_support.py:686ff. No extra
  SE calibration gate or safety claim follows from those readings.

## Sparse Wald routes can largely be settled before fitting

In src/cleverly/estimators/_propensity_calibration.py:447–458,570–608 one arm
with fewer than 160 positive-weight carriers forces the whole old mechanism.
The other screens can only reduce entry. This gives a much stronger argument
than calling a law sparse.

* H1 (tests/studies/small_sample_laws.py:348–356,380ff) has iid treated count
  Binomial(2000,p), with p at most exp(-3.4) times
  (0.4 + 0.3 exp(.25) + 0.2 exp(.5) + 0.1 exp(.75)), below .044275.
  The Chernoff bound exp(-2000 KL(.08 || p)) is below 2.2e-11. Even a union
  bound over 2,000 small-sample and 4,000 asymmetric draws is below 1.4e-7.
* D2 (asymmetric_wald_laws.py:19,343ff,398–401) has iid untreated probability
  E[t/(1+t)] with t = exp(-2.9 - .35 W). Since t/(1+t) <= t - t² + t³,
  writing m(k) = exp(-2.9 k + .35² k²/2) gives p <= m(1)-m(2)+m(3)
  < .054920. At that upper p the binomial mass at 160 divided by
  1 - (1840/161) p/(1-p) bounds the entire tail by 2.3e-6. The chance of
  even one eligible draw among 4,000 is below .0092 by the union bound.

These are law-level upper bounds, not facts about the fixed seeds. They give
no reason to expect a margin-sized effect. For an exact shortcut in the
reviewed probe, inspect arm counts from existing inputs or reproduce only
the original sample draws within budget. Preserve each study's own stream.
Keys below the minimum have zero paired shift, including all their controls.
If observed on every registered key this settles those readings exactly.
Otherwise fit eligible keys within the planned pairs and retain all forced
zeros in the denominator. A prefix with none eligible gives limited evidence,
not a proof for the rest. Do not apply the .03 constant-probability calculation
to A3, whose high groups instead have .20, or to the smooth law.

## Make the short reading executable

1. **Separate sample identity from summary size.** Preserve original replicate
   IDs and requested ranges through generation and indexed controls
   (evidence/property_verdicts.py:1148–1196). Then give each summary the
   actual attempted paired denominator, with its own stamped failures.
   Treat a missing computational partner as incomplete, never a statistical
   failure. In asymmetric_wald_properties.py:506–532, passing 400 requested
   rows makes the reader expect 400 first-leg trials, while passing 4,000
   makes it expect 2,000. Neither matches 200 + 200. Explicitly supply 200
   first-leg trials in a probe adapter, retaining the original phase mask,
   400 for full readings and actual shown counts for conditional clauses.
   Verify the adapter on the historical 2,000 + 2,000 split. Combine phase
   counts before computing a nonlinear limit, never average two limits.
2. **Keep one declared decision.** Retain the proposed numeric endpoint shift
   for defined endpoints. For a count gate translate the paired rate change
   onto the original count as planned. Show full-size count reconstructions
   alongside endpoint shifts for exact limits. Translate joint categories
   together (shown hits, shown misses, withheld, lost, or gain wins/losses),
   preserving totals and feasible integer outcomes. Flag contradictory readings
   for review. A zero discordance denominator gives no conditional gain estimate.
   An unchanged path proved for all keys can simply retain the committed gain.
   A failed short-sample CI by itself is never the projected verdict.
3. **Bound computation.** Preserve the original bootstrap for the two endpoint
   readings with aligned random indices. Remove the blanket requirement for
   another 999 full endpoint recomputations when each itself needs a bootstrap.
   Reuse paired resamples for smooth shifts, give switch counts and exact
   directional limits for discrete changes, and state when uncertainty on a
   nonlinear endpoint is unresolved. These are advisory diagnostics. Do not
   replace either registered endpoint by a bootstrap of a different statistic.
   Prioritize the closest exposed gates and their controls over diagnostic-only
   fits. Reserve summary time before starting another complete round. A measured
   first round is an estimate, so record overruns and partial pairs explicitly.
4. **Nested checks.** The top-rung rescaling follows validation/_readings.py
   subset_reading if the same successful subset points supply its numerator.
   Verify full-sample SE provenance and actual successful count before using
   119 df. Prefer the original reader for the tail and rejection convention.
   S6 needs whole 400-refit sets. Eight even perfect sets cannot prove 21
   by worst-case completion. Report that bound separately from the paired
   switch projection. The full 30-set replay is unnecessary. Keep the stated
   timing rule and no outcome-based expansion.
5. Verify old-mechanism emulation against the archived route and compare
   original decisions from committed tables. Do not require a current
   environment to reproduce every historical floating-point byte. Keep
   comparator inputs paired or explicitly pending, any support promotion a
   stop, and the separate safety and rerun reviews intact.

With these corrections the matrix is adequate for advisory projections. The
adapter review should check the endpoint map, selected keys, phases, failure
handling and budget before launch. This review authorizes no regeneration.

## Remediation

| Finding | Decision | Location and reason |
| --- | --- | --- |
| Reported collinear pair | Adopted | Joint inference now includes exactly five gated truth scenarios. |
| Ineligible Wald draws | Adopted | Check counts first. Only complete fixed-key exclusion proves unchanged output. |
| Phase counts | Adopted | Verify the shortened reader using original masks, 200 first-leg keys, 400 full and actual conditional counts. |
| Projection and uncertainty | Adopted | Preserve the original endpoint bootstrap, use paired draws for smooth shifts and exact directional switch limits, and keep totals coherent. |
| Nested checks | Adopted | Verify actual successful counts and SE provenance before rescaling. S6 retains whole sets and separates switch projections from worst-case bounds. |
