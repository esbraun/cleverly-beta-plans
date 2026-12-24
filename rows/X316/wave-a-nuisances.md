# X316 Wave A nuisance arms and diagnostics

Design addendum to [plan rev 2](plan.md) at 2d3e1d1bfac1, §§2–5, and
[inventory](inventory.md). Original library pins are at d895409fdc6. The revision
below uses fe4325f3f1d including X237 and supersedes earlier width assumptions.
S means tests/studies,
C means src/cleverly, L means C/longitudinal. Static design only. No declaration,
run approval, evidence or change to the existing owners.

## Which claims need an adaptive companion?

All eight configurations. Distinguish **selection within a Donsker class** from
permission to use unrestricted adaptive fits. Only G17 has the latter here.
C/_support.py:1517,1682–1706,1734–1780,1995–2011,4465–4469 reads a selecting
finite library as Donsker if its members qualify, flags a non-Donsker in-sample fit
and adds the separate adaptive qualifier for t dependence. These are IID designs.
None requires a stacked parametric score. C/_support_rows.py:6095–6103,6120–6130,
6151–6162,6231–6265 and S/curve_levels.py:85–171,194–250 fix the following roster.
Keep the original study labels and declarations intact.

| Row | n | Fitted plans | Scored per n per nuisance arm | Additional fitted arm |
| --- | --- | --- | --- | --- |
| G15 | 2,000 | both static | 10 | in-sample Donsker selection, fixed weights, iterated means |
| G31.weighted | 2,000 | both static | 10 | in-sample Donsker selection, fixed weights, one-step hazards |
| G31.weighted_per_horizon | 2,000 | both static | 10 | in-sample Donsker selection, fixed weights, iterative hazards |
| G14.three_arm | 2,000 and 16,000 | all three static | 9 | in-sample Donsker selection, iterated means |
| G17.three_arm | 2,000 and 16,000 | all three static | 3, arm1 only | five-fold adaptive, iterated means |
| G31.three_arm | 2,000 | arm0, rule, policy | 9 | in-sample Donsker selection, one-step hazards on S3 |

One owner and one adaptive study design per line and size gives **16 fit streams,
126 size × arm × level positives per stage** before any additional horizon variants.
Each arm has 51 at 2,000 and 12 at 16,000. Use separate study IDs and disjoint
sampling roots for the additions, keeping owner roots and the early-fit exclusion.
Each gets full primary, calibration, efficiency and control obligations and its own
pilot. Pair all outputs of a fit and their derived controls through failures.
Budget eight additional fit streams plus the cost of internal validation and retained
prediction evaluation. Re-estimate throughput before booking. Recompute program-wide
sizing and hold a level across dependent arms and rungs under plan §§3, 5.3–5.5.
No learner-specific support field, success cutoff or exemption. Report the fitted
choices in limits as study information. Users choose and validate their learners.

## Fitted nuisance specification

* Preserve the owner both-correct call. S/point_survival_properties.py:256–294
  uses CellProbabilities for baseline assignment and CellMeans for retention,
  terminal response and fractional pseudo-outcomes. Fit Q separately on each
  plan's retained followers given covariate history. S/point_survival_curve_properties.py:
  168–206,304–327 and S/point_survival_hazard_properties.py:121–167 use the same
  mechanisms and node-specific AdditiveLogistic for one-cause hazards, with
  indicator main effects including treatment. The true logit is additive on both
  no-L laws. Keep this nonsaturated hazard baseline. No hazard pseudo-learner.
  The cell regressions span every finite history. No known nuisance or default
  library arm was substituted. S/point_survival_common.py:540–614 specifies
  weighted fitting, class order and the training-marginal unseen-cell fallback.
* For **every fitted role** in the companion use a study-only convex stack.
  Candidate 1 is the same saturated cell fit for the role (CellMeans also for
  hazards). Candidate 2 pools histories by a weighted additive least-squares
  regression with intercept and main effects for each distinct column level,
  dropping the first level, fitted separately to each class indicator or the
  scalar response. Minimize weighted **mean** squared loss plus 0.001 times
  squared non-intercept coefficients. Project class predictions onto the
  probability simplex and scalar predictions onto [0,1]. Use training levels
  only, unseen levels get the reference code. This pooled candidate may be
  misspecified. For hazards include the owner's AdditiveLogistic as candidate
  3. Retain its warning and convergence record. For G17 instead include as
  candidate 3 a weighted recursive partition of the supplied design, selecting
  the largest positive squared-loss reduction over columns and midpoint splits
  at each node, minimum five observations per child, ties by column then split.
  Stop when no eligible improvement remains. Leaves return weighted proportions
  or means. This adaptive tree needs no Donsker marker under the five-fold key.
* In each actual role fit split eligible training units into five balanced
  internal folds by a reproducible permutation from a dedicated, frozen inner
  stream, independent of responses. Use min(5, training count) folds. With one
  observation use its constant. Use the same folds for candidates. Minimize
  total weighted out-of-fold squared error (sum across classes for Brier loss)
  over nonnegative weights summing to one. Break nonunique minima by minimum
  Euclidean norm. Deploy the arithmetic mean of the internal-fold stacks
  with the **same** convex coefficients on every prediction design. Keep
  the exact component fits used in validation. No candidate refit. Preserve class order and
  align missing inner classes with zero columns. A single observed class gives
  a constant predictor. Keep outer engine refusals and constant paths intact.
  Log fold IDs, risks, coefficients, fallback and convergence by fit. Fail closed
  on invalid optimizers, missing joins or nonfinite predictions under the declared
  failure rules. No switching candidates after looking at results.
* Use the original sample weights throughout training, internal validation,
  and targeting, including the logistic pipeline. In weighted designs
  w = 1 + W1/2, E(w) = 1.25. The tilt is constant given W and leaves all
  conditional truths unchanged. Use the owner container's normalization once,
  no resampling, second tilt or extra intervention weight in training.
  L/sequential.py:2469–2509,2986–3019,4069–4084,4116–4165 and
  L/hazard.py:1661–1720 show the designs, masks and weight arguments.
* In sample use a study class with the justified class marker
  cleverly_learner_family = "donsker" for this bounded finite-domain library
  only. A fixed finite vector of [0,1] predictions lies in a bounded Euclidean
  cube even after selecting convex weights. Never mark it parametric. Use a
  separate unmarked adaptive implementation for G17. Preserve its five actual
  outer splits, including the untargeted recursion wholly within outer training
  and pooled targeting after stitching (L/sequential.py:5895–5924,6179–6207,
  6363–6377). Internal CV selects a regression on the supplied pseudo-responses.
  They can share downstream training information within that outer fold, so
  internal losses are tuning criteria only. No outer test unit supplies a
  pseudo-response, basis, split or coefficient to its training recursion.
  Keep G14 and G15's own backward updates. Never change outer splitting to
  enable a library.

Rate rationale on the stated laws. On each fixed positive-mass history, empirical
frequencies and bounded response sums differ from population values by
O_p(n^(-1/2)) simultaneously over finitely many splits and cells. The saturated
candidate therefore attains that error. On each
validation split compare the convex prediction to the saturated one. The
squared-loss difference is squared distance plus a cross term bounded by that
distance times O_p(n^(-1/2)) from the validation cell means. Minimization gives
aggregate validation distance O_p(n^(-1/2)) even with O(1/n) excess mean loss.
Every fixed split and history has validation mass bounded away from zero
with probability tending to one. Thus each fold stack attains that order,
and convexity transfers it to their average without assuming logistic solver
accuracy, split stability or independent pseudo-responses. Apply backward
induction to the finite pseudo-response tables, whose downstream estimation
errors enter additively, under the owner's regular targeting conditions.
Thus products have the intended O_p(1/n) scale under these conditions.
This is a design rationale, with no empirical rate claim or guarantee for
arbitrary learners.

### Numerical contract at fe4325f3f1d

For each nonconstant solve use the normalized weighted validation loss F
defined above and analysis sample size n (including G17). Enumerate every
nonempty simplex face, at most seven. On each solve the equality-constrained
quadratic by rank-revealing elimination, taking the minimum-norm coefficient
solution in a flat direction. Discard infeasible faces. A constrained minimum
on the boundary appears on a smaller face. Among minimizers choose smallest
squared coefficient norm, with fixed candidate order for reproducibility.
Resolve ambiguous rank, feasibility and equality by exact rational arithmetic
on the stored finite validation inputs, including a singular-face fallback.
Never add a penalty to the stacking objective. Recheck the serialized output
from the original rows independently. Require nonnegative finite coefficients,
sum within 1e−12 of one, then normalize before use. Require both

    F(alpha) − F(saturated vertex) ≤ 1e−6/n
    dot(alpha, grad F(alpha)) − min_j grad_j F(alpha) ≤ 1e−6/n.

The second bounds excess loss by convexity. Resolve roundoff at a boundary
by higher precision, never by enlarging the tolerance. For every prefix and
class replay predictions from retained fold learners, recompute the arithmetic
average with the selected coefficients, and check deployed outputs within
1e−12 absolute and the original validation rows against their own fold stack
before averaging. Apply the engine's existing clipping only where it applies.
Reject missing folds, accidental full refits and altered class order. Check
the certificate on an inaccurate finite interior solution, a saturated optimum,
duplicated and collinear candidates, near ties, separated logistic samples and
an intentionally swapped fold. Pin the minimum-norm tie and a case where
averaging and refitting differ.

Keep S/point_survival_hazard_properties.py:121–152 unchanged. Log separation
(including quasi-separation via existence of a weakly separating direction
with at least one strict margin), warnings, iterations, normalized weighted
score infinity norm including intercept, and smallest normalized information
eigenvalue for each nonconstant logistic fit. For the **owner** the root-n
interpretation assumes interior probabilities, local information bounded
away from zero and numerical score error o(n^(−1/2)). Report comparison
with 1/n as a diagnostic. Its fixed solver tolerance does not imply this
condition. Finite separated or warned predictions stay in the estimator
and the ledger. Investigate departures before any rate interpretation.
Inner logistic fits need only valid probabilities for the stack argument.
An invalid numerical fit follows the declared whole-vector loss rule if
covered, otherwise it blocks registration. A broken certificate, prediction
join or replay is an implementation defect blocking use of the study.
No redraw, fallback solver selected by risk or learner-risk verdict.

## Exact out-of-training risk and prediction recovery

Use a study-side copy of the owner's constructor arguments with keep_learners=True
and the specified role objects. Leave existing owner functions alone. Compare
retention on/off on identical inputs for each design and arm in reviewed live
checks. Require equality of full support key to the owner, full target roster,
algorithm, split, bounds and inference route. Check retention leaves predictions,
estimates, influence curves, intervals, statuses and warnings invariant within
each arm. Record any realized status loss. An unexpected key blocks use.
Read result.fitted_learners by nuisance, node, regimen, horizon, cause and fold
(L/estimator.py:2582–2591, C/learners/kept.py:1–14,30–120). Fold 0 is in sample
for one split. For G17 use each model excluding its own held-out fold and
aggregate squared risks by held-out fractions before taking roots. Check fold
labels and actual training masks. Score all fitted plans, including G17 arm0
and arm2 as diagnostics. Keep constants, structural ones, and the no-event
hazard zero path distinct from missing learners (L/sequential.py:2469–2473,
4133–4141, L/hazard.py:1690–1705).

Evaluate each retained model **after fitting** on every realizable prefix of a
fresh population, by exact summation. No evaluation rows enter the estimator.
Construct a separate complete prefix design with the same column order and
held treatment coding as L/data.py:3535–3574,3834–3865 and the fit sites above.
Use W for g, current arm and history for retention and hazard, covariate history
alone for plan-specific Q. Reconcile predictions on corresponding actual rows
with initial engine arrays and class, clipping and constant conventions. A
retained learner returns the initial regression at that node, even if its
training response includes a downstream update. Keep final targeting movements,
residual scores, iteration counts and bound hits separately on actual rows.
Never treat a pooled targeted regression as a held-out initial prediction.

Independent truth from C/datasets/survival_point.py:55–119,159–170,465–480,569–598.
Enumerate W1 in {0,1}, W2 in {0,1,2,3}, each pair mass 1/8. For binary A,
g1 = .3 + .15 W1 + .075 W2. For three arms g1 = .25 + .1 W1 and
g2 = .25 + .04 W2. Use the complement for g0. Write B = 1[A>0].
L1 = 0. On the evolving law only, transition to L_t = 1 with probability
expit(−.5 + .6 W1 − .5 B + .8 L_prev), t > 1. Else L stays zero.
Retention r1 = 1 and r_t = 1 − (.03 + .02 B + .02 W1 + .01 W2 + .02 L_t)
thereafter. Event hazard h_t = expit(−2.3 + .08(t−1) + effect[A] + .35 W1
+ .15 W2 + .5 L_t), with effects (0, −.45, −.2) restricted to available arms.
Among units alive entering t and retained at t, Q[k,k] = h_k and
Q[t,k] = h_t + (1−h_t) E_L[Q[t+1,k] | W,A,L_t]. This is the conditional
uncensored risk, even at a fractional regression (L/sequential.py:5038–5052).
For hazards additionally compose the fitted initial hazards to Q. Integrate
Q[1,k] over W with the normalized tilt and the held plan probability once.
Check each result against the independent level truth. S3 uses arm W1 for
the rule and (.25, .25 + W1/4, .5 − W1/4) for the policy.

For prefix (W,a,L through t) let b be 1/8 times the L transition product and
prior event survival product. Put d_t = g_a times retention through t. Score g
over W by class, retention on b d_t/r_t, and h and Q on b d_t. Also report
plan risks under b times normalized tilt times plan probability, separately by
arm and combined. Normalize each measure by its total. For each role report
signed mean error, squared risk and its root against direct truth. Keep mass
and unnormalized squared sums. For each t ≤ k on the same plan measure report
the products of Q[t,k] RMSE with g, each retention through t, raw cumulative d
and bounded cumulative d RMSE against true d. Also use RMSE of 1−d/estimated
bounded d and the signed integral of that factor times Q error. Scale products
by sqrt(n) alongside unscaled values. These are diagnostics, no exact remainder
claim. Apply actual resolved bounds to each raw prefix independently
(L/sequential.py:520–540). Keep zero raw denominators visible, never invert
them or silently drop mass. Report raw and bounded tails, hit mass, targeting
changes, warnings and failures by arm, fold, node and horizon.

## Sparse support and review gates

Extend tests/unit/test_curve_levels_support.py:16–40,170–306 to every real
training, validation, evaluation and refit mask. At 2,000 minimum retained and
event expectations are 23.661 and 3.738 on weighted rows, 39.010 and 3.460
on S3 and 4.725 and .481 with evolving L. G17 outer training gives 3.780 and
.385, outer evaluation .945 and .096. At 16,000 multiply by eight. Internal
five-way training on G17 has roughly 3.024 and .308 at the smaller rung,
24.19 and 2.46 at the larger. Use actual eligible fold sizes and conditional
sampling without replacement for internal splits. For a simple random outer
sample of m and history mass p record (1−p)^m for absence, also for event,
survivor and dropout masses separately. Check the actual split law first.
Tabulate each node, arm, plan, ESS, unseen and constant training mass, fallback
frequency and held-out errors on those strata. Preserve all histories in exact
risk even when a held-out sample has none.

Require design integrity, estimator calibration and controls on both rungs.
Sparse cells motivate diagnostics and the second rung. They never authorize
discarding a draw, changing the key, reducing a gate or certifying a learner.
Mutate weight omission, wrong class order, carried event timing, repeated g,
dropped L history, swapped fold labels, missing fallback, missing arm and
saturated-only selection. Check a deterministic fixture with unequal held-out
losses and a nonzero targeting score, since a saturated in-sample fit can
already solve the score. Before declaration resolve any vacuous targeting
check with a distinct exact witness under plan §4, inspect numerical accuracy,
freeze streams and artifact joins, and complete independent study review under
guide/step-prompts.md §7 and guide/studies.md sizing and red-cell rules.
