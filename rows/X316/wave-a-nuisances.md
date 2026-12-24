# X316 Wave A nuisance arms and diagnostics
Rev 4, 2026-12-24

Design addendum to [plan](plan.md) §§2–5 and [inventory](inventory.md).
Use [nuisance evidence](nuisance-revision.md) for roles, controls and disposition,
[width](width-plan.md) for eligibility and [sizing](sizing-revision.md) for counts.
Original library pins are at d895409fdc6, width locators at fe4325f3f1d including X237.
Reconcile with X316 4332c5dfc772 and main 2239d9229ed before use.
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

| Row | n | Fitted plans | Scored per n per nuisance arm | Adaptive companion |
| --- | --- | --- | --- | --- |
| G15 | 2,000 | both static | 10 | in-sample Donsker selection, fixed weights, iterated means |
| G31.weighted | 2,000 | both static | 10 | in-sample Donsker selection, fixed weights, one-step hazards |
| G31.weighted_per_horizon | 2,000 | both static | 10 | in-sample Donsker selection, fixed weights, iterative hazards |
| G14.three_arm | 2,000 and 16,000 | all three static | 9 | in-sample Donsker selection, iterated means |
| G17.three_arm | 2,000 and 16,000 | all three static | 3, arm1 only | five-fold adaptive, iterated means |
| G31.three_arm | 2,000 | arm0, rule, policy | 9 | in-sample Donsker selection, one-step hazards on S3 |

Keep all eight owners and eight adaptive companions. Add three independently
required saturated hazard fits, one per G31 configuration at 2,000. Before extra
horizon variants this gives **19 fit streams and 155 positives per stage**.
Owner and adaptive each contribute 51 at 2,000 and 12 at 16,000. Saturated
hazards add 10 + 10 + 9, giving 92 required and 63 diagnostic performance
positives. Every fit gets pilot, primary, calibration, efficiency and control
instruments. Budget all eleven additions including retained prediction evaluation
and adaptive validation. Reprice and size A under its fixed share.
Gate every correct arm on every rung. Publish the additional adaptive performance positives
as diagnostics. Keep all controls, failure budgets, mandatory width and integrity checks
required on every arm. Investigate every red under plan §5.5 before disposition.
No learner-specific support field, success cutoff or exemption. Report the fitted
choices in limits as study information. Users choose and validate their learners.

## Paired sampling

Use one fresh data draw per (owner design including size, stage, replicate)
for all nuisance fits of that design. There are eight independent data streams
per stage before variants. Preserve the original roots and stage separation
in S/curve_levels.py:85–194 and [retired root exclusion](early-fit.md).
The independent unit for simulation is this entire replicate vector. Each
fit still has the owner's marginal data law. Pairing removes variation due
to different samples in comparisons and aligns observed risk sets. There is
no multiplication of effective R. These are linked measurements in one
experiment, as allowed by guide/studies.md Sizing. Use distinct IDs and
named disjoint learner, tuning and resampling streams for additions. Keep
fixed engine settings and deterministic fits, including owner fold settings.
Independent check and control experiments retain separate seeds. Derived
displacements remain deterministic children of their own positives.

Generate immutable input once or regenerate by the same data key. Verify
frame, order, weights, analysis masks and data digest. Fit separately with
no cross-fit sharing of predictions, fitted objects, selection, exclusions
or failure handling between nuisance arms. Run all siblings through a
single-arm loss. Retain missing components with reasons and charge every
dependent gate, never restrict to complete pairs. Extend pilot vectors
together. Rebuild required designs and their pruning with diagnostic files
absent, then evaluate every companion against that frozen set. Neither
diagnostic predictions nor their verdicts or widths can choose a donor,
change its minima or save a design from pruning. Their required checks
can still hold the group.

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
* At X316 4332c5dfc772 keep S/point_survival_hazard_properties.py:153–178
  and S/point_survival_curve_properties.py:304–327 as the owner path. In
  separate study calls replace only the correct hazard slot with
  CellMeans("hazard", scenario) from S/point_survival_common.py:582–666.
  Bind the actual weighted or S3 scenario. Fit all 16 or 24 possible W by
  treatment cells at each visit with observed weighted event proportions,
  training-marginal fallback on unseen histories and the same engine bounds.
  Keep both targeting walks distinct. This tests the estimator with unrestricted
  cell hazards, including interactions omitted by the additive reference.
  These cells span the truth. Each positive-mass cell's bounded weighted
  numerator and denominator have root-n error and denominator limit above
  zero, simultaneously by finiteness. Taking ratios gives root-n initial
  error and, with the correct cell mechanisms, order 1/n products subject to
  the owner's overlap, bounding and targeting conditions. Report constants,
  boundary predictions and targeting movement. Retain the distinct nonzero
  score witness below even if this fit solves its score already.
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

## Width eligibility at fe4325f3f1d

**Prerequisite.** Before adaptive implementation or reliance on legacy allowances,
complete independent review and resolution of [the historical correction](width-plan.md)
on the X316 branch. That audit owns the S/point_survival_common.py:582–597 CellMeans ambiguity,
affected-owner audit, recount and correction of C/_studied_widths.py:188–198
(all four G14 entries), and the old-label comparison. Its current formula
mistakes two binary L columns for treatment indicators and gives 23 instead
of 31. A blanket edit to a shared learner would also hit other designs.
Preserve the old fits, adverse evidence and labels outside explicitly
reviewed historical corrections. Treat any remaining discrepancy as blocking.
No extension of a historical allowance to these new levels by row alone.

### Inputs and counts

Use separate study adapters by role and law. For in-sample selecting classes
declare cleverly_design_columns(c) alongside the Donsker marker. Return the
widest candidate's non-intercept width even for zero selection weight,
unseen strata or a narrower realized fit. Check the constructor domain and
fail on unexpected widths. C/_design_width.py:399–452,605–624 calls the
declaration on total and within-arm inputs. L/data.py:4245–4262 gives K−1
columns for the single treatment block. The declared stack widths are

| Regression | Input columns c | Width | Owner counterpart |
| --- | --- | --- | --- |
| G14 terminal and earlier Q | 2,3,4 at visits 1,2,3 respectively | 8 × 2^(c−2) − 1 = 7,15,31 | same after correction |
| G15 terminal and earlier Q | 2 | 7 | 7 |
| G31 weighted hazards, both walks | 3 overall, 2 within | 15,7 | 5,4 |
| G31 S3 hazard | 4 overall, 2 within | 23,7 | 6,4 |

The owner additive declaration returns c+2 (S/point_survival_hazard_properties.py:
134–136). Keep the engine's treatment-products check even for that declaration.
The mechanisms do not supply outcome-width credit. For the selecting treatment
role W has width 7. For retention with K arms and j binary L columns use
8 K 2^j − 1 overall and 8 × 2^j − 1 within for diagnostic counts, binding j
from the specific node design. Keep retention outside the unused outcome
declaration because the same c can have different meanings across nodes.
The G17 outer split has no width overlay
(L/estimator.py:8454–8463), including with inner averaging. Assert its absence.

### Companion feasibility at 4332c5dfc772

At .02 the ordinary total risk-row and effective minority thresholds
are 50d and 12.5d respectively before tolerance, with 50 times within-arm
width for level rows. At S3 d=23 these are 1,150, 287.5 and 350.
Both weighted walks at d=15 need 750, 187.5 and 350 with actual Kish
masses. The additive fits cannot answer excesses at these widths, even
within level. The new required fits offer the full 23/7 and 15/7.
For each common successful draw the hazard mask, weights, event response
and level combinations depend only on observed data and the fixed plans
(L/hazard.py:1661–1720 and L/_node_widths.py:241–272,421–500).
Verify identical ratio multisets including constant paths, raw units,
contributing visits and null horizons between saturated and adaptive.
Hence on complete vectors their unanswered indicators match for **any**
frozen answer set, including after tail trimming and pruning. There is
no claim about independent new samples clearing the retained minima.
A red saturated donor, asymmetric failure or event deficit can still
block. Score each arm separately even on matched samples.

For Q the analogous plan-row and effective minority thresholds for
d=7,15,31 are (350,87.5), (750,187.5), (1550,387.5). G15 uses only
the first with actual weights. G14 uses all three at both sizes.
The plan rows and terminal responses coincide on common successful
draws. The earlier fractional responses can differ by learner
(L/sequential.py:4138–4189, L/_node_widths.py:211–240). Recompute
constant paths and both effective counts from each actual response.
G17 remains split only. At each in-sample target let M be the misses
of the matched required arm (saturated for hazards, owner for Q),
B the companion-only misses and C the required-only misses under
the final designs. Require M and M+B−C each at most floor(R/200).
Include losses and event deficits in the sets. This identity exposes
the risk of spending all slack even with equal columns. Keep the
original ranking and trimming. Never lower a minimum to cover B.

Before sizing, pin a complete pair, a changed fractional response,
a skipped regression and asymmetric losses in each direction. At
R=1,000, M=5 and B=1, fail with C=0 and pass with C=1 for the
companion share. Reject an independent redraw, additive credit for
a saturated excess, switched walks, a missing saturated gate and
diagnostic influence on pruning. Repeat with an ineligible saturated
source and no applicable answer. Require the hold even on green
adaptive performance.

### Evidence joins

Keep S/curve_levels.py:52–171 slugs and append '-adaptive' for companions
and '-saturated' for the three new required calls.
Use the owner's same scenario, plans and visits in that slug, implementation
cleverly. For each plan p and horizon k map printed risk_regimen[p @ t=k]
to (row, level, descriptor, k, cause index 0, wald, wald). Descriptors are
0,1,2 for arm0,arm1,arm2, rule for rule and stochastic for policy.
Use the actual fit cause None for the single-cause ratio lookup.
Join by slug, n, phase, replicate, seed, cell and printed name. Use
primary/{scenario} and interval_calibration/{p}_t{k}__{suffix}, suffix
correctly_specified for owner and saturated (distinct slugs), adaptive
for companion. Keep a common data key and distinct fit IDs. Pass that suffix
consistently through declaration, calibration generation, summary, failure
rules and displaced-control joins. Pin the full positive-to-control graph
including curve_level_primary_bias/{p}_t{k}__primary as a primary replay
(S/curve_levels_properties.py:95–145,225–264, S/curve_levels_displaced.py:
28–65, S/evidence/property_verdicts.py:1052–1070,1114–1136,1488).
No duplicate width credit for the replay, controls, pilot or unscored arms.

Owner and adaptive each contribute 48 in-sample levels at 2,000 and 9 at
16,000. Including saturated hazards count 143 in-sample cells (86 required,
57 diagnostic) and 12 split G17 cells (6 each) per phase, 286 and 24 across
primary and calibration. For phase counts summing to T this costs 15T
in-sample and 4T split fits, 143T width joins and 12T split joins before
pilots and variants. Additions alone cost 9T and 2T fits, 86T and 6T joins.
Reprice at locked counts.

### Decisions and verification

1. Capture the actual final _FitWidths.label inputs and outputs without
   modifying the estimate. Save the complete ratios via contributors and
   NodeWidths.read, including inside-limit items. Keep raw precision before
   export rounding. For each ratio keep row, target, plan, cause, shared
   flag, role, node, contributor horizon, columns, units, unit type, limit,
   lower-bound flag, unread error, excess, open/answered decision, evidence
   ID and final support status and reason separately from inference and key.
   See L/estimator.py:5483–5540,8651–8670, L/_node_widths.py:90–148,
   204–273,423–500 and S/longitudinal_width_counts.py:255–270.
   Read plan-specific outcome nodes 1..k for exactly horizon k, shared
   hazard visits through k and only the contributing plan's level ratios.
   Preserve a shared node's original null horizon as well as the read k.
2. Independently recompute Kish plan_rows for Q, risk_rows and the worst
   contributing level_rows for hazards including policy combinations. Use
   actual masked weights and targets. Include events for eligible fractional
   regressions. In this single-row setting event units are four times the
   smaller of (sum w y)^2 / sum(w² y) for response y and its complement,
   with zero for a missing class (C/_design_width.py:733–755). Keep the
   0.02 limit and 1e−9 relative tolerance. A zero denominator with positive
   width is past. Unread or unexpected lower-bound reports block evidence,
   even when the support key matches. An open past-limit ratio leaves the
   interval experimental. Keep this draw in calibration. Point views have
   no width restriction (C/_design_width.py:1225–1256).
3. Integrate the full roster into the reviewed width workflow and inventory
   (S/longitudinal_width_counts.py:103–166,469–545,562–617 and
   tests/unit/test_design_width_studies.py:1–9). Record all verdicts.
   Prove eligibility with passing required sources alone. Never depend on a diagnostic
   design. Count each phase, size, variant, nuisance arm and target separately.
   Keep lost fits in the denominator as unanswered, with failure IDs.
   Require at least ceil(.995 R) draws with **every** read ratio inside
   or answered. No design for fewer than one effective minority event per
   column (event units < 4 × columns). Such draws consume the same .5%
   allowance as all other unanswered draws. Use stable ranked candidate
   selection and downward unit rounding, then recheck the unrounded share.
   If any mandatory share fails, hold the dependent interval group.
   Remove the G15 uncounted reason only when passing eligible records
   supersede it. Retain the old red calibration explicitly.
4. Scope any newly earned design to the exact target tuple above and actual
   role, unit, visit and contributing horizon. Require known width no larger
   and units no smaller than supported under existing tolerance. Do not
   let the current row-wide and later-horizon matching in C/_design_width.py:
   359–388,863–866,1244–1256 widen old contrasts or neighboring levels.
   Use the historical correction's target-aware route where needed. Never
   add learner or study identity to a user key. If isolation is unavailable,
   withhold the new allowance. Even a qualifying study leaves individual
   unanswered wide fits experimental. Require unchanged old labels and
   numbers, gates and clipping outside the reviewed scope.
5. Pin active and inactive fixtures at the same key. For 31 columns compare
   1,549 versus 1,550 effective rows and separately 387 versus 388 minority
   events (1,548 versus 1,552 event units), holding other ratios inside.
   Verify the changing ratio, open set, reason and final interval label
   on a measured target with no answering design. Repeat across a studied
   unit boundary and with a fractional target. Reject 23 for 31, four
   inputs as width, dropped level or event checks, shifted horizon, wrong
   cause, broad old-design reuse, unread and rounded-across-limit records.
   Check 995 versus 994 answered in 1,000, including a lost fit, and the
   one-event-per-column boundary. Never change a threshold or exemption.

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
and unnormalized squared sums. Summarize uncertainty over independent replicate
vectors after fold aggregation, retaining within-fit dependence. For each t ≤ k on the same plan measure report
the products of Q[t,k] RMSE with g, each retention through t, raw cumulative d
and bounded cumulative d RMSE against true d. Also use RMSE of 1−d/estimated
bounded d and the signed integral of that factor times Q error. Scale products
by sqrt(n) alongside unscaled values. For the [diagnostic reading](nuisance-revision.md)
restore each measure's mass and account for the final fit and remaining terms.
Initial predictions alone cannot bound final drift. Apply actual resolved bounds
to each raw prefix independently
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

Require design integrity, baseline estimator calibration and controls on both rungs.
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
