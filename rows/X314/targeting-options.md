# X314. How a solved treatment score can move the propensity too far

Planning note for [finding 1](independent-plan-review-2.md) at plans
`906cde6b7555`. The [hold](row.md) stays. This is a derivation and a proposed
candidate for diagnosis. It contains no new draw results. Which step first moves
the mechanism on S is a question for the paired traces.

## What a better root search can accomplish

Write $x_i$ for the incoming logit, $H_i$ for a **fixed** row of the treatment
design, $C$ for clipping to $[\ell,h]$, $m(t)=C(\operatorname{expit}(t))$ and
$w_i\ge0$. Absorb any common normalization into the weights. The solver seeks

$$
 F(e)=\sum_i w_i H_i^\top[A_i-m(x_i+H_i e)]=0 .
$$

In binary complete data the columns are $(-r_0/g_0,r_1/g_1)$ at the incoming
denominators. See [the score derivation](bound-analysis.md) and, at library
`613d6582743`, `src/cleverly/estimators/targeting.py`,
`_solve_reduced_mechanism` and `_reduced_mechanism_score`.

**All exact roots of this inner equation give identical fitted probabilities on
the positive-weight rows.** For two roots take $d=e_2-e_1$ and $t_{ij}=x_i+H_i e_j$.
Then

$$
0=d^\top[F(e_1)-F(e_2)]
=\sum_i w_i (t_{i2}-t_{i1})[m(t_{i2})-m(t_{i1})].
$$

Each summand is nonnegative by monotonicity. Strictly different fitted probabilities
give a positive summand wherever the weight is positive. This covers kinks and rank
loss. It gives no uniqueness of logits on flat tails, coefficients in a null space,
predictions on carried designs, or subsequent rounds. For approximate roots the
left side can be appreciable if $\|d\|$ is large. Record both factors.

Consequently a convex search from zero can rescue an unsolved inner equation or
choose between coefficients, but cannot select closer **fitting probabilities** at
a different exact root. If a path stops at a small partial step, it has to recheck
the score. Rebuilding the design there changes the iteration itself. A per-step
limit alone gives no limit on cumulative displacement.

## An exact failure at frozen reductions

Use two groups of 200 unit-weight rows, one treated in each. Set $\ell=.01$,
$h=.99$, incoming treatment probabilities $(.01,t)$ with $t=.011$, $r_0=0$,
and fixed treated residual predictions $r_1=(.01,-c)$, $c>0$. This is a
mechanism-stage fixture with supplied signed reductions. It need not be generated
by any particular learner. The active column is $(1,-c/t)$. The score at zero
is negative for the examples below. At a negative tilt the first group stays
pinned and the second rises. For the second group's new probability $s$ the
equation, up to the common group weight, is

$$
 -.005 + (c/t)(s-.005)=0,\qquad s=.005+(.005/c)t .
$$

The indicated roots are interior in the second group, with a unique active
coefficient $-(t/c)[\operatorname{logit}(s)-\operatorname{logit}(t)]$.
The treatment log likelihood falls strictly because the first prediction stays
fixed while the second moves further above its observed rate of .005.

* **One inner solve.** Set $c=.00055$. Then $s=.105$. A displacement above
  threefold in the mean over both groups occurs at a solved inner equation.
  Restating at the new denominator gives $-.005+c(1-.005/s)<0$. Indeed no
  bounded pair can satisfy the restated equation here. The first term is at most
  $-.005$ and the second is less than $c$.
* **Many solved steps.** Set $c=.1/19$. Updating the denominator at each step gives
  $t_{k+1}=.005+.95t_k$, hence $t_k=.1-.089(.95)^k$. At 20 updates $t_k>.068$,
  already more than threefold in the mean over both groups. The limiting pair
  $(.01,.1)$ satisfies the **restated** equation exactly. This example distinguishes
  a cap at 20 from convergence. Any fixed fraction in $(0,1]$ of the probability
  increment simply replaces .95 by a contraction factor $1-.05\alpha$ for fraction $\alpha$.

A free logistic fit cannot make either first move. It must increase the likelihood
at an exact nonzero fit with changed predictions. For a sharper fixture, at the
first free root the first probability lies between .005 and .01. Its logit falls
by less than $\operatorname{logit}(.01)-\operatorname{logit}(.005)$ since the
second probability exceeds .005. The second logit therefore rises by less than
$c/.011$ times that quantity. Check the scalar root and the two fitted probabilities
independently. Repeat with arm labels reversed and a carried row with its own
offset and design. This isolates mechanism behavior even if no outcome is fitted.

## The candidate to diagnose

Prefer a free logistic fluctuation for guarded complete treatment fits with
automatic bounds and an active Q guard. Make truncation an explicit initialization
or sensitivity operation. Use a single treatment probability at each stage. This
is an estimator change and requires amending [rev 5](plan.md), including the
fixed-clipping and point-identity clauses of the solver prerequisite.

The source is [Benkeser, Carone, van der Laan and Gilbert (2017), Biometrika
104, 863–880](https://doi.org/10.1093/biomet/asx053),
[§3.2, Theorem 1, (5), displayed variance and Steps 2–7](https://pmc.ncbi.nlm.nih.gov/articles/PMC5793673/).
The logistic treatment update in Step 6 uses the current logit offset and
$Q_r/g$. The theorem places conditions on the final equations and remainders.
It supplies no finite-sample guarantee for the choice below.

With $p_i=\operatorname{expit}(x_i)$ and $s_i=\operatorname{expit}(x_i+H_i e)$
strictly interior, the weighted Bernoulli log likelihood satisfies

$$
 L(s)-L(p)=\sum_i w_i\,\mathrm{KL}(\mathrm{Bern}(s_i)\Vert\mathrm{Bern}(p_i))
 +e^\top\sum_i w_i H_i^\top(A_i-s_i).
$$

This follows by adding and subtracting the log ratio averaged under $s_i$.
At an exact free root the second term vanishes. For inexact roots check the
actual gain and the scalar residual product. Computing the latter in predictor
space avoids relying on the magnitude of a coefficient in an arbitrary basis.
Use the same offset probabilities at zero and in this check. For clipped predictions
the logit change differs from $H_i e$, so even a zero score does not remove the
residual term with the actual logit change. The inequality applies to each
treatment step, including closing. A gain pooled over rows can hide losses in
a subgroup and repeated gains need not keep the final fit near its initial value.
Retain a cumulative diagnostic as well.

### State and boundaries

1. For the clean diagnostic comparison, use the original primary predictions
   everywhere they are numerically interior. Apply the same numerical logit
   protection to **initial** estimated treatment predictions on all arrays if
   needed, record changes and retain the raw predictions separately. The existing
   `_LOGIT_GUARD` is a floating-point safeguard, with no statistical justification
   for inverse weights of that size. A boundary learner needs its own review.
   Keep an explicitly regularized initialization as a distinct candidate for that
   case, for example the existing automatic floor **once** before the prime and
   all reductions, followed by free tilts. It changes the initial index and can
   merge its levels. Never choose between candidates by each draw's interval or
   outcome. Predeclare how to treat exact zeros, separation, numerical saturation
   and nonfinite or unsafe inverses. If no admissible state can be produced,
   preserve the failure and withhold inference. A numerical guard hit earns no
   claim of inactivity.
2. Resolve the treatment rule before fitting reductions. Route the same effective
   array to the first (8) step, the design for $r$, the target $I/g-1$ for the
   signed reduction, both inputs of the bivariate construction where applicable,
   and all subsequent submodels. Keep the reduced probability $u$ a separate
   nuisance with its own recorded bounds. To isolate the treatment change keep
   its existing rule fixed. A fit with active $u$ truncation still has that
   limitation. A loose-bound comparison changing both bounds measures a different
   intervention. Separate actual contact on each from hypothetical contact with
   the old automatic treatment threshold.
3. Fit $e$ on production rows only. Use verified free roots and the endpoint
   objective checks from `613d6582743`. Retain explicit failures, score checks,
   update order, refit schedule and closing cap. Backtracking for numerical
   ascent within a fixed free solve must keep the original design and offset.
   If even a free solve fails, do not accept a remote clipped rescue. Apply
   exactly the accepted coefficient to each leave-two-out slab and evaluation
   companion with its **own** incoming offset and design in the stages that
   carry it. No carried prediction enters the production score or step choice.
   In closing the reductions are frozen and the evaluation companion still
   moves. Check carried rows separately, including a carry-only boundary case.
   An evaluation-only problem cannot alter the production estimate.
4. Preserve the complement in the binary simplex case and the separate indicator
   equations for multiple arms. Preserve strata blocks, weights, masks and
   zero-mass behavior. Rebuild (9) at the new denominator and after refits.
   At return verify, arm by arm, the identity
   $D=q-P_nq+I(Y-q)/g-J_Qr(I/g-1)-J_gIb(Y-q)$ on the equal-weight complete
   scale. Use the actual last fitted $b$ including its fit-time vintage. Check
   scores before centering. Preserve the joint covariance for contrasts. A
   variance-only clip, a raw residual with a clipped denominator, or clipping
   after the solve breaks the argument. The same risk arises if an existing
   `bounded_propensity` reader silently reinstates the old floor.
5. Respect explicit numeric bounds. Do not silently change a requested constrained
   fit to a free fit. Retain the declared endpoint and flag a materially descending
   constrained step or unsafe cumulative displacement even on a solved score.
   Withhold the affected inference if safety cannot be established. Keep the
   constraint and failure visible in sensitivity outputs and derived estimates.
   A retarget with fit-time reductions held fixed cannot stand in for a full
   refit. The original effective rule must round-trip through configuration,
   saved results, replays, repeats, variance, diagnostics and refit paths.
6. A declared treatment law retains its input validation and primary values.
   With no Q guard it stays fixed. With a Q guard the complete-data estimator
   deliberately **fluctuates** the declaration and subtracts (9). Preserve
   that behavior, the initial declaration in the fold slabs, and the companion's
   own declaration. Review any change in the post-declaration bound as a change
   to this estimator too. Freezing the declaration and retaining the correction
   would leave an unaddressed empirical term. Do not extend the argument to the
   separately derived missing-outcome or composite paths. Audit those callers
   of the shared solver and preserve their bounds and refusals. A demonstrated
   unsafe path there also needs a remedy before release.

Useful implementation anchors at `613d6582743` under `src/cleverly/` are
`estimators/drtmle.py` (fit-time bounds and ordinary refit closure),
`estimators/reduced.py` (`_roles` and `reduced_designs`),
`estimators/targeting.py` (`_Companion`, `solve_with_reduction`,
`_close_at_frozen_reductions`), `fluctuation/mechanism.py`
(`solve_mechanism`, `solve_bounded_mechanism`) and
`fluctuation/reduced.py`. See also `docs/technical-reference/dr-tmle/theorem.md`
under “A known treatment mechanism” and `targeting.md` under “The bound-inactive
scope”. Check each call site that currently shares one bound across several roles.

## Distinguishing a step failure from a sequence failure

At `e8935ffeb594`, `tests/studies/drtmle_sparse_support_laws.py` defines S
through `sparse_arm_support_laws.draw` and `cluster_mass_concentration_laws.learners`.
The low group is $v=0$ with probability .0065 of treatment. Its population share
by construction is .7. Its expected number treated is 18.2 at 4,000 and 36.4 at
8,000. The old floor $5/(\sqrt n\log n)$ exceeds .0065 at 4,000 and is slightly
below it at 8,000. If a low-group score had a constant positive design supported
only there, the expected rate below the floor would make the **population**
bounded equation infeasible there. Actual fitted signed columns need not isolate
the group. Cancellation across different rows can accommodate a pinned deficit.
This is a possible mechanism, pending the traces.

* Freeze the groups before targeting. On S use the known $v$ only in the study.
  For each arm and fixed group $B$, record the trajectory
  $R_B(k)=\sum_B w_i g_{ki}/\sum_B w_i g_{0i}$ and
  $M_B(k)=\sum_B w_i I_i/g_{ki}\,/\,\sum_B w_i$. Here $g_{0i}$ denotes initial
  predictions, with the raw and effective versions recorded separately. Check
  both tails, counts, mass, gain and residuals. Use direct sums rather than a
  mean of ratios for $R$. A constant rescaling multiplies $R$ and divides $M$
  by the same factor. Neither statistic establishes calibration on its own.
* For the production diagnostic use pretargeting risk groups defined only from
  the initial arm probabilities and the declared population. Include the low
  tail near the old floor and fixed lower cumulative-mass slices with ties kept
  together. Record denominators, empty groups, observed and expected arm counts
  and weighted mass. Track the worst round and final values and both directions
  of change. Tiny strata, misspecified initial predictions and unequal weights
  can invalidate a fixed alarm threshold. Assess the actual diagnostic against
  the separate true-region witness and gate its yield on ordinary laws. No
  learner identity or true subgroup enters production.
* On the requested frozen draws, localize the **first** departure. Compare the
  same incoming offset, design, score, clipped zero step, free proposal, accepted
  endpoint, restatement, refitted design and each closing update. Log the change
  in $R$, $M$ and likelihood separately for the proposal and the accepted step.
  A departure at a re-solved root and a departure accumulated across many rounds
  have different explanations. Refits can change the next design without moving
  the current propensity. Record the first differing carried array even when
  production agrees. Attach the final score decomposition and covariance by
  component from [the earlier analysis](bound-analysis.md). The independent
  review's threefold increase is a witness only. It has no validation as a decision threshold.
* Predeclare the paired frozen-draw acceptance including tolerance subsets, failures
  and interval availability before examining candidate results. A withheld
  interval cannot count as success. Keep the displacement check separate from
  concentration, contact and equation failures. Repeat the affected-evidence
  audit using the actual changed rules, including carried-only and initialization
  changes. Historical paired replays are diagnostic, with independent validation
  still required.

## What remains to justify

An inactive path with the same starting arrays, designs and deterministic solver
can be checked against the free reference step by step. Equality with a loose
numeric bound requires inactivity on **every** applicable training, reduction
and carry array, or an explicit account of differences. The free treatment
equation alone gives no equality to the old constrained estimator. If all rules
differ only on events whose probability tends to zero, asymptotic equivalence
follows by bounding the probability of any scaled difference by that event.
Positivity of the truth alone does not prove this for a growing set of predicted
arrays. We still need the applicable consistency, moment, conditioning,
empirical-process and remainder assumptions in [§2](plan.md), and negligible
final scores. A much smaller effective floor can increase variance, amplify the
signed reduction and expose separation. A solved score and increasing treatment
likelihood cannot certify the interval. If the free path remains unsafe, withhold
inference on the affected fits and return to review before selecting a count rule.
