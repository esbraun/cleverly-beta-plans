# X316 evidence from nuisance companions and controls
Rev 4, 2026-12-24

Part of [the plan](plan.md) §§3–5 for **all waves**. Apply with the
[Wave A designs](wave-a-nuisances.md), [sizing](sizing-revision.md) and
[G51 holds](g51-revision.md). Library references use branch 4332c5dfc772
and release baseline 2239d9229ed. Confirm joins and obligations on the
actual declaration commit. This is a design, with no authorization to run.

## Freeze the role before the pilot

Tag every evidence ID in the independent disposition manifest with its role,
required dependencies and target group. Keep the raw verdict in a separate
field. The role belongs to the study design and never follows from a learner
class, setting, observed error or verdict.

* **Required estimator evidence.** Gate the fitted correctly specified arm
  and every separately required owner configuration, including robustness
  claims. In A independently gate three further saturated hazard fits, on
  S3 and both weighted walks. Keep their full verdicts even if redundant for
  width. A diagnostic cannot supply or select their evidence. Retain owner adaptive/default obligations where already declared.
  G68 JS remains required even if a fitted recursion or KS passes. Check that
  the fitted baseline addresses the same key. An incompatible baseline leaves
  the design unresolved. Retain the point-only scope of G50/G65.
* **Additional adaptive evidence.** Run all planned companions, including the
  eight Wave A adaptive fits, with distinct learner streams at the same locked
  counts as their baselines. Pair A within each configuration on the same
  fresh data throughout pilots and certification, keeping stages disjoint.
  Score every applicable primary, bias, calibration,
  efficiency and control instrument unchanged at every size and variant. The
  additional performance positives are diagnostic. Publish them even on
  failure. They neither earn a level nor independently veto one. Never apply
  this distinction retrospectively to owner studies.
* **Required checks.** Keep every declared control, failure budget, design
  integrity, target/key, status and mandatory width check in force. A control
  failure remains a hold even alongside a learner miss. Preserve the width
  audit for every arm. Prove required eligibility independently of additional
  diagnostic evidence, with no indispensable design from a companion and no
  credit from a red fit. Show the full intersection with companion positives
  alongside the required intersections in sizing. Only the separate descriptive
  stress below sits outside both. No cost saving from omitting diagnostics.

Map all results through §3, including failures, shared controls and equivalent
prefixes. Distinguish a diagnostic red, a required finite-sample reporting row
and a held group in the registry checks and published tables. Name the failed
ID, finding, owner and disposition for each red. Preserve the G15, G17,
G34 and G68 adverse records and all existing theory and width holds.

## How to investigate an adaptive miss

Before pilots specify the independent truth measure, held-out evaluation,
fold aggregation, remainder identity or upper bound and fixed scale for each
target. Use the Wave A exact prefix measures and actual bounds. Elsewhere
derive the corresponding score expansion for the owner's estimator in its
design review. Include all terms, weights, horizons, simulation error where
applicable, and any unmatched first-order term. Use independent clusters as
units for cluster designs. Never infer an expansion for a stack, a selected
estimator or an estimated index from a two-factor example.

For example on a telescoping risk path, let M_t be the **unnormalized**
surviving plan measure through entry to t, including normalized baseline
tilt. For a conditional risk error e_t and relative mechanism error
f_t = 1 − d_t / bounded(dhat_t), record per fit

    B = sum_t ||e_t||_(2,M_t) ||f_t||_(2,M_t)
    D = sum_t integral e_t f_t dM_t.

Use the actual continuation multiplier on a hazard error. Aggregate fold
integrals by validation fractions. Include the measure mass when converting
normalized products. Cauchy–Schwarz gives |D| ≤ B for these terms. Separate
raw error, clipping, targeting changes, reduction scores and stopping residual.
Initial predictions alone give a proxy, never a bound on the final estimator.
Report both signed and absolute components, scaled also by sqrt(n), by arm
and rung. Keep the independent replicate vector as the uncertainty unit.

Use a predeclared **diagnostic scale**. Divide B by the fixed law sampling
SD at this n (or the disjoint pilot scale frozen for controls). Compare its
replicate mean and two-sided 99% Student interval to the applicable standardized
bias margin, .25 or the tighter owner margin. Upper end below the margin
means small on that scale, lower end above means large, otherwise indeterminate.
Give the same summaries for signed D and its difference from the baseline
mean, using independent-stream uncertainty unless draws really are paired.
Retain loss counts and bound missing contributions where possible. Missing
terms, an unbounded loss contribution or an unverified expansion preclude a
finding of small total remainder. These comparisons describe what size of
bias the products could explain. A large bound alone explains no failure,
and no finite n establishes an asymptotic rate.

| Observation | Action before disposition |
| --- | --- |
| Required positive red, whatever the companion | Apply §5.5 unchanged, including its exact finite-sample conditions. No rescue by another arm. |
| Required green, companion red with small products or unclear cause | Hold for suspected estimator or study defect. Check implementation, truths, training masks, empirical scores, SE construction, tails and failures. Resolve the discrepancy before licensing. |
| Required green, companion red with evidence of learner error | Require independent diagnosis below. If confirmed, publish the red and license only on the required evidence subject to every other hold. Otherwise retain the unresolved hold. |

On fresh, reviewed diagnostic seeds pair the two fits on identical draws,
folds and targets. Isolate the implicated fitted role with matched swaps
where the key allows. Compare the observed signed change with independently
computed drift and residual score changes. For dispersion or coverage inspect
paired influence variance, tails, SE and endpoint discordances as well.
Require a reproducible mechanism explaining the direction and magnitude
within uncertainty, restoration under the correctly specified fit, and
independent exclusion of code, design and inference defects. A small product
cannot rule out a variance problem. An unexplained red stays open. Confirm
undercoverage on ≥3,000 disjoint draws before narration. No diagnostic draw
enters certification. Record review, owner, fitted learners, measured errors
and limitations in the study and limits. No learner field, numerical error
cutoff or exception enters support. Users select and validate their learners.

## Controls near the margins

For each bias source add **+.5 sampling SD** to the estimate alone. Require
the signed 99% lower standardized bound strictly above the applicable margin.
For each interval add **+1 sampling SD** to both released endpoints only.
Keep the estimate, truth, SE and width and recompute covered and rejected.
Require the exact 99% coverage upper endpoint strictly below .92. Use the
target's independent law SD at that size, or a frozen disjoint pilot scale
when unavailable. Keep the .70 SE and independent one-SD noise controls,
owner-specific checks, all margins, failure accounting and paired IDs.

At R=1,600 with normal errors and fixed scale, the excess after the .25
margin and 99% half-width is roughly (.5−.25)√1600−2.58 = 7.42 mean MC
standard errors. A shifted nominal normal interval covers with probability
Φ(.96)−Φ(−2.96) ≈ .830. These are checks of direction only. Evaluate the
actual Student rule with random empirical SD, exact strict integer cutoff,
t endpoints, losses and correlation in the wave design test. Include control
misses in the assigned budgets. Resolve insufficient power before declaration.

Implementation work under tests/studies includes curve_levels_properties.py
around line 326 and curve_levels_displaced.py around line 77, plus all
replay, artifact and design expectations. Independently reconstruct both
shifts. Reject old multipliers, altered truth, widths, signs, unpaired rows
and incorrect loss joins. Test both sides of each strict cutoff, including
equality and nominal unmutated fixtures. Keep the displacement family local.
No shared threshold, dispatch or allow-list change is needed for the shifts.
In the shared measured-target inventory test pin exact roles and dependency
sets. Mutate a required red to diagnostic, omit a red companion, substitute
KS for JS, orphan a control, grant width solely from diagnostics and leave
an obsolete exemption. Each must fail. Check a reviewed diagnostic-only red
can coexist with a licensed required group without turning green. Review and
list any shared test edits in the implementation PR. Keep old RED pins intact.

## One non-H1 paired diagnostic, G51 only

All G51 stops apply first, including separate review of the estimated-index
stress. This grants no permission to fit a held path. Use one intermediate
size n=4,000 and 3,200 independent pairs, provisionally 300 core-hours plus
pilot and diagnosis. One powered size answers detectability. No rate or
cross-size trend is claimed. Keep the separate required G51 ladder intact.

Use observational L-S (tests/studies/survival_dr_tmle_law.py:1–32,56–98).
Match samples, ten folds, wrong intercept-only hazard per visit and arm,
and guarded algorithm. Estimate retention and the treatment logit on W1,W2,
adding δZ to its fitted logit before bounds, δ=n^(−.3), Z=W1−2W2.
Declare all true **observational** factors in the matched reference. Preserve
each fit's actual correction route. Use a1 event risk at visit 1 as the
sole directional read. Report other coordinates, bias/SD, coverage and
warnings descriptively. Verify that the actual visit-one fit uses the
intended horizon and score before applying the following calculation.

Write X=.6W1+.3W2, p=expit(X), h=expit(−1.4−Z). X and Z are independent
normals with variances .45 and 5. At the constant limit m=E h, the raw
ordinary risk remainder against the known path is

    E[(m−h)(1−p/expit(X+δZ))]
      = E[(m−h)(1−p)(1−exp(−δZ))].
    Its derivative at zero is c = .5 E[(m−h)Z] = 2.5 E[h(1−h)] > 0.

The last equality follows by Gaussian integration by parts. The variation
along the treatment level set survives subtraction of the conditional mean
since E[Z | X]=0. Before declaration compute c, δc and the finite difference
by normal quadrature, doubling nodes and checking against independent
integration. Recompute with actual factor bounds and cumulative floor,
splitting at their crossings. Separately evaluate changes in the auxiliary
and targeting equations (src/cleverly/longitudinal/drift.py:403–448,
523–605,775–813,877–892). At the unperturbed constant hazard the conditional
event residual given X in the treated arm is zero. A treatment residual
reduced on a constant hazard index has zero first derivative in this
direction by independence. Verify these cancellations and any change from
fitting, clipping or joint targeting on the actual path. The raw derivative
alone does not predict the guarded estimator. Require a reviewed nonvanishing
witness and signed alternative before spending on paired certification.

Let Y be perturbed minus known fitted risk on a pair. Freeze a positive
design alternative Δ = δc/2, allowing half the linear signal for attenuation.
Justify this retained signal and a conservative paired SD v from the bounded
score analysis and a disjoint reviewed pilot, including uncertainty. Publish
sensitivity to smaller signals and larger variance. With R pairs declare a
positive displacement seen when mean(Y) > √99 v/√R. Given SD ≤ v, Cantelli
bounds false detection at a nonpositive mean by .01 and gives power at
least .90 at Δ if √R Δ/v ≥ √99 + 3. Require this calculation at R=3,200
in the pre-run design test. Report power conditional on the variance model
and verify predictive power with paired pilot uncertainty and failure paths.
Use −1 for a missing pair in the lower read and +1 in the upper sensitivity,
including this convention in Δ and v checks. If signal, variance or power
is unsupported, stop for redesign before declaration.

Publish the paired estimate, uncertainty, signal fraction and raw versus
bounded score decomposition. Attribute a seen displacement to this term
only if matched score calculations separate it from clipping, other fitting
effects and solver residuals. Otherwise report displacement with attribution
unresolved. Below threshold report no detection, never evidence of absence.
No required rejection, interval license, workaround for a hold or rerun
based on this outcome.
