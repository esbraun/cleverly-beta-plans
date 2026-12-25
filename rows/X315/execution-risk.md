# X315 safety execution risks

**Historical only.** Superseded by [plan rev 4](plan.md). No run authority.

Before pilot draws, 2026-12-24. Read with [the sizing declaration](safety-pilot.md).
The risk allowance is a conditional design assumption. The pilot estimates workload,
support and dispersion. Four hundred clean draws would give only a one-sided 99% upper
failure rate of 0.01145. Do not use them to certify a sub-millionth probability.

## Category loss and separation

Library sources at `c8bb81cde7fa`. In tests/studies/sparse_arm_support_laws.py:86–125
the assignments and outcomes are independent across rows **conditional on the fixed
region membership**, including when the fit uses a cluster id. The column cl indexes
groups of 20. Region and covariates are independent. In the first five pilot laws the
fit uses ten unstratified folds (the call in that module's fit, defaults in
src/cleverly/estimators/tmle.py:2091–2094). The assignment in
src/cleverly/learners/crossfit.py:1325–1368 partitions a permutation of rows or
distinct groups, independently of the responses. This deletes exactly one tenth
per training fit at these sizes. Check those counts on the actual run.

* At the smaller ladder rung 1,200 high and 2,800 low rows retain at least 800 and
  2,400 in training. The larger rungs double both bounds. Thus the probability
  of no low treated in training is at most exp(−31.2) per fold. An entire arm
  losing either outcome is rarer. For example the high treated alone contribute
  at least 800 × .9 × .438 = 315.36 expected rows of the less frequent outcome.
  The low controls contribute at least 2,400 × .987 × .416. Multiply the
  independent row nonoccurrence probabilities, bounded by exp(−expected count).
  Across ten folds and the four whole arm-outcome events plus no low treated,
  the sum is below 3e−13 per draw. Do not apply this to validation-fold tails.
* The three-arm fits use all rows. The smaller rare arm has expected size
  600 × .20 + 1,400 × .03 = 162, with at least 61 expected observations of
  each outcome. The union over the six categories costs at most 6 exp(−61).
  A count below 160 vetoes pooling. It is not a lost arm.
* Inherited logistic fits use positive L2 regularization on slopes
  (tests/studies/cluster_mass_concentration_laws.py:256–266 and the rigid Q
  transformation in sparse_arm_support_laws.py:169ff). Once every response
  class occurs, letting an unpenalized intercept diverge cannot maximize the
  penalized objective. The penalty prevents divergence in the slope directions.
  This addresses existence, not tolerance or run time of an iterative solver.

Law 22 instead has two unpenalized, main-effect logistic fits with positive weights.
A sufficient event for no complete or quasi separation is that every category
(sign of X, Z, A, Y) occurs. With Z and A fixed, the convex hulls of X among the
two outcomes then overlap around zero. Any separating affine score must be zero
on that interval and hence have zero slope and intercept in that stratum. All
four strata together force every coefficient of Q to vanish. For g, collapse
over Y and repeat at each Z with A as response. These conditions also ensure
full column rank. Sampling weights preserve this argument.

On either half of X the less frequent treatment has average probability
(log 2 − log(1 + exp(−1.3))) / 1.3 = .3477990206.
Every conditional outcome probability and complement is at least expit(−.95).
Each of the 16 categories therefore has probability at least
.3477990205 × .2788848219 / 4. The union bound for at least one empty
category in 1,120 independent rows is below 1.84 × 10⁻¹¹. This covers
separation and rank loss jointly. It does not assert that an absent
category always causes separation.

## Residual risks to assess on the pilot

* Verify solver convergence, clipping, nuisance tails, finite variance, support and
  failed-fit fields, including prefix controls. Bounded propensities and bounded Y
  keep the score inputs finite for regular predictions. A finite optimum does
  not guarantee numerical convergence, and a finite nuisance fit does not prove
  finite targeting or nondegenerate leverage. Check the score residuals, refusal
  reasons and extreme cases if any stop occurs.
* Cross-fitted fits cannot enter pooling and the two versions share point fitting
  and targeting. The guard compares the marginal and pooled flags and separate
  concentration flags before status precedence. No implication about all other
  support reasons follows from that veto. Require the actual paired checks,
  including zero weight, mapped estimates and controls. An observed failure of
  parity or a transition against the declared rule stops progression.
* Historical context only. At that library pin
  tests/canonical/sparse_arm_support/registered-report.txt records zero errors
  for each of the eight corresponding inherited cells, 2,000 draws each except
  9,200 for A3_0.12. Count a draw once, regardless of target count. Upper
  one-sided 99% limits 1−.01^(1/n) are .002300 and .000501 respectively.
  These runs share the law and nuisance fit but predate this guard. They cannot
  bound the new execution path at 5 × 10⁻⁷, and they do not measure law 22.
* Report all residual-risk sensitivities, including the largest tolerable rate,
  and assess model adequacy before fixing acceptance sizes. A credible larger
  hazard requires qualification at that rate too. No unconditional success
  probability, safety certification or waiver follows from this note.
