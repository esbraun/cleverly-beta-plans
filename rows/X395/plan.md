# X395 plan for the risk ratio of two static arms

Rev 2, 2026-12-30. Changes from rev 1 ([review check](independent-plan-review-check.md))

- Keep S1 and the switch. Move only the harmful side with today's reference. Separate X352's df.
- Recompute feasibility, route examples and joint study sizing. Test the untouched side and gate length.
- Add severity neighbours, curvature and the mostly-off limitation. Explain few non-events in summaries.
- Replace the sparse-checkout inference with a registered replay audit.

Base `fcae02df915bfdb07c1e94d8c87d6d709453331f` of cleverly-tmle.
Code paths start at `src/cleverly/` unless they start with tests or docs.
I means `inference/influence.py`, B means `estimators/base.py`.
[Probes and commands](probes/README.md). All coverage below is at nominal .95.

## 0. Sources read

| locator | use |
| --- | --- |
| [Scope](scope.md) and [original fits](evidence/static_near_one.py), sets a–c | laws and severity criterion |
| [X352 rev 12](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/plan.md) §§1–3, T2, [static sums](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/evidence/static_arms.py), [sparse fits](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/evidence/static_sparse.txt) | shared-policy boundary, planned interval machinery, previous evidence |
| [X334](https://github.com/esbraun/cleverly-beta-plans/blob/8269e88d63/rows/X334/plan.md) §2, groups and reach | variance boundary. Its repair is pending |
| `CLAUDE.md`, `docs/architecture-invariants.md` Theory and comparators, `docs/roadmap.md:227,366` | eligibility, testing, saved results. No X395 entry there at base |
| `inference/delta.py:453,728`, I:1772,1823,2813,2873–2927 | implemented widening, chain rule, curve moments and df |
| `docs/development/testing-strategy.md:311`, `method-benchmarking.md:437` in that directory, plans guide on studies | reruns, independent controls and sizing |

First-order argument only. No higher-order literature review.

## 1. Scope

**S1.** Change pointwise analytic limits and the matching test of a binary point-treatment
risk ratio of two distinct static levels, including a pair in a multi-arm fit, either orientation,
and the same registered target recomputed by a refit. No new user option, refusal, warning,
loss of inference, label change, estimator, standard error or covariance change.
The summaries must identify the interval actually taken. No guarantee of equal tails.

**Today.** Seed 2 of [reproduce.py](probes/reproduce.py) has 2 non-events among 102 treated.
Truth .95/.99 = .959596, estimate .992554, supported T02.binary, [.966482, 1.019329],
p .578643. OutcomeTailWarning concerns the binary outcome assumption (and the fit emits
dependency FutureWarnings). There is no warning for this imbalance. The rule gives
[.953859, 1.019329], p .578643 ([paired routes](probes/checks2.txt)).
The first 1,000 draws give 915 hits, 78 misses in 993 shown supported intervals,
two experimental misses and five withheld. Count every loss as a miss in all-attempt coverage.
The scope script can credit missing endpoints because neither comparison is true.

**Search.** [Laws](probes/laws.py), [search](probes/search.txt), [counts](probes/targets.txt).
With exactly 50 of 4,000 assigned uniformly, risks .99 control and .936 treated, a
training-fold proportion for treatment and logistic outcome regression, five folds give
.91091 among 3,053 shown supported. With 15 folds, 2,661/2,985 = .89146.
A separate 3,200 draws gave 2,706/3,060 = .88431. Pooled .88784, exact 99% interval
[.8770, .8981] conditional on showing supported inference, descriptive after searching.
Assignment by chance at n=8,000 gave .91105 on 2,968 supported.
[Independent neighbours](evidence-review/short.txt), supported only, put the fixed-count
.936 law at .911/.891/.889 for 5/10/15 folds, and .932/.940 risks at .875/.917
with 15 folds. Bernoulli allocation averaging 50 gives .918 (949 supported).
At fixed 50 in 2,000/1,000/500 rows (10/5/5 folds), coverage is .925/.958/.989 as more fits
lose support. The sub-.90 case needs considerable imbalance here. The grid gives no prevalence estimate.

**Boundary.** Leave OR, differences, fractions, arbitrary smooth functions, nonbinary
ratios of means, longitudinal, survival and mediation ratios as decided in X334/X352.
No new term for hidden variance. A stratum that carries almost the whole contrast with
few observations presents a different problem for both scales (§9).

## 2. Theory and exact rule

For arm j let Qj(W) be the conditional mean among observed followers and Gj(W) their
joint chance. With consistency, conditional exchangeability, observation at random and
positivity, pj = E Qj(W) in the target population. For complete data Gj is the arm
chance. For the ordinary point fit the curve is
Dj = 1{observed in j}(Y − Qj)/Gj + Qj − pj.
A change in the conditional mean contributes the residual term by conditioning on W,
and varying the W distribution contributes the second term. Use the existing targeting
equations (empirical residual scores zero up to the fit's stopping tolerance).
With estimates substituted, the drift pj_hat − pj + P Dj_hat equals
E[(1 − Gj/Gj_hat)(Qj_hat − Qj)] by iterated expectation, using the same centering
pj_hat in Dj_hat. This product needs to be little-o in probability of n^(-1/2)
along with the usual empirical-process control or cross-fitting and curve consistency.

Assume both risks strictly positive. For R = p1/p0 the log derivative gives
D = D1/p1 − D0/p0. With relative errors uj the log increment is
u1 − u0 − (u1² − u0²)/2 + O(max |uj|³) locally. Thus the additional remainder
is quadratic. **No linear remainder in one nuisance is introduced.** No regression
on an estimated index. Weighted, missing, intermediate and specialized engines keep
their own identification, curves, variance requirements and restrictions. This
argument changes only the reference for an already valid asymptotically linear fit.

**Decision, made on each final estimate.** Store a private provenance bit (§3), never
the answer to the comparison. A false bit leaves the entire existing procedure alone.
With a true bit require all of the following.

1. The report supplies inference, scale is `ratio`, no transform, positive finite point,
   finite log point, no cluster declaration (including singletons), n_clusters = n,
   no replicate record, no reference_df and no curve_t_reference.
2. Read s = sqrt(variance) on the log scale after all corrections, including leverage and
   repeat combination. Require finite s > 0 and finite acceleration a.
3. Switch exactly when **2 |a| > s**. Equality stays on the existing log interval.
   No reference to alpha, fitted learner, name, true risk or observed treatment count.
   If any condition fails keep the current interval and test in full.

For ordinary centered curves use the carrying rows and center as I:2813–2851 does.
For their terms u, a = sum u³ / [6 (sum u²)^(3/2)]. Keep existing fold centering.
Never count added zeros as independent information in the moments.

On switching use X352's log-scale arithmetic with **today's** critical value t in
both limits (unchanged effective_df, normal if absent). With z at normal 1 − alpha/2,
K = 2z² + 1, e = log R_hat and m the existing nonnegative score or caller margin,
the two log limits are

    e − s [t + max(0, −aK)] − m
    e + s [t + max(0,  aK)] + m

Use today's computation bit for bit on the untouched side. Exponentiate once.
For a variance union use the default curve spread and its existing reference on
the curve leg, retaining today's full interval in the hull. Switch on reported s.
Preserve final allowances on the reported scale. Invert these nested limits at the mapped null
(default log 1 = 0) by X352's grid and bisection, with its signed statistic and
endpoint conventions. Use the same hull in scalar and vector inversion. Recompute
for a changed curve or variance in `interval_reference`. For a changed alpha alone
the branch is fixed. No rounding before the comparison.

**Why this cutoff.** For m observations of one Bernoulli risk p, the two possible
terms of the log mean before division by m are (1−p)/p and −1. Their second
and third moments are (1−p)/p and (1−p)(1−2p)/p². Thus on the population
moment scale 6a/s = (1−2p)/(1−p), reversing sign for the denominator.
For p ≤ .5 its magnitude is at most one. On the high side it exceeds three
exactly above .8, the upper edge of the ordinary range in scope. This motivates
a magnitude screen symmetric in the arms. With two arms, weighting, leverage
or covariates this is a heuristic. The sign of a alone reverses on reciprocation.
Swapping inputs negates e and a and leaves s and df unchanged, exchanging and
negating the log limits. It also exchanges the two miss directions.

**Curvature.** With sj² the variance of uj, the studentized expansion suggests
c = aK − z²(s1² − s0²)/(2s). The second term comes from the log curvature
(the covariance cancels in Cov(u1+u0,u1−u0)). Keep only aK. Adding curvature
did not improve the worst failing-law coverage (.947 either way) and raised
ordinary .70/.80 cost from .4% to .5% [in the comparison](evidence-review/short.txt).
This heuristic does not eliminate second-order error.

**Validity.** The reference stays fixed and each increment is nonnegative outward.
At fixed confidence the change is at most |a|Ks. At a fixed law with positive finite
curve variance, consistent absolute third moments and growing carrying count,
a tends to zero by scaling the sums by that count. Thus the change is o_p(s)
even if the switch never settles. At equality it is zero. Just outside, the jump
approaches Ks²/2 before a hull. Exponentiation preserves first-order equivalence
at fixed positive risks. This gives no uniform bound at vanishing counts and
no new theorem about medians of splits. A contrast X334 or X352 already handles
retains its own rule, including the added variance. Static arms share no followers.
Never import the hidden part of a difference into the RR, call the hidden-group
routine here or count a split's variance twice.

## 2a. Early challenge

### 1. Can it work at all?

[Paired replay](probes/revision.py), [all 31 designs](probes/revision.txt).
[compare.py](probes/compare.py) checks today's log limits to 1e−11. Triples
are today / rev 1 / rev 2. Length factors and rejection of 1 use shown fits.
Five folds, one split unless noted. The oracle uses true Bernoulli s0 and a0
for switching, max(s,s0) for spread when on, today's t and the same losses.

| n, g, p0, p1 | attempts | coverage all | oracle all | supported shown | log factor rev 1/2 | reject 1 |
| --- | ---: | --- | ---: | --- | --- | --- |
| 8000, .0125, .99, .95 | 3000 | .902/.973/.958 | .9870 | .911/.982/.967 | 1.307/1.167 | .321/.223/.321 |
| same, three splits | 800 | .909/.974/.963 | .9938 | .916/.981/.970 | 1.309/1.167 | .309/.206/.309 |
| 4000, fixed 50, .99, .936, 15 folds | 3100 | .859/.965/.965 | .9648 | .891/.999/.999 | 1.372/1.197 | .122/.090/.122 |
| same, confirmation | 3200 | .846/.957/.957 | .9572 | .884/.998/.998 | 1.376/1.199 | .117/.081/.117 |
| 8000, .01, .98, .93 | 800 | .929/.985/.976 | .9938 | .935/.989/.982 | 1.265/1.150 | .269/.206/.269 |
| 8000, .02, .99, .96 | 800 | .935/.990/.974 | .9988 | .936/.991/.975 | 1.252/1.144 | .419/.330/.419 |
| 4000, .01, .99, .85 | 800 | .940/.986/.976 | .9963 | .941/.987/.977 | 1.164/1.100 | .584/.519/.584 |
| 1000, .10, .98, .92 | 800 | .939/.979/.971 | .9913 | .945/.982/.975 | 1.181/1.115 | .521/.444/.521 |
| 1000, .20, .99, .97 | 800 | .923/.973/.959 | .9963 | .944/.992/.979 | 1.226/1.128 | .260/.212/.260 |

The 800-draw cells are screens. Primary rev 2 has 88 intervals above truth,
12 below, 27 withheld. Fixed confirmation loses 132, with five shown misses.
The discrete one-non-event group can change coverage abruptly. Rejection is
preserved here because the limit facing 1 stays put. It can fall otherwise.

**Ordinary.** Across eight 300-draw designs, 141/2,396 shown and 99/2,301
supported switch. Log/RR cost +.76/.62% vs +1.26/1.11% in rev 1. Rejection
.433/.429/.430. At .70/.80, n=1000, g=.1, 24 switch, costing .44% log.
At .80/.80, n=500, g=.05, 117 switch, costing 5.70%, null rejection .047/.017/.020.
Six designs untouched. Fresh .10/.05 control, n=1000, g=.1, 0/2,977 shown
switch. Blanket X352 widening there costs 28.7% log, rejection .228 to zero.

### 2. Which routes reach it?

[Route smoke](probes/checks2.txt) applies the arithmetic to actual results.
Test numbers refer to §4. Every untouched row keeps its existing status or error.

| route | disposition |
| --- | --- |
| native point, multi-arm, selected pairs, reciprocal, saved means only | covered T1–3 |
| in sample, stacked, fold targeting, fixed folds, one and several splits | covered T3–4 on each supplied report. Fold-evaluated native RR already refused by `estimators/tmle.py:5028` (nonlinear gradient), leave refusal unchanged |
| strata, arm-indexed missingness, tilt, intermediate, reweighting, retarget, bootstrap refits | covered T4–6. Retarget uses its own correction state. Bootstrap draws and percentile/BCa rules unchanged |
| cluster, singleton, replicate weights, explicit t, transformed target | untouched T5–6 |
| empty arm, one-value outcome, separated score, unconverged, withheld | preserve errors and diagnostics T6. A still reportable stopped fit uses its margin |
| user functions, including `contrast(...,scale="ratio")`, policy, longitudinal, mediation, survival, projections | untouched T7. A function's value and local gradient cannot identify a risk ratio. Use `ratio()` for this rule |
| saved result, refuters, summaries, alternative levels and sensitivity limits | covered T2, T8. No cross-version repair |

### 3. What breaks a shortcut?

1. **Limits of the screen.** [Binomial sums](probes/checks2.txt) condition on both
   outcomes present without leverage. Rev 1's grid with normal reference and ≥5
   expected of each outcome has minima .8829 today and .9351 now over 569 high
   laws. On 216 ordinary laws the sign rule costs 1.03% vs .23% now. At 25 vs
   475, .70 vs .98, 3,000 random-allocation package fits give .9465 → .9732
   supported, log +1.67%. The review grid (t at m−2, ≥3 expected non-events)
   includes .60 vs .99 there. Only .95% switch and coverage stays .9282.
   Of 571 mostly-off laws 11 remain below .94. The 222 mostly-on laws have
   minima .882 → .9507. These sums do not establish a package defect at .60.
2. **Clusters and weights.** Singleton ids must keep [.966612, 1.019192] despite
   n_clusters = n. Zeroing every seventh weight moves .959239 to .944485,
   unchanged by rescaling ×100. Raw retarget gives .945458 with its own SE.
3. **Reciprocal and cutoff.** Three splits give [.950894, 1.018737], reversal
   [.981607, 1.051642] with a = +.112798 instead of −.112798. On one split
   +.006706471793573820 stays off. The next float moves only the upper
   end from 1.019329 to 1.020125. Paired log reversal and containment pass
   throughout the saved replay. Never reuse an outer split's decision.

### 4. What ends the row?

Stop without shipping if containment, reciprocal inference or preservation of supported
routes fails, the registered audit invalidates a passing verdict without resolution,
or fresh checks fail to recover the primary coverage floor. Do not trade an ordinary
interval or label for a pass. Return an unresolved statistical choice to the owner.


## 3. Code

Build after X352 rev 12. Anchors below are on the specified base.

1. Add private bool `_static_rr`, default false, to ParameterEstimate (I:2343,2746).
   Set with dataclass replacement, no public option. At `targets/builtin.py:1044–1075`
   mark the rr output of ctx.finish only on the static arm axis, cluster absent.
   At `estimators/tmle.py:11849` the other axes have regimes, policies, incremental,
   msm_design or effect_modification present. Require all five absent. This target
   requires binomial outcomes. Mark the binary low-level rr at I:7699 the same
   way when cluster is None. Do not detect the target from display strings.
2. B:1501–1562,1746 uses _ratio_arms. For a resolved pair, binomial config, kind rr,
   no cluster, mark the returned `ratio_contrast` (builder `inference/results.py:2136,2280`)
   before correction removal or _point_ratio, including per draw. Mark matching
   reconstructions at B:1694. Leave the generic builder unmarked for other callers.
   B:1603 accepts `log_skew_t` only for this marked rr alongside `log`.
   Keep B:215–262 verification including inversion, and require matching interval
   scales. Retain every study, configuration and draw check. At B:1650 and
   `_support_rows.py:236` distinguish the registered base interval from this
   widening. No change to the `wald` support kind. Verify native/derived parity
   before merge, including means-only fits without a native RR to look up.
3. Preserve the bit wherever the same RR is rebuilt. At I:5970–6033 use all
   parts marked and no cluster. Keep the log median, central curve and adjusted
   variance. Carry beside skew_interval in `estimators/tmle.py:12302,13159`,
   `estimators/iptw.py:2103`, `estimators/two_phase.py:1478` and
   `sensitivity/_tilt_targeting.py:765,872` (only the ratio, never the arm at 785).
   Clear on a clustered rebuild, including singleton ids, and on the diagnostic
   reset in `sensitivity/_limits.py:47`. Keep on same-target replace and serialization.
   Do not propagate through arbitrary functions (`inference/results.py:1279`),
   fold mixtures (`estimators/_strata.py:939`) or MSM exponentiation (B:2178,2251).
4. Add a private §2 predicate for marked ratios at I:3023. Share X352's
   `log_skew_t` scale, signed one-sided arithmetic, log mapping, hull, inversion,
   endpoint handling and display dispatch at I:2943,3043,3115,3167,3218,3368,3528,4997.
   Pass the critical value separately. Leave I:2880 and effective_df unchanged
   for static RR, with no skew_interval flag enabling a df change. Read the
   endpoint's own switch, reference and acceleration. X352 shared policies keep
   their own eligibility, wider t and added variance, without this screen.
   At `inference/_summaries.py:102,167,343` and `_summary/_estimates.py:421,595`
   explain “few rows of one arm without the outcome can skew the log risk ratio”.
   No new scale string.

## 4. Tests

Add fast tests under `tests/unit/test_static_rr_interval.py` and adapt X352 T2,
`tests/unit/_inference_status_support.py:300` and `test_contrast_conveniences.py:146,176,253`.

| test | witness and mutation to kill |
| --- | --- |
| T1 | Exact masses g=.1, p1=.95, p0=.99. Enumerate four A,Y atoms, check zero mean and moments against §2. At n=2000 replicate the masses and compare both limits to an independent t calculation. Require the good side bit for bit equal to today's in each orientation. Swap arms, drop 1/p, reverse a, use raw RR as center or omit exponentiation. Each fails |
| T2 | Seed 2 as §1, saved and loaded, native and named post-fit both directions with and without native output. Match curve, status, support and inverted p. Test null 1 and each side just inside/outside, alpha .2,.1,.05,.01,.001. A symmetric test fails |
| T3 | Two and three arms including non-reference pair, binary versus continuous, both signs, zero skew, nonpositive variance, equality and adjacent floats, unchanged effective_df when on (including None), acceleration present without small_sample_df. Kill >= and signed-only tests |
| T4 | Three splits, build also draws straddling the switch with central decision opposite an outer one. Check log displacement, central curve and full report variance independently. Embed a stratum with extra zero rows. Tilt and refit must use their own changed s and a |
| T5 | Zero weights and rescaling in §2a, raw retarget vs corrected fit, grouped ids and singleton ids. Exercise replicate weights, explicit and curve t. Kill count-only exclusion. Bootstrap retains draws, BCa and percentile limits |
| T6 | Constant treated arm in seed 2 gives 1.010617, constant_arm_cell_plugin and no CI. All Y=1 errors, fold targeting gives separated_score_plugin, CV evaluation refuses. Force nonconvergence and preserve its base status. Synthetic nonzero stopping score adds its absolute value once to both log sides |
| T7 | Exact equality with base for ordinary small skew, OR, longitudinal always/never and arbitrary callbacks even under the name rr. Shared policies keep X352's positive added part. No part from a static difference leaks in |
| T8 | Generate 2,000 eligible and ineligible pairs with nonzero scores and both orientations. Assert containment, monotonic confidence levels and inversion. Change the endpoint curve across the cutoff. Exercise §6 readers, including a non-null E-value example and table/repr |

## 5. Studies

**Registered audit.** Rev 1 [inventory](probes/audit.csv), [replay](probes/replay.py)
and [classification](probes/classify.txt) predate the full candidate checkout.
`tests/studies/evidence/registry.py:610` lists 249 studies. The 24 explicit ratio
declarations split into **9 point RR**, 9 point OR and 6 longitudinal ratios.
The nine are D10 pairs in composite-missing-drtmle and composite-tmle-targets.
The broader POINT_RATIOS table has 29 entries including T12 clustered.
A name scan of committed primary and property summaries finds 40 studies.
This includes diagnostic and control rows.

- **Unaffected on replay.** Refit every committed package binary/rr row via
  `tests/studies/canonical_tmle.py:234,239` and `canonical_cvtmle.py:148,257`.
  Neither parquet carries a. Zero of 1,600 each switch, max 2|a|/s .18869 and
  .17095. Points agree within 1.3e−14. Base endpoint drift from committed rows
  reaches .01635 and .01189 before this change. No RR hits in small_sample_wald
  replicates or sparse_arm_support's summary. No individual parquet there for the latter.
- **Outside.** Eight text hits listed in [classify.py](probes/classify.py) are
  cluster, longitudinal, mediation or survival, including a tilt name. Other
  studies without an affected reader stand unchanged.
- **Thirty candidates.** Replay complete for all 30: [reading](audit-run/reading.md),
  [first part](probes/audit2.md). 53 of 444,600 readings move, six of them `supported`
  (three draws). No coverage and no verdict changes, zero reruns.
  Read only E3 of evalue-limit-coverage and separate band from pointwise gates.
  With zero switches on a complete reader its judge inputs are identical. For
  moves compare against the same checkout with the bit off, preserving losses.
  Run the registered judges including comparator, ceiling, rejection, power and
  length. Same-denominator coverage floors cannot worsen. Record before rows
  and notes for moves that stand. Stop on the first supported reversal, diagnose
  and rerun at registered size after review. Close any gaps before relying on a pass.

**One new study, static-arm-rr-interval.** Evidence for the changed supported
interval only. No SE calibration, nuisance certification, convergence or power claim.
Truth p1/p0 exactly, no external comparator for this rule identified.
For each row run a positive and a separate control cell, 4,000 draws each.
Use a distinct nonzero-root fixed-length seed key (395701, law index 1–4,
role 1–2, replicate 1–4000, stream 1 data or 2 split), through the registry's
seed machinery. No pilot seeds. Each control compares two readings of its own fit.

| law | n | assignment, p0, p1 | folds × repeats | timed CPU-h both cells |
| --- | ---: | --- | --- | ---: |
| primary | 8000 | Bernoulli .0125, .99, .95 | 5 × 1 | .226 |
| median | 8000 | same | 5 × 3 | .609 |
| fixed | 4000 | exactly 50 uniformly, .99, .936 | 15 × 1 | .262 |
| ordinary | 1000 | Bernoulli .10, .10, .05 | 5 × 1 | .169 |

Independent binary noise W with chance .5, independent Bernoulli outcomes given A.
Fit TMLE as [reproduce.py](probes/reproduce.py) with rr alone. Pooled cross-fitting,
logistic main effects C=1e6, max_iter=500, fixed allocation uses training proportion
for treatment. One size per law, no ladder. These correctly specified working regressions
isolate the interval. The switch uses no learner information and claims no adaptive rate.

- Each positive needs ≥3,724/4,000 covered, failures and withheld count as misses.
  Gate each shown miss direction separately at ≤193/4,000 for all four laws.
  On primary require mean shown (new log length / today's − 1) ≤.25
  (.167 pilot vs .307 rev 1). Report labels, conditional coverage, tails,
  switches, rejection of 1 and both length factors throughout.
- High-risk controls need ≥150 rescues each and zero reverse flips. Ordinary
  positive allows ≤92 switched or lost. Force universal switching on its control
  and require >92 switched or lost. This catches omission and loss of screening.
- [Exact cutoffs](probes/size.py), [paired sizing](probes/revision.txt). At 4,000,
  central 99% binomial limits test coverage against .92 (lower), tails against
  .04 (lower), rescues against .03 (lower), exposure against .03 (upper).
  Expected counts from pilots in table order (hits, above, below, rescues
  or ordinary exposure) are (3831,117,16,223), (3850,125,5,215),
  (3829,0,6,445), (3844,125,0,31). Joint pass ≥.99999928 under empirical
  resampling by union bound on exact binomial risks and Hoeffding for length
  (per attempt shown × (factor − 1.25), empirical range .3551). Reverse flips
  impossible, universal control certain. This ignores pilot uncertainty.
  Joint ≥.99979 at .95 hits, .025 per tail, .05 rescues, .01 exposure,
  ≥.96 primary shown and ≤.20 conditional mean excess. For the same Hoeffding
  bound use |a| ≤ 1/6 by norm monotonicity, so excess ≤ K/(12z) for this law.
  Recompute in design tests. Timed 1.27 CPU-h, reserve 3. Shard by law,
  ≤3 single-thread workers total, batches of 25, scalars only. Smoke before launch.
- Diagnose every red. Fix a defect under fresh declaration, never change thresholds,
  seeds, cases or R to rescue a draw. No conservative exception. No isolated coverage
  red earns a calibration waiver. Apply the guide's joint SE and coverage conditions
  to any registered calibration red before reporting with a named owner. No unresolved
  defect ships. Design review before queue, independent implementation review first.

## 6. Plots and assessment

No new class, fitted method, engine, target family, estimand, support key, KINDS or plot matrix entry.
T8 draws forest and contrast plots from ci, runs E-value from the nearest limit, CoverageStudy,
subset refutation (`validation/refute.py:5795`) and omitted-variable, marginal and tilt limits via
I:4836. Verify adjusted limits, including zero perturbation. Simultaneous bands use their existing
curves and reference and may fail to contain a widened pointwise interval. Covariance, bootstrap,
influence and support plots retain inputs. No other operation gains a new capability or refusal.

## 7. Docs

Update `docs/technical-reference/inference.md:2881,3057,3276`, validation-methods.md in that
directory, `docs/user-guide/inference.md`, reading-output.md and assessment.md there, and
`docs/api/sensitivity-validation.md`. Replace X352's static caveat with §2, costs, limits, selection
and support interpretation. Include the .60/.99 mostly-off limit, the few non-events
explanation and the omitted curvature. Claim no second-order repair. Explain the custom-function distinction and inversion. Users choose
and validate learners with assess(). Update study evidence, validation grid, Recorded before,
changelog and affected docstrings. Run tests.docs_impact. Remove X395 from roadmap if added by then.

## 8. Order and dependencies

Review this amendment, then wait for X334 and X352.
Recheck route assumptions and paired probes on merged code. Audit, build and test, independent
implementation review, design review and study, registration and docs. Run targeted tests locally,
then the full-checkout gates of `docs/development/contributing.md:152` before handoff.

## 9. Open questions and recommendations

1. **Does it work?** Yes on the primary, .902 to .958 all, log length +16.7%. Ordinary +.76%.
2. **Which ratios?** Use the magnitude screen. Sign alone costs four times as much extra ordinary length on the grid.
3. **Which registered cells?** Record the three Riesz cells in §5's ledger. No checked reversal. The replay is complete: three studies move, no verdict changes.
4. **Repeats?** Include them. .9156 to .9698 on 794 supported, with the median report deciding.
5. **Sparse strata?** Separate investigation. Across five X352 laws all RR fits experimental,
   coverage .718–.905 and difference .828–.945 among available reads. Shared failure needs
   its own variance diagnosis. Keep X334 intact and make no coverage claim there.
