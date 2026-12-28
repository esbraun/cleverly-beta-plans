# X314. Repair DR-TMLE treatment targeting and assess sparse arm support
Rev 16, 2026-12-28

**Stop for design review. The full gate cannot pass as things stand.**
The revised complete-data comparison is testable. The separate first-40
availability rule still fails on composite n_500 key 38. Nothing here
repairs that loss. Explicit sparse inference remains weak. Accepting
that limitation for release would be a scope decision this plan does
not take. No build, launch or release clearance.

## 0. Sources read

- [Benkeser, Carone, van der Laan and Gilbert (2017), Biometrika 104, 863–880](https://doi.org/10.1093/biomet/asx053), [published text](https://pmc.ncbi.nlm.nih.gov/articles/PMC5793673/), section 2, sections 3.1–3.2 pp. 869–871, especially Theorem 1, (5) and Steps 2–7, Appendix A (A1)–(A2) and $R_{3n}$, Appendix B $\widetilde R_{5n}$–$\widetilde M_{2n}$. These give the target, reduced scores, subtraction in the variance and the required remainder conditions. Step 6 uses a logistic fluctuation of treatment with the current logit as offset. The paper gives no finite-sample guarantee for our joint or foldwise implementation, stabilization after fitting, safety veto or sparse-support threshold.
- New targeting anchors use library `613d6582743`. Original support, exact-law and documentation anchors use `b8da26d12e79` unless otherwise pinned. Reconcile both with the implementation base. The sign and conditioning audit is in “The conditioning terms are linear in one error” of `theorem.md` under `docs/technical-reference/dr-tmle/`, lines 468–526 and 566–579. The current calibration failure is in `docs/technical-reference/inference.md:773–799`. `docs/roadmap.md:225–258,364–403,2848–2927` allows a count for the label in F44(f). Follow `CLAUDE.md`, `docs/architecture-invariants.md:10–67` and `docs/development/{contributing:273–303,testing-strategy:249–265,method-benchmarking:437–520}.md`.
- `rows/X314/scope.md` and plans `861e276f:rows/X151/fixes/F18/step8/drtmle-raw/{README.md,drraw.py}`. These 800 reused draws give ATE and EY1 coverage 0.929 and 0.944, median SE/SD 0.84 and 0.85 and one label. The earlier calibrated run flagged about one fifth **and changed the SE**. Its conditional coverage cannot be assigned to a count-only change.
- The [second independent review](independent-plan-review-2.md) and [frozen traces](frozen-traces.md) identify the faulty treatment step. The [derivation](targeting-options.md) and [review](targeting-options-review.md) establish the limits of root search. The [selection options](selection-options.md) and [repeat review](selection-review-2.md) explain the error and yield criteria. The [third independent review](independent-plan-review-3.md) measured unacceptable loss of routine fits. Use [the proposed treatment step](treatment-options-10.md) and [numeric diagnosis](numeric-options-10.md) at library `a0e7ec11fe2`.
- The binding specifications are [targeting repair](targeting-repair.md), [frozen acceptance, rev 6](frozen-acceptance.md), [boundary design, rev 3](boundary-design.md) and [targeting evidence](targeting-evidence.md). [Objective repair](solver-scope.md) and [root recovery](root-remedy.md) govern the separate underlying numerical changes. A solver return is a proposal to the targeting loop. Its acceptance, diagnostic and inference rules come from the targeting repair. Use the [bound analysis](bound-analysis.md) for derivations and diagnostics only.

## 1. Decision and scope

**First fix the estimator.** On complete discrete DR-TMLE with the Q guard solve for a certified free logistic proposal. Restrict each row’s cumulative odds change to a factor of three in either direction, intersecting with any requested numeric bounds. If projection changes the production proposal, solve (9) with rowwise clipping. Only proved infeasibility at score tolerance permits the existing projected segment. Rev 16 below takes precedence over conflicting instructions in the linked specifications. Use the same coefficient and segment fraction per block on each carry’s own projected path. Automatic entry uses the original safe interior probabilities. Explicit entry projects before reductions. Keep the separate reduced probability rule for gr1. Use one effective treatment probability in every denominator, score and correction. Withhold on failed free solves and safety failures. A safe limited search miss returns identity as specified below. A segment stop may leave an unsolved equation. Preserve the full score, warning, exit and eligibility rules.

**Why this step.** The reviewer found 153 of 400 S fits with final low-region mean propensity over three times its starting value even after objective and root repairs. Removing the stall exit from the objective repair alone gave ATE coverage .767. In the supplied traces, exact bounded inner roots on draws 7 and 44 raised the mean ratio to 6.75 and 15.06 where the free proposals clipped for comparison gave 1.31 and 1.68. On draw 35 a failed search first pinned every low row, then successive steps moved the ratio to 12.5. Final contact and small scores can both miss the failure. These selected traces motivate the choice. Only the paired test in §5 can settle the frozen regression.

**Why limit cumulative odds.** A free step alone returned the three selected cases without displacement but lost 69 of 200 ordinary fits at 2,000 rows. A decreasing probability amplifies its next inverse and design even on a training row. A limit on movement from entry bounds the feedback on every row before the next design. The old group veto often acted on a single low-count row. Retain those groups for diagnosis without a pass threshold. The explicit route lost 44 of 60 canonical fits. Its old root search could stop on the mean score before the full design correction passed. Both routes now use the same free solver that continues until both checks pass. This choice can change the estimate, solve status and interval. No result on the new method is assumed.

The change covers complete treatment fits with `guard=("Q",)` or both guards, including declared mechanisms, both reductions, both orders, binary and multiple arms, strata, all permitted weighting and sampling designs, projections, training folds, repeats and evaluation companions. Keep each validated declaration and supported sample-weight tilt as the source of initial probabilities. With Q, equation (9) deliberately tilts them. Without Q, retain the existing mechanism rule and no treatment tilt. Preserve `guard=()` equivalence with uncalibrated plain TMLE. Keep the distinct composite and randomized missing-outcome equations and constraints. Apply the [shared route audit](route-audit.md) and the binding safeguards below. A solver can return usable-looking numbers even when no permitted probability solves its equation. A later successful update can erase the first failure. Preserve all current refusals.

**Then test whether an additional warning is justified.** Historical counts on the repaired estimator are the default. Add a count rule only on independently confirmed evidence of deficient intervals and useful clear yield. A warning may change qualification only. Require bitwise point and numerical inference identity with that warning bypassed on the identical estimator, safety actions included. Solver and targeting repairs can move points and inference. Isolate, audit and disclose those changes. Do not claim historical point identity from a warning comparison.

The candidate warning covers guarded, complete-data discrete arm means and their existing contrasts including ratios, estimated ordinary propensity, equal positive weights and independent rows, with or without baseline strata. Include all arm counts, both reductions, both orders, partial guards, in-sample, pooled and foldwise reduced fits and repeats. Exclude empty guards, declared or externally tilted mechanisms, varying weights, clusters, replicate designs, missing data, projections and other estimators. Their reference weights, sampling units or scores differ. The primary study claim is binary, unstratified and cross-fitted. S's 120 high groups describe a covariate pattern. They are neither `strata=` nor `id=`.

No learner inspection, opt-out or new composition. Keep `calibrate_propensity` ineffective for DR-TMLE. Explain the unavailable variance substitution in the documentation. “A calibrated DR-TMLE interval is unavailable. Replacing the propensity can change the influence curve of the fitted estimate even with a correct outcome model.”

## 2. Derivation and choice

Under consistency, conditional exchangeability given $W$ and positivity, write $I=1(A=a)$, $p=P(I=1\mid W)$, $q_0=E(Y\mid I=1,W)$, $\psi=E q_0$. Estimate by the empirical mean of targeted $q$. Use $g$ for the effective arm probability in the equations, $r=E(Y-q\mid I=1,g)$, $u=E(I\mid q)$, $b_g=E(I/g-1\mid q)/u$. At the population reductions the univariate curve, before centering, is

$$
D_g=q-\psi + I(1/g-J_g b_g)(Y-q)-J_Q r(I/g-1).
$$

$J_g,J_Q$ select the named guards. The empirical curve takes the actual fitted reductions, even if their score residuals are small. In the bivariate reduction $b_g=1/g-1/P(I=1\mid q,g)$. Stack the arm curves on the same rows, difference them for ATE and keep existing delta-method gradients for ratios.

### Treatment fluctuation

For a fixed binary design $H=(-r_0/g_0,r_1/g_1)$, incoming logit $x$ and solve weights $w$, the inner equation is $F(e)=H^\top w[A-m(x+He)]=0$ with diagonal weight operator $w$. The minus sign follows from the lower-arm complement. Use separate indicators for multiple arms. For any two exact roots and $d=e_2-e_1$,

$$
0=d^\top(F(e_1)-F(e_2))
=\sum_i w_i (H_i d)[m(x_i+H_i e_2)-m(x_i+H_i e_1)] .
$$

Every summand is nonnegative for either ordinary or clipped expit. Fitted probabilities therefore agree on positive weight rows, even at kinks. Coefficients, predictions on carried designs and subsequent rounds can differ. A closer exact root cannot rescue the fitted probabilities on draws 7 and 44.

For free logistic targeting let $p_i$ and $s_i$ denote the incoming and proposed probabilities in this paragraph. Adding and subtracting the log likelihood ratio averaged under $s_i$ gives

$$
L(s)-L(p)=\sum_i w_i\,\mathrm{KL}\{\mathrm{Bern}(s_i)\Vert\mathrm{Bern}(p_i)\}
+\sum_i w_i(H_i e)(A_i-s_i).
$$

The residual term vanishes at an exact root. Clipping disrupts this equality with $H_i e$ because the actual logit change can differ. Verify the gain and returned gradient directly, even for a reported success. Restate (9) using the new denominators and after refits. A gain on the fitting rows can coexist with extreme subgroup movement. Repeated gains give no cumulative bound. For entry b and odds multiplier c, the ratio of updated probability to b is c/(1−b+cb). Its complement ratio is 1/(1−b+cb). Thus bounding c between 1/3 and 3 also bounds both inverses relative to entry, including on training rows where a likelihood gain need not hold. This is an engineering limit, with no coverage interpretation. [Segment optimality](treatment-options-10.md#one-update-on-production) neither solves all the equations nor establishes the conditions for the stated curve.

### Shared stabilization before any empirical choice

Replacing $g$ by $s$ throughout would also require $r_s=E(Y-q\mid I=1,s)$ and $b_s=E(I/s-1\mid q)/u$. With $d=1/s-1/g$, the difference for $J_g=1$ is

$$
D_s-D_g= I(Y-q)\{d-E(d\mid I=1,q)\}
 -J_Q\{r_s(I/s-1)-r(I/g-1)\}.
$$

This follows by conditioning $I d$ on $q$. A main-only substitution leaves $I(Y-q)d$. Holding the old correction while adding $d$ to its coefficient instead cancels the entire residual change and gives no remedy. A bivariate refit changes the conditioning partition unless the mappings are invertible given $q$. Centering removes a constant only. The original point solves the original equations. A new variance needs at least an argument that the substitute curve has the right limiting covariance. An $o_p(1)$ empirical $L^2$ difference with bounded second moments would suffice by Cauchy–Schwarz, but a fixed calibration can fail it.

**First exact check.** `tests/discrete_law.py:34–44,660–664` and `tests/unit/test_influence_gateaux_drtmle.py:120–175,203–263,334–402` give $N=1000$, masses $(.5,.3,.2)$, $p=(.4,.6,.25)$ for treatment 1, and an injective outcome index for each arm in `q_right`. There $q=q_0$, $g=(.55,.35,.45)$ or its complement and only $J_g=1$. For any positive $s$ constant within each cell, $u=p$, $b_s=1/s-1/p$, so the coefficient is exactly $1/p$. In `g_right` only $J_Q=1$. With true $g=p$ the isotonic blocks recover each distinct frequency (smallest arm count 50, minimum 20) and level rescaling is identity. The targeted $q$ may be wrong, but $r_s=q_0-q$. Thus $D_s=q_0-\psi+I(Y-q_0)/p$ in both checks. The same identities hold at $g$. Hence **all six SD ratios are 1**, including ATE by rowwise subtraction. This compares the curve before leverage. An arbitrary change of $s$ in `g_right` would generally break that result.

**A falsifier even under H1.** Take three equally likely cells with Bernoulli treated outcome means $(.4,.4,.7)$, $p=(.2,.5,.25)$ and $g=(1/6,1/3,3/4)$. Work armwise, with the g guard. $1/g-1/p=(1,1,-8/3)$ is a function of $q_0$. At $q=q_0$ the raw corrected residual coefficients are $(5,2,4)$. Use 1,200 observations, 400 per cell, exact conditional counts and inert bounds. F18 pools the last two scores, with inverse-weight sum per row $(.5/(1/3)+.25/(3/4))/2=11/12$. Its shape-preserving $s$ is $(.2,11/36,11/16)$. Then $d_1=-1,d_2=3/11$. Within the first outcome level the arm masses have ratio 2 to 5. Subtracting the conditional mean of $d$ leaves $(-10/11,4/11)$ and changes the coefficients to $(45/11,26/11,4)$. The first two cells' sum of $p k^2$ falls from 7 to $743/121$, hence variance falls by $(7-743/121)\,.24/3$. This is an oracle calculation at nuisance limits, without an estimated tie-breaking design. Even exact re-reduction cannot license this substitution generally. A data-dependent switch to another variance on apparent misses has no supporting theorem.

### Remainder

The ordinary drift $E[(q_n-q_0)(g_n-p)/g_n]$ can be first order. After reduction the wrong-outcome branch retains the leading term $E[(q_0-\bar q-E(q_0-\bar q\mid p))(p-g_n)/p]$. With wrong mechanism put $z=p/\bar g-1$ and $h=z-pE(z\mid q_0)/E(p\mid q_0)$. The term is $E[h(q_0-q_n)]$. Both are linear in one error. Require the original empirical-process, positivity, solve and reduced-fit conditions, the applicable guard and either both-right product rates, H1 (the first factor vanishes), H2 (the consistent index preserves its true level sets), or a known mechanism where applicable. The existing complete-arm inference status predates the withholding rule (`theorem.md:566–579`). The estimator change supplies no new evidence of those assumptions. Positivity of the truth alone does not bound the inverse moments of all fitted arrays. Do not assume asymptotic equivalence to constrained targeting without proving, for example, agreement on an event of probability tending to one across the entire path. Make no new one-wrong interval claim outside the stated conditions. Preserve `reduced_regression_plugin` withholding on guarded estimated-mechanism projections and replicate designs and all stronger statuses. Recheck the non-H1 case below.

### What the candidate warning measures

For every draw, arm and reported population take the $m$ actual rows of that arm. Keep the old decisions, including concentrated leverage. Independently check both vectors on those rows.

1. $k=1/g-J_g\hat b_g$ at the returned state. This is the coefficient of the outcome noise, including negative values. It need not sum to $n$. The $Q$ guard affects $g$ and the separate treatment residual. No claim that $k$ describes the entire variance.
2. $h=1/s$ at F18's variance propensity calculated from the **initial** fitted arm scores, just as in the smaller comparator. Sort unbounded scores, constrain isotonic blocks to a private DR minimum of 20, rescale bounded inverse weights within blocks and honor F18’s auto versus numeric clipping contract for this diagnostic alone. Its automatic limit is the reference limit for the original score, even when treatment targeting is free. This design check can see regions masked by shrinkage. It never enters a curve.

For either vector $x$ let $\pi_i=x_i^2/\sum x_j^2$, $c=1/\sum\pi_i^2$ and $T=(1/c-1/m)^{1/2}$. Under infinitesimal multiplicative perturbations $\exp(tZ_i)$ with independent standardized $Z_i$, the derivative at zero of $\log\|x\exp(tZ)\|_2-\log\|\exp(tZ)\|_2$ is $\sum(\pi_i-1/m) Z_i$. Its RMS is exactly $T$. This subtracts the exposure of a flat design with the same arm size. It is a deterministic sensitivity calculation. It estimates neither the law of the fitted propensity nor the actual error of an SE.

Retain all existing floors (20 cross-fitted and 160 in sample) and, in the candidate base B only, evaluate them on both vectors. B also forms the base of F and E. The [fourth-moment calculation and candidate rules](boundary-design.md) specify a count floor F and a competing excess-concentration rule E. The earlier .07 sensitivity is a comparator only. Use squared comparisons, clamp negative roundoff to zero, normalize by maximum magnitude before taking powers. An absent arm, all-zero vector, nonfinite input or unavailable required state cannot clear the check. Give the specific unavailable reason. Never use the helper's infinity for empty weights as evidence of support.

At the scale law's expected frequencies there are 36.4 low and 2,160 high treated rows. With true inverse weights the squared-weight Kish count is 36.626 and $T=0.164$. These are reference values, not a risk threshold. Identify the change in actual coverage and SE ratios across the count range, at multiple arm sizes. A rule that simply marks nearly all ordinary fits cannot qualify.

## 3. Implementation

### Required coupled updates on shared paths

Use library `066b8519f64` for these anchors. Preserve the equations and allowed configurations. Check each required inner return on its own design before using it. Stage and roll back by dependency, retain the original error and last safe state, and withhold affected estimates and inference. Do not combine surviving draws to replace a failed estimate.

- For [composite and randomized missing outcomes](missing-safety.md) check the actual product or separate treatment and observation equations. Preserve their distinct constraints, masks and offsets.
- For [coupled outcome solves](legacy-safety.md) distinguish a failed intermediate from a visible diagnostic on a terminal single solve. Include incremental callers and check coupled log-ratio projections through the final coefficient and curve solves. Preserve ordinary terminal eligibility rules. Never advertise a failed fold as successful on the strength of a pooled score.
- For [AdaptiveIPTW](adaptive-safety.md) retain the original key dependencies. A failed update cannot feed the next regression or a targeted estimate. Only independently available outputs survive. Stage retained learners and their counters so a rejected refit cannot leave a partial fold set.

### Rev 14. Clipped scores and overlap

[Repeat review](independent-plan-review-5-repeat.md), findings 1, 2 and 7.
These rules supersede rev 13's outcome gain check and the role of the neighbouring
coefficient search in [targeting repair](targeting-repair.md). See the
[diagnosis, limits and remaining refusals](independent-plan-review-5-response.md) of rev 13.

Let $t=o+Xb$, $l<u$ be interior probability bounds and $z$ the logit
$t$ clipped to their logits. Put $p=\operatorname{expit}(z)$. Use

$$M(b)=\sum_i w_i[y_i z_i-\log(1+\exp z_i)+(y_i-p_i)(t_i-z_i)].$$

Inside it is Bernoulli log likelihood. Each tail is its tangent with
slope $y-l$ or $y-u$. Slopes agree at the joins and never increase.
Thus for nonnegative weights it is concave, with gradient
$X^T W(y-p)$. A finite unconstrained root is a global maximum and
conversely. Existence and strict concavity are not guaranteed. Zero
weights contribute nothing. Null directions leave fitted logits unchanged
and flat tails can also destroy uniqueness. Use the same finite offset
at both ends even outside asymmetric limits. Clipping the offset first
would change the path. This agrees with the review up to a constant.

On the last clipped outcome refinement compare to $b=0$ at that
refinement's offset. Sum weighted row differences with compensated
summation. Allow 32 binary64 epsilons times $\sum w(1+|o|+|t|)$
for cancellation in the two tangent evaluations, covering the short
chain of log, multiply and add operations at unit-bounded slopes.
This is an arithmetic allowance, not a score tolerance. If a full Newton step crosses a knot and increases the score
norm, halve as in the inner search until the maximum absolute gradient
strictly falls. Keep the existing iteration budget and original score
checks. On law P seed 394 this gave a gradient of 4.70e−15 and M gain
.02955 despite Bernoulli loss .06094. Preserve both
gains in the reduction record. Keep the existing gradient and return
checks, remove zero columns and use the existing pseudoinverse fallback
on dependent columns. Preserve Bernoulli reporting and outer stopping.

The same derivative applies to each fixed missing-mechanism block.
Its negative Bernoulli gain veto tests the wrong objective for a root.
In principle compare M at the proposed and zero increments instead.
It is not a literal replacement inside _gain, which receives the effective
incoming probability, not the guarded source offset. Pass the actual
offset and bounds, including for incoming observation probability one.
Keep the Bernoulli identity separate. Leave that code and the fifth
review's finding 4 open. Composite n_500 key 38 remains refused for
separation. No exception to the hold or the availability gate.

For a complete treatment block with independent span C, signs s = 2A−1
and positive weights, seek $C^T W\,\mathrm{diag}(s)v=0$ with $v_i\ge1$,
minimizing the sum of v. Homogeneity permits this normalization. A
separating direction would give a strictly positive inner product,
a contradiction. Reversing all signs preserves feasibility. On a final
sign miss recheck the actual score and correction in exact arithmetic.
Independently normalize the LP vector, project its signed proposal
exactly into the weighted orthogonal complement and require every sign
strict. A failed program or proof cannot authorize the update. The LP has no saturation
trigger. Preserve the earlier certified rounding when available.
Removing that selection moved answers at the last digits on seeds
33, 159 and 418. It no longer decides whether a fit returns. Retain entry, walls, segment, gain,
carry and final score checks.

Kept from rev 13:

* Keep complete treatment entry, cumulative odds walls, likelihood segment,
  free gradient, strict margin, correction and final score checks. Check
  the numerical exclusion zone at consumption. The free proposal only
  supplies a direction, score and likelihood. Keep the likelihood
  segment only for certified exclusion as specified below. Use the finite-logit and
  rounding rules in [targeting repair](targeting-repair.md). Test saturation,
  separation, near-boundary entry, and an unsafe realized endpoint separately.
* For coupled relative logistic outcomes, a final successful free Newton
  step can still miss after shrinkage. Within the last step's remaining
  Newton budget refine the clipped score at its fixed offset. For fitting
  design X and clipped q, solve for the correction using all residuals
  and information X' diag(w q(1-q) I(raw strictly interior)) X. This is the
  derivative of the score with sign reversed away from knots. Recompute
  the active set and require the existing inner tolerance. Discard failed
  refinements. Apply one coefficient to all arms and carries and retain the
  original returned-score test, failure and rollback rules. No partial solve
  can feed another regression. Test a pinned nonzero residual, independent
  root, carry and descending control.
* Missing-data group ratios become diagnostics on both routes. Preserve
  direction, weighted mass, group and inverse reconstruction. The entry
  product can be wrong by more than three. Keep actual probability,
  root, overshoot, gain, carry and transaction checks. Audit every remaining
  refusal, including negative gain and clipped overshoot, before clearance.
* Apply [movement limit rev 2](movement-limit.md) and frozen rev 6. Report
  certified shortened segments and full free caps separately. Preserve
  actual nonconvergence, warnings, the two 0.10 SE budgets on every
  target, majority jointly solved and all paired interval gates in the
  frozen comparison. Rev 16 adds one disposition and specifies the
  separate fresh gate by panel.
  Check the [decision fixtures](test_movement_rule.py) before integration.

### Rev 16. Solve (9) inside the frozen limits

[Review 6](independent-plan-review-6.md) closes findings 1 and 2.
Finding 3 stays open. Follow [review 7](independent-plan-review-7.md) with the checks below.

**Root.** Work per positive-mass production indicator and stratum.
Freeze H, weights and current logit x for this solve. Never reset the
entry box. Intersect its inward-rounded odds walls with explicit bounds
as today, including complement checks. Write t=x+He, z=t clipped between
the logits of the row's limits l,u and q=expit(z). Use exact endpoint
values at saturation. Integrating A−q gives

$$M(e)=\sum_i w_i[A_i z_i-\log(1+\exp z_i)+(A_i-q_i)(t_i-z_i)].$$

Bernoulli inside, it continues with slopes A−l and A−u. These meet
continuously and never increase. Thus M is concave and differentiable,
with gradient F above. Every finite root maximizes M globally and
conversely. This says nothing about joint convergence after H changes.

**Existence (review 6 corrected).** Use the **closed** box. For an
intercept, one treated in four and limits [.1,.25], the upper wall
solves exactly without strict feasibility. The objective then flattens.
Necessity of $H^T W(A-v)=0$, $l\le v\le u$ is immediate. For sufficiency
minimize weighted Bernoulli KL from v to incoming p on that nonempty
compact polytope. It has a unique solution after dropping zero weights.
The objective is smooth there since the walls are interior. The normal
cone of a polyhedron is generated by active constraint normals and
equality normals, even on a face. Thus for some finite multiplier e,
logit(v)−x equals He inside, is at least He at lower walls and at most
He at upper walls. This is precisely the clipped tilt. Fixed rows impose
no restriction on e. Rank loss can leave coefficients unidentified.

**Search first.** Keep the certified free solve. Use it unchanged if
no row projects. Otherwise start at zero. In a weighted orthonormal
basis U of the existing independent span set $f=U^T W(A-q)$ and

$$B=U^T\operatorname{diag}(wq(1-q)1_{l<q<u})U,\qquad
d=(B+.01\|f\|_2 I)^{-1} f.$$

The slope is positive for nonzero f even with singular active information.
Recompute the active set each time. Damping falls with the score so a
thin active set does not face a fixed penalty close to a root. Start
at one and halve for $\Delta M\ge10^{-4}\alpha f^T d$ with rev 14's
arithmetic allowance and score improvement on roundoff ties. Clipped
expit is 1/4-Lipschitz so small enough steps work in exact arithmetic.
Allow 30 trials per update, 200 updates instead of 50 for this **new
inner search only**, checking zero and the last iterate. This improves
the solver for the same equation. No change to free, outer or closing
budgets, tolerances or limits. Zero f alone never certifies a return.

Map back by the free design's deterministic minimum-norm lift in original
units. Replay the actual tilt and projection. Require finite M gain
from zero within the same allowance, record actual Bernoulli change
and verify its KL identity with the **realized** logit change. A negative
Bernoulli change alone cannot veto a root. Keep ordinary likelihood for
reporting and outer stopping. Recheck the realized q with the current
floating and exact certificate in original columns, including
$|\sum wH_j(A-q)|\le tol\min(n,\sum w)$ per block with full n,
maximum absolute weighted projection correction at most tol and strict
sign proof (rev 14 independent overlap allowed). Reassemble by arm and
stratum, divide by full n and check full-mass tolerance, then restate
with updated denominators and vintage. Never test only whitened scores.

**Only after search exhaustion.** A verified root needs no feasibility
LP. Otherwise test $|H^T W(A-v)|_j\le t_j$ in the closed box, with
$t_j=tol\min(n,\sum w)$ on the original unnormalized block scale.
Require exact substitution on stored inputs, repairing basic variables
or solving exactly if ambiguous. For exclusion require a dual direction
d satisfying, in exact arithmetic,

$$\sum_i w_i[(H_i d)A_i-\max\{(H_i d)l_i,(H_i d)u_i\}]
-\sum_j |d_j|t_j>0.$$

The first term minimizes the directional score, the second maximizes
it over the tolerance rectangle. Strict separation of compact convex
sets proves the alternative. Equality is insufficient. This concerns
one fixed design only. Feasible moments to tolerance alone certify
neither a tilt nor the correction, nor joint solvability.

* Only verified exclusion permits the existing projected likelihood
  segment, identity included, with its gain and replay checks.
* On verified feasibility and a missed search, discard trials. Return
  the incoming safe probabilities with zero increment and fraction,
  unchanged carries and the full incoming and restated scores. Stop
  targeting at a consistent boundary, preserving the incoming joint
  state across blocks. Record search exhaustion, leave unconverged
  and experimental, keep eligible points and uncertainty. No retry
  or later promotion. Zero-mass identity is unchanged.
* Failed free solve or failed safety check (including unresolved
  certificate, invalid endpoint or unsafe carry) still rolls back and
  withholds. Never consume a failed trial. A safe identity above is
  not a failed endpoint.

**Explicit limits.** After the last committed treatment update including
closing, read back the returned probabilities, even after identity.
Per affected indicator and repeat use the sum of positive production
weights at either requested endpoint divided by the corresponding
total positive weight on its fitting population. Pool strata by weight,
count a binary row once, check both stored arms, and compare exactly
by cross multiplication. More than 1% makes dependent inference at
most experimental. Equality does not. Keep stricter restrictions
including those for tighter limits. Propagate through repeats, contrasts,
curves, frames, summaries, save and replay. Keep eligible numbers.

Show arm, share, counts, wall, branch and gains. “An explicit treatment
limit held more than 1% of the fitting weight at return. Standard
errors can be too small even after convergence. Treat the interval as
experimental.” Search, earlier updates, training, zero weights and
odds-only contacts are diagnostic only. Check evaluation separately
on its own weights without changing production. This addresses final
imbalance, not the separate sparse count study.

**Diagnostic replay of review 7.** Use [the probe variants](review7_probe.py)
from the workspace root with an empty scratch output directory.
Apply [the patch](box_root_probe.patch) only on a scratch copy of
e0ec98b1fa4. Give absolute paths, one BLAS thread, three workers.
For search.py use the root_search_probe arguments COPY 0 100 OUT 3
with tmle on PYTHONPATH for unit fixtures. For sparse.py use
COPY BASE S b01 0 40 OUT 3 and for contact.py the same arguments
with each panel, bounds and exclusive end below. BASE is e8935ffeb594.
Use separate files. These are numerical probes, not exact certificates.

Retry only failed searches with LP multiple at most one on identical
blocks, leaving later steps unchanged. Law P had 474 misses, 412
outside tolerance. All 62 retries reached tolerance by update 169.
On S (.01) 858 of 860 misses were outside tolerance. Of the two
retries, key 10 took 11 updates and key 0 still missed. Test safe
identity there. A search budget cannot establish infeasibility.

Equal weights, first index zero. Count fits with explicit > 0,
last > 0 and 100 × last > n. The patch, not the retry, produced
these endpoints. b01, b005 and b002 use symmetric bounds with
lower limits .01, .005 and .002 respectively.

| Panel | End | Ever | At return | Over 1% |
| --- | ---: | ---: | ---: | ---: |
| M1000 b01 | 100 | 17 | 2 | 0 |
| M2000 b01 | 100 | 16 | 6 | 0 |
| M8000 b01 | 40 | 8 | 0 | 0 |
| S b01 | 40 | 40 | 40 | 40 |
| S b005 | 20 | 20 | 5 | 5 |
| S b002 | 20 | 3 | 0 | 0 |

These counts agree with review 7. At .005 the five flags include
three converged fits. Contact is an imperfect proxy for harm.

The .48–.74 in rev 15 was sparse-region mean A/g (reference one).
Review 7 gives EY1 SE ratios .55, .61, .63 and .78 against matched
automatic fits for the four converged S (.01) cases. A ratio to the
known mechanism was never measured by that statistic.

**Final misses.** Keep movement_limit and free_cap as defined in
[movement limit](movement-limit.md). Add a third disposition in both
fresh and frozen readers, after testing those two, because refitting
changes the equations. “Each treatment solve reached a root. The
equations did not settle together.” Independently replay **every**
positive block at each prime, round and closing solve with its own
incoming design and the free or clipped root proof. Require successful
outcome solves, a safe transaction, actual stall or cap, missed final
test and a trace from a solved equation to its first reopening after
a denominator, outcome or vintage change. Rebuild final signed scores
on returned rows. Exclude fallback lines, missed searches and missing
proofs. Keep all three counts disjoint, by key and target, all as
misses with original exits and warnings. Count search exhaustion and
other unexplained exits separately. Neither passes a required
disposition check. Test by deleting a root, swapping vintages, forcing
identity and hiding an over-budget contrast.

### Basis terms are a release gate

Keep all six sizes and settings under the fresh gate below. A held
exit remains a miss. Retain stronger inference restrictions. The
following is historical diagnosis of the rev 14 segment.

Diagnostic property keys 0–39, same seeds and folds. For each coefficient
apply the inverse empirical basis Gram matrix to (8) minus the treated
and plus the control (9) and (10) scores. Use each term and arm separately
before cancellation and divide by that coefficient's plug-in SE. This
does not make a withheld SE reportable. R and U are maxima over misses.

| 4k group | converged today / candidate / jointly | supported today / candidate | lost support | R | U | over |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| glm | 38 / 17 / 16 | 38 / 17 | 22 | .1355 | .1526 | 2 |
| both | 40 / 15 / 15 | 40 / 15 | 25 | .0880 | .0938 | 0 |
| slow | 40 / 26 / 26 | 40 / 26 | 14 | .3177 | .3177 | 5 |
| known | 40 / 27 / 27 | 40 / 27 | 13 | .3146 | .3146 | 2 |

All 75 misses ended on closing (9) step 20 with projection and
nonpositive initial slope. The outer loop stalled in 68 and capped
in seven. Clipping the free solution row by row then searching the straight
logit line to that point can point downhill and return zero. This
does not prove a constrained optimum. Review 6 found roots inside
the same walls on every limited basis solve it examined.
On all 23 glm misses the final free proposal crossed the threefold
odds wall on 2 to 45 rows and the tighter .01 or .99 wall on none.

On the same 40 glm inputs, diagnostic changes in memory only.

| change | solved / jointly | max U | over |
| --- | --- | ---: | ---: |
| 80 closing steps | 17 / 16 | .1526 | 2 |
| sixfold odds | 19 / 19 | .2127 | 2 |
| threefold probability ratio on both arms | 16 / 15 | .1571 | 1 |

More steps repeat the obstruction. Wider odds allow more movement
and worse residuals. Bounding both probability ratios controls both
inverses but still fails. On these glm draws use the same learners
and compare ordinary ATE with the two-term projection. Misses were
2 versus 23 at 4k, 7 versus 24 on the first 2k rows refitted, and
4 versus 21 using the true declared mechanism at 4k. The gap persists
at fixed size and mechanism. The basis changes the estimand and the
joint design, so this does not isolate a causal effect of one column.
No alternative here meets the gate.

### Build order and stopping tests

1. After independent design review, pin e0ec98b1fa4, today's code
   and the shipping reference separately. Keep the free solver. Test
   closed-face feasibility, a strict dual gap and zero gap, bad LP
   status, gap equal to and one ulp above the tolerance support,
   a verified root with the feasibility LP disabled,
   forced feasible exhaustion with safe identity and full score, rank and rescaling,
   and one-ulp score and correction failures. Compare small random
   blocks with independent primal and dual certificates. Reject the
   mutation that calls a Newton miss infeasible.
2. Add the limited solve and transaction. In test_treatment_fit.py
   keep both automatic roots and both arm reversals. At c=.00055
   the pinned first group requires the other rate .105, above
   .033/1.022. Raising the first only increases that requirement.
   Keep the proved no-root zero step and skipped NaN carry. At
   c=.1/19 take (.01,.01545), inside the box with first group pinned,
   zero score, positive M gain and negative Bernoulli gain. Require
   experimental inference and a real carry. A NaN carry now fails.
   In the strata test the first ten pin at b=.87/1.58 and the next
   ten take 1.2−b to sum to 12. Require fractions (1,1,0), branches
   root, free and infeasible blocked (.5 above .25), carried values
   (3/7,3/7,.2) and an unsolved total. Keep the interior-fraction
   regression independently on the old line. These tests distinguish
   feasibility from ascent on the wrong path.
3. Apply the stored coefficient per block on each training and
   evaluation row's own incoming logit, design and frozen entry limits,
   including closing. Only the no-root line interpolates after projection.
   Never fit on evaluation rows. Additivity gives separate weighted
   indicator by stratum solves, no simplex renormalization. Neither
   update order changes the fixed-block proof. It proves no carry gain,
   fold independence or joint convergence. Run the outside repeat and
   availability checks below before additional route fixtures.
4. Independently replay a three-arm, two-stratum weighted example with
   zero rows, unequal positive weights, nonzero interleaved terms and
   mixed branches in both orders, pooled and foldwise. Check direct
   sums and all denominators through refit and closing. Mutate arm
   order, weights, mask, coefficient, fraction, bounds, offset and
   reduction vintage separately. Perturb evaluation data and require
   identical production. Inject training rollback and isolated evaluation
   failure. Test status through repeats and serialization, including
   identity, odds-only, transient, exact 1%, adjacent weights,
   final explicit and withheld controls. Run §4 and the
   independent reader checks. Stop on any unexplained difference,
   uncertified return, broken control or new loss. Baseline failures
   remain open, including test_recovery_checks_only_assembled_blocks
   (1,041 checks versus one in review 6).
5. Replay dr_glm_4k draw 4 in both orders. Check per-round objectives,
   scores, refit vintages, closing and final support against the
   independent reader. Require convergence on the original call.
   Review 7 resolved the miss by changing the search. Remove the cap
   review because an inner numerical failure must be isolated before
   blaming outer stopping. Do not change the cap.

### Fresh gate and paper check

Freeze candidate, references, harness, reader, review and a disjoint
seed manifest before any new readings. Keep all existing controls and
the frozen acceptance order. Stop at any failed line for design review.
Never tune on the fresh panel or substitute keys.

**Used or reserved, inclusive.** Projection property 0–39 all six
(including slow 64k contact check 0–23), through 459 for glm and slow
4k, 600–799 all four 4k including glm 600–699. Law P 0–459 including
0–99 for search, 1000–1149 all four and unit seed 20261121.
Ordinary M1000 and M2000 auto 0–399, (.01,.99) 0–99, M2000 loose
0–199, M8000 explicit 0–39. Reserve through 999 for frozen auto.
Exclude normal seeds 920000–920099, route 0–39 each (one-guard
970000+i and 980000+i), first 40 per registered cell and canonical
0–1599 including reserved controls. S and S4000 pilot 0–399 include
7,35,44. S prefixes include auto 0–59, .01 through 39 and .005
and .002 through 19. Exclude smoke, archive, registration and all
prior unit and probe seeds. Verify against manifests and row hashes
including folds. Stop on collisions or uncertain provenance.

**Schedule.** 200 keys per cell against e8935ffeb594. Reconcile
shipping D as in frozen acceptance and show e0ec98b1fa4 separately.
Use 20000–20199 except M. Preserve intentional pairing across policies.

* Projection property dr_glm_4k, dr_both_4k, dr_known_4k, dr_slow_4k,
  dr_slow_16k and dr_slow_64k with explicit replicate indices.
  Law P refusal_probe asis, estimated and declared at 600 and 2000.
* fit_probe M1000 and M2000 auto. Use 120000–120199 on M throughout
  because 930000+20000 reuses the frozen 950000+j bootstrap seeds.
  Retire 20000–20199 on M. After ordinary and canonical clearance,
  use fit_probe S at 8000, draw 314150000+i and fold 314250000+i
  instead of pilot lookup, auto and (.01,.99). Total 2,800 pairs.
* Confirm 1% separately on those S pairs and on M1000, M2000 and
  M8000 (.01,.99) against matching auto. Add M8000 auto and S
  (.005,.995) and (.002,.998) on the same respective keys. Six
  additional cells, 1,200 pairs. Preserve eligibility and availability
  checks throughout. Report label costs and SE ratios on the two
  wider S settings, including false alarms. These are sensitivity
  checks, not an opportunity to select a different cut.

**Rev 15 replacements.** Search before the LP because a verified root
is its own witness. Use adaptive damping and the longer search for
thin information. Test exclusion at tolerance to avoid false fallback.
Replace automatic withholding on feasible exhaustion by safe identity
because no unsafe update is needed. Replace any historical contact by
returned weight because transients need not affect final imbalance.
Replace the cap review by replay and move M seeds as explained above.
Retain the rev 15 root objective, carries, caller tests, actual gains
and all unmodified safeguards.

**Gate changes and paper check.** Apply to the actual
returned state and all targets, including experimental ones. Keep all
other rules. Historical probes mix search versions and cannot pass
any fresh requirement.

1. Zero newly lost fits, points, SEs or intervals by key, target or
   union. Never trade losses for recoveries. The law P retries remove
   the observed numerical obstacle, with final safety still untested.
   Review 6 retained 360 route pairs and 1,400 outputs. The separate
   registration check below **fails** on composite key 38. Stop.
2. Majority jointly converged (101/200) per main cell except explicit
   S. Retain a typical solved pair. Law P joint counts 56,77,79,92
   per 100 and review 7's 160/160 candidate 4k solves are compatible.
   Review 6 saw 199 and 198/200 ordinary, 40/40 on each larger rung
   and 60/60 S auto. Full paired counts remain unverified.
3. Require an independently explained disposition for every main
   miss except explicit S. A verified reopened equation now counts
   because sequential roots do not imply simultaneous roots. The
   third disposition also supplements the two in frozen rev 6 without
   changing its budgets. On law P 36/50 misses are candidates. Replay
   all 50, including the other 14. A failed search flag is no proof.
4. Keep signed and pre-cancellation shares at most .10 SE per target
   on every miss for ordinary, projection and automatic S, including
   all basis terms. No cancellation credit. Unavailable shares fail.
   For law P compare the count of keys with any breach against today
   on identical pairs per setting and union. Require no increase and
   report both maxima, worst keys and all crossings both ways. This
   compares residual risk under a difficult projection law without
   declaring a large residual safe. Review 7 saw 10 versus 14 at 600
   pooled. Per-setting, 2000 and other panels still need verification.
5. Zero supported-to-experimental transitions per key in all four
   4k cells. Retain zero on both larger rungs to protect existing
   supported uses throughout the registered ladder. A required
   downgrade must be shown even when that fails the gate.
   Review 7 found no terminal contact in 64 larger fits despite four
   transient hits. This removes the label conflict. All other causes
   of changes still need checking.
6. Explicit S is a stress test of bounds that may exclude the truth.
   Replace convergence, disposition and residual pass conditions
   there by reporting all three, both residual shares, coverage and
   SEs beside today's on all keys, including search misses. Require availability and every
   over-cut fit experimental or more restricted. A warning cannot
   recover coverage. At .01 only 4/40 converged, 23/36 misses broke
   .10 SE and EY1 coverage was .75 versus .875. This is a serious
   method limitation. The proposed diagnostic gate could pass even
   with this harm. It cannot settle release scope.
7. Confirm the cut before adoption. Require correct classification
   at every share including equality. On S (.01,.99) require the
   rule to catch every EY1 SE below .75 of matched auto, with at
   least one such witness. Use the frozen quarter-scale discrepancy
   as a gross shrinkage control, not an oracle for calibration.
   Require no ordinary .01 control flagged by this new reason,
   since ordinary use should not lose qualification for negligible
   movement. Check the reason independently of other restrictions.
   Review 7's controls separate, but a finite panel cannot establish
   a universal boundary. Missing comparisons, no positive control or
   any failure leave the cut unconfirmed. Stop without retuning.
8. Keep every existing frozen availability, movement, interval,
   calibration, tail, yield and safety gate, including the full paired
   S and S4000 comparison with loose controls. These are separate
   from explicit S above. No full reading exists for this solver.
   The frozen M 200–399 overlap is historical regression only.
   Finding 4 of review 5, the missing-mechanism gain check and the
   full route check remain open. No automatic release on passage.

**Availability before additional fixtures.** Run no study under hold. Ask the outside reviewer for the focused repeat at the pushed commit. Require all nine [route probe](route_probe.py) kinds on indices 0 through 39 each and M1000 key 15 and M2000 key 165 on automatic bounds. Pair the identical inputs against e8935ffeb594, verify the shipping reference in [the protocol](frozen-acceptance.md) before acceptance and preserve differences. Require zero new fit losses by key. The two witnesses must return and meet the outcome solver tolerance. Report equation (9) separately. The route probe alone measures returns and exits. It cannot verify all target outputs. Require a separate paired check of every dependent output before further fixtures. If a route changes again, repeat its availability check. Before building more route fixtures require each affected registration's first 40 draws per affected setting and sample size with no new losses. Use the original declarations and full fit calls with all dependent outputs. Preserve expected refusals, warnings, exits and all failures. Check newly unavailable points, SEs and intervals individually and in union. A replacement success elsewhere never offsets a loss. For registrations with fewer keys preserve the full set and seek design review before extending it. Review the exact schedule before any launch. These are diagnostics only.

### Complete-data treatment and support

Paths relative to `src/cleverly/`. Keep new functions private.

### Solver and treatment acceptance

Pin the original, objective-only and recovered solvers separately. Compute the weighted mechanism likelihood at the returned probabilities and the outcome objective at the end of each round in both orders. Resolve valid missing objectives before summing. Recover feasible bounded roots after failed searches and correct false free successes under the [recovery specification](root-remedy.md). Retain verified results at the solver interface. Neither numerical repair prevents a bad but exactly solved treatment step. Compare those repairs separately from the following change at the caller. No public legacy mode.

Follow [targeting repair](targeting-repair.md) for the exact arithmetic, policy, safety tests, diagnostic groups, rollback and propagation. The following anchors use `613d6582743`.

- Resolve treatment policy before reduction inputs in `estimators/drtmle.py:1162–1202,1443–1490,1607–1711`. Carry the requested policy and effective treatment, reduction and reference limits separately through fit, config, serialization and replay. Never infer “auto” by equality of numeric limits. Preserve raw fitted values and declarations. Record initialization separately. Refuse unsafe automatic entry, including exact zero or one, before taking any inverse. For explicit bounds apply the numerical check to the projected entry. Preserve stricter validation of declarations.
- Audit `estimators/reduced.py:934–1000` and `fluctuation/reduced.py:95–280`. Use the same effective treatment state for the first (8), the index of the reduced outcome, the signed target, the bivariate design, and every later treatment design and inverse. Keep the fitted reduction vintage and its own `bounded_gr1` rule. This separation matters even when the treatment never contacts a limit.
- In `estimators/targeting.py:1571,1818–1870,1919,3252` and `fluctuation/mechanism.py:412–493,650–810` fit on production rows only. Preserve update order, refit schedule, outer and final score rulers, masks, strata, weight convention and caps. Apply each coefficient and segment fraction after rowwise projection on each carried array's own offset and design, including evaluation in closing. Check training arrays before they feed another fit. Evaluation cannot change the production fit. Compute actual likelihood gain on the correct comparison state, accounting for offset and objective guards. Check original-column gradients, rank, separation and deterministic carry coefficients independently. An optimizer success or a forced small step cannot establish safety.
- Check displacement from entry on fixed initial-risk groups throughout, including closing. Track both directions, first and worst excursions, accepted and rejected endpoints, final value and inverse-weight mass reconstruction. Measure the two former vetoes on the full proposal with only the explicit pair applied if present, before the envelope and fraction. Mark skipped carries unevaluable. Enforce the cumulative odds limits directly as in [targeting repair](targeting-repair.md#cumulative-gate-and-transaction). Mass reconstruction is descriptive. Keep the study's true regions out of production. Separate actual treatment, initialization and reduced-probability contacts from hypothetical contact with the former automatic threshold. Report contact, proximity and distance using the correction diagnostics without a refit. Apply the rev 16 returned weight rule. Contact alone never withholds.
- Except for the safe search-miss identity above, treat a failed inner endpoint, an invalid segment decision, or a breach of the path or numerical safety rules as unsafe. Never feed that proposal to a later round. Roll back the whole transaction, preserve the failure and withhold affected points and uncertainty, including dependent contrasts and bands. Retain the last safe state for diagnosis alone. Do not drop failed repeats, replicates or arms. An evaluation-only failure disables the affected evaluation output and leaves production unaffected. If no state is valid, preserve an explicit failure. Keep separate final-score and exit diagnostics. A converged closing pass cannot erase a safety failure. Record the equation, stage and original reason. Report `drtmle_targeting_unsafe` on treatment failure with “DR-TMLE inference is withheld because the treatment update failed a targeting safety check.” For outcome failure use “DR-TMLE inference is withheld because the outcome update failed a targeting safety check.” Preserve stronger restrictions.
- Read the returned state in `estimators/tmle.py:9200–9245,9324,11440–11523`, `inference/influence.py:5192–5257` and `validation/drtmle.py`. Audit every remaining propensity and bound reader, including the ordinary curve, leverage, corrections, validation, refits and sensitivity. Never reapply the old automatic floor to an automatic result. Keep ordinary and reduced denominators distinct. A fixed-reduction retarget cannot represent a full refit.

### Additional support only if qualified

Use these interfaces to test candidates on the repaired estimator. Until selection keep comparisons in a separate study harness. Implement the selected rule for independent verification only after freezing it. Omit the additional production checks entirely if no rule qualifies. Original support anchors below use `b8da26d12e79`.

- `estimators/drtmle.py:767–821` keeps `_calibrates_variance=False`. Override `_leveraged` with its base signature. Call `super` once, then attach only warning decisions. This intercepts both ordinary fits and retargets before `_carry_support` (`estimators/tmle.py:1428–1455,5192–5260,5292–5317,5448–5486`). Pass retargeted fluctuation maps at every applicable caller. A `_count_mechanism` override alone misses ordinary fits because their draws read `_stored_variance`. Never pass the second mechanism into the actual `arm_counts` call or replace `LeverageCorrection.label_count`. Keep the leverage record of the repaired estimator intact.
- Factor the eligible ordinary-propensity calculation from `estimators/tmle.py:9955–9995,10005–10018`, preserving TMLE's switch and all exclusions there. For the additional check only, ask the private helper directly under the section 1 conditions. Reuse `estimators/_propensity_calibration.py:113–156,231–270,291–323,424–527` for `mean` only, per stratum. Pin the DR minimum of 20 independently of the current TMLE value (`_inference_status.py:309`). Freeze the F18 block merge, tie, shape and clipping conventions with golden witnesses. X315 changes to TMLE selection must not silently alter this screen. If shared arithmetic changes, verify DR equivalence before integration or return for design and evidence review. Use each draw's own configuration and bounds. Preserve `None` for stored variance and propensity calibration records.
- Get $k$ from `reported_mechanism` and the final mean fluctuation (`estimators/tmle.py:9318–9326,10398–10448,11415–11497`, `estimators/targeting.py:1339–1356`). Share the effective arm probability and coefficient arithmetic with `inference/influence.py:5192–5220,5238–5257`, preserving the order of operations there. Never divide observed corrections by outcome residuals. Apply the effective treatment policy to the upper binary arm before complementing. Use separate indicator columns for more arms. Read `bounded_gr1` at the reduction bounds, respect `guard` and omit the ratio entirely without the g guard.
- Add a pure helper in `estimators/_arm_leverage.py`. Use `estimate_scopes` and the signed arm membership from `_estimand_blocks` (270–345,394–412,489–521), `arm_variance_share` (`inference/influence.py:1356–1398`), and `estimand_floor` (249–258). Evaluate each signed arm separately over the proper mask. Report the worst offending arm, draw, source, count, $m$, sensitivity and threshold, with deterministic tie order. The marginal scope uses all rows after within-stratum calibration. Retain evidence for every existing warning. Call the same sparse status and precedence machinery (782–849,967–1008) without reapplying a factor. Recurse to the row record so derived contrasts cannot restore support. Recompute the warning for retargeted fits and take the union over repeats.
- Give this case its own reason in `_inference_status.py:1766–1809` and plain summary branch (`_summary/_estimates.py:176–205`, `_summary/vocabulary.py:137–160`). For example, “This arm has too few effective observations in the DR-TMLE support check. The interval can be too short. Its standard error is unchanged and the interval is experimental.” Include a stable reason marker for this branch and keep the arm-specific detail in support. A missing check says which input is unavailable. Retain `sparse_arm_plugin`, experimental support, interval shown if otherwise available and F44 attribution. Preserve stronger statuses and retain the additional warning in the support reason where applicable. Do not imply the diagnostic itself widened an interval.
- Merge distinct sparse notes and evidence in stable order at both the estimate and its nested `row_record`. When `_sparse_support` rebuilds from classification, retain the earlier count or concentration detail alongside the new check and keep each reason once. Preserve unrelated qualifications. For a new check alone, supply its reason directly through `shown_reasons` instead of inserting the stock inverse-propensity sentence. Keep that sentence for an actual old measured trigger and the old unavailable-count message for a missing count.
- Generalize `uncounted_arm_reasons` (`_support.py:4376–4384,4417–4433,6518`) to collect the distinct marked sparse reasons across members and override `sparse_arm_plugin` in both band and bootstrap reconstruction (`inference/results.py:2470–2476`). Combine with member details without duplicating messages or inferring an old trigger from the status. Keep the band and bootstrap's own qualifications. Where only the status is available, make the shared plain, technical and assessment wording inclusive. For example, “The interval is experimental because an arm has too few effective observations, its weights or corrected outcome coefficients are concentrated, or a required support check is unavailable.” This covers `assessment.py:5493–5502` and `validation/nuisance.py:801` even with flat propensities. Keep historical bootstrap measurements specific to their original setting.

Safety and warning decisions are independent. Retain every applicable reason even if inference is withheld. A sparse note must never announce a shown interval where a stronger restriction withholds it. Propagate the targeting failure separately from the sparse support machinery. Do not infer either from contact, lack of a contract claim or the other status.

## 4. Tests by stage

**Before release, after the relevant availability checks above.** Include every fixed control specified in the three shared-path appendices in §3. Require fresh review of the implementation, propagation and evidence impact for each route. Test both bounded mechanism branches, the two-row likelihood witness and both outcome orders. Independently recompute the weighted returned objectives and every stopping decision. Include the [recovery witnesses](root-remedy.md#return-and-checks) and all affected consumers, including AdaptiveIPTW. Compare original, objective-only, recovered and targeting-repaired paths through the first divergence. Explain every changed point, curve, eligibility decision and interval.

Force finite failed (8) prime, intermediate (10) and joint closing outcome returns with small restated scores. Preserve the declared outcome criterion. Before splitting columns or consuming the endpoint, reject each failed step, verify the transaction snapshot, original failure and correct equation in the audit, no subsequent use, and accurate public reason even when (9) never ran. Control with successful inner steps and ordinary stall or closing cap. Include the numerical rank, separation and gradient witnesses in [targeting repair](targeting-repair.md).

Pin both [two-group fixtures](targeting-options.md#an-exact-failure-at-frozen-reductions) with 200 rows per group and one treated in each, incoming (.01,.011), signed treated reductions (.01,−c). At c=.00055 verify the exact constrained second probability .105 and the likelihood loss. At c=.1/19 verify successive constrained steps would give $t_k=.1-.089(.95)^k$ without a veto. Solve the free roots independently, reverse arms and add a distinct carry. Require failure of the legacy acceptance behavior. Verify the old line alone returns an unchanged boundary stop in both cases. At the caller use the rev 16 feasibility decisions. Pin the diluted numeric witnesses and all three scalar optimum cases in the targeting repair. Separate hard failures from the hypothetical prior vetoes. Test zero-step identity, guard edges, exact boundary inputs, separation, rank loss, actual gradient and stable gain, changed reductions, asymmetric bounds, both update orders, training-only and evaluation-only failures, both closing and outer rollback. Mutate signs, masks, complement, active guard, reduction vintage, carry routing and the old automatic clip at each reader. Trace unsafe and contact-only cases through all reporting paths in §6. Verify no unsafe inference can be restored by reconstruction. Include the independent reader mutations in [frozen acceptance](frozen-acceptance.md).

Extend `tests/unit/test_influence_gateaux_drtmle.py:371–455,505–544` with independent population arithmetic for the rejected shared substitution (both terms, including recomputed reductions) and delivered curve against `law.eif`. Check point, score, row identity and probability-weighted SD ratios within $10^{-12}$ on each of six cells. Use the full empirical distribution, not equally weighted support points. Mutate main alone and pin the nonunit ratios about 1.010, 0.884 and 0.956 for EY1, EY0 and ATE. Include the three-cell H1 falsifier, a nonzero Q correction, wrong subtraction, dropped guard and both corrections live on an off-truth fit.

**For the subsequent warning study and any release.**

1. Add `tests/unit/test_drtmle_sparse_support.py`. Compare the analytic sensitivity to independent directional derivatives along each coordinate, summing their squares. Use flat, signed, highly unequal and extremely rescaled weights, zero residual with nonzero coefficient, empty and zero support, exact floor and either side of the sensitivity boundary. Mutate first-power Kish, omit flat subtraction, misindex an arm and swap initial with final. Independently enumerate PAVA blocks with ties, numeric and auto clipping, opposite binary arm and three noncomplementary columns. Show cases where only $k$ fires, only $h$ fires, only the existing rule fires and where no rule fires. Force both a count below 20 and a count above 20 with large sensitivity.
2. Fit-level pairs run with the new postprocessor and with just that postprocessor bypassed. Pin points, scores, fluctuations, curves, covariance, leverage, df, SE, endpoints and numerical band limits bitwise. Retain `test_propensity_calibration.py:670–718`. Test both guards singly and together, bivariate, both update orders, repeat with one affected draw, pooled and foldwise, unequal stratum sizes, stratum-only label, mixed arm contrasts, post-fit ratios, band and repeat propagation, summary, frame, save/load, truncation retarget at original and changed bounds. Pin each exclusion and withholding precedence. Check correction and score diagnostics, no extra learner fit, no different RNG state. Distinguish a pre-existing experimental support row from an actual sparse flag.
3. Trace three cases through the estimate, row record, derived ratio, simultaneous band, bootstrap, assessment and nuisance notes. Use flat propensities and counts above the floor with only the corrected-coefficient check triggering, an unavailable required input, and a measured old trigger plus a new warning. Assert specific reasons where available, inclusive status-only text, no false propensity or measured-shortfall claim, and both notes once in the mixed case. Pin `carry_support` (`inference/influence.py:1190–1219`) on draws and side reports. Only a supported copy takes the final experimental support. Experimental copies keep their own reasons. The warning leaves copy statuses, numbers and contrast components unchanged. Check safety propagation independently.
4. Declaration tests must fail on dropped or duplicated cells, wrong denominators, a swallowed fit failure, all-labelled and no-label mutations, wrong truth or SE scale, a point moved only by the warning, and a summary that substitutes RMS for median. Recompute verdicts from committed rows. Tier new tests and document any changes to shared tests without relaxing thresholds.

## 5. Validation

### First decision on the frozen panel

Use [frozen acceptance, rev 6](frozen-acceptance.md) with the third disposition above and without the proposed count screen. First submit the pushed candidate for the outside diagnostic probe. Before inspecting S acceptance, require the ordinary 1,000 and 2,000 and three explicit canonical cells to preserve availability, paired coverage and SE ratios against the current default. Under separate effective clearance only, reproduce the 400 archived keys at each of S and S4000. Run all four full fits on identical inputs and folds at each key. O and L here denote the original default and loose controls at `e8935ffeb594`. C and P denote the new automatic and explicit loose policies on the reviewed solver. A loose numeric fit can change both the treatment and reduced bounds. Do not presume inactivity or substitute a retarget. Reproduce O and the adverse witnesses first.

Check each accepted and final region-by-arm mass ratio against [1/3,3] for C and P, and the final inverse-weight reconstruction errors against L. Independently audit production safety, rejected trials, tolerances and all stopping decisions. Apply the exact specified common masks based on outer tolerance and final convergence, including the original solved subsets. Require every minimum group size and all paired coverage, mean, median and RMS scale comparisons of C to L, C to P and P to L, with their 99% paired intervals, gross-error vetoes and tail reductions. No deleted fits, pooled sizes, relaxed thresholds or substitutions. Withholding is required when unsafe and cannot earn a pass by removing an interval. A miss, missing required endpoint or unexplained adverse trace stops work for diagnosis and independent review. Passing is a regression result only. It grants no launch permission or population claim.

### Independent study after clearance

For a rule that reaches confirmation, register `drtmle-sparse-support` in `tests/studies/evidence/registry.py:121–154,827–829` with runner `tests/studies/drtmle_sparse_support.py` and companion `_properties.py`, named cells in `evidence/descriptions.py`, design tests and an independently checked per-draw audit artifact. Follow `evidence/performance.py:150–200` and `registry.py:35–59`. Use Python property evidence with empty external equivalence for the safety and support rules. R `drtmle` 1.1.2 is a related comparator for the underlying procedure. Prior comparisons do not validate the changed estimator or the new rules. Label any informative new comparisons pending until run, with no parity claim in advance. Keep X313's historical `sparse-arm-support` record intact.

### Laws and sizes

Measure EY1 and ATE. The main S, SW, D and W settings use n = 8,000 on independent streams, unit weights and no id. Fit the public estimator, univariate, shipped foldwise cross-fitting, default guards unless specified, with reproducible fold seeds. Use the applicable automatic policy in §1 for S, SW, D, W, Dprimary, Dnegative and DA. Study law L (distinct from frozen comparator L) uses the fixed (.01, .99) pair of `drtmle_one_wrong.py:67,447`. Test the effective numerical limits, including L's numeric handling in the independent calibration audit. Also fit S at n = 4,000, 8,000 and 16,000 with fixed numeric bounds (.0001, .9999) paired with automatic bounds at each rung. Change no learner or fold seed within a pair. Record the actual numerical bounds and contract witnesses for every fit. The former automatic treatment floor moves from above the rare truth to below it. Report that hypothetical contact separately from the policies actually used. Verify inactivity instead of assuming it. No convergence claim.

- **S**, the actual F18 witness. Use `tests/studies/sparse_arm_support.py:522–524,644–646` and `sparse_arm_support_laws.py:80–126,129–149,231–265`, `modifier="drtmle"`, C1. Randomly assign 120 of 400 groups of 20 to $v=1$. The other 280 have $v=0$. Generate independent standard-normal $W_0,\ldots,W_5$, $A$ with probabilities .9 and .0065 respectively, and Bernoulli outcome with logit $-.4+.7A+.8W_0-.5W_1+.4AW_3$. Use the original pairwise interaction logistic outcome and fitted logistic treatment on $W,v$, least-squares signed reductions and the inherited reduced treatment learner. Reintegrate truths by 120-node Gaussian quadrature and check against higher order. At the three sizes use 60/200, 120/400 and 240/800 high groups. Expected low treated counts are 18.2, 36.4 and 72.8, about 16.4, 32.8 and 65.5 in a 90% training complement and about 14.6, 29.1 and 58.2 in an 80% leave-two-out training sample. Record actual counts at each split. This law has a fixed allocation of group types and no within-group outcome shock.
- **SW**, sparse and wrong propensity. Same allocation and treatment as S. Keep $v$ alone as covariate and generate Bernoulli $Y$ with mean .2 at 0 and .8 at 1 in both arms (EY1 .38, ATE 0). Fit the outcome by empirical means in $(A,v)$ cells. Fit treatment rates by $v$ and return $.9\hat p+.05$ to preserve ordering but overstate the rare probability. Use `guard=("g",)` so the mechanism tilt cannot undo the misspecification. For both SW and W below, reduced treatment and signed residual regressions use training means in the two bins of the outcome index split at .5. Read the bins afresh at each fit. Use the training marginal on empty training cells and record every fallback and index crossing. H1 holds at the limiting indices in both arms. Do not impose oracle bins on the fitted values.
- **D** and **W**, overlap controls. Use iid $v\sim{\rm Bernoulli}(.3)$, probabilities $(.25,.75)$ and the same outcome as SW. Expected $(v,A)$ counts in order $(0,0),(0,1),(1,0),(1,1)$ are 4,200, 1,400, 600 and 1,800, minimum expected counts 540 at 90% and 480 at 80%. D fits both tables correctly by cell means with both guards, same two outcome bins and a two-bin treatment index at .5 for the reduced outcome. W fits as SW but with treatment prediction $\operatorname{clip}(.5+1.4(\hat p-.5),.05,.95)$, limits .15 and .85. Both are H1-compatible. D has an additional independent primary stream, R = 1,200 at n = 8,000, ordinary primary gates. The adaptive diagnostic DA uses D with depth-two classification trees on $(A,v)$ and on $v$, minimum leaf 20, R = 3,200, report nuisance errors, labels and intervals. No adaptive rate or learner claim.
- **L**, an estimated-index non-H1 control. Replicate `tests/studies/drtmle_one_wrong.py:7–30,398–428,431–473` setting `q_slow_g_wrong` on fresh draws, n = 4,000 and R = 3,200. Two iid normal covariates, treatment logit $.6W_1+.3W_2$, outcome logit $-.2+.5A-W_1+2W_2$, treatment regression omitting $W_1$, fitted outcome logit perturbed by $3n^{-1/3}(2W_1+W_2)/\sqrt5$. Keep its in-sample cubic reductions. Check the ATE bias direction on **all** draws. A warning does not repair this remainder.

### Decision, controls and power

Use separate nonzero named streams for standing audit, development, pilot, registration, each law/rung, controls, folds and bootstrap. Use `replicate_seed` and `stream_seed` (`evidence/seeds.py:26–58`), fixed-length keys and a collision test against earlier streams, including the reused 800, pilots and independent reviews. Commit settings before draws. Only deliberate pairs share samples. Record every attempt, failure, score, exit, warning, safety decision, contact and final convergence. Preserve individual, overlapping and superseding reasons. Reject missing keys, duplicates and silent exclusions. An undefined required all-draw reading stops work for explicit review of availability and the estimand. Never impute a withheld interval or silently change to returned fits.

Apply [boundary design, rev 3](boundary-design.md) in full. Include prospective loss of mandatory reports in joint feasibility, even with zero pilot losses. A forecast conditional on availability is insufficient. On identical fits reconstruct historical counts, historical plus the calibrated minimum, B, F, E, each vector alone and the .07 comparator. Keep the estimator, safety actions and leverage fixed. Run paired full fits bypassing only the additional warning on the first 20 draws per setting when testing it. Exact numerical identity and agreement with the independent rule gate every setting.

- Report all, sparse and clear groups under each rule, with numbers and fractions, signed bias/SD, exact 99% binomial coverage intervals, mean, RMS and **median** SE over within-group empirical SD, SE quantiles and widths. Give the original-scale quantities and the matched inference-scale measures (including logit if used). Use 10,000 paired bootstrap resamples of complete draws for 99% ratio intervals, reselect each subset and recompute its median and SD. Never divide a subset median by the all-draw SD. Missing or degenerate subsets are unresolved. Clear means an eligible shown interval with no sparse or superseding qualification. Measure clear yield over attempts. Neither contact nor safety earns sparse detection. Publish actual support classifications separately. No sparse selection confers validated status.
- **Development.** Use the 400-draw-per-specification standing audit separately. Use 6,400 fresh attempts per broad and compact table setting, ordinary automatic normal M at n = 2,000 and canonical foldwise at 1,500. Retain 3,200 each on D and W and the other designated settings. Require at least 3,000 eligible draws per specified group per target in development, sizing and registration. Gate M under both historical and proposed counts on the same solver. Test yield and calibration on all required groups. Reassess the D EY1 [extension result](extension-results.md) on the new solver. The prior 6,400 draws gave mean and median ratios .9745 and .9744, both with 99% upper limits below one.
- **Selection.** F uses $c<C$, E uses $T^2>1/C$. Both add to B. Save eligible broad low/high pairs by the specified geometry and switches before reading errors. Per target require the same material shortfall on all low draws and the low switch group. Freeze the first common endpoint with 99% upper limit strictly below .93 for median SE/SD, .93 for mean SE/SD or .92 for coverage, in that order. Require high-group calibration, clear yield and the ordinary-law checks. Follow the fixed tie breaks and smallest qualifying tested cutoff within each family. Prefer F unless E earns its compact rescue, gain, calibration and separation evidence. Report discordance against the adjacent policy and historical-clear losses under B. No error crossing or local incremental benefit is identified.
- **Stress laws.** S and SW, including the S ladder, both policies and loose grid, cannot choose or reject a cutoff. Keep their readings descriptive. In the independent registered study include fresh paired S draws at each rung and SW, 3,200 attempts per setting. Report actual concentration, availability, errors and support, including clear and flagged subsets. No stress detection quota or conditional count gate. A credible safety signal on any law pauses the whole proposal for diagnosis. W and the exact laws test the wrong-propensity correction.
- **No qualifying policy.** Keep historical counts with the repaired targeting and safety policy. Never default to B or .07. Report a fully resolved negative grid as no demonstrated material shortfall above 20 on the tested settings. Investigate thin, missing, degenerate or threshold-straddling readings. A demonstrated deficit without a qualifying rule, even on one target, requires reviewed redesign here. No searched result excludes harm or closes F44(f). Before advancing a solver-only release, return for independent review of its own registered evidence plan.
- **Confirmation.** On fresh draws replicate every frozen leg, including both low shortfalls, switches, inactivity, low detection and high yield, conditional broad low clear calibration and the compact rescue checks if applicable. Require exact 99% clear-yield lower limits of .99 on D and W and .70 on canonical foldwise 1,500 and M under each required count policy. On all and clear separately require 99% coverage intervals inside [.92,.98] and both inference-scale mean and median SE/SD 99% intervals inside [.93,1.07] for these settings. The primary stream retains the .25 SD bias, .90 coverage and [.8,1.2] sanity rules. Fail if an all-labelled or never-labelled mutation clears the full suite. Never choose another rule, law or endpoint from pilot or registered results.
- Add a separate D negative stream, R = 1,200. Keep the original fit intact. In a separate control calculation multiply the entire two-arm covariance matrix by $a^2$ for $a=.70$, including the off-diagonal. Use the original leverage convention for each report, applying each multiplier once, and retain the points, df, margins and reference choices. Recompute the difference variance as $V_{11}+V_{00}-2V_{10}$ on that scale. Rebuild EY1's range-logit limits and both component range-logit limits for the correlated MOVER ATE, using the implied correlation from the three scaled variances (`inference/influence.py:2459–2480,2532–2585,2793–2820`). Preserve the ordinary fallback if MOVER is inapplicable. In design tests require $a=1$ to reproduce the reported endpoints and $a=.70$ to preserve nonzero correlation, scale both SEs by .70 and narrow both intervals on a nondegenerate interior witness. Require the mean and median ratio upper ends below .93 and coverage upper end below .92 on both targets. Also compute W's main-only error as a paired diagnostic. At its population limits its coefficients become $2/p-1/\bar g$. The treated-mean and ATE SD ratios against the correct curve are about .591 and .629 using $\operatorname{var}(q_0)=.0756$ and outcome noise .16. This separates the double repair from sparsity. L's 99% standardized ATE bias upper end must lie below −.25. It is a negative control, with no requirement to diagnose it from a sparse count.

**Power and placement.** Freeze a new inventory before forecasting. Reuse the [sizing methods](sizing.md) only as specified in [boundary design](boundary-design.md). For statistics conditional on availability the minima are 9,600 independent sizing attempts per new or changed gated setting and 16,000 for compact rescue. They cannot establish overall feasibility. Before declaring any sizing pilot require reviewed availability precision, whole-study feasibility and cost under boundary design rev 3. Stop for redesign if these cannot be met. Search common R in steps of 400 through 20,000 as specified there. Include the random-denominator minima jointly with their rate gates, measured dispersions, control power, tail and bootstrap-count risk. Require computed pass probabilities of at least .90 per calibration cell, .95 for the calibration family and .90 for all gates together under every binding prediction. The historical forecasts cannot size this design. Missing power, precision or budget estimates block declaration.

Use GCP exclusively through the current plans launcher for studies, smoke, evidence regeneration and expensive tests. Before each phase publish the CPU-hour budget and total expected cost through certification, based on measured throughput by law, resampling and checked setup and transfer time. Include the required reservation margin. Enforce the shared three-VM and USD 50 monthly limits. Check held rows, capacity, billing, reservations and preview each wave. Separate run-only agents receive pinned assignments, exact commands, empty output directories, logs outside output, one thread per BLAS worker, active foreground polling every few minutes throughout the run, verified checkpoint and partial-result pushes and restart instructions. No local fallback.

All positive gates and negative controls must pass before claiming success. A missed warning, indiscriminate labelling, unpowered check, broken warning identity or a material clear-group deficit is a defect suspect. Investigate in X314. A calibration red can be finite-sample only after diagnosis finds no defect, its 99% SE-ratio interval contains one and its coverage upper endpoint reaches .95. Record any such retained red in reporting with a named roadmap owner and independent review. No conservative exception is assumed. Preserve raw failures, never ease a gate, and rerun only for a documented fix or invalidation under a fresh reviewed declaration. Do not call the sparse SE calibrated if only the label succeeds.

### Existing evidence

Include each §3 appendix’s registrations and indirect callers in the impact inventory. Extend paired checks through the first rejected step, including cases where only an intermediate failure or eligibility changes. Use the [targeting reassessment](targeting-evidence.md) for the actual change, including new safety withholding, altered initial arrays, carries, fits and outcomes. Distinguish [objective](solver-scope.md), [root](root-remedy.md#evidence-affected), targeting and any warning effects. Reconcile the entire registry and each gated reader on the implementation base and final diff. Check the X8 reopening clause (`docs/roadmap.md:625`) against any variance change. Verify eligibility, refits, pairing, inference, refusals and gate margins even when points agree. Affected evidence requires a documented [rerun decision](../../guide/studies.md#when-a-study-reruns) taking all layers together. Regenerate invalidated or targeted evidence here. Keep standing records with their manifest and **Recorded before** notes.

The following [audit](evidence-audit.md) and [crosswalk](standing-crosswalk.md) concern only the incremental count screen. Never carry their classifications over to the solver, targeting or safety changes.

- **Provisional stands for the warning** for the eligible ordinary estimated arm fits of `canonical-drtmle`, `canonical-multi-arm-drtmle`, `canonical-stratified-drtmle`, `drtmle-foldwise`, `drtmle-foldwise-n1500`, `multi-arm-drtmle-foldwise`, `stratified-drtmle-foldwise` and `drtmle-one-wrong`. Same judgement for affected fits of `refuter-calibration-point`, `small-sample-wald` and `default-simultaneous-bands` including held-out reads. No point, curve, reference, interval or numerical band changes, only qualification. Check each adapter for selection on status, availability, refit refusal or claimed supported yield. If it changes a gated statistic enough to put a pass in doubt, classify as invalidated and regenerate that affected study here. Where a label removes a claim, remove the claim. Record every affected standing slug in `tests/canonical/recorded-before.md` with its manifest and a corresponding **Recorded before** note.
- **Unaffected by the warning** for known-treatment-mechanism, MAR, multi-arm MAR, composite missing and composite-target DR studies, projection-methods, clustered and few-cluster fits, survival, other engines, and the old `sparse-arm-support` historical report of a different variance. Leave its old exception and `not_shipped` evidence as recorded. Reconcile the full registry and any new slugs on the actual implementation base in the PR.

## 6. Plots and assessment

Keep the existing result classes, fitted methods, estimators, options, engines, target families, estimands and support keys. Use `drtmle_targeting_unsafe` for DR and `targeting_unsafe` for the other affected routes. Keep the route and original cause on the structured rejection and mark dependent inference on surviving fits. Never construct a point to hold a status. No new `KINDS`, result matrix entry or exemption. Keep public plot, validation, refutation and sensitivity capability decisions for eligible fits. Exercise `test_sweep_coverage.py`, the DR cases of `test_plotting_result_matrix.py`, summaries, frames, save/load, correction and score diagnostics, truncation and simulated-confounding replay, and operations refusing sparse or unavailable inference. Pin existing refusal texts on unchanged cases.

For every reader that uses an interval, covariance or inferential status, test a safe contact-only case, an unsafe case and mixed reasons. Preserve point-only operations for unaffected outputs. Never publish the diagnostic state after rollback as an estimate. Keep withheld values out of plots, reports, refits and derived results, including ratios, bands, bootstrap, repeats, nested row records and evaluation outputs. Require specific reasons and no promotion of withheld results. Verify numerical replay where allowed and test a changed bound explicitly. No positive learner certification.

## 7. Documentation

In `docs/user-guide/inference.md:307–328` distinguish automatic treatment targeting from explicit constraints and the separate reduced probability limits. Explain intentional fluctuation of a declaration, contact as a diagnostic, unresolved scores, displacement and when estimates and inference are withheld. State that the solver and treatment changes can move estimates and intervals, with paired evidence. Explain why DR-TMLE uses its fitted treatment mechanism throughout its curve and why `calibrate_propensity` affects ordinary TMLE only. Explain the actual counts shipped, how a few rows can dominate, and why a clear check cannot rule out bias from a wrong propensity, as L illustrates. Describe a new warning only if confirmed. Attribute no numerical change to it.

Update `docs/technical-reference/inference.md:376–412,773–799,946,992`, `dr-tmle/{index,theorem,targeting,supported-estimands}.md` under that directory, the known-treatment and automatic bound contracts, `adaptive-iptw.md` for shared solver behavior, estimator docstrings, status and summary wording. Document the distinct denominators and score checks, rollback, failure propagation, remainder conditions and limits of claims. Retain historical failures and distinguish frozen regression, development and independent evidence. Show availability, contact, safety and sparse rates, clear yields, coverage and both SE ratios together. Document ordinary support losses and false positives. State that users choose and validate nuisance fits and link the library validation tools.

Add method evidence and generated index, validation grid and links. Run `tests.docs_impact`, update `tests/docs_map.py` and review further impacted pages. Remove only delivered F44(f) work and its acceptance clause in `docs/roadmap.md` after independent registered sparse and wrong-propensity evidence passes and confirms correction or appropriate qualification. An exploratory negative result cannot deliver the row. Preserve other F44 parts and explicit limitations.

## 8. Order and dependencies

1. Merge this plans revision and obtain independent review of the combined choice, frozen protocol, evidence scope and selection criteria. Resolve blockers and majors. Read the row on plans main at each step and immediately before any launch, results PR or merge. No launch or library merge under the present [hold](row.md). Only the independent reviewer may clear it. Never dispatch the three supplied traces or old forecast.
2. Preserve the separate objective and recovery commits. Review the rev 16 changes and unresolved cases under hold. Pin the pushed commit for the outside repeat under hold. Require the movement decision to be reviewed before implementation and its output checks before acceptance. On loss, stop for diagnosis. Build the independent reader separately. Complete applicable §4 checks, implementation and design reviews and the initial evidence reassessment. Obtain effective reviewer clearance for the exact frozen run and review the mechanical brief before dispatch. A remaining launcher hold blocks dispatch. Restricted clearance applies only to the named fixed keys.
3. Require passage of the fresh gate and [frozen comparison](frozen-acceptance.md), reviewed interpretation, renewed evidence assessment and full independent clearance before any standing audit, development, pilot or registration. Freeze solver, policy and safety precedence. Review each design before its separate run. Complete the audit and development, select once, then use independent sizing and confirmation. Review implementation and numerical identity of any warning on the identical repaired estimator. Retain all results if a phase fails.
4. Resolve the [shared-file dependencies](coordination.md), including earlier X317, X325 and X326 changes and X329 first under #2655. Coordinate X315 calibration and preserve X313 evidence. Reconcile the full diff with current main and affected registrations. Complete required regenerations, targeted checks, reviews, documentation impact, lint, types and docs build. Open the library PR only with committed passing Python evidence and when ready to merge. Record “waiting for independent review” with the final commit. Require clean outside change review in the row folder, no hold and green CI before merging. Notify the coordinator and close delivered work through plans.

## 9. Decisions awaiting evidence

- Does the row-limited solve on both complete policies with the specified safeguards pass the frozen tests? Test it exactly as specified. On failure preserve every key, diagnose here and seek independent review before changing the method. Keep unsafe inference withheld.
- Does a higher floor predict a demonstrated shortfall on the corrected estimator? Retain historical counts unless the development and confirmation criteria both pass. Prefer the simplest qualifying rule under the fixed comparison. Do not substitute a calibrated variance.
