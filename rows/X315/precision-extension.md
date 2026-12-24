# X315 independent precision extension for changed fits

Rev 1, 2026-12-24

**Hold acceptance.** One independent sizing and diagnosis exercise. No
support, calibration, noninferiority or shipping verdict. No change to the
estimator, acceptance criteria, registered runs, twelve owners or reporting
status. No permission to run. [Plan §5](plan.md), [pilot rev 2](safety-pilot.md)
and [seed amendment](seed-repair.md) govern except for the sizing sample,
streams, storage and analysis specified below.

## Why both laws

Use the [pilot reading](pilot-reading.md), [forecast review](forecast-review.md)
and [verified forecast](sizing/forecast.json) at bd63147d1fcb, payload
`e1853a93afee43d33aa582e997baa42b914b867f43aff176585422fc05768804`.
L and G count covers by 20 alone and Guarded alone on the same changed pairs.
The empirical plug-in extrapolates to future acceptance draws, including
uncertain changed counts and both coverage tests.

| Law and target | Changed | L | G | Plug-in | Predictive without execution charge |
| --- | ---: | ---: | ---: | ---: | ---: |
| 21 EY2 | 373 | 1 | 0 | .977938 | .621776 |
| 21 ATE2 | 373 | 0 | 0 | .978315 | .672865 |
| 22 ATT | 266 | 2 | 0 | .023383 | .389475 |
| 22 ATC | 261 | 1 | 0 | .885542 | .647300 |

Both 22 readings independently trigger extension below .90. For both,
future count and each coverage clause exceed .9998. The paired loss
drives the shortfall. The pilot gives little precision for two losses against an
expected .532 under the symmetric alternative, or one against .522.
EY2 also has adverse imbalance. It shares neither its marginal carrier
mechanism nor its samples with ATT. One loss and the ATE2 zero give
little resolution even though both plug-ins cleared .90. Extend both
laws in full, retaining all four changed and all seven supported readings.
Never condition running 21 on the result of 22 or conversely.

Keep the original diagnostic reference in law order 11–17,21,22 at
(2400,3200,2400,2400,6000,2000,2000,4000,6400). Before fresh draws resolve
the calibration and execution planning questions under independent review,
record the original failures and freeze any separately justified amended
design and its vector on the **original** pilot. No feasible reviewed
design means return to design review before draws. Evaluate both frozen
vectors below. No extension result may enter a vector search, choose
between vectors, or lift an earlier flag by moving a rung.

## Fixed independent sample

| Law | n per draw | Smoke draws | Extension draws | Fits excluding smoke | Pilot changed share | Expected changed at those shares |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 21 | 2000 | 2 | 60000 | 180000 | .9325 both | 55950 each |
| 22 | 1120 | 2 | 96000 | 288000 | .665, .6525 | 63840, 62640 |

No intermediate statistical looks, stopping on favorable results, pooling
with pilot, optional increments or replacement keys. Stop on integrity
failures. Diagnose incomplete samples without interpreting a partial
outcome. The extension has no stochastic acceptance gate. It is larger
than proposed acceptance because it must distinguish rare directional
events. The future operational test still uses **its own** counts and
thresholds.

At library f56f55498c6 all file anchors below are in
`tests/diagnostics/x315_safety/`. Reuse `fits_laws.py:42–197`,
`fits.py:31–160`, `fits_guard.py:246–353`, `fits_readings.py:117–190`
and the pilot's full settings and tolerances. Pin and review the source
diff, versions, X313 status, thresholds, corrections and guard on a single
pushed head before release. Any material change to a measured path stops
for applicability review.

* 21 uses in-sample S A3_0.12, unit weights, high and low arm-2
  probabilities .20 and .12 in 600 and 1400 rows. Expected arm counts
  856,856,288 including 168 low arm-2 rows, about 179 arm-2 events.
  Retain all A3E means and both contrasts against 0, inherited fitted g
  and Q and independent quadrature checks. EY2 reads arm 2 only.
  ATE2 uses the union over its signed components for each change test.
* 22 uses the pilot's iid weighted binary in-sample law, overlap >.21,
  independent .8/1.2 weights, about 560 rows per arm and at least 150
  expected in each arm-outcome cell. Keep unpenalized logistic g and Q,
  both normalized conditional truths .145118983202474 checked two ways,
  ATT control and ATC treated odds carriers. Keep the asymmetric mask
  mutation because truth symmetry hides an orientation swap.
* On **every** sample run 20, production Guarded and unrestricted 160,
  even on fallback. Same data, fit seed, targets and point fit within
  each comparison. Reconstruct all candidate partitions, flags and
  consumed arrays independently. Check the deterministic B1 veto and
  bypass, truth, orientation and all pilot mutations before work and at
  aggregation. These controls detect their named mutations with probability
  one. Actual unrestricted support movement is diagnostic.
* Freeze target membership before cover. Require joint S support,
  baseline label K in [160,320), actual Guarded 160 selection, changed
  terminal membership and beyond-tolerance consumed weight movement.
  Use pooled K for conditional labels. Show carrier K separately.
  Preserve [160,640/3), full support, all transitions including concordant
  sparse, and the pilot's exclusions and denominators. No selection by
  direction, width, SE or coverage. Preserve exact endpoint replay, all
  status, support, error, nuisance and guard checks and every integrity
  stop. Empty required readings block. Keep all fields of the pilot's
  paired records including controls, warnings and errors.

## Streams and reproducibility

Add separate schedules alongside `seeds.py:28–177`. Phase 5 smoke and
phase 6 extension only, law 21 then 22, each in increasing zero-based
index i. Use [315202612,phase,law,i+1,purpose], purpose 1 full data
entropy and 2 common fit candidate reduced to uint32. No stochastic
forecast, bootstrap or other new streams. Never enumerate or inspect
phase 4. Future acceptance must reserve these completed schedules.

Before dispatch, verify immutable prior inventories and reproduce the
[repair](seed-repair.md) including protection of all original fit
candidates within each new phase. Reserve all external streams in
`seeds.py:84–116`, development, prior smoke and repaired pilot, and
reserve phase 5 before 6. Check other intervening used streams on the
pinned head. Preserve original, attempted and final words, every collision
reason, actual states' fingerprints, distinct integer inventories and
assignment digests. The positive repair counter is the sole extra word.
Confirm no key equals another padded with zeros. Reject any unresolved
collision in actual generator states, entropy or reduced fit integers.
Assign **globally** before slicing work, independent of dispatch, restart
or shard. No worker rescans external inventories. Verify unchanged
assignments at launch, resume and replay.

## Precision and diagnostic power

Require planned signed SE ≤.0004 at .008 total discordance, the first
stress level above the observed ATT rate. This resolves one fifth of
the .002 stress shift on the SE scale and requires .008/.0004²=50000
changed observations per target. Allow shares .85 and .55, below even
the smaller observed fraction in each law by over four binomial pilot
SEs at those observations. Round 50000/share up to units of 30
400-draw blocks for balanced partitioning, giving 60000 and 96000. With true
shares ≥.85 and ≥.55 respectively, each count miss is bounded by
exp(−R KL(50000/R || share)) at the lower share, below 2.8 × 10⁻²⁸ and
3.9 × 10⁻⁷². These working shares require independent verification.
Also compute the four Jeffreys beta-binomial count tails from the pilot
in the design test. Use a union bound across targets. A short count
leaves precision unresolved. Never sample to a quota.

Write m for the changed count, D=L+G, d=P(discordance) and
δ=P(20 only)−P(Guarded only). At m=50000, d=.004 gives 200 expected
discordances and d=.008 gives 400. Signed SE is at most √(d/m),
.000283 and .000400 respectively. Preserve `controls.py:74–105`'s
sample SE and per-reading conservative 99% interval for δ from opposite
endpoints of two 99.5% exact binomial intervals. Report exact 99%
intervals for d and for L's conditional share among D, unavailable
when D=0 for the latter. Retain both directional intervals even at zero.
No family confidence claim across targets.

The following conservative powers hold uniformly for m≥50000 under
independent draws conditional on membership and valid execution. Use
B(x,p)=exp(−50000 KL(x || p)) with binary relative entropy, taking
the appropriate tail. Invert one-sided probabilities .0025 for each
directional interval endpoint.

* Under the .002/.002 design, P(L/m>.00285) ≤ B(.00285,.002)
  <.000340. Below or at that cutoff the upper loss endpoint is below
  .0038 since B(.00285,.0038)<.00147, even ignoring gains.
  Average each bound over that target's own qualifying counts. With
  the stated shares, the probability all four counts suffice and all
  four upper endpoints clear .005 exceeds .99864 by a union bound
  using B(.00285,.002)<.0003397 and the count misses above.
* For a one-way loss ≤.003, P(L/m>.0039)<.002068.
  B(.0039,.005)<.00139. Thus power to put the upper endpoint below
  .005 exceeds .9979, including the EY2 pilot center.
* For a one-way loss ≥.0075, P(L/m<.0063)<.00601.
  B(.0063,.00513)<.00194 and zero gains gives an upper gain
  limit 1−.0025^(1/m)<.000120. Thus power to place the lower loss
  endpoint above .005 exceeds .9939, including the ATT pilot center.
  No assurance at .005 or at the intermediate ATC center.
* The .05 upper-tail test of d=.004 flags D/m≥.0052 because
  B(.0052,.004)<.000262. At d≥.0065 the miss bound is <.000890.
  For d≥.004, P(D<100)<4.3 × 10⁻¹⁴. Given D≥100, L/D≥.65
  flags direction at .05 by the corresponding KL bound <.01036.
  At conditional share ≥.8 the conditional miss bound is <.00227.

These quantify separate diagnostics, never a probability of a positive
review. Check the inequalities and exact binomial tails at m=50000 in
code. Debit 156004 joint draws including smoke, no prefixes, under the
pilot's conditional hazard assumptions. The union allowance including
10⁻⁹ known risk per draw is .078159 or less at 5 × 10⁻⁷ residual and
.156161 or less at 10⁻⁶. Even perfect interval resolution cannot
establish reliable execution. Report the full residual-rate sweep and
[mechanism limits](residual-analysis.md). Zero stops would give 99%
one-sided upper rates 1−.01^(1/R) about .0000768 and .0000480 per law,
far above the working assumptions.

## One final analysis

1. Verify and reaggregate all draws, reproducing `aggregate.py:27–116,189–285`
   on the independent extension only. Show each of the four cells,
   uncertainty, both exact coverage intervals, support, activation,
   changed fraction and count, near-floor and full tables side by side
   with the saved pilot. Repeat every rev 2 tail and adverse flag.
   Exact lower tails against .95 cover for each version, upper tails
   against .004 total and .5 direction at .05 are diagnostic triggers.
   Flag positive net losses and d estimates above .004 even without
   significant tails. Report differences between samples, never pool them.
2. Reforecast using the extension alone for 21 and 22 and the original
   inputs unchanged elsewhere. Parameterize **every** reference to the
   sizing denominator 400 and 401 in the changed-law path including
   validation, support, activation, counts, prediction and zero-stop
   risk (`forecast.py:28–106`, `forecast_clauses.py:55–61,194–end`,
   `forecast_search.py:32–44`). Use Beta(k+.5,R−k+.5) count mixing
   where R is the extension denominator for that law, and future sizes
   from the frozen vectors. Use the **conditional** four cells of each
   supported or changed reading, preserving observed zero cells for
   observed plug-in and adding .5 per cell only for Dirichlet prediction.
   Do not retain a pilot prior. Do not extrapolate from all-draw loss
   or set expected counts in place of random counts.
3. Reproduce all rev 2 forecasts, flags and sensitivities for the frozen
   comparisons including all single-step predecessors and law-size
   tables on the original grid. Keep design .95/.004/0, .94 and all
   feasible total-by-net scenarios, predictive with and without stops,
   empirical fixed-center plug-in, and clause and combined probabilities.
   For future R' each changed count must reach max(3600,ceil(.20 R')).
   Full support must be nonempty. Given future count j compute the exact
   joint probability that both 99% coverage lower limits reach .92 and,
   for changed only, L−G≤floor(j/200). Use `forecast_math.py:8–127`
   or independently verified equivalent. Include each count miss once.
   Sum misses across dependent readings within law, multiply independent
   law bounds, and retain the calibration, control and execution charges.
   No reoptimization. Report all earlier failures alongside these results.
4. Quantify sensitivity to estimation error for each changed reading.
   Conditional on m, take exact one-sided .0025 limits, lower for each
   version's coverage, upper for P(20 only), lower for P(Guarded only).
   The four directions have joint confidence at least .99 per reading.
   At every qualifying future j use the two lower covers for binomial
   miss tails and the adverse pair for the exact signed miss tail.
   Increasing the +1 mass or decreasing the −1 mass moves the signed
   draw upward in stochastic order. If their sum would exceed one,
   cap +1 at one minus the lower −1 mass. Combine by union bound,
   clamp below at zero and integrate over the same future count model.
   Also tabulate loss-only stress with that pair. This is a conservative
   sensitivity bound conditional on the count model. It is neither a
   joint confidence interval for study success nor an alternative gate
   for acceptance. Retain exact center forecasts beside the bound.
5. Stop for root-cause review if a changed count misses 50000, a paired
   99% loss interval reaches or crosses .005, or a required reading's
   empirical plug-in remains below .90 at **either** frozen comparison.
   A lower endpoint above .005 is evidence of deterioration. Straddling
   .005 is unresolved. Also stop as unresolved if the adverse combined
   bound falls below .90 even with a satisfactory center. This last
   shortfall can reflect a loose bound and cannot establish harm.
   Use the original numerical margin 10⁻⁸ and stop on ties within it
   for forecast qualification. No extra samples or alternate vector to
   clear a flag. The primary design constraints still apply on the
   prospectively locked design with the new count and risk predictions.
   Failure returns to design review. Keep original sensitivity failures
   visible and require a reviewed explanation of every departure before
   considering a separate acceptance declaration.

For diagnosis, reconcile *each* discordance with the truth, unchanged
center, two endpoint distances and which side crossed. Decompose
half-width changes into critical value, correction and SE changes.
Reconcile selected 160 against forced 160 and fallback against 20 on
the indicated branch. Cross-tabulate gains and losses with denominators
by near vs remaining K band, carrier vs pooled concentration, component,
width direction and clipped vs unclipped fits. Show supported unchanged
and concordant sparse behavior separately. Check nuisance tails, solver
warnings, targeting, weights, membership, guard precedence, masks,
status transitions and all errors. Use the same audit on the pilot
discordances from checkpoint 83d6c18c0e22. No causal claim from
stratification or post hoc restriction. Distinguish a real width-induced
loss from center drift, an implementation defect, and a count or
precision shortfall. Route defects to X315 first. Any unresolved signal,
invalid execution, unexplained sample disagreement, material predictive
shortfall or inadequately justified hazard holds acceptance. No automatic
retry, waiver, safety claim or expected-red exception.

## Implementation, review and budget

Use a separate entry point and design tests. Preserve the old driver and
pinned pilot replay. Include fixtures for 400 vs unequal new denominators,
count mixing, zero gains, both signs, tied integer loss, failed coverage,
missing pairs, adversarial bounds against small exact enumeration, empty
sets, crossover of the .90 trigger, seed collisions, schedule invariance,
tampered blocks and stop-preserving restarts. Verify the old tables with
400 before generalizing. Require fresh independent plan, implementation
and §7 design reviews through resolution of findings before smoke.
Require machine-verified smoke and cost check before the main sample.
After completion require independent §9 reading.

Measured [pilot totals](sizing/pilot/summary.json) per 400 draws are
435.949 and 107.669 CPU seconds, 40103512 and 15299896 bytes.
Project 18.16 + 7.18 core-hours and 9.69 GB raw. Pilot throughput
4373.199 CPU seconds in 662.035 elapsed suggests 3.84 VM hours for
draws. Initially allow two more hours for compression, reaggregation,
verification and forecasts plus one for setup and upload, rounded to
seven hours at the previous .13 USD/hour preview, .91 USD before
transfer and storage. Reprice on actual preview and measure smoke,
compression, peak RAM, disk, transfer and any qualification time before
release. Include queue and operator wait in the brief. One GCP slot at
a time via `tools/study_vm.py` within three shared slots and USD 50 cap.
An independently authorized pilot-only qualification can run first on
that VM if time permits. Record and check its lock before new draws.
If needed predeclare balanced one-based driver shards over immutable
block indices with constant shard count and sequential launcher indices.
Never reduce the work to meet a VM limit.

Stream immutable blocks of at most 400 consecutive draws per law with
lossless compression, canonical keyed payloads, a versioned schema,
per-draw hashes and an ordered block digest. Factor repeated metadata
and identical fields by exact reference only. Require round-trip byte
equality before retiring raw scratch. Never round floats, omit fields
or overwrite a completed block. Split archives below 40 MiB. At the
pilot archive ratio allow about 1.58 GB compressed before improvements.
Bound memory by streaming validation and keyed compact columns for
exact aggregation. Verify every key once, sorted summaries and all
hashes from restored blocks. Keep append-only incremental snapshots and
small manifests. Back up partial blocks as immutable nonoverlapping
segments, including failed keys. Resume missing keys only.

A separate PRIORITY fix-study brief must pin both repos, commands,
single-thread math, versions, worker and shard layout, scratch paths,
checkpoint branch, operator verification, transfer budget, recovery and
cleanup. One separate run-only runner keeps the session active with
foreground polling every few minutes through completion. Back up and
push only new verified blocks, partials and manifests from a second
worktree at least every 30 minutes and after each part. Keep archives on
the dedicated checkpoint branch and commit summaries, storage inventory,
hashes and analysis via plans PR. Verify the remote archive before cleanup.
No runner judgments, code changes or discretionary retries. On interruption
restore the same verified keys on an approved replacement. Stop on any
conflict. No local studies, shared CI launches or library PR.
