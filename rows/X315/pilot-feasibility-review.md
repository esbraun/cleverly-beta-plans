# X315 safety pilot feasibility review

**Revise before implementation.** Reviewed plans 4a90053a2a03, [§5](plan.md),
[guide sizing](../../guide/studies.md#sizing), [pilot](safety-pilot.md),
library ccd84485c16 (S = tests/studies/sparse_arm_support.py and its inputs)
and d20a01a1bec for X313 uncal_reading. This is an analytical screen only.
No seeds opened, fits run or design clearance given.

## Why the current screen cannot work

1. Even one stochastic stop charged as specified makes every vector
   ineligible. With zero in 400, the Jeffreys predictive probability of
   zero in R is the product over i=0,…,R−1 of (400.5+i)/(401+i).
   It is .40835 at 2,000, .31632 at 3,600, .25007 at 6,000 and .15622 at
   16,000. Even a perfect method observed without error gets this charge.
   The result concerns the forecast model, not actual software reliability.
   More acceptance draws make it worse.
2. Even removing that obstacle, at r=1, s=.90/√400=.045, S p_ratio
   gives Φ(.849) at 3,420 supported and Φ(1.077) at 6,000. Its infinite-N
   limit Φ(.08/.045)≈.9623 gives at most .826 across five independent
   laws even with perfect within-law agreement. S inputs for no-id scale
   ATE have .020893√1198≈.723, still about .036 at 400. The plan's .9978
   uses a known target on log scale. S predicts on original scale with
   uncertainty in the pilot center. Neither calculation validates the other.
3. At the illustrative .30 changed share, take 120 changed pairs with
   **zero** discordances. Under the proposed Dirichlet update the future
   discordant count D given m has BetaBinomial(m,1,121) law and L given D
   is uniform on 0,…,D. Sum the probability of D times
   max(0,D−floor((D+floor(m/200))/2))/(D+1). Loss alone misses with
   probability .13699 at m=3,600 and .13683 at 4,800, on one target.
   Even nominal covers in 120 give substantial uncertainty in the .92
   tail. Forecasting conditional coverage and discordance this way cannot
   be expected to reproduce the favorable fixed-law illustration.

## Proposed decision rule for prior review

Resolve §5 explicitly **before draws**. The guide asks how often a correct
method passes. §5 also asks for a joint predictive forecast propagating
pilot uncertainty. Record a reviewed clarification if the following
correct-method calculation determines size and the unrestricted posterior
is a required sensitivity. Without that clarification keep the stricter
requirement and stop if unestablished. A change of interpretation after
seeing the pilot would invalidate this remedy.

* Precompute a design arm and an empirical arm on the same full grid.
  In the design arm use the guide's at-target calibration fallback when
  the pilot SD is near half the margin (the planned .045 vs .040 already
  anticipates this). Prespecify the trigger, e.g. check whether the
  centered pilot predictive at measured dispersion can size the family
  anywhere on the grid. Use regular arm-pooled prediction when precise.
  For fallback set coverage .95, ratio 1. For supported N compute exact
  binomial pass and Φ(.08√N/c−2.57583) with c=s√n on original scale.
  Validate scale and finite-bootstrap sensitivity, including the plan's
  log calculation with its own dispersion. Use the measured dispersion
  and show the .90 benchmark. Integrate over actual predicted support.
  Keep the .95 support gate. Use S reading_plugin's fixed-center clause
  calculations with observed centers as a departure screen. Extend each
  arm below .90 at the proposed size on independently declared draws and
  diagnose confirmed departures. Never inherit S sized_R's historical
  cap fallback or assume independence of clauses as in S forecasts.
* On 21/22 retain pilot predictive count distributions, including all
  vetoes, concordant unsupported draws and the exact changed predicate.
  At each qualifying m use the explicit correct-method reference of §5
  (both, 20 only, Guarded only, neither) = (.948,.002,.002,.048).
  Compute the paired union of both coverage misses and signed loss by
  multinomial summation, or bound by two binomial tails and the exact
  signed tail conditioning on D~Bin(m,.004), L|D~Bin(D,.5).
  Full supported readings require both covers only. Use .95 marginal
  cover and a union bound there. Integrate count failure once per subset,
  retaining the 20% and 3,600 minima. Equal nominal coverage does **not**
  imply .004 discordance. Show sensitivity to higher total discordance
  and directional imbalance, and the full posterior and observed plug-in.
  Investigate evidence against the reference assumptions before relying
  on them. If unresolved, predeclare an independent precision extension
  for the affected laws or stop. The guide's calibration fallback alone
  does not authorize target centering these paired gates.
* Separate invalid execution (missing records, broken code, misapplied
  interventions) from random samples causing a fit failure, degeneracy
  or a real status change. Require verified invariants and complete valid
  execution. Every observed stop still blocks. Enumerate stochastic
  mechanisms, bound known law risks such as absent arms by the actual
  assignment law, and include residual risk explicitly. For example,
  for correct-method design with a prospective per-draw residual risk
  assumption p, subtract at most R p per law by union bound, using actual
  prefix exposure for additional controls. Show p=0 and a prespecified
  range, solve for the largest tolerable rate on each vector, and report
  the unrestricted zero-event prediction above. Justify the design rate
  from mechanism analysis or comparable held evidence under review.
  Budget headroom alone supplies no estimate. A plausible unresolved
  stochastic failure cannot become a program invariant by fiat.
* For each law add marginal miss bounds for its gates, including controls
  and applicable failures, or use a validated joint calculation. Clamp,
  then multiply independent law successes. Require .90 per calibration
  reading, .95 calibration family and .90 whole safety simultaneously.
  Retain 16/17 execution stops with reporting outcomes ungated. Minimize
  forecast cost over qualifying 400-step vectors as declared. A practical
  search retains only undominated cost/success combinations within each
  family before joining families. Report both arms at selected sizes,
  smaller rungs, and binding clauses. Never splice favorable clauses
  from different scenarios. A design test should reproduce the three
  counterexamples above and show a feasible correct-method benchmark
  before committing to the pilot as a sizing exercise.

## Measurement

S calibration_control and paired_width match the M1 proposal. Pair
successful finite widths by replicate with each fit's own critical value,
including finite unsupported pairs, and verify that bypass reached the
variance path. X313 uncal_reading uses the shipped h times the derived
span ratio over the sum of shipped h on the identical finite pairs.
Keep correction and df, verify shift independently and reject a null
mutation. Use paired influence dispersion for each control, random finite
pair counts with empty sets failing, and their actual 2,000/6,000 prefixes.
Require both targets for each control and include all four in joint
sizing. Do not multiply their marginal powers on shared draws. Verify
the integrated X313 head before implementation sign-off. No change to a
law, threshold, witness, registered size or reporting designation.

## Remediation before any pilot draw

| Finding | Revision and disposition |
| --- | --- |
| 1. Zero-event prediction dominates every size | [Plan rev 3 §5](plan.md) and [pilot rev 2](safety-pilot.md) distinguish deterministic execution from random failures. Keep the unrestricted forecast as sensitivity. Include analytic risks and a prospective residual rate in design power with explicit prefix costs, sensitivity grid, break-even rates and mandatory justification or stop. |
| 2. Pilot-center uncertainty prevents calibration sizing | Family-wide centered feasibility test selects the guide fallback before using observed centers for departures. Preserve predictive counts, controls, original-scale dispersion and finite-bootstrap checks. Any required plug-in reading below .90 requires independent extension and diagnosis. |
| 3. Underresolved changed cover and discordance | Specify the joint correct-method alternative independently in §5. Compute signed and paired risks, retain unrestricted posterior, fixed-center and imbalance screens. Require investigation and resolution or stop. |
| Joint power and measurement | Rev 2 requires design-test reproduction of all three counterexamples and a conditional feasible benchmark, including controls, execution and 16/17. No acceptance gate, reporting designation, control interpretation or registered R changed. |

These revisions await fresh review. No new pilot, smoke or acceptance keys
were used. The benchmark assumes a residual risk and does not validate it.
