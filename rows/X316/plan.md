# X316 — Calibrate the arm risks that no study scored
Rev 1, 2026-12-24

## 0. Sources read

Plans base `fd3a9e34793d`. [Scope](scope.md) defines the acceptance set. [Inventory](inventory.md)
is the target-by-target appendix to this revision. The library pins below and there are at
`b8da26d12e79`. Paths beginning `S/` expand to `tests/studies/`, `U/` to `tests/unit/`,
`R` denotes `src/cleverly/_support_rows.py` when followed by a line number.

* R:9368–9510 and `src/cleverly/_support.py:3419–3447` give the declaration and matching rule.
  `U/test_measured_target_inventory.py:50–283,514–558,613–759,831–852` gives the actual
  primary and property evidence, descriptor resolution and red checks. Start from this snapshot,
  not the older counts in the issue. Reconcile changes before coding and before registration.
* `docs/roadmap.md:225–249,364–380`, `docs/architecture-invariants.md:10–73` and
  `CLAUDE.md:39–48,66–109` distinguish independent checks, calibration and comparisons.
  `docs/development/contributing.md:273–291`, `testing-strategy.md:443–446` and
  `method-benchmarking.md:437–555,613–625` in that directory give registration and control rules.
  `guide/studies.md:8–33,231–364` governs design review, reruns, family sizing and red cells.
* The law, fitting, correction and truth sources are pinned in §§2 and 5. This is an audit of
  existing estimates against their generating distributions. No new paper result, identification
  argument or comparator equivalence is assumed. The existing theorem's limitation matters for G51.

## 1. Scope and choice of study

Use **new registered companion studies**, with one common specification and one record per compatible
law/size and inference design. Reuse the owners' generators, fit settings and exact laws. Several
rows can share a record and an actual fit can supply every requested coordinate. Keep distinct
targeting, splitting and mechanism configurations distinct. This isolates fresh confirmatory evidence,
allows the new joint sizing rule and preserves every prior verdict, including adverse ones. Adding
cells to old runs would mix declarations and require reconstituting quantities they never stored.
Every existing study on these paths is **unaffected**. Neither its inputs nor its computations change.
No entry in reruns-pending, no regeneration, no re-stamping. Reclassify if a defect is discovered.

The unit of work is a missing **level** × visit × cause × interval kind on the named row and its
studied plans. Include G14.end_of_study at its sole endpoint, the repeated means, G11/12.nodes4
Wald levels and G50/G65 points. Score every missing visit directly so a bad interior result cannot
hide behind interpolation. A rule identical to a static plan up to a given visit takes that prefix's
target once. Check both printed estimates where both exist. Inventory reference differences and
retain them as separate diagnostics only. No new difference, other contrast, band, ratio, RMST,
bootstrap, method, key, interval type, refusal or numerical output changes. All other end-of-study
rows remain outside this list. An unsupported estimate keeps the existing experimental explanation,
updated only for what its own row now measured. Do not change a user fit to request more horizons.

## 2. What is being calibrated

At visit k the estimand is the intervention mean of the reported response, or the probability
of an event by k of cause j in the presence of the other causes. Under consistency, sequential
exchangeability for treatment and observation given recorded history, positivity on intervention
histories and independent sampling units, integrate the history transitions under the plan with
censoring removed. For a hazard law sum over t ≤ k the expectation of the cause-j hazard times
the preceding product of one minus the **all-cause** hazard along the intervened path. Use actual
grid widths. A held treatment is drawn once. A repeated mean is evaluated at k without a hazard
product. Tilt baseline averaging by w/E(w) for fixed weights. Use the owner's policy kernel, induced
dose distribution or odds tilt, including its dependence on the observed treatment law.

For fixed plans the usual longitudinal curve is the centered baseline continuation plus the sum
of successive regression innovations weighted by cumulative intervention/observed densities and
inverse retention on the appropriate risk sets. For fixed weights multiply the centered contribution
by w/E(w). See `S/point_survival_common.py:1–19,254–308,360–438`. Use the released estimate's
own curve and interval, including cluster sums and t reference. Verify against independent law
calculations. Do not replace an estimated-law tilt or shift's extra treatment contribution by the
known-plan formula, an SDR pseudo-outcome by a TMLE fluctuation, a G29 stacked score and simulation
contribution by an efficient bound, or a projected point by its unprojected value. The level's error
cannot be recovered from a difference because common drift cancels.

Taking a coordinate of the existing finite stack takes that same coordinate of its influence
curve and remainder. For the ordinary sequential fits the nuisance products must still be negligible
at root independent-unit scale, together with the owner's empirical-process or splitting, overlap,
targeting, model and regularity conditions. No new reduced-index remainder is introduced. No
regularity claim at an isotonic tie, no interval from G50 selection or G65 trimming, and no
general claim for misspecified parametric simulations.

**G51 is exceptional.** `docs/technical-reference/dr-tmle/theorem.md:731–784` gives
D − D_L − D_R − D_A and the linear term left when an estimated index breaks level sets in a
one-wrong branch. G51.estimated measures both nuisance sides consistent under the stated rates.
G51.declared has all mechanisms known, hence zero drift even with a wrong hazard. With only one
consistent side a valid reduction needs the corresponding H1 residual restriction or H2 level-set
preservation and remaining rate conditions. Partial declaration alone is insufficient. Include
the non-H1 diagnostic in §5. No one-wrong estimated-index interval is licensed by this work.
If current support/status cannot express the necessary condition, withhold the new declaration
(experimental, with the precise reason) and route any existing incorrect claim as a bug before
continuing. No new inference status or change to the estimator is authorized.

## 3. Implementation boundary

1. Under `tests/studies/` add `curve_levels` specification, law adapters, primary runners and
   property modules. Freeze explicit records `curve-levels-<design>` with row, owner fit,
   law/size, scenario, full printed name, resolved prefix, visit, cause index, kind, truth,
   nuisance arm, gate and seed namespace. Use a checked-in independent expected set from the
   appendix. Never generate expectations from the new declarations. Use `StudyRecord`
   (`S/evidence/registry.py:124–158,586–594`), registry entries, descriptions, regenerate
   entry points, property failure rules, expected cells, transitive module lists and manifest
   hashes. Commit all harness outputs under `tests/canonical/`, including valid empty equivalence
   files where appropriate. Keep one n per record. No shared change to the verdict engine.
2. Fit all needed horizons together on the original full follow-up. For restricted fits explicitly
   request the union with old horizons in the **study adapter**. Check the resulting key, algorithm,
   warnings, inference status, plans and target names with a live fit. Where joint targeting,
   projection or selection depends on the reported set, also score the missing horizon alone
   where the API permits it, on paired draws. Gate both designs and size for both. Never splice
   two fitted curves. A scope mismatch or an unidentified/degenerate coordinate receives a named
   hold, never a nearby fit's evidence.
3. After registration add the actual companion slug and checks to the affected `long_row` entries
   (e.g. R:6028–6057,6121–6141,6290–6304,8467–8498,9134–9159,9262–9287), keeping qualifiers,
   bounds, kinds and old evidence. Add only earned levels in R:9368–9510. Use maximal contiguous
   covered ranges per descriptor, cause and kind. Split around any unlicensed hole. Keep
   R:5546–5571 restricted calibrations unchanged. Audit each companion fit's bounds against
   R:10485–10494 so no truncation threshold moves.
4. Place primary and property cells once apiece in `U/test_measured_target_inventory.py`,
   matching actual slugs, positive roles and exact names. Include every point-only scenario
   explicitly, including all G65 variants. Index new evidence by study, scenario/cell and target
   to prevent two identical names hiding a red. Extend the reverse check to distinguish a
   scored, explicitly **unlicensed** red from a declaration. Require a unique owner, failed gate,
   recorded reason and absence from matching ranges for each such case. For a study with no
   licensable row use the reasoned, stale-checked mapping at R:10068–10073. Never use a wildcard
   skip or count a reporting-only diagnostic. Existing RED at lines 514–526 stays intact.

## 4. Tests that should fail on the wrong implementation

* Reproduce the finite laws by forward mass propagation independent of the fitted predictions.
  Verify mass conservation, a nonzero hazard and censoring contribution, cause sums plus survival,
  and agreement with the original truths at shared coordinates. Mutate cause order, competing
  survival, at-risk timing, visit, grid width, final-only indexing and a repeated mean read as
  cumulative. Use deliberately unequal probabilities. Reverse a tilt, redraw a held policy,
  use the observed dose in a shifted slot, lose previous treatment or L, and swap rule branches
  after their common prefix. Require a nonzero population discrepancy for each mutation.
* For G15/G31 compare normalized and unweighted truths and a common rescaling of weights. Drop the
  normalization in a mutant. Inject the same positive offset into two estimates and demonstrate
  bias failure despite the unchanged difference. Check the sign against the known risk. Exercise
  nonzero within-cluster covariance, a binding projection, active bounds and trim, differing
  stopping iterations, nonzero G29 Monte Carlo variation, each drift subtraction and a nonzero
  stack weight. Retain an inactive comparison for each. If the owner law cannot expose a branch,
  use a distinct exact witness, never claim the calibration exercised it.
* Add `U/test_curve_levels_design.py` and live fit cases to the support-row fixtures. Test both
  directions from independent expectations through committed artifacts to a real result. Remove
  a boundary and an interior cell, change role, kind, row, truth, plan, pass flag or owner and
  require failure. Replace the newly true negatives at `U/test_measured_target_inventory.py:887–901`
  with removed-evidence mutants. Update `U/test_measured_targets.py:105–131,217–232,664–720,985–1025`
  and `U/test_gformula_rule_support.py:30–40` only for verified changes. Retain wrong-family,
  sparse, truncation, percentile/Wald and unmeasured plan negatives, with an independent mutant
  for every gate. Test the reference table's complete partition (inventory test lines 942–958).
* Compare before/after support records on the full row/plan/visit/cause/kind grid, aliases,
  reversed differences, derived estimates, alternate references, subset horizons and neighboring
  options. Assert an exact label-change allow-list and numerical identity of estimates, curves,
  SEs, intervals and warnings on identical inputs. A measured Wald target also covers the
  no-interval view of that same estimate. Check this explicitly. If any other label changes
  indirectly, block that declaration until isolated. Target these modules, study provenance,
  support rows, truncation, red-owner and evidence tests with required sparse paths. Map new
  modules in `tests/tiers.py` and `tests/docs_map.py`, respect CI budgets and list every shared
  test change with its retained counterexample in the PR. No full local/cloud suite.

## 5. Study design

### 5.1 Records in execution order

Each line specifies the fit source, law, n per replicate and a planning allowance in **core-hours**
per configuration and size. Letters denote waves, not omnibus verdicts. Use the inventory's exact
missing levels in each. The same primary, controls, sizing, comparator and red rules below apply to
every line unless stated. Scenarios sharing n may occupy one record if their gates agree. The
owner's generating parameters, bounds, folds, targeting settings, plan membership and censoring
order are fixed. Rungs are separate records. This is fixed-size calibration, with no rate claim.

| Wave and rows | Law and fitting contract (paths under S/) | n and core-hours |
| --- | --- | --- |
| A G15, G31.weighted and weighted_per_horizon | `point_survival_common.py:171–175,629–652`, `point_survival_properties.py:104–109,164–175,256–299`, `point_survival_curve_properties.py:265–269,302–338`. Five visits, fixed 1 + W1/2, iterated mean, one-step hazard and iterative hazard respectively | 2,000 each, 10 h each |
| A G14.three_arm, G17.three_arm | Same common THREE_ARM with evolving L, three static levels. In sample and five-fold (`canonical_point_survival_crossfit.py:46–49`, `point_survival_crossfit_properties.py:184`) | 2,000 each, 10 h each. Sparse-history companion at 16,000 each, 40 h each |
| A G31.three_arm | `point_survival_curve_properties.py:168–207,305–327` S3 without L, arm0, W1 rule and (1/4, 1/4 + W1/4, 1/2 − W1/4) policy | 2,000, 10 h |
| B G14.continuous_time, end_of_study, competing, G30.competing, G31.competing, G32.competing, G32.survival_per_horizon | Same common scenarios. Grid (0.5,1,2,3), single final mean, two causes or single-cause survival. Preserve the owning mean/hazard algorithm and folds (`point_survival_properties.py:130–164`, `point_survival_hazard_properties.py:95–106`, `point_survival_curve_crossfit_properties.py:49–52`) | 2,000, 15 h |
| B G16, G31.clustered and clustered_per_horizon | Shared baseline within cluster (`src/cleverly/datasets/survival_point.py:465–476`), owner treatment draw, 25 independent clusters × 80, cluster t inference. Also assess 100 clusters × 80 for small-cluster sensitivity | 2,000 and 8,000, 20 h |
| B G11.nodes4, G12.nodes4 | Four-decision censored survival grid. `full_refit_bootstrap_properties.py:64–66,114–132`, `canonical_full_refit_bootstrap.py:69–80`. Markov cell fits, 1/5 folds, Wald only | 2,000, 20 h |
| B G31.isotonic | `point_survival_curve_properties.py:280–302` two-decision discrete law with rule, and `isotonic_binding_properties.py:101` LG2 continuous-baseline design for the two static arms. Retain joint projection and report move frequency and size against raw fits (R:2660–2675) | 2,000, 20 h |
| B G45.mean_model and hazard_model, G55.scaled_var and sample_size survival | `survival_node_bounds_properties.py:76–95,409` owner bounded five-visit law and `_option_stopping_laws.py:25–28,342–374` L4. Preserve actual bound vectors, stopping and widened settings | 2,000, 25 h |
| C G24.survival.cross_fitted and competing | `longitudinal_sdr_properties.py:121–125,530–561` discrete two-node W,L2,A,C laws, five-fold SDR, one and two causes, original rule and static plans | 2,000, 20 h |
| C G29.g3 | `parametric_gformula_laws.py:896–926`, `canonical_parametric_gformula.py:102–126`. Four nodes, continuous baseline, binary covariate and treatment, censoring, two causes, NICE ten simulations with independent simulation stream. Integrate truth separately | 2,000 calibration and 8,000 primary-size confirmation, 60 h |
| C G34.competing | `longitudinal_incremental_dropout_properties.py:124–136,219–235,251–255`, LAW_DC, dropout, two causes, five folds, both tilts and natural course. Preserve rare histories | 96,000, 180 h |
| C G37.bounded, G38.continuous | `ipsi_repeated_properties.py:194–199,334–345` and `sdr_repeated_properties.py:288–291,415,536` repeated CONTINUOUS law, bounded tilt and SDR rule designs respectively | 8,000 and 32,000 respectively, 90 h |
| C G61.cross_fitted, G63.held.cross_fitted and multinode.cross_fitted | `hazard_mtp_properties.py:193–225,312`, `hazard_time_varying_properties.py:142,320`, `canonical_hazard_time_varying_multinode.py:159,404–465`. Gaussian additive shift, held treatment with evolving covariates and three decisions with policy, respectively | 2,000, 50 h |
| C G50.* | `survival_ctmle.py:146–171,280–293,435–449` clipped law. All seven Q-correct scenarios from inventory test lines 79–92, original selection folds, clipped-sum integral with exponent k | 1,000 except or15_qcorrect_n2000 at 2,000, 40 h. Point only |
| C G65.* | `_option_trim_hazard_law.py:27,76,440–449`, `option_ratio_trim_hazard_properties.py:8–29,102`. LH, correct logistic hazard, original trim, never, always, policy 0.7, both walks × both splits | 2,000, 20 h. Point only |
| D G51.* | `survival_dr_tmle_law.py:1–32`, R:8437–8498. L-S observational both correct and randomized declared with wrong hazard, ten folds. Also randomized declared with correct hazard. Integrate survival through k and keep max-iteration warnings | 1,000, 4,000 and 16,000, 150 h each configuration/rung |
| D G68 | `deep_ltmle_crossfit.py:92–98,249–350`, `deep_ltmle_stack.py:115–126,401–445`. Five-node censored nonlinear law, five folds, JS stack and KS declared companion. Jointly integrate W1,W2 and the first k independent normal innovations by Legendre/Hermite quadrature for k=1,2, checking doubling against independent integration | 2,000, 1,600 h combined initially |

Do not pool results across rungs or treat a larger size or known mechanism as rescuing the smaller
or estimated one. For G51 add a distinct non-H1 stress stream at all three sizes, wrong constant
hazard and estimated treatment logit fitted on W1,W2 with an added n^(-0.3) × (W1 − 2 W2)
perturbation transverse to the true treatment index, fitted retention and the owner's guarded fit.
At visit 1 the wrong hazard residual varies along equal treatment-index lines. Check the nonzero
conditional covariance with this perturbation by quadrature before declaration. Compare signed
bias/SD and coverage with all factors known on matched draws, retaining both as **diagnostics**,
3,200 draws per rung, 150 h per rung per arm. No coverage claim or required rejection there.
A vanishing witness requires a design fix. For G68 retain the actual trained network, stack,
mechanism estimation and nuisance-error reporting. KS cannot license JS.

For every adaptive claim include a correctly specified fitted baseline and an adaptive fit in the
rate regime, keeping the owner's declared adaptive/default arm where present. On finite histories
use saturated cells and a cross-validated convex library containing that fit and a pooled regression
where the key permits adaptive fitting. Respect in-sample regularity and fixed score restrictions.
On continuous laws use the owner law's correct conditional specification and a flexible library
including it where allowed. For G68 use fitted logits with the law's actual features for treatment,
retention and terminal hazards and numerically integrated continuation from fitted transitions as
the correctly specified recursion candidate alongside the network. Verify the candidate reaches
the same key. Never silently substitute it for JS. Measure held-out nuisance error against truth,
product errors, clipping and convergence, reported separately. No learner gate or certification.
Each added fit consumes the same per-configuration allowance. Prove its design and size in review.

### 5.2 Cell support and evidence reuse

I inspected both replicate Parquets at the pinned commit under `tests/canonical/` for
`point_survival`, `point_survival_curve`, `point_survival_crossfit` and `deep_ltmle_stack`.
The first two primary files have no weighted or three-arm scenario. The cross-fit three-arm primary
has only levels 0 and 2 at 1 and 3. The relevant properties store scalar differences. The stack's
6,000 primary and 237,600 property rows retain no visit 1/2 level. A cached prediction, a pilot or
subtraction from another estimate cannot fill these gaps. Audit remaining records the same way
before declaration. Use fresh draws for the new gates.

For wave A, enumerate the eight equiprobable W strata and propagate observed mass by arm, L
transition, retention then event (`src/cleverly/datasets/survival_point.py:55–119,159–170,552–586`).
At n=2,000 binary arm expectations are 1,025/975, three-arm 780/600/620. At the last visit the
minimum expected observed full history and minimum expected events over histories are respectively
23.66 and 3.74 weighted-design rows before weighting, 4.72 and 0.48 with evolving L, and 39.01
and 3.46 on S3. Five-fold training reduces the middle pair to 3.78 and 0.38. At 16,000 these
become 30.24 and 3.08 in training. The extra rung tests sparse fitting directly. It does not
replace n=2,000. The design test recomputes these and, for every record, tabulates smallest
training and evaluation risk sets, plan support, retained masses, events per cause, effective
weighted sizes and empty-cell probabilities at every node. Integrate continuous strata over the
actual learner regions or report tail quantiles and minima from reviewed pilot draws. Flag sparse
and zero-variance cases before declaration.

### 5.3 Gates, replication and control power

Each configuration has an independent 1,600-draw primary at the listed n, retaining every
missing level. Use `S/evidence/performance.py:184–205` and `S/evidence/registry.py:35–60`
unchanged. The 99% bias interval must fit ±0.25 empirical SD. For intervals require the primary
coverage floor 0.90 and SE sanity [0.80,1.20]. Independently gate `interval_calibration` with
99% exact coverage interval within [0.92,0.98] and 99% paired-bootstrap mean SE/empirical SD
interval within [0.93,1.07], 10,000 resamples. Keep both efficiency clauses and owner bands
where applicable, e.g. [0.90,1.10] in wave A using exact level SDs, not contrast SDs
(`point_survival_curve_properties.py:237–248`, `point_survival_properties.py:96–97`).
Use actual released endpoints including t critical values. Require all applicable checks together.
For G50/G65 use point-only primary plus independent 1,600-draw bias property. No SE or coverage gate.

For every bias cell shift by +1 independent law SD at that n, requiring the lower standardized
bias bound above +0.25. Use a frozen disjoint pilot SD where no exact spread exists. For each
interval independently challenge SE with 0.70 times reported SE, coverage with endpoints recentered
two law SDs away with original widths, and efficiency with one independent law SD of noise.
Require respectively upper ratio below 0.93, upper coverage below 0.92 and lower empirical efficiency
ratio above the owner's ceiling (without efficiency clause, upper SE ratio below 0.93).
Use `S/evidence/property_verdicts.py:1043–1108,1483–1560` and matching failure rules. Keep the
same target and truth, unique control names and independent random streams. Derived controls
share the positive draw, record this dependence. On clusters also compare IID versus summed
cluster curves on the same sample, retaining the owner's paired check where claimed (lines 194–208).
Test its power separately using pilot discordances. Never assume a difference in coverage for an
arm with negligible correlation. No new claim of a cluster gain where the law lacks one.

**Planning calculation, reproducible before a fit.** Let s = 1/sqrt(2(R−1)). For normal errors
with stable SE, approximate log(mean SE / empirical SD) as normal with SD s. The miss probability
for a 99% interval inside [l,u] at ratio one is
Φ(log(l)/s + 2.576) + Φ(−log(u)/s + 2.576). Sum Bin(R,0.95) outside the accepted integer counts
from the two exact 0.005 tails for coverage. Add misses even for shared draws. These projections
are not a bootstrap guarantee.

| R | accepted covered count | SE miss | exact coverage miss | lower projected joint pass, 51 levels (two clauses) |
| --- | --- | --- | --- | --- |
| 3,200 | 2,984–3,114 | 0.002907 | 0.00000620 | 0.8514 |
| 3,600 | 3,354–3,504 | 0.000949 | 0.000000656 | 0.9515 |
| 4,000 | 3,724–3,895 | 0.000302 | 0.000000069 | 0.9845 |
| 4,800 | 4,465–4,677 | 0.0000283 | 0.00000000104 | 0.9985 |

Budget initially at **4,800** for the whole program. Even 800 interval cells then project at
least 0.9773 jointly for these two clauses. At R=1,600 the normal bias margin has 10 SDs of
Monte Carlo precision at zero (pass ≈ 2Φ(10−2.576)−1), and the primary ratio miss is below
10^−12 by the same approximation. The exact primary floor misses with probability below 10^−6
at nominal coverage (invert the 0.005 upper tail at 0.90). At R=4,800 the empirical efficiency
ratio miss at [0.90,1.10] is below 10^−10, with the reported SD fixed at target. In this model
the shrunken ratio is 0.70, noise inflates spread by √2, shifted coverage is
Φ(−0.04)−Φ(−3.96) ≈ 0.484. Each control has power >0.999999 by the same tail calculations,
including the bias control at R=1,600. Even allowing 10 such one-in-a-million misses per level
gives >0.969 jointly at 800. These are planning sensitivities only. Count multiple arms, sizes,
horizon variants and every gate explicitly before locking R.

Run reviewed pilots of 400 independent draws per fit, extend to 1,600 on a plug-in pass below
0.90, and diagnose confirmed departures before declaration. Preserve vectors of errors, SEs,
coverage, failures and paired controls per draw. Recompute the actual Student bias, exact coverage,
bootstrap ratio, efficiency and paired-gain rules using joint pilot resampling with independent
draws across streams and common indices within a fit. Assess centered-at-target and predictive
laws including dispersion, tail behavior, random SEs and bootstrap endpoint uncertainty. Freeze
a deterministic sizing table, seeds and reproduction script. Use at least 10,000 joint design
trials at the chosen size, independent validation streams for the chosen R and simultaneous
one-sided 99% Monte Carlo lower bounds for acceptance. Keep expensive simulation off CI. A fast
design test recomputes tail calculations, counts and bounds from frozen inputs.

Select the smallest multiple of 400 meeting the pooled predictive 0.95 calibration-family rule,
≥0.90 per calibration cell and ≥0.90 jointly across **all** gates including controls, primaries,
variants and rungs. If pilot uncertainty precludes predictive sizing apply the at-target fallback
in guide/studies.md:306–319 with extended pilots. Increase planned primary or property R before
declaration as needed. Verify the whole program by summing study miss bounds or simulating jointly.
Any predicted real shortfall remains gated. Obtain design-review agreement on diagnosis and owner,
publish probabilities with and without those cells and require the latter to reach 0.90. Do not
queue from this normal approximation alone. No type-I, rejection-power, convergence or efficiency
extension is claimed.

### 5.4 Operations and spending

Use unique nonzero roots and fixed-length stream keys for pilot, sizing, primary, properties,
controls, folds, network, resampling and diagnostics. Audit collisions including zero padding.
Keep derived controls indexed by replicate through failures. Require complete provenance, exact
row counts, finite values and the owner's failure accounting. No redrawing, dropping warnings,
conditional survivor coverage or imputing a withheld interval. A failed fit outside a declared
accounting rule blocks registration.

Wave A has 30 weighted, 9 G14, 3 G17 and 9 G31 three-arm levels. At 400 + 1,600 + 4,800 draws
the six base fits cost 40,800 fit calls, plus 13,600 for the two sparse companions. With a planning
allowance of 5 and 20 CPU-seconds per call respectively this is 56.7 + 75.6 core-hours.
At six effective workers and one hour setup per VM, three 9-hour reservations would cost at most
USD 3.51 by the launcher's accounting. This example excludes pilot extensions, extra nuisance
arms, sizing and summary work. Repeat the calculation per actual arm and stage. The allowances
in §5.1 are provisional, not measured throughput or approval to spend.

G68 is much larger. In the first 40 committed draws
(`tests/canonical/deep_ltmle_stack/pilot/n2000/part-r000000.csv.gz`), JI averaged 742.12 s
including training, JS 0.496 and KS 0.502 s reusing those networks
(`S/deep_ltmle_stack_pilot.py:110–128`). Do not cost the stack at half a second. A shared-training
budget at 6,800 draws is about 1,404 core-hours before extra horizon fits and summaries, or
about USD 30.42 at six effective workers before setup. This exceeds a USD 23.31 remaining-month
illustration. Measure the widened design afresh. Stage it over available months. Neither a
cache reuse claim across incompatible fits nor smaller R solves a budget constraint.

All expensive work including pilots, sizing simulations and summaries goes to GCP Spot through
plans `tools/study_vm.py` only. Follow `guide/study-vm.md:23–72`. Preview against live shared
Pacific-month ledger and private billing, USD 50 total before credits, current launcher rate,
available slots, setup/upload rounding, preemption reserve and stop signal. At most three
8-vCPU machines, 1–12 h each. First time a small reviewed shard, measure successful fits/hour,
peak memory, summary cost and projected time to pushed results per design. Replace allowances
before full reservation. Stop or split waves at the cap. Never move work to a different machine,
lower precision or expose private settings. No reservation in planning.

Every pilot, smoke, diagnosis and declared run requires its own applicable clean pre-run design
review and a separate mechanical run-only brief per guide/studies.md:34–87. Pin pushed commit,
sparse paths, commands, shard ranges, single-thread BLAS, empty outputs, external logs, time
limits, merge owner, snapshots at least hourly (half-hourly over six hours), verified recovery,
checkpoint and partial-result pushes, final upload and deletion. Require foreground sleep/check
polling every few minutes throughout, no ending mid-run, resume after restart. Smoke at least two
draws per group. Require identical serial/sharded keys, complete joins and a tested resume.

### 5.5 Reading and comparator

Freeze gated positives and controls before certification. Diagnose every red before disposition.
A calibration miss is finite-sample only if its 99% ratio interval contains 1, the coverage upper
endpoint reaches 0.95 and investigation finds no defect. No automatic conservative reading.
Check paired fresh diagnostic seeds, exact construction, learner errors, stopping, folds, scaling,
tails and larger rungs. Confirm undercoverage on ≥3,000 disjoint draws before describing it.
Fix a real defect first with reviewed scope and a fresh reasoned declaration for invalidated cells.
Never move a threshold, select a favorable arm, add post-verdict draws or rerun for a better result.

A fully passing target earns its level. A verified finite-sample miss may be stated with the actual
cell, shortfall and named roadmap owner under reporting, with no green calibration claim. Otherwise
leave the level experimental, naming the reason, failed instrument and owner in the disposition
table. A failed control, unresolved bias, nonidentification, missing interval or incompatible key
blocks that claim. Preserve G15, G17.three_arm, G34.competing and G68 adverse evidence even if
the new levels pass. No budget-only omissions are proposed. Close only when every inventory
level has a documented disposition and the exact change-set check passes.

These studies test calibration against intervened truth. No external reference is necessary for
this claim. Retain existing paired evidence within its original scope. For overlapping comparator
extensions use the owner's pinned adapters only where the target and fit match, including
survtmle 1.1.1 (G14/G30 binary competing), tmle3 ed72f8a (eligible whole-curve binary hazard)
and lmtp 1.5.4 with ife 0.2.3 (eligible SDR), respecting differences in fluctuation and supported
plans (`docs/development/method-benchmarking.md:319,338–345`). Record matched pending work
through pending_reference and pending_reason, label “Python property evidence, with comparator
runs pending” and run separately later. Otherwise state the reason for no reference. No implied
parity, invented comparator or R blocker.

## 6. Plots and assessment

No new class, fitted method, engine, estimand, family, target option or support-key value.
Every public plot, refutation, validation and sensitivity operation retains its capability and
existing refusal text. Dispatch still receives the same result type, numerical fields, curves,
interval availability and configuration. Only a displayed support annotation for an earned level
may change. Check the existing sweep and plot result matrix plus a displayed example. No new
KINDS, matrix rows or exemptions.

## 7. Documentation

Update `docs/technical-reference/longitudinal-tmle.md:2328–2329` and surrounding examples,
`technical-reference/evidence.md`, generated validation grid, method-evidence index and
`method-evidence/curve-levels-<design>.md` per record under technical-reference. Cross-link
owner pages by inventory slug where scope statements change. Reconcile `dr-tmle/theorem.md`,
`collaborative-tmle.md`, `user-guide/longitudinal.md` and `user-guide/survival-fitting.md`
where they describe measured horizons. Record law, n, arms, gate, owner, limitations, learner
validation responsibility and uncovered targets. Generate tables with tests.studies.evidence.document
and bind numbers to artifacts. No X316 item was found in docs/roadmap.md. Add named Red-cell
owners as required and preserve existing ones. Run docs impact after each final sync, account
for each finding and build docs with warnings fatal.

## 8. Order and dependencies

Land this revision through the plans process, review in fresh context and remediate until clean.
Reconcile the appendix against the then-current X221 declarations. Implement A first and validate
the shared adapter, then B, C and D in the order above, decoupling the slow fits. For each wave
review implementation and the design independently, review pilot findings, lock declaration,
certify once, diagnose, register and verify the label diff. Preserve completed waves and open
questions in the handoff. No library PR until the relevant Python evidence passes and is committed,
all shortfalls are reviewed and docs are current. No dependency on extending other end-of-study rows.

## 9. Open decisions

* **Should differences move?** No. The appendix lists them for audit. Acceptance protects every
  other label and a level does not establish the covariance of two errors.
* **What if a restricted horizon cannot be fitted?** Name the specific coordinate, reproduce the
  refusal or degeneracy and leave it unmeasured. A missing old artifact alone is no reason to stop.
* **Final budgets and counts?** Adopt the measured and reviewed joint design in §5. Until it
  exists these are planning estimates. Reserve only a wave that fits the live shared balance.
