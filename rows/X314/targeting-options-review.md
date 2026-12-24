# X314 independent analytical review of the targeting options

Reviewed [targeting-options.md](targeting-options.md) at plans `d41791d40862`
against library `613d6582743` and the S law at `e8935ffeb594`. Static review only.

**Verdict.** The derivations pass. The free treatment fluctuation is a sound
candidate for diagnosis. No blocker or major in the mathematical note. Keep the
[existing hold](row.md) and [finding 1](independent-plan-review-2.md) open.
This review neither selects the estimator nor approves a plan or study.

## Independent checks

* With the same offset and design, monotonicity proves uniqueness of fitted
  probabilities on positive mass. In fact, for two approximate roots the
  weighted sum of squared probability differences is bounded by
  $d^\top(F_1-F_2)/4$, since clipped expit is $1/4$-Lipschitz. This gives no
  protection against displacement from the initial fit, or against a different
  choice of null-space coefficient changing carried predictions.
* For an incoming second value $t$, the score per group at zero is
  $-.005+c(1-.005/t)$, negative for both first moves. The pinned root gives
  $.115/.021>5$ for the ratio of the sums in the first fixture. At arbitrary
  bounded $(a,s)$ the rebuilt score is $.01(.005/a-1)+c(1-.005/s)$,
  strictly negative for $c=.00055$. For $c=.1/19$ it vanishes at $(.01,.1)$.
  The exact recurrence stays below .1 and above its previous value, with
  $t_{20}=.1-.089(.95)^{20}>.068$. These are idealized repeated mechanism
  steps. A tolerance stop, a refit or a stall can interrupt that sequence.
* For the first free step, drop the first probability to .005 along the
  specified line. The second has risen, so the score is then positive.
  Strict decrease in the active coefficient brackets the unique free root
  and gives the stated logit bound. The pinned move loses likelihood since
  the second group's empirical rate is below its starting prediction.
  The free gain identity has the correct KL orientation. The strict gain
  requires changed predictions on positive mass.
* S has $3n/200$ high clusters among $n/20$ of equal size at both specified
  sizes. The expected counts and floor comparisons check out. A pinned
  population deficit under the hypothetical isolated design does not establish
  what actually happens on fitted S.

## Source and scope

[Benkeser et al., section 3.2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5793673/)
defines $H_3=Q_r/g$ and uses a logit offset in Step 6. Equation (5) requires
all three empirical terms negligible at root-n scale. The displayed variance
uses both corrections and Theorem 1 also requires the remainder conditions.
The note correctly separates the elementary gain identity from those claims.
The paper's single-arm update alone does not establish the joint, weighted,
foldwise or finite-stop variants. In the binary library route the lower-arm
minus sign follows from the complement residual. Restating at the returned
denominator is essential. A small fixed-design score does not control this
restatement. Any inference conditional on passing a data-dependent screen
needs its own assessment, including interval availability and failures.

## Points to resolve before implementing the comparison

1. **Two numerical clips.** In `src/cleverly/fluctuation/mechanism.py`,
   `solve_mechanism` and `apply_mechanism_tilt` guard every offset at
   $10^{-12}$, while the initial score uses the supplied array. Even a zero
   tilt can move a later incoming value of $10^{-13}$. Separately,
   `_score.py:quasi_loglik` clips at $10^{-15}$, including during
   `iterative.py:_newton_logistic` backtracking. Its reported gain need not
   equal the Bernoulli gain in the proof. Require consistent offsets and
   evaluate actual gain stably from logits, or explicitly exclude and report
   all guard effects. Check the returned gradient independently of the
   small-step exit. Include zero-step and carry-only fixtures. Keep changes
   local to the intended estimator.
2. **Separate the interventions.** In `estimators/reduced.py:_roles`,
   `reduced_designs` reads the supplied arm directly while the signed target
   takes a bounded arm. A once-regularized initialization changes the design
   as well as the denominator. Trace those separately and keep the reduced
   probability rule fixed. For explicit bounds, compare the constrained step
   with its constrained zero endpoint and record any initial projection
   separately. In a rank-deficient solve specify the deterministic coefficient
   rule for carries. A training slab can influence later refits even when the
   current production score is unchanged.
3. **Limit the conclusion.** A free root can itself move arbitrarily far
   in ratio. A single constant design on a group with empirical fraction
   $1/2$ and incoming probability $p$ fits $1/2$, with ratio $1/(2p)$ and
   positive gain for $0<p<1/2$. This can be a useful correction. Keep the
   paired calibration, displacement and ordinary-law yield checks distinct.
   Freeze the acceptance margins, group definitions, failure handling and
   tolerance subsets before viewing candidate results. A successful inner
   fixture alone cannot answer the prior review.

## Constraints accepted for candidate design

| Point | Decision |
| --- | --- |
| 1 | Require explicit accounting for both guards, stable Bernoulli gain from the actual linear predictors, returned gradient and zero-step and carry controls. A guarded objective alone cannot verify ascent. |
| 2 | Keep the reduced rule fixed. Trace initial projections and both designs, and pin deterministic carry selection before implementation. |
| 3 | No diagnostic licenses a calibration claim. Freeze all acceptance rules before comparing the candidate. |

These are requirements for a future change. No empirical conclusion or release.
