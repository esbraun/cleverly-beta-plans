# X418 One cluster line for panel fits
Rev 2, 2027-01-02

Ready for independent challenge. Hold the study for review. The proposed line
is 20. Section 5 decides whether panels need 30 or 40 instead.

## 0. Evidence

Library paths start at src/cleverly. BASE 4faa773c8 supplies the historical
tables. Read the count code at X413 repair d78172a38. Review e8f692003,
rows/X418/evidence/plan-review/{screen2.py,lines.py,lines.txt,floorless.py,floorless.txt}
and the independent review give the larger check. X413 plan:97-98,237,
build-answers-3.md answer 7 and guide/cautions.md sections 2,4 govern display
and evidence. X414 independent review finding 3 assigns the deletion.

## 1. What changes

Replace 628 lookup entries, 616 currently 40, by one panel threshold.
At 25 effective clusters a plan with floor 40 loses its cluster caution at
the proposed line. A mean at 15 with floor 12 gains one. A shown bootstrap
range can become an interval or the reverse, with identical limits.
No option, label work, new refusal or change to inference availability.
S4. Point fits already use 20. Keep that safeguard even though the panels
alone do not distinguish 20 from none. Point coverage reached .880 at 10
(X413 evidence/groups/out-clusters.txt:39).

## 2. Exact rule

Use the existing design reader on the reporting estimate. For clustered
inputs take effective_clusters, falling back to float(n_clusters) only when
absent. Compare the raw number K strictly below L. Emit one thin_data record
with code few_clusters, count K, line L and place estimate.name. L is 20 for
point fits and the single selected constant for every longitudinal call,
including unmeasured designs and projections. No design lookup or rounding.
Keep the separate design_df < 15 record at "design degrees of freedom"
on point designs and longitudinal replicate designs. Never compare ordinary
cluster reference df to 15. Neither record suppresses the other.

Preserve per-estimate weights, positive masses, follow arms and centring.
Do not substitute K_df, nominal size when K exists, follower count or fold count.
Unclustered fits get no cluster count mark. Keep all other reasons and
unavailable-reading notes. Derived results and repeated splits inherit the union
by existing merge rules even if the final object has no K. Skip variance refits.

Use the point bootstrap convention. For clustered resampling set below_floor
from raw K < 10, cluster_floor 10 if below and None otherwise. For a derived
bootstrap OR the input flags and its own comparison if available. Keep every
independent diagnostic, withholding, boundary and hidden-variance condition.
Below 10 describe a range. Otherwise describe an interval if eligible, with
all inherited cautions including few_clusters below L. Retain cross-fit gaps.
Never recompute a draw, quantile, acceleration or standard error for display.

No change to estimands, identification, influence curves, remainders or
learner assumptions. No new index or linear remainder. This tests a measured
caution. It makes no new guarantee for an interval.

## 2a. Early challenge

1. Rev 1 compared counts with different denominators. Hold all noncluster
marks fixed and compare truth inclusion among shown silent rows. The target
is protection, not zero misses. At nominal .95 one expects 47.75 and 105.8
misses on 955 and 2116 rows. We observed 49 and 139. A truth-only marker
selects outcomes and cannot validate a rule. An ideal calibrated interval
with the same silence patterns would cover .95 in both groups under conditional
calibration. Newly silent rows actually cover 1090/1184, above .90 pooled.

Repeat probes/screen.py 0 0 1 3 at the repair and pipe to probes/compare.py.
Hits/shown after other cautions, old versus 20. A dash means no denominator.

| effective K | in sample old | at 20 | five folds old | at 20 |
|---|---:|---:|---:|---:|
| below 9 | - | - | 2/5 | - |
| [9,15) | - | - | - | - |
| [15,20) | 8/9 | - | 9/9 | - |
| [20,30) | 9/9 | 106/117 | 8/9 | 315/338 |
| [30,39.5) | 18/18 | 245/269 | 18/18 | 477/514 |
| 39.5 up | 295/309 | 295/309 | 539/569 | 539/569 |
| all | 330/345 | 646/695 | 576/610 | 1331/1421 |

| family | old | at 20 |
|---|---:|---:|
| always/never means |203/216|382/410|
| other static means |84/88|174/191|
| rule means |174/182|397/423|
| stochastic means |53/56|130/140|
| always vs never |103/105|188/200|
| other static contrasts |66/68|157/166|
| rule contrasts |151/158|366/389|
| stochastic contrasts |50/52|118/122|
| identity projection |22/30|65/75|

Without a line 2633/2823 cover. The larger review uses fresh keys, J of
8,12,20,30,39 instead of 8,20,39,60, 40 draws instead of three. It reports
.950 on 1830 silent rows vs .941 on 25855. Neither comparison proves
equivalence. Rows share fits. No clear replicated weak family.

2. Direct and projected levels, contrasts, folds, splits, saved results,
zero weights and refits get section 4 tests. Empty arms keep their refusal,
constant outcomes and unconverged solves retain their numerical decisions.
No transfer of a coverage claim to continuous shifts or learned rules.

3. Hard inputs. In-sample competing risks release 140/162 hits, overall
98/108 to 238/270, against .940 on 3584 in the review at K >= 20.
Identity releases 43/45 yet totals 65/75 because retained rows include
22/30 from the same small sample. The censored three-level
three-visit five-fold design releases 1/2, only 11/13 overall at 20.
Keep all three in the study. Individual misses cannot decide the line.

4. Stop for numerical drift, broken controls or no safe line. No table
returns as a fallback. Resolve any defect before applying section 5.

## 3. Implementation in X414

At inference/_readings.py:213-234 replace only the floor expression at 229.
Keep inference/cluster.py:2065-2100 and longitudinal/estimator.py:6339-6352,
7367-7406 computing and stamping K. Replace _with_floors by count stamping
without floor metadata at callers :7214,8683. Preserve the separate policy
route :7582-7600 and its reference choice. Preserve parent readings at
:18331-18408 and inference/_readings.py:286-305. Keep replicate df handling
in inference/influence.py:3110-3117. Use the bootstrap rule at
inference/results.py:2887-2918,3166-3176,3198-3202,3246-3249.
Do not change inferential family minima, cluster dominance, reference df,
centring, status precedence for withholding or any separate resampling guard.

## 4. Tests

Add test_panel_cluster_line_preserves_numbers to the X414 paired replay.
Freeze merged X413 as reference and run identical inputs, folds, seeds and
30 cluster resamples on both revisions. Include the five cases in floorless.py
and both sides of 10 and L. Compare by key, exact with coincident NaNs, psi,
curve, variance, SE, p, reference law and df, shown flags, withholding reasons,
both CI ends, bootstrap draws, failures, SE, both limits and one-sided limits.
Require actual finite limits in positive cases. Change one endpoint by one
ulp and require the comparison to fail. Only the specified marks, related
text and range metadata may differ after normalizing retired internal names.
The review's five equal comparisons are preliminary evidence.

Test raw 19, nextafter(20,0), 20, 21 and the selected L similarly. Use
25 clusters, five of size 100 and twenty of size 10, unit weights, no arm
restriction. K=700^2/52000=9.423. Require the mark. Test df 14 and 15
independently and both causes together. Pin bootstrap 9.999 and 10.
Use probes/attack.py witnesses for reversed rows, a zero-mass cluster
(20 to 19), weight scaling, binding limits, empty and constant cells,
refit silence and same-version round trip. Check median and contrast
propagation with only one marked parent. An unavailable overlap reading
still prints "not checked" above L. Mutate to rounded K, nominal K,
inclusive comparison and dropped split record. Each must fail its test.

## 5. One confirming study

Commit and review the declaration before drawing. No existing committed
summary pairs both overlap counts with silent coverage. This plan, the three
scripts and the two pins are the declaration. Use the reviewed
X413 readers before X414 deletes metadata. No learner gate. No external
comparator. Use exact law truths from tests/studies/few_cluster_longitudinal_designs.py:489-509
and few_cluster_longitudinal_msm.py:164-201. The fitted algorithm stays fixed.

probes/confirm.py uses clustered_panel_laws.py:119-142,298-339, indices
0,5,8,10,11,12,20 for all direct levels and reported reference differences
including stochastic plans. Indices 10 and 11 already have three visits
and three levels, without and with censoring. Include survival and competing
risks at every reported horizon and cause. Index 4 fits each projection
link separately. Estimated mechanisms, automatic bounds, in sample and five
folds, J=20,30,40, size 40 or independent uniform integers 10 through 70.
1000 draws per cell, 120 cells, 120000 fits. Fresh fixed streams by mode,
cell and replicate. No retry after a refused fit. Retain losses, withholding,
K, separate follower and standardized shift readings per parent, other marks
and unchecked notes. Unavailable is distinct from zero.

For each design, family, link, nominal J and exact target name pool only
the two size laws. Each of 804 targets has 2000 requests. Replay L=20,30,40
on the same rows. Silent means finite shown interval with no other caution
and K >= L. Keep df marks. A missing overlap note does not become a caution.
Report lost, withheld, shown, hits, silent, silent misses and verdict for
each line. A missing effective count on a shown row, broken accounting or
unexpected error stops the study.

For n silent and m silent misses a target passes if m <= min(80, 16 + n // 10)
(at most .04 of its 2000 requests) or if the one-sided exact 95% lower coverage limit is at least .87,
beta quantile .05 with shapes n-m and m+1, zero for no hits. The first part
bounds joint loss only. Call conditional coverage inconclusive when n < 1000.
At 200,500,640,999,1000,2000 the last passing m is 36,66,80,112,112,234.
A target without any silent interval at a line has nothing to judge there.
Report it as not judged, never as a failure or a pass. Under 200 silent
intervals it is judged and called sparse. The report counts the targets not
judged, sparse and judged at each line, among designs with that many clusters. The reviewer reads both lists by name
before a line is accepted, and says for each what hides it (withheld, lost or
marked for another reason). A target that another caution marks in nearly every
draw needs no cluster line. A target that is mostly withheld or lost is named on
the evidence page as not studied.

probes/gate.py size checks both sides of each boundary and rejects 80 misses
in 200, 150 in 999 or 1000, nominal substitution, dropped df and hidden overlap marks.
These fixed controls have deterministic power one against their mutations.
At true .85 the conditional gate rejects with probability .999708 at 1000
and .999988 at 2000. At .90 it passes with .904592 and .994130 respectively.

Sizing assumes independent draws and each size law at least .95 conditionally
covered when silent per candidate.
Conditional on the silent indicators, misses are dominated by Binomial(n,.05).
The largest failure chance over every n from 1 to 2000 is 7.5e-11.
At coverage .94 it is 2.1e-7 and at .93 it is 5.9e-5 per target. A union
bound over 804 targets gives one line at least .9998 at .94 and .953 at .93
joint pass probability, without independence across targets. This is a
design calculation, not a forecast. Ten smoke targets had no show in six draws.
The review's 80 draws showed each of them at least twice. No SE calibration claim.

Select the smallest candidate passing every target. Thus failure at 20
with a clean 30 selects 30, failure at both requires a clean 40. Evaluate
each candidate on actual K even for unequal clusters at higher nominal J.
If all fail, stop and refer the failed targets to the owner. Do not build
a table. Diagnose every red before acting, including earlier lines that
lost. A defect needs a fix and fresh declaration. Publish all failures,
retain prior evidence and require review before shipping. No extra looks,
relabeling or selective reruns. Do not narrate undercoverage from a pilot.

Timed smoke on repair source, three disjoint draws per cell, 360 fits in
100.126 CPU seconds excluding imports. Seconds per fit .301 plain, .227
identity, .222 log, .226 logit. At 20 the three projection groups cover
72/75, 70/71, 71/75. In-sample competing risks release 196/216 here.
One Google study, 9.27 CPU-hours projected plus startup. See runner brief.

### Preserve the evidence

Rev 1 probes/inventory.py at BASE found 253 registered studies, 759 tables,
426388 data lines, no paired caution columns. No numerical change or reason
for an X418 rerun under docs/development/method-benchmarking.md:680-705.
The MSM obligation at tests/canonical/reruns-pending.md:30 stays separate.
The lean checkout omitted 15326 canonical files, including audit, look,
lost and moment data. Cannot reconstruct old silent coverage.

All keys with owned reds and all additional raises, indexed by physical
line in tests/canonical/few_cluster_longitudinal_SUFFIX/point-floors.csv.
Keep all 50541 owned rows including undecided partners, plus properties.csv,
property-not-decided.csv and property-unreadable.csv beside each table.
A red need not mean poor coverage of shown intervals.

    few_cluster_longitudinal_designs
    red 384 2-225 256-262 267-268 272-277 280-285 291-292 296 298-301 304-310 312-318 320-326 328-334 336-342 344-350 352 354-360 362-368 370-376 378-384 386-392 394-399 402-449
    raised 320 32-39 48-54 56-62 72-77 80-94 96-112 114-118 120-127 130-144 146-162 165-168 170-225 256-262 272-277 280-285 296 298-301 304-310 312-318 320-326 328-334 336-342 344-350 354-360 362-368 370-376 378-384 386-392 394-399 402-449
    replay 3 217 417 441
    few_cluster_longitudinal_msm
    red 180 2-181
    raised 139 4 7 15 17-19 21-28 32-52 56-91 94 105 107-109 113-118 122-142 146-181
    replay 65 2-16 20-25 29-31 38-40 47-49 53-55 59-61 68-70 98-104 106 110-112 119-121 128-130 137-139 143-145 150-151 160

## 6. Plots and assessment

No new class, method, engine, target, option, support key or plot matrix
entry. Preserve numerical inputs to all plots and assessments. Check every
summary, export, assessment and plot annotation uses the same caution and
bootstrap description. Preserve saved results as saved. No migration.

## 7. Documentation

Update docs/user-guide/reading-output.md, docs/user-guide/inference.md and
docs/technical-reference/{inference,longitudinal-tmle}.md with the selected
line, raw count, separate df check and range rule. Show the count, explain
that intervals can be too narrow and suggest CoverageStudy. Keep the two
few-cluster-longitudinal-{designs,msm}.md evidence pages as history.
Designs:201-215,357-362 records .231, .063 and .104 newly withheld at 39
and 28 of 81 floors set by withholding alone. MSM:3-10 records 65 raises.
Link the new study and every failed target from the evidence index. Explicitly
limit validation to simulated routes. No X418 roadmap entry at BASE.

## 8. Order and owners

X413 retains every floor and its panel bootstrap convention. The study runs on
X413's joined build once its review has cleared it, merged or not. Recheck the
X385 positive-mass and X396 repeated-variance joins before freezing that
revision. If a later commit changes an interval or another caution of these
panels before X413 merges, the reviewer decides on a fresh run. X414's cut
waits for both, X413's merge and the accepted result. Challenge this amendment and review the declaration and
runner brief before launch. Keep the result and independent reading together.

X414 finding 3 supersedes its plan:34. Other cleanup can proceed. Only after
an accepted result implement section 3 and delete _longitudinal_floors.py,
FLOORS, MODEL_FLOORS, raises, masks, magnitude tables and all lookup-only
code (_inference_status.py:446-486,821-875,1025-1112, longitudinal/estimator.py:6976,7076,7143,8581).
Remove retired fields, accessors and exports. Keep live counting and guards.
Move the frozen pre-cut map and historical reasons into study-only evidence.
Redirect tests/studies/evidence/red_cells.py:314-336 and historical record
tests there. Check equality on all 628 keys before deleting runtime tables.
The paired replay allows only section 4 differences. Review the build again.

## 9. Questions

Why a common line? The simpler warning has similar measured coverage and
the same interpretation as point fits. Do missing overlap counts certify
adequacy? No. Should untested panels get special thresholds? No. Use the
same caution convention without claiming validation beyond the tested laws.
