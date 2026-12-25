_Independent challenge of the plan, 2026-12-25 (UTC). Row X337, plan rev 5 at b87c480c. The text below is unedited._

**Verdict — Rev 5 needs revision before implementation.** The proposed floor substantially improves the original examples, but it does not establish the claimed protection against bias, and several proposed gates can pass while the defect remains.

**Findings — 7 blockers, 6 major, 1 minor.**

## Blockers

### B1. The contrast argument fails even with exact outcome regressions and solved scores

**Plan §§2.3, 4, 5.1.**

Take 20,000 observations with equally frequent binary \(W\), \(Y=W\) in both arms, true propensity .1 at \(W=0\) and .9 at \(W=1\), fitted propensity .5, and the true initial outcome regression. Use the exact cell frequencies.

The proposed lower and upper margins are both

\[
r=\frac{\sqrt{1000}}{10000\log(1000)}
  =0.000457787.
\]

At the solved arm scores, the targeted predictions are

| \(W\) | \(Q_1^*\) | \(Q_0^*\) |
|---|---:|---:|
| 0 | \(9r\) | \(r\) |
| 1 | \(1-r\) | \(1-9r\) |

Both observed-arm residual sums vanish. The clipping after each step permits exactly these solutions.

The estimated ATE is \(8r=0.0036623\), against truth zero. Its usual empirical influence-curve SE is approximately \(6r/\sqrt{20000}=0.00001942\). **The error is about 189 reported SEs.** Each arm's error is only about half an arm SE.

This directly contradicts the claim that small arm errors in reported SE units imply small contrast errors. Adding sufficiently small outcome noise preserves the problem without requiring exactly deterministic outcomes.

The relevant implementation is `fluctuation/iterative.py:722–760,1399–1418`.

**Confidence:** High. This is an algebraic counterexample.

**Smallest fix:** Withdraw the contrast guarantee. Add this exact-law witness and a small-positive-noise version, with a gate on the ATE itself. Require a solution that controls targeting-induced distortion of contrasts, or restrict the support claim where the contrast variance is small.

### B2. The claimed influence-curve and remainder justification is insufficient

**Plan §§2.1–2.3, 3, especially the outcome-adaptive stack.**

The derivative of the final estimate with respect to the floor is not generally bounded by the fraction initially clipped. In B1 the derivative of the ATE with respect to a common symmetric margin is 8. For the individual arm means its absolute value is 4, although a starting clip moves each prediction by at most the change in the margin.

The missing term is the response of the fitted fluctuation coefficient. Even in a smooth scalar problem, if \(S(\epsilon,r)=0\),

\[
\frac{d\psi}{dr}
=\partial_r\psi-
\partial_\epsilon\psi
(\partial_\epsilon S)^{-1}\partial_r S.
\]

The inverse score derivative can be large. Binding clips introduce additional nonsmoothness. Estimated groups, changing minima, recursively constructed pseudo-outcomes and outcome-adaptive regressions require separate treatment.

The monotone-class argument is useful for an isolated scalar clipping operation. It does not establish asymptotic linearity of the complete procedure. The absence of a particular reduced regression also establishes nothing about the usual second-order remainder.

This matters especially at `estimators/_oat_stack.py:351–357,464–474`, where clipping derivatives explicitly enter the estimating-equation Jacobian.

**Confidence:** High.

**Smallest fix:** State a conditional theorem with fixed or suitably controlled groups, independent sampling units, positivity, score conditioning, nondegenerate target variance, nuisance convergence and a uniform bound on the effect of clipping through the fitted update. Derive the remaining empirical-process and remainder terms. Either justify dropping the estimated-floor term in the stack under those conditions or include it. Keep unsupported compositions experimental.

### B3. Widening the declared range can still change an estimate by far more than .01 SE

**Plan §§2.2, 4, 9.**

Use the B1 design with 2,000 rows, and continuous-scale \(Y=10W\). Compare declared bounds \([0,20]\) and \([0,40]\). The lower-side uncapped rule in outcome units is approximately .0217 in the low-event arm. The cap therefore binds at .01 and .02 respectively.

For the untreated mean, the solved predictions in outcome units are \(d\) and \(10-9d\), where \(d\) is the lower margin. Consequently,

| Upper bound | Untreated estimate |
|---:|---:|
| 20 | 4.96 |
| 40 | 4.92 |

The difference is approximately **.36 SE**, considerably above the proposed .01 SE test. There are 100 events in the smaller observed group.

Even away from the cap, the logistic fluctuation itself depends on the declared upper endpoint. A different range changes the odds transformation and the way a nonzero update is distributed across rows. `evidence/learn.py` uses `fluctuation="linear"`, so it cannot establish invariance of that transformation.

**Confidence:** High.

**Smallest fix:** Separate equivariance under a simultaneous affine transformation of the outcome and its bounds from stability under changing bounds alone. Require the former. Measure the latter against a same-range, effectively unclipped reference on multiple laws, including cap transitions. Remove the categorical claim in §9 that the range has no effect.

### B4. The hazard ceiling preserves the original defect at the upper endpoint

**Plan §§1, 2.4, 4.**

Consider a single-visit hazard with true event probability .9999, one million subjects and roughly equal treatment arms. There are roughly 50 non-events per arm. The proposed ceiling remains .9995.

For an ordinary non-full arm, the mean hazard cannot reach .9999. The discrepancy is .0004 against a binomial arm SE of approximately .0000141, or **28 SEs**. The arm score cannot be solved within the proposed interval on the exact law.

The argument that few people remain at risk applies to later visits. It does not protect the current visit's cumulative incidence, survival probability, treatment contrast, or interval. With several causes, `longitudinal/hazard.py:992–1043` additionally clips softmax logits, which requires a separate analysis of the no-event probability.

The two reported runaways at a higher ceiling establish a numerical problem worth fixing. They cannot justify retaining a known statistical defect.

**Confidence:** High.

**Smallest fix:** Add high-event, rare-survival laws for one and several visits, including competing risks. Resolve an upper-side rule on the appropriate hazard parameterization and stabilize the walk separately. Until then, explicitly exclude affected upper-bound hazard fits from the claimed fix and supported inference.

### B5. Zero-event groups and bounded nodes do not have a valid common resolver specification

**Plan §§2.2, 3, 4.**

Two distinct inputs expose this problem.

* With one zero-event arm and a common-event arm, skipping the empty arm can leave a strictly positive lower bound. For that arm the ordinary logistic residual score has no finite root within the clip. Testing for division by zero misses the resulting positive estimate and unsolved score.
* At a node with bounds \((.2,.8)\), binary observed outcomes become \(-1/3\) and \(4/3\). The proposed formula assumes outcomes in \([0,1]\). A subgroup mean can be negative, and the effective-event expression can be below one or approach zero through cancellation.

The library explicitly allows such signed quasi-outcomes at `longitudinal/hazard.py:3233–3244`. `longitudinal/sequential.py:4832–4843` checks root feasibility using the solver's weighted mean, which can differ from the proposed resolver's mean.

The current point estimator also already refuses globally constant binary outcomes when fitting a regression (`estimators/tmle.py:8422–8466`). Hazard paths have distinct held-empty and held-full semantics (`longitudinal/hazard.py:2800–2849`).

**Confidence:** High.

**Smallest fix:** Define separate handling for structural constants, sampled zero-event groups, absent groups, signed bounded-node responses and infeasible scores. Preserve existing refusals and holds. Require tests of the actual estimate, score, failure classification and inference availability, including weighted cases, rather than mere successful arithmetic.

### B6. Study F can pass a statistically unusable hazard procedure

**Plan §§2.4, 4, 5.1 F.**

A walk returning its initial predictions in every draw, reporting nonconvergence and never producing a risk above .5 can pass both runaway gates.

This is material given the evidence. `evidence/results.md` reports separable convergence of only 4–5% in one experiment, and 14% convergence for the proposed rule in one rare-first-visit experiment. Stopping before a step limit is also different from solving the score.

The proposed likelihood check only selects among candidate states. A poor solution can have lower loss than a poor initial fit, particularly with trees giving extreme predictions. The loss condition supplies no accuracy guarantee.

There is also a concrete omission at `longitudinal/separable.py:1224–1248`. The primary walk accepts by score norm and initializes `best` from its final state. Restricting the fallbacks alone can leave an uphill primary state as the reported best.

**Confidence:** High.

**Smallest fix:** Apply the loss condition to the primary separable walk, every fallback and the eventual reported state. Gate convergence, final score quality, bias or error, and stability alongside runaway rates. Count exceptions and missing results explicitly. Add a mutation returning the initial state and require that it fail.

### B7. The proposed procedure for retaining registered support can certify the wrong estimator

**Plan §§5.2–5.3, 3 support keys.**

The `stands` argument bounds the alteration of the initial predictions. It does not bound the alteration of the targeted estimate, its SE, a nonlinear contrast, a selected collaborative candidate, or a published coverage verdict. B1 supplies an explicit amplification mechanism.

A second problem is the proposed 300-draw identity test for derivative C-TMLE. If a changed fit occurs with probability .005, the probability of seeing no change in 300 draws is

\[
.995^{300}=.2223.
\]

A cell can therefore retain a support label for an unmeasured setting with substantial probability. Even zero observed differences gives a one-sided 99% upper bound of about 1.52% on the change rate.

The issue extends beyond C10. Existing references independently encode the old margins, including `tests/studies/oat_parametric_quadrature.py:35`, `oat_multi_arm_quadrature.py:37`, `mtp_boundaries_own_curve.py:56,367` and `mtp_pricing_own_curve.py:58–59,363`.

**Confidence:** High.

**Smallest fix:** Retain a verdict without rerunning only where equivalence is established for the relevant procedure and evidence. Otherwise use paired uncertainty bounds for each actual published gate, including selection and interval changes, or rerun. Keep old configured comparisons identified with their measured settings. Do not transfer an affected support row to auto until its evidence meets that standard.

## Major findings

### M1. The event count does not establish the required rate for weighted or clustered inference

**Plan §§2.2–2.3, 2a, 4.**

For equal-weight binary observations, \(E\) is the event count. For general weights the expression is the inverse concentration of weighted event contributions. It does not measure independent event information.

For example, 100 event rows from one perfectly correlated cluster give \(E=100\). They provide one independent event-bearing cluster. One can have thousands of other clusters, so a safeguard based only on the total cluster count need not detect this situation.

There is also a mismatch between frequency and sampling weights. One positive row of weight 100 has \(E=1\). Expanding it into 100 independent positive rows gives \(E=100\). The proposed integer-weight test explicitly allows this discrepancy without specifying which semantics the library promises.

**Confidence:** High.

**Smallest fix:** Specify the sampling-unit and weight assumptions. Derive the rate against the actual variance estimator, including cluster aggregation where appropriate. Add concentrated-event cluster laws, unequal cluster sizes, and separate frequency-weight and sampling-weight tests. Restrict claims if the required independence conditions fail.

### M2. A second numerical floor remains in the targeting transformation

**Plan §§3–4. `utils/bounds.py:82–86`.**

The shared `logit` independently clips arguments to \([10^{-12},1-10^{-12}]\). The iterative solver calls it both when fitting and applying the step (`fluctuation/iterative.py:741,1404,1416`). Lazy arms use it at `fluctuation/node_arms.py:477`.

For a resolved floor below \(10^{-12}\), predictions between the two margins are still changed. For example, a prediction of \(10^{-14}\) becomes \(10^{-12}\) entering the logit, even with a zero step. With a declared span of \(10^{15}\), that numerical floor represents 1,000 outcome units.

At the opposite end, subtracting a sufficiently small computed margin from one can round to exactly one.

**Confidence:** High.

**Smallest fix:** Audit numerical guards independently of statistical clipping. Provide a stable logit for already-interior inputs, specify representable endpoint behavior and test zero-step identity on extreme but finite declared ranges. Include absolute stopping tolerances in the same audit.

### M3. Collaborative selection and replay need more than a stored `Fluctuation` pair

**Plan §§3, 6.**

Point collaborative targeting fits on selected rows, then applies the fitted step to the larger sample (`estimators/ctmle.py:4847–4875`). Deferred candidates are reconstructed through `_Recipe` chains at `:4964–4978,5673`. Those recipes currently retain propensity and epsilon. A pair stored solely on the temporary fluctuation is unavailable during reconstruction.

The longitudinal collaborative selector builds a shared clipped start before replacing the candidate's weights (`longitudinal/collaborative.py:1327–1369`). A selection fold with rare training events and common validation events needs a training-specific margin. Reusing the shared pair can leak validation outcomes or irreversibly overclip the start.

The ordinary longitudinal replay recipes also carry scalar alpha settings (`longitudinal/estimator.py:1831–1852,14783–14822`), and the joint stack converts alpha to `float` at `:10414`.

**Confidence:** High.

**Smallest fix:** Specify ownership for solver records, candidate steps, deferred recipes and replay settings separately. Preserve raw starts until training weights are known. Test eager versus deferred reconstruction, perturb validation outcomes while holding training data fixed, and compare saved-result replays with fresh fits under the same settings.

### M4. Explicit numeric settings no longer necessarily reproduce their old calculation

**Plan §§1, 3, 6.**

The old numeric alpha also controls mechanism offsets in competing-event drift and incremental mediation. See `longitudinal/drift.py:224–237,775–813` and `estimators/_mediation_targeting.py:920`.

Under the proposed text, a user specifying .995 would retain a .005 outcome margin but receive a .0005 mechanism margin. A mechanism probability of .001 is sufficient to distinguish the computations.

Furthermore, `validation/_weight_families.py:403–424` uses the bound in both the explanation and the reported calibration interval. Changing only the explanation leaves the report inconsistent.

**Confidence:** High.

**Smallest fix:** Define whether explicit numeric alpha preserves the whole historical calculation or controls only the outcome. For historical comparisons, preserve every historically coupled bound explicitly. Update both the calibration data and its description, with a nondefault numeric witness.

### M5. The pilots do not measure the complete proposed rule, and the constants were selected using their results

**Plan §§2.4–2a, 5.1. `evidence/results.md` and scripts.**

Several distinctions affect the evidence claim.

* `gain.py` obtains the floor from `stab.py:ev`, which pools all outcomes. Its principal cost and binary tables consequently do not test the final arm-specific rule.
* `hz7.py` and `hz11.py` pool arms. `early.py` and `seph1.py` include experiments dividing the proposed margin by ten or twenty.
* `h1.py` directly returns zero for an event-free arm. That behavior cannot validate the general skip-and-cap rule independently of the library's held-cell logic.
* `learn.py` uses a linear fluctuation.
* `arms.py` starts seeds at zero each invocation. The three reported 25-, 26- and 26-draw blocks are not reproducibly independent using that script as supplied.
* The .1 multiplier was rejected after observed runaways, the likelihood criterion was changed after observing changed fits, and the 1.25 stability threshold was set after observing ratios up to 1.14.

These are legitimate exploratory design decisions. They provide insufficient independent confirmation of the selected constants. The proposed study can supply that confirmation if its draws and decisions are separated from development.

**Confidence:** High on the code and selection history. Moderate on whether the reported blocks actually overlap, since the execution records are absent.

**Smallest fix:** Document the exact pilot variants and seed ranges. Freeze the resolver, loss slack, step settings and gates before independent validation. Reserve fresh seeds and several fresh laws, including upper-end, low-noise and clustered cases. Treat any subsequent rule change as requiring new confirmation.

### M6. Several study gates have inadequate controls or unspecified acceptance criteria

**Plan §5.1.**

* H explicitly uses a law on which pooling causes little harm. It cannot validate the central group-resolution change.
* I gates only an upper SD ratio. A severely biased or overly shrunken estimator can pass by reducing its variance.
* B and E refer to SE-ratio and coverage gates without specifying their margins, confidence procedures, or treatment of failed fits.
* The observed gamma outcome has unbounded mathematical support. A finite declared upper limit requires an explicitly bounded law and the associated true conditional mean. `gain.py` clips the response while retaining the untruncated mean. `seq.py` draws the gamma response without truncating it.
* Multiplying marginal pass probabilities is not a justified joint-power calculation for correlated arm, horizon and contrast gates.

**Confidence:** High.

**Smallest fix:** Include a discriminating pooled-group mutation in a gated study, accompany I with bias and convergence gates, define B/E numerically, and specify a genuinely bounded DGP with matching truth. Use a joint simulation of gate statistics or a conservative familywise power calculation. Prespecify how all attempted draws enter the denominators.

## Minor finding

### m1. The exact binomial power statement needs qualification

**Plan §5.1, Sizes.**

I independently recomputed the binomial probabilities for 2,100 draws. The stated allowable counts of 10 and 3 are correct for separate one-sided 99% exact upper limits.

At true rates .002 and .00025, the corresponding marginal pass probabilities are approximately .99597 and .99792. Their joint pass probability is at least .99389 by the union bound for one law.

The statement becomes misleading if read as applying to all F laws together. Even independent repetitions of those marginal gates across five laws would give approximately .970 joint power.

**Confidence:** High.

**Smallest fix:** State that the quoted probability is per law, and include every F law in the overall design-power calculation.

## A simpler method worth testing

The most useful simplification is to separate **initialization of boundary predictions** from **constraints on the targeted regression**.

For the ordinary point logistic fluctuation, I would evaluate the following alternative before implementing the full group taxonomy.

1. Preserve genuinely interior initial predictions, including values below .0005.
2. Regularize exact zero and one predictions only where finite offsets are needed. Evaluate a training-based smoothing rule for genuinely degenerate learners.
3. Carry logits through the fluctuation using stable logistic and likelihood computations. Avoid projecting every updated probability back onto a statistical floor.
4. Check the actual final score, root existence, separation and numerical conditioning. Handle structural constants and unsupported inference explicitly.
5. Compare this procedure with the proposed rule on the same independent bias and stability laws.

This removes one important source of artificial residuals and simplifies replay. It does **not** establish that arbitrary boundary smoothing is harmless. The nearest-neighbor pilots give a real reason to test that question. Hazard walks need their own constrained likelihood and convergence analysis.

If retaining the proposed rule, the smallest defensible scope is a conditional improvement for specified nondegenerate targets and sampling designs, with evidence for those claims. I would defer the universal default and support-label migration.

## What I checked and found sound

| Check | Assessment |
|---|---|
| Original fixed-floor defect | **No finding.** The mechanism is real, and the cost examples are consistent with it. |
| Effective-event formula for ordinary binary observations | **No finding.** It reduces to the event count, and the proposed rate decreases appropriately in the simple independent rare-event setting. |
| Affine change of units with correspondingly transformed bounds | **No finding** for the resolver in exact arithmetic. The scaled observations and resolved margins are unchanged. |
| Lower/upper reflection for the ordinary point resolver | **No finding** for nonempty groups in exact arithmetic. The two endpoint calculations exchange roles. |
| Frozen pair within a solve and its carried predictions | **No finding.** This is the appropriate ownership principle. |
| Excluding inverse propensity weights from the descriptive event calculation | **No finding** as a design choice. It avoids making the initial margin mechanically depend on the fitted propensity. |
| Distinction between wrong-propensity bias experiments and coverage experiments | **No finding.** The proposed distinction is statistically appropriate. |
| Explicitly identifying R comparisons with their measured numeric settings | **No finding** in principle. Additional coupled settings and reference implementations need the audit described above. |
| Core route inventory | **No finding** on inclusion of the main iterative, one-step, stacked, lazy-arm, Riesz, EP, mediation, longitudinal, dose-response and hazard targeting families. The principal gaps concern secondary guards, selection, replay, and evidence ownership. |

## What I could not verify

I verified the library revision as `9d282be41fe558104699ae0a09867666f1299aa5`. I read the supplied plan, scope, pilot summaries and relevant scripts, and inspected the local targeting, support, replay and study-reference implementations.

I did not execute the library, tests, simulations or pilots. My numerical checks used algebra and short standard-library arithmetic. The supplied evidence lacks raw draw-level outputs and complete seed provenance, so I could not independently reproduce its reported Monte Carlo results or establish the independence of all pilot blocks.

I could not establish exhaustive equivalence for every registered study, saved-result composition or downstream diagnostic. Some study files were inaccessible in the sandbox. The proposed implementation and prerequisite changes also do not exist in the reviewed revision.

I did not open the excluded reviews or progress file.