# X395 plan for the risk ratio of two static arms

Rev 1, 2026-12-30

Base `fcae02df915bfdb07c1e94d8c87d6d709453331f` of cleverly-tmle.
Code paths start at `src/cleverly/` unless they start with tests or docs.
I means `inference/influence.py`, B means `estimators/base.py`.
[Probes and commands](probes/README.md). All coverage below is at nominal .95.

## 0. Sources read

| locator | use |
| --- | --- |
| [Scope](scope.md) and [original fits](evidence/static_near_one.py), sets a–c | laws and severity criterion |
| [X352 rev 12](../X352/plan.md) §§1–3, T2, [static sums](../X352/evidence/static_arms.py), [sparse fits](../X352/evidence/static_sparse.txt) | shared-policy boundary, planned interval machinery, previous evidence |
| [X334](../X334/plan.md) §2, groups and reach | variance boundary. Its repair is pending |
| `CLAUDE.md`, `docs/architecture-invariants.md` Theory and comparators, `docs/roadmap.md:227,366` | eligibility, testing, saved results. No X395 entry there at base |
| `inference/delta.py:453,728`, I:1772,1823,2813,2873–2927 | implemented widening, chain rule, curve moments and df |
| `docs/development/testing-strategy.md:311`, `method-benchmarking.md:437` in that directory, plans guide on studies | reruns, independent controls and sizing |

No external paper or later implementation was used. The argument below derives first-order equivalence only.
The package's literature on higher-order accuracy was not checked and no such claim depends on it.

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
[.946391, 1.027373], p .601392 ([witness](probes/witness.txt), [routes](probes/routes.txt)).
The first 1,000 draws give 915 hits, 78 misses in 993 shown supported intervals,
two experimental misses and five withheld. Count every loss as a miss in all-attempt coverage.
The scope script can credit missing endpoints because neither comparison is true.

**Search.** [Laws](probes/laws.py), [search](probes/search.txt), [counts](probes/targets.txt).
In 12 min 20 s through the first 15-fold result, screened nine 350-draw designs varying
expected non-events from about 3 to 5 and reversing arms, tried fixed allocation,
and checked declared treatment probabilities (zero supported in two 30-fit screens).
With exactly 50 of 4,000 assigned uniformly, risks .99 control and .936 treated, a
training-fold proportion for treatment and logistic outcome regression, five folds give
.91091 among 3,053 shown supported. With 15 folds, 2,661/2,985 = .89146.
A separate 3,200 draws gave 2,706/3,060 = .88431. Pooled .88784, exact 99% interval
[.8770, .8981] conditional on showing supported inference, descriptive after searching.
This is a randomized fixed-count law. The independent Bernoulli assignment replication
of the scope at n = 8,000 gave .91105 on 2,968 supported.
Do not infer a population frequency from this grid.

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
   repeat combination. Require finite s > 0, finite acceleration a, and a present,
   positive small_sample_df (infinity allowed). Use the estimate's existing moments.
3. Switch exactly when **2 |a| > s**. Equality stays on the existing log interval.
   No reference to alpha, fitted learner, name, true risk or observed treatment count.
   If any condition fails keep the current interval and test in full.

For ordinary centered curves use the carrying rows and center as I:2813–2851 does.
For their terms u, a = sum u³ / [6 (sum u²)^(3/2)] and
d = 2(sum u²)² / sum (u² − mean u²)². Zero denominator gives infinity for d.
Other covariance forms use their existing terms, including fold centering.
Never count added zeros as independent information in the moments.

On switching, use X352's `log_skew_t`. Start df at max(5,d), cap at today's
symmetric test df if present (leverage and deciding-row cap included). With
z = normal quantile at 1 − alpha/2, t the same quantile at this df,
K = 2z² + 1, e = log R_hat and m the existing nonnegative score or caller margin,
the two log limits are

    e − s [t + max(0, −aK)] − m
    e + s [t + max(0,  aK)] + m

Exponentiate once. Where another variance record requires a union, apply the same
rule to the default curve spread and keep the entire old log interval in the hull,
including its other leg. The switch still reads the reported s. Preserve final
allowances on the reported scale. Invert these nested limits at the mapped null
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

**Validity.** Each side contains today's by the df cap and nonnegative additions.
At a fixed law with positive finite curve variance, consistent empirical moments through
order four, growing carrying count and no dominating row, a tends to zero and d to
infinity by dividing the sums by that count. At fixed confidence the t quantile
converges to the normal one. If today's cap stays smaller it binds both references.
Thus either branch moves either endpoint by o_p(s), even on the switch boundary.
Exponentiation preserves first-order equivalence at fixed positive risks. This needs
no limit for the switch itself. It gives no uniform bound at vanishing counts and
no new theorem about medians of splits. A contrast X334 or X352 already handles
retains its own rule, including the added variance. Static arms share no followers.
Never import the hidden part of a difference into the RR, call the hidden-group
routine here or count a split's variance twice.

## 2a. Early challenge

### 1. Can it work at all?

Yes. [Feasibility before drafting](probes/feasibility.md), [attack](probes/attack.md).
[compare.py](probes/compare.py) first verified the base log endpoints to 1e−11
from actual package fits. [Full](probes/full.txt) applies X352's formula everywhere.
[Final](probes/three.txt) uses §2. [Oracle](probes/oracle3.txt) keeps the fitted
center, losses, cap and widening. For h = g, 1−g in the two arms it sums the
population moments of ±(Y−pj)/(h pj) with probabilities h times the Bernoulli masses.
For moments V, M3, M4 it uses s0 = sqrt(V/n), a0 = M3/(6 sqrt(n) V^(3/2)),
d0 = 2n/(M4/V²−1), the truth switch and max(s,s0) for spread when on.
This is a feasibility comparison, not an upper bound. No oracle in the proposed study.

| package law (n, g, p0, p1) | attempts | today all | gain needed for .95 | oracle all | final all | supported shown today → final | mean log length factor |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 8000, .0125, .99, .95 | 3000 | .902 | .048 | .9893 | .9730 | .9111 → .9825 | 1.307 |
| same, three splits | 800 | .9088 | .0412 | .9938 | .9738 | .9156 → .9811 | 1.309 |
| 4000, fixed 50, .99, .936, 15 folds | 3100 | .8587 | .0913 | .9658 | .9652 | .8915 → .9993 | 1.372 |
| same, confirmation | 3200 | .8459 | .1041 | .9588 | .9572 | .8843 → .9984 | 1.376 |
| 8000, .01, .98, .93 | 800 | .9288 | .0212 | .9950 | .9850 | .9354 → .9886 | 1.265 |
| 8000, .02, .99, .96 | 800 | .9350 | .0150 | 1 | .9900 | .9362 → .9912 | 1.252 |
| 4000, .01, .99, .85 | 800 | .9400 | .0100 | .9975 | .9863 | .9412 → .9875 | 1.164 |
| 1000, .10, .98, .92 | 800 | .9388 | .0112 | .9938 | .9788 | .9447 → .9824 | 1.181 |
| 1000, .20, .99, .97 | 800 | .9225 | .0275 | .9988 | .9725 | .9442 → .9920 | 1.226 |

The 800-draw cells are screens. The 3,000-draw primary confirms the defect.
Five folds and one split unless stated. Support selects on the sample. At the primary
the old supported misses were 252 above and 12 below truth. New misses over all
2,973 shown are 45 and 9. Rejection of 1 falls .321 to .223, and .309 to .206
on repeats. The wider side can cost power even under an effective treatment.

**Cost away from the defect.** Over eight equally weighted designs with risks .05–.8
([baseline](probes/baseline.txt)), full widening costs 7.91% mean log length,
15.87% on the RR scale, and rejection .433 to .391. Final costs 1.26% and 1.11%,
rejection .433 to .429. It touches 141/2,396 shown (5.9%), 99/2,301 supported
(4.3%). The 24/300 at n = 1000, g = .1, .70/.80 cost that design .51% on average.
The other 117/297 at n = 500, g = .05, .80/.80 cost 9.61%, reducing null rejection
.047 to .017. Six designs pay nothing. [Fresh 3,000](probes/lowcontrol.txt),
n = 1000, g = .1, .10/.05, 0/2,977 changes. Blanket widening there costs 28.7%
in log length, 92.1% on the RR scale, rejection .228 to zero.

### 2. Which routes reach it?

[Route smoke](probes/routes.txt) applies the arithmetic to actual results.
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

1. **Wrong magnitude.** On [conditional sums](probes/grid.txt) over two independent
   binomials with ≥5 expected of each outcome per arm, the initial |a| > s screen
   leaves .908 at 25 vs 475, .70 vs .98. The final one gives .963. In [3,000
   random-allocation package fits](probes/targets.txt) at that design, supported
   .9465 becomes .9783 and log length costs 2.75%. The true-moment switch there stays off.
   Across 569 high laws minima are .8829 today, .9495 full, .9461 for a times
   (numerator relative variance minus denominator relative variance) < 0, .9351 final.
   On 216 ordinary laws the sign rule costs 1.56% vs .39% final. Sums condition
   on both outcomes present, omit leverage, and trim individual masses below 1e−13.
2. **One row per cluster.** Seed 2 with singleton ids has n_clusters = n and
   no explicit reference df. The count-only prototype moved .966612 to .946619.
   The declared design must keep [.966612, 1.019192]. With one seventh of weights
   zero, independent rows instead move .959239 to .935914. Multiplication by 100
   gives the same endpoints. Raw retarget gives .936547 with its own SE.
3. **Reciprocal and cutoff.** On three splits .990966 gives [.943170, 1.027080].
   Reversal gives [ .973634, 1.060255 ] with a = +.112798 instead of −.112798.
   On one split a synthetic +.006706471793573820 stays off and the next float
   moves the upper end from 1.019329 to 1.028176. This finite jump is real.
   Reusing one split's decision or sorting by the sign alone fails.

### 4. What ends the row?

Stop without shipping if containment, reciprocal inference or preservation of supported
routes fails, the full-checkout audit invalidates a passing verdict without resolution,
or fresh checks fail to recover the primary coverage floor. Do not trade an ordinary
interval or label for a pass. Return an unresolved statistical choice to the owner.
The independent challenge precedes code. A second unresolved blocker stops amendments.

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
4. Add one private predicate on the estimate for §2, reading no df property that
   calls back into it. For a marked ratio have I:3023 use this decision and
   I:2880 use §2 df when active, computing the old cap via _curve_df.
   Preserve X352's separate shared-policy branch. Reuse its log-scale machinery
   at I:2943,3043,3115,3167,3218,3368,3528,4997. Ensure the interval reference
   reads the endpoint's own switch, df and acceleration. Retain X352's scale
   dispatch in `inference/_summaries.py:102,167,343` and `_summary/_estimates.py:421,595`,
   naming the cause “a skewed log risk ratio of two arms”. No new scale string.

## 4. Tests

Add fast tests under `tests/unit/test_static_rr_interval.py` and adapt X352 T2,
`tests/unit/_inference_status_support.py:300` and `test_contrast_conveniences.py:146,176,253`.

| test | witness and mutation to kill |
| --- | --- |
| T1 | Exact masses g=.1, p1=.95, p0=.99. Enumerate four A,Y atoms, check zero mean and moments against §2. At n=2000 replicate the masses and compare both limits to an independent t calculation. Swap arms, drop 1/p, reverse a, use raw RR as center or omit exponentiation. Each fails |
| T2 | Seed 2 as §1, saved and loaded, native and named post-fit both directions with and without native output. Match curve, status, support and inverted p. Test null 1 and each side just inside/outside, alpha .2,.1,.05,.01,.001. A symmetric test fails |
| T3 | Two and three arms including non-reference pair, binary versus continuous, both signs, zero skew, nonpositive variance, equality and adjacent floats, df below 5 and deciding cap below 5. Kill >=, uncapped df and signed-only tests |
| T4 | Three splits, build also draws straddling the switch with central decision opposite an outer one. Check log displacement, central curve and full report variance independently. Embed a stratum with extra zero rows. Tilt and refit must use their own changed s and a |
| T5 | Zero weights and rescaling in §2a, raw retarget vs corrected fit, grouped ids and singleton ids. Exercise replicate weights, explicit and curve t. Kill count-only exclusion. Bootstrap retains draws, BCa and percentile limits |
| T6 | Constant treated arm in seed 2 gives 1.010617, constant_arm_cell_plugin and no CI. All Y=1 errors, fold targeting gives separated_score_plugin, CV evaluation refuses. Force nonconvergence and preserve its base status. Synthetic nonzero stopping score adds its absolute value once to both log sides |
| T7 | Exact equality with base for ordinary small skew, OR, longitudinal always/never and arbitrary callbacks even under the name rr. Shared policies keep X352's positive added part. No part from a static difference leaks in |
| T8 | Generate 2,000 eligible and ineligible pairs with nonzero scores and both orientations. Assert containment, monotonic confidence levels and inversion. Change the endpoint curve across the cutoff. Exercise §6 readers, including a non-null E-value example and table/repr |

## 5. Studies

**Registered audit.** [Script](probes/audit.py), [cells](probes/audit.csv),
[replay](probes/replay.py), [classification](probes/classify.txt), [targets](probes/targets.txt).
`tests/studies/evidence/registry.py:610` lists 249 studies. The 24 explicit ratio
declarations split into **9 point RR**, 9 point OR and 6 longitudinal ratios.
The nine are D10 pairs in composite-missing-drtmle and composite-tmle-targets.
The broader POINT_RATIOS table has 29 entries including T12 clustered.
A name scan of committed primary and property summaries finds 40 studies.
It is a candidate list, including diagnostic and control rows. The property name
list in audit.csv is capped at 60 per study after counting.

- **Unaffected on replay.** Refit every committed package binary/rr row via
  `tests/studies/canonical_tmle.py:234,239` and `canonical_cvtmle.py:148,257`.
  Neither parquet carries a. Zero of 1,600 each switch, max 2|a|/s .18869 and
  .17095. Points agree within 1.3e−14. Base endpoint drift from committed rows
  reaches .01635 and .01189 before this change. No RR hits in small_sample_wald
  replicates or sparse_arm_support's summary. No individual parquet there for the latter.
- **Outside.** Eight text hits listed in [classify.py](probes/classify.py) are
  cluster, longitudinal, mediation or survival, including a tilt name. Other
  studies without an affected reader stand unchanged.
- **Stand pending full audit.** [Thirty named candidates](probes/classify.txt)
  lack replicate files in this checkout. No projected failing verdict, no study
  targeted for repair, hence **zero required reruns on available evidence**.
  Do not infer zero moves there. Before build inventory also unnamed property
  readers by following calls to the affected builders. Before merge replay missing
  candidate cells from committed seeds with final code, pairing against the same
  checkout with the bit off. Include only E3 of evalue-limit-coverage, and read
  pointwise metrics separately from band gates. Record actual changes and run
  each registered judge, including comparator, ceiling, rejection, power and length
  rules. Same-denominator coverage floors cannot worsen by containment.
  Moved studies that stand get Recorded before rows and notes. A projected false
  pass requires diagnosis and a rerun at registered size in this row after review.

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
for treatment. One size per law, no ladder. These correctly specified working models
isolate the interval. The switch uses no learner information and claims no adaptive rate.

- Positive coverage ≥3,724/4,000 each, every failure or withheld interval a miss.
  Each high-risk tail ≤193/4,000 (shown misses only, denominator all attempts).
  Report labels, shown conditional coverage, both tails, switching, rejection of 1
  and mean per-fit length ratios on both scales for every law.
- High-risk controls require ≥150 rescues each (new covers, base misses), with
  zero reverse flips. On ordinary require ≤92 switched or lost in the positive
  and >92 under forced universal widening in the control. These target omission
  of the correction and loss of the screen respectively.
- [Sizing](probes/size.py), [output](probes/size.txt). Central exact 99% binomial
  lower ends ≥.92 coverage and >.03 rescues, lower ends ≤.04 on tails, upper end
  ≤.03 exposure. At .95 coverage each passes .99999993, at .025 per tail >.999999,
  at .05 rescue probability each control passes .999932, at .01 exposure >.999999,
  universal control 1. Joint by union bound ≥.99979, pilot plug-in >.99999.
  Recompute in design tests. Budget 1.27 CPU-h from timed fits, reserve 3 including
  overhead. Four shards by law, four single-thread workers maximum per shard,
  stream batches of 25, retain only scalars. Longest .61 CPU-h before overhead,
  well within 8 hours and 14 GB. Smoke the built study before launch.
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
and support interpretation. Explain the custom-function distinction and inversion. Users choose
and validate learners with assess(). Update study evidence, validation grid, Recorded before,
changelog and affected docstrings. Run tests.docs_impact. Remove X395 from roadmap if added by then.

## 8. Order and dependencies

Independent plan challenge, another round if its fix changes the rule. Wait for X334 then X352.
Recheck route assumptions and paired probes on merged code. Audit, build and test, independent
implementation review, design review and study, registration and docs. Run targeted tests locally,
then the full-checkout gates of `docs/development/contributing.md:152` before handoff.

## 9. Open questions and recommendations

1. **Does it work?** Yes on the primary, .902 to .973 all, log length +30.7%. Ordinary +1.26%.
2. **Which ratios?** Use the magnitude screen. Sign alone costs four times as much extra ordinary length on the grid.
3. **Which registered cells?** Zero of two replayed, 30 candidate studies unavailable. Complete §5 before merge.
4. **Repeats?** Include them. .9156 to .9811 on 794 supported, with the median report deciding.
5. **Sparse strata?** Separate investigation. Across five X352 laws all RR fits experimental,
   coverage .718–.905 and difference .828–.945 among available reads. Shared failure needs
   its own variance diagnosis. Keep X334 intact and make no coverage claim there.
