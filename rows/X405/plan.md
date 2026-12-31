# X405 | Reading an interval that the fit withheld
Rev 1, 2026-12-30

## 0. Sources read

All library anchors are at cleverly-tmle 0f6148ebcd62b9615b0c5da8c463ae10797f7b71.
Study filenames and evidence/ paths are relative to `tests/studies/`.
F means learned-rule-fold-covariance, R means learned-rule-optimal-regret.

- Row scope, progress, log and position flags. Guide early-challenge (four questions),
  science (natural extensions, nuisance standard, remainder), studies (Red cells through
  Design rules), step-prompts §1. CLAUDE.md:12 and :28 cover saved artifacts and checks.
- docs/architecture-invariants.md:33,544 on independent evidence and fold evaluation,
  docs/roadmap.md:228,367 on eligibility and completion, docs/development/contributing.md:152,
  docs/development/testing-strategy.md:140,187,293 on checks and budgets,
  docs/development/method-benchmarking.md:686 on reruns.
- learned_rule_fold_covariance.py:1-45 and learned_rule_optimal_regret.py:1-48
  give the questions, absence of comparators, red policies and label exclusions.
  tests/canonical/recorded-before.md:253-254 records X337 and both earlier results.
  src/cleverly/_inference_status.py:2242 and src/cleverly/inference/influence.py:3298
  distinguish a withheld interval from a numeric plug-in diagnostic.
- evidence/schema.py:54,159-181 reads the plug-in fields and already scores two
  missing primary limits as a miss. evidence/replication.py:153-209,878,1068-1101
  checks raw rows before publication. No literature result is needed.

## 1. Scope and reproduction

Keep S3 for the two live failures in scope. Zero ordinary fits call either reader. No public
number, interval, label, warning, keyword or refusal changes. No study runs again,
no historical file is regenerated and no gate, sample size, seed, law or learner changes.

Run probes from the directory containing both repositories with tmle/src and tmle first
on the Python path, bytecode disabled and numerical threads set to one. In probes/reproduce.py
the three refuter workers already return 5, 2 and 17 rows on trial zero (L1, PJ1, I2-F).
Stop that repair. X368 (af3fcc3d4) already calls evidence/replication.py:133-145
from refuter_calibration_longitudinal_properties.py:149,
refuter_calibration_band_properties.py:149 and refuter_sampled_properties.py:243.
Keep the sorted-set encoder there. Other unsupported values still raise TypeError.

A user's `report.configuration` raises AttributeError. Neither RefutationResult nor
its test holds that field (src/cleverly/validation/refute.py:492,754,4598).
It belongs here to a study Trial (refuter_calibration_longitudinal.py:651-672).
Even an empty frozenset in asdict of the private FitConfiguration fails raw JSON.
probes/observed.py verified both facts, [] and ["outcome", "treatment"], stable
hashes and same-version pickle equality. Preserve the frozen domain object and all
saved formats. No generic JSON contract for private fields such as infinite width
(src/cleverly/validation/_interpretation.py:201-249).

Both live failures raise "a non-finite estimate or standard error (rule L4)".
F no_effect_500_rows 198 and R small_constant_effect 16 return experimental points
0.488519 and 0.559146, ConvergenceWarning and no interval. Plug-in SEs 0.034014
and 0.022701 are finite. A user gets no inferential SE or p-value here.
76/5,390 sampled F keys have a flag (1.41%), R’s note says 4/328, our prefix gives 3/328.
These are purposefully selected settings. They give no general user incidence.

## 2. Rule and justification

F asks how often the procedure covers its own fitted rules' value, including under
each composition. Its target averages the law's mean under each fold rule with
recorded fold weights, then averages splits, subtracting the static value for a
contrast. R asks how often the regret-adjusted procedure covers the fixed optimal
value, including how far it falls short when the rule is wrong. Treat where the
true blip is positive. Preserve contrast order. Both are repeated-sampling questions
over the declared draws. Conditioning on successful issuance selects on the same
outcomes that drive separation. In R it can hide the very failures the limits
cells measure. Neither declaration conditions entry on seeing an interval.

For **both**, record success iff this parameter delivered an interval containing
its target. Let N be the number of fitted readings of this cell, W the number
withheld and H the shown hits. Score H/N. Also report W, N and H/(N−W)
(undefined when W=N). Keep actual failed fits separate under the existing bound
and worst-case accounting. Never redraw, drop a sibling, charge withholding
as a failure, replace an interval by the point, or gate on H/(N−W).

1. Run the same fit, rule reconstruction, truth checks, folds check and R allowance
   check. Read psi and reported_inference once for the original reading. Require
   finite truth(s), point and nonnegative finite raw plug-in SE. If inference equals
   SEPARATED_SCORE_STATUS, require **both** endpoints NaN and set withheld=1.
   Otherwise require finite ordered ends and set withheld=0. Fail closed with the
   existing L4 RuntimeError on inconsistent numbers. Preserve all existing errors
   for missing components and all upstream guard behavior. No warning-based trigger.
2. Keep the original estimate, diagnostic SE, transfers, allowance and truth. Keep
   the 1e−12 storage floor, copied classification and 1e−9 property inclusion
   tolerance, with withholding taking precedence over copying. Primaries retain
   exact inclusive endpoint comparisons. Missing ends remain NaN. Write numeric
   withheld before row validation. A withheld row gets covered=0 and, on properties,
   rejected=0 (no test delivered). All finite diagnostic SEs still enter the existing
   ratios, on the same draws as the errors. Describe them as plug-in diagnostics.
3. Apply independently to each returned value, direct contrast and contrast call.
   F joint coverage requires every participating value shown and the existing
   Šidák check true. Duplicate that bit on the same value rows as today.
   F curve-only and squared-transfer controls inherit the source mask. Force a miss
   on withheld sources even when a symmetric reconstruction or copied shortcut
   would cover. Keep the alternative SE calculation. R without-allowance, learned
   truth and wrong-side readings likewise score zero on withheld sources. On shown
   sources retain their existing intervals and target comparisons. No synthetic
   rejection or coverage credit. If suppression alone could explain a red-side
   control's apparent success, flag it in diagnosis by also reporting its shown
   result. Do not change its verdict formula.
4. In R count missed_above and missed_below only for shown misses, divided by N,
   using the existing truth versus point direction. W/N is a separate category.
   Keep the settled subset definition, counting withheld as misses within it.
   F curve_coverage also takes zero on withheld. No denominator changes for any
   other existing statistic. For N=0 leave existing failure handling in charge.

Identification is unchanged. Both laws integrate known conditional means against
their declared covariate distributions. No estimating equation, influence curve,
targeting safeguard or remainder changes. The new statistic is the mean of a
binary event with the exact identity H/N = (1−W/N) H/(N−W) when W<N.
No estimated index, linear nuisance remainder, new interval or limit theorem enters.
No support decision depends on learner choice.

## 2a. Early challenge

1. **Can it work?** Before designing downstream edits, probes/oracle.py joined
   committed hits to the screen. An oracle putting truth in every *issued* interval
   keeps all safeguards. For fold targeting it gets at most 564/600, 34 more than
   530, against 22 needed for a .92 point rate. Even its exact 99% lower end
   is .910515 on this prefix. No scoring repair can guarantee green. The required
   accuracy is zero disagreement with the truth-membership event. On the 564
   issued draws keep all 530 hits, on the other 36 remove precisely 33 old hits.
   The guard achieves this without inventing any endpoint.
2. **Routes.** probes/attack.py and prototype.py exercise weighted fits (one zero
   weight still checks 2,000 rows), 200 clusters, five splits, level-specific
   fits, fold targeting, refitted rules and computed contrasts. Check the same
   routes in §4. Units are the declared independent sample or cluster for fitting,
   one replicate per cell for scoring. Never weight hits by rows, repeats, levels
   or cluster size. All-one Y and one surviving baseline stratum raised DataError
   before reading. Other empty or unconverged fits keep the existing failure path.
   Stored results, rescaling and refutation refits are untouched. See §3 for
   primary, shard, pilot, summary and checkpoint paths.
3. **Hardest three.** F strata 13 withheld only the three w2_0 readings, leaving
   six hits in nine. F levels 39 withheld z0 only, leaving three hits in six after
   4,000 rule checks. F 500-row draw 198 suppressed three direct readings and
   both computed contrasts, yet the known zero arm kept [0.361864, 0.482671].
   Its finite plug-in SE for the learned value would let a symmetric fallback
   fabricate an interval. Both computed calls were checked even though this
   setting does not publish call rows. All three retained one solver warning.
4. **Stop** if a shown result changes, any malformed case becomes a miss, a
   withheld case disappears as a failed fit, the historical summaries change,
   or an ordinary label or interval would have to be removed. Return the conflict
   for independent challenge. A low measured coverage is evidence to retain.

## 3. Code

- Put a private shared reader in _learned_rule_fold_covariance_law.py:576-605.
  Return (point, raw_se, low, high, withheld) following §2. Add a final bool
  withheld=False to each frozen Reading. Have reading use the helper, and
  Measured.jointly_covered (:632) check the value masks. Keep measured (:647)
  and the target refits (:464-535). _learned_rule_optimal_regret_law.py:32,253-291,315
  already imports the first module. Call the same helper after checking regret
  and folds. Short circuit all four containment flags on withholding.
- learned_rule_fold_covariance.py:220-224,275-299,315-376 and
  learned_rule_optimal_regret.py:147-158,210-232,248-320: declare the future
  reading in module prose and CONFIGURATION. Append withheld to HARNESS_COLUMNS,
  populate int(item.withheld) in harness_columns. This feeds _primary and
  extra_artifacts. Preserve the shared primary columns, persist the flag in the
  harness, leave both missing limits in the primary table. Verify the flag before
  projection onto the shared schema. Keep every seed and checkpoint key.
- learned_rule_fold_covariance_properties.py:48-56,126-194,212-245,269-299
  and learned_rule_optimal_regret_properties.py:47-80,147-180,198-230,250-307:
  inherit the column through ROW_COLUMNS. Override control_row's symmetric
  defaults **last** in both local row functions (evidence/properties.py:641-687).
  Keep R ci_upper missing for withheld. Route full runs, shards and pilots through
  the same draw_rows. Preserve pilot files and existing pilot subsets
  (learned_rule_fold_covariance_pilot.py:129-163, learned_rule_optimal_regret_pilot.py:123-159).
  Use fresh output and checkpoint directories on any later authorized run.
- When rows contain withheld, require 0/1 with no gaps and zero covered/rejected
  for withheld. Reject inconsistent upper limits on R. Append withheld_count
  and shown_coverage to summary extras only for these rows, populated in describe.
  Use the existing cell replicate count for N. Missing column on historical
  tables leaves their entire column set and arithmetic intact. Gate through
  unchanged row_passes, ratio_columns, failure clauses and exact binomial intervals
  (evidence/properties.py:1036, evidence/property_verdicts.py:380,1295,2435).
  Require the column on new worker outputs before concatenation. Never infer a
  missing flag from copied, solver_warnings, coverage, CI width or replicate ID.
- No change to src, shared schemas, failure classification, registration lists,
  study hashes, historical evidence or refuter writers. Read §4 for CI changes.

## 4. Tests

Extend tests/unit/test_learned_rule_fold_covariance_design.py:164,235 and
tests/unit/test_learned_rule_optimal_regret_design.py:172,224 in their existing
tier (tests/tiers.py:246,255). Use exact event witnesses independent of the helper.

- Construct three readings of truth .5, one shown [.4,.6], one shown [.6,.8]
  and one separated with point .5 and finite SE .01. Expect 1/3, W=1,
  shown 1/2. The last would cover with a symmetric fallback. All withheld
  gives 0 and undefined shown coverage. Test exact endpoints, zero-width copy
  at zero and truth 2e−9 outside it, swapped allowance, reversed contrast and
  a truth reached only by the correct asymmetric end. Check both controls,
  warning counts and unchanged diagnostic SEs. A held truth below the point
  must not increment missed_below. Test the joint mask even when every synthetic
  symmetric band covers. A held contrast alone cannot suppress joint values.
- Mutate one end to NaN, both to infinity, invert ends, change the status,
  attach finite ends to separation, remove folds or regret, inject NaN truth,
  nonfinite point or negative/NaN SE. Require errors. Exercise a shown warning
  and separation without a warning. Preserve ordinary failure-bound tests.
- Run the §1 keys through _fit with the real requested count, plus §2a mixed
  examples, R reversed, weights, clusters and five splits at index zero.
  Assert the incidence per parameter, including the independently built calls
  in F constant_effect 99465. Use the study's suffix resolution and stream_seed
  (evidence/seeds.py:58, _learned_rule_law.py:716). Never select on observed pass.
  Feed a mixed fixture through shard concatenation and each primary via a fixed
  measured result. Check invalid_rows and schema.validate_replicates, checkpoint
  round trip, per-key membership, numeric flags and exact failure counts.
  Recompute old summaries from committed rows and compare with existing tests.
  Flip a flag on a covered row and drop a worker column to prove detection.
- Keep tests/unit/test_refuter_calibration_point_design.py:217 for serialization.
  Exercise each JSON worker, checking parsed arrays, same per-cell configuration
  and the existing rejection of inconsistent configurations. A mutation to raw
  json.dumps must fail even for an empty set. No assertion about a missing API.

### Registry smoke and budget

Add tests/unit/test_property_runner_smoke.py to ONCE (tests/tiers.py:77).
Its subject is executable declarations. Parameterize by registered() slug, one
ungrouped test per record, using record.properties() lazily. No static scan or
copied list. See [individual seconds](probes/runners.csv) and probes/collect.py.
Use n_jobs=1, one numerical thread and no checkpoints. In generate_property_rows
pass cap, budget or replicates=1 where supported, preferring budget over replicates.
Use budget=2 for multi-arm-drtmle-foldwise (minimum batch), still fit one key.
Temporarily intercept evidence/replication.py:580 at the call from :1605.
Invoke draw then the supplied wrapped fit_one on the first key, require nonempty
rows, validate(value) is None, then unwind immediately by private sentinel.
Fail on other errors or absent invocation. Restore on exit. This exercises :1068
cell identity and :1089 row checks, not aggregation or every rare failure.
Use the first status key for learner-assessment point and dose, first direct key
for families and longitudinal (probes/timing.py). Special adapters in probes/adapters.py:
three shard-only records use first key_rows with one property draw
(few_cluster_point_estimands.py:942, few_cluster_longitudinal_designs.py:873,
few_cluster_longitudinal_msm.py:288). Require rows and no losses. Reassignment
uses run_sample on arm zero then _reading_rows (:757 of learner_assessment_reassignment.py,
:130 of its properties module). For zero-cell declarations require empty output,
also fit survival_ctmle_properties.py:49 first reported key. Fail on unknown adapters.

249 local cases including 12 empty and the correction below took 1,117 CPU seconds
(.310 h), maximum 182.49 wall seconds. F/R cost 5.67/1.58 CPU seconds, longitudinal,
band and sampled 7.63/6.77/6.84. No CI exception. Retain the 1,500 s per-unit cap
(tests/ci-budget.json:17) and 1.5 GiB rise check. Measure both on CI before merge.
Run deep-ltmle-stack separately with torch marker, tests/unit/_torch_support.py:19
and budget=1 through the full generator (deep_ltmle_stack_properties.py:373-409).
No local torch. Historical four-worker pilot proxy 158–960 core-seconds per draw
(jobs × seconds / draws, tests/canonical/deep_ltmle_stack/pilot/n2000/provenance.json:1,
includes extra arm J, deep_ltmle_stack.py:190). Verify within cap and 60-minute job
(.github/workflows/ci.yml:373-388). If too slow split by arm on that same draw.

The sweep adds one prerequisite under the science rule on incidental defects.
few_cluster_arm_means_ltmle.py:212 bypasses the study
helper at few_cluster_floor_ltmle.py:290. Apply @few_folds_allowed() from
fold_floor.py:19 to fit_estimates only (provenance exemption, evidence/study_imports.py:28). probes/four.py restores both J=4 trial zeros
(15 rows each), leaves J=5 at .363693/.397082 and restores the public floor.
30/540 cells, 180,000 rows by properties.csv (collect.py). Large rows absent.
No changed scientific claim or rerun. Keep the J=4 smoke, no suite-wide relaxation.

## 5. Studies and sensitivity

probes/register.py maps evidence/registry.py:228-233,598-610 to probes/registry.csv.
It streams the five pairs of committed tables. Primary and property counts follow.
The only new read branch requires an actual separation status and absent limits.
No historical property table of F or R contains a withholding field. Both primary
files have complete ends. Old summaries take the unchanged path. There are **two
future reader changes, zero historical verdict changes, zero reruns**.

| Study | Primary | Properties | Disposition |
| --- | ---: | ---: | --- |
| refuter-calibration-longitudinal | 2,000 | 5,350 | unchanged encoder |
| refuter-calibration-band | 1,000 | 500 | unchanged encoder |
| refuter-sampled | 1,000 | 61,300 | unchanged encoder |
| F | 2,000 | 1,728,000 | stands, earlier interval |
| R | 2,000 | 180,000 | stands, earlier interval |

The other 245 lack large property files here. Their declared modules do not reach
the F/R readers. No claim of a numerical replay for them. See §4 for the separate
runner issue. probes/cells.csv lists every F and R cell and counts keys probed
in its setting, including sibling outputs. Zero means unprobed, including both
primaries. No floor depends on F or R.

Both laws have uniform W1 on [−1,1], binary W2, optional normal noise,
Bernoulli treatment and logistic outcome with predictor .2 + .5 W1 − .3 W2
+ A b(W1), plus declared level or cluster effects. Keep known mechanisms except
F estimated_mechanism, and exact-law quadrature. See _learned_rule_fold_covariance_law.py:287-388,
_learned_rule_optimal_regret_law.py:1-17,178-196. F keeps the curve-only undercoverage
and squared-transfers excess-SE controls. R retains absent and reversed allowance
controls. No new comparator, claim, study, power calculation or sizing. Keep
the ladders and replication maps verbatim (F 2,000–100,000, R 2,000–8,000,
2,000 primaries each), existing joint design checks and failure bounds.
No additional seeds. Study CPU-hours 0, no study shards.

### What the two denominators do

probes/oracle.py maps zero-based positions by cumulative **full** PROPERTY_DRAWS
lengths, joins by setting and replicate, groups by property and cell, and subtracts
only old hits now masked. The flags mark draws, with no target ID. First apply
a flag to every sibling as a sensitivity analysis (screen.csv), then replace it
with actual masks on all 76 flagged keys (per-tag.csv). Assume unflagged readings
shown and retain the committed coverage of every shown interval. No replay of
their endpoints or SE ratios is implied.

| F value | W by draw | H/N by draw | Shown by draw | W by target | H/N by target | Shown by target |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fold_targeting | 36 | 530/600 = .8833 | .9397 | 36 | .8833 | .9397 |
| levels z0 | 12 | 549/600 = .9150 | .9337 | 8 | .9217 | .9341 |
| levels z1 | 12 | 562/600 = .9367 | .9558 | 4 | .9500 | .9564 |
| strata pooled | 9 | 557/600 = .9283 | .9425 | 2 | .9400 | .9431 |
| strata W2=0 | 9 | 549/600 = .9150 | .9289 | 6 | .9200 | .9293 |
| strata W2=1 | 9 | 558/600 = .9300 | .9442 | 3 | .9400 | .9447 |
| no_effect_500_rows | 19 | 2152/2300 = .9357 | .9434 | 19 | .9357 | .9434 |

**Fold targeting falls below .92.** The blanket mask also puts z0 and W2=0
below it. That mask discards real intervals. Only eight z0 and four z1 fits are
withheld. Two strata draws affect more than one value. F constant_effect 99465
also withheld all three on an enriched search. Do not estimate its rate from that
search or add it to the 100 screened keys.

The formal floor reads the exact two-sided 99% **lower endpoint**. At 600 draws
even .9397 among shown fold-targeting intervals has lower end .9091. For scale,
probes/projection.py starts from the committed full hit count and subtracts
round(R × masked old hits / prefix size), reducing the conditional denominator
by round(R × W / prefix size). Use evidence/inference.py:126. The projected
lower ends (all / shown) at the fixed declared sizes are

| F value | R draws | Draw mask | Target mask |
| --- | ---: | ---: | ---: |
| fold_targeting | 40,000 | .8794 / .9367 | .8794 / .9367 |
| levels z0 | 8,000 | .9157 / .9354 | .9226 / .9358 |
| levels z1 | 8,000 | .9170 / .9367 | .9310 / .9376 |
| strata pooled | 12,000 | .9163 / .9309 | .9285 / .9317 |
| strata W2=0 | 12,000 | .9114 / .9259 | .9166 / .9263 |
| strata W2=1 | 12,000 | .9094 / .9238 | .9197 / .9245 |
| no_effect_500_rows | 30,000 | .9284 / .9364 | .9284 / .9364 |

These are scenarios, not confidence bounds for future performance. The projection
ignores uncertainty in the loss rate. See projection.csv also for both 500-row
contrasts. No formal red verdict or undercoverage claim from a short prefix.

R's historical note gives 4/328 without IDs. probes/extremes.py found **3/328**
on indices 0–327 here (16, 77, 195), all three parameters on each. The committed
hits remaining for value, none and all are 296, 292 and 317. Dividing by 328 gives
.9024, .8902, .9665 and by 325 gives .9108, .8985, .9754. These are regret_limits
diagnostics. Neither reading changes a verdict. Never hard-code this frequency.

### Red readings and labels

Keep the priority and red dispositions in the declarations cited in §0. Diagnose
first. F composition coverage red keeps the term and names the composition with
its numbers. Contrast calls and 500 rows retain their specific caveats. Primary
or 2,000-row unsettled coverage red blocks the term. Respect the separate ratio,
bias, settled and necessity stops. R necessity red voids the evidence, primary
coverage or the 2- or 20-covariate floor red blocks the allowance. Keep the
diagnosis and reporting cases in learned_rule_optimal_regret.py:37-48. Never waive a failed gate. For future
calibration reds require the guide's 99% ratio interval containing 1, coverage
upper end ≥.95 and no defect before reporting with an owner. No conservative
exception here. Confirm undercoverage on ≥3,000 disjoint draws before narration.
A defect needs diagnosis and a fresh declaration under the rerun rules.

**Zero supported labels at risk.** P11 and P12 have no support row
(src/cleverly/_support_families/_tmle.py:577-587, _exempt.py:267,297
in that directory, src/cleverly/_support.py:4817-4827). Both stay experimental.
The sentence about losing a support row in learned_rule_fold_covariance_properties.py:301-309
is stale. Correct its docstring to the composition diagnostic rule. Preserve the
upper-end test and output. Its only caller is tests/unit/test_learned_rule_fold_covariance_design.py:278.
There is no supported-label choice to assume.

## 6. Plots and assessment

No new result class, fitted method, engine, target family, estimand, support key,
KINDS or plot matrix entry. All plotting, validation, sensitivity and refutation
operations read the unchanged fitted objects. None consumes these study-only rows.

## 7. Documentation

Update docs/technical-reference/point-treatment-tmle.md:2290-2315,3159 to date the
published numbers to their runs and explain the prospective reading, without
presenting a projection as validation. Amend the runner-stop sentences only in
tests/canonical/recorded-before.md:253-254, preserving historical facts and hashes.
Leave the generated method-evidence pages and manifests intact. On a future run
show the new counts and conditional rate alongside the gate in both study reports
(evidence/document.py:1599-1612). No X405 entry in docs/roadmap.md to remove.

## 8. Order and dependencies

Independent challenge before code. Rechallenge any rule change. Start with the
failing seeded tests, implement both readers and their row plumbing, add the
registry smoke and documentation, then check reference summaries, failure
accounting, design and tier tests. Use a full checkout for the fast suite, run
static, Ruff, mypy, documentation impact and strict docs build. Obtain independent
finished review. No release dependency on a new evidence run.

## 9. Open questions

- Include the additional J=4 fix? Yes, confined to that study worker as in §4.
- Which denominator? Use delivered coverage for both. Conditional coverage alone
  would hide the 6% nonissuance in fold targeting. Keep both visible.
- Is a label decision needed? No. Preserve both experimental labels.
- What explains the fourth R case? Its key is unavailable. Keep the historical
  count attributed to that screen and the three verified cases as regression inputs.
