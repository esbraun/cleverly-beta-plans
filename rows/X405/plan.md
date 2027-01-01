# X405 | When the fit withholds an interval
Rev 2, 2027-01-01. Ready to build. S3.

## 1. Scope

Base ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Under tests/studies,
F denotes learned_rule_fold_covariance and R learned_rule_optimal_regret.
Use each stem for the declaration, _properties and _pilot, and prefix an
underscore for its _law module. Keep all laws, targets, learners, folds,
draw maps, sizes, streams, seeds, suffixes, checkpoints, margins and red
policies. No src changes, registration changes, reruns or historical rewrites.

The rev 1 probes found two L4 stops. F no_effect_500_rows 198 and R
small_constant_effect 16 returned points .488519 and .559146 with finite
plug-in SEs .034014 and .022701 but no interval. No ordinary fit calls these
readers. Preserve public results, warning counts, refusal paths and formats.

X368 already fixed the three JSON paths. Keep evidence/replication.py's
configuration_json and the refuter writers. The configuration belongs to
the study Trial. Neither the public refutation nor its test promises one.
Keep the frozen configuration and the TypeError for unsupported objects.

## 2. What each decision measures

F integrates the law under the refitted fold rules with the recorded fold
weights, then averages splits. R targets the optimal rule treating positive
blips. Preserve exact quadrature, static comparisons and contrast order.
A floor asks how often the procedure delivers a covering interval. A ceiling
or undercoverage control asks about widths among intervals actually shown.
Counting silence as evidence of narrowness rewards withholding.

For each parameter and cell let N be requests, L recorded losses, M=N-L
successful fits, W withheld among M, S=M-W shown, H shown hits. Each key
counts once. Let C(h,n) be evidence/inference.clopper_pearson at .99,
two-sided. With no losses use D=C(H,N) and U=C(H,N-W).

| Reading | Required result |
| --- | --- |
| Both primaries | D.low >= .90, bias interval within ±.25 error SD and SE ratio interval within [.80,1.20] |
| F settled_calibration | D.low >= .92 and U.high <= .98, plus selected ratios |
| F unsettled_coverage, rule_learner_coverage, composition_coverage | D.low >= .92 plus selected ratios |
| F contrast_calls, R regret_large_sample | D.low >= .92 |
| F term_necessity curve_alone, all three tags | U.high < .92 |
| F term_necessity squared_transfers | SE ratio lower end > 1.07 only |
| R regret_coverage | D.low >= .92 and U.high <= .98 |
| R allowance_necessity no_allowance and wrong_side | Each U.high < .92 |
| F composition_contrasts, coverage_limits and R regret_compositions, regret_limits | Report only |

Keep F reads_se_ratio exactly. Among positives outside calls, require the
whole 99% ratio interval in [.93,1.07] for values and for contrasts of
settled, no_effect, weak_effect, constant_effect and no_effect_5_folds.
Primary over_covered is descriptive. Keep losing_contrasts on the original
delivered upper end below .92 as a diagnostic. Correct its stale support prose.
No joint, paired gain, cross-row comparison or regret magnitude gate exists.

### Loss accounting

Preserve both stages. row_passes and clause.read judge the fitted rows with
D=C(H,M), U=C(H,S). Keep the 1% failure bound and require complete-case
success AND success at every completion. For j=0 through L lost hits use
D_j=C(H+j,N), U_j=C(H+j,S+L). Lost draws are unknown, so each completion
restores them to both denominators. A withheld fit contributes a fixed miss
only to D and never joins L. With both present the binding lower end is
C(H,N).low and the binding upper end is C(H+L,N-W).high by monotonicity
in hits. With W=0 both intervals coincide at every split. Keep all witnesses.
When S=0 every coverage upper test fails even with losses. Never manufacture
shown evidence by imputation. With M=0 retain existing exhaustion handling.

For fixed recorded hits the new upper test can only tighten the old one
since removing nonhits raises the exact upper end. No red becomes green.
This does not imply invariance to which intervals are issued. In a hypothetical
R control, hiding 160 hits changes 7297/8000 to 7137/7840 and the upper
end from .920093 to .918455. At the ceiling 7807/8000 becomes 7647/7840,
.980072 to .979664, with delivered lower end .949621. Report W and both
rates even on green rows. Never infer the missing outcomes or add a veto.

## 3. Implementation

1. In F's law put a reusable private helper next to reading. Return psi,
   raw SE, low, high and a bool from psi, inference and one reported_inference
   call per original estimate. Require finite truths and point and finite
   nonnegative raw SE. Accept SEPARATED_SCORE_STATUS only with two NaNs.
   Set withheld only there. Document that constant_arm_cell_plugin and
   out_of_range_plugin fall outside the studied separation case and still
   stop even with missing ends. Require finite ordered limits otherwise.
   Keep L4 RuntimeError on malformed inputs, independent of warnings.
2. Call from both readings after requiring folds and R regret. Append
   withheld=False to each frozen Reading. Keep transfers, allowance, raw
   copy test, 1e-12 storage floor and checks of every rule. Apply separately
   to each value, direct contrast and built call. Keep exact inclusive primary
   comparisons and current shown property comparisons including 1e-9 tolerance
   where used. For R short-circuit all four coverage bits on withholding.
   Otherwise keep original, removed and swapped allowance calculations.
3. Add integer withheld to HARNESS_COLUMNS and harness_columns, hence
   ROW_COLUMNS and harness.csv.gz. In draw_rows override control_row last.
   Withheld means covered=rejected=0 even for copied or symmetric shortcuts.
   Inherit the source mask for both F controls and both R controls. Retain
   alternative SEs and R's original ci_upper, NaN when withheld. F jointly_covered
   requires every value shown and the existing Šidák check. Repeat its bit
   only on the same value rows. A held contrast alone leaves it intact.
4. Validate before primary projection and per worker, checkpoint and shard
   before concatenation. Require numeric 0/1 throughout new output, matching
   missing ends, zero held event bits and finite stored diagnostics. Reject
   missing flags and mixed schemas. Keep shared REPLICATE_COLUMNS, invalid_rows,
   schema.validate_replicates and failure classification. Use fresh directories.
   Both pilots use draw_rows. Include withheld in F KEPT and mask its curve
   hits. R inherits ROW_COLUMNS. Preserve old pilot inputs and sizing tests.
5. In each summarize_properties append extras only for flagged input. In
   describe emit withheld_count, shown_replicates, shown_coverage, shown_ci_lower,
   shown_ci_upper and shown_se_ratio. Use H/S and both ends of U, NaN for
   S=0. Use mean stored SE divided by sample SD of evidence.properties.spread_values
   on the same shown rows with the record's truth flag, NaN for S<2 or zero
   spread or constant values. Use the same definition on primary rows.
   Keep existing coverage and interval fields over M. Publish H/N
   and its interval separately when L>0. Keep all M points and diagnostic
   SEs for bias, ratios, ratio_columns and their existing loss candidates,
   with unchanged bootstrap seeds. Preserve the noncopied subset.
6. F curve_coverage counts held as misses. R missed_above and missed_below
   partition shown misses by truth > point versus the rest, each over M.
   Show W/M separately. Keep settled membership, with held misses inside it.
   Keep learned coverage, coverage_without and all regret and allowance
   diagnostics on their existing populations. Never delete siblings.
7. In both row_passes read shown_ci_upper only for the upper tests in §2.
   In both PROPERTY_RULES wrap just the two below_judge and two coverage
   band_judge proportion clauses locally via dataclasses.replace. Preserve
   applies, names, targets, S2 and imputation metadata. Replace read
   and candidates together. Pass Interval(D.low,U.high) to the existing judge
   as a pair of decision endpoints only. For candidates use the corresponding
   pair at each j, L=ctx.k(row), H=round(coverage*M), original witness labels.
   At S=0 return Judged(-1.0,False) for read and every candidate. With no flag
   column preserve all historical columns and calculations. For absent or zero
   withheld_count delegate both paths to original arithmetic, including strict
   comparisons. Reject incomplete new extras. Keep all other clauses untouched.

## 4. Tests before implementation

Extend both tests/unit/test_learned_rule_*_design.py files for F and R.

- First make both verdict paths fail their tests on base. Give R no_allowance
  H=7268, M=8000, W=160, L=0. Shown coverage .92704 exceeds .92.
  Delivered upper .916620 passes incorrectly. Require failure at .934409.
  Repeat for wrong_side and F curve (27400,30000,240) and both bands
  (7801,8000,80) with ratio endpoints 1. Check both band legs independently,
  equality, all withheld, strict controls and §2's selective-hit examples.
- With M=7992, L=W=8, R control H=7281 passes complete at .919932 but
  fails at j=8 with .920013. Using N for that upper end gives .919136.
  H=7415 passes the complete floor at .920025 but fails at j=0 with .919058.
  Assert every split, slack, witness, bound and corrected verdict including
  W=0, L=0 separately. Use independent beta quantiles with exact edge cases.
- Replay properties.csv through row_passes and pf.rule_verdicts with absent
  and zero flags. Compare passed and property_passed, diagnostic conventions,
  performance-tests.csv and full-checkout raw recomputation. Run the property
  differential on historical rows. Test flag mutations separately as binary
  states, never by scaling them into invalid values.
- Truth .5 with [.4,.6], [.6,.8] and held point .5 SE .01 gives 1/3,
  W=1 and 1/2 shown. Cover endpoint equality, copied zero and truth 2e-9
  away, reversed contrasts, asymmetric-only hits, both controls, joint veto,
  held below-point truth, warnings independent of status and zero shown SD.
  Reject either single NaN, infinities, reversed ends, wrong status, finite
  limits on separation, missing folds or regret, bad truth, point or SE.
- With unit SE, 950 pairs of errors (-1,1) and 100 errors of 8, mask the
  last 100. Ratio stays .500501 and standardized bias upper end .257853
  stays red. Deletion gives .999737 and .059153. Test paired control masks
  and unchanged regret totals when only the issuance bit changes.
- Use §1 and probes/attacks.csv as regression specifications. F strata 13
  holds back only three w2_0 readings, levels 39 only z0, fold_targeting 11
  all three. F 500-row case spares the known zero arm. Check built calls
  independently including constant_effect 99465, R reversed, weights,
  clusters and five splits. Exercise _fit, primary, pilot, shard and checkpoint
  round trips with fixed measured fixtures. Assert cell identity, failures,
  exact hits and validation. Drop one flag and flip a covered one to test refusal.
- Extend test_refuter_calibration_point_design.py for longitudinal, band and
  sampled workers. Expect 5/2/17 rows on L1/PJ1/I2-F trial zero per probes.
  Check parsed [] and sorted ["outcome","treatment"], per-cell agreement,
  mismatch rejection, hash and pickle stability. Raw json.dumps(asdict(...))
  must fail even on the empty frozenset.

### Registry smoke

Add tests/unit/test_property_runner_smoke.py to ONCE in tests/tiers.py.
Document that a single key can miss a later always-refusing cell. Parameterize
lazily over registered() by slug, one ungrouped case per record. Use one job,
one numerical thread and no checkpoints. Select the first eligible key in
declaration order at the minimum declared fold or cluster count where varied.
If both vary independently cover both minima, using two keys only if disjoint.
Read the design metadata through per-module selectors, test reversed grid
order and fail on unknown adapters. Never choose by fit outcome.

- Call record.properties().generate_property_rows with cap, budget or
  replicates set to 1 where supported, preferring budget over replicates.
  multi-arm-drtmle-foldwise needs budget 2. Intercept replication.fit_replicates
  temporarily, call draw if supplied then wrapped fit_one with frame or None,
  require nonempty rows and validate(value) is None when supplied. Escape by
  private sentinel, restore in finally. Fail on no invocation or other errors.
  Use STATUS_FAMILY for learner-assessment point and dose, direct for families
  and longitudinal. Use probes/adapters.py for reassignment arm zero and the
  three shard-only few-cluster key_rows paths with one replicate and no loss.
  For correlated-contrast-interval use x334_driver.cells excluding primary,
  key (spec,0), timed(key,smoke_seed(key)), nonempty rows and validate.
  For zero cells assert empty output. For survival-ctmle also fit its first
  reported key. thin-node-supplement and msm-cumulative-bound use budget 1.
- Decorate only few_cluster_arm_means_ltmle.fit_estimates with
  @few_folds_allowed() from fold_floor as in few_cluster_floor_ltmle.
  Check both J=4 laws return 15 rows each, J=5 first estimates .363693
  and .397082 to six places, and public floor restoration on return and
  exception. Keep the two red unequal40 J=4 t_reference means red.
- Run deep-ltmle-stack separately with the torch marker and _torch_support,
  full generator budget 1 because fitting precedes interception. Historical
  pilot proxy 158–960 core seconds. Measure CI before merge, split by arm
  on the same draw if needed. Keep 1500 seconds per unit, 1.5 GiB rise and
  60-minute job limits. No budget exception.

## 5. Evidence and disposition

Registry at base has 253 studies, 613933 declared property cells, 13 empty
declarations, two reader dependencies and 251 others. Four modules lack
generate_property_rows. Rev 1 timings cover 249 local cases (12 empty),
1117 CPU seconds, maximum recorded wall 182.49 seconds. The three additions
in §4 have no timings here. The review sweep filter now selects 28 records.
Seventeen other modules have similar L4 stops, including learned regimens.
Leave them alone. Earlier boundary, strata and intermediate checks found
0/449, 0/144 and 0/75 stops. These samples cannot exclude rare failures.

Sums of replicates in summary.csv and properties.csv at base follow.

| Study | Primary | Property | Summary cells |
| --- | ---: | ---: | ---: |
| refuter-calibration-longitudinal | 2000 | 5350 | 47 |
| refuter-calibration-band | 1000 | 500 | 4 |
| refuter-sampled | 1000 | 61300 | 143 |
| F | 2000 | 1728000 | 92 |
| R | 2000 | 180000 | 38 |
| four-cluster study | 5000 | 3240000 | 540 |

J=4 accounts for 30 cells and 180000 rows. The lean checkout lacks raw
replicates.parquet, property-replicates.parquet and harness.csv.gz. No
fresh row-level count. Both committed primaries pass. F 47 and R 8 gated
rows match both verdict routes with absent or zero flags, zero losses.
The other 45 and 30 remain diagnostic. No historical verdict changes.

The old pilot joint bounds .9059 F and .9943 R apply to the old reading.
Retain those design tests. State in both declarations and the reference page
that .90 is no longer assured and F fold_targeting is expected red. Of 5390
selected F keys 76 were flagged. In fold_targeting, masking 33 of 563 hits
leaves 530/600 delivered and 530/564 shown. Even 564/600 has lower end
.910515. At 40000 draws the scenario in probes/projection.csv subtracts
2200 hits from 37543, giving .883575 and lower .879386. The target masks
give lower ends .9226/.9310 for levels, .9285/.9166/.9197 for strata and
.9284 for the 500-row value. These projections assume unchanged shown
hits and ignore mask uncertainty. No new verdict follows. Keep R's historical
4/328 attributed to its screen. probes/extremes.csv records 3/328 at 16,
77 and 195 for all three parameters in small_constant_effect, diagnostic only.

Preserve the declarations' red priorities. Necessity failure voids evidence.
F primary coverage or unsettled coverage at 2000 blocks the term. Diagnose
settled, bias and ratio failures, including inconclusive ratios. Name affected
calls, learners, compositions and 500-row shortfalls with numbers. R primary
coverage or covariates_2 or covariates_20 floor failure blocks the allowance.
Keep R's ordered diagnosis and reporting cases 3–5. Diagnose before reporting,
retain every red and apply the guide's confirmation and rerun rules. No new
estimator, interval, default, combination or caution threshold. No study,
screen, label work or plot changes. Under guide/cautions.md keep existing
labels, floors, warnings and withholding pending X413. Learned and optimal
values and their contrasts carry the experimental caution for the theory
gap under that rule. Neither study sets a support label.

## 6. Delivery

Declare the prospective reading in both CONFIGURATION mappings and module
prose. Update docs/technical-reference/point-treatment-tmle.md and only the
runner-stop wording for F and R in tests/canonical/recorded-before.md.
Date old results to their runs. In evidence/document.py render both rates,
intervals, counts, losses and shown versus all ratios for new F/R output
only, using the primary harness joined by scenario, replicate and estimand.
Preserve historical pages, hashes and manifests. After the failing tests,
build the readers, plumbing, verdicts, smoke and docs in order. Check full
reference summaries, failure accounting, design and tier tests, fast suite,
static checks, Ruff, mypy, docs impact and strict build. Stop on changed
shown readings, hidden failures or changed historical results. Obtain
independent finished review before merge.
