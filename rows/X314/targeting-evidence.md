# X314 registered evidence for the treatment change
Rev 3, 2026-12-24

## X337 interaction

The X314 diagnostic at 26a892ca2a3 tests the outcome floor used at that
commit. X337 (plan 37a5b945b808) would change the outcome floor at entry,
on each update and for carries. Keep the diagnostic pin for the outside
repeat. When combining changes, pass the fitted pair to the coupled
walk and its carried predictions. Check the likelihood at the returned
predictions, and preserve the score and gradient checks in their own
units. Reassess the availability, score and evidence decisions on the
actual diff. A different floor can change all three. Neither branch's
isolated results prove the combined change.

## What review 4 changes

At 68579f9b8f0 the three canonical prefixes returned all 60 fits. This
does not restore the prior verdict. [Review 4](independent-plan-review-4.md)
finds losses on four missing routes and on ordinary and sparse inputs.
Reassess the actual bounded recovery and outcome solver changes against
the whole inventory. Track the separate movement disposition, actual
score-check failures and changes to clear support even for available fits.

**X141 trace dependency.** At 26a892ca2a3 the private Newton kernel has
an additional active-column input. The source hash in
`tests/unit/test_x141_p3_traced.py` still names the earlier kernel.
After the availability check, align the independent copy in
`tests/diagnostics/x141_p3_c1/traced.py` and verify its callers, error
paths and returned details before updating the pin. Keep the original
uncoupled comparison and verify the new mode separately. Declare this
shared-test edit for review and in the library PR. Recheck any affected
harness provenance. Do not accept a new hash alone.

## What review 3 establishes

[Finding 2](independent-plan-review-3.md) rules out carrying the
`canonical-drtmle` verdict over to the reviewed repair. At `939ede429e8`
the first 20 registered indices in each regime at n = 3,000 and (.01,.99)
lost **44/60** fits against zero at `e8935ffeb594`. All 44 reported
`max_iter_reached`. In declaration order the counts were 18 outcome-correct,
6 treatment-correct and 20 both-correct. Even if every remaining fit
succeeded, 18 and 20 already exceed the Python allowance of 8 per 800
per regime. Six leaves room for only two more and still requires the
worst-case checks. Do not extrapolate the prefix to decide that cell.
Check all three targets, lost comparator inputs, score and solver audits
and dependent readings (`canonical_drtmle.py:44–59,98–112,470–496,560–595`,
`evidence/failures.py:1–27,945–995`). The review also reports 20/30
canonical losses at `c9d4095755d`. Keep that check separate.

The ordinary explicit panels lost 40/40 at .01 and 200/200 at .0001.
Of those, 23 and 164 respectively passed the mean score test but failed
the stricter correction test at the stop. The review attributes 14 and
21 to the clipped-step veto. Do not infer the same split from the canonical
exit label. Automatic ordinary losses were 102/200 at 1,000 and 69/200
at 2,000. Neither ordinary law supplies a registered loss rate. In
particular the explicit .0001 result challenges frozen arm P directly.
Passing diagnostics on returned fits cannot offset these losses.

These are diagnostic observations on rejected code. They invalidate use
of the old pass for that repair, without altering the historical record
or supplying a result for `a0e7ec11fe2` or its replacement. **All 18
exposures below remain open for the shipping decision.** No study,
replay or rerun is authorized here. The [hold](row.md) applies.

## What the registrations actually exercised

At library `a0e7ec11fe2`, `src/cleverly/estimators/_treatment_policy.py:52–76`
selects complete discrete treatment with Q in the guard, declared or
estimated. Auto takes free treatment entry and numeric takes bounded
entry. The two still dispatch different solves, carrying coefficients
and checking each population against fixed groups
(`_treatment_dispatch.py:109–244`, `fluctuation/_treatment_fit.py:115–148`).
The repaired path must change **both**.
For each production block certify a free proposal, project its endpoint
once into the fixed effective-entry logit box of radius log 3 intersected
with explicit bounds when present, then maximize Bernoulli log likelihood
along the straight logit segment from current state to that endpoint.
Carry the same coefficient and segment fraction per block on the applicable
rows using their own design, current state and fixed entry. Keep reduced
gr1 clipping separate. Neither projection nor a segment optimum certifies
the full scores. Record unsolved scores and exits even on available fits.

Study paths below start at `tests/studies/`. The registry is unchanged
from `613d6582743` to `a0e7ec11fe2`. One registration uses auto and
17 use explicit pairs. Each number is the lower bound of a symmetric
pair. Qg means both guards. The table maps `evidence/registry.py:950–1177`
to consumers requiring a decision on the implemented change. Combine with
[objective](solver-scope.md), [recovery](root-remedy.md#evidence-affected),
[missing](missing-safety.md) and [warning](evidence-audit.md) exposure.

| Registration | Treatment path and source | Check against original verdict |
| --- | --- | --- |
| refuter-calibration-point | **Auto** Qg pooled D1 declared and D2 estimated, originals and refits. `refuter_calibration_point.py:205–206,491–541,610–706` | D1 placebo, subset and negative control, D2 placebo, all corresponding power controls. Check configuration uniqueness, raw p-values, failures and rejection denominators. |
| canonical-drtmle | .01 Qg pooled, `canonical_drtmle.py:47,365–400` | Each regime's score, lost fits, pairing and accuracy, including contraction controls. |
| canonical-multi-arm-drtmle | .025 Qg armwise, `multi_arm_common.py:45`, `canonical_multi_arm_drtmle.py:272–313`, `multi_arm_drtmle_properties.py:231–249` | Same audits by arm and contrast, including treatment-correct property. |
| canonical-stratified-drtmle | .01 Qg pooled blocks, `canonical_stratified_drtmle.py:54,295–337` | Marginal and stratum accuracy, coverage and one-sided bias limits. |
| drtmle-foldwise | .01 Qg binary and stratified, .025 Qg multi-arm. `drtmle_foldwise.py:192–212`, `drtmle_foldwise_properties.py:662–731,765–803` | Both locality fits, Benkeser, bivariate and wrong controls, bias and necessity gates. Include the multi-arm treatment-correct property below. |
| drtmle-foldwise-n1500 | .01 Qg via `drtmle_foldwise_n1500.py:1–9,290–307,480–492` | Primary and one-correct bias separately from paired pooled displacement. |
| multi-arm-drtmle-foldwise | .025 Qg, `multi_arm_drtmle_foldwise.py:231–246,340–345` | Outcome-correct property below and all primary means and contrasts, including pooled comparison. |
| stratified-drtmle-foldwise | .01 Qg, `stratified_drtmle_foldwise.py:374–423`, `stratified_drtmle_foldwise_ladder.py:13–21,159–176` | Small-stratum coverage and SE limitation, joint X8 ladder including controls. |
| known-treatment-mechanism-drtmle | .10 Q and Qg binary only. `canonical_known_mechanism.py:79`, `canonical_known_mechanism_drtmle.py:50–53,76–87,179–201` | Known g still fluctuates. Check paired means, ATE and accuracy. g-only and empty guards including three-arm bypass this change. |
| drtmle-one-wrong | .01 Qg complete known and estimated, `drtmle_one_wrong.py:67,431–475` | Keep every exit, bias, rate, projected SE and paired controls. Exclude law M. |
| projection-methods | .01 Qg known and estimated difference projections, `projection_methods.py:75,92,237–275,503–552` | Coefficient calibration and controls. Q-only and empty-guard limit probes are outside the registered groups. |
| clustered-unequal-cvtmle | .01 Qg informative DR property, `clustered_unequal_properties.py:44,244–263` | Paired iid and cluster coverage and SE on one fit. |
| clustered-few-cluster-tmle | .01 Qg crossfit DR, `clustered_few_cluster_properties.py:74,215–241` | Retain losses, iid control and reference comparisons by cluster count. |
| few-cluster-floor-tmle | .01 Qg declared, `few_cluster_floor_tmle.py:152,569–583` | Shown and all-draw coverage, refusals, reference and floor decisions. |
| few-cluster-arm-means | .01 Qg declared, `few_cluster_arm_means.py:31,643,669–670` excludes DR from the bounds override | Both means, shared losses, controls and floor transfer. |
| few-cluster-point-estimands | .01 Qg declared, `few_cluster_point_estimands.py:354–368,548–556,621–622` | Keep positivity conditioning separate from targeting rejection. Check every linked target including three-arm and transfer decisions. |
| small-sample-wald | .01 Qg both stratified reductions and both L settings, `small_sample_wald.py:368–378,498–503` | Paired ratios and gains, reported diagnostics and non-H1 limitations. |
| default-simultaneous-bands | .01 binary and .025 multi-arm Qg, `default_band_properties.py:130–148,202–204` | Multi-arm disables the source bound audit. Check supplied scale, membership, critical value, refusal and misses jointly. |

**Outside this complete-data step** are the remaining registrations and
unexposed components, including composite and randomized missing fits, AdaptiveIPTW,
ordinary and survival fits, both band-t-reference registrations and R-only
references. Paired differences remain exposed on the Python side.
This exclusion gives no clearance to the branch as a whole. In particular
`fluctuation/_missing_path.py` already imports `TreatmentPath` at the pin.
Keep the missing portions of `drtmle-one-wrong`, `small-sample-wald`
and `default-simultaneous-bands` in the separate missing-data audit.
Do not transfer the displacement veto, new box or acceptance results
to shared routes ahead of measurement.

Keep one historical exception separate. The automatic Qg
`sparse-arm-support` cell `DRTMLE_scale` (`sparse_arm_support_laws.py:229–264`,
`sparse_arm_support.py:644–646`) used a different calibrated variance. Keep
`not_shipped`. No transfer to the new estimator.

## Two separate foldwise multi-arm verdicts

Use the [crosswalk's multi-arm keys](standing-crosswalk.md) and the committed
`properties.csv` in `tests/canonical/drtmle_foldwise/` and
`tests/canonical/multi_arm_drtmle_foldwise/` respectively.
Both positives measure `ate[medium vs high]` with estimator-generated folds.
Keep distinct pairing roots, lost keys, denominators and decisions.

| Registration and property key | n and requested R | Recorded 99% bias interval and equivalence half-width (rounded) | Loss accounting |
| --- | --- | --- | --- |
| `drtmle-foldwise` (1139), `double_robustness/multi_arm_drtmle__treatment_correct` | 2,000 and 3,600 | [.000456,.002757] against ±.006695 | 0 lost, cap 36. See `drtmle_foldwise_properties.py:75–81,570,680–720,816–821`. |
| `multi-arm-drtmle-foldwise` (1141), `double_robustness/outcome_correct` | 1,000 and 800 | [−.002101,.004938] against ±.009639 | 0 lost, cap 8. See `multi_arm_drtmle_foldwise.py:17–24,94–105,300–358`. |

Recompute each interval and ±.25 empirical SD margin at its own R, plus
the point SE/SD screen [0.1,10] (recorded 1.00925 and .98246 respectively).
Apply the original 1% loss cap **and** worst-case bias and SE clauses
within that cap (`evidence/property_verdicts.py:167,253–262`, `_union_clauses`,
`evidence/property_failures.py` S1 and S4). Preserve each regime's first 600
pairs with the corresponding canonical pooled property. Keep the separate
both-correct primary at n = 2,000, R = 1,200 with supplied folds, all nine
targets, primary loss and performance rules and first 800 canonical pairs.
Carry both sides through the revision comparison. These historical rules
give no loss allowance to the frozen check or new mandatory all-draw gates.

## Decide on the implemented change

Follow [frozen acceptance](frozen-acceptance.md) first. Reconcile the
review prefixes against the named historical reference and shipping
base D (`eccc61e254dc`). Require no new losses on witnesses, then
complete paired availability and interval gates against D for both
ordinary and all three canonical cells before S4000 and S. Keep the
extra explicit ordinary stress checks separate. Attribute the two former
vetoes independently and jointly on reached states, distinguishing a
failed certificate from a clipped increment, group excursion, projected
step or actual loss. Preserve unreached states as such. Canonical indices
800–1599 are regression checks outside the registered index range.
Verify seed overlap. Neither those checks nor S replace the original
verdicts or their loss accounting. No transfer from pooled binary .01
to other bounds, strata, arms, learners, folds or dependent reports.

The [frozen traces](frozen-traces.md) establish a defect on S. No current
passing registration above measures those S draws or licenses their safety.
The automatic refuter trials at n = 2,000 measure calibration on their own
configuration. S gives no rate or signed change in those tests. Do not
extend the historical configuration to new supported subsets. Check D1 and
D2 first for changed eligibility and the [configuration constraint](evidence-audit.md#consumers-that-could-change-the-interpretation).
Likewise `support_cases.py:491–492,1085–1256` includes default constructor
examples alongside actual study adapters. Audit matching and labels
separately. An automatic example cannot establish that a numeric study
tested free targeting.

On both paths the direct risks include previously returned failed solves
and displacement even at a solved root. The committed `tests/canonical/`
`drtmle/fit-diagnostics.csv` and `multi_arm_drtmle/fit-diagnostics.csv` have
7/800 Python outcome-correct and 2/800 Python multi-arm primary solver
failures respectively, with bound flags false. The flags compare stored
propensities, and solver failures aggregate fluctuation rows
(`canonical_drtmle.py:394–400,459–460,560–594`). Neither tells which
inner treatment step failed or how far it moved. Likewise
`drtmle_one_wrong/properties.csv` records 130/1,000 nonconverged
`q_slow_g_wrong_n1000__ate__first_order` fits. This count alone cannot
be charged as lost treatment fits against the .01 failure bound
(`drtmle_one_wrong.py:629`). Prioritize attribution here and in small
cluster and near-margin cells. Neither a zero final contact count nor a
nonzero outer failure count settles invalidation.

Apply the [rerun rule](../../guide/studies.md#when-a-study-reruns) per registration.
At implementation review reconcile the actual branch, manifests and every
binding clause using [probe design](probe-design.md). Add a distinct
post-treatment revision after the solver baseline, warning off, then isolate
warning and combined shipping effects. Preserve attempted keys including
withheld results. Track raw and effective entry, gr1, free certificate, projected coordinates,
segment fraction, rejected trials, accepted and carried states through closing,
full score residuals, availability and whether any affected
reading entered the verdict. A demonstrated defective measurement on which
a pass could depend, an effect comparable to its margin by theory, or a
paired projection of failure **invalidates** the affected evidence. Mark
those cells rerun pending immediately, even without a probe for the first
two grounds. A targeted fix or label lift requires its own fix rerun.
Drop refused or withheld route claims. No new conditional claim from
old all-fit evidence. With no such reason retain the result, record moving
stands with manifest digest and linked Recorded before note, and repeat
all decisions in the PR. Any empirical step needs its own clearance,
design review and runner.
